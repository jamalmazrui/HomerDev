// Picture.cs -- describing a picture and keeping the description in it, for Homer Tools.
//
// Copyright 2006-2026 by Jamal Mazrui
// MIT License. See License.md, which carries the terms in full.
//
// A FILE OF ITS OWN (kit 1.469.23) because it needs both Media (ExifTool, ImageMagick, ffmpeg) and Ollama (the
// vision model), and an app such as BatCon compiles Media without Ollama. An app that wants pictures described adds
// Picture to its modules; Conversion then also speaks a picture's description (toSpeech), through a partial method
// that does nothing in an app without this file.

using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;

namespace Homer {

public static class Picture {

// ------- describing a picture and keeping the description in it (kit 1.469.23) -------
//
// WHY (17 December 2026, Jamal's request): HomerScribe's picture descriptions, for any Homer app. FileDir's Describe
// Images is the first caller: the current or marked pictures are described by a local vision model and the words are
// written INTO each file, so they go wherever the picture goes -- a web page's alt text, a photo program's caption,
// Windows Explorer's Title and Comments -- with nothing beside it to lose. Nothing leaves the computer.
//
// The prompt, the fields and the ExifTool arguments are HomerScribe's, worked out over many runs there; the reasons
// are kept with them. What HomerScribe also did with a picture -- renaming it, gathering a folder into a document --
// stays in HomerScribe and in FileDir's own commands for those jobs.

// Pictures a description can be kept in, by what ExifTool writes. A GIF has only a comment. BMP has nowhere at all,
// so it is not here: describing it would be work with nowhere to put the result.
public static readonly string[] aDescribableImages = { ".gif", ".heic", ".heif", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp" };

// What a vision model takes as it is. Anything else is shown to it as a PNG copy, made by ImageMagick or ffmpeg.
private static readonly string[] aModelImages = { ".jpeg", ".jpg", ".png" };

// The fields a description goes into, short first, then long. Read back in this order: the first that holds words
// is the answer, so an IPTC accessibility field written by any program wins over an older caption.
public static readonly string[] aShortDescriptionFields = { "XMP-iptcCore:AltTextAccessibility", "XMP-dc:Title", "EXIF:XPTitle", "IPTC:ObjectName", "EXIF:ImageDescription", "PNG:Title" };
public static readonly string[] aLongDescriptionFields = { "XMP-iptcCore:ExtDescrAccessibility", "XMP-dc:Description", "IPTC:Caption-Abstract", "EXIF:XPComment", "PNG:Description", "File:Comment" };

public static bool isDescribableImage(string sPath) {
return Array.IndexOf(aDescribableImages, Path.GetExtension(sPath).ToLowerInvariant()) >= 0;
} // isDescribableImage method

// describeImage: a short description (alt text, at most 250 characters, as the IPTC standard caps it) and a longer one,
// from the best vision model Ollama has. "" for both, with sError saying why, when it cannot be done.
public static bool describeImage(string sPath, out string sShort, out string sLong, out string sError) {
sShort = "";
sLong = "";
sError = "";
if (!File.Exists(sPath)) { sError = "the file was not found"; return false; }
if (!Ollama.isRunning()) { sError = "Ollama is not running, and it is what describes pictures"; return false; }
string sModel = Ollama.bestVisionModel();
if (sModel.Length == 0) { sError = "Ollama has no model that sees pictures; installing FileDir or HomerScribe again offers qwen2.5vl:7b"; return false; }
string sShown = sPath;
bool bCopy = Array.IndexOf(aModelImages, Path.GetExtension(sPath).ToLowerInvariant()) < 0;
if (bCopy) {
sShown = Path.Combine(Path.GetTempPath(), "homerImage_" + Guid.NewGuid().ToString("N").Substring(0, 8) + ".png");
if (!pngCopy(sPath, sShown, out sError)) return false;
}
try {
string sAnswer = Ollama.generateWithImage(sModel, imagePrompt(sPath), sShown, true, 900000, out sError);
if (sError.Length > 0) return false;
sShort = tidyDescription(Ollama.fieldOf(sAnswer, "alt"));
sLong = tidyDescription(Ollama.fieldOf(sAnswer, "description"));
// A model that answered in prose rather than JSON still said something worth keeping.
if (sShort.Length == 0 && sLong.Length == 0 && sAnswer.Trim().Length > 0 && sAnswer.TrimStart()[0] != '{') sLong = tidyDescription(sAnswer);
if (sShort.Length == 0) sShort = firstSentence(sLong);
if (sLong.Length == 0) sLong = sShort;
if (sShort.Length > 250) sShort = sShort.Substring(0, 250).TrimEnd();
if (sShort.Length == 0) { sError = "the model said nothing about it"; return false; }
Homer.Log.info("Described " + Path.GetFileName(sPath) + " with " + sModel + ": " + sShort);
return true;
}
finally {
if (bCopy) { try { File.Delete(sShown); } catch (Exception) { } }
}
} // describeImage method

// imagePrompt: HomerScribe's rules for a still, for a description kept in the file rather than a new name for it.
private static string imagePrompt(string sPath) {
StringBuilder sb = new StringBuilder();
sb.Append("You are describing a single still picture for somebody who cannot see it.\n");
sb.Append("Write only what is actually visible. Do not guess at what is outside the frame, at what happened before or after, or at what anyone is feeling.\n");
sb.Append("Do not begin with \"This image shows\" or \"The picture depicts\". Describe the thing itself.\n");
sb.Append("If there is readable text in the picture, quote it, because it is often the whole point.\n");
// From HomerScribe: with nothing to go on, a model named a living person from a face.
sb.Append("Do NOT guess at who anyone is. Describe people by what you can see and give no names, however familiar a face looks, unless the file name below gives them.\n");
string sCalled = calledName(sPath);
if (sCalled.Length > 0) {
// A name written by a person is a statement; a face is only a resemblance.
sb.Append("\nWhoever kept this picture named the file: \"" + sCalled + "\"\n");
sb.Append("They were there and you were not, so any people or places named there are right. Use them where what you can see fits; where it does not, ignore the name and say nothing about it.\n");
}
sb.Append("\nAnswer with JSON and nothing else, in this exact shape:\n");
sb.Append("{\"alt\": \"...\", \"description\": \"...\"}\n\n");
sb.Append("alt: one sentence of alternative text, as a web page would use it: who or what, and where or doing what, in eight to twenty words. Sentence case, ending with a period.\n");
sb.Append("description: two to four sentences describing the picture fully, including any text it shows.");
return sb.ToString();
} // imagePrompt method

// calledName: the file's own name as words, when a person gave it one. A camera's name (IMG_1234, DSC01234,
// PXL_20261217_101500) says nothing, and a model told it might treat it as a caption.
private static string calledName(string sPath) {
string sName = Path.GetFileNameWithoutExtension(sPath).Replace('_', ' ').Replace('-', ' ').Trim();
if (Regex.IsMatch(sName, @"^(img|dsc|dscn|dscf|pxl|mvimg|photo|image|picture|screenshot|scan|p)\s*\d", RegexOptions.IgnoreCase)) return "";
int iWords = Regex.Matches(sName, @"\p{L}{3,}").Count;
return iWords >= 1 ? sName : "";
} // calledName method

private static string tidyDescription(string sText) {
if (sText == null) return "";
string s = Regex.Replace(sText, @"\s+", " ").Trim().Trim('"').Trim();
s = Regex.Replace(s, @"^(?:the |this )?(?:image|picture|photo|photograph|frame|screenshot)\s+(?:shows|depicts|displays)\s+", "", RegexOptions.IgnoreCase);
return s.Length > 0 ? s.Substring(0, 1).ToUpper() + s.Substring(1) : "";
} // tidyDescription method

private static string firstSentence(string sText) {
Match m = Regex.Match(sText ?? "", @"^.+?[.!?](?=\s|$)");
return m.Success ? m.Value : (sText ?? "");
} // firstSentence method

// pngCopy: a picture a vision model cannot open, as a PNG it can: ImageMagick first, which reads the most formats
// (HEIC among them), then ffmpeg, which reads GIF, TIFF and WebP. Only the first frame of an animation.
private static bool pngCopy(string sSource, string sTarget, out string sError) {
sError = "";
string sOut, sErr;
string sMagick = Media.magickProgram();
if (sMagick.Length > 0 && Media.run(sMagick, Util.stringQuote(sSource + "[0]") + " " + Util.stringQuote(sTarget), out sOut, out sErr, 5) == 0 && File.Exists(sTarget)) return true;
string sFfmpeg = Media.ffmpegProgram();
if (sFfmpeg.Length > 0 && Media.run(sFfmpeg, "-nostdin -y -i " + Util.stringQuote(sSource) + " -frames:v 1 " + Util.stringQuote(sTarget), out sOut, out sErr, 5) == 0 && File.Exists(sTarget)) return true;
sError = sMagick.Length == 0 && sFfmpeg.Length == 0 ? "a " + Path.GetExtension(sSource).TrimStart('.').ToUpper() + " picture needs ffmpeg or ImageMagick to be shown to the model" : "this picture could not be opened";
return false;
} // pngCopy method

// writeImageDescription: the two descriptions written into the picture, in every field software looks in, because a
// description nobody finds is no use (HomerScribe's reasons, kept whole):
//   XMP-iptcCore:AltTextAccessibility   the short one. The IPTC added it in 2021 for exactly this job; it is what a
//                                       web page should use as alt text, and it is capped at 250 characters.
//   XMP-iptcCore:ExtDescrAccessibility  the long one, uncapped: its companion, for when alt text is not enough.
//   XMP-dc:Title and Description, IPTC:ObjectName and Caption-Abstract   what most photo software displays.
//   EXIF:XPTitle and XPComment          what Windows Explorer shows and a screen reader reads from Properties.
//   EXIF:ImageDescription               the oldest caption field, still read by cameras and phones.
//   PNG:Title, Description and Comment  a PNG has no EXIF, so its own text chunks are where tools look.
// A GIF has room only for a comment. The file's modification date is kept (-P), so sorting a folder by date is not
// upset by describing it. Arguments go in a file, never on the command line: a description holds quotation marks,
// ampersands and accented letters, each a way for a command line to go wrong.
public static bool writeImageDescription(string sPath, string sShort, string sLong, out string sError) {
sError = "";
string sExif = Media.exifToolProgram();
if (sExif.Length == 0) { sError = "ExifTool is not installed, and it is what writes the description into the picture"; return false; }
string sExt = Path.GetExtension(sPath).ToLowerInvariant();
if (!isDescribableImage(sPath)) { sError = "a " + sExt.TrimStart('.').ToUpper() + " picture has nowhere to keep a description"; return false; }
string sAlt = sShort.Length > 250 ? sShort.Substring(0, 250) : sShort;
List<string> lsArgs = new List<string>();
lsArgs.Add("-overwrite_original");
lsArgs.Add("-P");
// Minor errors ignored: one PNG was refused for damage already in the file, nothing to do with what is added.
lsArgs.Add("-m");
lsArgs.Add("-charset");
lsArgs.Add("UTF8");
lsArgs.Add("-charset");
lsArgs.Add("filename=UTF8");
if (sExt == ".gif") lsArgs.Add("-Comment=" + sLong);
else {
lsArgs.Add("-codedcharacterset=utf8");
lsArgs.Add("-XMP-iptcCore:AltTextAccessibility=" + sAlt);
lsArgs.Add("-XMP-iptcCore:ExtDescrAccessibility=" + sLong);
lsArgs.Add("-XMP-dc:Title=" + sAlt);
lsArgs.Add("-XMP-dc:Description=" + sLong);
lsArgs.Add("-IPTC:ObjectName=" + (sAlt.Length > 64 ? sAlt.Substring(0, 64) : sAlt));
lsArgs.Add("-IPTC:Caption-Abstract=" + sLong);
lsArgs.Add("-EXIF:ImageDescription=" + sAlt);
lsArgs.Add("-EXIF:XPTitle=" + sAlt);
lsArgs.Add("-EXIF:XPComment=" + sLong);
if (sExt == ".png") {
lsArgs.Add("-PNG:Title=" + sAlt);
lsArgs.Add("-PNG:Description=" + sLong);
lsArgs.Add("-PNG:Comment=" + sLong);
}
}
lsArgs.Add(sPath);
string sArgsPath = Path.Combine(Path.GetTempPath(), "homerExif_" + Guid.NewGuid().ToString("N").Substring(0, 8) + ".txt");
try {
// No byte order mark: ExifTool reads an argument file as plain UTF-8, and three stray bytes would join the first argument.
StringBuilder sb = new StringBuilder();
foreach (string sOne in lsArgs) sb.Append(sOne.Replace("\r", " ").Replace("\n", " ")).Append("\n");
File.WriteAllText(sArgsPath, sb.ToString(), new UTF8Encoding(false));
string sOut, sErr;
int iCode = Media.run(sExif, "-@ " + Util.stringQuote(sArgsPath), out sOut, out sErr, 5);
string sSaid = (sOut + " " + sErr).Trim();
if (iCode == 0) return true;
// Which formats can be written varies by version, so the tool is asked rather than a list kept here.
Match mNoRoom = Regex.Match(sSaid, @"Writing of (\w+) files is not yet supported", RegexOptions.IgnoreCase);
sError = mNoRoom.Success ? "this ExifTool cannot write " + mNoRoom.Groups[1].Value.ToUpper() + " files; a newer one may" : "ExifTool would not write to it: " + (sSaid.Length > 200 ? sSaid.Substring(sSaid.Length - 200) : sSaid);
return false;
}
catch (Exception ex) { sError = ex.Message; return false; }
finally { try { File.Delete(sArgsPath); } catch (Exception) { } }
} // writeImageDescription method

// readImageDescription: the short and long descriptions a picture already holds, from whichever program wrote them;
// "" for both when it holds none. Read back rather than assumed, so Say What Content speaks what is really there.
public static bool readImageDescription(string sPath, out string sShort, out string sLong) {
sShort = "";
sLong = "";
string sExif = Media.exifToolProgram();
if (sExif.Length == 0 || !File.Exists(sPath)) return false;
StringBuilder sbArgs = new StringBuilder("-s -G1 -m -charset UTF8 -charset filename=UTF8");
foreach (string sField in aShortDescriptionFields) sbArgs.Append(" -").Append(sField);
foreach (string sField in aLongDescriptionFields) sbArgs.Append(" -").Append(sField);
sbArgs.Append(" ").Append(Util.stringQuote(sPath));
string sOut, sErr;
if (Media.run(sExif, sbArgs.ToString(), out sOut, out sErr, 2) != 0) return false;
Dictionary<string, string> dFound = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
foreach (string sLine in (sOut ?? "").Split('\n')) {
// "[XMP-dc]        Title                           : A dog on a beach"
Match m = Regex.Match(sLine, @"^\[([^\]]+)\]\s+(\S+)\s*:\s?(.*)$");
if (m.Success && m.Groups[3].Value.Trim().Length > 0) dFound[m.Groups[1].Value + ":" + m.Groups[2].Value] = m.Groups[3].Value.Trim();
}
foreach (string sField in aShortDescriptionFields) {
foreach (KeyValuePair<string, string> kv in dFound) if (sameField(kv.Key, sField)) { sShort = kv.Value; break; }
if (sShort.Length > 0) break;
}
foreach (string sField in aLongDescriptionFields) {
foreach (KeyValuePair<string, string> kv in dFound) if (sameField(kv.Key, sField)) { sLong = kv.Value; break; }
if (sLong.Length > 0) break;
}
return sShort.Length > 0 || sLong.Length > 0;
} // readImageDescription method

// sameField: ExifTool's own group and tag (e.g. "IFD0:XPTitle", "IPTC:Caption-Abstract") against a written name
// (e.g. "EXIF:XPTitle"). The tag must match exactly; EXIF's groups are named by directory (IFD0) when read back.
private static bool sameField(string sFound, string sWritten) {
string sFoundTag = sFound.Substring(sFound.IndexOf(':') + 1).Replace("-", "");
string sWrittenTag = sWritten.Substring(sWritten.IndexOf(':') + 1).Replace("-", "");
if (!sFoundTag.Equals(sWrittenTag, StringComparison.OrdinalIgnoreCase)) return false;
string sFoundGroup = sFound.Substring(0, sFound.IndexOf(':'));
string sWrittenGroup = sWritten.Substring(0, sWritten.IndexOf(':'));
if (sWrittenGroup.Equals("EXIF", StringComparison.OrdinalIgnoreCase)) return sFoundGroup.StartsWith("IFD", StringComparison.OrdinalIgnoreCase) || sFoundGroup.Equals("ExifIFD", StringComparison.OrdinalIgnoreCase);
if (sWrittenGroup.Equals("File", StringComparison.OrdinalIgnoreCase)) return true;
return sFoundGroup.Equals(sWrittenGroup, StringComparison.OrdinalIgnoreCase);
} // sameField method

// imageSpeech: what a screen reader should say for a picture: its short description, then the long one when it says
// more. "" when the picture holds no description.
public static string imageSpeech(string sPath) {
string sShort, sLong;
if (!readImageDescription(sPath, out sShort, out sLong)) return "";
if (sLong.Length == 0 || sLong == sShort) return sShort;
if (sShort.Length == 0) return sLong;
return sShort + "\r\n" + sLong;
} // imageSpeech method

} // Picture class

// toSpeech's hook: a picture is spoken as the description it holds.
public static partial class Conversion {
static partial void pictureText(string sPath, ref string sText) {
if (Picture.isDescribableImage(sPath) || Path.GetExtension(sPath).ToLowerInvariant() == ".bmp") sText = Picture.imageSpeech(sPath);
} // pictureText method
} // Conversion class

} // Homer namespace
