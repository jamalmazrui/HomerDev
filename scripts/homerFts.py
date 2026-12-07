r"""homerFts.py -- gives an SQLite table a full-text index that keeps itself current, for any Homer database. Part of
the HomerDev kit (1.292.0). A module to import, not a command.

    import homerFts
    homerFts.createIndex(oDb, "articles", "article_id", ["title", "author", "body"])
    homerFts.rebuild(oDb, "articles_fts")
    sProblem = homerFts.integrityProblem(oDb, "articles_fts")   # "" when the index is sound

WHAT IT MAKES. An FTS5 table, named <table>_fts unless another name is given, that holds no copy of the text: it
reads the text from the table itself (an external-content index), so a database is not twice its size. Three
triggers keep it current, so a record added, edited or deleted in DbDo, by a script or by another program is
searchable at once:

    trg_<fts>_insert   after a record is added: its text goes into the index
    trg_<fts>_delete   after a record is deleted: its old text comes out
    trg_<fts>_update   after any indexed field changes: the old text comes out, then the new goes in

FTS5 is told what to take out by its 'delete' command with the old values, which is why the update trigger fires only
when an indexed field changes: marking a record touches no indexed field and costs the index nothing.

THE SETTINGS. sTokenize defaults to "unicode61 remove_diacritics 2": words are split on Unicode rules and accents
are folded, so cafe finds café. "porter unicode61 remove_diacritics 2" adds English stemming, so describe finds
described and description; it finds more and ranks less exactly, so a template tries both and keeps one. sPrefix
"2 3" would add prefix indexes, so a search for blind* is faster; NO PREFIX INDEX IS THE DEFAULT (kit 1.419.0,
7 December 2026), as the knowledge-base checklist ruled and every shipped index already had: they cost space for a
speed nobody hears, since a prefix search of a whole knowledge base is already instant.

THE HOMER INDEX (kit 1.419.0, 7 December 2026), what conform() makes any index into:
  - the table's notes and tags are indexed whenever it has them, since a person searches their own words first;
  - the rank is stored in the index, so every search ordered by rank weighs alike: a title or name column 10 (the
    first column when there is neither), tags 2, every other column 1, unless the builder chose its own weights, which
    are kept;
  - unicode61 with accents folded, no prefix index, the three triggers, the update trigger only when an indexed
    field changes.

WHEN A TABLE SHOULD HAVE ONE: recommend() says so for a table of at least 500 records whose searchable text averages
200 characters or more, or for any table with a long-text field of its own (TEXTMARKDOWN other than notes, such as a
recipe's steps or a talk's resources), which grows by words a person will want to find. A short list -- a few
contacts, ten thousand film titles -- is found as quickly by Keywords, which also finds letters inside words.

SEARCHING, for a database's saved queries (DbDo runs them as SQL):

    SELECT a.title, snippet(articles_fts, -1, '', '', ' ... ', 24) AS passage
    FROM articles_fts JOIN articles a ON a.article_id = articles_fts.rowid
    WHERE articles_fts MATCH 'guide NEAR(dog, 5)'
    ORDER BY bm25(articles_fts, 10.0, 5.0, 1.0)

bm25 takes one weight per indexed column, in order; a lower score is a better match, so ORDER BY bm25 puts the best
first. snippet with empty markers gives plain text, which a screen reader reads without symbols.

DbDo LEAVES THE INDEX OUT OF ITS LIST OF TABLES (DbDo, 25 November 2026), with its shadow tables (_config, _data,
_docsize, _idx), since they are SQLite's bookkeeping, not anybody's records.
"""

import re

sVersion = "1.419.0"
sDefaultTokenize = "unicode61 remove_diacritics 2"
sDefaultPrefix = ""


def quoted(sName):
    """An SQL name in double quotes."""
    return '"' + sName.replace('"', '""') + '"'


def available(oDb):
    """Whether this SQLite has FTS5: a temporary table is made, searched and dropped."""
    try:
        oDb.execute("CREATE VIRTUAL TABLE temp.homer_fts5_probe USING fts5(sText)")
        oDb.execute("INSERT INTO temp.homer_fts5_probe (sText) VALUES ('probe')")
        iHits = oDb.execute("SELECT count(*) FROM temp.homer_fts5_probe WHERE homer_fts5_probe MATCH 'probe'").fetchone()[0]
        oDb.execute("DROP TABLE temp.homer_fts5_probe")
        return iHits == 1
    except Exception:
        return False


def indexDdl(sTable, sKey, lsColumns, sFts="", sTokenize=sDefaultTokenize, sPrefix=sDefaultPrefix):
    """The statements that make the index and its three triggers, in order."""
    sFts = sFts or sTable + "_fts"
    sCols = ", ".join(quoted(s) for s in lsColumns)
    sNew = ", ".join("new." + quoted(s) for s in lsColumns)
    sOld = ", ".join("old." + quoted(s) for s in lsColumns)
    sOptions = "content=%s, content_rowid=%s, tokenize='%s'" % (quoted(sTable), quoted(sKey), sTokenize)
    if sPrefix: sOptions += ", prefix='%s'" % sPrefix
    sDelete = "INSERT INTO %s (%s, rowid, %s) VALUES ('delete', old.%s, %s);" % (quoted(sFts), quoted(sFts), sCols, quoted(sKey), sOld)
    sInsert = "INSERT INTO %s (rowid, %s) VALUES (new.%s, %s);" % (quoted(sFts), sCols, quoted(sKey), sNew)
    sChanged = " OR ".join("old.%s IS NOT new.%s" % (quoted(s), quoted(s)) for s in lsColumns)
    return ["CREATE VIRTUAL TABLE %s USING fts5(%s, %s)" % (quoted(sFts), sCols, sOptions),
            "CREATE TRIGGER %s AFTER INSERT ON %s BEGIN %s END" % (quoted("trg_" + sFts + "_insert"), quoted(sTable), sInsert),
            "CREATE TRIGGER %s AFTER DELETE ON %s BEGIN %s END" % (quoted("trg_" + sFts + "_delete"), quoted(sTable), sDelete),
            "CREATE TRIGGER %s AFTER UPDATE OF %s ON %s WHEN %s BEGIN %s %s END" % (quoted("trg_" + sFts + "_update"), sCols, quoted(sTable), sChanged, sDelete, sInsert)]


def dropIndex(oDb, sFts):
    """Takes away an index and its triggers, if they are there."""
    for sSuffix in ("_insert", "_delete", "_update"): oDb.execute("DROP TRIGGER IF EXISTS " + quoted("trg_" + sFts + sSuffix))
    oDb.execute("DROP TABLE IF EXISTS " + quoted(sFts))
    return True


def createIndex(oDb, sTable, sKey, lsColumns, sFts="", sTokenize=sDefaultTokenize, sPrefix=sDefaultPrefix):
    """Makes the index and its triggers afresh, fills it from the table, and returns its name."""
    sFts = sFts or sTable + "_fts"
    dropIndex(oDb, sFts)
    for sStatement in indexDdl(sTable, sKey, lsColumns, sFts, sTokenize, sPrefix): oDb.execute(sStatement)
    rebuild(oDb, sFts)
    return sFts


def rebuild(oDb, sFts):
    """Refills the index from its table: after a bulk load made with the triggers off, or to mend it."""
    oDb.execute("INSERT INTO %s (%s) VALUES ('rebuild')" % (quoted(sFts), quoted(sFts)))
    return True


def optimize(oDb, sFts):
    """Merges the index's pieces into one, for the fastest searches in a database that will be read more than written."""
    oDb.execute("INSERT INTO %s (%s) VALUES ('optimize')" % (quoted(sFts), quoted(sFts)))
    return True


def integrityProblem(oDb, sFts):
    """"" when the index agrees with its table, otherwise what SQLite said. rank 1 asks FTS5 to compare against the
    content table too, not only the index with itself."""
    try:
        oDb.execute("INSERT INTO %s (%s, rank) VALUES ('integrity-check', 1)" % (quoted(sFts), quoted(sFts)))
        return ""
    except Exception as oError:
        return str(oError) or "the integrity check failed"


# ---- the Homer index: rank, describe, conform, recommend (kit 1.419.0, 7 December 2026) ----

iMinRecords = 500
iMinAverage = 200
lsUnsearched = ["added", "edited", "look", "prime", "marked", "url"]


def defaultRank(lsColumns, dKept=None):
    """bm25 weights: a title or name column 10 (else the first column 10, and a first column before a title 5), tags 2,
    others 1; a weight in dKept (column -> weight) is kept."""
    lsWeights = []
    for iAt, sColumn in enumerate(lsColumns):
        if dKept and sColumn in dKept: nWeight = dKept[sColumn]
        elif sColumn in ("title", "name"): nWeight = 10.0
        elif iAt == 0: nWeight = 5.0 if any(s in ("title", "name") for s in lsColumns) else 10.0
        elif sColumn == "tags": nWeight = 2.0
        else: nWeight = 1.0
        lsWeights.append("%.1f" % nWeight)
    return "bm25(%s)" % ", ".join(lsWeights)


def setRank(oDb, sFts, sRank):
    """Stores the rank in the index, so ORDER BY rank uses these weights."""
    oDb.execute("INSERT INTO %s (%s, rank) VALUES ('rank', ?)" % (quoted(sFts), quoted(sFts)), (sRank,))
    return True


def describe(oDb, sFts):
    """What an index is: its table, key, columns, tokenizer, prefix and stored rank, from its own definition."""
    oRow = oDb.execute("SELECT sql FROM sqlite_master WHERE name = ?", (sFts,)).fetchone()
    if not oRow or "fts5" not in (oRow[0] or "").lower(): return None
    sSql = oRow[0]
    def option(sName):
        oMatch = re.search(r"\b%s\s*=\s*(?:'([^']*)'|\"([^\"]*)\"|([A-Za-z0-9_]+))" % sName, sSql, re.I)
        return next((g for g in oMatch.groups() if g is not None), "") if oMatch else ""
    lsColumns = [r[1] for r in oDb.execute("PRAGMA table_info(%s)" % quoted(sFts))]
    sRank = ""
    try:
        oRank = oDb.execute("SELECT v FROM %s WHERE k = 'rank'" % quoted(sFts + "_config")).fetchone()
        sRank = oRank[0] if oRank else ""
    except Exception: pass
    oUpdate = oDb.execute("SELECT sql FROM sqlite_master WHERE type = 'trigger' AND name = ?", ("trg_" + sFts + "_update",)).fetchone()
    lsTriggers = [r[0] for r in oDb.execute("SELECT name FROM sqlite_master WHERE type = 'trigger' AND name IN (?, ?, ?)", tuple("trg_" + sFts + s for s in ("_insert", "_delete", "_update")))]
    return {"fts": sFts, "table": option("content"), "key": option("content_rowid") or "rowid", "columns": lsColumns,
            "tokenize": option("tokenize"), "prefix": option("prefix"), "rank": sRank, "triggers": len(lsTriggers),
            "updateWhen": bool(oUpdate and " WHEN " in oUpdate[0].upper())}


def rankWeights(sRank, lsColumns):
    """column -> weight from a stored bm25 rank, for the columns it names in order; {} when it is not bm25."""
    oMatch = re.match(r"\s*bm25\s*\(([^)]*)\)\s*$", sRank or "", re.I)
    if not oMatch: return {}
    lsWeights = [s.strip() for s in oMatch.group(1).split(",") if s.strip()]
    try: return {sColumn: float(sWeight) for sColumn, sWeight in zip(lsColumns, lsWeights)}
    except ValueError: return {}


def conformPlan(oDb, sFts):
    """What conform would change, as a list of sentences; [] when the index is already the Homer index."""
    d = describe(oDb, sFts)
    if not d or not d["table"]: return []
    lsTable = [r[1] for r in oDb.execute("PRAGMA table_info(%s)" % quoted(d["table"]))]
    lsPlan = []
    lsAdd = [s for s in ("notes", "tags") if s in lsTable and s not in d["columns"]]
    if lsAdd: lsPlan.append("index " + " and ".join(lsAdd))
    if not d["rank"]: lsPlan.append("store its rank")
    if d["prefix"]: lsPlan.append("drop its prefix index (%s)" % d["prefix"])
    if d["tokenize"] != sDefaultTokenize: lsPlan.append("tokenize with %s, not %s" % (sDefaultTokenize, d["tokenize"] or "the default"))
    if d["triggers"] != 3 or not d["updateWhen"]: lsPlan.append("remake its triggers")
    return lsPlan


def conform(oDb, sFts, fnLog=None):
    """Makes an index the Homer index (see above), keeping its columns, their order and any weights it had. Returns the
    sentences of conformPlan that it carried out; [] when nothing needed changing. The caller commits."""
    lsPlan = conformPlan(oDb, sFts)
    if not lsPlan: return []
    d = describe(oDb, sFts)
    lsTable = [r[1] for r in oDb.execute("PRAGMA table_info(%s)" % quoted(d["table"]))]
    lsColumns = d["columns"] + [s for s in ("notes", "tags") if s in lsTable and s not in d["columns"]]
    dKept = rankWeights(d["rank"], d["columns"])
    if dKept and "notes" in lsColumns and "notes" not in dKept: dKept["notes"] = 1.0
    if dKept and "tags" in lsColumns and "tags" not in dKept: dKept["tags"] = 2.0
    createIndex(oDb, d["table"], d["key"], lsColumns, sFts, sDefaultTokenize, "")
    setRank(oDb, sFts, defaultRank(lsColumns, dKept))
    optimize(oDb, sFts)
    if fnLog: fnLog("%s: %s" % (sFts, "; ".join(lsPlan)))
    return lsPlan


def searchableColumns(oDb, sTable):
    """The text fields a person would search: TEXT, TEXTLINE, TEXTMEMO and TEXTMARKDOWN, less DbDo's own fields and
    links."""
    lsOut = []
    for oCol in oDb.execute("PRAGMA table_xinfo(%s)" % quoted(sTable)):
        sName, sType, iHidden = oCol[1], (oCol[2] or "").upper(), oCol[6]
        if iHidden or oCol[5] or sName in lsUnsearched or sName.endswith("_url") or sName.endswith("_id"): continue
        if sType in ("TEXT", "TEXTLINE", "TEXTMEMO", "TEXTMARKDOWN"): lsOut.append(sName)
    return lsOut


def recommend(oDb, sTable):
    """(bool, reason): whether a table without an index should have one, by the rule above."""
    lsCols = searchableColumns(oDb, sTable)
    if not lsCols: return False, "it has no text fields"
    lsLong = [r[1] for r in oDb.execute("PRAGMA table_info(%s)" % quoted(sTable)) if (r[2] or "").upper() == "TEXTMARKDOWN" and r[1] != "notes"]
    iRecords = oDb.execute("SELECT count(*) FROM %s" % quoted(sTable)).fetchone()[0]
    if lsLong: return True, "it has a long-text field of its own (%s)" % ", ".join(lsLong)
    if iRecords < iMinRecords: return False, "%d records, fewer than %d" % (iRecords, iMinRecords)
    # notes and tags are left out of the average: a builder often writes a sentence restating the other fields there
    # (an award's "won the prize in 2018"), which says nothing about whether the record's own text is worth searching.
    lsOwn = [s for s in lsCols if s not in ("notes", "tags")] or lsCols
    nAverage = oDb.execute("SELECT avg(%s) FROM %s" % (" + ".join("coalesce(length(%s), 0)" % quoted(s) for s in lsOwn), quoted(sTable))).fetchone()[0] or 0
    if nAverage >= iMinAverage: return True, "%d records averaging %d characters of text" % (iRecords, nAverage)
    return False, "%d records, but only %d characters of text on average" % (iRecords, nAverage)
