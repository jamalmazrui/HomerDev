r"""publishLibrary.py version 1 -- measures, and later publishes, the public databases a Homer app offers in its library.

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
are checked. --publish is cycle 2 and refuses for now, saying so.

THE FINGERPRINT. Every table SQLite lists, except SQLite's own, full-text index tables and their shadow tables, is
read in rowid order. The added and edited columns are left out, because a rebuild stamps them with the time it ran;
so are the version and fingerprint facts themselves. Each value is written with its type, so 1 and "1" differ.

A MEASURE NEVER STOPS A BUILD: every problem is logged and reported, and the script ends with exit code 0, unless it
cannot read its own configuration, which ends with 1 so the cycle is seen to need a look.

THE LOG is logs\<App>-publishLibrary-yyyyMMdd-HHmmss.log, UTF-8 with a byte order mark and Windows line endings.
"""

import datetime, hashlib, io, os, platform, re, sqlite3, sys, time, zipfile

lsFactNames = ["keywords", "license", "licenseUrl", "source", "sourceUrl", "version"]
lsRequiredFacts = ["license", "source", "version"]
lsStampColumns = ["added", "edited"]
lsVolatileFacts = ["fingerprint", "version"]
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


def writeInix(sPath, lsHeader, lSections):
    """Writes an .inix file: comment lines, then each section with its keys in the order given."""
    lsLines = ["; " + s for s in lsHeader]
    for sName, lPairs in lSections:
        lsLines.append("")
        lsLines.append("[%s]" % sName)
        for sKey, sValue in lPairs:
            if sValue != "" and sValue is not None: lsLines.append("%s=%s" % (sKey, sValue))
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    io.open(sPath, "wb").write(b"\xef\xbb\xbf" + (sNewLine.join(lsLines) + sNewLine).encode("utf-8"))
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


def contentFingerprint(sDb):
    """The content fingerprint and the number of rows read. Read-only: the database is opened with mode=ro."""
    oHash = hashlib.sha256()
    iRows = 0
    oDb = sqlite3.connect("file:%s?mode=ro" % sDb.replace("\\", "/"), uri=True)
    try:
        setSkipped = skippedTables(oDb)
        lsTables = sorted(r[0] for r in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'table'") if r[0] not in setSkipped)
        for sTable in lsTables:
            lsColumns = [r[1] for r in oDb.execute('PRAGMA table_xinfo("%s")' % sTable.replace('"', '""')) if r[1] not in lsStampColumns]
            oHash.update(("\x1eTABLE %s %s" % (sTable, ",".join(lsColumns))).encode("utf-8"))
            sSelect = 'SELECT %s FROM "%s"' % (", ".join('"%s"' % s.replace('"', '""') for s in lsColumns), sTable.replace('"', '""'))
            try:
                oCursor = oDb.execute(sSelect + " ORDER BY rowid")
            except sqlite3.OperationalError:
                oCursor = oDb.execute(sSelect + " ORDER BY 1")
            iFld = lsColumns.index("fld") if sTable == "defs" and "fld" in lsColumns else -1
            for tRow in oCursor:
                if iFld >= 0 and tRow[iFld] in lsVolatileFacts: continue
                oHash.update(b"\x1d")
                for vValue in tRow:
                    if vValue is None: oHash.update(b"\x1fN")
                    elif isinstance(vValue, bytes): oHash.update(b"\x1fB" + hashlib.sha256(vValue).digest())
                    else: oHash.update(("\x1f%s%r" % (type(vValue).__name__[0], vValue)).encode("utf-8"))
                iRows += 1
    finally:
        oDb.close()
    return oHash.hexdigest(), iRows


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


def nextVersion(sOld):
    """Today's version: yyyy.m.d.n, n counting the versions made today."""
    oToday = datetime.date.today()
    sDay = "%d.%d.%d" % (oToday.year, oToday.month, oToday.day)
    oOld = re.match(r"^(\d+\.\d+\.\d+)\.(\d+)$", sOld or "")
    if oOld and oOld.group(1) == sDay: return "%s.%d" % (sDay, int(oOld.group(2)) + 1)
    return sDay + ".1"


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
        log("publishLibrary.py version 1; script %s" % os.path.abspath(__file__))
        log("Python %s at %s on %s; SQLite %s" % (platform.python_version(), sys.executable, platform.platform(), sqlite3.sqlite_version))
        log("working directory %s; command line %s" % (os.getcwd(), " ".join(sys.argv)))
        if "publish" in lsSwitches:
            say("Library: publishing is cycle 2 and is not built yet; nothing was sent to GitHub.")
            return 1
        sConfig = os.path.join(sRoot, "configs", "Library.inix")
        lSections = readInix(sConfig)
        log("settings: project %s; app %s; configuration %s; %s" % (sRoot, sApp, sConfig, countNoun(len(lSections), "database")))
        if not lSections:
            say("Library: %s names no database, so nothing was measured." % os.path.relpath(sConfig, sRoot))
            return 1 if not os.path.isfile(sConfig) else 0
        sCache = os.path.join(sRoot, "data", "library.inix")
        dCache = dict(readInix(sCache))
        sWork = os.path.join(sRoot, "work", "library")
        say("Library: measuring %s for the registry; nothing is sent to GitHub." % countNoun(len(lSections), "database"))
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
            sFingerprint, iRows = contentFingerprint(sDb)
            dFacts = readFacts(sDb)
            dOld = dCache.get(sName, {})
            sZip = os.path.join(sWork, sName + ".zip")
            # THE FINGERPRINT DECIDES, NOT THE ZIP: the work folder is emptied each session, so a zip being gone says
            # nothing; an unchanged fingerprint keeps the size and SHA-256 measured when it last changed.
            if dOld.get("fingerprint") == sFingerprint and dOld.get("sha256"):
                iZipBytes, sSha = int(dOld.get("size", "0")), dOld["sha256"]
                sVersion = dOld.get("version", "")
                sOutcome = "unchanged since the last measure"
                iHeld += 1
            else:
                iZipBytes, sSha = zipDatabase(sDb, sZip)
                if dOld.get("fingerprint"):
                    sVersion = nextVersion(dOld.get("version", ""))
                    sOutcome = "CHANGED since the last measure, so it would be published as version %s" % sVersion
                    iChanged += 1
                else:
                    sVersion = nextVersion("")
                    sOutcome = "measured for the first time; it would be published as version %s" % sVersion
                    iNew += 1
            lsLacking = [s for s in lsRequiredFacts if s not in dFacts]
            if lsLacking: iLacking += 1
            log("%s: %s bytes, %s rows, fingerprint %s; zip %s bytes, sha256 %s; facts %s; lacking %s; %s; %.1f seconds" % (
                sName, "{:,}".format(iDbBytes), "{:,}".format(iRows), sFingerprint, "{:,}".format(iZipBytes), sSha,
                ", ".join("%s=%s" % t for t in sorted(dFacts.items())) or "none", ", ".join(lsLacking) or "nothing", sOutcome, time.time() - nOne))
            if iZipBytes > iMaxAssetBytes: say("  %s: its zip is 2 GiB or more, over GitHub's limit for one file; it cannot be published." % sName)
            say("  %d of %d, %s: %.1f MB, zip %.1f MB, %s%s." % (iNumber, len(lSections), sName, iDbBytes / 1e6, iZipBytes / 1e6, sOutcome,
                "; lacks " + ", ".join(lsLacking) if lsLacking else ""))
            sTag = "%s-%s" % (sName, sVersion)
            lPreview.append((sName, [("title", dConfig.get("title", sName)), ("kind", dConfig.get("kind", "")),
                                     ("offer", dConfig.get("offer", "extra")), ("ship", dConfig.get("ship", "")),
                                     ("summary", dConfig.get("summary", "")), ("version", sVersion), ("fingerprint", sFingerprint),
                                     ("url", "https://github.com/%s/%sLibrary/releases/download/%s/%s.zip" % (dConfig.get("owner", "JamalMazrui"), sApp, sTag, sName)),
                                     ("size", str(iZipBytes)), ("sha256", sSha), ("dbSize", str(iDbBytes)),
                                     ("license", dFacts.get("license", "")), ("licenseUrl", dFacts.get("licenseUrl", "")),
                                     ("source", dFacts.get("source", "")), ("sourceUrl", dFacts.get("sourceUrl", "")),
                                     ("needs", dConfig.get("needs", ""))]))
            lCacheOut.append((sName, [("fingerprint", sFingerprint), ("version", sVersion), ("size", str(iZipBytes)), ("sha256", sSha),
                                      ("dbSize", str(iDbBytes)), ("measured", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))]))
        sPreview = os.path.join(sRoot, "results", "%sLibrary-preview.inix" % sApp)
        writeInix(sPreview, ["The registry publishLibrary would publish, from its measure of %s (cycle 1: nothing was sent)." % datetime.date.today().isoformat(),
                             "The url names a release that does not exist yet."], lPreview)
        writeInix(sCache, ["What publishLibrary measured, so the next run can tell whether each fingerprint held still."], lCacheOut)
        say("Library: %d measured -- %d unchanged, %d changed, %d new%s%s. Preview: %s" % (
            len(lPreview), iHeld, iChanged, iNew, "; %d not built here" % iMissing if iMissing else "",
            "; %s without license, source and version facts" % countNoun(iLacking, "database") if iLacking else "",
            os.path.relpath(sPreview, sRoot)))
        return 0
    except Exception:
        import traceback
        log("CRASH " + traceback.format_exc())
        say("Library: the measure stopped with an error; the build goes on. Log: " + sLogPath)
        return 0
    finally:
        log("RUN ENDED after %d seconds" % int(time.time() - nStart))
        dState["fLog"].close()


if __name__ == "__main__":
    sys.exit(main())
