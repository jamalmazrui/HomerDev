// MarkdownEdit.cs -- writing Markdown by keystroke, for every Homer app that edits text (kit 1.468.0, 13 December 2026).
//
// Copyright 2006-2026 by Jamal Mazrui
// MIT License. See License.md, which carries the terms in full.
//
// WHY THIS EXISTS
//
// Jamal, 13 December 2026: "I have decided to make [Markdown] the native format of EdSharp ... I want the following
// Markdown features to be implemented with keys that meet Homer rules: bold, italicize, make list, start quote ...,
// a bulleted list, a numbered list, a heading of numbers 1 - 6, a link, an image, an internal link, a toc, an endnote,
// a bibliographic citation." Each of these is a change to text: given the text, the cursor and the selection, what
// replaces what, where the cursor goes, and what to say. That is the same question in EdSharp's editing window and in
// a Markdown field of a DbDo record form, so the answers live here, as plain functions on strings, and each app applies
// a MarkdownChange with its own control. Nothing here touches a window, so scripts\testMarkdownEdit proves it all.
//
// THE MARKDOWN WRITTEN is Pandoc's, the flavor every Homer conversion reads:
//   bold **text**   italic *text*   heading "## Text"   bullet "- item"   number "1. item"
//   block quote "> " before the first line of each paragraph only -- Pandoc's "lazy" form, which needs no prefix on
//     the lines a paragraph wraps onto, so a long quote stays readable line by line
//   link [text](url), or <url> with no text   image ![description](source)   internal link [Heading](#identifier)
//   endnote [^1] with "[^1]: text" at the end   citation [@key] or [@key, p. 33], with --citeproc on conversion
//   table of contents: "## Table of Contents", then a nested list of internal links, refreshed in place
//
// THE IDENTIFIERS are Pandoc's own (its auto_identifiers extension), so a link written here reaches the heading in the
// web page and the Word file Pandoc makes: formatting and links removed, every character but letters, digits, _ - and
// . removed, spaces made hyphens, lower case, everything before the first letter removed, "section" when nothing is
// left, and -1, -2 after a repeated one. A heading's own {#id} wins.
//
// C# 5, as the apps compile; no window, no file system except bibliographyKeys, which reads the files a document names.

using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;

namespace Homer
{
    // One change to a text: replace iStart to iEnd with sText, then select iSelectStart for iSelectLength (0 is a cursor),
    // both counted in the text after the change, and say sSaid. bChanged is false when nothing was replaced.
    public sealed class MarkdownChange
    {
        public int iStart, iEnd, iSelectStart, iSelectLength;
        public string sText = "", sSaid = "";
        public bool bChanged = true;
    }

    // A heading of a document: its level, its text as a reader hears it, the identifier a link reaches it by, where its
    // line starts and which line it is (from 0).
    public sealed class MarkdownHeading
    {
        public int iLevel, iPosition, iLine;
        public string sText = "", sId = "";
    }

    public static class MarkdownEdit
    {
        public const string sContentsTitle = "Table of Contents";

        // ===== Emphasis: bold and italic ========================================================================

        // toggleEmphasis: sMark "**" for bold, "*" for italic; sName "Bold" or "Italic", for what is said. A selection is
        // wrapped, or unwrapped when it or the text around it already carries the mark. With no selection, the word at the
        // cursor is; between an empty pair the pair goes; just before a closing mark the cursor steps past it, so typing
        // goes on unemphasized; anywhere else an empty pair goes in with the cursor between, ready for typing.
        public static MarkdownChange toggleEmphasis(string sAll, int iSelStart, int iSelLength, string sMark, string sName)
        {
            sAll = sAll ?? "";
            int iMark = sMark.Length;
            string sOff = "Not " + sName.ToLowerInvariant();
            if (iSelLength > 0)
            {
                string sSel = sAll.Substring(iSelStart, iSelLength);
                // Spaces at either end of a selection stay outside the marks: "**word** ", never "**word **".
                int iLead = sSel.Length - sSel.TrimStart().Length;
                int iTrail = sSel.Length - sSel.TrimEnd().Length;
                if (iLead == sSel.Length) return unchanged(iSelStart, iSelLength, "Nothing to make " + sName.ToLowerInvariant());
                int iFrom = iSelStart + iLead, iTo = iSelStart + iSelLength - iTrail;
                string sCore = sAll.Substring(iFrom, iTo - iFrom);
                if (sCore.Length >= 2 * iMark + 1 && startsWithMark(sCore, sMark) && endsWithMark(sCore, sMark))
                {
                    string sInner = sCore.Substring(iMark, sCore.Length - 2 * iMark);
                    return change(iFrom, iTo, sInner, iFrom, sInner.Length, sOff);
                }
                if (endsWithMark(sAll.Substring(0, iFrom), sMark) && startsWithMark(sAll.Substring(iTo), sMark))
                    return change(iFrom - iMark, iTo + iMark, sCore, iFrom - iMark, sCore.Length, sOff);
                return change(iFrom, iTo, sMark + sCore + sMark, iFrom + iMark, sCore.Length, sName);
            }
            int iCaret = iSelStart;
            string sBefore = sAll.Substring(0, iCaret), sAfter = sAll.Substring(iCaret);
            if (endsWithMark(sBefore, sMark) && startsWithMark(sAfter, sMark))
                return change(iCaret - iMark, iCaret + iMark, "", iCaret - iMark, 0, sOff);
            // Just before a closing mark, the cursor steps past it, so typing goes on unemphasized -- before the word rule,
            // which would otherwise take the emphasis off the word just typed.
            if (startsWithMark(sAfter, sMark) && openMarksOnLine(sAll, iCaret, sMark) % 2 == 1) return unchanged(iCaret + iMark, 0, sOff);
            int iWordStart = iCaret, iWordEnd = iCaret;
            while (iWordStart > 0 && isWordChar(sAll[iWordStart - 1])) iWordStart--;
            while (iWordEnd < sAll.Length && isWordChar(sAll[iWordEnd])) iWordEnd++;
            if (iWordEnd > iWordStart)
            {
                string sWord = sAll.Substring(iWordStart, iWordEnd - iWordStart);
                if (endsWithMark(sAll.Substring(0, iWordStart), sMark) && startsWithMark(sAll.Substring(iWordEnd), sMark))
                    return change(iWordStart - iMark, iWordEnd + iMark, sWord, iCaret - iMark, 0, sOff);
                return change(iWordStart, iWordEnd, sMark + sWord + sMark, iCaret + iMark, 0, sName);
            }
            return change(iCaret, iCaret, sMark + sMark, iCaret + iMark, 0, sName);
        }

        // A mark at the end of the text before, or the start of the text after. A single * is italic only when it is
        // not half of a bold pair, but *** -- bold and italic together -- has one for each.
        private static bool endsWithMark(string sText, string sMark)
        {
            if (!sText.EndsWith(sMark, StringComparison.Ordinal)) return false;
            if (sMark != "*") return true;
            int i = sText.Length;
            return i < 2 || sText[i - 2] != '*' || sText.EndsWith("***", StringComparison.Ordinal);
        }

        private static bool startsWithMark(string sText, string sMark)
        {
            if (!sText.StartsWith(sMark, StringComparison.Ordinal)) return false;
            if (sMark != "*") return true;
            return sText.Length < 2 || sText[1] != '*' || sText.StartsWith("***", StringComparison.Ordinal);
        }

        // How many marks open before the cursor on its line, to tell a closing mark from an opening one.
        private static int openMarksOnLine(string sAll, int iCaret, string sMark)
        {
            string sLine = sAll.Substring(lineStart(sAll, iCaret), iCaret - lineStart(sAll, iCaret));
            if (sMark == "**") return Regex.Matches(sLine, @"\*\*").Count;
            return Regex.Matches(sLine, @"(?<!\*)\*(?!\*)").Count;
        }

        private static bool isWordChar(char c)
        {
            return char.IsLetterOrDigit(c) || c == '_' || c == '\'' || c == '’' || c == '-';
        }

        // ===== Headings ==========================================================================================

        // setHeading: the cursor's line made a heading of iLevel, 1 to 6; the same level again makes it a paragraph. The
        // cursor keeps its place in the heading's words.
        public static MarkdownChange setHeading(string sAll, int iCaret, int iLevel)
        {
            sAll = sAll ?? "";
            if (iLevel < 1) iLevel = 1;
            if (iLevel > 6) iLevel = 6;
            int iStart = lineStart(sAll, iCaret), iEnd = lineEnd(sAll, iCaret);
            string sLine = sAll.Substring(iStart, iEnd - iStart);
            Match oHeading = Regex.Match(sLine, @"^( {0,3})(#{1,6})([ \t]+|$)(.*)$");
            int iOldPrefix, iOldLevel = 0;
            string sBody;
            if (oHeading.Success)
            {
                iOldLevel = oHeading.Groups[2].Value.Length;
                iOldPrefix = oHeading.Groups[1].Length + oHeading.Groups[2].Length + oHeading.Groups[3].Length;
                sBody = Regex.Replace(oHeading.Groups[4].Value, @"[ \t]+#+[ \t]*$", "");
            }
            else
            {
                iOldPrefix = sLine.Length - sLine.TrimStart().Length;
                sBody = sLine.TrimStart();
            }
            string sPrefix = iOldLevel == iLevel ? "" : new string('#', iLevel) + " ";
            string sNew = sPrefix + sBody;
            int iInBody = Math.Max(0, Math.Min(sBody.Length, iCaret - iStart - iOldPrefix));
            if (sBody.Length == 0) iInBody = 0;
            return change(iStart, iEnd, sNew, iStart + sPrefix.Length + iInBody, 0, iOldLevel == iLevel ? "Paragraph" : "Heading " + iLevel);
        }

        // ===== Lists ===============================================================================================

        // toggleList: the lines of the selection, or the cursor's line, made a bulleted ("- ") or numbered ("1. ") list,
        // keeping each line's indentation and numbering each level of it from 1; when every line already is that kind of
        // list, the markers go. Blank lines are kept and skipped. On a blank line, the marker goes in to type after.
        public static MarkdownChange toggleList(string sAll, int iSelStart, int iSelLength, bool bNumbered)
        {
            sAll = sAll ?? "";
            string sKind = bNumbered ? "Numbered list" : "Bulleted list";
            int iStart, iEnd;
            lineRange(sAll, iSelStart, iSelLength, out iStart, out iEnd);
            string sBlock = sAll.Substring(iStart, iEnd - iStart);
            if (sBlock.Trim().Length == 0)
            {
                string sMarker = bNumbered ? "1. " : "- ";
                return change(iStart, iEnd, sMarker, iStart + sMarker.Length, 0, sKind);
            }
            string[] aLines = sBlock.Split('\n');
            Regex oItem = new Regex(@"^([ \t]*)([-*+]|\d+[.)])[ \t]+(.*)$");
            bool bAllAlready = true;
            foreach (string sRaw in aLines)
            {
                string sLine = sRaw.TrimEnd('\r');
                if (sLine.Trim().Length == 0) continue;
                Match oMatch = oItem.Match(sLine);
                bool bNumber = oMatch.Success && char.IsDigit(oMatch.Groups[2].Value[0]);
                if (!oMatch.Success || bNumber != bNumbered) { bAllAlready = false; break; }
            }
            Dictionary<int, int> dCounters = new Dictionary<int, int>();
            int iItems = 0;
            for (int i = 0; i < aLines.Length; i++)
            {
                string sRaw = aLines[i];
                string sCr = sRaw.EndsWith("\r") ? "\r" : "";
                string sLine = sRaw.TrimEnd('\r');
                if (sLine.Trim().Length == 0) continue;
                Match oMatch = oItem.Match(sLine);
                string sIndent = oMatch.Success ? oMatch.Groups[1].Value : sLine.Substring(0, sLine.Length - sLine.TrimStart().Length);
                string sBody = oMatch.Success ? oMatch.Groups[3].Value : sLine.TrimStart();
                iItems++;
                if (bAllAlready) { aLines[i] = sIndent + sBody + sCr; continue; }
                int iDepth = sIndent.Replace("\t", "    ").Length;
                List<int> lsDeeper = new List<int>();
                foreach (int iKey in dCounters.Keys) if (iKey > iDepth) lsDeeper.Add(iKey);
                foreach (int iKey in lsDeeper) dCounters.Remove(iKey);
                int iNumber;
                dCounters.TryGetValue(iDepth, out iNumber);
                iNumber++;
                dCounters[iDepth] = iNumber;
                aLines[i] = sIndent + (bNumbered ? iNumber.ToString(CultureInfo.InvariantCulture) + ". " : "- ") + sBody + sCr;
            }
            string sNew = string.Join("\n", aLines);
            string sSaid = bAllAlready ? "Not a list" : sKind + ", " + plural(iItems, "item");
            if (iSelLength > 0) return change(iStart, iEnd, sNew, iStart, sNew.Length, sSaid);
            return change(iStart, iEnd, sNew, iStart + sNew.TrimEnd('\r').Length, 0, sSaid);
        }

        // ===== Block quotes ========================================================================================

        // toggleQuote: each paragraph of the selection, or the cursor's paragraph, made a block quote by a "> " before its
        // first line only, Pandoc's lazy form; when every one is quoted already, the quote marks go from every line.
        public static MarkdownChange toggleQuote(string sAll, int iSelStart, int iSelLength)
        {
            sAll = sAll ?? "";
            int iStart, iEnd;
            if (iSelLength > 0) lineRange(sAll, iSelStart, iSelLength, out iStart, out iEnd);
            else paragraphRange(sAll, iSelStart, out iStart, out iEnd);
            string sBlock = sAll.Substring(iStart, iEnd - iStart);
            if (sBlock.Trim().Length == 0) return change(iStart, iEnd, "> ", iStart + 2, 0, "Quote");
            string[] aLines = sBlock.Split('\n');
            bool bAllQuoted = true;
            bool bFirst = true;
            int iParagraphs = 0;
            foreach (string sRaw in aLines)
            {
                string sLine = sRaw.TrimEnd('\r');
                if (sLine.Trim().Length == 0) { bFirst = true; continue; }
                if (bFirst) { iParagraphs++; if (!Regex.IsMatch(sLine, @"^ {0,3}>")) bAllQuoted = false; }
                bFirst = false;
            }
            if (bAllQuoted) return unquote(sAll, iStart, iEnd - iStart);
            bFirst = true;
            for (int i = 0; i < aLines.Length; i++)
            {
                string sLine = aLines[i].TrimEnd('\r');
                if (sLine.Trim().Length == 0) { bFirst = true; continue; }
                if (bFirst && !Regex.IsMatch(sLine, @"^ {0,3}>")) aLines[i] = "> " + aLines[i].TrimStart(' ');
                bFirst = false;
            }
            string sNew = string.Join("\n", aLines);
            return change(iStart, iEnd, sNew, iStart, iSelLength > 0 ? sNew.Length : 0, "Quoted, " + plural(iParagraphs, "paragraph"));
        }

        // unquote: the quote marks taken from the start of every line of the selection, or of the cursor's paragraph.
        public static MarkdownChange unquote(string sAll, int iSelStart, int iSelLength)
        {
            sAll = sAll ?? "";
            int iStart, iEnd;
            if (iSelLength > 0) lineRange(sAll, iSelStart, iSelLength, out iStart, out iEnd);
            else paragraphRange(sAll, iSelStart, out iStart, out iEnd);
            string sBlock = sAll.Substring(iStart, iEnd - iStart);
            string sNew = Regex.Replace(sBlock, @"(?m)^ {0,3}> ?", "");
            if (sNew == sBlock) return unchanged(iSelStart, iSelLength, "Not quoted");
            return change(iStart, iEnd, sNew, iStart, iSelLength > 0 ? sNew.Length : 0, "Not quoted");
        }

        // ===== Links, images, endnotes and citations ==============================================================

        // link: [text](url), or <url> when there are no words for it.
        public static string link(string sText, string sUrl)
        {
            sText = (sText ?? "").Trim();
            sUrl = (sUrl ?? "").Trim();
            if (sText.Length == 0) return "<" + sUrl + ">";
            return "[" + escapeBrackets(sText) + "](" + urlPart(sUrl) + ")";
        }

        // image: ![description](source). The description is what a screen reader says for the picture.
        public static string image(string sDescription, string sSource)
        {
            return "![" + escapeBrackets((sDescription ?? "").Trim()) + "](" + urlPart((sSource ?? "").Trim()) + ")";
        }

        // internalLink: [heading](#identifier), to a heading of the same document.
        public static string internalLink(MarkdownHeading oHeading)
        {
            return "[" + escapeBrackets(oHeading.sText) + "](#" + oHeading.sId + ")";
        }

        // citation: [@key], or [@key, p. 33] with a locator; Pandoc's citeproc turns it into the style's citation.
        public static string citation(string sKey, string sLocator)
        {
            sKey = (sKey ?? "").Trim().TrimStart('@');
            sLocator = (sLocator ?? "").Trim();
            return "[@" + sKey + (sLocator.Length > 0 ? ", " + sLocator : "") + "]";
        }

        // endnote: a numbered reference, [^3], at the cursor, and its text, "[^3]: ...", at the end of the document with
        // the others; the next number is one more than the highest in use. The cursor follows the reference.
        public static MarkdownChange endnote(string sAll, int iCaret, string sNote)
        {
            sAll = sAll ?? "";
            int iHighest = 0;
            foreach (Match oLabel in Regex.Matches(sAll, @"\[\^(\d+)\]"))
            {
                int iValue;
                if (int.TryParse(oLabel.Groups[1].Value, out iValue) && iValue > iHighest) iHighest = iValue;
            }
            int iNumber = iHighest + 1;
            string sRef = "[^" + iNumber.ToString(CultureInfo.InvariantCulture) + "]";
            string sNl = sAll.Contains("\r\n") ? "\r\n" : "\n";
            string sTail = sAll.Substring(iCaret);
            string sWhole = sAll.Substring(0, iCaret) + sRef + sTail;
            string sTrimmed = sWhole.TrimEnd('\r', '\n', ' ', '\t');
            string sLastLine = sTrimmed.Substring(lineStart(sTrimmed, sTrimmed.Length));
            bool bAfterNote = Regex.IsMatch(sLastLine, @"^\[\^[^\]]+\]:");
            string sDefinition = (bAfterNote ? sNl : sNl + sNl) + sRef + ": " + (sNote ?? "").Trim().Replace("\r", " ").Replace("\n", " ") + sNl;
            string sNewTail = sRef + sTrimmed.Substring(iCaret + sRef.Length) + sDefinition;
            return change(iCaret, sAll.Length, sNewTail, iCaret + sRef.Length, 0, "Endnote " + iNumber.ToString(CultureInfo.InvariantCulture));
        }

        private static string escapeBrackets(string sText)
        {
            return sText.Replace("[", "\\[").Replace("]", "\\]");
        }

        // A link's address in Markdown: a space or a parenthesis would end it, so such an address goes in angle brackets.
        private static string urlPart(string sUrl)
        {
            if (sUrl.IndexOfAny(new char[] { ' ', '(', ')' }) >= 0) return "<" + sUrl + ">";
            return sUrl;
        }

        // ===== Headings found, identifiers, table of contents =====================================================

        // headings: every ATX heading ("# " to "###### ") outside the front matter and fenced code, with Pandoc's identifier.
        public static List<MarkdownHeading> headings(string sAll)
        {
            return headings(sAll, false);
        }

        // PANDOC AND GITHUB BOTH (13 December 2026, Jamal: "My preference is to support both Pandoc and GitHub Markdown").
        // The two agree on emphasis, lists, the relaxed block quote, links, images and endnotes; where they differ is a
        // heading's identifier. bGitHub gives GitHub's (github-slugger's), which a link inside a README on GitHub needs;
        // otherwise Pandoc's, which every Homer conversion makes. GitHub shows {#id} as words, so for GitHub it is part of the heading's words.
        public static List<MarkdownHeading> headings(string sAll, bool bGitHub)
        {
            sAll = sAll ?? "";
            List<MarkdownHeading> lHeadings = new List<MarkdownHeading>();
            Dictionary<string, int> dUsed = new Dictionary<string, int>(StringComparer.Ordinal);
            string[] aLines = sAll.Split('\n');
            int iPosition = 0, iFirst = frontMatterLines(aLines);
            string sFence = "";
            for (int i = 0; i < aLines.Length; i++)
            {
                string sLine = aLines[i].TrimEnd('\r');
                int iHere = iPosition;
                iPosition += aLines[i].Length + 1;
                if (i < iFirst) continue;
                Match oFence = Regex.Match(sLine, @"^ {0,3}(`{3,}|~{3,})");
                if (sFence.Length > 0)
                {
                    if (oFence.Success && oFence.Groups[1].Value[0] == sFence[0] && oFence.Groups[1].Value.Length >= sFence.Length && sLine.Trim() == oFence.Groups[1].Value) sFence = "";
                    continue;
                }
                if (oFence.Success) { sFence = oFence.Groups[1].Value; continue; }
                Match oHeading = Regex.Match(sLine, @"^ {0,3}(#{1,6})[ \t]+(.+?)[ \t]*$");
                if (!oHeading.Success) continue;
                string sRaw = Regex.Replace(oHeading.Groups[2].Value, @"[ \t]+#+$", "");
                string sId = "";
                Match oAttribute = Regex.Match(sRaw, @"[ \t]*\{([^}]*)\}$");
                if (oAttribute.Success && !bGitHub)
                {
                    Match oId = Regex.Match(oAttribute.Groups[1].Value, @"#([^\s}]+)");
                    if (oId.Success) sId = oId.Groups[1].Value;
                    sRaw = sRaw.Substring(0, oAttribute.Index);
                }
                MarkdownHeading oFound = new MarkdownHeading();
                oFound.iLevel = oHeading.Groups[1].Value.Length;
                oFound.sText = plainText(sRaw);
                oFound.iPosition = iHere;
                oFound.iLine = i;
                if (sId.Length == 0)
                {
                    string sBase = identifier(oFound.sText, bGitHub);
                    sId = sBase;
                    int iSeen;
                    if (dUsed.TryGetValue(sBase, out iSeen))
                    {
                        do { sId = sBase + "-" + iSeen.ToString(CultureInfo.InvariantCulture); iSeen++; } while (dUsed.ContainsKey(sId));
                        dUsed[sBase] = iSeen;
                    }
                }
                if (!dUsed.ContainsKey(sId)) dUsed[sId] = 1;
                oFound.sId = sId;
                lHeadings.Add(oFound);
            }
            return lHeadings;
        }

        // plainText: a heading's words as a reader hears them -- a link's or image's words for the link, no emphasis
        // marks, no endnote references, no code ticks, no escapes.
        public static string plainText(string sMarkdown)
        {
            string s = sMarkdown ?? "";
            s = Regex.Replace(s, @"\[\^[^\]]*\]", "");
            s = Regex.Replace(s, @"!?\[([^\]]*)\]\([^)]*\)", "$1");
            s = Regex.Replace(s, @"!?\[([^\]]*)\]\[[^\]]*\]", "$1");
            s = Regex.Replace(s, @"<(https?://[^>]+)>", "$1");
            s = s.Replace("**", "").Replace("~~", "").Replace("`", "");
            s = Regex.Replace(s, @"(?<![\p{L}\p{Nd}])[*_]+|[*_]+(?![\p{L}\p{Nd}])", "");
            s = Regex.Replace(s, @"\\([\\`*_{}\[\]()#+\-.!])", "$1");
            return Regex.Replace(s, @"\s+", " ").Trim();
        }

        // identifier: Pandoc's auto identifier for a heading's words, or GitHub's when bGitHub.
        public static string identifier(string sText, bool bGitHub)
        {
            return bGitHub ? gitHubIdentifier(sText) : identifier(sText);
        }

        // gitHubIdentifier: GitHub's, as github-slugger makes it: lower case; letters, digits, marks, underscores and
        // hyphens kept; each space a hyphen; everything else dropped. Unlike Pandoc's, a leading number stays ("1873",
        // "99-ways-to-die"), a period goes ("dr-who-35-ways"), and hyphens are not run together.
        public static string gitHubIdentifier(string sText)
        {
            string s = Regex.Replace(Regex.Replace(sText ?? "", @"!?\[([^\]]*)\]\([^)]*\)", "$1"), @"<[^>]+>", "");
            s = plainText(s).ToLowerInvariant();
            StringBuilder sb = new StringBuilder();
            foreach (char c in s)
            {
                UnicodeCategory oCategory = char.GetUnicodeCategory(c);
                if (char.IsLetterOrDigit(c) || c == '_' || c == '-' || oCategory == UnicodeCategory.NonSpacingMark || oCategory == UnicodeCategory.SpacingCombiningMark) sb.Append(c);
                else if (c == ' ') sb.Append('-');
            }
            return sb.ToString();
        }

        public static string identifier(string sText)
        {
            // As conversion.py's pandocId: a backslash and letters is a raw TeX command, dropped; smart typography turns ---,
            // -- and ... into dashes and an ellipsis, which the identifier drops; an HTML tag goes.
            string s = Regex.Replace(sText ?? "", @"\\[A-Za-z]+", "").Replace("---", "").Replace("--", "").Replace("...", "");
            s = Regex.Replace(Regex.Replace(s, @"!?\[([^\]]*)\]\([^)]*\)", "$1"), @"<[^>]+>", "");
            s = plainText(s).ToLowerInvariant();
            StringBuilder sb = new StringBuilder();
            foreach (char c in s)
            {
                if (char.IsLetterOrDigit(c) || c == '_' || c == '-' || c == '.') sb.Append(c);
                else if (char.IsWhiteSpace(c)) sb.Append('-');
            }
            string sId = sb.ToString();
            int iLetter = 0;
            while (iLetter < sId.Length && !char.IsLetter(sId[iLetter])) iLetter++;
            sId = sId.Substring(iLetter);
            return sId.Length == 0 ? "section" : sId;
        }

        // tableOfContents: a "Table of Contents" heading and a nested list of links to the headings below the title, to
        // iMaxLevel deep. One already there has its list replaced, wherever it is; else it goes in at the cursor's line.
        // The title is the document's one level-1 heading, so its level-2 headings are the list's first level; a document
        // with several level-1 headings starts the list there.
        public static MarkdownChange tableOfContents(string sAll, int iCaret, int iMaxLevel)
        {
            return tableOfContents(sAll, iCaret, iMaxLevel, false);
        }

        public static MarkdownChange tableOfContents(string sAll, int iCaret, int iMaxLevel, bool bGitHub)
        {
            sAll = sAll ?? "";
            string sNl = sAll.Contains("\r\n") ? "\r\n" : "\n";
            List<MarkdownHeading> lAll = headings(sAll, bGitHub);
            MarkdownHeading oExisting = null;
            int iTitles = 0;
            foreach (MarkdownHeading oHeading in lAll)
            {
                if (oHeading.iLevel == 1) iTitles++;
                if (oExisting == null && isContentsHeading(oHeading)) oExisting = oHeading;
            }
            int iBase = iTitles == 1 ? 2 : 1;
            if (iMaxLevel < iBase) iMaxLevel = iBase;
            StringBuilder sbList = new StringBuilder();
            int iCount = 0;
            foreach (MarkdownHeading oHeading in lAll)
            {
                if (oHeading == oExisting || isContentsHeading(oHeading)) continue;
                if (oHeading.iLevel < iBase || oHeading.iLevel > iMaxLevel) continue;
                sbList.Append(new string(' ', 2 * (oHeading.iLevel - iBase))).Append("- ").Append(internalLink(oHeading)).Append(sNl);
                iCount++;
            }
            if (iCount == 0) return unchanged(iCaret, 0, "No headings for a table of contents");
            string sSaid = sContentsTitle + ", " + plural(iCount, "heading");
            if (oExisting != null)
            {
                int iFrom = lineEnd(sAll, oExisting.iPosition);
                int iTo = sAll.Length;
                foreach (MarkdownHeading oHeading in lAll)
                    if (oHeading.iPosition > oExisting.iPosition) { iTo = oHeading.iPosition; break; }
                string sNew = sNl + sNl + sbList.ToString() + sNl;
                return change(iFrom, iTo, sNew, oExisting.iPosition, 0, sSaid);
            }
            int iAt = lineStart(sAll, iCaret);
            string sHeading = new string('#', iBase) + " " + sContentsTitle;
            string sBlock = sHeading + sNl + sNl + sbList.ToString() + sNl;
            return change(iAt, iAt, sBlock, iAt, 0, sSaid);
        }

        private static bool isContentsHeading(MarkdownHeading oHeading)
        {
            return string.Equals(oHeading.sText, sContentsTitle, StringComparison.OrdinalIgnoreCase)
                || string.Equals(oHeading.sText, "Contents", StringComparison.OrdinalIgnoreCase);
        }

        // ===== Front matter and bibliographies =====================================================================

        // frontMatter: the YAML between a first line of three hyphens and the next line of three hyphens or dots.
        public static string frontMatter(string sAll)
        {
            string[] aLines = (sAll ?? "").Split('\n');
            int iEnd = frontMatterLines(aLines);
            if (iEnd == 0) return "";
            StringBuilder sb = new StringBuilder();
            for (int i = 1; i < iEnd - 1; i++) sb.Append(aLines[i].TrimEnd('\r')).Append('\n');
            return sb.ToString();
        }

        // The number of lines the front matter takes, its two fence lines included; 0 when there is none.
        private static int frontMatterLines(string[] aLines)
        {
            if (aLines.Length < 2 || aLines[0].TrimEnd('\r').Trim() != "---") return 0;
            for (int i = 1; i < aLines.Length; i++)
            {
                string s = aLines[i].TrimEnd('\r').Trim();
                if (s == "---" || s == "...") return i + 1;
            }
            return 0;
        }

        // bibliographyFiles: the files the front matter's bibliography names, one or a list, as full paths from sFolder.
        public static List<string> bibliographyFiles(string sAll, string sFolder)
        {
            List<string> lsFiles = new List<string>();
            string[] aLines = frontMatter(sAll).Split('\n');
            for (int i = 0; i < aLines.Length; i++)
            {
                Match oKey = Regex.Match(aLines[i], @"^bibliography\s*:\s*(.*)$");
                if (!oKey.Success) continue;
                string sValue = oKey.Groups[1].Value.Trim();
                if (sValue.StartsWith("[")) foreach (string sPart in sValue.Trim('[', ']').Split(',')) addFile(lsFiles, sPart, sFolder);
                else if (sValue.Length > 0) addFile(lsFiles, sValue, sFolder);
                else for (int j = i + 1; j < aLines.Length; j++)
                {
                    Match oItem = Regex.Match(aLines[j], @"^\s*-\s+(.+)$");
                    if (!oItem.Success) break;
                    addFile(lsFiles, oItem.Groups[1].Value, sFolder);
                }
            }
            return lsFiles;
        }

        private static void addFile(List<string> lsFiles, string sValue, string sFolder)
        {
            string sPath = sValue.Trim().Trim('"', '\'').Trim();
            if (sPath.Length == 0) return;
            try { if (!Path.IsPathRooted(sPath) && !string.IsNullOrEmpty(sFolder)) sPath = Path.GetFullPath(Path.Combine(sFolder, sPath)); }
            catch (Exception) { }
            if (!lsFiles.Contains(sPath)) lsFiles.Add(sPath);
        }

        // bibliographyKeys: the citation keys a document can cite -- from its bibliography files (BibTeX or BibLaTeX .bib,
        // CSL JSON, CSL YAML) and its front matter's own references -- sorted, case ignored.
        public static List<string> bibliographyKeys(string sAll, string sFolder)
        {
            List<string> lsKeys = new List<string>();
            foreach (string sFile in bibliographyFiles(sAll, sFolder))
            {
                string sText;
                try { if (!File.Exists(sFile)) continue; sText = File.ReadAllText(sFile, Encoding.UTF8); }
                catch (Exception) { continue; }
                string sExt = Path.GetExtension(sFile).ToLowerInvariant();
                string sPattern = sExt == ".bib" || sExt == ".bibtex" ? @"@\w+\s*[{(]\s*([^,\s]+)\s*,"
                    : sExt == ".json" ? "\"id\"\\s*:\\s*\"([^\"]+)\""
                    : @"(?m)^\s*-?\s*id\s*:\s*['""]?([^'""\s]+)";
                foreach (Match oKey in Regex.Matches(sText, sPattern)) addKey(lsKeys, oKey.Groups[1].Value);
            }
            string sFront = frontMatter(sAll);
            int iReferences = sFront.IndexOf("references:", StringComparison.Ordinal);
            if (iReferences >= 0)
                foreach (Match oKey in Regex.Matches(sFront.Substring(iReferences), @"(?m)^\s*-?\s*id\s*:\s*['""]?([^'""\s]+)")) addKey(lsKeys, oKey.Groups[1].Value);
            lsKeys.Sort(StringComparer.OrdinalIgnoreCase);
            return lsKeys;
        }

        private static void addKey(List<string> lsKeys, string sKey)
        {
            sKey = sKey.Trim();
            if (sKey.Length > 0 && !lsKeys.Contains(sKey)) lsKeys.Add(sKey);
        }

        // ===== The format of new text ===============================================================================

        // extensionForText: the extension text with no file name of its own is saved with -- md, Markdown being the native
        // format, unless the text is plainly another format: a web page, XML, JSON, an inix or ini file, a command file, a
        // contact card, a calendar, a play list or LaTeX.
        public static string extensionForText(string sAll)
        {
            string s = (sAll ?? "").TrimStart('﻿', ' ', '\t', '\r', '\n');
            string sLower = s.Length > 400 ? s.Substring(0, 400).ToLowerInvariant() : s.ToLowerInvariant();
            if (sLower.StartsWith("<!doctype html") || sLower.StartsWith("<html")) return "htm";
            if (sLower.StartsWith("<?xml")) return "xml";
            if (sLower.StartsWith("begin:vcard")) return "vcf";
            if (sLower.StartsWith("begin:vcalendar")) return "ics";
            if (sLower.StartsWith("#extm3u")) return "m3u";
            if (sLower.StartsWith("\\documentclass")) return "tex";
            if (sLower.StartsWith("@echo off")) return "cmd";
            string sEnd = s.TrimEnd();
            if ((s.StartsWith("{") && sEnd.EndsWith("}")) || (s.StartsWith("[") && sEnd.EndsWith("]") && Regex.IsMatch(s, @"^\[\s*[{\[""\d]")))
                return "json";
            if (Regex.IsMatch(s, @"^\[[^\]\r\n]+\][ \t]*\r?\n(\s*[;#][^\n]*\n|\s*\n)*\s*[\w .-]+\s*=", RegexOptions.None)) return "inix";
            return "md";
        }

        // ===== Lines, paragraphs, and the result ====================================================================

        public static int lineStart(string sAll, int iAt)
        {
            if (iAt <= 0) return 0;
            int i = sAll.LastIndexOf('\n', Math.Min(iAt, sAll.Length) - 1);
            return i + 1;
        }

        // lineEnd: where the line's text ends, before its line break.
        public static int lineEnd(string sAll, int iAt)
        {
            int iFrom = Math.Min(Math.Max(iAt, 0), sAll.Length);
            int i = sAll.IndexOf('\n', iFrom);
            if (i < 0) i = sAll.Length;
            if (i > iFrom && sAll[i - 1] == '\r') i--;
            return i;
        }

        // lineRange: the whole lines a selection touches; a selection ending at the start of a line leaves that line out.
        private static void lineRange(string sAll, int iSelStart, int iSelLength, out int iStart, out int iEnd)
        {
            iStart = lineStart(sAll, iSelStart);
            int iLast = iSelStart + iSelLength;
            if (iSelLength > 0 && iLast > iSelStart && iLast > 0 && sAll[iLast - 1] == '\n') iLast--;
            iEnd = lineEnd(sAll, iLast);
            if (iEnd < iStart) iEnd = iStart;
        }

        // paragraphRange: the run of non-blank lines around the cursor, or its blank line.
        private static void paragraphRange(string sAll, int iCaret, out int iStart, out int iEnd)
        {
            iStart = lineStart(sAll, iCaret);
            iEnd = lineEnd(sAll, iCaret);
            if (sAll.Substring(iStart, iEnd - iStart).Trim().Length == 0) return;
            while (iStart > 0)
            {
                int iPrevious = lineStart(sAll, iStart - 1);
                if (sAll.Substring(iPrevious, Math.Max(0, iStart - 1 - iPrevious)).Trim().Length == 0) break;
                iStart = iPrevious;
            }
            while (iEnd < sAll.Length)
            {
                int iNextStart = sAll.IndexOf('\n', iEnd);
                if (iNextStart < 0) break;
                iNextStart++;
                int iNextEnd = lineEnd(sAll, iNextStart);
                if (sAll.Substring(iNextStart, iNextEnd - iNextStart).Trim().Length == 0) break;
                iEnd = iNextEnd;
            }
        }

        private static MarkdownChange change(int iStart, int iEnd, string sText, int iSelectStart, int iSelectLength, string sSaid)
        {
            MarkdownChange oChange = new MarkdownChange();
            oChange.iStart = iStart;
            oChange.iEnd = iEnd;
            oChange.sText = sText;
            oChange.iSelectStart = iSelectStart;
            oChange.iSelectLength = iSelectLength;
            oChange.sSaid = sSaid;
            return oChange;
        }

        private static MarkdownChange unchanged(int iSelectStart, int iSelectLength, string sSaid)
        {
            MarkdownChange oChange = change(iSelectStart, iSelectStart, "", iSelectStart, iSelectLength, sSaid);
            oChange.bChanged = false;
            return oChange;
        }

        // apply: the text after a change, for a caller that holds the text as a string (a test, a script).
        public static string apply(string sAll, MarkdownChange oChange)
        {
            if (oChange == null || !oChange.bChanged) return sAll;
            return sAll.Substring(0, oChange.iStart) + oChange.sText + sAll.Substring(oChange.iEnd);
        }

        public static string plural(int iCount, string sOne)
        {
            return iCount.ToString(CultureInfo.InvariantCulture) + " " + (iCount == 1 ? sOne : sOne + "s");
        }
    }
}
