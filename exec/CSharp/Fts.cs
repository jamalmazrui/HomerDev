// Fts.cs -- a full-text index for any table of an SQLite database, for Homer Tools (kit 1.324.0, 29 November 2026).
//
// Copyright 2006-2026 by Jamal Mazrui
// MIT License. See License.md, which carries the terms in full.
//
// WHY THIS EXISTS
//
// The kit's scripts\homerFts.py gives the knowledge bases DbDo ships their full-text indexes, built by Python. A person
// building a knowledge base of their own in DbDo had no way to give a table one, so Full-text match in Filter Records
// was offered only on the shipped databases (found in the study of other database tools, 29 November 2026: sqlite-utils'
// enable-fts). This is the same index, made the same way, for C#: the same statements as homerFts.indexDdl, so an index
// made by either is found and kept by both.
//
// WHAT IT MAKES. An FTS5 table named <table>_fts that reads its text from the table itself (an external-content index,
// so the database is not twice its size), and three triggers -- trg_<fts>_insert, trg_<fts>_delete and
// trg_<fts>_update -- that keep it current as records are added, edited and deleted. Words are split on Unicode rules
// with accents folded, so cafe finds café. Since kit 1.419.0 (7 December 2026) it makes the Homer index homerFts.conform
// describes: no prefix index (they cost space for a speed nobody hears), and the rank stored in the index -- a title or
// name column 10, tags 2, others 1 -- so every search ordered by rank weighs alike.
//
// The caller runs each statement, in order, on its own connection: this class holds no connection and no driver.

using System;
using System.Collections.Generic;

namespace Homer {

public static class Fts {
    public const string Tokenize = "unicode61 remove_diacritics 2";
    public const string Prefix = "";

    // quoted: an SQL name in double quotes.
    public static string quoted(string sName) {
        return "\"" + (sName ?? "").Replace("\"", "\"\"") + "\"";
    }

    // indexName: the index a table's search uses, as homerFts names it.
    public static string indexName(string sTable) {
        return sTable + "_fts";
    }

    // dropStatements: what takes an index and its triggers away, if they are there.
    public static List<string> dropStatements(string sFts) {
        List<string> lsOut = new List<string>();
        foreach (string sSuffix in new string[] { "_insert", "_delete", "_update" })
            lsOut.Add("DROP TRIGGER IF EXISTS " + quoted("trg_" + sFts + sSuffix));
        lsOut.Add("DROP TABLE IF EXISTS " + quoted(sFts));
        return lsOut;
    }

    // createStatements: what makes the index afresh over lsColumns of sTable, keyed by its integer primary key sKey,
    // fills it from the table and merges it: the old index and triggers go first. The same statements as
    // homerFts.createIndex, then its rebuild and optimize.
    public static List<string> createStatements(string sTable, string sKey, List<string> lsColumns) {
        string sFts = indexName(sTable);
        List<string> lsQuoted = new List<string>(), lsNew = new List<string>(), lsOld = new List<string>(), lsChanged = new List<string>();
        foreach (string sColumn in lsColumns) {
            lsQuoted.Add(quoted(sColumn));
            lsNew.Add("new." + quoted(sColumn));
            lsOld.Add("old." + quoted(sColumn));
            lsChanged.Add("old." + quoted(sColumn) + " IS NOT new." + quoted(sColumn));
        }
        string sCols = string.Join(", ", lsQuoted.ToArray());
        string sOptions = "content=" + quoted(sTable) + ", content_rowid=" + quoted(sKey) + ", tokenize='" + Tokenize + "'" + (Prefix.Length > 0 ? ", prefix='" + Prefix + "'" : "");
        string sDelete = "INSERT INTO " + quoted(sFts) + " (" + quoted(sFts) + ", rowid, " + sCols + ") VALUES ('delete', old." + quoted(sKey) + ", " + string.Join(", ", lsOld.ToArray()) + ");";
        string sInsert = "INSERT INTO " + quoted(sFts) + " (rowid, " + sCols + ") VALUES (new." + quoted(sKey) + ", " + string.Join(", ", lsNew.ToArray()) + ");";
        List<string> lsOut = dropStatements(sFts);
        lsOut.Add("CREATE VIRTUAL TABLE " + quoted(sFts) + " USING fts5(" + sCols + ", " + sOptions + ")");
        lsOut.Add("CREATE TRIGGER " + quoted("trg_" + sFts + "_insert") + " AFTER INSERT ON " + quoted(sTable) + " BEGIN " + sInsert + " END");
        lsOut.Add("CREATE TRIGGER " + quoted("trg_" + sFts + "_delete") + " AFTER DELETE ON " + quoted(sTable) + " BEGIN " + sDelete + " END");
        lsOut.Add("CREATE TRIGGER " + quoted("trg_" + sFts + "_update") + " AFTER UPDATE OF " + sCols + " ON " + quoted(sTable)
            + " WHEN " + string.Join(" OR ", lsChanged.ToArray()) + " BEGIN " + sDelete + " " + sInsert + " END");
        lsOut.Add(rebuildStatement(sFts));
        lsOut.Add("INSERT INTO " + quoted(sFts) + " (" + quoted(sFts) + ", rank) VALUES ('rank', '" + defaultRank(lsColumns) + "')");
        lsOut.Add("INSERT INTO " + quoted(sFts) + " (" + quoted(sFts) + ") VALUES ('optimize')");
        return lsOut;
    }

    // defaultRank: bm25 weights as homerFts.defaultRank gives them: a title or name column 10 (else the first column 10,
    // and a first column before a title 5), tags 2, others 1.
    public static string defaultRank(List<string> lsColumns) {
        bool bTitled = false;
        foreach (string sColumn in lsColumns) if (sColumn == "title" || sColumn == "name") bTitled = true;
        List<string> lsWeights = new List<string>();
        for (int i = 0; i < lsColumns.Count; i++) {
            string sColumn = lsColumns[i];
            string sWeight = "1.0";
            if (sColumn == "title" || sColumn == "name") sWeight = "10.0";
            else if (i == 0) sWeight = bTitled ? "5.0" : "10.0";
            else if (sColumn == "tags") sWeight = "2.0";
            lsWeights.Add(sWeight);
        }
        return "bm25(" + string.Join(", ", lsWeights.ToArray()) + ")";
    }

    // rebuildStatement: what refills an index from its table, to mend it.
    public static string rebuildStatement(string sFts) {
        return "INSERT INTO " + quoted(sFts) + " (" + quoted(sFts) + ") VALUES ('rebuild')";
    }
}

}
