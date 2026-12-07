r"""
checkDb.py -- check a SQLite database against the Homer database conventions
that DbDo follows, and say what differs. Part of the homer-db skill.

    checkDb BookTrail.db          one database
    checkDb templates             every .db under a folder

It only reads. Each finding is "pass", "warn" (a convention not followed, which
DbDo copes with) or "fail" (something DbDo relies on is missing or wrong). The
console gives each database's counts; the log gives every finding with its
evidence. THE LOG GOES WHERE THE PROJECT'S LOGS GO (12 October 2026): a database
inside a Homer project -- C:\DbDo\templates\RadioTrail\RadioTrail.db -- logs
to that project's logs folder, as <Project>-checkDb-<Name>-<stamp>.log, beside
every other log of the project. The log once went beside the database, which
made a logs folder inside templates\RadioTrail and broke the Homer pattern. A
database outside any project still logs beside itself, in <folder>\logs.
"""
import datetime, glob, os, platform, re, sqlite3, sys

lsFieldTypes = ["BLOB", "BOOLEAN", "INTEGER", "INTEGERBOOL", "NUMERIC", "REAL", "TEXT", "TEXTDATE", "TEXTLINE", "TEXTMARKDOWN", "TEXTMEMO", "TEXTTIME", "TEXTDATETIME"]
# THE KIT'S WHOLE VOCABULARY (kit 1.360.0, 1 December 2026). The list above was written by hand and fell behind: the
# 21:33 build warned 161 times that marked, now INTEGERBOOL, was "not one of DbDo's field types". Every name in the
# kit's columnTypes (and its aliases) counts as well, read from the kit this script ships in, so a new type is known
# here the day it is added there. The list above stays for a copy of this script used outside the kit.
try:
    import os as _os, sys as _sys
    _sKitScripts = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "..", "..", "scripts"))
    if _os.path.isfile(_os.path.join(_sKitScripts, "columnTypes.py")):
        _sys.path.insert(0, _sKitScripts)
        import columnTypes as _oTypes
        lsFieldTypes = sorted(set(lsFieldTypes) | set(_oTypes.names()) | set(_oTypes.dTypeAlias))
        _sys.path.remove(_sKitScripts)
except Exception:
    pass
# DbDo's own tables are defs and maps (4 November 2026): a table named views, which kept saved columns, sort and filter
# inside the database, was never approved for the schema and is retired; a table of that name is now checked like any other.
lsOwnTables = ["defs", "files", "maps"]  # files, the files a database carries (5 November 2026)
dOwnColumns = {"defs": ["tbl", "fld", "val", "ordinal", "src"], "files": ["name", "kind", "content"], "maps": ["tbl1", "prime1", "kind", "tbl2", "prime2"]}
lsProjectMarks = ["build.cmd", "build.py", "build_release.bat", "RepoFiles.txt"]
sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


def projectHolding(sPath):
    """The Homer project folder holding a file: the nearest folder above it with a build script or RepoFiles.txt, or ''
    when none does. Only the folder's own markers decide, never a drive or a depth."""
    sDir = os.path.dirname(os.path.abspath(sPath))
    while True:
        if any(os.path.isfile(os.path.join(sDir, s)) for s in lsProjectMarks): return sDir
        sUp = os.path.dirname(sDir)
        if sUp == sDir: return ""
        sDir = sUp


def logPathFor(sPath):
    """Where a database's log goes: the project's logs folder, named for the project, the task and the database; or,
    outside any project, a logs folder beside the database."""
    sName = os.path.splitext(os.path.basename(sPath))[0]
    sProject = projectHolding(sPath)
    if sProject: return os.path.join(sProject, "logs", "%s-checkDb-%s-%s.log" % (os.path.basename(sProject.rstrip("\\/")), sName, sStamp))
    return os.path.join(os.path.dirname(sPath), "logs", "%s-checkDb-%s.log" % (sName, sStamp))


dIrregular = {"children": "child", "criteria": "criterion", "data": "data", "men": "man", "people": "person", "women": "woman"}


def singular(sTable):
    """The English singular of a plural table name: stories gives story,
    boxes gives box, jobs gives job. (DbDo's generator only drops a trailing s,
    which makes storie_id; the templates use story_id, which is right.)"""
    # IRREGULAR PLURALS (kit 1.91.0), the same list as the kit's SQLite engine, so a table of people
    # made by any Homer app is people with person_id.
    if sTable in dIrregular: return dIrregular[sTable]
    if sTable.endswith("ies"): return sTable[:-3] + "y"
    if sTable.endswith(("sses", "xes", "ches", "shes")): return sTable[:-2]
    if sTable.endswith("s") and not sTable.endswith("ss"): return sTable[:-1]
    return sTable


def plurals(sSingular):
    """The table names an id field may refer to."""
    lsNames = [sSingular + "s", sSingular + "es"]
    lsNames += [sPlural for sPlural, sOne in dIrregular.items() if sOne == sSingular]
    if sSingular.endswith("y"): lsNames.append(sSingular[:-1] + "ies")
    return lsNames


def isSystemTable(sName):
    return sName.lower().startswith(("sqlite_", "sqlean_"))


def noun(i, s):
    """A count with its noun, plural unless one."""
    return "%d %s" % (i, s if i == 1 else s + "s")


def checkFullText(oCon, sVirtual, sSql, note):
    """A full-text index's health, read-only (HomerDev 1.316.0, 29 November 2026). Asked whether every full-text
    database was in good shape, the checks could say only that its tables were well formed: the index itself was skipped
    as SQLite's own. Three questions now have answers, from the index and its content table alone:
    - in step: the index holds one entry for each record of the table it indexes (an index left behind by a deleted or
      added record finds what is not there, or misses what is);
    - searchable: a word from the first indexed record finds at least that record;
    - filled: how many records have an empty value in each indexed column, which for a textmarkdown column means no
      best Markdown was found for that publication. Empty bodies are a warning, not a failure: a collection may have
      items whose source holds no text."""
    if "fts5" not in sSql.lower(): return
    oContent = re.search(r"content\s*=\s*['\"]?([A-Za-z_][A-Za-z0-9_]*)", sSql, re.I)
    oRowid = re.search(r"content_rowid\s*=\s*['\"]?([A-Za-z_][A-Za-z0-9_]*)", sSql, re.I)
    sContent = oContent.group(1) if oContent else ""
    sRowid = oRowid.group(1) if oRowid else "rowid"
    try:
        lsIndexed = [r[1] for r in oCon.execute('PRAGMA table_info("%s")' % sVirtual)]
    except sqlite3.DatabaseError as oError:
        note("fail", sVirtual, "its columns could not be read: %s" % oError); return
    try:
        iIndexed = oCon.execute('SELECT count(*) FROM "%s_docsize"' % sVirtual).fetchone()[0]
    except sqlite3.DatabaseError:
        iIndexed = None
    if sContent:
        try:
            iRecords = oCon.execute('SELECT count(*) FROM "%s"' % sContent).fetchone()[0]
        except sqlite3.DatabaseError as oError:
            note("fail", sVirtual, "indexes %s, which could not be read: %s" % (sContent, oError)); return
        if iIndexed is None: note("pass", sVirtual, "indexes %s (%s); its entries are not counted (no docsize table)" % (sContent, noun(iRecords, "record")))
        elif iIndexed == iRecords: note("pass", sVirtual, "in step: %s indexed, as %s holds" % (noun(iIndexed, "record"), sContent))
        else: note("fail", sVirtual, "out of step: %s indexed, but %s holds %s; rebuild the index" % (noun(iIndexed, "record"), sContent, noun(iRecords, "record")))
        # FILLED, BY RECORD (kit 1.318.0, 29 November 2026). Counted column by column, an index warned on BrailleForum,
        # whose web articles keep their words in search_text and its plain-text ones in text -- each column empty where
        # the other is full -- and on authors and directors, which many records rightly lack. Each column's empty count
        # is now only reported; the warning is for records whose every text-body column is empty, a record the index
        # can find only by its title. A text body is a long-text column (textmarkdown, textmemo or plain text) other than
        # notes and tags.
        dTypes = {r[1]: (r[2] or "").upper() for r in oCon.execute('PRAGMA table_info("%s")' % sContent)}
        lsBodies = [s for s in lsIndexed if dTypes.get(s, "") in ("TEXTMARKDOWN", "TEXTMEMO", "TEXT", "") and s.lower() not in ("notes", "tags")]
        for sColumn in lsIndexed:
            try:
                iEmpty = oCon.execute('SELECT count(*) FROM "%s" WHERE COALESCE(TRIM("%s"), \'\') = \'\'' % (sContent, sColumn)).fetchone()[0]
            except sqlite3.DatabaseError:
                continue
            if iEmpty: note("pass", sVirtual, "%s of %s are empty in %s.%s" % (iEmpty, noun(iRecords, "record"), sContent, sColumn))
        if lsBodies and iRecords:
            try:
                iBare = oCon.execute('SELECT count(*) FROM "%s" WHERE %s' % (sContent, " AND ".join('COALESCE(TRIM("%s"), \'\') = \'\'' % s for s in lsBodies))).fetchone()[0]
                sWhere = " or ".join(lsBodies)
                if iBare * 2 >= iRecords: note("warn", sVirtual, "%s of %s have no text in %s, so the index finds them only by title" % (iBare, noun(iRecords, "record"), sWhere))
                else: note("pass", sVirtual, "filled: %s of %s have text in %s" % (iRecords - iBare, noun(iRecords, "record"), sWhere))
            except sqlite3.DatabaseError as oError:
                note("warn", sVirtual, "its text columns could not be counted: %s" % oError)
        try:
            lRow = oCon.execute('SELECT %s FROM "%s" LIMIT 50' % (", ".join('"%s"' % s for s in lsIndexed), sContent)).fetchall()
            sWord = ""
            for tRow in lRow:
                lsWords = [w for w in re.findall(r"[A-Za-z]{5,}", " ".join(str(v or "") for v in tRow))]
                if lsWords: sWord = lsWords[0].lower(); break
            if sWord:
                iFound = oCon.execute('SELECT count(*) FROM "%s" WHERE "%s" MATCH ?' % (sVirtual, sVirtual), ('"' + sWord + '"',)).fetchone()[0]
                if iFound: note("pass", sVirtual, "searchable: \"%s\" finds %s" % (sWord, noun(iFound, "record")))
                else: note("fail", sVirtual, "not searchable: \"%s\", from an indexed record, finds nothing; rebuild the index" % sWord)
        except sqlite3.DatabaseError as oError:
            note("fail", sVirtual, "a search failed: %s" % oError)
    elif iIndexed is not None:
        note("pass", sVirtual, "holds its own text: %s indexed" % noun(iIndexed, "record"))


# PEOPLE COLUMNS (kit 1.378.0, 4 December 2026). Jamal found titles in BrailleMonitor's writer column and asked whether
# other databases needed better parsing. A builder that reads who wrote, spoke or presented something from free text
# can take a subtitle or a sentence for a name. So every column named for people is read at every build: a value that
# is its own record's title, or that runs past ten words like a sentence, is counted and shown. Reported, not failed:
# the counts tell the next cycle where a builder's reading of names needs work.
setPeopleColumns = {"author", "authors", "writer", "writers", "speaker", "speakers", "presenter", "presenters", "narrator",
                    "narrators", "creator", "creators", "host", "hosts", "performer", "performers", "director", "directors"}


def checkPeopleColumns(oCon, sTable, lsNames, note):
    lsPeople = [s for s in lsNames if s.lower() in setPeopleColumns]
    sTitle = next((s for s in lsNames if s.lower() in ("title", "name")), "")
    for sColumn in lsPeople:
        try:
            lRows = oCon.execute('SELECT "%s", %s FROM "%s" WHERE COALESCE(TRIM("%s"), \'\') <> \'\'' %
                                 (sColumn, '"%s"' % sTitle if sTitle else "''", sTable, sColumn)).fetchall()
        except sqlite3.DatabaseError:
            continue
        lsTitles = [str(v) for v, t in lRows if t and str(v).strip().lower() == str(t).strip().lower()]
        lsProse = [str(v) for v, t in lRows if len(str(v).split()) > 10]
        if not lsTitles and not lsProse:
            note("pass", sTable, "people: the %s values of %s look like names or bylines" % (sColumn, noun(len(lRows), "record")))
            continue
        lsSamples = (lsTitles + lsProse)[:3]
        note("pass", sTable, "people: of %s with %s, %d %s the record's own title and %d %s longer than ten words, such as %s" %
             (noun(len(lRows), "record"), sColumn, len(lsTitles), "is" if len(lsTitles) == 1 else "are",
              len(lsProse), "is" if len(lsProse) == 1 else "are", "; ".join(repr(x[:80]) for x in lsSamples)))


def checkDatabase(sPath):
    """Returns a list of (verdict, subject, evidence) for one database."""
    lsFindings = []
    def note(sVerdict, sSubject, sEvidence): lsFindings.append((sVerdict, sSubject, sEvidence))
    oCon = sqlite3.connect("file:%s?mode=ro" % sPath.replace("\\", "/"), uri=True)
    # A FULL-TEXT INDEX IS NOT A TABLE (HomerDev 1.292.1, 25 November 2026). An SQLite FTS5 index, such as BrailleForum's
    # articles_fts made by the kit's homerFts, is a virtual table with four shadow tables (_config, _data, _docsize, _idx).
    # They are SQLite's bookkeeping, with no id, prime or marked to check; DbDo hides them and checkTemplates skips them.
    # The first BrailleForum push failed here, on 27 findings about them.
    lRows = oCon.execute("SELECT name, COALESCE(sql, '') FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    lsVirtual = [sName for sName, sSql in lRows if sSql.lstrip().upper().startswith("CREATE VIRTUAL")]
    lsTables = [sName for sName, sSql in lRows if not isSystemTable(sName) and sName not in lsVirtual
                and not any(sName.startswith(sVirtual + "_") for sVirtual in lsVirtual)]
    if lsVirtual: note("pass", ", ".join(lsVirtual), "a full-text or other virtual table, with its shadow tables, is SQLite's own and not checked as a table")
    for sVirtual in lsVirtual: checkFullText(oCon, sVirtual, dict(lRows).get(sVirtual, ""), note)
    # THE HOMER INDEX AND WHERE ONE BELONGS (kit 1.419.0, 7 December 2026), by the kit's homerFts: each index should
    # index notes and tags, store its rank, use no prefix index and keep its three triggers (conformPlan says what
    # differs; DbDo's checkTemplates --repair carries it out), and a table that recommend() says should have an index
    # and lacks one is named. Both are warnings: a database without them still works.
    oFts = None
    try:
        _sys.path.insert(0, _sKitScripts)
        import homerFts as oFts
        if not hasattr(oFts, "conformPlan"): oFts = None
    except Exception:
        oFts = None
    finally:
        try: _sys.path.remove(_sKitScripts)
        except Exception: pass
    if oFts:
        setIndexed = set()
        for sVirtual in lsVirtual:
            dIndex = oFts.describe(oCon, sVirtual)
            if not dIndex: continue
            setIndexed.add(dIndex["table"])
            lsPlan = oFts.conformPlan(oCon, sVirtual)
            if lsPlan: note("warn", sVirtual, "not yet the Homer index: it should " + "; ".join(lsPlan))
            else: note("pass", sVirtual, "the Homer index: notes and tags indexed where the table has them, rank stored, no prefix index, three triggers")
        for sName, sSql in lRows:
            if sName in lsVirtual or isSystemTable(sName) or sName.lower() in lsOwnTables or sName.lower() == "views" or sName in setIndexed: continue
            if any(sName.startswith(s + "_") for s in lsVirtual): continue
            try: bWants, sWhy = oFts.recommend(oCon, sName)
            except Exception: continue
            if bWants: note("warn", sName, "has no full-text index, though it would gain one: " + sWhy)
    lsTriggers = [r[0].lower() for r in oCon.execute("SELECT name FROM sqlite_master WHERE type='trigger'")]
    lsUser = [s for s in lsTables if s.lower() not in lsOwnTables]
    dPrimes = {}
    for sTable in lsTables:
        lsCols = oCon.execute('PRAGMA table_xinfo("%s")' % sTable).fetchall()   # cid, name, type, notnull, dflt, pk, hidden
        lsNames = [c[1] for c in lsCols]
        dCol = {c[1]: c for c in lsCols}
        checkPeopleColumns(oCon, sTable, lsNames, note)
        sLower = sTable.lower()
        sSub = sTable
        if not re.fullmatch(r"[a-z][a-z0-9_]*", sTable): note("warn", sSub, "name is not lower case with underscores")
        if not sTable.endswith("s") and sTable not in dIrregular: note("warn", sSub, "name is not plural, so the id is %s_id" % singular(sTable))
        sPk = singular(sTable) + "_id"
        oFirst = lsCols[0] if lsCols else None
        if oFirst and oFirst[1] == sPk and oFirst[5] == 1 and (oFirst[2] or "").upper() == "INTEGER":
            note("pass", sSub, "first column is %s, the integer primary key" % sPk)
        else:
            note("fail", sSub, "first column should be %s INTEGER PRIMARY KEY AUTOINCREMENT, found %s" % (sPk, oFirst[1] if oFirst else "none"))
        for iIndex, sName in ((1, "added"), (2, "edited")):
            oCol = lsCols[iIndex] if len(lsCols) > iIndex else None
            # TEXTDATETIME (kit 1.416.0, 7 December 2026): TEXTTIME now means a time of day. An older TEXTTIME added or
            # edited is read as a date and time, so it is a warning, which DbDo's retypeText step puts right.
            sDeclared = (oCol[2] or "").upper() if oCol else ""
            if oCol and oCol[1] == sName and sDeclared == "TEXTDATETIME" and "CURRENT_TIMESTAMP" in str(oCol[4] or "").upper():
                note("pass", sSub, "%s is column %d, TEXTDATETIME defaulting to the current time" % (sName, iIndex + 1))
            elif oCol and oCol[1] == sName and sDeclared == "TEXTTIME" and "CURRENT_TIMESTAMP" in str(oCol[4] or "").upper():
                note("warn", sSub, "%s is TEXTTIME, the older name; it should be TEXTDATETIME, which DbDo's retypeText gives it" % sName)
            else:
                note("fail" if sName not in lsNames else "warn", sSub, "%s should be column %d, TEXTDATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP" % (sName, iIndex + 1))
        # A FIELD AN UPGRADE ADDED MAY FOLLOW MARKED (1.94.1, from an audit by another AI). The kit's Schema adds a field
        # a newer template gained with ALTER TABLE, which can only append, so an upgraded table has it after marked.
        # Nothing is wrong with the data, and rebuilding a person's table to move one field is a risk not worth taking,
        # so that case is a warning; anything else out of place after marked still fails.
        lsAfter = lsNames[lsNames.index("marked") + 1:] if "marked" in lsNames else []
        if lsNames and lsNames[-1] == "marked" and dCol["marked"][3] == 1:
            note("pass", sSub, "marked is the last column, never null")
        elif "marked" in lsNames and dCol["marked"][3] == 1 and lsAfter and all(dCol[s][6] == 0 and s not in ("notes", "tags", "url", "look", "prime") for s in lsAfter):
            note("warn", sSub, "marked is followed by %s, added by an upgrade; a table made from the template ends with marked" % ", ".join(lsAfter))
        else:
            note("fail", sSub, "marked should be the last column, INTEGERBOOL NOT NULL DEFAULT 0")
        for sName in ("look", "prime"):
            if sName in dCol and dCol[sName][6] == 3:
                note("pass", sSub, "%s is a stored generated column" % sName)
            else:
                note("fail", sSub, "%s should be TEXT GENERATED ALWAYS AS (...) STORED" % sName)
        # EVERY STANDARD FIELD, NOT ONLY ITS ORDER (kit 1.93.6). The rule below checked the order of whichever of these a
        # table had, so a table with no url passed, and twenty-two DbDo template tables had none: Shift+U said "no url
        # field" in RadioTrail. A missing one now fails.
        # DbDo's own maps table links two records and has no url of its own, by DbDo's conventions.
        lsMissing = [s for s in ("notes", "tags", "url", "look", "prime", "marked") if s not in lsNames and not (s == "url" and sTable == "maps")]
        if lsMissing: note("fail", sSub, "has no " + ", ".join(lsMissing) + "; every table ends with notes, tags, url, look, prime and marked")
        lsTail = [s for s in lsNames if s in ("notes", "tags", "url", "look", "prime", "marked")]
        lsWanted = [s for s in ("notes", "tags", "url", "look", "prime", "marked") if s in lsNames]
        if lsNames[-len(lsWanted):] == lsWanted: note("pass", sSub, "ends with " + ", ".join(lsWanted))
        else: note("warn", sSub, "should end with notes, tags, url, look, prime, marked in that order (the order of 24 November 2026); ends with " + ", ".join(lsNames[-len(lsWanted):]))
        for oCol in lsCols:
            sType = (oCol[2] or "").upper().split("(")[0].strip()
            if oCol[6] in (2, 3): continue
            if sType and sType not in lsFieldTypes:
                note("warn", sSub, "%s has type %s, not one of DbDo's field types" % (oCol[1], oCol[2]))
        lsIdx = oCon.execute('PRAGMA index_list("%s")' % sTable).fetchall()
        bPrimeIdx, bUnique = False, False
        for oIdx in lsIdx:
            lsIdxCols = [r[2] for r in oCon.execute('PRAGMA index_info("%s")' % oIdx[1])]
            if lsIdxCols == ["prime"]:
                bPrimeIdx = True
                bUnique = bUnique or oIdx[2] == 1
        # NO ID IN A PRIME (24 November 2026, Jamal's ruling): a prime says whether a record is already here, across
        # databases; an id -- the table's own, a source's, or a link's -- cannot. A warning, since a table whose records
        # are only a pair of links (an invoice line) may have nothing else to be known by.
        oPrimeSql = oCon.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?", (sTable,)).fetchone()
        oPrimeDef = re.search(r'"?prime"?\s+TEXT\s+GENERATED\s+ALWAYS\s+AS\s*\((.*?)\)\s*STORED', oPrimeSql[0] if oPrimeSql else "", re.I | re.S)
        if oPrimeDef:
            lsPrimeIds = [m.group(1) or m.group(2) for m in re.finditer(r'CAST\(\s*(?:"([^"]+)"|([A-Za-z_][A-Za-z0-9_]*))\s+AS\s+TEXT\s*\)', oPrimeDef.group(1), re.I)]
            lsPrimeIds = [s for s in lsPrimeIds if s.lower() == "id" or s.lower().endswith("_id")]
            if lsPrimeIds: note("warn", sSub, "prime holds the id %s, so it cannot tell whether a record is already here" % ", ".join(lsPrimeIds))
        if bUnique: note("pass", sSub, "prime has a unique index")
        elif bPrimeIdx: note("warn", sSub, "prime is indexed but not unique, so two records could share one identity")
        else: note("warn", sSub, "prime has no index")
        if ("trg_%s_edited" % sTable).lower() in lsTriggers: note("pass", sSub, "trg_%s_edited keeps edited current" % sTable)
        else: note("warn", sSub, "no trg_%s_edited trigger, so edited changes only when DbDo itself edits" % sTable)
        if "maps" in [t.lower() for t in lsTables] and sLower not in lsOwnTables and "prime" in lsNames:
            for sTrig, sWhat in (("trg_%s_maps" % sTable, "an edit"), ("trg_%s_maps_delete" % sTable, "a deletion")):
                if sTrig.lower() in lsTriggers: note("pass", sSub, "%s keeps maps links whole after %s" % (sTrig, sWhat))
                else: note("warn", sSub, "no %s trigger, so a record's maps links break on %s" % (sTrig, sWhat))
        for sName in lsNames:
            if sName.endswith("_id") and sName != sPk:
                lsDeclared = [r[2] for r in oCon.execute('PRAGMA foreign_key_list("%s")' % sTable) if r[3] == sName]
                lsTargets = lsDeclared or [t for t in plurals(sName[:-3]) if t in lsTables]
                if lsTargets: note("pass", sSub, "%s refers to %s" % (sName, lsTargets[0]))
                else: note("warn", sSub, "%s names no table %s" % (sName, plurals(sName[:-3])[0]))
        if "prime" in lsNames:
            dPrimes[sTable] = set(r[0] for r in oCon.execute('SELECT prime FROM "%s"' % sTable))
        if sLower in dOwnColumns:
            lsMissing = [s for s in dOwnColumns[sLower] if s not in lsNames]
            note("fail" if lsMissing else "pass", sSub, ("lacks " + ", ".join(lsMissing)) if lsMissing else "holds " + ", ".join(dOwnColumns[sLower]))
    dLetters = {}
    for sTable in lsUser: dLetters.setdefault(sTable[0].lower(), []).append(sTable)
    lsShared = [", ".join(v) for v in dLetters.values() if len(v) > 1]
    if lsShared: note("warn", "tables", "share a first letter, so typing it does not reach one table: " + "; ".join(lsShared))
    else: note("pass", "tables", "%d user tables, each with its own first letter" % len(lsUser))
    if "defs" in lsTables:
        # A ROW WITH A FIELD BUT NO VALUE DESCRIBES THE FIELD (3 November 2026), and one with no field describes its table,
        # or with tbl * the database; DbDo's data dictionary lives beside the choices. Only rows that name a field are
        # checked against the tables, so a table's or the database's own row is not taken for a choice of field None.
        # A ROW THAT NAMES NO TABLE IS NOT A TABLE'S (kit 1.357.0, 1 December 2026). DbDo's build of 14:28 warned 85 times
        # of "values for None.license, but there is no table None": the library's facts (license, source, version,
        # notice) are database-level rows with tbl NULL, which publishLibrary writes and reads as "a row with no table
        # named", and data\defs.db keeps its shared state and country choices with tbl '' for any table. Both mean
        # what tbl * means, so all three are skipped here rather than taken for a table called None.
        for sTbl, sFld, iCount in oCon.execute("SELECT tbl, fld, count(*) FROM defs WHERE coalesce(fld, '') <> '' GROUP BY tbl, fld"):
            if sTbl in ("*", "", None): continue
            if sTbl not in lsTables: note("warn", "defs", "%d values for %s.%s, but there is no table %s" % (iCount, sTbl, sFld, sTbl)); continue
            lsCols = [c[1] for c in oCon.execute('PRAGMA table_xinfo("%s")' % sTbl)]
            if sFld not in lsCols: note("warn", "defs", "%d values for %s.%s, but %s has no field %s" % (iCount, sTbl, sFld, sTbl, sFld))
    if "maps" in lsTables and all(s in [c[1] for c in oCon.execute('PRAGMA table_xinfo("maps")')] for s in dOwnColumns["maps"]):
        iLinks, iDangling = 0, 0
        for sTbl1, sPrime1, sTbl2, sPrime2 in oCon.execute("SELECT tbl1, prime1, tbl2, prime2 FROM maps"):
            iLinks += 1
            if sPrime1 not in dPrimes.get(sTbl1, set()) or sPrime2 not in dPrimes.get(sTbl2, set()): iDangling += 1
        if iDangling: note("warn", "maps", "%d of %d links point at a record that is not there" % (iDangling, iLinks))
        else: note("pass", "maps", "all %d links point at records that exist" % iLinks)
    oCon.close()
    return lsFindings


def main():
    lsArgs = [s for s in sys.argv[1:] if not s.startswith("-")]
    if not lsArgs:
        print("Name a .db file or a folder of them, such as: checkDb BookTrail.db")
        return 1
    lsPaths = []
    for sArg in lsArgs:
        if os.path.isdir(sArg): lsPaths += sorted(glob.glob(os.path.join(sArg, "**", "*.db"), recursive=True))
        elif os.path.isfile(sArg): lsPaths.append(sArg)
        else: print("%s is not a file or folder." % sArg)
    iFailedAll = 0
    for sPath in lsPaths:
        sPath = os.path.abspath(sPath)
        sName = os.path.splitext(os.path.basename(sPath))[0]
        sLog = logPathFor(sPath)
        os.makedirs(os.path.dirname(sLog), exist_ok=True)
        with open(sLog, "a", encoding="utf-8-sig", newline="\r\n") as oLog:
            def logLine(sLevel, sText):
                oLog.write("%s %-5s %s\n" % (datetime.datetime.now().astimezone().isoformat(timespec="milliseconds"), sLevel, sText))
            logLine("INFO", "checkDb start pid=%d" % os.getpid())
            logLine("INFO", 'env script="%s" python=%s platform="%s" workingDirectory="%s" sqlite=%s' % (
                os.path.abspath(__file__), platform.python_version(), platform.platform(), os.getcwd(), sqlite3.sqlite_version))
            logLine("INFO", 'arguments database="%s"' % sPath)
            try:
                lsFindings = checkDatabase(sPath)
            except Exception as oError:
                import traceback
                logLine("ERROR", "exception " + str(oError))
                for sLine in traceback.format_exc().splitlines(): logLine("ERROR", "| " + sLine)
                print("%s could not be read: %s. The log has the details: %s" % (os.path.basename(sPath), oError, sLog))
                iFailedAll += 1
                continue
            for sVerdict, sSubject, sEvidence in lsFindings:
                logLine({"pass": "INFO", "warn": "WARN", "fail": "ERROR"}[sVerdict], "%s %s: %s" % (sVerdict, sSubject, sEvidence))
            dCount = {s: sum(1 for t in lsFindings if t[0] == s) for s in ("pass", "warn", "fail")}
            def noun(i, s): return "%d %s" % (i, s if i == 1 else s + "s")
            print("%s: %s passed, %s, %s." % (os.path.basename(sPath), noun(dCount["pass"], "check"),
                                               noun(dCount["warn"], "warning"), noun(dCount["fail"], "failure")))
            logLine("INFO", "checkDb end pass=%d warn=%d fail=%d" % (dCount["pass"], dCount["warn"], dCount["fail"]))
            iFailedAll += 1 if dCount["fail"] else 0
    lsLogDirs = sorted({os.path.dirname(logPathFor(os.path.abspath(s))) for s in lsPaths})
    if lsLogDirs: print("Each database's log lists every finding, in " + " and ".join(lsLogDirs) + ".")
    return 1 if iFailedAll else 0


if __name__ == "__main__":
    sys.exit(main())
