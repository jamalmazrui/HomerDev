r"""publishLibrary.py version 8 -- measures, and publishes, the public databases a Homer app offers in its library.

WHY (29 November 2026). Jamal wants DbDo users to install, update and reinstall his public databases from GitHub
releases, the way a Homer installer offers its components, with a registry file on GitHub as the catalog. The plan is
DbDoLibrary_Claude1.md, delivered that day for review. It is built in test-and-learn cycles, and this is cycle 1:
MEASURE ONLY. Nothing is sent to GitHub. For each database the app's configs\Library.inix names, this script finds:

    its size, and the size and SHA-256 of the zip that would be published;
    its content fingerprint, a SHA-256 over every user table's rows, so a rebuild that changes no data changes nothing;
    whether its own defs table carries the standard facts a published database must have: license, source, version.

It writes the registry it would publish to results\<App>Library-preview.inix, and keeps what it measured in
data\library.inix, so the next run can say whether each fingerprint held still. A fingerprint that changes on a build
that changed no data would publish needless versions, so the second run is the test of the fingerprint itself.

USE: publishLibrary [project folder]. With no folder, the current folder. An app's build runs it after its templates
are checked and before Setup is built. build_release runs it with --publish after the release step (cycle 4): the
measure again, writing nothing into any database, then publish(), as the top of configs\Library.inix allows.

CYCLE 2, THE PREPARED COPY (version 4, 30 November 2026). A database ready in every way but its version -- a safe
name, license and source facts, the owner's four approval keys, no self-contained full-text index -- is prepared:
given a version higher than any issued before, stamped into the database, and its database and zip hashes frozen in
data\libraryRelease.inix, a record kept on this disk only. Setup then packs that same file, and the release step will
publish those same bytes. A later build keeps the version while the records are unchanged, and freezes the hashes
again if the file was rewritten with the same records.

THE FINGERPRINT. Every table SQLite lists, except SQLite's own, full-text index tables and their shadow tables, is
read in rowid order. The added and edited columns are left out, because a rebuild stamps them with the time it ran;
so are the version and fingerprint facts themselves. Each value is written with its type, so 1 and "1" differ.

A MEASURE NEVER STOPS A BUILD: every problem is logged and reported, and the script ends with exit code 0, unless it
cannot read its own configuration, which ends with 1 so the cycle is seen to need a look.

THE LOG is logs\<App>-publishLibrary-yyyyMMdd-HHmmss.log, UTF-8 with a byte order mark and Windows line endings.
"""

import datetime, hashlib, io, os, platform, re, sqlite3, sys, time, zipfile

lsFactNames = ["keywords", "license", "licenseUrl", "notice", "source", "sourceUrl", "version"]
lsRequiredFacts = ["license", "source", "version"]
lsStampColumns = ["added", "edited"]
lsVolatileFacts = ["fingerprint", "version"]
sFingerprintFormat = "3"
# DbDo's own tables, whose rows are known by their prime, not their surrogate id (format 3).
lsPrimeTables = ["defs", "maps"]
iMaxAssetBytes = 2 * 1024 * 1024 * 1024 - 1
sNewLine = "\r\n"

dState = {"fLog": None}


def log(sText):
    """One line in the log, with the time."""
    if dState["fLog"]:
        dState["fLog"].write(datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3] + " " + sText + sNewLine)
        dState["fLog"].flush()
    return True


def say(sText):
    """One line on the console, and in the log."""
    print(sText, flush=True)
    return log("SAY " + sText)


def countNoun(iCount, sOne, sMany=""):
    """1 database, 2 databases."""
    return "%d %s" % (iCount, sOne if iCount == 1 else (sMany or sOne + "s"))


def readInix(sPath):
    """The sections of an .inix file, in order: a list of (name, {key: value}). Keys are kept as written."""
    lSections, dCurrent = [], None
    if not os.path.isfile(sPath): return lSections
    for sLine in io.open(sPath, "rb").read().decode("utf-8-sig", "replace").splitlines():
        sTrim = sLine.strip()
        if not sTrim or sTrim.startswith((";", "#")): continue
        oSection = re.match(r"^\[([^\]]+)\]$", sTrim)
        if oSection:
            dCurrent = {}
            lSections.append((oSection.group(1).strip(), dCurrent))
            continue
        if dCurrent is None or "=" not in sTrim: continue
        sKey, sValue = sTrim.split("=", 1)
        dCurrent[sKey.strip()] = sValue.strip()
    return lSections


def writeInix(sPath, lsHeader, lSections, lGlobal=None):
    """Writes an .inix file: comment lines, then any keys that belong to no section (the registry's format), then each
    section with its keys in the order given."""
    lsLines = ["; " + s for s in lsHeader] + ["%s=%s" % t for t in (lGlobal or [])]
    for sName, lPairs in lSections:
        lsLines.append("")
        lsLines.append("[%s]" % sName)
        for sKey, sValue in lPairs:
            if sValue != "" and sValue is not None: lsLines.append("%s=%s" % (sKey, sValue))
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    # WRITTEN WHOLE OR NOT AT ALL: a run stopped mid-write leaves the last good file, not half of a new one.
    sTemporary = sPath + ".writing"
    io.open(sTemporary, "wb").write(b"\xef\xbb\xbf" + (sNewLine.join(lsLines) + sNewLine).encode("utf-8"))
    os.replace(sTemporary, sPath)
    return True


def fileSha256(sPath):
    """The SHA-256 of a file, read a megabyte at a time."""
    oHash = hashlib.sha256()
    with open(sPath, "rb") as oFile:
        for binChunk in iter(lambda: oFile.read(1024 * 1024), b""): oHash.update(binChunk)
    return oHash.hexdigest()


def skippedTables(oDb):
    """SQLite's own tables, every full-text index table, and each index's shadow tables."""
    setSkipped = set()
    for sName, sSql in oDb.execute("SELECT name, coalesce(sql, '') FROM sqlite_master WHERE type = 'table'"):
        if sName.startswith("sqlite_"): setSkipped.add(sName)
        elif re.match(r"(?is)\s*CREATE\s+VIRTUAL\s+TABLE", sSql):
            setSkipped.add(sName)
            for sSuffix in ("_config", "_content", "_data", "_docsize", "_idx"): setSkipped.add(sName + sSuffix)
    return setSkipped


def frame(sTag, binValue):
    """One value with its type and length, so no two different rows can run together into the same bytes."""
    return sTag.encode("ascii") + str(len(binValue)).encode("ascii") + b":" + binValue


def encodeValue(vValue):
    """A value framed by its SQLite type: null, integer, real, text or blob."""
    if vValue is None: return b"N0:"
    if isinstance(vValue, bytes): return frame("B", vValue)
    if isinstance(vValue, bool): vValue = int(vValue)
    if isinstance(vValue, int): return frame("I", str(vValue).encode("ascii"))
    if isinstance(vValue, float): return frame("R", repr(vValue).encode("ascii"))
    return frame("T", str(vValue).encode("utf-8", "surrogateescape"))


def isDatabaseFact(sTable, dRow):
    """True for the database-level version and fingerprint facts, the only rows the fingerprint leaves out: defs rows
    naming no table (or *) whose field is version or fingerprint. A table's own version row is content (version 2)."""
    return sTable == "defs" and dRow.get("fld") in lsVolatileFacts and (dRow.get("tbl") or "") in ("", "*")


def contentFingerprint(sDb):
    """The content fingerprint, format 2, and the number of rows read. Read-only: the database is opened with mode=ro.

    FORMAT 2 (29 November 2026, from ChatGPT's review of format 1, which it showed missed three real changes: a new
    index, a new full-text index, and a change to a table's own version row in defs). Two parts are hashed:

        the schema: every table, index, view, trigger and full-text index declaration in sqlite_master, tokenizer and
        options included, in type and name order with its whitespace collapsed; SQLite's own objects and the shadow
        tables a full-text index keeps for itself are left out, since SQLite rebuilds them from what is hashed;

        the rows: every ordinary table, each value framed by its type and length, in the order of the table's declared
        primary key with every column as a tie-break, or, for a table with no primary key, in the sorted order of the
        rows' own encodings, duplicates kept.

    Left out: the added and edited columns, which a rebuild stamps with its own time, and the database-level version
    and fingerprint facts. Everything else counts, defs, maps and files included."""
    oHash = hashlib.sha256()
    oHash.update(b"homer-library-fingerprint-3\n")
    iRows = 0
    # WHICH PART CHANGED (30 November 2026, a learning from ChatGPT's report on SQLite packages, which suggested sqldiff
    # to see why a fingerprint changed): the same bytes also go to one small hash per part -- the schema, and each
    # table -- so a CHANGED database names what changed. The fingerprint itself is unchanged by this.
    dParts = {}
    def part(sPart, binData):
        dParts.setdefault(sPart, hashlib.sha256()).update(binData)
    oDb = sqlite3.connect("file:%s?mode=ro" % sDb.replace("\\", "/"), uri=True)
    # TEXT AS TEXT, BLOBS AS BYTES: text that is not valid UTF-8 is kept byte for byte rather than failing the read.
    oDb.text_factory = lambda binText: binText.decode("utf-8", "surrogateescape")
    try:
        setSkipped = skippedTables(oDb)
        setVirtual = set()
        lSchema = []
        for sType, sName, sSql in oDb.execute("SELECT type, name, coalesce(sql, '') FROM sqlite_master"):
            if sName.startswith("sqlite_") or (sName in setSkipped and not re.match(r"(?is)\s*CREATE\s+VIRTUAL\s+TABLE", sSql)): continue
            if re.match(r"(?is)\s*CREATE\s+VIRTUAL\s+TABLE", sSql): setVirtual.add(sName)
            if not sSql: continue
            lSchema.append((sType, sName, re.sub(r"\s+", " ", sSql).strip()))
        for sType, sName, sSql in sorted(lSchema):
            oHash.update(b"S" + encodeValue(sType) + encodeValue(sName) + encodeValue(sSql))
            part("schema", b"S" + encodeValue(sType) + encodeValue(sName) + encodeValue(sSql))
        lsTables = sorted(t[1] for t in lSchema if t[0] == "table" and t[1] not in setVirtual and t[1] not in setSkipped)
        for sTable in lsTables:
            sQuoted = '"%s"' % sTable.replace('"', '""')
            lInfo = [(r[1], r[5]) for r in oDb.execute("PRAGMA table_xinfo(%s)" % sQuoted)]
            lsColumns = [sName for sName, iPk in lInfo if sName not in lsStampColumns]
            lsKeys = [sName for sName, iPk in sorted((t for t in lInfo if t[1]), key=lambda t: t[1])]
            # FORMAT 3 (30 November 2026): defs and maps are known by their prime, and their ids are only the order
            # rows were added in, so a fact written again after a rebuild, with a new id, is the same fact. Their id
            # is left out and their rows are sorted by their own encodings.
            if sTable in lsPrimeTables:
                lsColumns = [c for c in lsColumns if c not in lsKeys]
                lsKeys = []
            oHash.update(b"T" + encodeValue(sTable) + encodeValue(",".join(lsColumns)))
            part(sTable, b"T" + encodeValue(",".join(lsColumns)))
            sSelect = "SELECT %s FROM %s" % (", ".join('"%s"' % c.replace('"', '""') for c in lsColumns), sQuoted)
            bSorted = bool(lsKeys)
            if bSorted: sSelect += " ORDER BY " + ", ".join('"%s"' % c.replace('"', '""') for c in lsKeys + [c for c in lsColumns if c not in lsKeys])
            lEncoded = []
            for tRow in oDb.execute(sSelect):
                if sTable == "defs" and isDatabaseFact(sTable, dict(zip(lsColumns, tRow))): continue
                binRow = b"R" + b"".join(encodeValue(v) for v in tRow)
                if bSorted: oHash.update(binRow); part(sTable, binRow)
                else: lEncoded.append(binRow)
                iRows += 1
            for binRow in sorted(lEncoded): oHash.update(binRow); part(sTable, binRow)
    finally:
        oDb.close()
    global dLastParts
    dLastParts = dict((k, v.hexdigest()[:12]) for k, v in dParts.items())
    return oHash.hexdigest(), iRows


dLastParts = {}


def partsText(dParts):
    """The part hashes as one cache value: name:hash pairs, comma-separated, in lowercase order."""
    return ",".join("%s:%s" % (k, dParts[k]) for k in sorted(dParts, key=str.lower))


def changedParts(sOld, dNew):
    """The parts whose hash differs from the cached text, as "schema, table x (new), table y (gone)"."""
    dOld = dict(t.split(":", 1) for t in sOld.split(",") if ":" in t)
    lsOut = []
    for sPart in sorted(set(dOld) | set(dNew), key=str.lower):
        if dOld.get(sPart) == dNew.get(sPart): continue
        sLabel = sPart if sPart == "schema" else "table " + sPart
        lsOut.append(sLabel + (" (new)" if sPart not in dOld else " (gone)" if sPart not in dNew else ""))
    return ", ".join(lsOut)


def readFacts(sDb):
    """The standard facts a database's defs table carries: a row with no table named, whose field is a fact's name and
    whose value is the fact. Returns {name: value}."""
    dFacts = {}
    oDb = sqlite3.connect("file:%s?mode=ro" % sDb.replace("\\", "/"), uri=True)
    try:
        lsNames = lsFactNames + lsVolatileFacts
        sMarks = ", ".join("?" * len(lsNames))
        for sFld, sVal in oDb.execute("SELECT fld, val FROM defs WHERE coalesce(tbl, '') IN ('', '*') AND fld IN (%s) AND coalesce(val, '') <> ''" % sMarks, lsNames):
            dFacts.setdefault(sFld, sVal)
    except sqlite3.Error as oError:
        log("facts could not be read from %s: %s" % (sDb, oError))
    finally:
        oDb.close()
    return dFacts


def zipDatabase(sDb, sZip):
    """The asset: one zip holding the .db alone, its date fixed so the same database makes the same zip."""
    os.makedirs(os.path.dirname(sZip), exist_ok=True)
    sTemporary = sZip + ".building"
    oInfo = zipfile.ZipInfo(os.path.basename(sDb), (2026, 1, 1, 0, 0, 0))
    oInfo.compress_type = zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(sTemporary, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as oZip:
        with oZip.open(oInfo, "w", force_zip64=True) as oOut, open(sDb, "rb") as oIn:
            for binChunk in iter(lambda: oIn.read(1024 * 1024), b""): oOut.write(binChunk)
    os.replace(sTemporary, sZip)
    return os.path.getsize(sZip), fileSha256(sZip)


lsApprovalKeys = ["approved", "approvedBy", "scope", "terms"]
lsConfigFacts = ["license", "licenseUrl", "notice", "source", "sourceUrl"]
sRegistryFormat = "1"
# "global" too (30 November 2026): the registry's format line sits before any section, which the kit's InixCodec reads
# as a section named Global, so no database may take that name.
lsReservedNames = ["aux", "con", "global", "nul", "prn"] + ["com%d" % i for i in range(1, 10)] + ["lpt%d" % i for i in range(1, 10)]


def selfContainedProblems(sDb):
    """A full-text index whose text lives only inside itself (FTS5 with no content= option, or content='', or FTS3 and
    FTS4 tables without an external content table): the fingerprint hashes ordinary tables, not an index's own storage,
    so a change to that text could go unseen. Homer's homerFts builds external-content indexes, so a knowledge base
    built by the kit has none; this reports one that does (version 3, 29 November 2026, from ChatGPT's second review)."""
    lsProblems = []
    oDb = sqlite3.connect("file:%s?mode=ro" % sDb.replace("\\", "/"), uri=True)
    try:
        for sName, sSql in oDb.execute("SELECT name, coalesce(sql, '') FROM sqlite_master WHERE type = 'table'"):
            oVirtual = re.match(r"(?is)\s*CREATE\s+VIRTUAL\s+TABLE\s+.*?\bUSING\s+(fts[345])\s*\((.*)\)\s*$", sSql)
            if not oVirtual: continue
            oContent = re.search(r"(?is)\bcontent\s*=\s*['\"]?([^'\",)]*)", oVirtual.group(2))
            if not oContent or not oContent.group(1).strip():
                lsProblems.append("full-text index %s keeps its text only inside itself" % sName)
    finally:
        oDb.close()
    return lsProblems


def portabilityProblems(sDb):
    """A published database must open in any SQLite reader with no extension (30 November 2026, a learning from
    ChatGPT's report on SQLite packages: "avoid embedding references to a native-only function in the schema of a
    portable database unless every intended reader can supply it"). Two checks: every virtual table uses a module
    SQLite carries itself (FTS3, FTS4, FTS5 or R*Tree, not spellfix1, vec0 or a CSV module), and every view can be
    prepared here, so none calls a function only an extension supplies."""
    lsProblems = []
    oDb = sqlite3.connect("file:%s?mode=ro" % sDb.replace("\\", "/"), uri=True)
    try:
        for sName, sSql in oDb.execute("SELECT name, coalesce(sql, '') FROM sqlite_master WHERE type = 'table'"):
            oVirtual = re.match(r"(?is)\s*CREATE\s+VIRTUAL\s+TABLE\s+.*?\bUSING\s+([A-Za-z0-9_]+)", sSql)
            if oVirtual and oVirtual.group(1).lower() not in lsBuiltInModules:
                lsProblems.append("table %s needs the SQLite extension %s, which other readers may lack" % (sName, oVirtual.group(1)))
        for (sName,) in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'view'").fetchall():
            try: oDb.execute('SELECT * FROM "%s" LIMIT 0' % sName.replace('"', '""')).fetchall()
            except sqlite3.Error as oError: lsProblems.append("view %s does not open in plain SQLite: %s" % (sName, oError))
    finally:
        oDb.close()
    return lsProblems


lsBuiltInModules = ["fts3", "fts4", "fts5", "fts5vocab", "rtree", "rtree_i32"]


def readinessProblems(sName, dConfig, dFacts, lsAllNames, sDb):
    """Why a database may not be published yet, or an empty list: a safe identity, the facts, Jamal's approval, and a
    fingerprint that can see all of its content. A measure reports these; publishing (cycle 3) will refuse on them."""
    lsProblems = []
    # THE FOLDER NAME IS THE PERMANENT IDENTITY (agreed in round 2): letters, digits, hyphen and underscore, starting
    # with a letter, no Windows device name, and no other database differing only in case.
    if not re.match(r"^[A-Za-z][A-Za-z0-9_-]{0,63}$", sName) or sName.lower() in lsReservedNames: lsProblems.append("its name is not a safe identity")
    if sum(1 for s in lsAllNames if s.lower() == sName.lower()) > 1: lsProblems.append("another database differs from it only in case")
    lsLacking = [s for s in lsRequiredFacts if s not in dFacts]
    if lsLacking: lsProblems.append("lacks the facts " + ", ".join(lsLacking))
    if dConfig.get("sidelined"): lsProblems.append("sidelined: " + dConfig["sidelined"])
    lsUnapproved = [s for s in lsApprovalKeys if not dConfig.get(s)]
    if lsUnapproved: lsProblems.append("lacks the approval keys " + ", ".join(lsUnapproved))
    elif not re.match(r"^\d{4}-\d{2}-\d{2}$", dConfig.get("approved", "")): lsProblems.append("its approved= is not a date")
    lsProblems.extend(selfContainedProblems(sDb))
    lsProblems.extend(portabilityProblems(sDb))
    return lsProblems


def versionKey(sVersion):
    """A version as numbers, for comparing: 2026.11.30.1 becomes (2026, 11, 30, 1); a version that does not parse is lowest."""
    try: return tuple(int(s) for s in (sVersion or "").split("."))
    except ValueError: return ()


def stampVersion(sDb, sVersion):
    """Writes the database-level version fact into the database, replacing any earlier one, in one transaction, leaving
    the file in DELETE journal mode with no side files, so the copy Setup packs and the copy published are the same."""
    oDb = sqlite3.connect(sDb)
    try:
        oDb.execute("PRAGMA journal_mode = DELETE")
        oDb.execute("BEGIN")
        oDb.execute("DELETE FROM defs WHERE fld = 'version' AND coalesce(tbl, '') IN ('', '*')")
        oDb.execute("INSERT INTO defs (src, tbl, fld, val) VALUES ('facts', NULL, 'version', ?)", (sVersion,))
        oDb.commit()
    finally:
        oDb.close()
    return True


def isApproved(dConfig):
    """True when an entry carries all four approval keys and is not sidelined."""
    return all(dConfig.get(s) for s in lsApprovalKeys) and not dConfig.get("sidelined")


def stampFacts(sDb, dFacts):
    """Writes the facts given into the database as database-level defs rows, in one transaction, in DELETE journal
    mode. Used for the facts an approved entry declares in the app's Library.inix and its database lacks: a builder
    that writes its own facts (WCAG's) keeps them, and one that does not is given them here, so every published
    database carries its license and source inside it."""
    oDb = sqlite3.connect(sDb)
    try:
        oDb.execute("PRAGMA journal_mode = DELETE")
        oDb.execute("BEGIN")
        for sName, sValue in sorted(dFacts.items()):
            oDb.execute("DELETE FROM defs WHERE fld = ? AND coalesce(tbl, '') IN ('', '*')", (sName,))
            oDb.execute("INSERT INTO defs (src, tbl, fld, val) VALUES ('facts', NULL, ?, ?)", (sName, sValue))
        oDb.commit()
    finally:
        oDb.close()
    return len(dFacts)


def prepare(sName, sDb, sFingerprint, dFacts, dRecord, sWork):
    """THE PREPARED COPY (cycle 2, 30 November 2026, as DbDoLibrary_Claude3.md agreed). For a database that is ready but
    for its version, before Setup is built: keep its version when its fingerprint matches the release record and the
    database already carries that version; otherwise issue a version higher than any issued before, withdrawn ones
    included, and stamp it in. Then freeze the database's and the zip's hashes in the record, so the release step
    publishes exactly the bytes Setup ships. A rebuild that drops the version but keeps the records gets its version written
    back, and a new fingerprint format is a new baseline, never a new version. Returns (version, record entry, what happened)."""
    sFact = dFacts.get("version", "")
    if dRecord.get("version") and dRecord.get("fingerprintFormat", "2") != sFingerprintFormat and sFact == dRecord["version"]:
        # A NEW FINGERPRINT FORMAT IS A REBASELINE, NOT A NEW VERSION (as agreed in round 2): the old fingerprint cannot
        # be compared, so the version stays and the record takes the new fingerprint.
        iZipBytes, sZipSha = zipDatabase(sDb, os.path.join(sWork, sName + ".zip"))
        dEntry = dict(dRecord, fingerprint=sFingerprint, fingerprintFormat=sFingerprintFormat, dbSha256=fileSha256(sDb),
                      dbSize=str(os.path.getsize(sDb)), zipSha256=sZipSha, zipSize=str(iZipBytes),
                      prepared=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        return sFact, dEntry, "version %s kept; fingerprint format %s taken as its new baseline" % (sFact, sFingerprintFormat)
    if dRecord.get("fingerprint") == sFingerprint and dRecord.get("version") and dRecord.get("version") == sFact:
        # THE SAME RECORDS, PERHAPS NOT THE SAME BYTES: a build's own repairs may rewrite the file without changing a
        # record, so the frozen hashes follow the bytes Setup is about to ship, and the version stays.
        sDbSha = fileSha256(sDb)
        if sDbSha == dRecord.get("dbSha256"): return sFact, dRecord, "prepared before, version %s" % sFact
        iZipBytes, sZipSha = zipDatabase(sDb, os.path.join(sWork, sName + ".zip"))
        dEntry = dict(dRecord, dbSha256=sDbSha, dbSize=str(os.path.getsize(sDb)), zipSha256=sZipSha, zipSize=str(iZipBytes),
                      prepared=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        return sFact, dEntry, "version %s kept; its file was rewritten with the same records, so its hashes were frozen again" % sFact
    if dRecord.get("fingerprint") == sFingerprint and dRecord.get("version"):
        # A REBUILD DROPPED THE VERSION, NOT THE RECORDS: the builder wrote a fresh file with the same records, so the
        # version issued for them is written back, and no new version is issued.
        stampVersion(sDb, dRecord["version"])
        iZipBytes, sZipSha = zipDatabase(sDb, os.path.join(sWork, sName + ".zip"))
        dEntry = dict(dRecord, dbSha256=fileSha256(sDb), dbSize=str(os.path.getsize(sDb)), zipSha256=sZipSha, zipSize=str(iZipBytes),
                      prepared=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        return dRecord["version"], dEntry, "version %s written back after a rebuild with the same records" % dRecord["version"]
    sHighest = max([dRecord.get("highest", ""), dRecord.get("version", ""), sFact], key=versionKey)
    sVersion = nextVersion(sHighest)
    while versionKey(sVersion) <= versionKey(sHighest): sVersion = nextVersion(sVersion)
    stampVersion(sDb, sVersion)
    iZipBytes, sZipSha = zipDatabase(sDb, os.path.join(sWork, sName + ".zip"))
    dEntry = {"version": sVersion, "highest": sVersion, "fingerprint": sFingerprint, "fingerprintFormat": sFingerprintFormat, "dbSha256": fileSha256(sDb),
              "dbSize": str(os.path.getsize(sDb)), "zipSha256": sZipSha, "zipSize": str(iZipBytes),
              "prepared": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "state": "prepared"}
    return sVersion, dEntry, "PREPARED as version %s, stamped into the database before Setup is built" % sVersion


def nextVersion(sOld):
    """Today's version: yyyy.m.d.n, n counting the versions made today."""
    oToday = datetime.date.today()
    sDay = "%d.%d.%d" % (oToday.year, oToday.month, oToday.day)
    oOld = re.match(r"^(\d+\.\d+\.\d+)\.(\d+)$", sOld or "")
    if oOld and oOld.group(1) == sDay: return "%s.%d" % (sDay, int(oOld.group(2)) + 1)
    return sDay + ".1"


# ---- publishing (cycle 4, 30 November 2026) ------------------------------------------------------------------------

def setupDisagreements(sRoot, sApp, lSections):
    """Where the app's Setup and Library.inix disagree about which databases Setup carries (30 November 2026). ship=yes
    says Setup carries a database; a database whose folder the Setup script's templates line excludes is library only.
    The two are written by hand in two files, so the measure compares them on every build. Answers a list of lines."""
    sIss = os.path.join(sRoot, "%s_setup.iss" % sApp)
    if not os.path.isfile(sIss): return []
    setExcluded = set()
    for sLine in io.open(sIss, "rb").read().decode("utf-8-sig", "replace").splitlines():
        oLine = re.match(r'(?i)\s*Source:\s*"templates\\\*".*?Excludes:\s*"([^"]*)"', sLine)
        if oLine:
            for sPart in oLine.group(1).split(","):
                sPart = sPart.strip()
                if sPart.startswith("\\"): setExcluded.add(sPart[1:].lower())
    lsOut = []
    for sName, dConfig in lSections:
        bShip = dConfig.get("ship", "").lower() == "yes"
        bExcluded = sName.lower() in setExcluded
        if bShip and bExcluded: lsOut.append("%s says ship=yes, but %s_setup.iss leaves it out" % (sName, sApp))
        elif not bShip and not bExcluded and os.path.isdir(os.path.join(sRoot, "templates", sName)):
            lsOut.append("%s is library only (ship is not yes), but %s_setup.iss still carries it" % (sName, sApp))
    return lsOut


def readGlobals(sPath):
    """The keys an .inix file gives before its first section: {key: value}."""
    dGlobals = {}
    if not os.path.isfile(sPath): return dGlobals
    for sLine in io.open(sPath, "rb").read().decode("utf-8-sig", "replace").splitlines():
        sTrim = sLine.strip()
        if sTrim.startswith("["): break
        if not sTrim or sTrim.startswith((";", "#")) or "=" not in sTrim: continue
        sKey, sValue = sTrim.split("=", 1)
        dGlobals[sKey.strip().lower()] = sValue.strip()
    return dGlobals


def runGh(lsArgs, bWrite, sMode, iTimeout=1800):
    """One gh command, logged with its exit code and output. In a dry run a command that would change anything on
    GitHub is logged as what would run, and not run; one that only reads is run, so the dry run sees GitHub as it is."""
    import subprocess
    sLine = "gh " + " ".join(('"%s"' % s if (" " in s or not s) else s) for s in lsArgs)
    if bWrite and sMode == "dry":
        log("DRY would run: " + sLine)
        return 0, "", ""
    log("RUN " + sLine)
    try:
        oDone = subprocess.run(["gh"] + lsArgs, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=iTimeout)
    except FileNotFoundError:
        log("EXIT none: gh is not installed or not on the PATH")
        return 127, "", "gh is not installed"
    except subprocess.TimeoutExpired:
        log("EXIT none: no answer in %d seconds" % iTimeout)
        return 124, "", "no answer in %d seconds" % iTimeout
    log("EXIT %d; output %s; errors %s" % (oDone.returncode, (oDone.stdout or "").strip()[:2000], (oDone.stderr or "").strip()[:2000]))
    return oDone.returncode, oDone.stdout or "", oDone.stderr or ""


def anonymousSha256(sUrl, iTries=6):
    """The SHA-256 of what anyone, signed in or not, downloads from sUrl; "" when it cannot be had. Retried for about a
    minute, since a just-published asset can take a moment to be served."""
    import urllib.request
    for iTry in range(1, iTries + 1):
        try:
            oRequest = urllib.request.Request(sUrl, headers={"User-Agent": "Homer-publishLibrary"})
            oHash = hashlib.sha256()
            with urllib.request.urlopen(oRequest, timeout=120) as oResponse:
                for binChunk in iter(lambda: oResponse.read(1024 * 1024), b""): oHash.update(binChunk)
            return oHash.hexdigest()
        except Exception as oError:
            log("ANONYMOUS try %d of %d for %s: %s" % (iTry, iTries, sUrl, oError))
            time.sleep(10)
    return ""


def registryText(sApp, lEntries):
    """The registry as published: its format, then each database's section, in lowercase name order."""
    lsLines = ["; The %s library's registry: the public databases %s can install, update and reinstall." % (sApp, sApp),
               "; Written by publishLibrary %s. Each url is a GitHub release asset checked after it was published." % datetime.date.today().isoformat(),
               "format=%s" % sRegistryFormat, "app=%s" % sApp, ""]
    for sName, lPairs in sorted(lEntries, key=lambda t: t[0].lower()):
        lsLines.append("[%s]" % sName)
        lsLines.extend("%s=%s" % (k, v) for k, v in lPairs if v != "")
        lsLines.append("")
    return "\r\n".join(lsLines)


# THE FILE FACTS of a published database: fixed by its release, never taken from the settings for a kept version.
lsFileFacts = ("version", "url", "size", "sha256", "dbSize", "dbSha256")


def registryBody(sText):
    """The registry's meaning: its lines without comments or blanks, so two copies written on different days compare equal."""
    return [s.strip() for s in (sText or "").splitlines() if s.strip() and not s.strip().startswith(";")]


def capabilities(sDb):
    """WHAT A DATABASE HOLDS AND DOES, FOR THE FRONT PAGE (kit 1.424.0, 8 December 2026, Jamal: "Does DbDo library list
    all the latest files, their counts, and output capabilities?"). Read from the database itself, so the page never
    disagrees with it: its records and tables (DbDo's own defs, maps and files tables, SQLite's and the search indexes'
    tables left out), whether it is searched by full text, and what it carries -- its views, its reports (its carried
    Report-<Name>.md files, one report each since 11 December 2026, or the sections of an older report.inix), its saved searches and scripts (.sql, .dbdo and .js), and among the scripts its
    statistics and graphics examples. Answers {} when the file cannot be read, and the page then gives only the rest."""
    dCaps = {}
    if not sDb or not os.path.isfile(sDb): return dCaps
    try:
        oDb = sqlite3.connect("file:%s?mode=ro" % sDb.replace("\\", "/"), uri=True)
        try:
            lRows = oDb.execute("SELECT type, name, coalesce(sql, '') FROM sqlite_master WHERE type IN ('table', 'view')").fetchall()
            lsFts = [n for t, n, q in lRows if t == "table" and re.search(r"(?i)\bUSING\s+fts[345]", q)]
            lsShadow = set(n for n in (r[1] for r in lRows) for f in lsFts if n != f and n.startswith(f + "_"))
            lsTables = [n for t, n, q in lRows if t == "table" and not n.startswith("sqlite_") and n not in lsFts and n not in lsShadow
                        and n.lower() not in ("defs", "maps", "files")]
            dCaps["tables"] = len(lsTables)
            dCaps["records"] = sum(oDb.execute('SELECT count(*) FROM "%s"' % n).fetchone()[0] for n in lsTables)
            dCaps["search"] = bool(lsFts)
            dCaps["views"] = len([n for t, n, q in lRows if t == "view" and n.lower().startswith("view_")])
            lsFiles = []
            if "files" in [r[1] for r in lRows if r[0] == "table"]:
                lsFiles = oDb.execute("SELECT name, coalesce(content, '') FROM files").fetchall()
            sReport = "".join(c for n, c in lsFiles if n.lower() == "report.inix")
            # REPORTS ARE Report-<Name>.md FILES (30 December 2026). DbDo's reports became single Markdown files on 11
            # December, but this still counted only report.inix, so the library page said "0 reports" of 43 databases
            # that carry 68.
            dCaps["reports"] = (len(re.findall(r"(?m)^\s*\[[^\]]+\]\s*$", sReport))
                                + len([n for n, c in lsFiles if re.match(r"(?i)^report-.+\.md$", n.replace("\\", "/").split("/")[-1])]))
            lsScripts = [n for n, c in lsFiles if n.lower().endswith((".sql", ".dbdo", ".js"))]
            dCaps["statistics"] = len([n for n in lsScripts if n.lower().startswith("statistics-")])
            dCaps["graphics"] = len([n for n in lsScripts if n.lower().startswith("graphics-")])
            dCaps["scripts"] = len(lsScripts) - dCaps["statistics"] - dCaps["graphics"]
        finally:
            oDb.close()
    except Exception as oError:
        log("CAPABILITIES %s could not be read: %s" % (sDb, oError))
        return {}
    return dCaps


def capabilitiesText(dCaps):
    """The capabilities as the page says them: "12,345 records in 4 tables, searched by full text; 7 views, 2 reports,
    5 saved searches and scripts, and statistics and graphics examples"."""
    if not dCaps: return ""
    sText = "%s in %s" % (countNoun(dCaps["records"], "record").replace(str(dCaps["records"]), "{:,}".format(dCaps["records"]), 1),
                          countNoun(dCaps["tables"], "table"))
    if dCaps["search"]: sText += ", searched by full text"
    lsHas = []
    if dCaps["views"]: lsHas.append(countNoun(dCaps["views"], "view"))
    if dCaps["reports"]: lsHas.append(countNoun(dCaps["reports"], "report"))
    if dCaps["scripts"]: lsHas.append(countNoun(dCaps["scripts"], "saved search or script", "saved searches and scripts"))
    if dCaps["statistics"] and dCaps["graphics"]: lsHas.append("statistics and graphics examples")
    elif dCaps["statistics"]: lsHas.append("a statistics example")
    elif dCaps["graphics"]: lsHas.append("a graphics example")
    if lsHas: sText += "; " + (", ".join(lsHas[:-1]) + (", and " if len(lsHas) > 2 else " and ") + lsHas[-1] if len(lsHas) > 1 else lsHas[0])
    return sText


def readmeText(sApp, lEntries, dGlobals, sRoot=""):
    """THE LIBRARY'S FRONT PAGE (30 November 2026, Jamal: "Are the existing extras mentioned, a hotkey away from the
    DbDoLibrary site?"). The repository's README lists every database in the registry, in three groups -- those the
    app's installer carries, the recommended ones, and the extras -- each with its sentence, its download's size, its
    license and its source, so a person browsing the site learns what each holds and how to get it. readmeIntro= at
    the top of configs\\Library.inix is the paragraph that says how; the rest is written from the registry, so the page
    never disagrees with the list the app reads. Written in Markdown, which GitHub shows as the repository's page."""
    def item(sName, dEntry):
        iSize = int(dEntry.get("size", "0") or 0)
        sSize = ("%.1f MB" % (iSize / 1e6)) if iSize >= 1000000 else ("%d KB" % max(1, round(iSize / 1e3)))
        lsFacts = ["%s download" % sSize, "version %s" % dEntry.get("version", "")]
        if dEntry.get("license"):
            lsFacts.append("license: [%s](%s)" % (dEntry["license"], dEntry["licenseUrl"]) if dEntry.get("licenseUrl") else "license: %s" % dEntry["license"])
        if dEntry.get("source"):
            lsFacts.append("source: [%s](%s)" % (dEntry["source"], dEntry["sourceUrl"]) if dEntry.get("sourceUrl") else "source: %s" % dEntry["source"])
        sSummary = dEntry.get("summary", "").strip()
        sCaps = capabilitiesText(capabilities(os.path.join(sRoot, "templates", sName, sName + ".db"))) if sRoot else ""
        sLine = "- **%s** -- %s (%s)" % (sName, sSummary or dEntry.get("title", sName), "; ".join(lsFacts))
        # WHAT IT HOLDS AND DOES, on a line of its own under the item, so the facts above stay short (kit 1.424.0).
        return sLine + ("\r\n  " + sCaps[:1].upper() + sCaps[1:] + "." if sCaps else "")
    lShip, lRecommended, lExtra = [], [], []
    for sName, lPairs in sorted(lEntries, key=lambda t: t[0].lower()):
        dEntry = dict(lPairs)
        if dEntry.get("ship", "").lower() == "yes": lShip.append(item(sName, dEntry))
        elif dEntry.get("offer", "").lower() == "extra": lExtra.append(item(sName, dEntry))
        else: lRecommended.append(item(sName, dEntry))
    lsLines = ["# %s Library" % sApp, "",
               dGlobals.get("readmeintro", "") or ("The public databases %s can install from its library. Each is one SQLite file, published as a release of this repository and listed in library.inix, which %s reads." % (sApp, sApp)),
               ""]
    for sHeading, lItems in (("Comes with %s" % sApp, lShip), ("Recommended", lRecommended), ("Extras", lExtra)):
        if not lItems: continue
        lsLines += ["## %s (%d)" % (sHeading, len(lItems)), ""] + lItems + [""]
    lsLines += ["This page is written by %s's build from the same list the app reads, so the two always agree." % sApp, ""]
    return "\r\n".join(lsLines)


def commitText(sRepo, sMode, sWork, sPath, sText, sMessage):
    """Commits one text file to the repository when it reads differently from the copy there; answers True when done or
    not needed."""
    import base64, json
    sSha, sThere = "", None
    iCode, sOut, sErr = runGh(["api", "repos/%s/contents/%s" % (sRepo, sPath)], False, sMode, 120)
    if iCode == 0:
        try:
            dFile = json.loads(sOut)
            sSha = dFile.get("sha", "")
            sThere = base64.b64decode(dFile.get("content", "")).decode("utf-8-sig", "replace")
        except (ValueError, TypeError): pass
    if sThere is not None and sThere.replace("\r\n", "\n").strip() == sText.replace("\r\n", "\n").strip():
        log("%s on GitHub already reads this way; not committed" % sPath); return True
    dBody = {"message": sMessage, "content": base64.b64encode(("\ufeff" + sText).encode("utf-8")).decode("ascii")}
    if sSha: dBody["sha"] = sSha
    sBody = os.path.join(sWork, sPath.replace("/", "-") + "-commit.json")
    with io.open(sBody, "w", encoding="utf-8") as fBody: json.dump(dBody, fBody)
    iCode, sOut, sErr = runGh(["api", "-X", "PUT", "repos/%s/contents/%s" % (sRepo, sPath), "--input", sBody], True, sMode, 300)
    if iCode != 0: say("Library: %s could not be committed: %s" % (sPath, sErr.strip())); return False
    log("%s %s" % (sPath, "would be committed" if sMode == "dry" else "committed")); return True


def publish(sRoot, sApp, lPreview, dReady, dRecords, dGlobals):
    """Publishes the prepared databases the settings allow, then the registry of every published one.

    THE ORDER, as agreed in DbDoLibrary_Claude3.md: for each database, a draft release holding <Name>.zip; its digest
    checked against the hash frozen when Setup was built; the release published; the asset downloaded by no one in
    particular, signed out, and checked again; and only when every database is done, one commit of library.inix. A
    database already published at its version is kept as it is. Nothing published is ever replaced: a correction is a
    higher version.

    SETTINGS, from the top of configs\\Library.inix: publishing=dry (the default; reads GitHub, logs every change it
    would make, makes none), pilot (only the databases pilot= names), or all; repository= the owner/name of the
    library repository. Answers 0 when everything it set out to do was done, else 1."""
    import base64, json
    sMode = dGlobals.get("publishing", "dry").lower()
    if sMode not in ("dry", "pilot", "all"): sMode = "dry"
    sRepo = dGlobals.get("repository", "JamalMazrui/%sLibrary" % sApp)
    lsPilot = [s.strip().lower() for s in dGlobals.get("pilot", "").split(",") if s.strip()]
    say("Library: publishing to %s, mode %s%s." % (sRepo, sMode, (", pilot " + ", ".join(lsPilot)) if sMode == "pilot" else ""))
    if sMode == "dry": say("Library: a dry run reads GitHub and logs each change it would make; it makes none.")
    iCode, sOut, sErr = runGh(["--version"], False, sMode, 60)
    if iCode != 0: say("Library: gh, GitHub's command-line tool, did not answer: %s" % (sErr.strip() or "exit %d" % iCode)); return 1
    iCode, sOut, sErr = runGh(["auth", "status"], False, sMode, 60)
    if iCode != 0: say("Library: gh is not signed in to GitHub; nothing was published."); return 1
    iCode, sOut, sErr = runGh(["repo", "view", sRepo, "--json", "name,visibility,defaultBranchRef"], False, sMode, 120)
    bRepo = iCode == 0
    if not bRepo:
        say("Library: %s does not exist yet; %s." % (sRepo, "a dry run would create it, public" if sMode == "dry" else "creating it, public"))
        iCode, sOut, sErr = runGh(["repo", "create", sRepo, "--public", "--add-readme", "--description",
                                   "Public databases for %s, offered through its library: each a release of one zip, listed in library.inix." % sApp], True, sMode, 300)
        if iCode != 0: say("Library: the repository could not be created: %s" % sErr.strip()); return 1
    else:
        try:
            dRepo = json.loads(sOut)
            if str(dRepo.get("visibility", "")).upper() != "PUBLIC":
                say("Library: %s is not public, so no one could download from it; nothing was published." % sRepo); return 1
        except ValueError: pass
    # THE REGISTRY NOW ON GITHUB: kept entries come from it, so a database published before is never lost from the list.
    dPublished, sRegistrySha, sGitHubText = {}, "", ""
    if bRepo:
        iCode, sOut, sErr = runGh(["api", "repos/%s/contents/library.inix" % sRepo], False, sMode, 120)
        if iCode == 0:
            try:
                dFile = json.loads(sOut)
                sRegistrySha = dFile.get("sha", "")
                sText = base64.b64decode(dFile.get("content", "")).decode("utf-8-sig", "replace")
                sGitHubText = sText
                sCurrent = None
                for sLine in sText.splitlines():
                    sTrim = sLine.strip()
                    oSection = re.match(r"^\[([^\]]+)\]$", sTrim)
                    if oSection: sCurrent = oSection.group(1); dPublished[sCurrent] = []; continue
                    if sCurrent and "=" in sTrim and not sTrim.startswith(";"):
                        sKey, sValue = sTrim.split("=", 1)
                        dPublished[sCurrent].append((sKey.strip(), sValue.strip()))
            except (ValueError, TypeError) as oError:
                log("the registry on GitHub could not be read: %s" % oError)
        log("registry on GitHub: %s" % (", ".join("%s %s" % (s, dict(l).get("version", "")) for s, l in sorted(dPublished.items())) or "none yet"))
    # A RENAMED DATABASE LEAVES THE LIST (17 December 2026): the registry kept every entry ever published, so BestBooks
    # stayed listed beside BestBooks2026, its new name, and the library offered both. An entry another one names as
    # formerly= is dropped from the list; its releases stay, so a copy installed under the old name still updates.
    setFormer = {sOld.strip().lower() for _, lPairs in lPreview for sOld in dict(lPairs).get("formerly", "").split(",") if sOld.strip()}
    for sGone in [s for s in dPublished if s.lower() in setFormer]: log("%s leaves the registry: a newer entry names it as its former name" % sGone)
    lEntries = [(s, l) for s, l in dPublished.items() if s.lower() not in setFormer]
    sWork = os.path.join(sRoot, "work", "library", "publish")
    os.makedirs(sWork, exist_ok=True)
    iPublished = iKept = iSkipped = iFailed = 0
    for sName, lPairs in lPreview:
        dEntry = dict(lPairs)
        sVersion = dEntry.get("version", "")
        if sMode == "pilot" and sName.lower() not in lsPilot: continue
        if dReady.get(sName):
            log("%s skipped: not ready: %s" % (sName, dReady[sName])); iSkipped += 1; continue
        dRecord = dRecords.get(sName, {})
        if dRecord.get("version") != sVersion:
            log("%s skipped: version %s is not the prepared one (%s)" % (sName, sVersion, dRecord.get("version", "none"))); iSkipped += 1; continue
        if dict(dPublished.get(sName, [])).get("version") == sVersion:
            # METADATA FOLLOWS THE SETTINGS (30 November 2026): a kept database keeps its published file facts (url, sizes,
            # hashes, version), but its words and choices (title, summary, ship, offer, license, notice...) come from
            # configs\Library.inix now, so trimming the shipped set or rewording a summary needs no new version.
            dOld = dict(dPublished.get(sName, []))
            lFresh = [(k, dOld[k] if k in lsFileFacts and k in dOld else v) for k, v in lPairs if k not in ("fingerprint", "fingerprintFormat")]
            if lFresh != [t for t in dPublished.get(sName, []) if t[1] != ""]: log("%s: its registry words or choices changed; they are refreshed" % sName)
            lEntries = [(s, l) for s, l in lEntries if s.lower() != sName.lower()] + [(sName, lFresh)]
            log("%s kept: version %s is already published" % (sName, sVersion)); iKept += 1; continue
        sTag = "%s-%s" % (sName, sVersion)
        sDb = os.path.join(sRoot, "templates", sName, sName + ".db")
        sZip = os.path.join(sWork, sName + ".zip")
        if os.path.isfile(sZip): os.remove(sZip)
        iZipBytes, sZipSha = zipDatabase(sDb, sZip)
        if sZipSha != dRecord.get("zipSha256") or fileSha256(sDb) != dRecord.get("dbSha256"):
            say("Library: %s was not published: its file changed after Setup was built, so it is not the copy Setup ships." % sName)
            iFailed += 1; continue
        sNotes = os.path.join(sWork, sName + "-notes.md")
        with io.open(sNotes, "w", encoding="utf-8", newline="\r\n") as fNotes:
            fNotes.write("%s, version %s.\n\n%s\n\n" % (dEntry.get("title", sName), sVersion, dEntry.get("summary", "")))
            for sKey, sLabel in (("license", "License"), ("source", "Source"), ("notice", "Notice")):
                if dEntry.get(sKey): fNotes.write("%s: %s\n\n" % (sLabel, dEntry[sKey]))
            fNotes.write("Install it from %s's library. This release holds one file, %s.zip, which holds %s.db.\n" % (sApp, sName, sName))
        iCode, sOut, sErr = runGh(["release", "view", sTag, "--repo", sRepo, "--json", "isDraft,assets"], False, sMode, 120) if bRepo else (1, "", "")
        dRelease = {}
        if iCode == 0:
            try: dRelease = json.loads(sOut)
            except ValueError: dRelease = {}
            if dRelease.get("isDraft"):
                log("%s: a draft %s was left by an earlier run; it is deleted and made again" % (sName, sTag))
                runGh(["release", "delete", sTag, "--repo", sRepo, "--yes", "--cleanup-tag"], True, sMode, 300)
            else:
                say("Library: %s %s was published before but is not in the registry; it is checked and listed." % (sName, sVersion))
        if iCode != 0 or dRelease.get("isDraft"):
            iCode, sOut, sErr = runGh(["release", "create", sTag, sZip, "--repo", sRepo, "--draft", "--title", "%s %s" % (dEntry.get("title", sName), sVersion),
                                       "--notes-file", sNotes], True, sMode)
            if iCode != 0: say("Library: %s's draft release failed: %s" % (sName, sErr.strip())); iFailed += 1; continue
            # THE DRAFT'S ASSET, CHECKED BEFORE ANYONE CAN SEE IT: by GitHub's digest when gh gives it, else downloaded.
            if sMode != "dry":
                iCode, sOut, sErr = runGh(["release", "view", sTag, "--repo", sRepo, "--json", "assets"], False, sMode, 120)
                sDigest = ""
                try:
                    for dAsset in json.loads(sOut).get("assets", []):
                        if dAsset.get("name") == sName + ".zip": sDigest = str(dAsset.get("digest", "")).replace("sha256:", "")
                except ValueError: pass
                if not sDigest:
                    sCheck = os.path.join(sWork, "check")
                    if os.path.isdir(sCheck):
                        for sOld in os.listdir(sCheck): os.remove(os.path.join(sCheck, sOld))
                    runGh(["release", "download", sTag, "--repo", sRepo, "--pattern", sName + ".zip", "--dir", sCheck, "--clobber"], False, sMode)
                    sGot = os.path.join(sCheck, sName + ".zip")
                    sDigest = fileSha256(sGot) if os.path.isfile(sGot) else ""
                if sDigest != sZipSha:
                    say("Library: %s's draft asset does not match what was uploaded (%s); the draft is left for a look, unpublished." % (sName, sDigest or "no digest"))
                    iFailed += 1; continue
            iCode, sOut, sErr = runGh(["release", "edit", sTag, "--repo", sRepo, "--draft=false", "--latest=false"], True, sMode, 300)
            if iCode != 0: say("Library: %s's release could not be published: %s" % (sName, sErr.strip())); iFailed += 1; continue
        if sMode != "dry":
            sGotSha = anonymousSha256(dEntry["url"])
            if sGotSha != sZipSha:
                say("Library: %s is published, but a download signed out %s; it is left out of the registry." % (sName, "failed" if not sGotSha else "did not match"))
                iFailed += 1; continue
        log("%s %s: %s" % (sName, sVersion, "would be published" if sMode == "dry" else "published and checked signed out"))
        lEntries = [(s, l) for s, l in lEntries if s.lower() != sName.lower()] + [(sName, [t for t in lPairs if t[0] not in ("fingerprint", "fingerprintFormat")])]
        iPublished += 1
    sRegistry = registryText(sApp, lEntries)
    sRegistryCopy = os.path.join(sWork, "library.inix")
    with io.open(sRegistryCopy, "w", encoding="utf-8", newline="") as fCopy: fCopy.write(sRegistry)
    # COMMIT WHEN THE LIST READS DIFFERENTLY: a new version, or new words for a kept one. The comment lines carry a date,
    # so they are left out of the comparison; otherwise every run would commit.
    bChanged = registryBody(sRegistry) != registryBody(sGitHubText)
    log("registry %s the copy on GitHub" % ("differs from" if bChanged else "matches"))
    if iPublished or bChanged:
        # THE COMMIT'S BODY GOES IN A FILE (30 November 2026): the dry run's command line for 16 databases was already long,
        # and Windows refuses a command line over 32,767 characters, so the registry travels as --input, not as -f.
        dBody = {"message": ("library.inix: %s" if iPublished else "library.inix, words and choices: %s") % ", ".join("%s %s" % (s, dict(l).get("version", "")) for s, l in sorted(lEntries)),
                 "content": base64.b64encode(sRegistry.encode("utf-8")).decode("ascii")}
        if sRegistrySha: dBody["sha"] = sRegistrySha
        sBody = os.path.join(sWork, "library-commit.json")
        with io.open(sBody, "w", encoding="utf-8") as fBody: json.dump(dBody, fBody)
        iCode, sOut, sErr = runGh(["api", "-X", "PUT", "repos/%s/contents/library.inix" % sRepo, "--input", sBody], True, sMode, 300)
        if iCode != 0: say("Library: the registry could not be committed: %s" % sErr.strip()); iFailed += 1
    # THE FRONT PAGE, from the same entries: committed only when it reads differently, so a repeat run commits nothing.
    sReadme = readmeText(sApp, lEntries, dGlobals, sRoot)
    with io.open(os.path.join(sWork, "README.md"), "w", encoding="utf-8-sig", newline="") as fReadme: fReadme.write(sReadme)
    if not commitText(sRepo, sMode, sWork, "README.md", sReadme, "README.md: the databases of the library, from library.inix"): iFailed += 1
    say("Library: %s %s, %d kept, %d skipped, %d failed. Registry: %s" % (
        countNoun(iPublished, "database"), "would be published" if sMode == "dry" else "published", iKept, iSkipped, iFailed, os.path.relpath(sRegistryCopy, sRoot)))
    return 1 if iFailed else 0


def main():
    # A SWITCH IS A WORD AFTER A DASH OR SLASH, in any case (/publish, --publish); anything else is the folder.
    lsSwitches = [s.lower().lstrip("-/") for s in sys.argv[1:] if re.match(r"^(-{1,2}|/)[A-Za-z]+$", s) and not os.path.isdir(s)]
    lsArgs = [s for s in sys.argv[1:] if s.lower().lstrip("-/") not in lsSwitches]
    sRoot = os.path.abspath(lsArgs[0] if lsArgs else os.getcwd())
    sApp = os.path.basename(sRoot.rstrip("\\/")) or "App"
    sLogs = os.path.join(sRoot, "logs")
    os.makedirs(sLogs, exist_ok=True)
    sLogPath = os.path.join(sLogs, "%s-publishLibrary-%s.log" % (sApp, datetime.datetime.now().strftime("%Y%m%d-%H%M%S")))
    dState["fLog"] = io.open(sLogPath, "w", encoding="utf-8-sig", newline="")
    nStart = time.time()
    try:
        log("publishLibrary.py version 7; script %s" % os.path.abspath(__file__))
        log("Python %s at %s on %s; SQLite %s" % (platform.python_version(), sys.executable, platform.platform(), sqlite3.sqlite_version))
        log("working directory %s; command line %s" % (os.getcwd(), " ".join(sys.argv)))
        # --publish (cycle 4): the release step's last act. The measure runs first, exactly as in a build, so what is
        # published is what the measure says is ready and prepared; then publish() does what Library.inix allows.
        bPublish = "publish" in lsSwitches
        sConfig = os.path.join(sRoot, "configs", "Library.inix")
        lSections = readInix(sConfig)
        log("settings: project %s; app %s; configuration %s; %s" % (sRoot, sApp, sConfig, countNoun(len(lSections), "database")))
        if not lSections:
            say("Library: %s names no database, so nothing was measured." % os.path.relpath(sConfig, sRoot))
            return 1 if not os.path.isfile(sConfig) else 0
        sCache = os.path.join(sRoot, "data", "library.inix")
        # THE RELEASE RECORD (cycle 2): the prepared versions and their frozen hashes, kept apart from the measurement
        # cache, on this disk only. The release step will publish from it.
        sRecord = os.path.join(sRoot, "data", "libraryRelease.inix")
        dRecords = dict(readInix(sRecord))
        iPrepared = 0
        dCache = dict(readInix(sCache))
        sWork = os.path.join(sRoot, "work", "library")
        say("Library: measuring %s for the registry%s." % (countNoun(len(lSections), "database"), "" if bPublish else "; nothing is sent to GitHub"))
        dReady = {}
        lPreview, lCacheOut = [], []
        iChanged = iHeld = iNew = iMissing = iLacking = 0
        for iNumber, (sName, dConfig) in enumerate(sorted(lSections, key=lambda t: t[0].lower()), 1):
            sDb = os.path.join(sRoot, "templates", sName, sName + ".db")
            if not os.path.isfile(sDb):
                iMissing += 1
                log("%s: no database at %s" % (sName, sDb))
                say("  %s: not built here, so not measured." % sName)
                continue
            nOne = time.time()
            iDbBytes = os.path.getsize(sDb)
            # AN APPROVED ENTRY'S FACTS GO INTO ITS DATABASE FIRST (30 November 2026, Jamal approving every public
            # database), so the fingerprint below measures the database as it will ship.
            dFacts = readFacts(sDb)
            sFactsNote = ""
            # THE RELEASE STEP WRITES NOTHING INTO A DATABASE (cycle 4): Setup was built from these files, so --publish
            # only reads them; a database that would need a write is not the copy Setup ships, and is not published.
            if isApproved(dConfig) and not bPublish:
                dMissing = dict((s, dConfig[s]) for s in lsConfigFacts if dConfig.get(s) and s not in dFacts)
                if dMissing:
                    stampFacts(sDb, dMissing)
                    dFacts = readFacts(sDb)
                    sFactsNote = "; its facts from Library.inix written in: " + ", ".join(sorted(dMissing))
            sFingerprint, iRows = contentFingerprint(sDb)
            dOld = dCache.get(sName, {})
            sZip = os.path.join(sWork, sName + ".zip")
            # THE FINGERPRINT DECIDES, NOT THE ZIP: the work folder is emptied each session, so a zip being gone says
            # nothing; an unchanged fingerprint keeps the size and SHA-256 measured when it last changed.
            if dOld.get("fingerprint") and dOld.get("fingerprintFormat", "1") != sFingerprintFormat:
                # A NEW FINGERPRINT FORMAT IS NOT A NEW VERSION: the old value cannot be compared, so this run takes the
                # new one as its baseline and keeps the version, and the next run compares like with like.
                iZipBytes, sSha = zipDatabase(sDb, sZip)
                sVersion = dOld.get("version", "") or nextVersion("")
                sOutcome = "measured again with fingerprint format %s; the next build compares like with like" % sFingerprintFormat
                iNew += 1
            elif dOld.get("fingerprint") == sFingerprint and dOld.get("sha256"):
                iZipBytes, sSha = int(dOld.get("size", "0")), dOld["sha256"]
                sVersion = dOld.get("version", "")
                sOutcome = "unchanged since the last measure"
                iHeld += 1
            else:
                iZipBytes, sSha = zipDatabase(sDb, sZip)
                if dOld.get("fingerprint"):
                    sVersion = nextVersion(dOld.get("version", ""))
                    sOutcome = "CHANGED since the last measure" + ((" in " + changedParts(dOld["parts"], dLastParts)) if dOld.get("parts") else "")
                    iChanged += 1
                else:
                    sVersion = nextVersion("")
                    sOutcome = "measured for the first time"
                    iNew += 1
            sOutcome += sFactsNote
            lsLacking = readinessProblems(sName, dConfig, dFacts, [t[0] for t in lSections], sDb)
            # READY BUT FOR ITS VERSION: prepare it now, before Setup, and measure again what was stamped.
            if bPublish:
                dRecord = dRecords.get(sName, {})
                if dRecord and fileSha256(sDb) == dRecord.get("dbSha256"):
                    sVersion, iZipBytes, sSha, iDbBytes = dRecord["version"], int(dRecord["zipSize"]), dRecord["zipSha256"], os.path.getsize(sDb)
                elif not lsLacking or lsLacking == ["lacks the facts version"]:
                    lsLacking = [s for s in lsLacking if s != "lacks the facts version"] + ["it is not the copy prepared when Setup was built"]
            elif lsLacking == ["lacks the facts version"] or (not lsLacking and sName in dRecords):
                sVersion, dRecords[sName], sPrepared = prepare(sName, sDb, sFingerprint, dFacts, dRecords.get(sName, {}), sWork)
                dFacts = readFacts(sDb)
                iZipBytes, sSha = int(dRecords[sName]["zipSize"]), dRecords[sName]["zipSha256"]
                iDbBytes = os.path.getsize(sDb)
                sOutcome += "; " + sPrepared
                if sPrepared.startswith("PREPARED"): iPrepared += 1
                lsLacking = readinessProblems(sName, dConfig, dFacts, [t[0] for t in lSections], sDb)
            if lsLacking: iLacking += 1
            dReady[sName] = "; ".join(lsLacking) if lsLacking else ""
            log("%s: %s bytes, %s rows, fingerprint %s; zip %s bytes, sha256 %s; facts %s; lacking %s; %s; %.1f seconds" % (
                sName, "{:,}".format(iDbBytes), "{:,}".format(iRows), sFingerprint, "{:,}".format(iZipBytes), sSha,
                ", ".join("%s=%s" % t for t in sorted(dFacts.items())) or "none", "; ".join(lsLacking) or "nothing", sOutcome, time.time() - nOne))
            if iZipBytes > iMaxAssetBytes: say("  %s: its zip is 2 GiB or more, over GitHub's limit for one file; it cannot be published." % sName)
            # THE DATABASE'S SIZE, NOT ITS ZIP'S (21 December 2026, Jamal: the objection "was not to showing the size of a
            # db; it was also showing its size zipped, which ... added verbosity"). Both sizes stay in the log line above.
            say("  %d of %d, %s: %.1f MB, %s%s." % (iNumber, len(lSections), sName, iDbBytes / 1e6, sOutcome,
                "; not ready: " + "; ".join(lsLacking) if lsLacking else ""))
            sTag = "%s-%s" % (sName, sVersion)
            lPreview.append((sName, [("title", dConfig.get("title", sName)), ("kind", dConfig.get("kind", "")),
                                     ("offer", dConfig.get("offer", "extra")), ("ship", dConfig.get("ship", "")),
                                     ("summary", dConfig.get("summary", "")), ("version", sVersion), ("fingerprintFormat", sFingerprintFormat),
                                     ("fingerprint", sFingerprint), ("url", "https://github.com/%s/%sLibrary/releases/download/%s/%s.zip" % (dConfig.get("owner", "JamalMazrui"), sApp, sTag, sName)),
                                     ("size", str(iZipBytes)), ("sha256", sSha), ("dbSize", str(iDbBytes)),
                                     # THE DATABASE'S OWN HASH (30 November 2026, for the client of cycle 3): after the
                                     # zip is checked, DbDo checks the file it expands to; known for a prepared database.
                                     ("dbSha256", dRecords.get(sName, {}).get("dbSha256", "")),
                                     ("license", dFacts.get("license", "")), ("licenseUrl", dFacts.get("licenseUrl", "")),
                                     ("source", dFacts.get("source", "")), ("sourceUrl", dFacts.get("sourceUrl", "")),
                                     ("notice", dFacts.get("notice", "")),
                                     ("needs", dConfig.get("needs", "")),
                                     # FORMER NAMES (17 December 2026): DbDo moves an installed copy under a former name
                                     # to the new one, so a renamed database is not listed twice under two names.
                                     ("formerly", dConfig.get("formerly", ""))]))
            lCacheOut.append((sName, [("fingerprintFormat", sFingerprintFormat), ("fingerprint", sFingerprint), ("version", sVersion), ("size", str(iZipBytes)), ("sha256", sSha),
                                      ("dbSize", str(iDbBytes)), ("parts", partsText(dLastParts)), ("measured", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))]))
        sPreview = os.path.join(sRoot, "results", "%sLibrary-preview.inix" % sApp)
        writeInix(sPreview, ["The registry publishLibrary would publish, from its measure of %s (cycle 1: nothing was sent)." % datetime.date.today().isoformat(),
                             "The url names a release that does not exist yet."], lPreview,
                 # THE REGISTRY'S FORMAT (30 November 2026): DbDo's client refuses a registry whose format it does not know.
                 [("format", sRegistryFormat), ("app", sApp)])
        writeInix(sCache, ["What publishLibrary measured, so the next run can tell whether each fingerprint held still."], lCacheOut)
        if dRecords:
            writeInix(sRecord, ["The prepared library versions and their frozen hashes; the release step publishes these bytes."],
                      [(sName, sorted(dRecords[sName].items())) for sName in sorted(dRecords, key=str.lower)])
        if iPrepared: say("Library: %s prepared with a new version before Setup." % countNoun(iPrepared, "database"))
        say("Library: %d measured -- %d unchanged, %d changed, %d new%s%s. Preview: %s" % (
            len(lPreview), iHeld, iChanged, iNew, "; %d not built here" % iMissing if iMissing else "",
            "; %s not ready to publish" % countNoun(iLacking, "database") if iLacking else "",
            os.path.relpath(sPreview, sRoot)))
        lsDisagree = setupDisagreements(sRoot, sApp, lSections)
        for sLine in lsDisagree: say("Library: Setup and Library.inix disagree: " + sLine + ".")
        if not lsDisagree: log("Setup and Library.inix agree on which databases Setup carries")
        if bPublish: return publish(sRoot, sApp, lPreview, dReady, dRecords, readGlobals(sConfig))
        return 0
    except Exception:
        import traceback
        log("CRASH " + traceback.format_exc())
        say("Library: the measure stopped with an error; the build goes on. Log: " + sLogPath)
        return 1 if "publish" in lsSwitches else 0
    finally:
        log("RUN ENDED after %d seconds" % int(time.time() - nStart))
        dState["fLog"].close()


if __name__ == "__main__":
    sys.exit(main())
