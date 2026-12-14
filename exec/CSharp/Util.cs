// Util.cs -- part of the shared Homer toolkit (namespace Homer).
//
// String utilities, written in Camel Type and ported from Jamal Mazrui's
// HomerLib.vbs so the VBScript and C# Homer libraries share one naming
// convention and behavior. FileDir, EdSharp, and DbDo can all use this
// single implementation instead of each carrying its own copy. Compiled
// directly into the host assembly alongside the other Homer .cs files;
// no COM registration, no strong name, no GAC.

using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Windows.Forms;
using Microsoft.VisualBasic;
using Microsoft.Win32;

namespace Homer {

public static class Util {

// STORED PARTS (kit 1.94.0, from DbDo's look and prime, 29 Oct 2026). A value
// built of parts -- a record's name from its title and author, a key from
// several fields -- is stored with the parts joined by ASCII 31, the unit
// separator, which never occurs in real text, so it always splits back into
// exact parts. Nobody meets the character raw: the screen joins parts with a
// space, text exports with a semicolon and a space, and speech says each part
// in its own call (Say.sayParts(Util.aPartsOf(sValue))), so the pause between
// calls marks each boundary with no punctuation word.
public const char PartSeparator = (char)31;
public const string ExportSeparator = "; ";
public const string ScreenSeparator = " ";

// aPartsOf: split a stored value into its parts; empty input gives none.
public static string[] aPartsOf(string sValue) {
    if (string.IsNullOrEmpty(sValue)) return new string[0];
    return sValue.Split(PartSeparator);
}

// sJoinParts: store parts as one value, joined by the unit separator.
public static string sJoinParts(IEnumerable<string> parts) {
    return string.Join(PartSeparator.ToString(), parts);
}

// sScreenText: a stored value as shown on screen -- parts joined by a space.
// A value with no separator comes back unchanged.
public static string sScreenText(string sValue) {
    if (string.IsNullOrEmpty(sValue) || sValue.IndexOf(PartSeparator) < 0) return sValue ?? "";
    return string.Join(ScreenSeparator, aPartsOf(sValue));
}

// sExportText: a stored value as written to a text export (CSV, TSV, HTML,
// Markdown, inix, spreadsheet) -- parts joined by a semicolon and a space.
public static string sExportText(string sValue) {
    if (string.IsNullOrEmpty(sValue) || sValue.IndexOf(PartSeparator) < 0) return sValue ?? "";
    return string.Join(ExportSeparator, aPartsOf(sValue));
}

// Section break (with form feed) and end-of-document marker, used when
// concatenating documents; formerly Lbc.SB and Lbc.EOD.
public static string sSectionBreak = "\r\n----------\r\n\f\r\n";
public static string sEndOfDocument = "\r\n----------\r\nEnd of Document\r\n";

// runResponsive: does a long job without the window going "Not Responding" (15 October 2026). FileDir's Zip then
// Delete compressed about 200 MB and tested the archive on the window's own thread; Windows marked FileDir "Not
// Responding" and JAWS lost its way, so the program was killed while it was still working. The job runs on a
// background thread, and this thread keeps answering Windows until it ends. The window is disabled meanwhile, so
// no keystroke starts a second command halfway through the first, and focus goes back where it was afterwards.
// Every iSayEvery seconds fnSay is called, on THIS thread -- screen reader calls do not belong on a background
// thread -- with the seconds so far, to say how long it has taken. An error in the job is thrown again here, so
// the caller handles it as before. The job must not touch the window or speak.
public static void runResponsive(Form frm, Action fnWork, int iSayEvery, Action<int> fnSay) {
Exception oError = null;
Control ctlFocused = null;
bool bWasEnabled = true;
System.Threading.Thread oThread = new System.Threading.Thread(delegate() {
try { fnWork(); }
catch (Exception ex) { oError = ex; }
});
oThread.IsBackground = true;
oThread.SetApartmentState(System.Threading.ApartmentState.STA);
if (frm != null) {
ctlFocused = frm.ActiveControl;
bWasEnabled = frm.Enabled;
frm.Enabled = false;
}
DateTime dtStart = DateTime.Now;
int iNextSay = iSayEvery;
try {
oThread.Start();
while (!oThread.Join(100)) {
Application.DoEvents();
int iSeconds = (int) (DateTime.Now - dtStart).TotalSeconds;
if (iSayEvery > 0 && fnSay != null && iSeconds >= iNextSay) {
try { fnSay(iSeconds); } catch (Exception) { }
iNextSay = iNextSay + iSayEvery;
}
}
}
finally {
if (frm != null) {
frm.Enabled = bWasEnabled;
try {
frm.Activate();
if (ctlFocused != null && ctlFocused.CanFocus) ctlFocused.Focus();
}
catch (Exception) { }
}
}
if (oError != null) throw new Exception(oError.Message, oError);
} // runResponsive method

// Human-readable byte size, e.g. "1.5 K". (Not in HomerLib; kept here
// because FileDir's listings rely on it.)
public static string formatBytes(long lBytes) {
double nValue = 0;
string sSuffix = "";
if (lBytes < 1024d) { nValue = lBytes; sSuffix = ""; }
else if (lBytes < Math.Pow(1024d, 2)) { nValue = lBytes / 1024d; sSuffix = "K"; }
else if (lBytes < Math.Pow(1024d, 3)) { nValue = lBytes / Math.Pow(1024d, 2); sSuffix = "M"; }
else if (lBytes < Math.Pow(1024d, 4)) { nValue = lBytes / Math.Pow(1024d, 3); sSuffix = "G"; }
else if (lBytes < Math.Pow(1024d, 5)) { nValue = lBytes / Math.Pow(1024d, 4); sSuffix = "T"; }
nValue = Math.Round(nValue, 1);
return nValue.ToString() + " " + sSuffix;
} // formatBytes method

// Singular or plural form, depending on whether the count equals one.
// Argument order matches HomerLib's StringPlural(sItem, iCount).
public static string spokenLength(double nSeconds) {
// A LENGTH IS SAID IN WORDS. A screen reader reads "19:00" as nineteen
// hundred hours and "1:06:06" as a time of day, so how long something runs
// or took is never written as a clock reading: "19 minutes", "1 hour and 6
// minutes", "45 seconds". A clock reading is only for a POSITION -- where
// in a film or a recording something is.
int iHours, iMinutes, iWhole;
iWhole = (int) Math.Round(nSeconds);
if (iWhole < 60) return iWhole.ToString() + (iWhole == 1 ? " second" : " seconds");
iHours = iWhole / 3600;
iMinutes = (int) Math.Round((iWhole - iHours * 3600) / 60.0);
if (iMinutes >= 60) { iHours = iHours + 1; iMinutes = 0; }
if (iHours == 0) return iMinutes.ToString() + (iMinutes == 1 ? " minute" : " minutes");
if (iMinutes == 0) return iHours.ToString() + (iHours == 1 ? " hour" : " hours");
return iHours.ToString() + (iHours == 1 ? " hour" : " hours") + " and " + iMinutes.ToString() + (iMinutes == 1 ? " minute" : " minutes");
} // spokenLength method

public static byte[] readSample(string sFile, int iMost) {
// The first bytes of a file, at most iMost of them.
try {
using (FileStream fs = new FileStream(sFile, FileMode.Open, FileAccess.Read, FileShare.ReadWrite)) {
int iWanted = (int) Math.Min((long) iMost, fs.Length);
byte[] aBytes = new byte[iWanted];
int iRead = 0;
while (iRead < iWanted) {
int iThis = fs.Read(aBytes, iRead, iWanted - iRead);
if (iThis <= 0) break;
iRead += iThis;
}
if (iRead == iWanted) return aBytes;
byte[] aShort = new byte[iRead];
Array.Copy(aBytes, aShort, iRead);
return aShort;
}
}
catch (Exception) {
return new byte[0];
}
} // readSample method

public static bool looksLikeText(string sFile) {
// Whether a file is text at all.
//
// NOTHING ASKED THIS BEFORE, and two commands needed it. Reporting the
// "encoding" of a JPEG is meaningless, and CONVERTING one is destructive: the
// converter reads the bytes as text and writes them back, which rewrites every
// byte it could not decode. A picture would survive as a .bak and nothing else.
//
// A byte of zero is the test. Text in any encoding this deals with does not
// contain one, and virtually every binary format does within its first few
// hundred bytes. UTF-16 is the exception -- it is full of zero bytes -- so a
// byte-order mark settles it before the question is asked.
byte[] aBytes = readSample(sFile, 8192);
if (aBytes.Length == 0) return true;          // an empty file is text enough
if (aBytes.Length >= 2) {
if (aBytes[0] == 0xFF && aBytes[1] == 0xFE) return true;
if (aBytes[0] == 0xFE && aBytes[1] == 0xFF) return true;
}
foreach (byte b in aBytes) if (b == 0) return false;
return true;
}

public static string stringPlural(string sItem, int iCount) {
string sReturn = iCount.ToString() + " " + sItem;
if (iCount != 1) sReturn += "s";
return sReturn;
} // stringPlural method

public static string stringQuote(string sText) {
return "\"" + sText + "\"";
} // stringQuote method

public static string stringSingleQuote(string sText) {
return "'" + sText + "'";
} // stringSingleQuote method

public static string stringUnquote(string sText) {
if (sText.Length >= 2 && stringLead(sText, "\"", false) && stringTrail(sText, "\"", false)) return sText.Substring(1, sText.Length - 2);
return sText;
} // stringUnquote method

public static string stringSingleUnquote(string sText) {
if (sText.Length >= 2 && stringLead(sText, "'", false) && stringTrail(sText, "'", false)) return sText.Substring(1, sText.Length - 2);
return sText;
} // stringSingleUnquote method

public static bool stringEqual(string s1, string s2) {
return String.Compare(s1, s2, false) == 0;
} // stringEqual method

// switchName: a command-line switch's name in lowercase, whatever its prefix (kit 1.80.1): "/Force",
// "-force" and "--force" all give "force"; anything else, a path or a value, gives "". The suite's one
// convention (homer-code): a switch is documented as /switch and accepted with /, - or --.
public static string switchName(string sArgument) {
if (string.IsNullOrEmpty(sArgument) || sArgument.Length < 2) return "";
string sName;
if (sArgument.StartsWith("--")) sName = sArgument.Substring(2);
else if (sArgument[0] == '/' || sArgument[0] == '-') sName = sArgument.Substring(1);
else return "";
if (sName.Length == 0 || !char.IsLetter(sName[0])) return "";
return sName.ToLowerInvariant();
} // switchName method

public static bool stringEquiv(string s1, string s2) {
return String.Compare(s1, s2, true) == 0;
} // stringEquiv method

public static string stringCapitalize(string sText) {
if (sText.Length > 0) return Char.ToUpper(sText[0]) + sText.Substring(1);
return sText;
} // stringCapitalize method

public static string stringProper(string sText) {
if (sText.Length > 0) return Char.ToUpper(sText[0]) + sText.Substring(1).ToLower();
return sText;
} // stringProper method

public static bool stringContains(string sText, string sMatch, bool bIgnoreCase) {
return sText.IndexOf(sMatch, bIgnoreCase ? StringComparison.OrdinalIgnoreCase : StringComparison.Ordinal) >= 0;
} // stringContains method

public static bool stringLead(string sText, string sLead, bool bIgnoreCase) {
if (sLead.Length > sText.Length) return false;
return String.Compare(sText.Substring(0, sLead.Length), sLead, bIgnoreCase) == 0;
} // stringLead method

public static bool stringTrail(string sText, string sTrail, bool bIgnoreCase) {
if (sTrail.Length > sText.Length) return false;
return String.Compare(sText.Substring(sText.Length - sTrail.Length), sTrail, bIgnoreCase) == 0;
} // stringTrail method

public static bool stringStartsWith(string sText, string sLead, bool bIgnoreCase) {
return stringLead(sText, sLead, bIgnoreCase);
} // stringStartsWith method

public static bool stringEndsWith(string sText, string sTrail, bool bIgnoreCase) {
return stringTrail(sText, sTrail, bIgnoreCase);
} // stringEndsWith method

public static string stringChopLeft(string sText, int iCount) {
iCount = Math.Min(iCount, sText.Length);
return sText.Substring(iCount);
} // stringChopLeft method

public static string stringChopRight(string sText, int iCount) {
iCount = Math.Min(iCount, sText.Length);
return sText.Substring(0, sText.Length - iCount);
} // stringChopRight method

public static string stringPadLeft(string sText, int iLength, string sChar) {
int iPad = 0;
if (iLength > sText.Length) iPad = iLength - sText.Length;
return new String(sChar.Length > 0 ? sChar[0] : ' ', iPad) + sText;
} // stringPadLeft method

public static string stringPadRight(string sText, int iLength, string sChar) {
int iPad = 0;
if (iLength > sText.Length) iPad = iLength - sText.Length;
return sText + new String(sChar.Length > 0 ? sChar[0] : ' ', iPad);
} // stringPadRight method

public static string stringReplaceAll(string sText, string sMatch, string sReplace) {
if (sReplace.IndexOf(sMatch) >= 0) return sText;
string sReturn = sText;
while (sReturn.IndexOf(sMatch) >= 0) sReturn = sReturn.Replace(sMatch, sReplace);
return sReturn;
} // stringReplaceAll method

public static int stringCount(string sText, string sChar) {
return sText.Length - sText.Replace(sChar, "").Length;
} // stringCount method

public static string stringTrimWhiteSpace(string sText) {
return sText.Trim();
} // stringTrimWhiteSpace method

public static string stringConvertToMacLineBreak(string sText) {
sText = sText.Replace("\r\n", "\r");
sText = sText.Replace("\n", "\r");
return sText;
} // stringConvertToMacLineBreak method

public static string stringConvertToUnixLineBreak(string sText) {
sText = sText.Replace("\r\n", "\n");
sText = sText.Replace("\r", "\n");
return sText;
} // stringConvertToUnixLineBreak method

public static string stringConvertToWinLineBreak(string sText) {
sText = sText.Replace("\r\n", "\n");
sText = sText.Replace("\r", "\n");
sText = sText.Replace("\n", "\r\n");
return sText;
} // stringConvertToWinLineBreak method

// Convert common smart punctuation to ASCII. Reconstructed with explicit
// Unicode code points (the original Lbc literals were codepage-mangled).
public static string stringConvertQuotes(string sText) {
string sReturn = sText.Replace("\u201C", "\"");
sReturn = sReturn.Replace("\u201D", "\"");
sReturn = sReturn.Replace("\u2018", "'");
sReturn = sReturn.Replace("\u2019", "'");
sReturn = sReturn.Replace("\u2013", "-");
sReturn = sReturn.Replace("\u2014", "-");
sReturn = sReturn.Replace("\u2026", "...");
sReturn = sReturn.Replace(((char) 65533).ToString(), "'");
return sReturn;
} // stringConvertQuotes method

// ---- COM reflection helpers (late binding), ported from Lbc ----

public static object createObject(string sProgID) {
Type t = Type.GetTypeFromProgID(sProgID);
return Activator.CreateInstance(t);
} // createObject method

public static object objectMethod(string sProgID, string sMethod, object[] aArgs) {
Type t = Type.GetTypeFromProgID(sProgID);
object o = Activator.CreateInstance(t);
return t.InvokeMember(sMethod, BindingFlags.InvokeMethod, null, o, aArgs);
} // objectMethod method

public static object callMethod(object o, string sMethod, object[] aArgs) {
return o.GetType().InvokeMember(sMethod, BindingFlags.InvokeMethod, null, o, aArgs);
} // callMethod method

public static object callMethod(object o, string sMethod) {
return callMethod(o, sMethod, new object[] {});
} // callMethod method

public static object callMethod(object o, string sMethod, string sValue) {
return callMethod(o, sMethod, new object[] {sValue});
} // callMethod method

public static object callMethod(object o, string sMethod, int iValue) {
return callMethod(o, sMethod, new object[] {iValue});
} // callMethod method

public static object setProperty(object o, string sProperty, object[] aArgs) {
return o.GetType().InvokeMember(sProperty, BindingFlags.SetProperty, null, o, aArgs);
} // setProperty method

public static object setProperty(object o, string sProperty, string sValue) {
return setProperty(o, sProperty, new object[] {sValue});
} // setProperty method

public static object setProperty(object o, string sProperty, int iValue) {
return setProperty(o, sProperty, new object[] {iValue});
} // setProperty method

public static object getProperty(object o, string sProperty, object[] aArgs) {
return o.GetType().InvokeMember(sProperty, BindingFlags.GetProperty, null, o, aArgs);
} // getProperty method

public static object getProperty(object o, string sProperty) {
return getProperty(o, sProperty, new object[] {});
} // getProperty method

// ---- File utilities, ported from Lbc ----

public static string file2String(string sFile) {
if (!File.Exists(sFile)) return "";
StreamReader textReader = new StreamReader(sFile);
string sBody = textReader.ReadToEnd();
textReader.Close();
return sBody;
} // file2String method

public static void string2File(string sBody, string sFile) {
StreamWriter textWriter = new StreamWriter(sFile);
textWriter.Write(sBody);
textWriter.Close();
} // string2File method

// SAFE REPLACEMENT (14 October 2026, from an audit by another AI). Several apps wrote straight over a file, deleted a
// backup before its successor existed, or reused one fixed recovery name and so deleted the last recovery copy. These
// four functions are the one way a Homer app replaces a file or keeps a recovery copy:
// stagingPath gives a unique name beside the target, so the final swap stays on one volume; replaceFileSafely commits a
// complete staged file over the target, keeping the target's previous content as the backup, and leaves the target as
// it was if anything fails; recoveryPath gives a recovery name that does not exist yet; writeTextSafely writes text by
// staging and replacing.

public static string stagingPath(string sTarget) {
string sFull = Path.GetFullPath(sTarget);
return Path.Combine(Path.GetDirectoryName(sFull), "~" + Path.GetFileName(sFull) + "." + Guid.NewGuid().ToString("N").Substring(0, 8) + ".tmp");
} // stagingPath method

// A FILE KNOWN BY WHAT IS IN IT (14 October 2026, from an audit by another AI). The SHA-256 of a file's bytes, in
// lowercase hexadecimal. A file's size and time say only that nothing obvious changed: a recording replaced by another
// of the same length, with its time kept, passed as the same file, and a transcript of the old one was credited to the
// new. Read in one-megabyte blocks, shared for reading, so a file another program has open can still be fingerprinted.
public static string fileSha256(string sPath) {
using (System.Security.Cryptography.SHA256 oHash = System.Security.Cryptography.SHA256.Create())
using (FileStream oStream = new FileStream(sPath, FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1048576)) {
byte[] aHash = oHash.ComputeHash(oStream);
return BitConverter.ToString(aHash).Replace("-", "").ToLowerInvariant();
}
} // fileSha256 method

public static string recoveryPath(string sPath) {
// A name that does not exist yet: the path, ".recovery-", the date and time, and a number if that is taken too.
string sFull = Path.GetFullPath(sPath).TrimEnd(Path.DirectorySeparatorChar);
string sCandidate = sFull + ".recovery-" + DateTime.Now.ToString("yyyyMMdd-HHmmss");
if (!File.Exists(sCandidate) && !Directory.Exists(sCandidate)) return sCandidate;
for (int i = 2; i < 1000; i++) {
string sTry = sCandidate + "-" + i.ToString();
if (!File.Exists(sTry) && !Directory.Exists(sTry)) return sTry;
}
return sCandidate + "-" + Guid.NewGuid().ToString("N").Substring(0, 8);
} // recoveryPath method

public static string replaceFileSafely(string sStaged, string sTarget, string sBackup) {
// sStaged must be complete. sBackup is where the target's previous content is kept, or "" for no backup.
//
// TWO COMPLETE COPIES AT EVERY MOMENT (14 October 2026, from an audit by another AI). When File.Replace was refused, the
// fallback copied the new file over the target, so a full disk or an interrupted copy could leave it truncated, and with
// no backup asked for, no copy of the old content remained; and a backup that could not be rotated after the target was
// replaced made the whole call throw, so a caller reported "unchanged" of a file that had changed. Now:
//   - The fallback is two renames on one volume, each atomic: the old file aside to a recovery name, the new file into
//     place. If the second fails, the old file is put back; if even that fails, the error names where both are.
//   - This throws only when the target was NOT replaced; then the target holds its old content, or the message says
//     where the old and new content are. sStaged is never deleted on a failure.
//   - Once the target is replaced, a backup that cannot be rotated is not an error: the return value is a warning that
//     names where the previous content is kept. "" means everything was done.
//   - The backup is rotated by an atomic swap, so an earlier backup is kept until its successor is in place.
// Tested before it was written here, by a simulation with every combination of failures: 256 runs, none losing a copy
// or misreporting the result.
if (!File.Exists(sStaged)) throw new FileNotFoundException("The staged file to commit is missing.", sStaged);
if (!File.Exists(sTarget)) {
File.Move(sStaged, sTarget);
return "";
}
string sNewBackup = (sBackup == null || sBackup == "") ? null : stagingPath(sBackup);
bool bReplaced = false;
try {
File.Replace(sStaged, sTarget, sNewBackup, true);
bReplaced = true;
}
catch (PlatformNotSupportedException) { }
catch (IOException oError) {
// A sharing violation (the target is open elsewhere) is not worked around: renaming an open file fails the same way.
if (oError.HResult == unchecked((int) 0x80070020)) throw;
}
if (bReplaced) return (sNewBackup == null) ? "" : rotateBackup(sNewBackup, sBackup);
string sHold = recoveryPath(sTarget);
File.Move(sTarget, sHold);
try {
File.Move(sStaged, sTarget);
}
catch (Exception oError) {
try {
File.Move(sHold, sTarget);
}
catch (Exception) {
throw new IOException("The new file could not be put in place, and the old one could not be put back. The old content is at "
+ sHold + "; the new content is at " + sStaged + ".", oError);
}
throw;
}
if (sNewBackup != null) return rotateBackup(sHold, sBackup);
try {
File.Delete(sHold);
return "";
}
catch (Exception oError) {
return "The file was replaced; its previous content could not be removed and is kept at " + sHold + " (" + oError.Message + ").";
}
} // replaceFileSafely method

private static string rotateBackup(string sFrom, string sBackup) {
// The previous content, at sFrom, becomes the backup by an atomic swap, so an earlier backup stays until this one is in
// place. "" when done; otherwise a warning naming where the previous content is kept.
if (sFrom == null || !File.Exists(sFrom)) return "";
try {
if (File.Exists(sBackup)) File.Replace(sFrom, sBackup, null, true);
else File.Move(sFrom, sBackup);
return "";
}
catch (Exception oError) {
return "The file was replaced; its previous content could not become the backup " + sBackup + " and is kept at " + sFrom
+ " (" + oError.Message + ").";
}
} // rotateBackup method

public static string writeTextSafely(string sTarget, string sText, Encoding encoding, string sBackup) {
// Writes the text beside the target, then commits it with replaceFileSafely. Returns its warning, "" when everything
// was done. On a failure the staged copy is removed while the target is still there, since the caller holds the text
// and the target is as it was; it is kept only when the target is not there -- the old file moved aside and not put
// back -- since the staged copy may then be the only complete new one, and the error names it.
string sStaged = stagingPath(sTarget);
try {
File.WriteAllText(sStaged, sText, encoding);
return replaceFileSafely(sStaged, sTarget, sBackup);
}
catch {
try { if (File.Exists(sTarget) && File.Exists(sStaged)) File.Delete(sStaged); } catch { }
throw;
}
} // writeTextSafely method

public static string getUniqueName(string sSource) {
if (!Directory.Exists(sSource) && !File.Exists(sSource)) return sSource;
string sTarget = "";
string sDir = Path.GetDirectoryName(sSource);
string sRoot = Regex.Replace(Path.GetFileNameWithoutExtension(sSource), @"_\d\d$", "");
string sExt = Path.GetExtension(sSource);
for (int i = 1; i < 100; i++) {
sTarget = Path.Combine(sDir, sRoot + "_" + i.ToString().PadLeft(2, '0') + sExt);
if (!Directory.Exists(sTarget) && !File.Exists(sTarget)) break;
}
if (Directory.Exists(sTarget) || File.Exists(sTarget)) sTarget = "";
return sTarget;
} // getUniqueName method

public static string getUniqueFileName(string sSource) {
if (!Directory.Exists(sSource) && !File.Exists(sSource)) return sSource;
string sTarget = "";
string sDir = Path.GetDirectoryName(sSource);
string sRoot = Regex.Replace(Path.GetFileNameWithoutExtension(sSource), @"_\d\d$", "");
string sExt = Path.GetExtension(sSource);
for (int i = 1; i < 1000; i++) {
sTarget = Path.Combine(sDir, sRoot + "_" + i.ToString().PadLeft(3, '0') + sExt);
if (!Directory.Exists(sTarget) && !File.Exists(sTarget)) break;
}
return sTarget;
} // getUniqueFileName method

public static string getLegalFileRoot(string sRoot) {
StringBuilder sb = new StringBuilder();
for (int i = 0; i < sRoot.Length; i++) {
if (Char.IsLetterOrDigit(sRoot, i)) sb.Append(sRoot.Substring(i, 1));
else sb.Append("_");
}
string sReturn = Regex.Replace(sb.ToString(), @"_+", "_");
sReturn = sReturn.Trim(new char[] {'_', ' '});
sReturn = sReturn.Replace("_", " ").Trim();
return sReturn;
} // getLegalFileRoot method

public static string getExtensions(string[] aFiles) {
List<string> ls = new List<string>(aFiles.Length);
foreach (string sFile in aFiles) {
string sExt = Path.GetExtension(sFile).TrimStart('.').ToLower();
if (sExt.Length > 0 && !ls.Contains(sExt)) ls.Add(sExt);
}
ls.Sort();
return String.Join(" ", ls.ToArray());
} // getExtensions method

public static string[] getFilesWithExtensions(string[] aFiles, string sExtensions) {
string[] aResults = ("." + sExtensions.Trim().Replace(" ", " .")).Split(' ');
List<string> ls = new List<string>(aFiles);
for (int i = ls.Count - 1; i >= 0; i--) {
if (Array.IndexOf(aResults, Path.GetExtension(ls[i]).ToLower()) == -1) ls.RemoveAt(i);
}
return ls.ToArray();
} // getFilesWithExtensions method

public static string getPathType(string sPath) {
if (Directory.Exists(sPath)) return "Folder";
object oSystem = createObject("Scripting.FileSystemObject");
object oFile = callMethod(oSystem, "GetFile", new object[] {sPath});
return (string) getProperty(oFile, "Type");
} // getPathType method

public static string getLfn(string sPath) {
object oShell = createObject("WScript.Shell");
object oShortcut = callMethod(oShell, "CreateShortcut", "temp.lnk");
setProperty(oShortcut, "TargetPath", sPath);
return (string) getProperty(oShortcut, "TargetPath");
} // getLfn method

// localPath: a path as a person types or pastes it, made a Windows path (kit 1.270.0, 22 November 2026, Jamal's
// request). He pasted file:///C:/Program%20Files/ScanMaster/help/ from a browser's address bar, and FileDir did not
// know it for a folder. Now, in every Homer box that takes a path:
//   - surrounding quotes and spaces go, as Explorer's "Copy as path" leaves quotes;
//   - a file: url becomes the local path, its %20 and other escapes decoded, and file://server/share a UNC path;
//   - environment variables such as %USERPROFILE% are expanded;
//   - forward slashes count as backslashes, so C:/Users/Jamal works, and //server/share is \server\share;
//   - a trailing slash is dropped, except at a drive's root, and a bare C: means C:\.
// Anything else is returned as typed, so a relative name still means what it meant.
public static string localPath(string sTyped) {
string sPath = (sTyped ?? "").Trim();
if (sPath.Length >= 2 && sPath.StartsWith("\"") && sPath.EndsWith("\"")) sPath = sPath.Substring(1, sPath.Length - 2).Trim();
if (sPath.StartsWith("file:", StringComparison.OrdinalIgnoreCase)) {
try {
Uri uri = new Uri(sPath);
if (uri.IsFile || uri.IsUnc) sPath = uri.LocalPath;
}
catch (UriFormatException) {
sPath = Uri.UnescapeDataString(Regex.Replace(sPath, "^file:/*", "", RegexOptions.IgnoreCase));
}
}
if (sPath.IndexOf('%') >= 0) sPath = Environment.ExpandEnvironmentVariables(sPath);
sPath = sPath.Replace('/', '\\');
if (sPath.Length == 2 && sPath[1] == ':') sPath += "\\";
if (sPath.Length > 3 && sPath.EndsWith("\\") && !sPath.EndsWith(":\\")) sPath = sPath.TrimEnd('\\');
return sPath;
} // localPath method

[DllImport("kernel32.dll", CharSet = CharSet.Auto, EntryPoint = "GetShortPathName")]
static extern int getShortPathName(string sPath, StringBuilder sbShort, int iLength);

public static string getShortPath(string sLfn) {
StringBuilder sbShort = new StringBuilder(255);
getShortPathName(sLfn, sbShort, sbShort.Capacity);
return sbShort.ToString();
} // getShortPath method


// ---- Character encodings (replaces the Encoding.exe utility) ----
//
// Encoding.exe offered three things this code reproduces: detection of a file's
// encoding, a list of encodings to choose from, and conversion with an optional
// .bak backup.  Two of its conventions are kept because they matter in practice
// and .NET has no name for either:
//
//   utf-8b   UTF-8 WITH a byte-order mark   (what most Windows programs expect)
//   utf-8n   UTF-8 with NO byte-order mark  (the norm on Linux and the Mac)
//
// and one pseudo-encoding:
//
//   asciify  reduce to ASCII, transliterating what can be transliterated -- an
//            accented letter loses its accent, a curly quote becomes a straight
//            one, an ellipsis becomes three periods -- rather than dropping the
//            character outright.

public static string[] getEncodingNames() {
// The names offered to the user: the two UTF-8 conventions and asciify first,
// then every encoding this computer actually has.
List<string> lsNames = new List<string>();
lsNames.Add("asciify");
lsNames.Add("utf-8b");
lsNames.Add("utf-8n");
foreach (EncodingInfo encodingInfo in Encoding.GetEncodings()) lsNames.Add(encodingInfo.Name.ToLower());
lsNames.Sort(StringComparer.OrdinalIgnoreCase);
return lsNames.ToArray();
} // getEncodingNames method

public static Encoding getEncodingByName(string sName) {
// Turn a name from the list above into an Encoding.  Returns null for "asciify",
// which is not an encoding but a transformation the caller applies first.
string sKey = sName.Trim().ToLower().Replace("-", "").Replace("_", "");
if (sKey == "asciify") return null;
if (sKey == "utf8b" || sKey == "utf8sig") return new UTF8Encoding(true);
if (sKey == "utf8n") return new UTF8Encoding(false);
if (sKey == "utf8") return new UTF8Encoding(true);   // Windows convention: with BOM
return Encoding.GetEncoding(sName.Trim());
} // getEncodingByName method

public static string getFileEncodingName(string sFile) {
// The name to REPORT for a file, using the utf-8b / utf-8n distinction so the
// answer says whether a byte-order mark is present -- which is exactly what the
// user needs to know, and what a bare "utf-8" would hide.
Encoding en = getFileEncoding(sFile);
if (en is UTF8Encoding) return hasBom(sFile) ? "utf-8b" : "utf-8n";
return en.WebName.ToLower();
} // getFileEncodingName method

public static bool hasBom(string sFile) {
try {
byte[] aBom = new byte[3];
using (FileStream fs = new FileStream(sFile, FileMode.Open, FileAccess.Read, FileShare.Read)) { fs.Read(aBom, 0, 3); }
return (aBom[0] == 0xEF && aBom[1] == 0xBB && aBom[2] == 0xBF);
}
catch { return false; }
} // hasBom method

public static string asciify(string sText) {
// Reduce text to ASCII, transliterating rather than discarding wherever possible.
// Decomposing to NFD splits an accented letter into its base letter plus a
// combining mark, so dropping the marks leaves the base letter ("e" for an
// e-acute).  A few punctuation characters have no decomposition and are mapped by
// hand.  Anything still above ASCII after that is dropped, as Encoding.exe did.
if (sText == null || sText.Length == 0) return "";
sText = sText.Replace("\u2018", "'").Replace("\u2019", "'");
sText = sText.Replace("\u201C", "\"").Replace("\u201D", "\"");
sText = sText.Replace("\u2013", "-").Replace("\u2014", "--");
sText = sText.Replace("\u2026", "...");
sText = sText.Replace("\u00A0", " ");
sText = sText.Replace("\u00AB", "<<").Replace("\u00BB", ">>");
sText = sText.Replace("\u00E6", "ae").Replace("\u00C6", "AE");
sText = sText.Replace("\u00F8", "o").Replace("\u00D8", "O");
sText = sText.Replace("\u00DF", "ss");
sText = sText.Replace("\u20AC", "EUR").Replace("\u00A3", "GBP");
string sNormal = sText.Normalize(NormalizationForm.FormD);
StringBuilder sb = new StringBuilder(sNormal.Length);
foreach (char c in sNormal) {
if (System.Globalization.CharUnicodeInfo.GetUnicodeCategory(c) == System.Globalization.UnicodeCategory.NonSpacingMark) continue;
if (c < 128) sb.Append(c);
}
return sb.ToString();
} // asciify method

public static void convertFileEncoding(string sFile, string sTargetName, bool bBackup) {
// Rewrite sFile in the named encoding.  The source encoding is DETECTED, not
// assumed, so a file is read correctly whatever it is in.  With bBackup, the
// original is kept alongside as <name>.bak -- the behavior of Encoding.exe's
// "backup" task, which is the one FileDir used.
Encoding enFrom = getFileEncoding(sFile);
string sBody = File.ReadAllText(sFile, enFrom);
Encoding enTo = getEncodingByName(sTargetName);
if (enTo == null) {                 // asciify
sBody = asciify(sBody);
enTo = Encoding.ASCII;
}
if (bBackup) {
string sBak = sFile + ".bak";
if (File.Exists(sBak)) File.Delete(sBak);
File.Copy(sFile, sBak);
}
File.WriteAllText(sFile, sBody, enTo);
} // convertFileEncoding method

// Determine a text file's encoding: a byte-order mark if there is one, otherwise
// content-based detection.  The .NET base class library has no charset detector,
// so detection uses the Ude library (a port of the Mozilla universal detector)
// when Ude.dll is present at build time -- the HAVEUDE symbol.  This is what the
// retired Encoding.exe did, and EdSharp already uses the same library, so all the
// apps now detect encodings the same way.  Without Ude.dll the result degrades to
// Encoding.Default, which is the old BOM-only behavior.
public static Encoding getFileEncoding(string sFile) {
try {
byte[] aBom = new byte[4];
using (FileStream fs = new FileStream(sFile, FileMode.Open, FileAccess.Read, FileShare.Read)) { fs.Read(aBom, 0, 4); }
if (aBom[0] == 0xEF && aBom[1] == 0xBB && aBom[2] == 0xBF) return Encoding.UTF8;
if (aBom[0] == 0x00 && aBom[1] == 0x00 && aBom[2] == 0xFE && aBom[3] == 0xFF) return new UTF32Encoding(true, true);
if (aBom[0] == 0xFF && aBom[1] == 0xFE && aBom[2] == 0x00 && aBom[3] == 0x00) return Encoding.UTF32;
if (aBom[0] == 0xFF && aBom[1] == 0xFE) return Encoding.Unicode;
if (aBom[0] == 0xFE && aBom[1] == 0xFF) return Encoding.BigEndianUnicode;
}
catch {}
return detectEncodingNoBom(sFile);
} // getFileEncoding method

public static Encoding detectEncodingNoBom(string sFile) {
// Content-based detection for a file with no byte-order mark.  A clearly detected
// legacy or wide encoding (windows-1252, UTF-16 without a BOM, Shift-JIS, ...) is
// honored, so the file is read -- and later saved -- without corruption.
Encoding enDefault = Encoding.Default;
#if HAVEUDE
try {
byte[] aBytes = File.ReadAllBytes(sFile);
if (aBytes.Length == 0) return enDefault;
Ude.CharsetDetector charsetDetector = new Ude.CharsetDetector();
charsetDetector.Feed(aBytes, 0, aBytes.Length);
charsetDetector.DataEnd();
string sCharset = charsetDetector.Charset;
if (String.IsNullOrEmpty(sCharset)) return enDefault;
return charsetName2Encoding(sCharset, enDefault);
}
catch { return enDefault; }
#else
return enDefault;
#endif
} // detectEncodingNoBom method

public static Encoding charsetName2Encoding(string sName, Encoding enDefault) {
// Map a detector charset name to a .NET Encoding.  Unknown names fall back to the
// caller's default rather than throwing.
string sKey = sName.Trim().Replace("-", "").Replace("_", "").ToLower();
if (sKey == "ascii" || sKey == "usascii") return enDefault;
if (sKey == "utf8") return new UTF8Encoding(false);
if (sKey == "utf16le" || sKey == "utf16" || sKey == "unicode") return Encoding.Unicode;
if (sKey == "utf16be") return Encoding.BigEndianUnicode;
if (sKey == "utf32" || sKey == "utf32le") return Encoding.UTF32;
if (sKey == "utf32be") return new UTF32Encoding(true, false);
try { return Encoding.GetEncoding(sName); }
catch { }
return enDefault;
} // charsetName2Encoding method

// ---- Shell / process, ported from Lbc ----

[DllImport("shell32.dll", EntryPoint = "ShellExecute")]
static extern int shellExecute(int i1, int i2, string sFile, int i3, int i4, int i5);

public static int shellDefault(string sFile) {
return shellExecute(0, 0, sFile, 0, 0, 1);
} // shellDefault method

public static int run(string sPath) {
return Interaction.Shell(sPath, AppWinStyle.NormalFocus, false, -1);
} // run method

public static int runWait(string sPath) {
return Interaction.Shell(sPath, AppWinStyle.NormalFocus, true, -1);
} // runWait method

public static int runHide(string sPath) {
return Interaction.Shell(sPath, AppWinStyle.Hide, false, -1);
} // runHide method

public static int runHideWait(string sPath) {
return Interaction.Shell(sPath, AppWinStyle.Hide, true, -1);
} // runHideWait method

public static string getProgramOutput(string sExe, string sParams) {
Process process = new Process();
ProcessStartInfo startInfo = new ProcessStartInfo(sExe, sParams);
startInfo.UseShellExecute = false;
startInfo.RedirectStandardOutput = true;
startInfo.CreateNoWindow = true;
startInfo.WindowStyle = ProcessWindowStyle.Hidden;
process.StartInfo = startInfo;
process.Start();
string sOutput = process.StandardOutput.ReadToEnd();
process.WaitForExit();
process.Close();
return sOutput;
} // getProgramOutput method

public static void invokeVerb(string sPath, string sVerb) {
object o = createObject("Shell.Application");
o = callMethod(o, "Namespace", new object[] {Path.GetDirectoryName(sPath)});
o = callMethod(o, "ParseName", new object[] {Path.GetFileName(sPath)});
o = callMethod(o, "InvokeVerb", new object[] {sVerb});
} // invokeVerb method

public static void properties(string sPath) {
invokeVerb(sPath, "P&roperties");
invokeVerb(sPath, "Properties");
} // properties method

public static string[] verbs(string sPath) {
object o = createObject("Shell.Application");
o = callMethod(o, "Namespace", new object[] {Path.GetDirectoryName(sPath)});
o = callMethod(o, "ParseName", new object[] {Path.GetFileName(sPath)});
try {
o = callMethod(o, "Verbs", new object[] {});
}
catch {
return new string[] {};
}
int iCount = (int) getProperty(o, "Count");
StringBuilder sb = new StringBuilder();
for (int i = 0; i < iCount; i++) {
object oVerb = callMethod(o, "Item", new object[] {(int) i});
string sVerb = (string) getProperty(oVerb, "Name");
if (sVerb.Trim() != "") sb.Append(sVerb + "\n");
}
return sb.ToString().Trim().Split('\n');
} // verbs method

public static string findOnPath(string sName) {
string sPaths = Directory.GetCurrentDirectory() + ";" + Environment.GetEnvironmentVariable("PATH");
foreach (string sDir in sPaths.Split(';')) {
string sPath = sDir.Trim(new char[] {'"', ' '});
if (sPath.Length == 0) continue;
string sFile = Path.Combine(sPath, sName);
if (File.Exists(sFile)) return sFile;
}
return "";
} // findOnPath method

[DllImport("Shell32.dll", EntryPoint = "SHFormatDrive")]
static extern int shFormatDrive(IntPtr h, int iDrive, int iFormatId, int iFlags);

public static int formatDrive(IntPtr h, string sDrive) {
string sDrives = "abcdefghijklmnopqrstuvwxyz";
int iDrive = sDrives.IndexOf(sDrive.Substring(0, 1).ToLower());
return shFormatDrive(h, iDrive, 0, 0);
} // formatDrive method

// ---- Window helpers (P/Invoke), ported from Lbc ----

[DllImport("user32.dll", EntryPoint = "GetForegroundWindow")]
public static extern int getForegroundWindow();

[DllImport("user32.dll", EntryPoint = "SetForegroundWindow")]
public static extern int setForegroundWindow(int iHandle);

[DllImport("user32.dll", EntryPoint = "AttachThreadInput")]
static extern int attachThreadInput(int iThread1, int iThread2, int iAttach);

[DllImport("user32.dll", EntryPoint = "GetActiveWindow")]
static extern IntPtr getActiveWindow();

[DllImport("user32.dll", EntryPoint = "BringWindowToTop")]
static extern int bringWindowToTop(IntPtr h);

[DllImport("user32.dll", EntryPoint = "ShowWindow")]
static extern int showWindow(IntPtr h, int iState);

[DllImport("kernel32.dll", EntryPoint = "GetCurrentThreadId")]
static extern int getCurrentThreadId();

[DllImport("user32.dll", EntryPoint = "GetWindowThreadProcessId")]
static extern int getWindowThreadProcessId(IntPtr h, int iProcess);

public static bool forceWindow(IntPtr h) {
int iForegroundThread = getWindowThreadProcessId((IntPtr) getForegroundWindow(), 0);
int iAppThread = getCurrentThreadId();
if (iForegroundThread == iAppThread) {
bringWindowToTop(h);
showWindow(h, 3);
}
else {
attachThreadInput(iForegroundThread, iAppThread, 1);
bringWindowToTop(h);
showWindow(h, 3);
attachThreadInput(iForegroundThread, iAppThread, 0);
}
return getActiveWindow() == h;
} // forceWindow method

public static void activateTitle(string sTitle) {
object oShell = createObject("WScript.Shell");
callMethod(oShell, "AppActivate", sTitle);
} // activateTitle method

// ---- Clipboard, ported from Lbc ----

public static void path2Clipboard(string[] aPaths, bool bCut) {
IDataObject data = new DataObject(DataFormats.FileDrop, aPaths);
MemoryStream memo = new MemoryStream(4);
byte[] aBytes = bCut ? new byte[] {2, 0, 0, 0} : new byte[] {5, 0, 0, 0};
memo.Write(aBytes, 0, aBytes.Length);
data.SetData("Preferred DropEffect", memo);
data.SetData(String.Join("\r\n", aPaths).Trim());
Clipboard.SetDataObject(data, true);
} // path2Clipboard method

public static bool bytesCompare(byte[] a1, byte[] a2) {
if (a1.Length != a2.Length) return false;
for (int i = 0; i < a1.Length; i++) if (a1[i] != a2[i]) return false;
return true;
} // bytesCompare method

public static string[] clipboard2Path(out bool bCut) {
bCut = false;
if (!Clipboard.ContainsFileDropList()) return new string[] {};
IDataObject data = Clipboard.GetDataObject();
string[] aPaths = (string[]) data.GetData(DataFormats.FileDrop, true);
MemoryStream stream = (MemoryStream) data.GetData("Preferred DropEffect", true);
byte[] aBytes = new byte[] {(byte) stream.ReadByte(), 0, 0, 0};
bCut = bytesCompare(aBytes, new byte[] {2, 0, 0, 0});
return aPaths;
} // clipboard2Path method

public static void path2Link(string sPath, string sLink) {
if (sLink == "") sLink = sPath + ".lnk";
object o = createObject("WScript.Shell");
o = callMethod(o, "CreateShortcut", new object[] {sLink});
setProperty(o, "TargetPath", new object[] {sPath});
setProperty(o, "WorkingDirectory", new object[] {Path.GetDirectoryName(sPath)});
setProperty(o, "WindowStyle", new object[] {1});
callMethod(o, "Save", new object[] {});
} // path2Link method

// ---- URI / web, ported from Lbc ----

public static string getUrl() {
// Return a web address to offer as a default, or "" if none is available.
//
// This used to enumerate the Shell.Application Windows collection and read
// Internet Explorer's address bar.  Internet Explorer no longer exists on
// Windows, so that returned nothing useful.  The clipboard is the replacement
// and works with every browser: copy a link, then run the command.
string sText = "";
try {
if (System.Windows.Forms.Clipboard.ContainsText()) sText = System.Windows.Forms.Clipboard.GetText();
}
catch { return ""; }
if (sText == null) return "";
sText = sText.Trim();
int iBreak = sText.IndexOfAny(new char[] {'\r', '\n'});
if (iBreak >= 0) sText = sText.Substring(0, iBreak).Trim();
if (sText.Length == 0) return "";
if (sText.StartsWith("http://", StringComparison.OrdinalIgnoreCase)) return sText;
if (sText.StartsWith("https://", StringComparison.OrdinalIgnoreCase)) return sText;
if (sText.StartsWith("ftp://", StringComparison.OrdinalIgnoreCase)) return sText;
if (sText.StartsWith("www.", StringComparison.OrdinalIgnoreCase)) return "http://" + sText;
return "";
} // getUrl method

public static string getFileFromUri(string sUri) {
Uri oUri = new Uri(sUri);
string sFile = oUri.LocalPath;
try { sFile = Path.GetFileName(sFile); }
catch { sFile = ""; }
if (sFile.Length == 0) {
sFile = Uri.UnescapeDataString(oUri.PathAndQuery);
StringBuilder sb = new StringBuilder();
for (int i = 0; i < sFile.Length; i++) {
if (Char.IsLetterOrDigit(sFile, i)) sb.Append(sFile.Substring(i, 1));
else sb.Append("_");
}
sFile = Regex.Replace(sb.ToString(), @"_+", "_");
sFile = sFile.Trim(new char[] {'_', ' '});
if (sFile.Length == 0) sFile = "page";
if (!sFile.ToLower().EndsWith(".htm") && !sFile.ToLower().EndsWith(".html")) sFile += ".htm";
}
if (Path.GetExtension(sFile).Length == 0) sFile += ".htm";
return sFile.Replace("_", " ").Trim();
} // getFileFromUri method

public static string[] getFtpDir(string sUserName, string sPassword, string sUrl) {
FtpWebRequest request = (FtpWebRequest) FtpWebRequest.Create(sUrl);
request.Credentials = new NetworkCredential(sUserName, sPassword);
request.Proxy = new WebProxy();
request.Method = WebRequestMethods.Ftp.ListDirectory;
FtpWebResponse response = (FtpWebResponse) request.GetResponse();
StreamReader reader = new StreamReader(response.GetResponseStream());
StringBuilder sb = new StringBuilder();
string sLine = "";
while ((sLine = reader.ReadLine()) != null) sb.Append(sLine + "\n");
reader.Close();
return sb.ToString().Trim().Split('\n');
} // getFtpDir method

// ---- INI config (Win32), ported from Lbc ----

[DllImport("kernel32.dll", EntryPoint = "GetPrivateProfileString")]
static extern int getPrivateProfileString(string sAppName, string sKeyName, string sDefault, StringBuilder sbReturn, int iSize, string sFileName);

[DllImport("kernel32.dll", EntryPoint = "WritePrivateProfileString")]
static extern bool writePrivateProfileString(string sAppName, string sKeyName, string sString, string sFileName);

public static string readValue(string sFile, string sSection, string sKey, string sDefault) {
StringBuilder sbBuffer = new StringBuilder(256);
if (getPrivateProfileString(sSection, sKey, sDefault, sbBuffer, sbBuffer.Capacity, sFile) != 0) return sbBuffer.ToString();
return sDefault;
} // readValue method

public static bool writeValue(string sFile, string sSection, string sKey, string sValue) {
return writePrivateProfileString(sSection, sKey, sValue, sFile);
} // writeValue method

// ---- JAWS PATH init, ported from Lbc ----

public static string getRegString(RegistryKey key, string sSubKey, string sName) {
RegistryKey subkey = null;
string sData = "";
try {
subkey = key.OpenSubKey(sSubKey);
sData = subkey.GetValue(sName).ToString();
}
catch {}
finally {
if (subkey != null) subkey.Close();
}
return sData;
} // getRegString method

public static string getJfwPath() {
RegistryKey key = Registry.LocalMachine;
string sSubKey = @"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\";
string sPath = getRegString(key, sSubKey + "jfw.exe", "Path");
if (sPath == "") {
string[] aVersion = {"12", "11", "10", "90", "81", "80", "8", "71", "70", "7", "62", "61", "60", "6"};
foreach (string sVersion in aVersion) {
sPath = getRegString(key, sSubKey + "jaws" + sVersion + ".exe", "");
if (sPath != "") {
sPath = Path.GetDirectoryName(sPath);
break;
}
}
}
if (sPath != "" && !sPath.EndsWith(@"\")) sPath = String.Concat(sPath, @"\");
return sPath;
} // getJfwPath method

public static bool initJfw() {
string sDir = getJfwPath();
if (sDir.Length == 0) return false;
string sPath = Environment.GetEnvironmentVariable("PATH");
sDir += ";";
if (!sPath.ToLower().Contains(sDir.ToLower())) Environment.SetEnvironmentVariable("PATH", sDir + sPath);
return true;
} // initJfw method

// TEXT STATISTICS (kit 1.99.0, 2 November 2026). The counts a writer asks for -- words, sentences, paragraphs,
// reading time -- and the two the Homer documents are held to: the Flesch-Kincaid grade, and how many sentences
// run past 30 words. Learned from Quill's Document Statistics, which reports words, paragraphs and reading time;
// the grade and long sentences use the same formula and rules as the books' build (buildBooks.py's syllables and
// readingLevel). That build first sets aside Markdown markup, so on a Markdown file the two may differ by a tenth.
public class TextStatistics {
public int iLongSentences, iParagraphs, iReadingMinutes, iSentences, iSyllables, iWords;
public double nGrade;
} // class TextStatistics

public static int syllables(string sWord) {
string s = sWord.ToLowerInvariant().Trim('\'');
if (s.Length <= 3) return 1;
s = Regex.Replace(s, "(?:[^laeiouy]es|ed|[^laeiouy]e)$", "");
s = Regex.Replace(s, "^y", "");
return Math.Max(1, Regex.Matches(s, "[aeiouy]{1,2}").Count);
} // syllables method

public static TextStatistics measureText(string sText) {
const int iLongSentence = 30;
const int iWordsPerMinute = 200;
TextStatistics textStatistics = new TextStatistics();
if (string.IsNullOrEmpty(sText)) return textStatistics;
string sFlat = sText.Replace("\r\n", "\n");
foreach (string sBlock in Regex.Split(sFlat, "\n\\s*\n")) if (sBlock.Trim().Length > 0) textStatistics.iParagraphs++;
string sJoined = Regex.Replace(sFlat, "\\s+", " ");
string sWordPattern = "[A-Za-z][A-Za-z'\u2019-]*";
MatchCollection oWords = Regex.Matches(sJoined, sWordPattern);
textStatistics.iWords = oWords.Count;
foreach (Match oWord in oWords) textStatistics.iSyllables += syllables(oWord.Value);
foreach (string sSentence in Regex.Split(sJoined, "(?<=[.!?])[\"\u201d\u2019)]*\\s+")) {
if (!Regex.IsMatch(sSentence, "[A-Za-z]")) continue;
textStatistics.iSentences++;
if (Regex.Matches(sSentence, sWordPattern).Count > iLongSentence) textStatistics.iLongSentences++;
}
if (textStatistics.iWords > 0 && textStatistics.iSentences > 0)
textStatistics.nGrade = Math.Round(0.39 * textStatistics.iWords / textStatistics.iSentences + 11.8 * textStatistics.iSyllables / textStatistics.iWords - 15.59, 1);
textStatistics.iReadingMinutes = (textStatistics.iWords + iWordsPerMinute - 1) / iWordsPerMinute;
return textStatistics;
} // measureText method

// GO TO, ONE GRAMMAR (1.291.6, 25 November 2026, Jamal: "an integer goes to that absolute position in the rowset. If a +
// or - sign precedes an integer, then focus moves forward or backward by that increment. If a % precedes an integer, focus
// moves approximately to that percentage of the filter count. If a + or - precedes a % which precedes an integer, then
// focus is moved forward or backward by that percent of the filter count."). goToTarget turns such an entry into a
// position from 1 to iCount, given the current one:
//   42     position 42                 +5 / -5     5 forward or back
//   %50    halfway through             +%10 / -%10 10 percent of the count forward or back
// A trailing % (50%, +10%) is read the same way, as DbDo always took it. A percent rounds to the nearest position, and
// every answer is held between 1 and iCount. It returns 0, with sError saying why, for an entry that is not of this
// form, so a caller may read it another way (DbDo's Go to Record then looks for a column by name). Any Homer program
// with a numbered list -- records, lines, items -- can take its Go to entry through this one reading.
public static int goToTarget(string sEntry, int iCurrent, int iCount, out string sError) {
sError = "";
string sText = (sEntry ?? "").Replace(" ", "");
if (iCount <= 0) { sError = "nothing to go to"; return 0; }
if (sText.Length == 0) { sError = "no entry"; return 0; }
int iSign = 0;
if (sText[0] == '+') iSign = 1;
else if (sText[0] == '-') iSign = -1;
if (iSign != 0) sText = sText.Substring(1);
bool bPercent = false;
if (sText.StartsWith("%")) { bPercent = true; sText = sText.Substring(1); }
else if (sText.EndsWith("%")) { bPercent = true; sText = sText.Substring(0, sText.Length - 1); }
double nNumber;
if (sText.Length == 0 || !double.TryParse(sText, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out nNumber) || nNumber < 0) {
sError = "not a number, +number, -number, %number, +%number or -%number";
return 0;
}
int iAmount = bPercent ? (int) Math.Round(iCount * nNumber / 100.0, MidpointRounding.AwayFromZero) : (int) Math.Round(nNumber, MidpointRounding.AwayFromZero);
int iTarget = iSign == 0 ? iAmount : iCurrent + iSign * iAmount;
if (iTarget < 1) iTarget = 1;
if (iTarget > iCount) iTarget = iCount;
return iTarget;
} // goToTarget method

// ---- one line per item: Name (details): description (kit 1.469.0, 13 December 2026) --------------------------------
//
// THE LINE PATTERN, for every list, status and report line a Homer app shows. Jamal: screen reader users work by line,
// reading the current line and arrowing on, so a longer line is welcome, because the next key cuts it off -- as a
// screen reader says a control's name, role and value first and its hint last, after a pause. So a line puts the name
// first, exactly as the item is called (first-letter navigation still works), then the useful details in parentheses,
// most useful first, then, after a colon, any sentence of description, which may run on.
//
// THE LIMIT IS 80 CHARACTERS for the name and its parentheses: WCAG 1.4.8 (AAA) caps a line at 80 characters, terminals
// and PEP 8 keep to 79 or 80, and an 80-cell braille display shows the whole of it at once. The name itself is kept
// within the first 40, one pan of a 40-cell display, where it can be. When the details would pass 80, the last
// (least useful) are dropped whole, never cut mid-word; the name is never shortened. An empty detail is skipped, and
// with no details there are no parentheses at all.
public const int iLineLimit = 80;

public static string itemLine(string sName, params string[] aDetails) {
return itemLine(sName, aDetails, "");
} // itemLine method

public static string itemLine(string sName, string[] aDetails, string sDescription) {
string sLine = (sName ?? "").Trim();
List<string> lsDetails = new List<string>();
if (aDetails != null) foreach (string sDetail in aDetails) if (!String.IsNullOrEmpty(sDetail) && sDetail.Trim().Length > 0) lsDetails.Add(sDetail.Trim());
while (lsDetails.Count > 1 && (sLine + " (" + String.Join(", ", lsDetails.ToArray()) + ")").Length > iLineLimit) lsDetails.RemoveAt(lsDetails.Count - 1);
if (lsDetails.Count > 0) sLine += " (" + String.Join(", ", lsDetails.ToArray()) + ")";
string sMore = (sDescription ?? "").Trim();
if (sMore.Length > 0) sLine += ": " + sMore;
return sLine;
} // itemLine method

// ===== A component's one-sentence summary =========================================================================
// EVERY COMPONENT SAYS WHAT IT IS FOR (kit 1.467.0, 13 December 2026, Jamal: "Make sure that every report, script, macro,
// view, table, field, index, etc. has a place in the db for a textline single-sentence summary or description of that
// component ... so that in a listbox of reports, scripts, macros, etc., Shift+F1 can provide meaningful information beyond
// the name"). The decision: what lives in the database's schema -- the database, a table, view, field, index or trigger --
// is described in DbDo's defs table, by name; what is a FILE -- a report, a script, a macro, a settings file, beside the
// database or carried in its files table -- describes itself in its own opening lines, so the sentence travels with the
// file wherever it is copied and cannot drift from a row kept somewhere else. This is the one reader of that sentence,
// for every Homer app and every kind of file, in the order a file is likely to say it:
//   1. front matter (a report): a "description:" line between the two lines of three hyphens
//   2. a Description line near the top, in an inix section or a comment: "Description = ...", "-- Description: ..."
//   3. the first comment line -- // -- ; # ' REM :: /* <!-- -- with its leading "<file name> --" taken off, joined with
//      the comment lines after it until the sentence ends, as "-- Accessible-Editions.sql -- the books ... (next line)"
// It answers "" when the file says nothing, so a pick list falls back to the name alone rather than inventing a sentence.
public static string summaryOf(string sPath) {
try {
if (string.IsNullOrEmpty(sPath) || !File.Exists(sPath)) return "";
string sText;
using (StreamReader oReader = new StreamReader(sPath, Encoding.UTF8, true)) {
char[] aBuffer = new char[16384];
int iRead = oReader.Read(aBuffer, 0, aBuffer.Length);
sText = new string(aBuffer, 0, Math.Max(0, iRead));
}
return summaryOfText(Path.GetFileName(sPath), sText);
}
catch (Exception) { return ""; }
} // summaryOf method

public static string summaryOfText(string sFileName, string sText) {
string sAll = (sText ?? "").Replace("\r\n", "\n").Replace("\r", "\n");
if (sAll.Length > 0 && sAll[0] == '\uFEFF') sAll = sAll.Substring(1);
string[] aLines = sAll.Split('\n');
int iStart = 0;
if (aLines.Length > 0 && aLines[0].Trim() == "---") {
for (int i = 1; i < aLines.Length && i < 60; i++) {
if (aLines[i].Trim() == "---") { iStart = i + 1; break; }
Match oFront = Regex.Match(aLines[i], @"^\s*description\s*:\s*(.+?)\s*$", RegexOptions.IgnoreCase);
if (oFront.Success) return tidySummary(oFront.Groups[1].Value);
}
}
const string sComment = @"^\s*(?://+|--+|;+|#+|'+|rem\b|::|/\*+|<!--)\s?";
for (int i = iStart; i < aLines.Length && i < iStart + 40; i++) {
Match oNamed = Regex.Match(aLines[i], @"^\s*(?:(?://+|--+|;+|#+|'+|rem\b|::|/\*+|<!--)\s*)?description\s*[:=]\s*(.+?)\s*(?:\*/|-->)?\s*$", RegexOptions.IgnoreCase);
if (oNamed.Success && oNamed.Groups[1].Value.Length > 0) return tidySummary(oNamed.Groups[1].Value);
}
string sBase = Path.GetFileNameWithoutExtension(sFileName ?? "");
string sWhole = Path.GetFileName(sFileName ?? "");
StringBuilder sbSentence = new StringBuilder();
for (int i = iStart; i < aLines.Length && i < iStart + 25; i++) {
string sLine = aLines[i];
if (sLine.Trim().Length == 0) { if (sbSentence.Length > 0) break; continue; }
if (sLine.TrimStart().StartsWith("#!")) continue;
Match oComment = Regex.Match(sLine, sComment + @"(.*?)\s*(?:\*/|-->)?\s*$", RegexOptions.IgnoreCase);
if (!oComment.Success) break;
string sBody = oComment.Groups[1].Value.Trim();
if (Regex.IsMatch(sBody, @"^[\W_]*$")) { if (sbSentence.Length > 0) break; continue; }
if (sbSentence.Length == 0) {
foreach (string sPrefix in new string[] { sWhole, sBase }) {
if (sPrefix.Length == 0 || !sBody.StartsWith(sPrefix, StringComparison.OrdinalIgnoreCase)) continue;
Match oDash = Regex.Match(sBody.Substring(sPrefix.Length), @"^\s*(?:--|-|:|\u2014|\u2013)\s*(.*)$");
if (oDash.Success) { sBody = oDash.Groups[1].Value; break; }
}
if (sBody.Length == 0) continue;
sbSentence.Append(sBody);
}
else sbSentence.Append(' ').Append(sBody);
if (Regex.IsMatch(sbSentence.ToString(), @"[.!?][)\x22']?$") || sbSentence.Length > 300) break;
}
return tidySummary(sbSentence.ToString());
} // summaryOfText method

private static string tidySummary(string sText) {
string sOut = Regex.Replace(sText ?? "", @"\s+", " ").Trim().Trim('"');
if (sOut.Length == 0) return "";
sOut = char.ToUpperInvariant(sOut[0]) + sOut.Substring(1);
if (!Regex.IsMatch(sOut, @"[.!?][)\x22']?$")) sOut += ".";
return sOut;
} // tidySummary method

} // class Util

// HomerList: a list of strings with the operations Homer apps do on lines and names -- find, keep or remove what
// matches, pad, trim, case, segments, stack and queue (kit 1.194.0, 10 November 2026). It was FileDir's own; FileDir
// uses this one now. EdSharp keeps its older copy for the reason written above it.
public class HomerList : List<string> {

public char Delimiter = '|';
public bool CaseSensitive = false;

public int Max {
get {
return this.Count - 1;
}
}

public string Segments {
get {
string[] aSegments = this.ToArray();
string sSegments = String.Join(this.Delimiter.ToString(), aSegments);
return sSegments;
}
set {
string[] aSegments = value.Split(this.Delimiter);
this.Clear();
if (value.Length > 0) this.AddRange(aSegments);
}
} // Segments property

public HomerList() {
//new HomerList(this.Segments, this.Delimiter, this.CaseSensitive);
} // HomerList constructor

public HomerList(string sSegments) {
//new HomerList(sSegments, this.Delimiter, this.CaseSensitive);
this.Segments = sSegments;
//new HomerList();
} // HomerList constructor

public HomerList(string sSegments, char cDelimiter) {
this.Delimiter = cDelimiter;
this.Segments = sSegments;
} // HomerList constructor

public HomerList(string sSegments, char cDelimiter, bool bCaseSensitive) {
this.Delimiter = cDelimiter;
this.Segments = sSegments;
this.CaseSensitive = bCaseSensitive;
} // HomerList constructor

public HomerList(string[] aItems) {
this.AddRange(aItems);
} // HomerList constructor

public new int IndexOf(string sItem) {
if (this.CaseSensitive) return base.IndexOf(sItem);
else {
int iIndex = -1;
string sValue = sItem.ToLower();
for (int i = 0; i < this.Count; i++) {
if (this[i].ToLower() == sValue) {
iIndex = i;
break;
}
}
return iIndex;
}
} // IndexOf method

public new bool Contains(string sItem) {
return this.IndexOf(sItem) >= 0;
} // Contains method

public new void Sort() {
if (this.CaseSensitive) base.Sort();
else {
string[] a = this.ToArray();
Array.Sort(a, new System.Collections.CaseInsensitiveComparer());
this.Clear();
this.AddRange(a);
}
} // Sort method

public string getSegments(char cDelimiter) {
this.Delimiter = cDelimiter;
return this.Segments;
} // getSegments method

public void keepUnique() {
for (int i = this.Count - 1; i >=0; i--) {
string s = this[i];
if (this.IndexOf(s) < i) this.RemoveAt(i);
}
} // keepUnique method

public void removeLike(string sMatch) {
RegexOptions options = RegexOptions.Multiline;
if (!this.CaseSensitive) options |= RegexOptions.IgnoreCase;
Regex rx = new Regex(sMatch, options);

for (int i = this.Count - 1; i >= 0; i--) {
if (rx.IsMatch(this[i])) this.RemoveAt(i);
}
} // removeLike method

public void keepLike(string sMatch) {
HomerList hl = this.findLike(sMatch);
this.Clear();
this.AddRange(hl);
} // keepLike method

public HomerList findLike(string sMatch) {
RegexOptions options = RegexOptions.Multiline;
if (!this.CaseSensitive) options |= RegexOptions.IgnoreCase;
Regex rx = new Regex(sMatch, options);

HomerList hl = new HomerList();
foreach (string s in this) {
if (rx.IsMatch(s)) hl.Add(s);
}
return hl;
} // findLike method

public void replaceLike(string sMatch, string sReplace) {
RegexOptions options = RegexOptions.Multiline;
if (!this.CaseSensitive) options |= RegexOptions.IgnoreCase;
Regex rx = new Regex(sMatch, options);

for (int i = 0; i < this.Count; i++)  this[i] = rx.Replace(this[i], sReplace);
} // replaceLike method

public void Push(string sItem) {
this.Insert(0, sItem);
} // Push method

public string Pop() {
int iUpper = this.Count - 1;
string sItem = this[iUpper];
this.RemoveAt(iUpper);
return sItem;
} // Pop method

public string Shift() {
int iLower = 0;
string sItem = this[iLower];
this.RemoveAt(iLower);
return sItem;
} // Shift method

public new void Remove(string sItem) {
bool bLoop = true;
while (bLoop) {
int iIndex = this.IndexOf(sItem);
if (iIndex == -1) break;
this.RemoveAt(iIndex);
}
} // Remove method

public void RemoveRange(HomerList hl) {
foreach (string sItem in hl) this.Remove(sItem);
} // RemoveRange method

public void RemoveRange(string[] aItems) {
HomerList hl = new HomerList(aItems);
this.RemoveRange(hl);
} // RemoveRange method

public void addUnique(string sItem) {
if (!this.Contains(sItem)) this.Add(sItem);
} // addUnique method

public void pushUnique(string sItem) {
if (!this.Contains(sItem)) this.Push(sItem);
} // pushUnique method

public void RemoveRange(string sSegments) {
Char cDelimiter = '|';
HomerList hl = new HomerList(sSegments, cDelimiter);
this.RemoveRange(hl);
} // RemoveRange method

public void RemoveRange(string sSegments, Char cDelimiter) {
HomerList hl = new HomerList(sSegments, cDelimiter);
this.RemoveRange(hl);
} // RemoveRange method

public void saveAddRange(HomerList hl) {
this.AddRange(hl);
} // AddRange method

public void OldAddRange(string[] aItems) {
HomerList hl = new HomerList(aItems);
this.AddRange(hl);
} // AddRange method

public void AddRange(string sSegments) {
Char cDelimiter = this.Delimiter;
HomerList hl = new HomerList(sSegments, cDelimiter);
this.AddRange(hl);
} // AddRange method

public void AddRange(string sSegments, Char cDelimiter) {
HomerList hl = new HomerList(sSegments, cDelimiter);
this.AddRange(hl);
} // AddRange method

public void addUniqueRange(HomerList hl) {
foreach (string s in hl) if (!this.Contains(s)) this.Add(s);
} // addUniqueRange method

public void addUniqueRange(string[] aItems) {
HomerList hl = new HomerList(aItems);
this.addUniqueRange(hl);
} // addUniqueRange method

public void addUniqueRange(string sSegments) {
Char cDelimiter = this.Delimiter;
HomerList hl = new HomerList(sSegments, cDelimiter);
this.addUniqueRange(hl);
} // addUniqueRange method

public void addUniqueRange(string sSegments, Char cDelimiter) {
HomerList hl = new HomerList(sSegments, cDelimiter);
this.addUniqueRange(hl);
} // addUniqueRange method

public HomerList findRange(HomerList hl) {
HomerList hlReturn = new HomerList();
foreach (string sItem in hl) if (this.Contains(sItem)) hlReturn.Add(sItem);
return hlReturn;
} // findRange method

public void findRange(string[] aItems) {
HomerList hl = new HomerList(aItems);
this.findRange(hl);
} // findRange method

public void findRange(string sSegments) {
Char cDelimiter = '|';
HomerList hl = new HomerList(sSegments, cDelimiter);
this.findRange(hl);
} // findRange method

public void findRange(string sSegments, Char cDelimiter) {
HomerList hl = new HomerList(sSegments, cDelimiter);
this.findRange(hl);
} // findRange method

public HomerList Clone() {
string[] aItems = this.ToArray();
HomerList hl = new HomerList(aItems);
return hl;
} // Clone method

public string minValue() {
if (this.Count == 0) return "";

HomerList hl = this.Clone();
hl.Sort();
return hl[0];
} // minValue method

public string maxValue() {
if (this.Count == 0) return "";

HomerList hl = this.Clone();
hl.Sort();
return hl[hl.Count - 1];
} // maxValue method

public int minLength() {
int iLength = 2000000000;
foreach (string sItem in this) if (sItem.Length < iLength) iLength = sItem.Length;
if (iLength == 2000000000) iLength = 0;
return iLength;
} // minLength method

public int maxLength() {
int iLength = 0;
foreach (string sItem in this) if (sItem.Length > iLength) iLength = sItem.Length;
return iLength;
} // maxLength method

public void sortLength() {
this.Sort(delegate(string s1, string s2) {return s1.Length.CompareTo(s2.Length);} );
} // sortLength method

public void ToLower() {
for (int i = 0; i < this.Count; i++) this[i] = this[i].ToLower();
} // ToLower method

public void ToUpper() {
for (int i = 0; i < this.Count; i++) this[i] = this[i].ToUpper();
} // ToUpper method

public void TrimStart() {
for (int i = 0; i < this.Count; i++) this[i] = this[i].TrimStart();
} // TrimStart method

public void TrimEnd() {
for (int i = 0; i < this.Count; i++) this[i] = this[i].TrimEnd();
} // TrimEnd method

public void TrimStart(char[] a) {
for (int i = 0; i < this.Count; i++) this[i] = this[i].TrimStart(a);
} // TrimStart method

public void TrimEnd(char[] a) {
for (int i = 0; i < this.Count; i++) this[i] = this[i].TrimEnd(a);
} // TrimEnd method

public void PadLeft(int iLength, char c) {
for (int i = 0; i < this.Count; i++) this[i] = this[i].PadLeft(iLength, c);
} // PadLeft method

public void PadRight(int iLength, char c) {
for (int i = 0; i < this.Count; i++) this[i] = this[i].PadRight(iLength, c);
} // PadRight method

public void pushRange(HomerList hl) {
this.InsertRange(0, hl);
} // pushRange method

public void pushRange(string sSegments) {
Char cDelimiter = this.Delimiter;
HomerList hl = new HomerList(sSegments, cDelimiter);
this.pushRange(hl);
} // pushRange method

public void pushRange(string sSegments, Char cDelimiter) {
HomerList hl = new HomerList(sSegments, cDelimiter);
this.pushRange(hl);
} // pushRange method

public void pushUniqueRange(HomerList hl) {
foreach (string s in hl) if (!this.Contains(s)) this.Push(s);
} // pushUniqueRange method

public void pushUniqueRange(string[] aItems) {
HomerList hl = new HomerList(aItems);
this.pushUniqueRange(hl);
} // pushUniqueRange method

public void pushUniqueRange(string sSegments) {
Char cDelimiter = this.Delimiter;
HomerList hl = new HomerList(sSegments, cDelimiter);
this.pushUniqueRange(hl);
} // pushUniqueRange method

public void pushUniqueRange(string sSegments, Char cDelimiter) {
HomerList hl = new HomerList(sSegments, cDelimiter);
this.pushUniqueRange(hl);
} // pushUniqueRange method

} // HomerList class

} // namespace Homer
