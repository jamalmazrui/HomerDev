// Table.cs -- reading and writing table data, for the Homer Tools.
//
// IN THE KIT SINCE 1.74.0. It was FileDir's own file, in the Homer namespace
// but in one app's folder; it moved here with Conversion.cs, and reads .xlsx
// with .NET's own zip support rather than a zip package, so any app can
// compile it with nothing beside it.
//
// Copyright 2006-2026 by Jamal Mazrui
// MIT License. See License.md, which carries the terms in full.
//
// WHAT THIS IS FOR
//
// Several formats hold a table: .inix in its list-of-records form, .csv, .tsv,
// .xlsx, and a Markdown pipe table. Converting between them was not possible
// before this: .inix was read as raw text and written not at all, .xlsx gave up
// a heap of loose strings with the rows and columns thrown away, and Pandoc has
// no writer for .csv or .tsv, so those were input only.
//
// THE INTERMEDIATE FORMAT IS A MARKDOWN PIPE TABLE.
//
// Every table format here can be read into rows and columns, and written back
// out from them. For the targets FileDir cannot write itself -- .docx, .html,
// .odt -- the rows are written as a Markdown pipe table and handed to Pandoc,
// which turns a pipe table into a real table in any of them. One intermediate
// serves every target, which is the same arrangement the PDF reader uses.
//
// So the round trip works in both directions:
//
//   inix <-> csv <-> tsv <-> xlsx <-> md <-> docx/html/odt(out)
//
// WRITING .XLSX (kit 1.80.0, from ChatGPT's BatCon work, reviewed): a minimal Open
// XML workbook -- content types, relationships, one worksheet -- with every value
// an inline string, so leading zeros stay and nothing is taken for a formula.
// Excel's row, column and cell limits are checked before a byte is written.

using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;

namespace Homer {

public class Table {

// The column names, in order.
public List<string> lsFields = new List<string>();

// The rows, each a list of values matching lsFields by position. A short row is
// padded when it is written, so a ragged source does not lose its later columns.
public List<List<string>> lsRows = new List<List<string>>();

public int rowCount() { return lsRows.Count; }
public int fieldCount() { return lsFields.Count; }

public string cell(int iRow, int iField) {
if (iRow < 0 || iRow >= lsRows.Count) return "";
List<string> lsRow = lsRows[iRow];
if (iField < 0 || iField >= lsRow.Count) return "";
return lsRow[iField] == null ? "" : lsRow[iField];
} // cell method

// ---- What can be read and written -----------------------------------------

public static readonly string[] aReadable = {".inix", ".csv", ".tsv", ".xlsx", ".md", ".markdown"};
public static readonly string[] aWritable = {".csv", ".inix", ".markdown", ".md", ".tsv", ".xlsx"};

// Written by handing a Markdown pipe table to Pandoc.
public static readonly string[] aViaPandoc = {".docx", ".html", ".htm", ".odt", ".rtf", ".epub", ".tex", ".rst"};

public static bool canRead(string sPath) {
return Array.IndexOf(aReadable, Path.GetExtension(sPath).ToLower()) >= 0;
} // canRead method

public static bool canWrite(string sPath) {
string sExt = Path.GetExtension(sPath).ToLower();
return Array.IndexOf(aWritable, sExt) >= 0 || Array.IndexOf(aViaPandoc, sExt) >= 0;
} // canWrite method

// ---- Reading ---------------------------------------------------------------

public static Table read(string sPath, out string sError) {
sError = "";
string sExt = Path.GetExtension(sPath).ToLower();
try {
if (sExt == ".inix") return fromInix(sPath, out sError);
if (sExt == ".csv") return fromSeparated(sPath, ',');
if (sExt == ".tsv") return fromSeparated(sPath, '\t');
if (sExt == ".xlsx") return fromXlsx(sPath, out sError);
if (sExt == ".md" || sExt == ".markdown") return fromMarkdown(sPath, out sError);
}
catch (Exception ex) {
sError = ex.Message;
return null;
}
sError = sExt + " does not hold a table FileDir can read.";
return null;
} // read method

public static Table fromInix(string sPath, out string sError) {
// InixCodec is Homer.InixCodec, and this file is in the Homer namespace too, so
// the name stands alone. It was written FileDir.InixCodec and the build stopped
// on five lines of "does not exist in the namespace FileDir" -- the namespace
// was assumed rather than read.
// The list-of-records form: each [Record1], [Record2] section is a row and the
// keys within it are the columns.
//
// The column order is the order the keys are first met, across all records,
// which keeps a table written by writeAsTable in the order it was written and
// still copes with a record that carries an extra field.
sError = "";
List<InixCodec.Section> lsSections = InixCodec.read(sPath);
Table table = new Table();
List<Dictionary<string, string>> lsDicts = new List<Dictionary<string, string>>();
foreach (InixCodec.Section section in lsSections) {
if (section == null) continue;
// The Global section holds settings about the file, not a row of data.
if (String.Equals(section.Name, "Global", StringComparison.OrdinalIgnoreCase)) continue;
Dictionary<string, string> dRow = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
foreach (InixCodec.Pair pair in section.Pairs) {
if (pair == null || pair.Key == null) continue;
bool bKnown = false;
foreach (string sField in table.lsFields)
if (String.Equals(sField, pair.Key, StringComparison.OrdinalIgnoreCase)) bKnown = true;
if (!bKnown) table.lsFields.Add(pair.Key);
dRow[pair.Key] = pair.Value == null ? "" : pair.Value;
}
lsDicts.Add(dRow);
}
foreach (Dictionary<string, string> dRow in lsDicts) {
List<string> lsRow = new List<string>();
foreach (string sField in table.lsFields) {
string sValue;
lsRow.Add(dRow.TryGetValue(sField, out sValue) ? sValue : "");
}
table.lsRows.Add(lsRow);
}
if (table.lsFields.Count == 0)
sError = "this .inix file holds settings rather than a table of records";
return table;
} // fromInix method

public static Table fromSeparated(string sPath, char cSeparator) {
// Comma or tab separated, with the first row taken as the column names.
//
// Quoting is handled properly, because a comma inside a quoted field is the
// whole reason the quoting exists: a naive Split on commas breaks every address
// and every "Surname, Forename" ever exported.
Table table = new Table();
string sText = Homer.Util.file2String(sPath);
List<List<string>> lsAll = parseSeparated(sText, cSeparator);
if (lsAll.Count == 0) return table;
foreach (string sField in lsAll[0]) table.lsFields.Add(sField);
for (int i = 1; i < lsAll.Count; i++) table.lsRows.Add(lsAll[i]);
return table;
} // fromSeparated method

public static List<List<string>> parseSeparated(string sText, char cSeparator) {
// A separated-values reader that understands quoting: a field may be wrapped in
// double quotes, a doubled quote inside one means a literal quote, and a
// separator or a line break inside quotes is part of the field.
List<List<string>> lsRows = new List<List<string>>();
List<string> lsRow = new List<string>();
StringBuilder sbField = new StringBuilder();
bool bQuoted = false;
if (sText == null) return lsRows;
sText = sText.Replace("\r\n", "\n").Replace('\r', '\n');
for (int i = 0; i < sText.Length; i++) {
char c = sText[i];
if (bQuoted) {
if (c != '"') { sbField.Append(c); continue; }
if (i + 1 < sText.Length && sText[i + 1] == '"') { sbField.Append('"'); i++; continue; }
bQuoted = false;
continue;
}
if (c == '"' && sbField.Length == 0) { bQuoted = true; continue; }
if (c == cSeparator) { lsRow.Add(sbField.ToString()); sbField.Length = 0; continue; }
if (c == '\n') {
lsRow.Add(sbField.ToString());
sbField.Length = 0;
// A blank line between rows is not a row of one empty field.
if (lsRow.Count > 1 || lsRow[0].Length > 0) lsRows.Add(lsRow);
lsRow = new List<string>();
continue;
}
sbField.Append(c);
}
if (sbField.Length > 0 || lsRow.Count > 0) {
lsRow.Add(sbField.ToString());
if (lsRow.Count > 1 || lsRow[0].Length > 0) lsRows.Add(lsRow);
}
return lsRows;
} // parseSeparated method

public static Table fromMarkdown(string sPath, out string sError) {
// The first pipe table in a Markdown file.
sError = "";
Table table = new Table();
string[] aLines = Homer.Util.file2String(sPath).Replace("\r\n", "\n").Split('\n');
List<string[]> lsCells = new List<string[]>();
foreach (string sRaw in aLines) {
string sLine = sRaw.Trim();
if (sLine.IndexOf('|') < 0) {
// A blank or non-table line ends the table, once one has started.
if (lsCells.Count > 0) break;
continue;
}
// The dashed line under the header is not data.
if (Regex.IsMatch(sLine, @"^\|?[\s:\-|]+\|?$")) continue;
// AN ESCAPED PIPE STAYS IN ITS CELL (1.94.1, from an audit by another AI). The writer
// escapes a pipe in a value as \|, but this reader split on every pipe, so one cell
// became two and the row's later cells moved. Rows are split as the Markdown page
// writer splits them, by Conversion.markdownCells.
lsCells.Add(Conversion.markdownCells(sLine));
}
if (lsCells.Count == 0) {
sError = "no table was found in this Markdown file";
return table;
}
foreach (string sField in lsCells[0]) table.lsFields.Add(sField.Trim());
for (int i = 1; i < lsCells.Count; i++) {
List<string> lsRow = new List<string>();
foreach (string sCell in lsCells[i]) lsRow.Add(sCell.Trim());
table.lsRows.Add(lsRow);
}
return table;
} // fromMarkdown method

public static Table fromXlsx(string sPath, out string sError) {
// The first worksheet of a spreadsheet, with its rows and columns intact.
//
// This is what the plain-text reader could not do. That one gathered
// xl/sharedStrings.xml, which is every string in the workbook in one heap with
// no idea which cell each belongs to -- fine for reading a spreadsheet aloud,
// useless for converting one. Here the sheet itself is read, each cell placed
// by its reference, and a numeric cell taken from its own value rather than the
// string table.
sError = "";
Table table = new Table();
List<List<string>> lsAll;
try {
using (System.IO.Compression.ZipArchive zip = System.IO.Compression.ZipFile.OpenRead(sPath)) {
List<string[]> lsSheets = xlsxSheets(zip);
if (lsSheets.Count == 0) {
sError = "no worksheet was found in this workbook";
return table;
}
lsAll = xlsxRows(zip, lsSheets[0][1], xlsxShared(zip));
}
}
catch (Exception ex) {
sError = ex.Message;
return table;
}
if (lsAll.Count == 0) {
sError = "this worksheet has no rows in it";
return table;
}
foreach (string sField in lsAll[0]) table.lsFields.Add(sField);
for (int i = 1; i < lsAll.Count; i++) table.lsRows.Add(lsAll[i]);
return table;
} // fromXlsx method

// xlsxShared: the workbook's shared strings, in order, for cells that point into them.
internal static List<string> xlsxShared(System.IO.Compression.ZipArchive zip) {
List<string> lsShared = new List<string>();
System.IO.Compression.ZipArchiveEntry entryShared = findEntry(zip, "xl/sharedStrings.xml");
if (entryShared == null) return lsShared;
string sXml = readEntry(zip, entryShared);
foreach (Match match in Regex.Matches(sXml, @"<si>(.*?)</si>", RegexOptions.Singleline)) {
StringBuilder sb = new StringBuilder();
foreach (Match run in Regex.Matches(match.Groups[1].Value, @"<t(?:\s[^>]*)?>(.*?)</t>", RegexOptions.Singleline))
sb.Append(unescapeXml(run.Groups[1].Value));
lsShared.Add(sb.ToString());
}
return lsShared;
} // xlsxShared method

// xlsxSheets: each worksheet as { name, part path }, in the workbook's own order.
// BY THE WORKBOOK, NOT THE FILE NAME (1.94.1, from an audit by another AI). The first
// sheet was the part whose name sorted first, so sheet10.xml came before sheet2.xml,
// and a sheet moved in Excel kept its old part name. xl/workbook.xml lists the sheets
// in order, and xl/_rels/workbook.xml.rels names each one's part; both are followed.
// A workbook without them falls back to its sheetN.xml parts in number order.
internal static List<string[]> xlsxSheets(System.IO.Compression.ZipArchive zip) {
List<string[]> lsSheets = new List<string[]>();
Dictionary<string, string> dTargets = new Dictionary<string, string>();
foreach (Match rel in Regex.Matches(readEntry(zip, findEntry(zip, "xl/_rels/workbook.xml.rels")), @"<Relationship\b([^>]*?)/?>", RegexOptions.Singleline)) {
Match id = Regex.Match(rel.Groups[1].Value, @"\bId=""([^""]*)""");
Match target = Regex.Match(rel.Groups[1].Value, @"\bTarget=""([^""]*)""");
if (!id.Success || !target.Success) continue;
string sTarget = target.Groups[1].Value.Replace('\\', '/');
sTarget = sTarget.StartsWith("/") ? sTarget.Substring(1) : "xl/" + sTarget;
dTargets[id.Groups[1].Value] = sTarget;
}
int iSheet = 0;
foreach (Match sheet in Regex.Matches(readEntry(zip, findEntry(zip, "xl/workbook.xml")), @"<sheet\b([^>]*?)/?>", RegexOptions.Singleline)) {
iSheet++;
Match name = Regex.Match(sheet.Groups[1].Value, @"\bname=""([^""]*)""");
Match rid = Regex.Match(sheet.Groups[1].Value, @"\br:id=""([^""]*)""");
string sPart = rid.Success && dTargets.ContainsKey(rid.Groups[1].Value) ? dTargets[rid.Groups[1].Value] : "xl/worksheets/sheet" + iSheet + ".xml";
if (findEntry(zip, sPart) == null) continue;
lsSheets.Add(new string[] { name.Success ? unescapeXml(name.Groups[1].Value) : "Sheet" + iSheet, sPart });
}
if (lsSheets.Count > 0) return lsSheets;
List<string> lsParts = new List<string>();
foreach (System.IO.Compression.ZipArchiveEntry entry in zip.Entries) {
string sName = entry.FullName.Replace('\\', '/');
if (Regex.IsMatch(sName, @"^xl/worksheets/sheet\d+\.xml$", RegexOptions.IgnoreCase)) lsParts.Add(sName);
}
lsParts.Sort(delegate(string a, string b) { return int.Parse(Regex.Match(a, @"(\d+)\.xml$").Groups[1].Value).CompareTo(int.Parse(Regex.Match(b, @"(\d+)\.xml$").Groups[1].Value)); });
foreach (string sPart in lsParts) lsSheets.Add(new string[] { Path.GetFileNameWithoutExtension(sPart), sPart });
return lsSheets;
} // xlsxSheets method

// xlsxRows: a worksheet's rows, every cell placed by the letters of its reference,
// so a gap in the middle of a row stays a gap.
internal static List<List<string>> xlsxRows(System.IO.Compression.ZipArchive zip, string sPart, List<string> lsShared) {
string sSheetXml = readEntry(zip, findEntry(zip, sPart));
List<List<string>> lsAll = new List<List<string>>();
foreach (Match rowMatch in Regex.Matches(sSheetXml, @"<row[^>]*>(.*?)</row>", RegexOptions.Singleline)) {
List<string> lsRow = new List<string>();
// An empty cell written as <c r="B1"/> is matched first (1.94.1): the other form once
// read it as an open cell running to the next one's </c>, which swallowed that cell.
foreach (Match cellMatch in Regex.Matches(rowMatch.Groups[1].Value, @"<c\b([^>]*?)/>|<c\b([^>]*)>(.*?)</c>", RegexOptions.Singleline)) {
string sAttrs = cellMatch.Groups[1].Success ? cellMatch.Groups[1].Value : cellMatch.Groups[2].Value;
string sBody = cellMatch.Groups[3].Success ? cellMatch.Groups[3].Value : "";
int iColumn = columnOf(sAttrs);
while (lsRow.Count < iColumn) lsRow.Add("");
lsRow.Add(cellText(sAttrs, sBody, lsShared));
}
lsAll.Add(lsRow);
}
return lsAll;
} // xlsxRows method

// findEntry: a part by name, ignoring case, since Office and other writers
// differ in how they capitalize them.
private static System.IO.Compression.ZipArchiveEntry findEntry(System.IO.Compression.ZipArchive zip, string sName) {
foreach (System.IO.Compression.ZipArchiveEntry entry in zip.Entries)
if (String.Compare(entry.FullName.Replace('\\', '/'), sName, true) == 0) return entry;
return null;
} // findEntry method

private static string readEntry(System.IO.Compression.ZipArchive zip, System.IO.Compression.ZipArchiveEntry entry) {
if (entry == null) return "";
using (Stream stream = entry.Open())
using (StreamReader reader = new StreamReader(stream, Encoding.UTF8))
return reader.ReadToEnd();
} // readEntry method

private static int columnOf(string sAttrs) {
// The column number from a cell reference such as r="C7": C is the third
// column, and AA is the twenty-seventh. Without this, a row with an empty cell
// in the middle would shift every later value one place left.
Match match = Regex.Match(sAttrs, "r=\"([A-Za-z]+)");
if (!match.Success) return -1;
string sLetters = match.Groups[1].Value.ToUpper();
int iColumn = 0;
foreach (char c in sLetters) iColumn = iColumn * 26 + (c - 'A' + 1);
return iColumn - 1;
} // columnOf method

private static string cellText(string sAttrs, string sBody, List<string> lsShared) {
// A cell's value. t="s" means the body is an index into the shared strings;
// t="inlineStr" means the text is here; anything else is a number or a date
// serial, whose digits are the value.
Match value = Regex.Match(sBody, @"<v>(.*?)</v>", RegexOptions.Singleline);
bool bShared = Regex.IsMatch(sAttrs, "t=\"s\"");
if (bShared && value.Success) {
int iIndex = -1;
if (int.TryParse(value.Groups[1].Value, out iIndex) && iIndex >= 0 && iIndex < lsShared.Count)
return lsShared[iIndex];
return "";
}
StringBuilder sb = new StringBuilder();
foreach (Match run in Regex.Matches(sBody, @"<t(?:\s[^>]*)?>(.*?)</t>", RegexOptions.Singleline))
sb.Append(unescapeXml(run.Groups[1].Value));
if (sb.Length > 0) return sb.ToString();
if (value.Success) return unescapeXml(value.Groups[1].Value);
return "";
} // cellText method

private static string unescapeXml(string sText) {
if (sText == null) return "";
return sText.Replace("&lt;", "<").Replace("&gt;", ">").Replace("&quot;", "\"")
.Replace("&apos;", "'").Replace("&amp;", "&");
} // unescapeXml method

// ---- Writing ---------------------------------------------------------------

public bool write(string sTarget, out string sError) {
sError = "";
string sExt = Path.GetExtension(sTarget).ToLower();
try {
if (sExt == ".xlsx") return toXlsx(sTarget);
if (sExt == ".inix") { toInix(sTarget); return true; }
if (sExt == ".csv") { toSeparated(sTarget, ','); return true; }
if (sExt == ".tsv") { toSeparated(sTarget, '\t'); return true; }
if (sExt == ".md" || sExt == ".markdown") { toMarkdown(sTarget); return true; }
if (Array.IndexOf(aViaPandoc, sExt) >= 0) return viaPandoc(sTarget, out sError);
}
catch (Exception ex) {
sError = ex.Message;
return false;
}
sError = "FileDir cannot write a table as " + sExt + ".";
return false;
} // write method

// ---- A Markdown file as a workbook (kit 1.453.0, 12 December 2026) --------------------------
//
// WHY. EdSharp's Workbook template, and any Markdown file sent to .xlsx, had only its first table
// written, every value as text, on one sheet named Data: a budget's numbers could not be summed,
// and its second table was lost. Now each table in the file becomes a worksheet of its own, named
// by the heading above it, in the order they appear. Jamal wanted EdSharp's Office output promoted
// (12 December 2026), and a workbook whose numbers are text is not worth promoting.
//   Numbers: a cell that is a plain number -- 42, -3.5, 0.25 -- is written as a number. One with
//     a leading zero (02134), a comma, a currency sign or a space stays text, so zip codes and ids
//     keep their form.
//   Formulas: a cell that starts with = is written as a formula ONLY when the file's front matter
//     says formulas: yes. A Markdown file made from a PDF or a web page on the way to a workbook
//     has no front matter, so a cell such as =HYPERLINK(...) from someone else's document stays
//     text, as csv2xlsx keeps it. Excel works the formulas out when the workbook opens.
//   What is skipped: the front matter, fenced code, and tables inside fences. A pipe table needs
//     its dashed line under the header. The header row is always text.
// The Python twin is markdownWorkbook in exec\Python\conversion.py, rule for rule, and
// scripts\testReportTemplate checks both on the same file.

public static bool markdownWorkbook(string sSource, string sTarget, out string sError) {
sError = "";
List<string> lsNames = new List<string>();
List<List<List<string>>> lllSheets = new List<List<List<string>>>();
bool bFormulas;
markdownSheets(Homer.Util.file2String(sSource), lsNames, lllSheets, out bFormulas);
if (lllSheets.Count == 0) { sError = "no table was found in " + Path.GetFileName(sSource); return false; }
try { writeWorkbook(sTarget, lsNames, lllSheets, bFormulas); }
catch (Exception ex) { sError = ex.Message; return false; }
return true;
} // markdownWorkbook method

// markdownSheets: each pipe table of a Markdown text, with its sheet name; and whether the front
// matter allows formulas.
public static void markdownSheets(string sText, List<string> lsNames, List<List<List<string>>> lllSheets, out bool bFormulas) {
bFormulas = false;
string[] aLines = (sText ?? "").Replace("\r\n", "\n").Replace("\r", "\n").Split('\n');
int i = 0;
while (i < aLines.Length && aLines[i].Trim().Length == 0) i++;
if (i < aLines.Length && aLines[i].Trim() == "---") {
for (i++; i < aLines.Length; i++) {
string sMeta = aLines[i].Trim();
if (sMeta == "---" || sMeta == "...") { i++; break; }
Match meta = Regex.Match(sMeta, @"^formulas\s*:\s*['""]?(yes|true|on)['""]?\s*$", RegexOptions.IgnoreCase);
if (meta.Success) bFormulas = true;
}
}
string sHeading = "";
char cFence = '\0'; int iFence = 0;
HashSet<string> setUsed = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
for (; i < aLines.Length; i++) {
string sLine = aLines[i];
if (iFence > 0) { if (InixTable.fenceCloses(sLine, cFence, iFence)) iFence = 0; continue; }
string sInfo;
if (InixTable.fenceOpens(sLine, out cFence, out iFence, out sInfo)) continue;
Match heading = Regex.Match(sLine, @"^\s{0,3}#{1,6}\s+(.*?)\s*#*\s*$");
if (heading.Success) { sHeading = heading.Groups[1].Value; continue; }
if (sLine.IndexOf('|') < 0 || i + 1 >= aLines.Length || !isSeparatorRow(aLines[i + 1])) continue;
List<List<string>> llRows = new List<List<string>>();
llRows.Add(new List<string>(Conversion.markdownCells(sLine)));
for (i += 2; i < aLines.Length && aLines[i].Trim().Length > 0 && aLines[i].IndexOf('|') >= 0; i++)
llRows.Add(new List<string>(Conversion.markdownCells(aLines[i])));
i--;
lsNames.Add(sheetName(sHeading, lllSheets.Count + 1, setUsed));
lllSheets.Add(llRows);
}
} // markdownSheets method

private static bool isSeparatorRow(string sLine) {
string s = (sLine ?? "").Trim();
// A pipe is required, so a line of dashes under a paragraph -- a heading or a rule -- is not a table.
return s.IndexOf('-') >= 0 && s.IndexOf('|') >= 0 && Regex.IsMatch(s, @"^\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?$");
} // isSeparatorRow method

// sheetName: the heading's words as Excel allows a sheet name -- no [ ] : * ? / \, at most 31
// characters, unique in the workbook -- else Sheet and its number.
private static string sheetName(string sHeading, int iSheet, HashSet<string> setUsed) {
string s = Regex.Replace(sHeading ?? "", @"[*_`]", "");
s = Regex.Replace(s, @"\[([^\]]*)\]\([^)]*\)", "$1");
s = Regex.Replace(s, @"[\[\]:*?/\\]", " ");
s = Regex.Replace(s, @"\s+", " ").Trim().Trim('\'');
if (s.Length > 31) s = s.Substring(0, 31).Trim();
if (s.Length == 0) s = "Sheet" + iSheet;
string sName = s;
for (int iCopy = 2; setUsed.Contains(sName); iCopy++) {
string sSuffix = " " + iCopy;
sName = (s.Length + sSuffix.Length > 31 ? s.Substring(0, 31 - sSuffix.Length).Trim() : s) + sSuffix;
}
setUsed.Add(sName);
return sName;
} // sheetName method

private static readonly Regex reNumber = new Regex(@"^-?(0|[1-9][0-9]*)(\.[0-9]+)?$");

// writeWorkbook: the sheets as one workbook, a sheet per table, numbers as numbers, formulas when allowed.
private static void writeWorkbook(string sTarget, List<string> lsNames, List<List<List<string>>> lllSheets, bool bFormulas) {
const string sNs = "http://schemas.openxmlformats.org/spreadsheetml/2006/main";
const string sRelNs = "http://schemas.openxmlformats.org/officeDocument/2006/relationships";
StringBuilder sbTypes = new StringBuilder("<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"><Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/><Default Extension=\"xml\" ContentType=\"application/xml\"/><Override PartName=\"/xl/workbook.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml\"/>");
StringBuilder sbSheets = new StringBuilder(), sbRels = new StringBuilder();
for (int iSheet = 1; iSheet <= lllSheets.Count; iSheet++) {
sbTypes.Append("<Override PartName=\"/xl/worksheets/sheet" + iSheet + ".xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml\"/>");
sbSheets.Append("<sheet name=\"" + System.Security.SecurityElement.Escape(lsNames[iSheet - 1]) + "\" sheetId=\"" + iSheet + "\" r:id=\"rId" + iSheet + "\"/>");
sbRels.Append("<Relationship Id=\"rId" + iSheet + "\" Type=\"" + sRelNs + "/worksheet\" Target=\"worksheets/sheet" + iSheet + ".xml\"/>");
}
sbTypes.Append("</Types>");
using (FileStream stream = new FileStream(sTarget, FileMode.Create))
using (System.IO.Compression.ZipArchive zip = new System.IO.Compression.ZipArchive(stream, System.IO.Compression.ZipArchiveMode.Create)) {
xlsxPart(zip, "[Content_Types].xml", sbTypes.ToString());
xlsxPart(zip, "_rels/.rels", "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Id=\"rId1\" Type=\"" + sRelNs + "/officeDocument\" Target=\"xl/workbook.xml\"/></Relationships>");
xlsxPart(zip, "xl/workbook.xml", "<workbook xmlns=\"" + sNs + "\" xmlns:r=\"" + sRelNs + "\"><sheets>" + sbSheets + "</sheets>" + (bFormulas ? "<calcPr fullCalcOnLoad=\"1\"/>" : "") + "</workbook>");
xlsxPart(zip, "xl/_rels/workbook.xml.rels", "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\">" + sbRels + "</Relationships>");
for (int iSheet = 1; iSheet <= lllSheets.Count; iSheet++) {
List<List<string>> llRows = lllSheets[iSheet - 1];
if (llRows.Count > 1048576) throw new InvalidDataException("The table " + lsNames[iSheet - 1] + " exceeds Excel's row limit.");
StringBuilder sb = new StringBuilder("<worksheet xmlns=\"" + sNs + "\"><sheetData>");
for (int iRow = 1; iRow <= llRows.Count; iRow++) {
sb.Append("<row r=\"" + iRow + "\">");
List<string> lsRow = llRows[iRow - 1];
for (int iColumn = 1; iColumn <= lsRow.Count; iColumn++) {
string sValue = lsRow[iColumn - 1] ?? "";
if (sValue.Length == 0) continue;
if (sValue.Length > 32767) throw new InvalidDataException("A value exceeds Excel's 32767-character cell limit.");
string sRef = xlsxColumn(iColumn) + iRow;
if (iRow > 1 && reNumber.IsMatch(sValue)) sb.Append("<c r=\"" + sRef + "\"><v>" + sValue + "</v></c>");
else if (iRow > 1 && bFormulas && sValue.Length > 1 && sValue[0] == '=') sb.Append("<c r=\"" + sRef + "\"><f>" + System.Security.SecurityElement.Escape(sValue.Substring(1)) + "</f></c>");
else sb.Append("<c r=\"" + sRef + "\" t=\"inlineStr\"><is><t xml:space=\"preserve\">" + System.Security.SecurityElement.Escape(sValue) + "</t></is></c>");
}
sb.Append("</row>");
}
sb.Append("</sheetData></worksheet>");
xlsxPart(zip, "xl/worksheets/sheet" + iSheet + ".xml", sb.ToString());
}
}
} // writeWorkbook method

// toXlsx: the table as a workbook (kit 1.80.0, from ChatGPT's BatCon work, reviewed; Create, not
// CreateNew, so converting again over an earlier result replaces it).
public bool toXlsx(string sTarget) {
const string sNs = "http://schemas.openxmlformats.org/spreadsheetml/2006/main";
List<List<string>> lsAll = new List<List<string>>();
lsAll.Add(lsFields);
lsAll.AddRange(lsRows);
if (lsAll.Count > 1048576 || lsFields.Count > 16384) throw new InvalidDataException("The table exceeds Excel's row or column limit.");
foreach (List<string> lsRow in lsAll) {
if (lsRow.Count > lsFields.Count) throw new InvalidDataException("A row has more values than the header has fields.");
foreach (string sValue in lsRow) if ((sValue ?? "").Length > 32767) throw new InvalidDataException("A value exceeds Excel's 32767-character cell limit.");
}
using (FileStream stream = new FileStream(sTarget, FileMode.Create))
using (System.IO.Compression.ZipArchive zip = new System.IO.Compression.ZipArchive(stream, System.IO.Compression.ZipArchiveMode.Create)) {
xlsxPart(zip, "[Content_Types].xml", "<Types xmlns=\"http://schemas.openxmlformats.org/package/2006/content-types\"><Default Extension=\"rels\" ContentType=\"application/vnd.openxmlformats-package.relationships+xml\"/><Default Extension=\"xml\" ContentType=\"application/xml\"/><Override PartName=\"/xl/workbook.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml\"/><Override PartName=\"/xl/worksheets/sheet1.xml\" ContentType=\"application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml\"/></Types>");
xlsxPart(zip, "_rels/.rels", "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\" Target=\"xl/workbook.xml\"/></Relationships>");
xlsxPart(zip, "xl/workbook.xml", "<workbook xmlns=\"" + sNs + "\" xmlns:r=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships\"><sheets><sheet name=\"Data\" sheetId=\"1\" r:id=\"rId1\"/></sheets></workbook>");
xlsxPart(zip, "xl/_rels/workbook.xml.rels", "<Relationships xmlns=\"http://schemas.openxmlformats.org/package/2006/relationships\"><Relationship Id=\"rId1\" Type=\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet\" Target=\"worksheets/sheet1.xml\"/></Relationships>");
using (Stream streamSheet = zip.CreateEntry("xl/worksheets/sheet1.xml").Open())
using (System.Xml.XmlWriter writer = System.Xml.XmlWriter.Create(streamSheet, new System.Xml.XmlWriterSettings { Encoding = new UTF8Encoding(false), CloseOutput = false })) {
int iRow = 0;
writer.WriteStartDocument();
writer.WriteStartElement("worksheet", sNs);
writer.WriteStartElement("sheetData", sNs);
foreach (List<string> lsRow in lsAll) {
iRow++;
writer.WriteStartElement("row", sNs);
writer.WriteAttributeString("r", iRow.ToString());
int iColumn = 0;
foreach (string sValue in lsRow) {
iColumn++;
writer.WriteStartElement("c", sNs);
writer.WriteAttributeString("r", xlsxColumn(iColumn) + iRow);
writer.WriteAttributeString("t", "inlineStr");
writer.WriteStartElement("is", sNs);
writer.WriteStartElement("t", sNs);
writer.WriteAttributeString("xml", "space", "http://www.w3.org/XML/1998/namespace", "preserve");
writer.WriteString(sValue ?? "");
writer.WriteEndElement();
writer.WriteEndElement();
writer.WriteEndElement();
}
writer.WriteEndElement();
}
writer.WriteEndElement();
writer.WriteEndElement();
writer.WriteEndDocument();
}
}
return true;
}
private static bool xlsxPart(System.IO.Compression.ZipArchive zip, string sName, string sXml) {
using (StreamWriter writer = new StreamWriter(zip.CreateEntry(sName).Open(), new UTF8Encoding(false))) writer.Write(sXml);
return true;
}
private static string xlsxColumn(int iColumn) {
string sColumn = "";
while (iColumn > 0) { iColumn--; sColumn = (char)('A' + iColumn % 26) + sColumn; iColumn /= 26; }
return sColumn;
}

public void toInix(string sTarget) {
// The list-of-records form, through the codec that owns the format, so the
// numbering and the quoting rules are its own rather than a second opinion.
List<Dictionary<string, string>> lsDicts = new List<Dictionary<string, string>>();
foreach (List<string> lsRow in lsRows) {
Dictionary<string, string> dRow = new Dictionary<string, string>();
for (int i = 0; i < lsFields.Count; i++) {
string sValue = i < lsRow.Count ? lsRow[i] : "";
if (sValue == null) sValue = "";
dRow[lsFields[i]] = sValue;
}
lsDicts.Add(dRow);
}
InixCodec.writeAsTable(sTarget, lsFields, lsDicts);
} // toInix method

public void toSeparated(string sTarget, char cSeparator) {
StringBuilder sb = new StringBuilder();
sb.Append(separatedRow(lsFields, cSeparator));
foreach (List<string> lsRow in lsRows) {
List<string> lsPadded = new List<string>(lsRow);
while (lsPadded.Count < lsFields.Count) lsPadded.Add("");
sb.Append(separatedRow(lsPadded, cSeparator));
}
// A byte order mark, because a spreadsheet opening a .csv without one guesses
// the code page and turns every accented letter into rubbish.
File.WriteAllText(sTarget, sb.ToString(), new UTF8Encoding(true));
} // toSeparated method

private static string separatedRow(List<string> lsValues, char cSeparator) {
StringBuilder sb = new StringBuilder();
for (int i = 0; i < lsValues.Count; i++) {
if (i > 0) sb.Append(cSeparator);
string sValue = lsValues[i] == null ? "" : lsValues[i];
// NO CELL BECOMES A FORMULA (8 October 2026, from an audit by another AI): a
// value beginning = or @ -- or + or - when it is not a number -- became a live
// formula when the file was opened in a spreadsheet, and file names and text
// come from anywhere. Such a cell starts with an apostrophe, shown as plain
// text; numbers such as -5 are left exactly as they are.
if (sValue.Length > 0) {
char cFirst = sValue[0];
double nIgnored;
bool bNumber = double.TryParse(sValue, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out nIgnored);
if (cFirst == '=' || cFirst == '@' || cFirst == '\t' || cFirst == '\r' || ((cFirst == '+' || cFirst == '-') && !bNumber)) sValue = "'" + sValue;
}
// Quoted when it has to be, and not otherwise: a file full of needless
// quotes is harder to read and no more correct.
bool bNeed = sValue.IndexOf(cSeparator) >= 0 || sValue.IndexOf('"') >= 0
|| sValue.IndexOf('\n') >= 0 || sValue.IndexOf('\r') >= 0;
if (bNeed) sb.Append('"').Append(sValue.Replace("\"", "\"\"")).Append('"');
else sb.Append(sValue);
}
sb.Append("\r\n");
return sb.ToString();
} // separatedRow method

public void toMarkdown(string sTarget) {
File.WriteAllText(sTarget, markdownText(), new UTF8Encoding(true));
} // toMarkdown method

public string markdownText() {
// A pipe table. A pipe inside a value is escaped, or it would end the cell.
StringBuilder sb = new StringBuilder();
sb.Append(markdownRow(lsFields));
List<string> lsRule = new List<string>();
foreach (string sField in lsFields) lsRule.Add("---");
sb.Append(markdownRow(lsRule));
foreach (List<string> lsRow in lsRows) {
List<string> lsPadded = new List<string>(lsRow);
while (lsPadded.Count < lsFields.Count) lsPadded.Add("");
sb.Append(markdownRow(lsPadded));
}
return sb.ToString();
} // markdownText method

private static string markdownRow(List<string> lsValues) {
StringBuilder sb = new StringBuilder("|");
foreach (string sValue in lsValues) {
string sCell = sValue == null ? "" : sValue;
sCell = sCell.Replace("|", "\\|").Replace("\r\n", " ").Replace('\n', ' ').Replace('\r', ' ');
sb.Append(' ').Append(sCell).Append(" |");
}
sb.Append("\r\n");
return sb.ToString();
} // markdownRow method

private bool viaPandoc(string sTarget, out string sError) {
// Written as a Markdown pipe table and handed to Pandoc, which turns it into a
// real table in a Word document, a web page or an OpenDocument file. One
// intermediate serves every one of them.
sError = "";
if (!Homer.Conversion.havePandoc()) {
sError = "Pandoc is not installed, and it is what makes a "
+ Path.GetExtension(sTarget).ToLower() + " table. "
+ "Run installPandoc.cmd in the FileDir folder as an administrator.";
return false;
}
string sTemp = Path.Combine(Path.GetTempPath(),
Path.GetFileNameWithoutExtension(sTarget) + "_" + Guid.NewGuid().ToString("N").Substring(0, 8) + ".md");
try {
File.WriteAllText(sTemp, markdownText(), new UTF8Encoding(true));
bool bMade = Homer.Conversion.convertFile(sTemp, sTarget, out sError);
return bMade;
}
finally {
try { if (File.Exists(sTemp)) File.Delete(sTemp); }
catch (Exception) { }
}
} // viaPandoc method

} // Table class

} // Homer namespace
