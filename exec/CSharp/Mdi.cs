// Mdi.cs -- the Homer multiple-window frame, shared by every Homer MDI app.
//
// REQUIRES: KeyMap.cs, KeyName.cs, Elevate.cs, Inix.cs, Lbc.cs, Log.cs,
// Paths.cs, Say.cs, Util.cs. The build template compiles them together.
//
// THE SHAPE. One frame holds the menu bar and the app's name. Each thing being
// worked on -- a database table, a document, a folder, a basket of fruit --
// has a window of its own inside the frame. A window is a first-class object
// to a screen reader: the window list reaches it, its title is announced when
// it activates, and it keeps its own state. DbDo, EdSharp and FileDir are this
// shape, and so is any app made with newHomerApp --mdi.
//
// WHAT THE FRAME GIVES EVERY APP, so no app writes it again:
//
//   Window   F4 Current Windows, Shift+F4 Say Windows Open, Control+Tab and
//            Control+Shift+Tab Next and Previous Window, Alt+LeftArrow and
//            Alt+RightArrow Go Back and Go Forward through the windows visited
//            (WindowHistory), Control+F4 Close Window, Control+Shift+F4 Close
//            All But Current Window
//   Edit     Control+Apostrophe Save Clipboard, Control+Shift+Apostrophe
//            Append Clipboard, Alt+Shift+Apostrophe Clear Clipboard
//   Query    Alt+Apostrophe Say Clipboard
//   Misc     Alt+Shift+E Edit Settings, Control+Shift+I Invoke Script
//   Help     F1 Documentation, Shift+F1 What This Does, Alt+Shift+Slash
//            Where Am I, Alt+F1 About, Control+F1 Key Describer Toggle,
//            Control+Shift+F1 History of Changes, Hotkeys (menu only; Alt+Shift+H
//            lists every key), Alt+Shift+F1 ReadMe, Alt+F10 Alternate Menu, Alt+Shift+H Hotkey
//            Summary, F11 Elevate Version, Control+F12 Copy Log, and Play
//            Tutorials in the Homer Player
//
// The bodies of the Say, clipboard, log and Help commands are SuiteCommands,
// which an app with a frame of its own calls too (kit 1.74.0).
//
// Every key goes through KeyMap.route, so a key that types in a text box
// types, a list keeps first-letter navigation, and a command that cannot run
// says why. The rules are in KeyMap.cs and the guide is help\MdiFramework.md.
//
// THE TITLE RULE. The FRAME carries the app name and nothing else. A CHILD
// carries what it is showing and nothing else. Windows merges a maximized
// child into the frame caption, so JAWS+T reads "DbDo - [contacts.db]"; a
// child that repeated the app name made the reader say it twice.
//
// THE LEVELS OF NEXT AND PREVIOUS (the suite contract, help\HomerSuite.md):
// Control+Tab moves between windows; Control+F6 between the things inside a
// window in a fixed order; Alt+F6 between them in the order last visited;
// F6 between the views or parts of the current thing. The frame owns the
// first; an app adds the others when it has such things.
//
// COMPATIBILITY. addItem(name, Keys, summary) and onCommand(name) still work,
// so an app written for the earlier frame compiles unchanged.
//
// Nothing here throws where it can help it: a frame that dies takes every
// open window with it, so failures are logged and stepped over.

using System;
using System.Collections.Generic;
using System.Collections.Specialized;
using System.Drawing;
using System.Windows.Forms;

namespace Homer {

// ------- window services, usable by any frame -------

// MdiWindows: the window commands, for a frame of any kind -- this kit's
// MdiFrame, or an older app frame that has not moved to it yet.
public static class MdiWindows {

    public static List<string> titles(Form frmFrame) {
        List<string> lsTitles = new List<string>();
        if (frmFrame == null) return lsTitles;
        foreach (Form frm in frmFrame.MdiChildren) lsTitles.Add(frm.Text);
        return lsTitles;
    }

    public static string countText(int iCount) {
        return iCount == 1 ? "1 window open" : iCount.ToString() + " windows open";
    }

    // sayOpen: Shift+F4. The count, then the titles, as separate utterances.
    public static bool sayOpen(Form frmFrame) {
        List<string> lsTitles = titles(frmFrame);
        List<string> lsParts = new List<string>();
        lsParts.Add(countText(lsTitles.Count));
        lsParts.AddRange(lsTitles);
        return KeyMap.answer("Windows Open", lsParts.ToArray());
    }

    // windowHint (kit 1.436.0, 10 December 2026): Shift+F1 on a window in Current Windows says one sentence about it, so
    // the person can tell which to go to. An app sets this to describe its own windows -- EdSharp a document's size, FileDir
    // a folder's contents -- and when it does not, a window whose title names a file or folder that exists is described
    // from the disk.
    public static Func<Form, string> windowHint;

    // pick: F4. A list of the open windows; Enter goes to the one chosen.
    public static bool pick(Form frmFrame) {
        Form[] afrmChildren = frmFrame.MdiChildren;
        if (afrmChildren.Length == 0) { Say.sayForced(countText(0)); return true; }
        List<string> lsTitles = titles(frmFrame);
        using (LbcDialog dlg = new LbcDialog("Current Windows", frmFrame)) {
            ListBox lb = dlg.addPickBox("&Window:", lsTitles,
                frmFrame.ActiveMdiChild == null ? "" : frmFrame.ActiveMdiChild.Text,
                "Type the start of a title, then press Enter to go to that window.");
            LbcHints.setItemDescriber(lb, delegate(string sItem) {
                int iAt = lsTitles.IndexOf(sItem);
                if (iAt < 0 || iAt >= afrmChildren.Length || afrmChildren[iAt].IsDisposed) return "";
                if (windowHint != null) {
                    string sOwn = windowHint(afrmChildren[iAt]) ?? "";
                    if (sOwn.Trim().Length > 0) return sOwn.Trim();
                }
                System.Text.RegularExpressions.Match oPath = System.Text.RegularExpressions.Regex.Match(sItem, @"([A-Za-z]:\\[^<>""|?*]*|\\\\[^<>""|?*]+)");
                return oPath.Success ? LbcHints.pathHint(oPath.Groups[1].Value.Trim().TrimEnd('-').Trim()) : "";
            });
            if (!dlg.runOkCancel()) return true;
            int iPick = lb.SelectedIndex;
            if (iPick >= 0 && iPick < afrmChildren.Length && !afrmChildren[iPick].IsDisposed) afrmChildren[iPick].Activate();
        }
        return true;
    }

    // step: Control+Tab and Control+Shift+Tab, in a fixed order.
    public static bool step(Form frmFrame, int iDirection) {
        Form[] afrmChildren = frmFrame.MdiChildren;
        if (afrmChildren.Length < 2) { Say.sayForced(countText(afrmChildren.Length)); return true; }
        int iNow = Array.IndexOf(afrmChildren, frmFrame.ActiveMdiChild);
        if (iNow < 0) iNow = 0;
        int iNext = (iNow + iDirection + afrmChildren.Length) % afrmChildren.Length;
        afrmChildren[iNext].Activate();
        return true;
    }

    // closeCurrent: Control+F4. A window that refuses (unsaved work the
    // person chose to keep) stays open; its own question said why.
    public static bool closeCurrent(Form frmFrame) {
        if (frmFrame.ActiveMdiChild == null) { Say.sayForced(countText(0)); return true; }
        frmFrame.ActiveMdiChild.Close();
        return true;
    }

    // closeOthers: Control+Shift+F4. Counts only the windows that really closed.
    public static bool closeOthers(Form frmFrame) {
        Form frmKeep = frmFrame.ActiveMdiChild;
        int iClosed = 0, iKept = 0;
        foreach (Form frm in frmFrame.MdiChildren) {
            if (frm == frmKeep) continue;
            frm.Close();
            if (frm.IsDisposed || !frm.Visible) iClosed++;
            else iKept++;
        }
        string sClosed = iClosed == 1 ? "1 window closed" : iClosed.ToString() + " windows closed";
        if (iKept > 0) Say.sayForced(sClosed + ", " + (iKept == 1 ? "1 kept open" : iKept.ToString() + " kept open"));
        else Say.sayForced(sClosed);
        return true;
    }
}

// ------- the clipboard and text files -------

// ClipFile: moving the clipboard's text into a file, by the suite's text-file
// rules (help\HomerSuite.md): a new file is UTF-8 with a byte order mark and
// CRLF line endings and never replaces a file; an append detects the file's
// encoding, never puts a second byte order mark mid-file, says whether it
// started a new line, and leaves the file as it was if anything fails.
public static class ClipFile {

    public static string clipboardText() {
        try { if (Clipboard.ContainsText()) return Clipboard.GetText(); }
        catch (Exception oError) { Log.exception(oError); }
        return "";
    }

    public static string toCrLf(string sText) {
        return (sText == null ? "" : sText).Replace("\r\n", "\n").Replace("\r", "\n").Replace("\n", "\r\n");
    }

    // proposedPath: "Clipboard 2026-10-18 1405.txt" in the folder, with a
    // number added when that name is taken, so the proposal never replaces.
    public static string proposedPath(string sFolder) {
        string sStem = "Clipboard " + DateTime.Now.ToString("yyyy-MM-dd HHmm");
        string sPath = System.IO.Path.Combine(sFolder, sStem + ".txt");
        for (int i = 2; System.IO.File.Exists(sPath); i++) sPath = System.IO.Path.Combine(sFolder, sStem + " " + i.ToString() + ".txt");
        return sPath;
    }

    // writeNew: a new file only. CreateNew fails if the file exists, so an
    // existing file can never be replaced, even by a race.
    public static bool writeNew(string sPath, string sText, out string sError) {
        sError = "";
        try {
            using (System.IO.FileStream oStream = new System.IO.FileStream(sPath, System.IO.FileMode.CreateNew, System.IO.FileAccess.Write)) {
                byte[] abBom = new byte[] { 0xEF, 0xBB, 0xBF };
                byte[] abText = new System.Text.UTF8Encoding(false).GetBytes(toCrLf(sText));
                oStream.Write(abBom, 0, abBom.Length);
                oStream.Write(abText, 0, abText.Length);
            }
            return true;
        }
        catch (Exception oError) {
            Log.exception(oError);
            sError = oError.Message;
            return false;
        }
    }

    // appendRefusal: "" when text can be appended to these bytes as UTF-8,
    // otherwise the plain reason it cannot. Only UTF-8 is appended to; any
    // other encoding would end up mixed in one file.
    public static string appendRefusal(byte[] abExisting) {
        if (abExisting.Length >= 2 && ((abExisting[0] == 0xFF && abExisting[1] == 0xFE) || (abExisting[0] == 0xFE && abExisting[1] == 0xFF)))
            return "it is in UTF-16, and adding UTF-8 text would mix two encodings in one file";
        int iStart = hasBom(abExisting) ? 3 : 0;
        try {
            new System.Text.UTF8Encoding(false, true).GetString(abExisting, iStart, abExisting.Length - iStart);
            return "";
        }
        catch (Exception) {
            return "it is not in UTF-8 (it may be in an older Windows code page), and adding UTF-8 text would mix two encodings in one file";
        }
    }

    private static bool hasBom(byte[] ab) {
        return ab.Length >= 3 && ab[0] == 0xEF && ab[1] == 0xBB && ab[2] == 0xBF;
    }

    // append: the clipboard text at the end of an existing UTF-8 file, on a
    // new line when the file does not already end with one. Written to a
    // temporary file beside it, then swapped in, so a failure halfway leaves
    // the original exactly as it was.
    public static bool append(string sPath, string sText, out bool bAddedBreak, out string sError) {
        bAddedBreak = false;
        sError = "";
        string sTemp = "";
        try {
            byte[] abExisting = System.IO.File.ReadAllBytes(sPath);
            string sWhy = appendRefusal(abExisting);
            if (sWhy.Length > 0) { sError = sWhy; return false; }
            List<byte> lsBytes = new List<byte>(abExisting);
            if (abExisting.Length == 0) lsBytes.AddRange(new byte[] { 0xEF, 0xBB, 0xBF });
            int iEnd = abExisting.Length;
            bool bEndsWithBreak = iEnd > 0 && abExisting[iEnd - 1] == 0x0A;
            bool bOnlyBom = iEnd == 3 && hasBom(abExisting);
            if (iEnd > 0 && !bEndsWithBreak && !bOnlyBom) {
                lsBytes.Add(0x0D);
                lsBytes.Add(0x0A);
                bAddedBreak = true;
            }
            lsBytes.AddRange(new System.Text.UTF8Encoding(false).GetBytes(toCrLf(sText)));
            sTemp = sPath + ".homer-append.tmp";
            System.IO.File.WriteAllBytes(sTemp, lsBytes.ToArray());
            System.IO.File.Replace(sTemp, sPath, null);
            return true;
        }
        catch (Exception oError) {
            Log.exception(oError);
            sError = oError.Message;
            try { if (sTemp.Length > 0 && System.IO.File.Exists(sTemp)) System.IO.File.Delete(sTemp); } catch (Exception) { }
            return false;
        }
    }
}

// ------- the suite's shared commands -------

// SuiteCommands: ONE NAME, KEY AND DESCRIPTION MEANS ONE PIECE OF CODE (the
// suite contract, help\HomerSuite.md). Every Homer app's Say Clipboard, Say
// Time, Copy Log, clipboard family and Help openers call these, whatever frame
// the app has -- this kit's MdiFrame, or an app's own frame that has not moved
// to it yet -- so the wording and the behavior are the same in every app.
//
// Each method takes only what it needs: an owner window for a dialog, a log
// path for an app that keeps its own log. The Say methods answer through
// KeyMap.answer, so one press speaks, two spell, and three show a read-only
// window, wherever the kit's router counted the presses.
//
// The window family is MdiWindows, above; ClipFile does the file work. The
// kit's checkKeys confirms, on every push, that each manifest command marked
// shared= really calls the method named here.
//
// BEST OF THE APPS (kit 1.74.0): Say Clipboard reads a list of copied files
// as FileDir did; Copy Log puts the log on the clipboard as a file AND as its
// path, as EdSharp and FileDir did; everything else is the frame's.
// AlternateEntry: one command the Alternate Menu offers (kit 1.173.0). An app fills these from its menus with
// SuiteCommands.alternateEntries, or from the kit's command table; oItem is whatever the app runs when it is chosen.
public class AlternateEntry {
    public string sName = "";
    public string sKeys = "";
    public string sSummary = "";
    public bool bAvailable = true;
    public object oItem;
    // sMenu: the menu-bar menu it is on, without its "&" (kit 1.376.0, for the Context Menu's groups). bDialog: its
    // caption ends in "...", so it opens a dialog, and the Context Menu keeps the "..." on it.
    public string sMenu = "";
    public bool bDialog = false;
}

// ContextNode: one line of the Context Menu (kit 1.376.0). A command has oEntry; a group has lChildren. cLetter is its
// trigger letter, or '\0' when it has none.
public class ContextNode {
    public string sName = "";
    public char cLetter = '\0';
    public AlternateEntry oEntry;
    public List<ContextNode> lChildren;
}

public static class SuiteCommands {

    public const string sNoText = "The clipboard holds no text";

    // ------- the Alternate Menu, the same in every Homer app (kit 1.173.0, 9 November 2026) -------
    //
    // THE DESIGN JAMAL ASKED FOR. One list of every command, with no filter box before it: drift had added one in
    // DbDo. The list answers the suite's search keys, as every Lbc pick list does -- Control+F filters by a
    // substring, Control+Shift+F clears the filter, Control+J and Control+Shift+J jump forward and back to a line
    // holding a substring, F3 and Shift+F3 go to the next and previous match, all without regard to case -- and
    // three buttons order it: Menu order, as the menus show the commands (the default), Name order, alphabetical by
    // name, and Key order, alphabetical by key, commands without one last. A re-ordered list keeps its filter.

    // alternateEntries: every command on a menu bar, in menu order, from each menu and its submenus; separators,
    // hidden items, the open-window list and miSkip (the Alternate Menu itself) are left out. fSummary gives an
    // item's one-sentence description; it may be null.
    public static List<AlternateEntry> alternateEntries(MenuStrip oStrip, Func<ToolStripMenuItem, string> fSummary, ToolStripMenuItem miSkip) {
        List<AlternateEntry> lEntries = new List<AlternateEntry>();
        if (oStrip == null) return lEntries;
        // AN MDI CHILD'S MENUS ARE IN ITS FRAME (kit 1.175.0, 9 November 2026). Windows Forms moves a child's menu items
        // into the frame's menu bar while the child is active, leaving the child's own bar empty, so DbDo's Alternate
        // Menu said "0 commands". An empty bar is read from the frame that holds the merged menus.
        if (oStrip.Items.Count == 0) {
            Form oForm = oStrip.FindForm();
            if (oForm != null && oForm.MdiParent != null && oForm.MdiParent.MainMenuStrip != null) oStrip = oForm.MdiParent.MainMenuStrip;
        }
        foreach (ToolStripItem oTop in oStrip.Items) {
            ToolStripMenuItem miTop = oTop as ToolStripMenuItem;
            if (miTop == null || !miTop.Available) continue;
            int iFirst = lEntries.Count;
            addAlternateEntries(miTop, fSummary, miSkip, lEntries);
            string sMenu = (miTop.Text ?? "").Replace("&", "").Trim();
            for (int i = iFirst; i < lEntries.Count; i++) lEntries[i].sMenu = sMenu;
        }
        return lEntries;
    }

    private static void addAlternateEntries(ToolStripMenuItem miMenu, Func<ToolStripMenuItem, string> fSummary, ToolStripMenuItem miSkip, List<AlternateEntry> lEntries) {
        foreach (ToolStripItem oItem in miMenu.DropDownItems) {
            ToolStripMenuItem mi = oItem as ToolStripMenuItem;
            if (mi == null || !mi.Available || mi == miSkip || mi.IsMdiWindowListEntry) continue;
            if (mi.HasDropDownItems) { addAlternateEntries(mi, fSummary, miSkip, lEntries); continue; }
            string sName = (mi.Text ?? "").Replace("&", "").Trim();
            bool bDialog = sName.EndsWith("...");
            if (bDialog) sName = sName.Substring(0, sName.Length - 3).Trim();
            if (sName.Length == 0) continue;
            AlternateEntry oEntry = new AlternateEntry();
            oEntry.sName = sName;
            oEntry.bDialog = bDialog;
            oEntry.sKeys = (mi.ShortcutKeyDisplayString ?? "").Trim();
            if (oEntry.sKeys.Length == 0 && mi.ShortcutKeys != Keys.None) oEntry.sKeys = KeyMap.friendlyKey(mi.ShortcutKeys);
            try { oEntry.sSummary = fSummary == null ? "" : (fSummary(mi) ?? "").Trim(); }
            catch (Exception oError) { Log.exception(oError); }
            oEntry.bAvailable = mi.Enabled;
            oEntry.oItem = mi;
            lEntries.Add(oEntry);
        }
    }

    // THE LINE PATTERN (kit 1.469.0): Name (key, unavailable now, formerly old name): summary. A renamed command can
    // still be found by its old name (kit 1.241.0, A11), which stays on the line.
    private static string alternateLine(AlternateEntry o) {
        string sFormer = KeyMap.formerNamesText(o.sName);
        return Util.itemLine(o.sName, new string[] { o.sKeys.Length > 0 ? o.sKeys : "no key", o.bAvailable ? "" : "unavailable now",
            sFormer.Length > 0 ? "formerly " + sFormer : "" }, o.sSummary.Length > 0 ? o.sSummary.TrimEnd('.') + "." : "");
    }

    // ------- a command's details, from the app's own guide (kit 1.469.0, 13 December 2026) -------
    //
    // ONE SOURCE FOR A COMMAND'S DETAILS. Jamal asked for a one-line summary and longer details in Markdown for each
    // component; for a command, the details are already written, in the app's guide, help\<App>.md, so they are taken
    // from there rather than written twice, and cannot drift from the manual. commandDetails gives, in order:
    //   1. a section whose heading is the command's name, up to the next heading of its level or above;
    //   2. else the first paragraph or list item that names the command near its start (within its first 80
    //      characters, as a whole phrase), which is how a guide lists commands: "- Bold Text, Control+B: ...".
    // It answers "" when the guide says nothing of it. A passage is kept under 2,000 characters, at a paragraph's end.
    private static readonly Dictionary<string, string[]> dGuideLines = new Dictionary<string, string[]>(StringComparer.OrdinalIgnoreCase);

    public static string guidePath() {
        try { return System.IO.Path.Combine(Paths.shippedHelp(), Paths.appName + ".md"); }
        catch (Exception) { return ""; }
    }

    public static string commandDetails(string sGuide, string sName) {
        if (string.IsNullOrEmpty(sGuide) || string.IsNullOrEmpty(sName)) return "";
        string[] aLines;
        lock (dGuideLines) {
            if (!dGuideLines.TryGetValue(sGuide, out aLines)) {
                try { aLines = System.IO.File.Exists(sGuide) ? System.IO.File.ReadAllText(sGuide, System.Text.Encoding.UTF8).Replace("\r\n", "\n").Split('\n') : new string[0]; }
                catch (Exception oError) { Log.info("Command details: the guide could not be read, " + oError.Message); aLines = new string[0]; }
                dGuideLines[sGuide] = aLines;
            }
        }
        string sWanted = System.Text.RegularExpressions.Regex.Escape(sName.Trim());
        System.Text.RegularExpressions.Regex reName = new System.Text.RegularExpressions.Regex(@"(?<![\w])" + sWanted + @"(?![\w])", System.Text.RegularExpressions.RegexOptions.IgnoreCase);
        // 1. A heading of its own.
        for (int i = 0; i < aLines.Length; i++) {
            System.Text.RegularExpressions.Match oHead = System.Text.RegularExpressions.Regex.Match(aLines[i], @"^(#{1,6})\s+(.+?)\s*(\{#[^}]*\})?\s*$");
            if (!oHead.Success || !string.Equals(oHead.Groups[2].Value.Trim(), sName.Trim(), StringComparison.OrdinalIgnoreCase)) continue;
            int iLevel = oHead.Groups[1].Value.Length;
            System.Text.StringBuilder sb = new System.Text.StringBuilder();
            for (int j = i + 1; j < aLines.Length; j++) {
                System.Text.RegularExpressions.Match oNext = System.Text.RegularExpressions.Regex.Match(aLines[j], @"^(#{1,6})\s");
                if (oNext.Success && oNext.Groups[1].Value.Length <= iLevel) break;
                if (sb.Length > 2000 && aLines[j].Trim().Length == 0) break;
                sb.Append(aLines[j]).Append('\n');
            }
            return sb.ToString().Trim();
        }
        // 2. A paragraph or list item that names it near its start.
        List<string> lsBlock = new List<string>();
        for (int i = 0; i <= aLines.Length; i++) {
            string sLine = i < aLines.Length ? aLines[i] : "";
            bool bItem = System.Text.RegularExpressions.Regex.IsMatch(sLine, @"^\s{0,3}([-*+]|\d+\.)\s");
            bool bEnd = sLine.Trim().Length == 0 || sLine.StartsWith("#") || (bItem && lsBlock.Count > 0);
            if (bEnd && lsBlock.Count > 0) {
                string sBlock = string.Join("\n", lsBlock.ToArray()).Trim();
                System.Text.RegularExpressions.Match oAt = reName.Match(sBlock.Replace("**", ""));
                if (oAt.Success && oAt.Index < 80) return sBlock;
                lsBlock.Clear();
            }
            if (sLine.Trim().Length > 0 && !sLine.StartsWith("#") && !sLine.StartsWith("```")) lsBlock.Add(sLine);
        }
        return "";
    } // commandDetails method

    // showAlternateMenu: the dialog. Returns the entry chosen, or null; the caller runs it after the dialog has
    // closed, so the command acts on the window the person was in.
    public static AlternateEntry showAlternateMenu(IWin32Window owner, List<AlternateEntry> lMenuOrder) {
        if (lMenuOrder == null || lMenuOrder.Count == 0) { Say.sayForced("0 commands"); return null; }
        List<AlternateEntry> lShown = new List<AlternateEntry>(lMenuOrder);
        Func<List<string>> fLines = delegate() {
            List<string> lsLines = new List<string>();
            foreach (AlternateEntry o in lShown) lsLines.Add(alternateLine(o));
            return lsLines;
        };
        using (LbcDialog dlg = new LbcDialog("Alternate Menu", owner)) {
            ListBox lb = dlg.addPickBox("&Commands:", fLines(), "",
                "Every command, in menu order; Enter runs the one you are on. Control+F filters, Control+J jumps, F3 goes to the next match.");
            // SHIFT+F1 ON A COMMAND (kit 1.469.0): its summary, then its passage from the app's guide; pressed twice,
            // shown in a window. The line already says its name and keys, so the hint starts with what the line does not.
            string sGuide = guidePath();
            LbcHints.setItemDescriber(lb, delegate(string sLine) {
                foreach (AlternateEntry o in lShown) {
                    if (alternateLine(o) != sLine) continue;
                    string sDetails = commandDetails(sGuide, o.sName);
                    if (sDetails.Length == 0) return o.sSummary;
                    return (o.sSummary.Length > 0 && sDetails.IndexOf(o.sSummary.TrimEnd('.'), StringComparison.OrdinalIgnoreCase) < 0 ? o.sSummary + "\n\n" : "") + sDetails;
                }
                return "";
            });
            dlg.primaryList = lb;
            dlg.addBand();
            Button btnMenu = dlg.addButton("&Menu order", "Order the commands as the menus show them.");
            Button btnName = dlg.addButton("&Name order", "Order the commands alphabetically by name.");
            Button btnKey = dlg.addButton("&Key order", "Order the commands alphabetically by key, those without one last.");
            dlg.endBand();
            Action<string> aOrder = delegate(string sOrder) {
                lShown = new List<AlternateEntry>(lMenuOrder);
                if (sOrder == "Name order")
                    lShown.Sort(delegate(AlternateEntry a, AlternateEntry b) { return string.Compare(a.sName, b.sName, StringComparison.OrdinalIgnoreCase); });
                else if (sOrder == "Key order")
                    lShown.Sort(delegate(AlternateEntry a, AlternateEntry b) {
                        if ((a.sKeys.Length == 0) != (b.sKeys.Length == 0)) return a.sKeys.Length == 0 ? 1 : -1;
                        int iKeys = string.Compare(a.sKeys, b.sKeys, StringComparison.OrdinalIgnoreCase);
                        return iKeys != 0 ? iKeys : string.Compare(a.sName, b.sName, StringComparison.OrdinalIgnoreCase);
                    });
                dlg.setListItemsKeepingFilter(lb, fLines());
                lb.Focus();
                Say.say(sOrder);
            };
            btnMenu.Click += delegate(object o, EventArgs e) { aOrder("Menu order"); };
            btnName.Click += delegate(object o, EventArgs e) { aOrder("Name order"); };
            btnKey.Click += delegate(object o, EventArgs e) { aOrder("Key order"); };
            if (!dlg.runOkCancel()) return null;
            int iSource = dlg.listSourceIndex(lb, lb.SelectedIndex);
            return iSource >= 0 && iSource < lShown.Count ? lShown[iSource] : null;
        }
    }

    // runAlternateEntry: the usual way to run a chosen menu item, saying so when it cannot run now. oItem may also be
    // an Action, for a command an app offers without a menu item (kit 1.376.0).
    public static bool runAlternateEntry(AlternateEntry oChosen) {
        if (oChosen == null) return true;
        Action aRun = oChosen.oItem as Action;
        if (aRun != null) { aRun(); return true; }
        ToolStripMenuItem mi = oChosen.oItem as ToolStripMenuItem;
        if (mi == null) return true;
        if (!mi.Enabled) { Say.sayForced(oChosen.sName + " is unavailable now."); return true; }
        mi.PerformClick();
        return true;
    }

    // ------- the Context Menu, Shift+F10 and the Applications key (kit 1.376.0, 3 December 2026) -------
    //
    // WHAT JAMAL ASKED FOR. "Try the Shift+F10 context menu in Homer Suite as a way of offering commands that do not
    // have hotkeys", each with a trigger letter. Every key a Homer rule allows for I and X was taken in FileDir, so
    // Initial Change and Extension Change had become menu-only; a command reached only through a menu bar is three or
    // four keys deep and has no letter of its own. The Context Menu holds exactly the commands that have no key, so
    // each is Shift+F10 and one letter (or two, in a group), and a command given a key later leaves it by itself.
    //
    // THE LAYOUT, CHOSEN BY TRYING EACH APP'S LIST (simulated on FileDir's 27 keyless commands, EdSharp's 14 and
    // DbDo's 63 before this was written):
    //   1. FLAT, when every command can have its own letter: one press after Shift+F10.
    //   2. GROUPED, when they cannot (26 letters, and a letter must begin a word of the name): each menu-bar menu
    //      becomes a submenu of the same name and the same letter as on the menu bar (File F, Edit E, Help H...), so
    //      the letters are the ones already known, and inside each the commands get letters of their own. Commands
    //      pinned by the app (FileDir's Initial Change I and Extension Change E) stay at the top. A menu with one
    //      command, or one whose letter a pinned command holds, is not grouped: its commands sit at the top too.
    //      FileDir and EdSharp then give every command a letter; DbDo all but about 7 of some 60, which the arrows reach.
    //   Flat items and groups are in alphabetical order, as every Homer list is.
    //
    // THE LETTERS. A letter is the first letter of a word of the name (the Homer rule), never of a little word like
    // "to", "or" or "with", which would teach nothing. Each menu has each letter at most once. The letters are chosen
    // by maximum matching (Kuhn's method): commands are taken in priority order -- pinned, then menu order, the Help
    // menu's documents last -- and each takes its first word's letter if it is free, else another word's, else a
    // letter held by an earlier command that can move to one of its own other words. So as many commands as possible
    // get a letter, and the earlier ones keep the letters they prefer. A pinned command takes only its pinned letter.
    //
    // RUNNING ONE. The chosen command runs after the menu has closed, so it acts on the window and the item the person
    // was on, as the Alternate Menu's do. Each item's description is spoken after a pause, through MenuSpeech, as on
    // the menu bar; a command that cannot run now is shown dimmed and says why it is unavailable when chosen.

    private static readonly string[] aMinorWords = {
        "a", "an", "and", "as", "at", "by", "for", "from", "in", "into", "of", "on", "or", "the", "to", "with" };

    // keylessEntries: the commands on a menu bar that have no key now. A command the item shows no key for, but which
    // the kit's router binds -- an alias added after the menu was built -- has a key, and is left out.
    public static List<AlternateEntry> keylessEntries(List<AlternateEntry> lAll) {
        List<AlternateEntry> lKeyless = new List<AlternateEntry>();
        if (lAll == null) return lKeyless;
        foreach (AlternateEntry o in lAll) {
            if ((o.sKeys ?? "").Trim().Length > 0) continue;
            KeyMap.Command oCommand = KeyMap.commandById(KeyMap.toId(o.sName));
            bool bBound = false;
            if (oCommand != null) foreach (Keys k in oCommand.lsKeys) if (k != Keys.None) bBound = true;
            if (!bBound) lKeyless.Add(o);
        }
        return lKeyless;
    }

    // letterCandidates: the first letter of each word of a name that is not a little word, in order, without repeats.
    public static List<char> letterCandidates(string sName) {
        List<char> lLetters = new List<char>();
        foreach (string sWord in (sName ?? "").Split(new char[] { ' ', '/', '-' }, StringSplitOptions.RemoveEmptyEntries)) {
            if (!char.IsLetter(sWord[0])) continue;
            if (Array.IndexOf(aMinorWords, sWord.ToLowerInvariant()) >= 0) continue;
            char c = char.ToUpperInvariant(sWord[0]);
            if (!lLetters.Contains(c)) lLetters.Add(c);
        }
        return lLetters;
    }

    // matchLetters: maximum matching of items to letters. lCandidates[i] is item i's letters in preference order;
    // lPriority lists the items in priority order. Returns each item's letter, or '\0' for none.
    public static char[] matchLetters(List<List<char>> lCandidates, List<int> lPriority) {
        Dictionary<char, int> dOwner = new Dictionary<char, int>();
        foreach (int i in lPriority) tryLetter(i, lCandidates, dOwner, new HashSet<char>());
        char[] aLetters = new char[lCandidates.Count];
        foreach (KeyValuePair<char, int> kv in dOwner) aLetters[kv.Value] = kv.Key;
        return aLetters;
    }

    private static bool tryLetter(int i, List<List<char>> lCandidates, Dictionary<char, int> dOwner, HashSet<char> setTried) {
        foreach (char c in lCandidates[i]) {
            if (setTried.Contains(c)) continue;
            setTried.Add(c);
            int iOwner;
            if (!dOwner.TryGetValue(c, out iOwner) || tryLetter(iOwner, lCandidates, dOwner, setTried)) { dOwner[c] = i; return true; }
        }
        return false;
    }

    // letterCommands: letters for a list of commands, pinned first, the Help menu's last.
    private static char[] letterCommands(List<AlternateEntry> l, Dictionary<string, char> dPinned) {
        List<List<char>> lCandidates = new List<List<char>>();
        List<int> lPinned = new List<int>(), lMain = new List<int>(), lHelp = new List<int>();
        for (int i = 0; i < l.Count; i++) {
            char cPin;
            if (dPinned != null && dPinned.TryGetValue(l[i].sName, out cPin)) { lCandidates.Add(new List<char> { char.ToUpperInvariant(cPin) }); lPinned.Add(i); }
            else { lCandidates.Add(letterCandidates(l[i].sName)); if (isHelpMenu(l[i].sMenu)) lHelp.Add(i); else lMain.Add(i); }
        }
        lPinned.AddRange(lMain);
        lPinned.AddRange(lHelp);
        return matchLetters(lCandidates, lPinned);
    }

    private static bool isHelpMenu(string sMenu) { return string.Equals(sMenu, "Help", StringComparison.OrdinalIgnoreCase); }

    private static bool isPinned(AlternateEntry o, Dictionary<string, char> dPinned) { return dPinned != null && dPinned.ContainsKey(o.sName); }

    private static ContextNode commandNode(AlternateEntry o, char c) {
        ContextNode oNode = new ContextNode();
        oNode.sName = o.sName;
        oNode.cLetter = c;
        oNode.oEntry = o;
        return oNode;
    }

    private static void sortNodes(List<ContextNode> l) {
        l.Sort(delegate(ContextNode a, ContextNode b) { return string.Compare(a.sName, b.sName, StringComparison.OrdinalIgnoreCase); });
    }

    // contextLayout: the Context Menu's lines for these commands (see the design above). dPinned: command name to the
    // letter it must have, may be null.
    public static List<ContextNode> contextLayout(List<AlternateEntry> lEntries, Dictionary<string, char> dPinned) {
        List<ContextNode> lTop = new List<ContextNode>();
        if (lEntries == null || lEntries.Count == 0) return lTop;
        char[] aFlat = letterCommands(lEntries, dPinned);
        if (Array.IndexOf(aFlat, '\0') < 0) {
            for (int i = 0; i < lEntries.Count; i++) lTop.Add(commandNode(lEntries[i], aFlat[i]));
            sortNodes(lTop);
            return lTop;
        }
        // GROUPED. The menus in menu-bar order, each with its unpinned commands.
        List<string> lMenus = new List<string>();
        foreach (AlternateEntry o in lEntries) if (!isPinned(o, dPinned) && !lMenus.Contains(o.sMenu)) lMenus.Add(o.sMenu);
        HashSet<string> setLoose = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (string sMenu in lMenus) {
            int iCount = 0;
            foreach (AlternateEntry o in lEntries) if (o.sMenu == sMenu && !isPinned(o, dPinned)) iCount++;
            if (iCount < 2 || sMenu.Length == 0) setLoose.Add(sMenu);
        }
        while (true) {
            // Top-level items: pinned commands, then groups (only their own initial), then loose commands.
            List<string> lGroups = new List<string>();
            foreach (string sMenu in lMenus) if (!setLoose.Contains(sMenu)) lGroups.Add(sMenu);
            List<AlternateEntry> lLoose = new List<AlternateEntry>();
            foreach (AlternateEntry o in lEntries) if (isPinned(o, dPinned)) lLoose.Add(o);
            List<List<char>> lCandidates = new List<List<char>>();
            List<int> lPriority = new List<int>();
            foreach (AlternateEntry o in lLoose) { char cPin = dPinned[o.sName]; lCandidates.Add(new List<char> { char.ToUpperInvariant(cPin) }); }
            int iGroupStart = lCandidates.Count;
            foreach (string sGroup in lGroups) lCandidates.Add(new List<char> { char.ToUpperInvariant(sGroup[0]) });
            int iLooseStart = lCandidates.Count;
            List<int> lLooseHelp = new List<int>();
            foreach (AlternateEntry o in lEntries) {
                if (isPinned(o, dPinned) || !setLoose.Contains(o.sMenu)) continue;
                lLoose.Add(o);
                lCandidates.Add(letterCandidates(o.sName));
            }
            for (int i = 0; i < lCandidates.Count; i++) {
                // Loose commands follow the pinned ones in lLoose, so candidate i (past the groups) is lLoose[i - groups].
                bool bHelp = i >= iLooseStart && isHelpMenu(lLoose[i - lGroups.Count].sMenu);
                if (bHelp) lLooseHelp.Add(i); else lPriority.Add(i);
            }
            lPriority.AddRange(lLooseHelp);
            char[] aLetters = matchLetters(lCandidates, lPriority);
            string sLost = null;
            for (int g = 0; g < lGroups.Count; g++) if (aLetters[iGroupStart + g] == '\0') { sLost = lGroups[g]; break; }
            if (sLost != null) { setLoose.Add(sLost); continue; }
            // Settled: build the lines.
            for (int i = 0; i < iGroupStart; i++) lTop.Add(commandNode(lLoose[i], aLetters[i]));
            for (int i = iLooseStart; i < lCandidates.Count; i++) lTop.Add(commandNode(lLoose[i - lGroups.Count], aLetters[i]));
            for (int g = 0; g < lGroups.Count; g++) {
                ContextNode oGroup = new ContextNode();
                oGroup.sName = lGroups[g];
                oGroup.cLetter = aLetters[iGroupStart + g];
                oGroup.lChildren = new List<ContextNode>();
                List<AlternateEntry> lIn = new List<AlternateEntry>();
                foreach (AlternateEntry o in lEntries) if (o.sMenu == lGroups[g] && !isPinned(o, dPinned)) lIn.Add(o);
                char[] aIn = letterCommands(lIn, null);
                for (int i = 0; i < lIn.Count; i++) oGroup.lChildren.Add(commandNode(lIn[i], aIn[i]));
                sortNodes(oGroup.lChildren);
                lTop.Add(oGroup);
            }
            sortNodes(lTop);
            return lTop;
        }
    }

    // focusedControl: the control with the focus inside a window, through its containers and its active MDI child;
    // the window itself when nothing inside has the focus. The Context Menu shows there.
    public static Control focusedControl(Form oForm) {
        if (oForm == null) return null;
        Control oAt = oForm.ActiveMdiChild != null ? (Control) oForm.ActiveMdiChild : oForm;
        ContainerControl oContainer = oAt as ContainerControl;
        while (oContainer != null && oContainer.ActiveControl != null) {
            oAt = oContainer.ActiveControl;
            oContainer = oAt as ContainerControl;
        }
        return oAt;
    }

    // contextCaption: the name with "&" before the word that gives its letter -- the first word, not a little word,
    // that begins with it -- and "..." kept on a command that opens a dialog.
    public static string contextCaption(ContextNode oNode) {
        string sName = oNode.sName.Replace("&", "&&");
        if (oNode.cLetter != '\0') {
            string[] aWords = sName.Split(' ');
            int iAt = -1;
            for (int i = 0; i < aWords.Length && iAt < 0; i++)
                if (aWords[i].Length > 0 && char.ToUpperInvariant(aWords[i][0]) == oNode.cLetter
                    && Array.IndexOf(aMinorWords, aWords[i].ToLowerInvariant()) < 0) iAt = i;
            for (int i = 0; i < aWords.Length && iAt < 0; i++)
                if (aWords[i].Length > 0 && char.ToUpperInvariant(aWords[i][0]) == oNode.cLetter) iAt = i;
            if (iAt >= 0) aWords[iAt] = "&" + aWords[iAt];
            sName = string.Join(" ", aWords);
        }
        if (oNode.oEntry != null && oNode.oEntry.bDialog) sName += "...";
        return sName;
    }

    // contextLines: the layout as text, one line a command, for logs and tests: "&Initial Change" or "&File > &Print".
    public static List<string> contextLines(List<ContextNode> lTop) {
        List<string> lsLines = new List<string>();
        foreach (ContextNode o in lTop) {
            if (o.lChildren == null) { lsLines.Add(contextCaption(o)); continue; }
            foreach (ContextNode oChild in o.lChildren) lsLines.Add(contextCaption(o) + " > " + contextCaption(oChild));
        }
        return lsLines;
    }

    // showContextMenu: shows the Context Menu at oAt (the control with the focus, else the window), with the first
    // line selected. The chosen command runs after the menu closes. Says "0 commands" when every command has a key.
    public static void showContextMenu(Control oAt, List<AlternateEntry> lEntries, Dictionary<string, char> dPinned) {
        showContextMenu(oAt, lEntries, dPinned, null);
    }

    // aRun: how the app runs a chosen command (FileDir's clickOrDescribe, which the Key Describer answers); null runs
    // it as runAlternateEntry does.
    public static void showContextMenu(Control oAt, List<AlternateEntry> lEntries, Dictionary<string, char> dPinned, Action<AlternateEntry> aRun) {
        if (oAt == null) return;
        List<ContextNode> lTop = contextLayout(lEntries, dPinned);
        if (lTop.Count == 0) { Say.sayForced("0 commands"); return; }
        try { Log.info("Context Menu: " + string.Join("; ", contextLines(lTop).ToArray())); } catch { }
        ContextMenuStrip cms = new ContextMenuStrip();
        cms.AccessibleName = "Context Menu";
        foreach (ContextNode oNode in lTop) cms.Items.Add(contextItem(oNode, oAt, aRun));
        // Disposed once closed, after the click has been handled, whichever of the two Windows Forms raises first.
        cms.Closed += delegate(object oSender, ToolStripDropDownClosedEventArgs evArgs) {
            MenuSpeech.cancel();
            oAt.BeginInvoke((MethodInvoker) delegate { try { cms.Dispose(); } catch { } });
        };
        Point ptAt = new Point(Math.Min(16, Math.Max(0, oAt.Width / 2)), Math.Min(16, Math.Max(0, oAt.Height / 2)));
        // Shift+F1 on an item says its full description (kit 1.451.0), as in the menu bar.
        MenuSpeech.watchHelp(cms);
        cms.Show(oAt, ptAt);
        if (cms.Items.Count > 0) cms.Items[0].Select();
    }

    // describeByCommand: a menu item's summary and description from its KeyMap command, found by the item or, for an
    // item the Context Menu made, by its name. "" when no command is known, so MenuSpeech falls back to the item's own
    // description.
    public static string describeByCommand(ToolStripItem oItem) {
        if (oItem == null) return "";
        foreach (KeyMap.Command oCommand in KeyMap.dCommands.Values)
            if (object.ReferenceEquals(oCommand.oItem, oItem)) return MenuSpeech.joinSentences(oCommand.sSummary, oCommand.sDescription);
        string sName = (oItem.Text ?? "").Replace("&&", "\u0001").Replace("&", "").Replace("\u0001", "&").Trim();
        if (sName.EndsWith("...")) sName = sName.Substring(0, sName.Length - 3).TrimEnd();
        KeyMap.Command oNamed = KeyMap.commandById(KeyMap.toId(sName));
        return oNamed == null ? "" : MenuSpeech.joinSentences(oNamed.sSummary, oNamed.sDescription);
    }

    private static ToolStripMenuItem contextItem(ContextNode oNode, Control oAt, Action<AlternateEntry> aRun) {
        if (oNode.lChildren != null) {
            ToolStripMenuItem miGroup = new ToolStripMenuItem(contextCaption(oNode));
            foreach (ContextNode oChild in oNode.lChildren) miGroup.DropDownItems.Add(contextItem(oChild, oAt, aRun));
            return miGroup;
        }
        LbcMenuItem mi = new LbcMenuItem(contextCaption(oNode));
        AlternateEntry oEntry = oNode.oEntry;
        string sSummary = oEntry.sSummary ?? "";
        mi.AccessibleDescription = sSummary;
        mi.ToolTipText = sSummary;
        // Dimmed but choosable, so choosing it says why it cannot run now (runAlternateEntry), rather than nothing.
        if (!oEntry.bAvailable) mi.ForeColor = SystemColors.GrayText;
        MenuSpeech.watchItem(mi, delegate { MenuSpeech.focused(sSummary); });
        // Run after the menu is gone (a posted call runs once this click and the menu's closing are done), so the
        // command acts on the window and the item the person was on.
        mi.Click += delegate(object oSender, EventArgs evArgs) {
            MenuSpeech.cancel();
            oAt.BeginInvoke((MethodInvoker) delegate {
                if (aRun != null) aRun(oEntry);
                else runAlternateEntry(oEntry);
            });
        };
        return mi;
    }

    // ------- the Say family -------

    // sayClipboard: Alt+Apostrophe. Copied files are counted and named, one
    // utterance each; text is spoken as it is.
    public static bool sayClipboard() {
        List<string> lsFiles = new List<string>();
        string sText = "";
        try {
            if (Clipboard.ContainsFileDropList()) {
                foreach (string sPath in Clipboard.GetFileDropList()) lsFiles.Add(sPath);
            }
            else if (Clipboard.ContainsText()) {
                sText = Clipboard.GetText();
            }
        }
        catch (Exception oError) {
            Log.exception(oError);
        }
        if (lsFiles.Count > 0) {
            List<string> lsParts = new List<string>();
            lsParts.Add(lsFiles.Count == 1 ? "1 file on the clipboard" : lsFiles.Count.ToString() + " files on the clipboard");
            lsParts.AddRange(lsFiles);
            return KeyMap.answer("Clipboard", lsParts.ToArray());
        }
        if (sText.Length == 0) return KeyMap.answer("Clipboard", sNoText);
        return KeyMap.answer("Clipboard", sText);
    }

    // sayPercent: Shift+5, the key with the percent sign (kit 1.344.0, 30 November 2026, Jamal: Shift+5 "should
    // succinctly say something like 12% of 74 rows").
    // THE NUMBER, THEN THE PERCENT (kit 1.356.0, 1 December 2026, Jamal: "<item number> of <count>", "<percent number
    // rounded to an integer>%"). Two utterances, "9 of 74", then "12%", with no say-word before them: the first words
    // already say what kind of answer this is, and a word before "12%" would have a reader say "percent" twice. The
    // app's noun is said only for an empty list, "0 records", since the count alone says nothing there. A quick second
    // press spells the precise form, the percent to one decimal place, "9 of 74, 12.2%", as every Say key's second
    // press is more precise (KeyMap.answerUnworded). Say Position (Alt+Delete) calls this too, so the suite says one
    // position one way; see sayPosition below. iAt is the current item's number from 1, or 0 for none; sSingular and
    // sPlural are the app's word for an item.
    public static bool sayPercent(int iAt, long iCount, string sSingular, string sPlural) {
        if (iCount <= 0) return KeyMap.answerUnworded("Percent", null, "0 " + sPlural);
        if (iAt < 0) iAt = 0;
        if (iAt > iCount) iAt = (int)iCount;
        double nPercent = 100.0 * iAt / iCount;
        long iPercent = (long)Math.Round(nPercent, MidpointRounding.AwayFromZero);
        string sPrecise = iAt + " of " + iCount + ", " + Math.Round(nPercent, 1, MidpointRounding.AwayFromZero).ToString("0.#", System.Globalization.CultureInfo.InvariantCulture) + "%";
        return KeyMap.answerUnworded("Percent", sPrecise, iAt + " of " + iCount, iPercent + "%");
    }

    // sayPosition: Alt+Delete in DbDo and FileDir, the suite's position key (EdSharp's says line, column and percent).
    // The same answer as Say Percent since kit 1.356.0: Jamal's pattern for Shift+5 holds both the number and the
    // percent, which is all Say Position said, so two wordings of one fact would only differ for no reason. Kept as its
    // own entry so either key can be retired later without touching the other.
    public static bool sayPosition(int iAt, long iCount, string sSingular, string sPlural) {
        return sayPercent(iAt, iCount, sSingular, sPlural);
    }

    // sayTime: Alt+SemiColon. The time, then the date, as two utterances.
    public static bool sayTime() {
        DateTime dtNow = DateTime.Now;
        return KeyMap.answer("Time", dtNow.ToShortTimeString(), dtNow.ToLongDateString());
    }

    // ------- the clipboard family -------

    // clearClipboard: Alt+Shift+Apostrophe.
    public static bool clearClipboard() {
        try {
            Clipboard.Clear();
            Say.sayForced("Clipboard cleared");
        }
        catch (Exception oError) {
            Log.exception(oError);
            Say.sayForced("The clipboard could not be cleared. The log has why.");
        }
        return true;
    }

    // saveClipboard: Control+Apostrophe. A name is proposed in the results
    // folder; a name already taken is never replaced, and the question comes
    // again.
    public static bool saveClipboard(IWin32Window oOwner) {
        string sText = ClipFile.clipboardText();
        if (sText.Length == 0) { Say.sayForced(sNoText); return true; }
        string sFolder = Paths.results();
        string sName = System.IO.Path.GetFileName(ClipFile.proposedPath(sFolder));
        while (true) {
            using (LbcDialog dlg = new LbcDialog("Save Clipboard", oOwner)) {
                TextBox tb = dlg.addInputBox("&File name:", sName, "The new file, in the results folder. A file already there is never replaced.");
                if (!dlg.runOkCancel()) return true;
                sName = tb.Text.Trim();
            }
            if (sName == "" || sName.IndexOfAny(System.IO.Path.GetInvalidFileNameChars()) >= 0) {
                Say.sayForced("A file name cannot be empty or hold any of these: \\ / : * ? quote < > |");
                continue;
            }
            if (System.IO.Path.GetExtension(sName) == "") sName += ".txt";
            string sPath = System.IO.Path.Combine(sFolder, sName);
            if (System.IO.File.Exists(sPath)) {
                Say.sayForced(sName + " already exists. Choose another name.");
                continue;
            }
            string sError;
            if (ClipFile.writeNew(sPath, sText, out sError)) {
                Log.info("Saved the clipboard to " + sPath);
                Say.sayForced("Saved " + sName + " in the results folder");
            }
            else {
                Say.sayForced(sName + " could not be saved: " + sError);
            }
            return true;
        }
    }

    // appendClipboard: Control+Shift+Apostrophe. Pick a text file; the text
    // goes at its end, by the suite's append rules.
    public static bool appendClipboard(IWin32Window oOwner) {
        string sText = ClipFile.clipboardText();
        if (sText.Length == 0) { Say.sayForced(sNoText); return true; }
        string sPath = "";
        using (OpenFileDialog dlg = new OpenFileDialog()) {
            dlg.Title = "Append Clipboard";
            dlg.InitialDirectory = Paths.results();
            dlg.Filter = "Text files (*.txt, *.md, *.inix, *.csv)|*.txt;*.md;*.inix;*.csv|All files (*.*)|*.*";
            dlg.CheckFileExists = true;
            if (dlg.ShowDialog(oOwner) != DialogResult.OK) return true;
            sPath = dlg.FileName;
        }
        bool bAddedBreak;
        string sError;
        string sName = System.IO.Path.GetFileName(sPath);
        if (ClipFile.append(sPath, sText, out bAddedBreak, out sError)) {
            Log.info("Appended the clipboard to " + sPath + (bAddedBreak ? ", after a line break" : ""));
            Say.sayForced("Appended to " + sName + (bAddedBreak ? ", starting a new line" : ""));
        }
        else {
            Say.sayForced("Nothing was added to " + sName + ", because " + sError + ". Save Clipboard makes a new file instead.");
        }
        return true;
    }

    // ------- the log -------

    // copyLog: Control+F12. The log on the clipboard as a FILE, so Control+V
    // in an email attaches it, and as its PATH in text, so a program that
    // reads only text gets the path. One DataObject carries both.
    public static bool copyLog() {
        return copyLog(Log.path);
    }

    // copyLog(sLogPath): for an app that keeps its own log file.
    // ---- one Homer app handing a file to another (kit 1.79.0) ----

    // homerProgram: another Homer app's program -- its Program Files folder, under exec as the
    // Homer layout puts it or at the top as EdSharp's does, then Windows' registered App Paths.
    // "" when it is not installed.
    public static string homerProgram(string sApp) { return Paths.homerProgram(sApp); }

    // openInHomerApp: start another Homer app on a path. Each is a single instance, so when it is
    // already running, Windows hands it the path and it opens it there. When the app is not
    // installed, a message says so and where to get it.
    public static bool openInHomerApp(IWin32Window owner, string sApp, string sPath) {
        string sExe = homerProgram(sApp);
        if (sExe.Length == 0) {
            Log.info("Open in " + sApp + ": not installed");
            LbcMessage.show(owner, sApp + " is not installed on this computer. The HomerDev dialog lists every Homer project and can install it.",
                sApp, MessageBoxButtons.OK, MessageBoxIcon.Information);
            return false;
        }
        try {
            System.Diagnostics.ProcessStartInfo oStart = new System.Diagnostics.ProcessStartInfo(sExe, "\"" + sPath + "\"");
            oStart.UseShellExecute = false;
            oStart.WorkingDirectory = System.IO.Path.GetDirectoryName(sExe);
            System.Diagnostics.Process.Start(oStart);
            Log.info("Open in " + sApp + ": " + sExe + " " + sPath);
            Say.say("Opening in " + sApp);
            return true;
        } catch (Exception oError) {
            Log.info("Open in " + sApp + " failed: " + oError.Message);
            LbcMessage.show(owner, sApp + " could not be started: " + oError.Message, sApp, MessageBoxButtons.OK, MessageBoxIcon.Information);
            return false;
        }
    }

    // ---- carrying on in another Homer app (kit 1.293.0, 25 November 2026) ----
    //
    // JAMAL'S QUESTION: which commands "warrant a subdialog with a choice that includes transfer of the file format or
    // data situation ... to another app of the Homer Suite, e.g., EdSharp to edit a .md file; FileDir to navigate a
    // folder; or DbDo to manage a dataset." The answer was a few: where a command makes or reaches a file outside its own
    // app's domain and would otherwise hand it to Windows or Notepad -- DbDo's Export Data and Open Cell Value, and
    // EdSharp opening a database or workbook. They all ask the same question here, so it reads alike in every app.
    //
    // WHAT FITS WHAT. A folder is FileDir's. A database, workbook or data table is DbDo's. Text a person reads or edits
    // -- Markdown, plain text, settings, code, a web page's source -- is EdSharp's. CSV and TSV are both DbDo's and
    // EdSharp's: rows to manage, or text to edit. Only apps installed on this computer are offered, and never the app
    // asking, so a person without the suite is never asked at all.

    private static readonly string[] asDataExtensions = { ".accdb", ".csv", ".db", ".db3", ".dbf", ".mdb", ".sqlite", ".sqlite3", ".tsv", ".xls", ".xlsm", ".xlsx" };
    private static readonly string[] asTextExtensions = { ".bat", ".cmd", ".cs", ".css", ".csv", ".htm", ".html", ".inix", ".ini", ".js", ".json",
        ".log", ".markdown", ".md", ".ps1", ".py", ".sql", ".tsv", ".txt", ".xml", ".yaml", ".yml" };

    // homerAppsFor: the Homer apps that suit a path, best first, without sThisApp and without those not installed.
    public static List<string> homerAppsFor(string sPath, string sThisApp) {
        List<string> lsApps = new List<string>();
        if (string.IsNullOrEmpty(sPath)) return lsApps;
        string sExt = "";
        try { sExt = System.IO.Path.GetExtension(sPath).ToLowerInvariant(); } catch (Exception) { }
        if (System.IO.Directory.Exists(sPath)) lsApps.Add("FileDir");
        else {
            bool bData = Array.IndexOf(asDataExtensions, sExt) >= 0, bText = Array.IndexOf(asTextExtensions, sExt) >= 0;
            if (bData) lsApps.Add("DbDo");
            if (bText) lsApps.Add("EdSharp");
        }
        lsApps.RemoveAll(sApp => string.Equals(sApp, sThisApp, StringComparison.OrdinalIgnoreCase) || homerProgram(sApp).Length == 0);
        return lsApps;
    }

    // offerHomerApps: one question -- where to carry on with a file or folder -- with the Homer apps that suit it, the
    // caller's own answers (asOwn, such as "&Windows default app" or "&Text here"), and Show in FileDir for a file when
    // FileDir is installed and the caller is not FileDir. sDefault names the answer Enter takes; empty means the first
    // Homer app. A Homer app chosen is started on the path here. Returns:
    //   null      when no Homer app suits the path or is installed, so nothing was asked: the caller does what it did
    //             before, and a person without the suite sees no change;
    //   ""        for Cancel;
    //   "homer"   when a Homer app was started;
    //   one of asOwn, as the caller wrote it, for the caller to carry out.
    // Each button's verb says what happens: "Open in DbDo", "Edit in EdSharp", "Show in FileDir" (a file, selected in its
    // folder) or "Open in FileDir" (a folder). Their trigger letters are the apps' own first letters, D, E and F, which
    // are the first letters of words in the captions, as the house rule asks.
    public static string offerHomerApps(IWin32Window owner, string sTitle, string sLead, string sPath, string sThisApp, string[] asOwn, string sDefault) {
        List<string> lsApps = homerAppsFor(sPath, sThisApp);
        bool bFolder = System.IO.Directory.Exists(sPath);
        bool bShowInFileDir = !bFolder && !string.Equals(sThisApp, "FileDir", StringComparison.OrdinalIgnoreCase) && homerProgram("FileDir").Length > 0;
        if (lsApps.Count == 0) { Log.info(sTitle + ": no other Homer app suits " + sPath + ", so nothing was asked"); return null; }
        Dictionary<string, string> dAppByButton = new Dictionary<string, string>();
        List<string> lsButtons = new List<string>();
        foreach (string sApp in lsApps) {
            string sButton = sApp == "FileDir" ? "Open in &FileDir" : (sApp == "EdSharp" ? "Edit in &EdSharp" : "Open in &" + sApp);
            lsButtons.Add(sButton);
            dAppByButton[sButton] = sApp;
        }
        if (asOwn != null) lsButtons.AddRange(asOwn);
        if (bShowInFileDir) { lsButtons.Add("Show in &FileDir"); dAppByButton["Show in &FileDir"] = "FileDir"; }
        int iDefault = 0;
        if (!string.IsNullOrEmpty(sDefault)) { int iAt = lsButtons.IndexOf(sDefault); if (iAt >= 0) iDefault = iAt; }
        string sName = "";
        try { sName = System.IO.Path.GetFileName(sPath.TrimEnd('\\', '/')); } catch (Exception) { }
        string sText = (string.IsNullOrEmpty(sLead) ? "" : sLead.TrimEnd() + " ") + "Where should " + (string.IsNullOrEmpty(sName) ? "it" : sName) + " go next?";
        Log.info(sTitle + ": offering " + string.Join(", ", lsButtons.ToArray()).Replace("&", "") + " for " + sPath);
        string sPressed = LbcAsk.choose(sTitle, sText, lsButtons.ToArray(), iDefault);
        if (string.IsNullOrEmpty(sPressed) || sPressed.Replace("&", "") == "Cancel") { Log.info(sTitle + ": cancelled"); return ""; }
        string sAppChosen;
        if (dAppByButton.TryGetValue(sPressed, out sAppChosen)) {
            openInHomerApp(owner, sAppChosen, sPath);
            return "homer";
        }
        Log.info(sTitle + ": " + sPressed.Replace("&", ""));
        return sPressed;
    }

    public static bool copyLog(string sLogPath) {
        if (string.IsNullOrEmpty(sLogPath) || !System.IO.File.Exists(sLogPath)) {
            Say.sayForced("There is no log for this session");
            return true;
        }
        try {
            DataObject oData = new DataObject();
            StringCollection lsFiles = new StringCollection();
            lsFiles.Add(sLogPath);
            oData.SetFileDropList(lsFiles);
            oData.SetText(sLogPath);
            Clipboard.SetDataObject(oData, true);
            Log.info("Copied the log to the clipboard: " + sLogPath);
            Say.sayForced("Log copied as a file, ready to paste as an attachment");
        }
        catch (Exception oError) {
            Log.exception(oError);
            Say.sayForced("The log could not be copied. Its path is " + sLogPath);
        }
        return true;
    }

    // ------- the Help openers -------

    // helpPath: a document from the shipped help folder, else from the top of
    // the program folder, else "" when it is in neither.
    public static string helpPath(string sFileName) {
        string sPath = System.IO.Path.Combine(Paths.shippedHelp(), sFileName);
        if (System.IO.File.Exists(sPath)) return sPath;
        sPath = System.IO.Path.Combine(Paths.installedFolder, sFileName);
        if (System.IO.File.Exists(sPath)) return sPath;
        return "";
    }

    public static bool openHelp(string sFileName) {
        string sPath = helpPath(sFileName);
        if (sPath == "") {
            Say.sayForced(sFileName + " was not found beside the program");
            return true;
        }
        return openPath(sPath);
    }

    // openDocumentation: F1, the app's own guide, <App>.htm.
    public static bool openDocumentation(string sAppName) {
        return openHelp(sAppName + ".htm");
    }

    // whereAmI: an app's main-window Where Am I (kit 1.171.0). Pressed once, the parts are spoken as separate
    // utterances; pressed twice, they are shown in a window followed by every command and key.
    public static bool whereAmI(IWin32Window owner, string[] aParts)
    {
        int iCount = LbcHints.pressCount("Control+Slash");
        if (iCount >= 2)
        {
            List<string> lsLines = new List<string>();
            foreach (string sPart in aParts) if (!string.IsNullOrEmpty(sPart)) lsLines.Add(sPart);
            lsLines.Add("");
            lsLines.Add("Commands and keys:");
            lsLines.Add(KeyMap.hotkeySummary());
            HelpDialog.show(owner, "Where Am I", string.Join("\r\n", lsLines.ToArray()));
        }
        else Say.sayForcedParts(aParts);
        return true;
    }

    // openHistory: Control+Shift+F1, History of Changes (kit 1.167.0; it was Shift+F1).
    public static bool openHistory() {
        return openHelp("History.htm");
    }

    // openReadMe: Alt+Shift+F1, the quick start.
    public static bool openReadMe() {
        return openHelp("ReadMe.htm");
    }

    // openHotkeys: the document of every command and key, from the Help menu.
    // When it is not installed, the Hotkey Summary window is shown instead.
    public static bool openHotkeys(IWin32Window oOwner) {
        string sPath = helpPath("Hotkeys.htm");
        if (sPath != "") return openPath(sPath);
        HelpDialog.show(oOwner, "Hotkey Summary", KeyMap.hotkeySummary());
        return true;
    }

    public static bool openPath(string sPath) {
        try { System.Diagnostics.Process.Start(sPath); }
        catch (Exception oError) { Log.exception(oError); Say.sayForced("That could not be opened. The log has why."); }
        return true;
    }
}

// ------- the frame -------

// ------- WindowHistory: back and forward through the windows visited -------
//
// ALT+LEFTARROW AND ALT+RIGHTARROW, IN EVERY HOMER MDI APP (kit 1.411.0, 6 December 2026, Jamal: "the bindings of
// Alt+RightArrow and Alt+LeftArrow should travel through the history of open windows in all Homer MDI apps. Right now,
// that is not working properly in FileDir. For example, if I pick a quick folder and then want to return to the folder
// previously, Alt+LeftArrow does not get me there."). As in a browser: each window that comes to the front is a visit,
// Back goes to the one before, Forward undoes a Back, and a new visit after a Back drops what was ahead.
//
// A VISIT IS A WINDOW THAT STAYS. FileDir's Go to Quick Folder closes the current window and opens Quick; in between,
// Windows brings another open window to the front for an instant, and that instant was recorded as a visit, so Back
// from Quick went to the window that had flashed past, not to the folder Jamal had left. Now a window is recorded only
// once it has been in front for a third of a second, or when Back or Forward is asked for first, so a window passed
// through on the way somewhere else never enters the history.
//
// A visit is a key the app chooses -- FileDir's is the folder's path, DbDo's the window's own number -- and the app
// says, when asked, whether a key can still be reached and how to reach it: FileDir reopens a closed folder, while an
// app whose windows cannot be reopened steps over a closed one. The frame's own windows use attachFrame, which does
// both for windows that are open.
public static class WindowHistory {
    public const int iSettleMs = 330;
    public const int iLimit = 200;
    public static List<string> lsVisits = new List<string>();
    public static int iAt = -1;
    public static bool bReplaying = false;
    static string sPending = null;
    static Timer oSettle = null;

    // visit: this key came to the front. Recorded once it has stayed there, unless a Back or Forward brought it.
    public static void visit(string sKey) {
        if (bReplaying || string.IsNullOrEmpty(sKey)) return;
        sPending = sKey;
        try {
            if (oSettle == null) {
                oSettle = new Timer();
                oSettle.Interval = iSettleMs;
                oSettle.Tick += delegate(object oSender, EventArgs evArgs) { oSettle.Stop(); flush(); };
            }
            oSettle.Stop();
            oSettle.Start();
        }
        catch { flush(); }
    }

    // flush: record the waiting visit now.
    public static void flush() {
        string sKey = sPending;
        sPending = null;
        if (oSettle != null) try { oSettle.Stop(); } catch { }
        if (string.IsNullOrEmpty(sKey)) return;
        record(sKey);
    }

    // record: add a visit at once, as a browser does: arriving where you are is no visit, and what was ahead goes.
    public static void record(string sKey) {
        if (bReplaying || string.IsNullOrEmpty(sKey)) return;
        if (iAt >= 0 && iAt < lsVisits.Count && string.Equals(lsVisits[iAt], sKey, StringComparison.OrdinalIgnoreCase)) return;
        if (iAt >= 0 && iAt < lsVisits.Count - 1) lsVisits.RemoveRange(iAt + 1, lsVisits.Count - iAt - 1);
        lsVisits.Add(sKey);
        while (lsVisits.Count > iLimit) lsVisits.RemoveAt(0);
        iAt = lsVisits.Count - 1;
    }

    // forget: a key that can never be reached again leaves the history, the pointer kept on the same visit.
    public static void forget(string sKey) {
        for (int i = lsVisits.Count - 1; i >= 0; i--) {
            if (!string.Equals(lsVisits[i], sKey, StringComparison.OrdinalIgnoreCase)) continue;
            lsVisits.RemoveAt(i);
            if (i <= iAt) iAt--;
        }
        // Two visits made neighbors by the removal are one.
        for (int i = lsVisits.Count - 1; i > 0; i--) {
            if (!string.Equals(lsVisits[i], lsVisits[i - 1], StringComparison.OrdinalIgnoreCase)) continue;
            lsVisits.RemoveAt(i);
            if (i <= iAt) iAt--;
        }
        if (iAt >= lsVisits.Count) iAt = lsVisits.Count - 1;
        if (iAt < 0 && lsVisits.Count > 0) iAt = 0;
    }

    // go: one step back (-1) or forward (1). fnReachable says whether a key can still be reached; fnGo goes there and
    // says what it arrived at. A key that cannot be reached is stepped over. sThing names what is visited ("window",
    // "folder"), for "No window back." Returns true when it went somewhere.
    public static bool go(int iStep, Func<string, bool> fnReachable, Func<string, bool> fnGo, string sThing) {
        flush();
        string sWay = iStep < 0 ? "back" : "forward";
        int iWant = iAt + iStep;
        while (iWant >= 0 && iWant < lsVisits.Count && !safeTest(fnReachable, lsVisits[iWant])) iWant += iStep;
        if (iWant < 0 || iWant >= lsVisits.Count) {
            Say.sayForced("No " + sThing + " " + sWay + ".");
            return false;
        }
        iAt = iWant;
        bReplaying = true;
        try { return fnGo(lsVisits[iWant]); }
        catch (Exception ex) { try { Log.warn("WindowHistory.go: " + ex.Message); } catch { } return false; }
        finally { bReplaying = false; }
    }

    static bool safeTest(Func<string, bool> fn, string sKey) {
        try { return fn == null || fn(sKey); } catch { return false; }
    }

    // ---- the windows of a frame, for an app whose history is its open windows ----

    static int iNextWindow = 0;
    static Dictionary<Form, string> dWindowKeys = new Dictionary<Form, string>();

    // keyOf: a window's key, its own number for this session, given the first time it is asked for.
    public static string keyOf(Form frm) {
        if (frm == null) return "";
        string sKey;
        if (!dWindowKeys.TryGetValue(frm, out sKey)) {
            iNextWindow++;
            sKey = "window " + iNextWindow;
            dWindowKeys[frm] = sKey;
            Form frmKept = frm;
            frm.FormClosed += delegate(object oSender, FormClosedEventArgs evArgs) { dWindowKeys.Remove(frmKept); };
        }
        return sKey;
    }

    public static Form windowOf(Form frmFrame, string sKey) {
        if (frmFrame == null) return null;
        foreach (Form frm in frmFrame.MdiChildren) {
            string sHave;
            if (frm != null && !frm.IsDisposed && dWindowKeys.TryGetValue(frm, out sHave) && sHave == sKey) return frm;
        }
        return null;
    }

    // attachFrame: every child that comes to the front of frmFrame is a visit.
    public static void attachFrame(Form frmFrame) {
        if (frmFrame == null) return;
        frmFrame.MdiChildActivate += delegate(object oSender, EventArgs evArgs) {
            Form frm = frmFrame.ActiveMdiChild;
            if (frm != null && !frm.IsDisposed) visit(keyOf(frm));
        };
    }

    // goWindow: back or forward among frmFrame's windows that are still open.
    public static bool goWindow(Form frmFrame, int iStep) {
        return go(iStep,
            delegate(string sKey) { return windowOf(frmFrame, sKey) != null; },
            delegate(string sKey) {
                Form frm = windowOf(frmFrame, sKey);
                if (frm == null) return false;
                frm.Activate();
                return true;
            },
            "window");
    }
}

public class MdiFrame : LbcForm {
    private Dictionary<string, ToolStripMenuItem> dMenus =
        new Dictionary<string, ToolStripMenuItem>(StringComparer.OrdinalIgnoreCase);
    private Dictionary<string, string> dSettable =
        new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
    private Dictionary<string, string> dSettableSummary =
        new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
    private Dictionary<ToolStripMenuItem, List<char>> dMenuLetters = new Dictionary<ToolStripMenuItem, List<char>>();
    private MenuStrip menuBar;
    private ToolStripMenuItem menuNow;
    private string sAppName = "";

    // bCloseWithLastWindow: when the last window closes there is no work left
    // and no menu worth having, so by default the frame closes too.
    public bool bCloseWithLastWindow = true;

    public MdiFrame(string sAppNameGiven) {
        sAppName = (sAppNameGiven == null ? "" : sAppNameGiven).Trim();
        if (sAppName == "") sAppName = "Homer";
        this.Text = sAppName;
        this.IsMdiContainer = true;
        this.StartPosition = FormStartPosition.CenterScreen;
        this.WindowState = FormWindowState.Maximized;

        menuBar = new MenuStrip();
        // NAMED FOR THE PROGRAM (10 November 2026): Axe.Windows found the menu bar with no name; nothing else names a menu bar for the reader, so it takes the program's name, read as "<program> menu bar".
        menuBar.AccessibleName = Application.ProductName;
        menuBar.Dock = DockStyle.Top;
        this.MainMenuStrip = menuBar;
        this.Controls.Add(menuBar);
        // SHIFT+F1 ON A MENU ITEM (kit 1.451.0, 11 December 2026): the full description of the item with focus, through
        // the menu's own KeyDown (MenuSpeech.watchHelp). A frame built on MdiFrame describes an item by its KeyMap
        // command, summary then description, unless the app has given words of its own.
        if (MenuSpeech.fDescribeItem == null) MenuSpeech.fDescribeItem = SuiteCommands.describeByCommand;
        MenuSpeech.watchHelp(menuBar);

        Say.attach(this);
        // Command echo by the suite's rule, KeyMap.shouldEcho (kit 1.74.0).
        KeyMap.bEchoCommands = true;

        // A settings file that cannot be read is reported in the log, once,
        // instead of being taken silently as empty (kit 1.73.4).
        if (InixCodec.onProblem == null) InixCodec.onProblem = delegate(string sProblem) { Log.warn(sProblem); };

        this.MdiChildActivate += delegate(object oSender, EventArgs evArgs) {
            if (bCloseWithLastWindow && this.MdiChildren.Length == 0 && this.Visible) this.Close();
        };
        WindowHistory.attachFrame(this);
    }

    public string appName { get { return sAppName; } }

    // ProcessCmdKey: every key through the one router, first.
    protected override bool ProcessCmdKey(ref Message msg, Keys keyData) {
        if (KeyMap.route(this, ref msg, keyData)) return true;
        return base.ProcessCmdKey(ref msg, keyData);
    }

    // ------- building the menus -------

    // addMenu: start a top-level menu, named with its ampersand.
    public ToolStripMenuItem addMenu(string sTitle) {
        string sPlain = sTitle.Replace("&", "");
        ToolStripMenuItem menu;
        if (dMenus.TryGetValue(sPlain, out menu)) { menuNow = menu; return menu; }
        menuNow = new ToolStripMenuItem(sTitle);
        menuBar.Items.Add(menuNow);
        dMenus[sPlain] = menuNow;
        return menuNow;
    }

    // addCommand: one command on the current menu. The caption carries the
    // ampersand; sKeys is in Homer spelling ("Control+Shift+A", "Shift+R or
    // F2", "" for none); fRun does the work. Set the returned command's
    // fUnavailable, fChecked or sRepeat to say more.
    public KeyMap.Command addCommand(string sCaption, string sKeys, string sSummary, Func<bool> fRun) {
        return addCommand(sCaption, sKeys, KeyMap.sAnywhere, sSummary, fRun);
    }

    public KeyMap.Command addCommand(string sCaption, string sKeys, string sContext, string sSummary, Func<bool> fRun) {
        KeyMap.Command oCommand = KeyMap.addCommand(sCaption, sKeys, sContext, sSummary, fRun);
        if (oCommand == null) return null;
        LbcMenuItem item = new LbcMenuItem(uniqueTrigger(sCaption));
        item.ToolTipText = sSummary;
        if (oCommand.lsKeys.Count > 0) item.ShortcutKeyDisplayString = oCommand.keysText();
        // A menu choice is always a first press, whatever keys came before it.
        item.Click += delegate(object oSender, EventArgs evArgs) { KeyMap.iPressCount = 1; KeyMap.runCommand(oCommand); };
        oCommand.oItem = item;
        oCommand.sMenu = menuNow == null ? "" : menuNow.Text.Replace("&", "");
        if (menuNow != null) {
            menuNow.DropDownItems.Add(item);
            // The state of a mode is shown, and a refusal is announced when
            // the command is chosen, never only greyed out.
            menuNow.DropDownOpening += delegate(object oSender, EventArgs evArgs) {
                if (oCommand.fChecked != null) {
                    try { item.Checked = oCommand.fChecked(); } catch (Exception) { }
                }
            };
        }
        return oCommand;
    }

    // uniqueTrigger: ONE TRIGGER LETTER PER MENU. The first item in a menu to
    // claim a letter keeps it; a later item that would repeat it loses its
    // ampersand rather than take a letter from the middle of a word, so an
    // app's own items and the frame's can never fight over a letter.
    private string uniqueTrigger(string sCaption) {
        if (menuNow == null || sCaption == null) return sCaption;
        int iAmp = sCaption.IndexOf('&');
        if (iAmp < 0 || iAmp + 1 >= sCaption.Length) return sCaption;
        char chLetter = char.ToUpperInvariant(sCaption[iAmp + 1]);
        List<char> lsUsed;
        if (!dMenuLetters.TryGetValue(menuNow, out lsUsed)) {
            lsUsed = new List<char>();
            dMenuLetters[menuNow] = lsUsed;
        }
        if (lsUsed.Contains(chLetter)) {
            Log.info("Menu " + menuNow.Text.Replace("&", "") + ": " + KeyMap.plainName(sCaption) + " has no trigger letter, because " + chLetter.ToString() + " is taken");
            return sCaption.Remove(iAmp, 1);
        }
        lsUsed.Add(chLetter);
        return sCaption;
    }

    // addItem: the earlier form, kept so older apps compile. The command name
    // goes to onCommand.
    public ToolStripMenuItem addItem(string sCommand, Keys keyData, string sSummary) {
        string sPlain = KeyMap.plainName(sCommand);
        KeyMap.Command oCommand = addCommand(sCommand,
            keyData == Keys.None ? "" : KeyMap.friendlyKey(keyData), sSummary,
            delegate() { return runCommand(sPlain); });
        return oCommand == null ? null : oCommand.oItem;
    }

    public bool addSeparator() {
        if (menuNow != null) menuNow.DropDownItems.Add(new ToolStripSeparator());
        return true;
    }

    // finishMenus: add the frame's own commands, after the app's. Call once.
    public bool finishMenus() {
        addMenu("&Edit");
        addCommand("&Save Clipboard...", "Control+Apostrophe", "Save the clipboard's text in a new file.", saveClipboard);
        addCommand("&Append Clipboard...", "Control+Shift+Apostrophe", "Add the clipboard's text to the end of a text file.", appendClipboard);
        addCommand("&Clear Clipboard", "Alt+Shift+Apostrophe", "Empty the clipboard.", clearClipboard).bNoEcho = true;

        addMenu("&Query");
        addCommand("Say &Clipboard", "Alt+Apostrophe", "Say the text on the clipboard.", sayClipboard).sRepeat = "review";
        // Say Time is not a suite command (17 November 2026): JAWS+F12 and NVDA+F12 say the time in every program.

        addMenu("&Misc");
        addCommand("&Edit Settings...", "Alt+Shift+E", "Change a setting and have it take effect now.", changeSetting);
        addCommand("&Invoke Script...", "Control+Shift+I", "Pick a script from the scripts folder and run it.", runScript);

        // NO WINDOW MENU (kit 1.269.0, 21 November 2026, Jamal's ruling): the window commands go on the File menu, before
        // Exit, as in DbDo, EdSharp and FileDir, so Alt+W is free for an app's own command, such as DbDo's Read Wide.
        // Their keys are function keys and Tab, so they take no trigger letter.
        addMenu("&File");
        addSeparator();
        addCommand("Current Windows...", "F4", "Pick an open window from a list.", delegate() { return MdiWindows.pick(this); });
        addCommand("Say Windows Open", "Shift+F4", "Say how many windows are open, and their titles.", delegate() { return MdiWindows.sayOpen(this); }).sRepeat = "review";
        addCommand("Next Window", "Control+Tab", "Go to the next window.", delegate() { return MdiWindows.step(this, 1); });
        addCommand("Previous Window", "Control+Shift+Tab", "Go to the previous window.", delegate() { return MdiWindows.step(this, -1); });
        // Back and forward through the windows visited (kit 1.411.0), as in a browser.
        addCommand("Go Back", "Alt+LeftArrow", "Go back to the window visited before this one.", delegate() { return WindowHistory.goWindow(this, -1); }).bNoEcho = true;
        addCommand("Go Forward", "Alt+RightArrow", "Go forward to the window left by Go Back.", delegate() { return WindowHistory.goWindow(this, 1); }).bNoEcho = true;
        addCommand("Close Window", "Control+F4", "Close this window.", delegate() { return MdiWindows.closeCurrent(this); });
        addCommand("Close All but Current Window", "Control+Shift+F4", "Close every window but this one.", delegate() { return MdiWindows.closeOthers(this); });
        moveExitLast(menuNow);

        addMenu("&Help");
        addCommand("&Documentation", "F1", "Open the guide.", delegate() { return openHelp(sAppName + ".htm"); }).bNoEcho = true;
        // THE HELP KEYS OF EVERY HOMER WINDOW (kit 1.167.0, 7 November 2026): Shift+F1 says what the focused control
        // does and Alt+Shift+Slash says where you are, in a main window as in every Lbc dialog. History of Changes
        // moves from Shift+F1 to Control+Shift+F1, which the Hotkeys document gives up: Alt+Shift+H already lists every
        // command and key, live, so the document stays in this menu without a key of its own.
        addCommand("What &This Does", "Shift+F1", "Say what the focused control does.", delegate() {
            Say.sayForced(LbcHints.sentenceForFocused(this));
            return true;
        }).bNoEcho = true;
        // CONTROL+SLASH, WHERE AM I (kit 1.171.0): everything at once, then on a second press a window with the same
        // summary followed by every command and key -- what Hotkey Summary showed, which now has no key of its own.
        addCommand("&Where Am I", "Control+Slash", "Say where you are, what has focus and the keys.", delegate() {
            Control ctlNow = ActiveControl;
            while (ctlNow is ContainerControl && ((ContainerControl) ctlNow).ActiveControl != null) ctlNow = ((ContainerControl) ctlNow).ActiveControl;
            Control ctlFocus = ctlNow;
            return SuiteCommands.whereAmI(this, new string[] { LbcHints.allLevels(delegate(int iLevel) { return iLevel >= 3 ? "" : whereAmIHere(ctlFocus, iLevel); }) });
        }).bNoEcho = true;
        addCommand("&History of Changes", "Control+Shift+F1", "Open the list of changes, newest first.", SuiteCommands.openHistory).bNoEcho = true;
        addCommand("&About", "Alt+F1", "The name, the version, and where this copy keeps its files.", showAbout).bNoEcho = true;
        KeyMap.Command oDescriber = addCommand("&Key Describer Toggle", "Control+F1", "A key says what it would do instead of doing it.", toggleKeyDescriber);
        oDescriber.fChecked = delegate() { return KeyMap.bKeyDescriber; };
        addCommand("Hotkeys", "", "Open the document of every command and key.", showHotkeys).bNoEcho = true;
        addCommand("&ReadMe", "Alt+Shift+F1", "Open the quick start.", SuiteCommands.openReadMe).bNoEcho = true;
        addCommand("Alternate &Menu...", "Alt+F10", "Every command in one list you can search.", showAlternateMenu);
        // NO KEY OF ITS OWN (kit 1.171.0, 9 November 2026): Control+Slash pressed twice shows every command and key after
        // the Where Am I summary, and Alt+Shift+H would press a dialog's Help button, so this stays on the menu only.
        addCommand("Hotkey &Summary", "", "Every command, key and summary in a window.", showHotkeySummary).bNoEcho = true;
        addCommand("&Play Tutorials...", "", "Play the spoken tutorials in the Homer Player.", playTutorials);
        addCommand("&Elevate Version...", "F11", "Check for a newer release and offer to install it.", elevateVersion);
        addCommand("Copy &Log", "Control+F12", "Put this session's log on the clipboard as a file, ready to attach.", copyLog).bNoEcho = true;

        foreach (string sProblem in KeyMap.lsProblems) Log.warn("Key map: " + sProblem);
        foreach (string sConflict in KeyMap.lsConflicts) Log.warn("Key claimed twice: " + sConflict);
        exportIfAsked();
        return true;
    }

    // moveExitLast: the app's Exit item, when its File menu has one, moved to the end, after the window commands the
    // frame adds, where Windows programs keep it.
    private bool moveExitLast(ToolStripMenuItem menu) {
        if (menu == null) return false;
        ToolStripItem itemExit = null;
        foreach (ToolStripItem item in menu.DropDownItems) if (item.Text.Replace("&", "").StartsWith("Exit")) itemExit = item;
        if (itemExit == null) return false;
        menu.DropDownItems.Remove(itemExit);
        menu.DropDownItems.Add(itemExit);
        return true;
    }

    // bExportOnly: true when the program was started with /exportkeys. The
    // export is written as the menus are finished, and the app's Main then
    // ends without running the frame, so no window ever appears: the kit's
    // build runs the export of the sample on every build, and a window
    // flashing up would take focus from whatever the person was doing.
    public static bool bExportOnly = false;
    public static bool bExportWritten = false;

    // exportIfAsked: "<App>.exe /exportkeys <file>" writes every command and
    // key as declared. The kit's checkKeys reads the file.
    private bool exportIfAsked() {
        string[] aArgs = Environment.GetCommandLineArgs();
        for (int i = 1; i < aArgs.Length - 1; i++) {
            string sSwitch = aArgs[i].ToLowerInvariant();
            if (sSwitch != "/exportkeys" && sSwitch != "-exportkeys" && sSwitch != "--exportkeys") continue;
            bExportOnly = true;
            bExportWritten = KeyMap.exportInix(aArgs[i + 1], sAppName);
            Log.info("Exported commands to " + aArgs[i + 1] + (bExportWritten ? "" : " -- FAILED"));
            return bExportWritten;
        }
        return false;
    }

    // runOrExport: what an app's Main calls instead of Application.Run. It runs
    // the frame normally, or, after an export, returns at once: 0 when the
    // export was written, 1 when it was not.
    public static int runOrExport(MdiFrame frm) {
        if (bExportOnly) return bExportWritten ? 0 : 1;
        Application.Run(frm);
        return 0;
    }

    // ------- running a command by name (the earlier frame's way) -------

    public bool runCommand(string sCommand) {
        Log.info("Command: " + sCommand);
        if (KeyMap.bKeyDescriber) {
            KeyMap.Command c = KeyMap.commandById(KeyMap.toId(sCommand));
            if (c == null) Say.sayForced(sCommand);
            else Say.sayForcedParts(KeyMap.describeParts(c.primaryKey, c, this));
            return true;
        }
        try {
            if (onCommand(sCommand)) return true;
            KeyMap.Command c = KeyMap.commandById(KeyMap.toId(sCommand));
            return c != null && c.fRun != null && c.fRun();
        }
        catch (Exception oError) {
            Log.exception(oError);
            Say.sayForced(sCommand + " failed. The log has why.");
            return false;
        }
    }

    // onCommand: an app written for the earlier frame handles its commands
    // here. An app using addCommand never needs it.
    protected virtual bool onCommand(string sCommand) {
        return false;
    }

    // ------- the earlier names for the window commands -------

    public List<string> windowTitles() { return MdiWindows.titles(this); }
    public bool sayWindows() { return MdiWindows.sayOpen(this); }
    public bool pickWindow() { return MdiWindows.pick(this); }
    public bool stepWindow(int iDirection) { return MdiWindows.step(this, iDirection); }
    public bool closeCurrent() { return MdiWindows.closeCurrent(this); }
    public bool closeOthers() { return MdiWindows.closeOthers(this); }

    // ------- query -------

    // The Say, clipboard, log and Help commands are SuiteCommands's, so every
    // app's copy of them is one piece of code (kit 1.74.0).
    public bool sayClipboard() {
        return SuiteCommands.sayClipboard();
    }

    public bool saveClipboard() {
        return SuiteCommands.saveClipboard(this);
    }

    public bool appendClipboard() {
        return SuiteCommands.appendClipboard(this);
    }

    public bool clearClipboard() {
        return SuiteCommands.clearClipboard();
    }

    public bool sayTime() {
        return SuiteCommands.sayTime();
    }

    // ------- scripts -------

    // scriptFiles: the user's own scripts first, then the shipped ones.
    public List<string> scriptFiles() {
        List<string> lsFound = new List<string>();
        List<string> lsSeen = new List<string>();
        foreach (string sFolder in new string[] { Paths.scripts(), Paths.shippedScripts() }) {
            try {
                foreach (string sPath in System.IO.Directory.GetFiles(sFolder)) {
                    string sName = System.IO.Path.GetFileName(sPath);
                    if (lsSeen.Contains(sName.ToLower())) continue;
                    lsSeen.Add(sName.ToLower());
                    lsFound.Add(sPath);
                }
            }
            catch (Exception) {
            }
        }
        lsFound.Sort(StringComparer.OrdinalIgnoreCase);
        return lsFound;
    }

    // runScript: Invoke Script. A list of every script, reachable by its
    // first letters, with no path to type.
    public bool runScript() {
        List<string> lsScripts = scriptFiles();
        if (lsScripts.Count == 0) {
            Say.sayForced("0 scripts. Put one in " + Paths.scripts());
            return true;
        }
        List<string> lsNames = new List<string>();
        foreach (string sPath in lsScripts) lsNames.Add(System.IO.Path.GetFileName(sPath));
        using (LbcDialog dlg = new LbcDialog("Invoke Script", this)) {
            ListBox lb = dlg.addPickBox("&Script:", lsNames, "",
                "Type the start of a name, then press Enter to run it.");
            if (!dlg.runOkCancel()) return true;
            int iPick = lb.SelectedIndex;
            if (iPick < 0) return true;
            Log.info("Running script: " + lsScripts[iPick]);
            try {
                System.Diagnostics.ProcessStartInfo oStart = new System.Diagnostics.ProcessStartInfo(lsScripts[iPick]);
                oStart.UseShellExecute = true;
                oStart.WorkingDirectory = Paths.results();
                System.Diagnostics.Process.Start(oStart);
                Say.sayForced(lsNames[iPick] + " started");
            }
            catch (Exception oError) {
                Log.exception(oError);
                Say.sayForced("That script could not be started. The log has why.");
            }
        }
        return true;
    }

    // ------- settings -------

    // addSetting: declare a setting the person may change while the program
    // runs. The frame does the list, the reading, the writing and the call
    // back into the app.
    public bool addSetting(string sName, string sDefault, string sSummary) {
        dSettable[sName] = sDefault;
        dSettableSummary[sName] = sSummary;
        return true;
    }

    public string settingsFile() {
        return Paths.configFile(sAppName + ".inix");
    }

    public string settingValue(string sName) {
        string sDefault = dSettable.ContainsKey(sName) ? dSettable[sName] : "";
        return InixCodec.readValue(settingsFile(), "Settings", sName, sDefault);
    }

    // changeSetting: Edit Settings. Pick the setting, type the value, and the
    // program acts on it at once -- no restart, no file to find.
    public bool changeSetting() {
        List<string> lsNames = new List<string>(dSettable.Keys);
        lsNames.Sort(StringComparer.OrdinalIgnoreCase);
        if (lsNames.Count == 0) {
            Say.sayForced("0 settings can be changed here");
            return true;
        }
        string sName = "";
        using (LbcDialog dlg = new LbcDialog("Edit Settings", this)) {
            ListBox lb = dlg.addPickBox("&Setting:", lsNames, "",
                "Pick the setting to change, then press Enter.");
            if (!dlg.runOkCancel()) return true;
            if (lb.SelectedIndex < 0) return true;
            sName = lsNames[lb.SelectedIndex];
        }
        string sNow = settingValue(sName);
        using (LbcDialog dlg = new LbcDialog("Edit Settings", this)) {
            TextBox tb = dlg.addInputBox("&" + sName + ":", sNow,
                dSettableSummary.ContainsKey(sName) ? dSettableSummary[sName] : "");
            if (!dlg.runOkCancel()) return true;
            if (!InixCodec.writeValue(settingsFile(), "Settings", sName, tb.Text)) {
                Say.sayForced(sName + " could not be saved. The log has why.");
                Log.error("Setting " + sName + " could not be written to " + settingsFile());
                return true;
            }
            Log.info("Setting " + sName + " = " + tb.Text);
            onSettingChanged(sName, tb.Text);
            Say.sayForced(sName + " is now " + tb.Text);
        }
        return true;
    }

    protected virtual bool onSettingChanged(string sName, string sValue) {
        return false;
    }

    // ------- help -------

    public bool toggleKeyDescriber() {
        KeyMap.bKeyDescriber = !KeyMap.bKeyDescriber;
        // The suite's toggle words (7 November 2026), as DbDo, EdSharp and FileDir say them and the tutorials teach.
        Say.sayForced(KeyMap.bKeyDescriber ? "Key Describer On" : "No Key Describer");
        return true;
    }

    // showAlternateMenu: every command in one searchable list. Its key and
    // summary follow its name, so the list answers "how do I" as well.
    public bool showAlternateMenu() {
        // The kit's command table, in the order the commands were added, which is their menu order.
        List<AlternateEntry> lEntries = new List<AlternateEntry>();
        foreach (string sId in KeyMap.lsCommandOrder) {
            KeyMap.Command c = KeyMap.dCommands[sId];
            if (c.sName.StartsWith("Alternate Menu")) continue;
            AlternateEntry o = new AlternateEntry();
            o.sName = c.sName; o.sKeys = c.lsKeys.Count > 0 ? c.keysText() : ""; o.sSummary = c.sSummary; o.oItem = c;
            lEntries.Add(o);
        }
        AlternateEntry oChosen = SuiteCommands.showAlternateMenu(this, lEntries);
        // Run after the list has closed, so the command acts on the window the person was in, not on the list.
        if (oChosen != null) KeyMap.runCommand((KeyMap.Command) oChosen.oItem);
        return true;
    }

    public bool showHotkeySummary() {
        HelpDialog.show(this, "Hotkey Summary", KeyMap.hotkeySummary());
        return true;
    }

    public bool showHotkeys() {
        return SuiteCommands.openHotkeys(this);
    }

    public bool showAbout() {
        System.Text.StringBuilder sbAbout = new System.Text.StringBuilder();
        sbAbout.AppendLine(sAppName);
        sbAbout.AppendLine("Version: " + versionText());
        sbAbout.AppendLine("Program: " + Paths.installedFolder);
        sbAbout.AppendLine("Settings and logs: " + Paths.userFolder);
        sbAbout.AppendLine("This session's log: " + Log.path);
        sbAbout.AppendLine("Speech: " + Say.speechDiagnostic());
        HelpDialog.show(this, "About " + sAppName, sbAbout.ToString());
        return true;
    }

    public string versionText() {
        try {
            Type oBuild = Type.GetType("BuildVersion");
            if (oBuild != null) {
                System.Reflection.FieldInfo oField = oBuild.GetField("Version");
                if (oField != null) return "" + oField.GetValue(null);
            }
        }
        catch (Exception) {
        }
        return "unknown";
    }

    // configureUpdates: the GitHub owner and repository that Elevate Version
    // asks for a newer release. Call it once at startup.
    public bool configureUpdates(string sOwner, string sRepo) {
        return Elevate.configure(sOwner, sRepo, versionText());
    }

    public bool elevateVersion() {
        if (!Elevate.isConfigured) {
            Say.sayForced("This program has no release address, so it cannot look for a newer version");
            return true;
        }
        Elevate.offer(this);
        return true;
    }

    // playTutorials: the walks play in the Homer Player when the app compiles
    // it in; otherwise the written tutorials open.
    public bool playTutorials() {
        try {
            Type oPlayer = Type.GetType("Homer.MediaPlayer");
            if (oPlayer != null) {
                System.Reflection.MethodInfo oPlay = oPlayer.GetMethod("playTutorials",
                    new Type[] { typeof(IWin32Window), typeof(string), typeof(string) });
                if (oPlay != null) {
                    object oResult = oPlay.Invoke(null, new object[] { this, sAppName, Paths.shippedHelp() });
                    if (oResult is bool && (bool)oResult) return true;
                }
            }
        }
        catch (Exception oError) {
            Log.exception(oError);
        }
        return openHelp("Tutorials.htm");
    }

    public bool copyLog() {
        return SuiteCommands.copyLog();
    }

    public bool openHelp(string sFileName) {
        return SuiteCommands.openHelp(sFileName);
    }

    public bool openPath(string sPath) {
        return SuiteCommands.openPath(sPath);
    }

    // showDocumentation: the earlier name.
    public bool showDocumentation() { return openHelp(sAppName + ".htm"); }
}

// ------- the child -------

public class MdiChild : Form {
    private string sSubject = "";
    private string sView = "";

    // THE CHILD IS BUILT BY THE SAME BUILDER AS A DIALOG. Add controls through
    // lbc -- add order is focus order, an ampersand is the whole of an access
    // key -- then call finishLayout.
    public LbcDialog lbc;

    public MdiChild(MdiFrame frmParent) {
        this.MdiParent = frmParent;
        this.WindowState = FormWindowState.Maximized;
        lbc = new LbcDialog("", frmParent, this);
        // A closed window's repeat and search state go with it.
        this.FormClosed += delegate(object oSender, FormClosedEventArgs evArgs) { KeyMap.forgetTarget(this); };
    }

    // ProcessCmdKey: a key in a child goes to the one router, with the frame
    // as its window, before the child's controls can take it.
    protected override bool ProcessCmdKey(ref Message msg, Keys keyData) {
        Form frmFrame = this.MdiParent;
        if (frmFrame != null && KeyMap.route(frmFrame, ref msg, keyData)) return true;
        return base.ProcessCmdKey(ref msg, keyData);
    }

    public bool finishLayout() {
        lbc.layoutIntoForm();
        return true;
    }

    // manageList: Shift+letter in this list runs the list's commands, and
    // typing the start of an item goes to it.
    public bool manageList(Control ctl) {
        return KeyMap.manageList(ctl);
    }

    // setTitle: what this window is showing. NEVER the app name.
    public bool setTitle(string sSubjectGiven, string sViewGiven) {
        sSubject = sSubjectGiven == null ? "" : sSubjectGiven;
        sView = sViewGiven == null ? "" : sViewGiven;
        this.Text = sView == "" ? sSubject : sSubject + " - " + sView;
        return true;
    }

    public string subject { get { return sSubject; } }
    public string view { get { return sView; } }

    public bool setStatusText(string sText) {
        lbc.setStatusText(sText == null ? "" : sText);
        return true;
    }
}

} // namespace Homer (Mdi.cs)
