// ReportTemplate.cs -- a report as a Markdown file with Handlebars tags, for Homer Tools (kit 1.450.0, 11 December 2026).
//
// Copyright 2006-2026 by Jamal Mazrui
// MIT License. See License.md, which carries the terms in full.
//
// WHY THIS EXISTS
//
// Jamal, 11 December 2026: "I do not want any report language that is white space dependent like Python indentation.
// I prefer something that integrates Markdown and Handlebars, if viable." DbDo's first report language was its own:
// bands in an .inix file, $field and {{ jscript }}. Nobody else documented it, it erased a literal "$5" (read as a field
// named 5) and stripped the indentation of any line that had a substitution. This replaces it with a language people
// already know: a report is one Markdown file, read top to bottom in the order of its output, with Handlebars tags
// (handlebarsjs.com documents them) and a few helpers of our own. It lives in the kit so any Homer app that turns
// records into a document can use it, and the kit's testReportTemplate proves it in every kit build.
//
// THE FILE
//
//     ---
//     table: stations
//     filter: status = 'favorite'
//     sort: name
//     description: Every favorite station, as a play list.
//     ---
//     # Favorite Stations
//
//     {{#each records}}
//     - **{{name}}**, {{city}}
//     {{/each}}
//
//     {{count}} {{plural count "station"}} in all.
//
// The front matter, between two lines of three hyphens, is plain "name: value" lines; a line starting with # is a
// comment. This class reads every name; the app decides which it uses (DbDo: table, filter, sort, group, output and
// description). Everything after it is the template.
//
// WHAT THE TEMPLATE SEES
//
//     records    the records, each with its fields by name (case ignored)
//     count      how many records
//     groups     with "group: field" in the front matter: one entry per value, in order of first appearance, each
//                with key (the value), records, count, and the fields of its first record
//     today      the date, yyyy-mm-dd
//     table      the front matter's table, when it names one
//
// THE HELPERS, beside Handlebars' own each, if, else, unless and with:
//
//     {{plural count "station"}}             station or stations, by the count (a third argument gives an irregular plural)
//     {{sum records "votes"}}                total of a field over records; avg, min and max work the same way
//     {{js "$votes > 100 ? 'popular' : ''"}} a script expression, run by the app (DbDo runs JScript, $field a field)
//     {{#eachSorted records "title"}} ... {{/eachSorted}}
//                                            the records again in another order, for an appendix (kit 1.467.0): by a field,
//                                            case ignored and a leading A, An or The set aside, the house's "in order by
//                                            title"; with a third argument "surname", by a person's surname, as "by author"
//     {{anchor "book" title}}                 an id for a heading, "book-" and the words lower-cased and joined by hyphens,
//                                            for a link to a heading: [Title](#book-title)
//     {{headingId "book" title}}              the same id in Pandoc's braces, {#book-title}, to end the heading's line
//
// WHITESPACE IS NOT SYNTAX. A line holding only a block tag ({{#each}}, {{/if}}, {{else}}) leaves no line in the
// output, so tags may be laid out however reads best, indented or not. Output is never HTML-escaped, since it is
// Markdown. After rendering, a run of blank lines becomes one blank line and trailing spaces go, so an empty field
// skipped with {{#if}} leaves no gap. Markdown's own indentation (a nested list, a code block) is the output's, and
// is kept exactly as written.
//
// Handlebars.Net 2.1.4 (MIT), whose .NET Framework 4.6 build needs only System.ValueTuple, is fetched pinned by the
// kit's getNuGet. Its delegates use C# 7.2's in parameters, so this compiles with the Roslyn csc (Visual Studio Build
// Tools), not the .NET Framework's own C# 5 compiler.
//
// SCRIPT FAILURES ARE COUNTED (kit 1.452.0, from the extended-Markdown reports). A {{js}} expression whose runner throws writes
// nothing, as before, but each failure is now kept in lsProblems with its expression and message, so the app can say how
// many failed and log each one; a {{js}} with no runner at all is a problem too. Before, a misspelled field or a
// syntax slip vanished without a word.
//
// HARD BREAKS AND CODE ARE KEPT (kit 1.452.0). The tidying after rendering trimmed every line's trailing spaces and
// collapsed blank lines everywhere, which deleted Markdown's two-space hard line break and changed the spacing inside
// fenced code. Inside a fence nothing is touched now, and two or more trailing spaces before a line of text stay.
// Fences are recognized by InixTable's fenceOpens and fenceCloses, the CommonMark rules the inix expansion uses.
//
// REQUIRES: Inix.cs (InixTable's fence rules).
// ASSEMBLIES: Handlebars.dll

using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using HandlebarsDotNet;

namespace Homer
{
    public sealed class ReportTemplate
    {
        public const string sFilePrefix = "Report-";

        public Dictionary<string, string> dSettings = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        public string sBody = "";
        public string sPath = "";
        public List<string> lsProblems = new List<string>();

        // parse: the front matter and the template of a report's text.
        public static ReportTemplate parse(string sText)
        {
            ReportTemplate oReport = new ReportTemplate();
            string sAll = (sText ?? "").Replace("\r\n", "\n").Replace("\r", "\n");
            if (sAll.Length > 0 && sAll[0] == '﻿') sAll = sAll.Substring(1);
            string[] aLines = sAll.Split('\n');
            int iFirst = 0;
            if (aLines.Length > 0 && aLines[0].Trim() == "---")
            {
                int iEnd = -1;
                for (int i = 1; i < aLines.Length; i++) if (aLines[i].Trim() == "---") { iEnd = i; break; }
                if (iEnd > 0)
                {
                    for (int i = 1; i < iEnd; i++)
                    {
                        string sLine = aLines[i].Trim();
                        if (sLine.Length == 0 || sLine.StartsWith("#")) continue;
                        int iColon = sLine.IndexOf(':');
                        if (iColon <= 0) continue;
                        oReport.dSettings[sLine.Substring(0, iColon).Trim()] = sLine.Substring(iColon + 1).Trim();
                    }
                    iFirst = iEnd + 1;
                }
            }
            StringBuilder sbBody = new StringBuilder();
            for (int i = iFirst; i < aLines.Length; i++) { if (i > iFirst) sbBody.Append('\n'); sbBody.Append(aLines[i]); }
            oReport.sBody = sbBody.ToString().TrimStart('\n');
            return oReport;
        }

        // load: a report file, read as UTF-8 (a byte order mark is fine).
        public static ReportTemplate load(string sFile)
        {
            ReportTemplate oReport = parse(File.ReadAllText(sFile, Encoding.UTF8));
            oReport.sPath = sFile;
            return oReport;
        }

        // setting: a front-matter value, or "" when it is not there.
        public string setting(string sName)
        {
            string sValue;
            return dSettings.TryGetValue(sName, out sValue) ? (sValue ?? "") : "";
        }

        // isReportFile: a file named Report-<Name>.md.
        public static bool isReportFile(string sFile)
        {
            string sName = Path.GetFileName(sFile ?? "");
            return sName.StartsWith(sFilePrefix, StringComparison.OrdinalIgnoreCase) && sName.EndsWith(".md", StringComparison.OrdinalIgnoreCase)
                && sName.Length > sFilePrefix.Length + 3;
        }

        // nameFromFile: Report-Favorite-Stations.md is heard as "Favorite Stations", as DbDo's other scripts are.
        public static string nameFromFile(string sFile)
        {
            string sName = Path.GetFileNameWithoutExtension(sFile ?? "");
            if (sName.StartsWith(sFilePrefix, StringComparison.OrdinalIgnoreCase)) sName = sName.Substring(sFilePrefix.Length);
            return sName.Replace('-', ' ').Replace('_', ' ').Trim();
        }

        // fileFromName: the file name for a report's name, the reverse of nameFromFile.
        public static string fileFromName(string sName)
        {
            string sWords = Regex.Replace((sName ?? "").Trim(), @"[^A-Za-z0-9]+", "-").Trim('-');
            return sFilePrefix + sWords + ".md";
        }

        // render: the report over lRecords. fnScript runs {{js "..."}}: it gets the expression and the record (or group,
        // or report) the helper was used in, and answers the text to write; null leaves js unavailable.
        public string render(List<Dictionary<string, object>> lRecords, Func<string, IDictionary<string, object>, string> fnScript)
        {
            if (lRecords == null) lRecords = new List<Dictionary<string, object>>();
            lsProblems.Clear();
            Dictionary<string, object> dReport = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase);
            dReport["records"] = lRecords;
            dReport["count"] = lRecords.Count;
            dReport["today"] = DateTime.Now.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture);
            if (setting("table").Length > 0) dReport["table"] = setting("table");
            string sGroup = setting("group");
            if (sGroup.Length > 0) dReport["groups"] = groupsOf(lRecords, sGroup);
            HandlebarsConfiguration oConfig = new HandlebarsConfiguration();
            oConfig.NoEscape = true;
            IHandlebars oHandlebars = Handlebars.Create(oConfig);
            registerHelpers(oHandlebars, fnScript, lsProblems);
            var fnTemplate = oHandlebars.Compile(sBody);
            return tidyOutput(fnTemplate(dReport));
        }

        // groupsOf: the records grouped by a field's value, case ignored, in order of first appearance.
        public static List<Dictionary<string, object>> groupsOf(List<Dictionary<string, object>> lRecords, string sField)
        {
            List<Dictionary<string, object>> lGroups = new List<Dictionary<string, object>>();
            Dictionary<string, Dictionary<string, object>> dByKey = new Dictionary<string, Dictionary<string, object>>(StringComparer.OrdinalIgnoreCase);
            foreach (Dictionary<string, object> dRecord in lRecords)
            {
                object oKey;
                string sKey = (dRecord.TryGetValue(sField, out oKey) && oKey != null) ? Convert.ToString(oKey, CultureInfo.InvariantCulture) : "";
                Dictionary<string, object> dGroup;
                if (!dByKey.TryGetValue(sKey, out dGroup))
                {
                    dGroup = new Dictionary<string, object>(dRecord, StringComparer.OrdinalIgnoreCase);
                    dGroup["key"] = sKey;
                    dGroup["records"] = new List<Dictionary<string, object>>();
                    dByKey[sKey] = dGroup;
                    lGroups.Add(dGroup);
                }
                ((List<Dictionary<string, object>>)dGroup["records"]).Add(dRecord);
            }
            foreach (Dictionary<string, object> dGroup in lGroups) dGroup["count"] = ((List<Dictionary<string, object>>)dGroup["records"]).Count;
            return lGroups;
        }

        private static void registerHelpers(IHandlebars oHandlebars, Func<string, IDictionary<string, object>, string> fnScript, List<string> lsProblems)
        {
            oHandlebars.RegisterHelper("plural", (writer, context, arguments) =>
            {
                double nCount = arguments.Length > 0 ? numberOf(arguments[0]) : 0;
                string sOne = arguments.Length > 1 ? textOf(arguments[1]) : "";
                string sMany = arguments.Length > 2 ? textOf(arguments[2]) : sOne + "s";
                writer.WriteSafeString(nCount == 1 ? sOne : sMany);
            });
            foreach (string sAggregate in new string[] { "avg", "max", "min", "sum" })
            {
                string sKind = sAggregate;
                oHandlebars.RegisterHelper(sKind, (writer, context, arguments) =>
                {
                    if (arguments.Length < 2) return;
                    writer.WriteSafeString(aggregate(sKind, arguments[0] as System.Collections.IEnumerable, textOf(arguments[1])));
                });
            }
            // APPENDIXES AND LINKS (kit 1.467.0, 13 December 2026, Jamal: a report of the year's best books "using normal
            // Homer conventions about structure, TOC, appendixes, links"). A report's records come in one order, so an
            // appendix by title or by author needs them again in another: eachSorted is a block helper, as each is, that
            // runs its block once for each record in the order asked. anchor makes the id a heading carries, so a table of
            // contents and the appendixes can link to it in the Markdown, and in the Word file Pandoc makes from it.
            oHandlebars.RegisterHelper("eachSorted", (output, options, context, arguments) =>
            {
                if (arguments.Length < 2) return;
                System.Collections.IEnumerable lItems = arguments[0] as System.Collections.IEnumerable;
                if (lItems == null) return;
                string sField = textOf(arguments[1]);
                bool bSurname = arguments.Length > 2 && string.Equals(textOf(arguments[2]), "surname", StringComparison.OrdinalIgnoreCase);
                foreach (object oItem in sortedRecords(lItems, sField, bSurname)) options.Template(output, oItem);
            });
            oHandlebars.RegisterHelper("anchor", (writer, context, arguments) =>
            {
                string sPrefix = arguments.Length > 1 ? textOf(arguments[0]) : "";
                string sText = arguments.Length > 1 ? textOf(arguments[1]) : (arguments.Length > 0 ? textOf(arguments[0]) : "");
                writer.WriteSafeString(anchorOf(sPrefix, sText));
            });
            oHandlebars.RegisterHelper("headingId", (writer, context, arguments) =>
            {
                string sPrefix = arguments.Length > 1 ? textOf(arguments[0]) : "";
                string sText = arguments.Length > 1 ? textOf(arguments[1]) : (arguments.Length > 0 ? textOf(arguments[0]) : "");
                writer.WriteSafeString("{#" + anchorOf(sPrefix, sText) + "}");
            });
            oHandlebars.RegisterHelper("js", (writer, context, arguments) =>
            {
                if (arguments.Length < 1) return;
                string sExpr = textOf(arguments[0]);
                if (fnScript == null) { lsProblems.Add("{{js \"" + sExpr + "\"}} was not run: this program supplies no script runner"); return; }
                IDictionary<string, object> dHere = context.Value as IDictionary<string, object>;
                string sOut;
                try { sOut = fnScript(sExpr, dHere ?? new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase)); }
                catch (Exception oError) { lsProblems.Add("{{js \"" + sExpr + "\"}} failed: " + oError.Message); return; }
                writer.WriteSafeString(sOut ?? "");
            });
        }

        // sortedRecords: the records in the house's order by one field -- case ignored; a title's leading A, An or The set
        // aside; with bSurname, a person's surname first ("Chang-rae Lee" under L), the first of several names, a Jr. or III
        // set aside. A record with no value goes last. The sort is stable, so equal keys keep the report's own order.
        public static List<object> sortedRecords(System.Collections.IEnumerable lItems, string sField, bool bSurname)
        {
            List<KeyValuePair<string, object>> lKeyed = new List<KeyValuePair<string, object>>();
            foreach (object oItem in lItems)
            {
                IDictionary<string, object> dItem = oItem as IDictionary<string, object>;
                object oValue = null;
                if (dItem != null) dItem.TryGetValue(sField ?? "", out oValue);
                string sValue = textOf(oValue).Trim();
                lKeyed.Add(new KeyValuePair<string, object>(bSurname ? surnameKey(sValue) : titleKey(sValue), oItem));
            }
            List<int> lOrder = new List<int>();
            for (int i = 0; i < lKeyed.Count; i++) lOrder.Add(i);
            lOrder.Sort(delegate(int iA, int iB)
            {
                string sA = lKeyed[iA].Key, sB = lKeyed[iB].Key;
                if (sA.Length == 0 && sB.Length > 0) return 1;
                if (sB.Length == 0 && sA.Length > 0) return -1;
                int iCompare = string.Compare(sA, sB, StringComparison.OrdinalIgnoreCase);
                return iCompare != 0 ? iCompare : iA.CompareTo(iB);
            });
            List<object> lOut = new List<object>();
            foreach (int i in lOrder) lOut.Add(lKeyed[i].Value);
            return lOut;
        }

        // titleKey: a title as it is filed, without a leading A, An or The.
        public static string titleKey(string sTitle)
        {
            return Regex.Replace((sTitle ?? "").Trim(), @"^(a|an|the)\s+", "", RegexOptions.IgnoreCase).Trim();
        }

        // surnameKey: a name as it is filed, "Ahamed Liaquat" for "Liaquat Ahamed"; of "Ann Smith and Bo Lee", the first.
        public static string surnameKey(string sNames)
        {
            string sFirst = Regex.Split((sNames ?? "").Trim(), @"\s*(?:,|;|&|\band\b|\bwith\b)\s*", RegexOptions.IgnoreCase)[0].Trim();
            List<string> lsWords = new List<string>(sFirst.Split(new char[] { ' ' }, StringSplitOptions.RemoveEmptyEntries));
            while (lsWords.Count > 1 && Regex.IsMatch(lsWords[lsWords.Count - 1], @"^(jr|sr|ii|iii|iv|phd|md)\.?$", RegexOptions.IgnoreCase)) lsWords.RemoveAt(lsWords.Count - 1);
            if (lsWords.Count < 2) return sFirst;
            string sLast = lsWords[lsWords.Count - 1];
            lsWords.RemoveAt(lsWords.Count - 1);
            return sLast + " " + string.Join(" ", lsWords.ToArray());
        }

        // anchorOf: "book" and "The Wager" give "book-the-wager": letters and digits kept, lower-cased, the rest one hyphen.
        public static string anchorOf(string sPrefix, string sText)
        {
            string sWords = Regex.Replace((sText ?? "").ToLowerInvariant(), @"[^\p{L}\p{Nd}]+", "-").Trim('-');
            string sStart = Regex.Replace((sPrefix ?? "").ToLowerInvariant(), @"[^\p{L}\p{Nd}]+", "-").Trim('-');
            if (sStart.Length == 0) return sWords.Length > 0 && char.IsLetter(sWords[0]) ? sWords : "x-" + sWords;
            return sWords.Length > 0 ? sStart + "-" + sWords : sStart;
        }

        // aggregate: avg, max, min or sum of a field over records, numbers only; "" when no value is a number.
        public static string aggregate(string sKind, System.Collections.IEnumerable lRecords, string sField)
        {
            double nSum = 0, nMin = 0, nMax = 0;
            int iCount = 0;
            if (lRecords != null)
            {
                foreach (object oRecord in lRecords)
                {
                    IDictionary<string, object> dRecord = oRecord as IDictionary<string, object>;
                    object oValue;
                    if (dRecord == null || !dRecord.TryGetValue(sField, out oValue)) continue;
                    double nValue;
                    if (!tryNumber(oValue, out nValue)) continue;
                    if (iCount == 0) { nMin = nValue; nMax = nValue; }
                    if (nValue < nMin) nMin = nValue;
                    if (nValue > nMax) nMax = nValue;
                    nSum += nValue;
                    iCount++;
                }
            }
            if (iCount == 0) return sKind == "sum" ? "0" : "";
            double nResult = sKind == "avg" ? nSum / iCount : sKind == "min" ? nMin : sKind == "max" ? nMax : nSum;
            return nResult.ToString("0.##", CultureInfo.InvariantCulture);
        }

        // tidyOutput: one blank line at most between blocks, no trailing spaces, CRLF, one final line break -- except inside a
        // fenced code block, which is kept as written, and two or more trailing spaces before a line of text, which are
        // Markdown's hard line break and stay.
        public static string tidyOutput(string sText)
        {
            string[] aLines = (sText ?? "").Replace("\r\n", "\n").Replace("\r", "\n").Split('\n');
            List<string> lOut = new List<string>();
            char cFence = '\0';
            int iFence = 0;
            for (int i = 0; i < aLines.Length; i++)
            {
                string sLine = aLines[i];
                if (iFence > 0)
                {
                    lOut.Add(sLine);
                    if (InixTable.fenceCloses(sLine, cFence, iFence)) iFence = 0;
                    continue;
                }
                string sInfo;
                if (InixTable.fenceOpens(sLine, out cFence, out iFence, out sInfo)) { lOut.Add(sLine.TrimEnd(' ', '\t')); continue; }
                string sClean = sLine.TrimEnd(' ', '\t');
                bool bHardBreak = sClean.Length > 0 && sLine.EndsWith("  ") && i + 1 < aLines.Length && aLines[i + 1].Trim().Length > 0;
                if (bHardBreak) sClean = sClean + "  ";
                if (sClean.Length == 0 && (lOut.Count == 0 || lOut[lOut.Count - 1].Length == 0)) continue;
                lOut.Add(sClean);
            }
            while (lOut.Count > 0 && lOut[lOut.Count - 1].Length == 0) lOut.RemoveAt(lOut.Count - 1);
            return string.Join("\r\n", lOut.ToArray()) + "\r\n";
        }

        private static string textOf(object oValue)
        {
            return oValue == null ? "" : Convert.ToString(oValue, CultureInfo.InvariantCulture);
        }

        private static double numberOf(object oValue)
        {
            double nValue;
            return tryNumber(oValue, out nValue) ? nValue : 0;
        }

        private static bool tryNumber(object oValue, out double nValue)
        {
            nValue = 0;
            if (oValue == null) return false;
            if (oValue is int || oValue is long || oValue is double || oValue is decimal || oValue is float) { nValue = Convert.ToDouble(oValue, CultureInfo.InvariantCulture); return true; }
            string sValue = textOf(oValue).Trim().Replace(",", "");
            if (sValue.Length > 0 && (sValue[0] == '$' || sValue[0] == '£' || sValue[0] == '€')) sValue = sValue.Substring(1);
            return double.TryParse(sValue, NumberStyles.Number, CultureInfo.InvariantCulture, out nValue);
        }
    }
}
