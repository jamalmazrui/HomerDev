r"""auditTemplates -- audits every DbDo template database in a folder the way the 17 December 2026 audit did.

Usage: auditTemplates [<templates folder>]      (default: templates under the current folder)

For each <name>\<name>.db and its <name>.inix, table by table, it reports:
  - the shown columns (SelectFields, else look's fields) and the order (OrderFields, else prime's fields);
  - a row of more than four shown fields (a heard row's ceiling) or of one field where the table has more to say;
  - a first shown column that is not the first sort column, so typing a letter would not find records in order;
  - an .inix section that comes more than once;
  - the full-text index: missing where homerFts' rule wants one (500 records averaging 200 characters, or a
    TEXTMARKDOWN field of its own), lacking notes or tags, or weighing every column but the first alike.
Each finding is a note to weigh, not a failure: the console says how many, the log says what and why.
Exit code 0 always, unless the folder is missing (2)."""

import datetime, os, platform, re, sqlite3, sys

iCeiling, iMinAverage, iMinRecords = 4, 200, 500
sLog = "auditTemplates.log"
lsStandard = ["added", "edited", "notes", "tags", "url", "look", "prime", "marked"]
lsOwnTables = ["defs", "files", "maps", "views"]
lLog = []


def log(sText):
    """A line for the log."""
    lLog.append(datetime.datetime.now().strftime("%H:%M:%S ") + sText)
    return True


def quoted(sName):
    """A name in double quotes, for SQL."""
    return '"' + sName.replace('"', '""') + '"'


def readSections(sPath):
    """[(section, {key: value})] from an .inix file, in order, repeats kept."""
    lSections, sSection, dKeys = [], "", {}
    if not os.path.isfile(sPath): return lSections
    with open(sPath, encoding="utf-8-sig") as f: lsLines = f.read().splitlines()
    for sLine in lsLines:
        sStrip = sLine.strip()
        if not sStrip or sStrip[0] in ";#": continue
        oMatch = re.match(r"^\[(.+)\]$", sStrip)
        if oMatch:
            lSections.append((sSection, dKeys))
            sSection, dKeys = oMatch.group(1).strip(), {}
            continue
        if "=" in sStrip:
            sKey, sValue = [s.strip() for s in sStrip.split("=", 1)]
            dKeys[sKey] = sValue
    lSections.append((sSection, dKeys))
    return lSections


def generatedFields(sSql, sColumn):
    """The fields a generated column (look or prime) is made of, in order."""
    oMatch = re.search(r'"?%s"?\s+TEXT\s+GENERATED\s+ALWAYS\s+AS\s*\((.*?)\)\s*STORED' % sColumn, sSql or "", re.S | re.I)
    if not oMatch: return []
    lsOut = []
    for sField in re.findall(r'CAST\(\s*"?(\w+)"?\s+AS', oMatch.group(1), re.I):
        if sField not in lsOut: lsOut.append(sField)
    return lsOut


def splitList(sValue):
    """Column names from a comma list, less ASC or DESC."""
    return [re.sub(r"(?i)\s+(asc|desc)$", "", s.strip()).strip('"[]') for s in (sValue or "").split(",") if s.strip()]


def wantsIndex(oDb, sTable, lCols, iRecords):
    """(bool, reason) by homerFts' rule."""
    lsLong = [sName for sName, sType in lCols if sType == "TEXTMARKDOWN" and sName != "notes"]
    if lsLong: return True, "a long-text field of its own (" + ", ".join(lsLong) + ")"
    if iRecords < iMinRecords: return False, ""
    lsText = [sName for sName, sType in lCols if sType in ("TEXT", "TEXTLINE", "TEXTMEMO") and sName not in lsStandard and not sName.endswith("_url")]
    if not lsText: return False, ""
    nAverage = oDb.execute("SELECT avg(" + " + ".join("coalesce(length(%s), 0)" % quoted(s) for s in lsText) + ") FROM " + quoted(sTable)).fetchone()[0] or 0
    return (nAverage >= iMinAverage), "%d records averaging %d characters" % (iRecords, nAverage)


def auditDatabase(sFolder, sRoot):
    """The notes for one template, as a list of sentences."""
    lsNotes = []
    sDb = os.path.join(sFolder, sRoot + ".db")
    lSections = readSections(os.path.join(sFolder, sRoot + ".inix"))
    lsHeadings = [s for s, _ in lSections if s]
    for sTwice in sorted({s for s in lsHeadings if lsHeadings.count(s) > 1}): lsNotes.append("[%s] comes %d times in the .inix" % (sTwice, lsHeadings.count(sTwice)))
    dSettings = {}
    for sSection, dKeys in lSections: dSettings.setdefault(sSection, {}).update(dKeys)
    if not os.path.isfile(sDb):
        log("%s: no database here, so only its .inix was read" % sRoot)
        return lsNotes
    oDb = sqlite3.connect("file:" + sDb + "?mode=ro", uri=True)
    lsNames = [r[0] for r in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    for sTable, sSql in oDb.execute("SELECT name, sql FROM sqlite_master WHERE type = 'table' ORDER BY name").fetchall():
        if sTable.startswith("sqlite_") or "_fts" in sTable or sTable in lsOwnTables or "fts5" in (sSql or "").lower(): continue
        lCols = [(r[1], (r[2] or "").upper()) for r in oDb.execute("PRAGMA table_xinfo(" + quoted(sTable) + ")")]
        iRecords = oDb.execute("SELECT count(*) FROM " + quoted(sTable)).fetchone()[0]
        dKeys = dSettings.get("Table:" + sTable, {})
        lsShown = splitList(dKeys.get("SelectFields")) or generatedFields(sSql, "look")
        lsOrder = splitList(dKeys.get("OrderFields")) or generatedFields(sSql, "prime")
        lsData = [s for s, _ in lCols[1:] if s not in lsStandard]
        log("%s.%s: %d records; shown %s; order %s" % (sRoot, sTable, iRecords, ", ".join(lsShown) or "none", ", ".join(lsOrder) or "none"))
        if len(lsShown) > iCeiling: lsNotes.append("%s shows %d fields, above the ceiling of %d" % (sTable, len(lsShown), iCeiling))
        lsShort = [s for s, sType in lCols[1:] if s not in lsStandard and sType not in ("TEXTMEMO", "TEXTMARKDOWN")]
        if len(lsShown) == 1 and len(lsShort) >= 3: lsNotes.append("%s is heard by %s alone, though it has %d other fields" % (sTable, lsShown[0], len(lsData) - 1))
        # A grouped list (a group, then the first column: "category, title") and a list by date are deliberate orders.
        sFirst = re.sub(r"_id$", "", lsShown[0]) if lsShown else ""
        bGrouped = sFirst in [re.sub(r"_id$", "", s) for s in lsOrder]
        bByDate = bool(lsOrder) and (re.search(r"(?i)date|year|published|seq", lsOrder[0]) is not None)
        if sFirst and lsOrder and not bGrouped and not bByDate:
            lsNotes.append("%s is sorted by %s but its first column is %s, so typing a letter does not follow the order" % (sTable, lsOrder[0], sFirst))
        sFts = sTable + "_fts"
        if sFts not in lsNames:
            bWant, sWhy = wantsIndex(oDb, sTable, lCols, iRecords)
            if bWant: lsNotes.append("%s has no full-text index, though it has %s" % (sTable, sWhy))
            continue
        lsIndexed = [r[1] for r in oDb.execute("PRAGMA table_info(" + quoted(sFts) + ")")]
        lsLacks = [s for s in ("notes", "tags") if s in [c for c, _ in lCols] and s not in lsIndexed]
        if lsLacks: lsNotes.append("%s does not index %s" % (sFts, " or ".join(lsLacks)))
        sRank = ""
        if sFts + "_config" in lsNames:
            oRow = oDb.execute("SELECT v FROM " + quoted(sFts + "_config") + " WHERE k = 'rank'").fetchone()
            sRank = oRow[0] if oRow else ""
        log("%s: indexes %s; rank %s" % (sFts, ", ".join(lsIndexed), sRank or "none"))
        if not sRank: lsNotes.append("%s has no stored rank" % sFts)
        lsWeights = re.findall(r"[\d.]+", sRank)
        lsMiddle = [s for s, sColumn in zip(lsWeights, lsIndexed) if sColumn not in ("notes", "tags")][1:]
        if len(lsMiddle) >= 3 and len(set(lsMiddle)) == 1: lsNotes.append("%s weighs %d columns after the first alike (%s); a name or title field may deserve more" % (sFts, len(lsMiddle), lsMiddle[0]))
    oDb.close()
    return lsNotes


def main(lsArgs):
    """Audits each template folder and writes the log."""
    sFolder = os.path.abspath(lsArgs[0] if lsArgs else "templates")
    log("auditTemplates: script %s; Python %s; %s; cwd %s; command line %s" % (os.path.abspath(__file__), platform.python_version(), platform.platform(), os.getcwd(), " ".join(sys.argv)))
    log("Settings: folder %s; ceiling %d; index rule %d records averaging %d characters" % (sFolder, iCeiling, iMinRecords, iMinAverage))
    if not os.path.isdir(sFolder):
        print("No folder " + sFolder)
        log("No folder, exit 2")
        writeLog(sFolder)
        return 2
    iNotes, iTemplates = 0, 0
    for sRoot in sorted(os.listdir(sFolder), key=str.lower):
        sSub = os.path.join(sFolder, sRoot)
        if not os.path.isdir(sSub) or not (os.path.isfile(os.path.join(sSub, sRoot + ".db")) or os.path.isfile(os.path.join(sSub, sRoot + ".inix"))): continue
        iTemplates += 1
        try:
            lsNotes = auditDatabase(sSub, sRoot)
        except Exception as oError:
            lsNotes = ["could not be read: %s" % oError]
        for sNote in lsNotes:
            print("%s: %s" % (sRoot, sNote))
            log("NOTE %s: %s" % (sRoot, sNote))
        iNotes += len(lsNotes)
    sSummary = "%d template%s audited, %d note%s." % (iTemplates, "" if iTemplates == 1 else "s", iNotes, "" if iNotes == 1 else "s")
    print(sSummary)
    log(sSummary)
    writeLog(sFolder)
    return 0


def writeLog(sFolder):
    """The log, in logs beside the templates folder, UTF-8 with a BOM and CRLF."""
    sLogs = os.path.join(os.path.dirname(sFolder), "logs")
    try: os.makedirs(sLogs, exist_ok=True)
    except OSError: sLogs = os.getcwd()
    sPath = os.path.join(sLogs, sLog)
    with open(sPath, "w", encoding="utf-8-sig", newline="\r\n") as f: f.write("\n".join(lLog) + "\n")
    print("Log: " + sPath)
    return sPath


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
