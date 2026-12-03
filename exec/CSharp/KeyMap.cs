// KeyMap.cs -- the one command and key mechanism of every Homer app.
//
// REQUIRES: KeyName.cs, Log.cs, Say.cs, Lbc.cs (for HelpDialog).
//
// WHAT THIS IS. Every command a Homer app offers is declared ONCE, here, with
// a stable identifier, a name a person would say, the keys that run it, the
// context its keys belong to, a one-line summary, and the code that runs it.
// From that one declaration come the menu item's shortcut text, the Alternate
// Menu (Alt+F10), the Key Describer (Control+F1), the Hotkey Summary
// (Alt+Shift+H), the generated Hotkeys document, the checker's export, and
// the JAWS pass-through lines. Nothing is described twice, so nothing drifts.
//
// WHY A ROUTER AND NOT MENU SHORTCUTS. Windows Forms refuses many keys as
// menu shortcuts -- Shift plus a letter, plain Delete, plain Enter -- and a
// menu shortcut fires wherever the window is, even in a text box where the
// person meant to type. So every Homer window passes its keys to route(),
// which decides in a fixed order:
//
//   1. A bare Shift, Control or Alt is never a command.
//   2. The Key Describer, when on, describes instead of running.
//   3. A key that types or edits text is left to the text box, unless the
//      app has marked that text box as its editor (EdSharp's document).
//   4. In a managed list (the DbDo grid, the FileDir list), unshifted letters
//      and digits are left to the list for first-letter and typed-sequence
//      navigation; Shift plus a letter runs that list's command, or says that
//      none is bound, so a question never meets silence.
//   5. A command bound in the focused control's context wins over one bound
//      anywhere in the window.
//   6. A command that is unavailable says why, and does not run.
//
// A modal dialog is its own window with its own keys, so it never reaches
// here: Windows sends its keys to it first. That is the "modal dialog first"
// rule, and it costs nothing.
//
// FOR SOMEBODY BUILDING AN APP OF THEIR OWN (with an AI or without): use the
// frame in Mdi.cs, which calls everything here for you. You add a command
// with one line:
//
//     KeyMap.Command oAdd = addCommand("&Add Fruit", "Control+Shift+A",
//         "Put what is in the fruit field into this basket.", addFruit);
//
// and you never write key-handling code. The frame's guide is
// help\MdiFramework.md in the kit.
//
// COMPATIBILITY. The members this file had before kit 1.73.0 -- register,
// setSummary, getSummary, the d* dictionaries and the rest -- are kept, with
// their old meanings, because EdSharp and FileDir compile this file today.
// They feed the same tables, so an app moving to the new members later loses
// nothing.
//
// Camel Type throughout. C# 5 syntax only, because the kit still builds with
// the .NET Framework's own compiler when Visual Studio Build Tools are absent:
// no string interpolation, no "?.", no expression-bodied members.

using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Forms;

namespace Homer {

public static class KeyMap {

    // ------------------------------------------------------------- contexts
    //
    // Where a command's keys are live. "anywhere" means anywhere in the app's
    // windows, except where the rules above leave a key to a text box or a
    // list. "list" means only while a managed list has focus. "text" means
    // only while a marked editor has focus.
    public const string sAnywhere = "anywhere";
    // sUnknownReason: what an app's fUnavailable returns when a command cannot
    // run and the app knows no reason (kit 1.166.0). The describer then says only
    // "Unavailable now", rather than inventing a reason or saying "it cannot run now".
    public const string sUnknownReason = "(unknown)";
    public const string sListContext = "list";
    public const string sTextContext = "text";

    // The old name for "anywhere", kept for the old members.
    public const string sGlobalContext = "Global";

    // ------------------------------------------------------------- commands

    // Command: one thing the app can do, declared once.
    public class Command {
        public bool bOpensDialog;            // the caption ends in "..."; the dialog names itself
        public Func<bool> fChecked;          // null, or true when the command is a mode that is on
        public Func<bool> fRun;              // the work; true when done
        public Func<string> fUnavailable;    // null, or "" when available, else the reason it is not
        public List<Keys> lsKeys = new List<Keys>();   // the first is the primary key
        public ToolStripMenuItem oItem;      // the menu item, when the command has one
        public bool bNoEcho = false;         // it speaks its own result, or opens a window that says its name (kit 1.74.0)
        public string sContext = sAnywhere;
        public string sDescription = "";     // longer help, for the Alternate Menu's detail
        public string sId = "";              // stable lowerCamel identifier
        public string sMenu = "";            // the menu it sits on, without the ampersand
        public string sName = "";            // what a person would say, no ampersand
        public string sRepeat = "";          // "", "review" (double press shows a window) or "again"
        public string sSummary = "";         // one verb-first line

        public Keys primaryKey { get { return lsKeys.Count > 0 ? lsKeys[0] : Keys.None; } }

        public string keysText() {
            List<string> lsNames = new List<string>();
            foreach (Keys k in lsKeys) lsNames.Add(friendlyKey(k));
            return string.Join(" or ", lsNames.ToArray());
        }

        public string unavailableReason() {
            if (fUnavailable == null) return "";
            try {
                string sWhy = fUnavailable();
                return sWhy == null ? "" : sWhy;
            }
            catch (Exception oError) {
                Log.exception(oError);
                return "";
            }
        }
    }

    // Every command, by identifier, in the order they were added.
    public static Dictionary<string, Command> dCommands = new Dictionary<string, Command>(StringComparer.OrdinalIgnoreCase);
    public static List<string> lsCommandOrder = new List<string>();

    // context -> key -> command identifier.
    private static Dictionary<string, Dictionary<Keys, string>> dContextKeys =
        new Dictionary<string, Dictionary<Keys, string>>(StringComparer.OrdinalIgnoreCase);

    // Problems found while commands were added: a duplicate identifier, a key
    // claimed twice in one context, a key Windows or a screen reader owns. The
    // frame writes them to the log at startup, and the checker reads them from
    // the export.
    public static List<string> lsProblems = new List<string>();

    // toId: "&Close All But Current Window..." -> "closeAllButCurrentWindow".
    // FORMER NAMES STAY FINDABLE (kit 1.241.0, 15 November 2026, the keyboard audit's A11): "old names stay
    // searchable". When a command is renamed, the app names what it used to be called with addFormerName, and the
    // Alternate Menu ends the command's line with "Formerly <name>.", so Control+F or Control+J on the old name still
    // finds it. Keyed by the command's id, so a caption's ampersand or ellipsis makes no difference.
    public static Dictionary<string, List<string>> dFormerNames = new Dictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase);

    public static bool addFormerName(string sName, string sFormerName) {
        string sId = toId(sName);
        if (!dFormerNames.ContainsKey(sId)) dFormerNames[sId] = new List<string>();
        if (!dFormerNames[sId].Contains(sFormerName)) dFormerNames[sId].Add(sFormerName);
        return true;
    }

    // formerNamesText: "Yield" or "List and List Items", or "" when the command was never renamed.
    public static string formerNamesText(string sName) {
        List<string> lsNames;
        if (!dFormerNames.TryGetValue(toId(sName), out lsNames) || lsNames.Count == 0) return "";
        if (lsNames.Count == 1) return lsNames[0];
        return string.Join(", ", lsNames.GetRange(0, lsNames.Count - 1).ToArray()) + " and " + lsNames[lsNames.Count - 1];
    }

    public static string toId(string sName) {
        StringBuilder sbId = new StringBuilder();
        bool bNewWord = false;
        foreach (char ch in plainName(sName)) {
            if (char.IsLetterOrDigit(ch)) {
                if (sbId.Length == 0) sbId.Append(char.ToLowerInvariant(ch));
                else if (bNewWord) sbId.Append(char.ToUpperInvariant(ch));
                else sbId.Append(ch);
                bNewWord = false;
            }
            else bNewWord = true;
        }
        return sbId.ToString();
    }

    // plainName: a caption without its ampersand or a trailing "...".
    public static string plainName(string sCaption) {
        string s = (sCaption == null ? "" : sCaption).Replace("&", "").Trim();
        if (s.EndsWith("...")) s = s.Substring(0, s.Length - 3).TrimEnd();
        return s;
    }

    // addCommand: declare a command. Returns it, so the caller can set the
    // optional parts (fUnavailable, fChecked, sRepeat, sDescription).
    public static Command addCommand(string sCaption, string sKeys, string sContext, string sSummary, Func<bool> fRun) {
        Command oCommand = new Command();
        oCommand.sName = plainName(sCaption);
        oCommand.sId = toId(sCaption);
        oCommand.bOpensDialog = (sCaption == null ? "" : sCaption).TrimEnd().EndsWith("...");
        oCommand.sContext = string.IsNullOrEmpty(sContext) ? sAnywhere : sContext;
        oCommand.sSummary = sSummary == null ? "" : sSummary;
        oCommand.fRun = fRun;
        foreach (Keys k in parseKeys(sKeys, oCommand.sName)) oCommand.lsKeys.Add(k);
        return addCommand(oCommand);
    }

    public static Command addCommand(Command oCommand) {
        if (oCommand == null || string.IsNullOrEmpty(oCommand.sId)) return oCommand;
        if (dCommands.ContainsKey(oCommand.sId)) {
            lsProblems.Add("Identifier " + oCommand.sId + " is declared twice; the second, " + oCommand.sName + ", was not added.");
            return dCommands[oCommand.sId];
        }
        dCommands[oCommand.sId] = oCommand;
        lsCommandOrder.Add(oCommand.sId);
        foreach (Keys k in oCommand.lsKeys) bindKey(oCommand, k);
        // The old tables, so the old members keep answering.
        dCommandToKey[oCommand.sName] = oCommand.primaryKey;
        dCommandToSummary[oCommand.sName] = oCommand.sSummary;
        dCommandToContext[oCommand.sName] = oCommand.sContext;
        if (oCommand.sDescription.Length > 0) dCommandToDescription[oCommand.sName] = oCommand.sDescription;
        return oCommand;
    }

    // addAlias: a second key for a command already declared.
    public static bool addAlias(string sId, string sKeys) {
        Command oCommand;
        if (!dCommands.TryGetValue(sId, out oCommand)) {
            lsProblems.Add("Alias " + sKeys + " names " + sId + ", which is not declared.");
            return false;
        }
        foreach (Keys k in parseKeys(sKeys, oCommand.sName)) {
            if (oCommand.lsKeys.Contains(k)) continue;
            oCommand.lsKeys.Add(k);
            bindKey(oCommand, k);
        }
        if (oCommand.oItem != null) oCommand.oItem.ShortcutKeyDisplayString = oCommand.keysText();
        return true;
    }

    private static bool bindKey(Command oCommand, Keys k) {
        if (k == Keys.None) return false;
        Dictionary<Keys, string> dKeys;
        if (!dContextKeys.TryGetValue(oCommand.sContext, out dKeys)) {
            dKeys = new Dictionary<Keys, string>();
            dContextKeys[oCommand.sContext] = dKeys;
        }
        string sOther;
        if (dKeys.TryGetValue(k, out sOther) && !string.Equals(sOther, oCommand.sId, StringComparison.OrdinalIgnoreCase)) {
            lsProblems.Add(friendlyKey(k) + " is claimed by " + sOther + " and by " + oCommand.sId + " in the " + oCommand.sContext + " context; the first keeps it.");
            return false;
        }
        dKeys[k] = oCommand.sId;
        string sOwner = reservedReason(k);
        if (sOwner.Length > 0 && !lsAllowedOverrides.Contains(k))
            lsProblems.Add(friendlyKey(k) + " (" + oCommand.sId + "): " + sOwner);
        return true;
    }

    // findCommand: the command a key runs in a context, or null.
    public static Command findCommand(string sContext, Keys k) {
        Dictionary<Keys, string> dKeys;
        string sId;
        if (dContextKeys.TryGetValue(sContext, out dKeys) && dKeys.TryGetValue(k, out sId)) return dCommands[sId];
        return null;
    }

    public static Command commandById(string sId) {
        Command oCommand;
        if (sId != null && dCommands.TryGetValue(sId, out oCommand)) return oCommand;
        return null;
    }

    // runCommand: the one way a command runs, from a key, a menu, the
    // Alternate Menu or a script. Availability is checked HERE, every time,
    // not only when the menu was last painted.
    // THE COMMAND NOW RUNNING, BY NAME (17 November 2026): a question a command asks part way through -- Lbc's Marked or
    // Current -- takes this as its title, so the title confirms which command is running. Set while a command runs from
    // a key; an app's menu item may set it too, as FileDir's does.
    public static string sRunningName = "";

    public static bool runCommand(Command oCommand) {
        if (oCommand == null) return false;
        string sWhy = oCommand.unavailableReason();
        if (sWhy.Length > 0) {
            Say.sayForced(sWhy == sUnknownReason ? oCommand.sName + " is unavailable now." : oCommand.sName + " is unavailable: " + sWhy);
            Log.info("command refused: " + oCommand.sId + ": " + sWhy);
            return true;
        }
        Log.info("command: " + oCommand.sId);
        try {
            if (bEchoCommands && !oCommand.bNoEcho && shouldEcho(oCommand.sName, oCommand.oItem != null && oCommand.oItem.Text.TrimEnd().EndsWith("...")))
                Say.say(oCommand.sName);
            // RUNNING FROM A KEY, HOWEVER IT RUNS (kit 1.177.0, 9 November 2026). bRunningCommand was set only around a
            // menu click; DbDo's commands run through fRun, so DbDo's menu handler saw no key, reset iPressCount to 1,
            // and no Say key ever had a second press -- testSay heard each second press as a first, its speech dropped
            // as a repeat.
            if (oCommand.fRun != null) {
                bRunningCommand = true;
                sRunningName = oCommand.sName;
                try { return oCommand.fRun(); } finally { bRunningCommand = false; sRunningName = ""; }
            }
            if (oCommand.oItem != null) {
                bRunningCommand = true;
                sRunningName = oCommand.sName;
                try { oCommand.oItem.PerformClick(); } finally { bRunningCommand = false; sRunningName = ""; }
                return true;
            }
        }
        catch (Exception oError) {
            Log.exception(oError);
            Say.sayForced(oCommand.sName + " failed. The log has why.");
        }
        return true;
    }

    public static bool runCommand(string sId) {
        return runCommand(commandById(sId));
    }

    // describeParts: what the Key Describer says for a key, one utterance per
    // part (kit 1.166.0): the command's name, its key, its one-sentence summary,
    // where it works when that is not everywhere, and whether it is unavailable.
    // A key with no command says so in two parts: the key, then "No <App>
    // command", which is true of the app without claiming the key does nothing
    // anywhere. An Alt+letter that opens a menu names that menu.
    public static string[] describeParts(Keys k, Command oCommand, Form oWindow) {
        List<string> lsParts = new List<string>();
        if (oCommand == null) {
            // A MENU KEY IS DESCRIBED LIKE A COMMAND (kit 1.168.0): its name, its key, then what it does --
            // "File menu", "Alt+F", "Opens a menu of 24 commands." -- and the menu does not open.
            ToolStripMenuItem oMenu = menuItemForKey(oWindow, k);
            if (oMenu != null) {
                int iCount = 0;
                foreach (ToolStripItem oSub in oMenu.DropDownItems) if (oSub is ToolStripMenuItem && oSub.Available) iCount++;
                lsParts.Add(oMenu.Text.Replace("&", "") + " menu");
                lsParts.Add(friendlyKey(k));
                lsParts.Add("Opens a menu of " + iCount + (iCount == 1 ? " command." : " commands."));
                return lsParts.ToArray();
            }
            lsParts.Add(friendlyKey(k));
            lsParts.Add("No " + Application.ProductName + " command.");
            return lsParts.ToArray();
        }
        lsParts.Add(oCommand.sName);
        lsParts.Add(friendlyKey(k));
        if (oCommand.sSummary.Length > 0) lsParts.Add(oCommand.sSummary.TrimEnd('.') + ".");
        if (oCommand.sContext != sAnywhere) lsParts.Add("In the " + oCommand.sContext + " only.");
        string sWhy = oCommand.unavailableReason();
        if (sWhy == sUnknownReason) lsParts.Add("Unavailable now.");
        else if (sWhy.Length > 0) lsParts.Add("Unavailable now: " + sWhy.TrimEnd('.') + ".");
        return lsParts.ToArray();
    }

    public static string[] describeParts(Keys k, Command oCommand) {
        return describeParts(k, oCommand, null);
    }

    // describe: the same answer as one line, for exports, logs and tests.
    public static string describe(Keys k, Command oCommand) {
        string[] aParts = describeParts(k, oCommand, null);
        StringBuilder sb = new StringBuilder();
        foreach (string sPart in aParts) {
            if (sb.Length > 0) sb.Append(" ");
            sb.Append(sPart.EndsWith(".") ? sPart : sPart + ".");
        }
        return sb.ToString();
    }

    // menuForKey: the name of the top-level menu an Alt+letter opens, without its ampersand; "" when none.
    public static string menuForKey(Form oWindow, Keys k) {
        ToolStripMenuItem oMenu = menuItemForKey(oWindow, k);
        return oMenu == null ? "" : oMenu.Text.Replace("&", "");
    }

    // menuItemForKey: the top-level menu an Alt+letter opens in this window or its MDI frame, or null (kit
    // 1.168.0). It had looked only at the frame's MainMenuStrip and skipped any item whose Visible read false,
    // and Visible reads false for an item whose strip Windows has not yet shown -- so in the Key Describer
    // Alt+F said nothing about the File menu. Every MenuStrip of the window and the frame is searched now,
    // an item counts when Available (its own setting, not its strip's), and the letter is matched as Windows
    // matches a mnemonic.
    public static ToolStripMenuItem menuItemForKey(Form oWindow, Keys k) {
        try {
            if (oWindow == null || (k & Keys.Modifiers) != Keys.Alt) return null;
            Keys kCode = k & Keys.KeyCode;
            if (kCode < Keys.A || kCode > Keys.Z) return null;
            char chLetter = (char)('A' + (kCode - Keys.A));
            List<MenuStrip> lStrips = new List<MenuStrip>();
            foreach (Form oForm in new Form[] { oWindow.MdiParent, oWindow }) {
                if (oForm == null) continue;
                if (oForm.MainMenuStrip != null && !lStrips.Contains(oForm.MainMenuStrip)) lStrips.Add(oForm.MainMenuStrip);
                foreach (Control oControl in oForm.Controls) {
                    MenuStrip oStrip = oControl as MenuStrip;
                    if (oStrip != null && !lStrips.Contains(oStrip)) lStrips.Add(oStrip);
                }
            }
            foreach (MenuStrip oStrip in lStrips) {
                foreach (ToolStripItem oItem in oStrip.Items) {
                    ToolStripMenuItem oMenu = oItem as ToolStripMenuItem;
                    if (oMenu == null || !oMenu.Available || string.IsNullOrEmpty(oMenu.Text)) continue;
                    if (Control.IsMnemonic(chLetter, oMenu.Text)) return oMenu;
                }
            }
            Log.info("Key Describer: " + friendlyKey(k) + " opens no menu among " + lStrips.Count + " menu bar(s).");
        }
        catch (Exception oError) {
            Log.exception(oError);
        }
        return null;
    }

    // ------------------------------------------------------------- routing

    [DllImport("user32.dll")]
    private static extern IntPtr GetFocus();

    // focusedControl: the control with keyboard focus, wherever it is nested.
    public static Control focusedControl() {
        try {
            IntPtr hFocus = GetFocus();
            if (hFocus == IntPtr.Zero) return null;
            return Control.FromChildHandle(hFocus);
        }
        catch (Exception) {
            return null;
        }
    }

    // Text boxes an app routes its own keys from (EdSharp's document), and
    // lists whose Shift+letter keys are commands (the DbDo grid, the FileDir
    // list). Held weakly in effect: a control is dropped when it is disposed.
    private static List<Control> lsEditors = new List<Control>();
    private static List<Control> lsManagedLists = new List<Control>();

    public static bool markEditor(Control ctl) {
        if (ctl == null || lsEditors.Contains(ctl)) return false;
        lsEditors.Add(ctl);
        ctl.Disposed += delegate(object oSender, EventArgs evArgs) { lsEditors.Remove(ctl); };
        return true;
    }

    // manageList: Shift+letter runs this list's commands, and a ListBox gets
    // typed-sequence navigation (a ListView already has it from Windows).
    public static bool manageList(Control ctl) {
        if (ctl == null || lsManagedLists.Contains(ctl)) return false;
        lsManagedLists.Add(ctl);
        ctl.Disposed += delegate(object oSender, EventArgs evArgs) { lsManagedLists.Remove(ctl); };
        ListBox lb = ctl as ListBox;
        if (lb != null) attachTypeAhead(lb);
        return true;
    }

    public static string controlKind(Control ctl) {
        if (ctl == null) return "";
        if (ctl is TextBoxBase) return sTextContext;
        ComboBox cbo = ctl as ComboBox;
        if (cbo != null && cbo.DropDownStyle != ComboBoxStyle.DropDownList) return sTextContext;
        if (ctl is UpDownBase) return sTextContext;
        if (ctl.GetType().Name.IndexOf("EditingControl", StringComparison.Ordinal) >= 0) return sTextContext;
        if (ctl is ListBox || ctl is ListView || ctl is DataGridView || ctl is TreeView) return sListContext;
        return "";
    }

    // isTypingKey: a key a text box needs for typing or editing.
    public static bool isTypingKey(Keys keyData) {
        Keys kCode = keyData & Keys.KeyCode;
        bool bControl = (keyData & Keys.Control) == Keys.Control;
        bool bAlt = (keyData & Keys.Alt) == Keys.Alt;
        if (bAlt) return false;
        if (kCode >= Keys.F1 && kCode <= Keys.F24) return false;
        if (kCode == Keys.Escape) return false;
        if (bControl) {
            // Windows' own editing chords: select all, copy, cut, paste,
            // undo, redo, word and document movement and deletion.
            switch (kCode) {
                case Keys.A: case Keys.C: case Keys.V: case Keys.X: case Keys.Y: case Keys.Z:
                case Keys.Insert: case Keys.Delete: case Keys.Back:
                case Keys.Left: case Keys.Right: case Keys.Up: case Keys.Down:
                case Keys.Home: case Keys.End:
                    return true;
                default:
                    return false;
            }
        }
        // No Control, no Alt: every printable key and every editing key.
        return true;
    }

    private static bool isLetterOrDigit(Keys kCode) {
        return (kCode >= Keys.A && kCode <= Keys.Z) || (kCode >= Keys.D0 && kCode <= Keys.D9)
            || (kCode >= Keys.NumPad0 && kCode <= Keys.NumPad9);
    }

    private static bool isModifierOnly(Keys keyData) {
        Keys kCode = keyData & Keys.KeyCode;
        return kCode == Keys.None || kCode == Keys.ShiftKey || kCode == Keys.ControlKey || kCode == Keys.Menu
            || kCode == Keys.LShiftKey || kCode == Keys.RShiftKey || kCode == Keys.LControlKey
            || kCode == Keys.RControlKey || kCode == Keys.LMenu || kCode == Keys.RMenu
            || kCode == Keys.LWin || kCode == Keys.RWin;
    }

    // route: decide what a key does in a Homer window. Call it first in the
    // window's ProcessCmdKey, and return true when it does. The message lets
    // a held-down key be told from a deliberate second press.
    // A key unhandled in a child window travels on to the frame, which routes
    // it again. The same Windows message is recognized and answered as before,
    // so one keystroke is never counted as two presses.
    private static IntPtr hLastWindow = IntPtr.Zero;
    private static IntPtr iLastWParam = IntPtr.Zero;
    private static IntPtr iLastLParam = IntPtr.Zero;
    private static int iLastMessageTick = 0;
    private static bool bLastResult = false;

    public static bool route(Form oWindow, ref Message msg, Keys keyData) {
        int iNow = Environment.TickCount;
        if (msg.HWnd == hLastWindow && msg.WParam == iLastWParam && msg.LParam == iLastLParam
            && unchecked(iNow - iLastMessageTick) >= 0 && unchecked(iNow - iLastMessageTick) < 50) {
            return bLastResult;
        }
        bool bAutoRepeat = false;
        try { bAutoRepeat = (msg.LParam.ToInt64() & 0x40000000L) != 0; } catch (Exception) { }
        hLastWindow = msg.HWnd;
        iLastWParam = msg.WParam;
        iLastLParam = msg.LParam;
        iLastMessageTick = iNow;
        bLastResult = false;
        bLastResult = route(oWindow, keyData, bAutoRepeat);
        return bLastResult;
    }

    public static bool route(Form oWindow, Keys keyData, bool bAutoRepeat) {
        if (isModifierOnly(keyData)) return false;
        Control oFocus = focusedControl();
        string sKind = controlKind(oFocus);
        Keys kCode = keyData & Keys.KeyCode;
        bool bShiftOnly = (keyData & Keys.Modifiers) == Keys.Shift;
        bool bNoModifier = (keyData & Keys.Modifiers) == Keys.None;
        bool bEditor = sKind == sTextContext && lsEditors.Contains(oFocus);
        bool bManagedList = sKind == sListContext && lsManagedLists.Contains(oFocus);

        Command oCommand = null;
        if (bEditor) oCommand = findCommand(sTextContext, keyData);
        if (oCommand == null && bManagedList) oCommand = findCommand(sListContext, keyData);
        bool bTypingInText = sKind == sTextContext && isTypingKey(keyData);
        bool bTypingInList = sKind == sListContext && bNoModifier && isLetterOrDigit(kCode);
        if (oCommand == null && !(bTypingInText && !bEditor) && !bTypingInList) oCommand = findCommand(sAnywhere, keyData);
        // A plain or shifted key in an unmarked text box always types.
        if (sKind == sTextContext && !bEditor && bTypingInText) oCommand = null;
        // LBC'S OWN KEYS BELONG TO LBC'S TEXT BOXES (kit 1.73.8). In a text box
        // that is not the app's editor, the keys Lbc's text boxes answer --
        // copy and cut the line, copy all, read all and the rest -- go to the
        // control, so an Lbc field in an MDI window behaves exactly as it does
        // in an Lbc dialog. A list is the app's to decide: lists in Lbc dialogs
        // never reach this router, and an app's own list (FileDir's, DbDo's
        // grid) keeps the keys the app binds there.
        bool bLbcKey = sKind == sTextContext && !bEditor && isLbcTextKey(oFocus, keyData);
        if (bLbcKey) oCommand = null;

        notePress(keyData, oWindow, bAutoRepeat);

        // DESCRIBE BEFORE ANYTHING ACTS (kit 1.166.0): in the describer an Lbc
        // text-box key -- cut, delete the line and the rest -- is named, not done.
        if (bLbcKey && bKeyDescriber) {
            Say.sayForcedParts(friendlyKey(keyData), "A text box key, not a command.");
            return true;
        }
        if (bLbcKey) return false;
        if (bKeyDescriber) {
            if (oCommand != null && oCommand.sId == "keyDescriberToggle") return runCommand(oCommand);
            // ALT+F4 LEAVES THE MODE (5 November 2026, a Homer rule): someone who turned the describer on by accident, and
            // does not know Control+F1, reaches for Alt+F4; it turns the mode off and says so, and a second Alt+F4 closes
            // the app as usual.
            if (keyData == (Keys.Alt | Keys.F4)) {
                bKeyDescriber = false;
                Say.sayForcedParts("No Key Describer", "Alt+F4 again closes " + Application.ProductName + ".");
                return true;
            }
            // A key with no name -- one a screen reader sends of its own -- is neither described nor swallowed.
            if ((keyData & Keys.KeyCode) == Keys.NoName) return false;
            if (bTypingInText && !bEditor && oCommand == null) return false;
            Say.sayForcedParts(describeParts(keyData, oCommand, oWindow));
            return true;
        }

        if (oCommand != null) return runCommand(oCommand);

        // THE LIST LAYER ALWAYS ANSWERS: a question that meets silence cannot
        // be told from a key that did not register.
        if (bManagedList && bShiftOnly && kCode >= Keys.A && kCode <= Keys.Z) {
            Say.sayForced("Shift+" + kCode.ToString() + ": no command on this key");
            return true;
        }
        return false;
    }

    // ------------------------------------------------------------- Lbc keys

    // THE LBC KEY PATTERNS (kit 1.73.8), the keys Lbc's controls answer
    // themselves, listed once so the router and the documents agree with
    // Lbc.cs. In any text box: Control+A select all, Control+Shift+A unselect,
    // Control+C copy the line or selection, Alt+C append it, Control+X cut,
    // Alt+X cut and append, Control+D delete the line, F8 start selection,
    // Shift+F8 complete it, Control+F8 copy all, Alt+F8 read all, Alt+Y say
    // the yield, Alt+Apostrophe say the clipboard, Shift+F1 the field's help.
    // In a multi-line box also Alt+Shift+O sort lines, Alt+Shift+Z reverse,
    // Alt+Shift+K keep unique, Alt+Shift+N number, Control+Shift+Enter trim.
    // In a list: Control+J and Control+Shift+J jump forward and back,
    // Control+K and Control+Shift+K the same by keyword, F3 and Shift+F3 again,
    // Control+F and Control+Shift+F filter the list. Dialog-wide, which an MDI
    // window does not take: Control+Enter OK, Escape Cancel, F1 help, F7
    // spelling, Control+Home and Control+End first and last field.
    public static readonly Keys[] aLbcTextKeys = new Keys[] {
        Keys.Control | Keys.A, Keys.Control | Keys.Shift | Keys.A, Keys.Control | Keys.C, Keys.Alt | Keys.C,
        Keys.Control | Keys.X, Keys.Alt | Keys.X, Keys.Control | Keys.D, Keys.F8, Keys.Shift | Keys.F8,
        Keys.Control | Keys.F8, Keys.Alt | Keys.F8, Keys.Alt | Keys.Y, Keys.Alt | Keys.OemQuotes, Keys.Shift | Keys.F1 };
    public static readonly Keys[] aLbcMemoKeys = new Keys[] {
        Keys.Alt | Keys.Shift | Keys.O, Keys.Alt | Keys.Shift | Keys.Z, Keys.Alt | Keys.Shift | Keys.K,
        Keys.Alt | Keys.Shift | Keys.N, Keys.Control | Keys.Shift | Keys.Enter };
    public static readonly Keys[] aLbcListKeys = new Keys[] {
        Keys.Control | Keys.J, Keys.Control | Keys.Shift | Keys.J, Keys.Control | Keys.K,
        Keys.Control | Keys.Shift | Keys.K, Keys.F3, Keys.Shift | Keys.F3, Keys.Control | Keys.F,
        Keys.Control | Keys.Shift | Keys.F };

    public static bool isLbcTextKey(Control oFocus, Keys keyData) {
        if (Array.IndexOf(aLbcTextKeys, keyData) >= 0) return true;
        TextBoxBase tb = oFocus as TextBoxBase;
        return tb != null && tb.Multiline && Array.IndexOf(aLbcMemoKeys, keyData) >= 0;
    }

    public static bool isLbcListKey(Keys keyData) {
        return Array.IndexOf(aLbcListKeys, keyData) >= 0;
    }

    // ------------------------------------------------------------- echo

    // shouldEcho: COMMAND ECHO IF AND ONLY IF IT HELPS (kit 1.74.0, his ruling
    // of 19 October 2026, replacing the Command Echo Toggle). A command's name is
    // spoken as it starts only when nothing else would tell the person, at once,
    // that the command they meant is under way:
    //   - A command that opens a dialog (its caption ends in "...") is NOT
    //     echoed: the dialog's title, close to the command's name, is the echo.
    //   - A Say command or a toggle is NOT echoed: it speaks its own answer or
    //     its new state.
    //   - A command that moves the focus -- next, previous, first, last, go to,
    //     jump, open, close, exit -- is NOT echoed: the screen reader already
    //     says where the focus landed, as it does for an arrow key.
    //   - Every other command IS echoed, at once, before its work: Clear Filter,
    //     Sort, Refresh and the like change things the reader does not announce,
    //     and can take a noticeable moment.
    // bEchoCommands: the kit's MdiFrame turns this on, so every command run
    // through runCommand follows shouldEcho. An app whose own handlers still
    // speak (EdSharp, FileDir until they move) leaves it off.
    public static bool bEchoCommands = false;

    // The words that decide, in lowercase alphabetical order. A first word in
    // aFocusVerbs, or any word in aSearchWords, moves the focus. A first word in
    // aWindowVerbs, a name ending in Console, Properties or Summary, or a name in
    // aWindowNames opens a window or document that names itself, as a dialog's
    // title does. help\CommandEcho.md lists where every command falls.
    public static readonly string[] aFocusVerbs = {
        "Back", "Bottom", "Close", "End", "Exit", "First", "Forward", "Go", "Home", "Jump",
        "Last", "Next", "Open", "Previous", "Prior", "Top" };
    public static readonly string[] aSearchWords = { "Find", "Go", "Jump", "Keywords", "Search" };
    public static readonly string[] aWindowVerbs = { "Chat", "Describe", "Inspect", "Mail", "Pick", "Play", "Show", "Statistics", "Test", "Where" };
    public static readonly string[] aWindowNames = {
        "About", "Alternate Menu", "Developer Guide", "Documentation", "Frequently Asked Questions", "History of Changes",
        "Hotkeys", "License", "ReadMe", "Tutorials", "Tutorials Transcript" };

    public static bool shouldEcho(string sName, bool bOpensDialog) {
        string sPlain = plainName(sName ?? "").Trim();
        if (sPlain.Length == 0 || bOpensDialog || (sName ?? "").TrimEnd().EndsWith("...")) return false;
        if (sPlain.StartsWith("Say ", StringComparison.OrdinalIgnoreCase)) return false;
        if (sPlain.EndsWith(" Toggle", StringComparison.OrdinalIgnoreCase) || sPlain.StartsWith("Toggle ", StringComparison.OrdinalIgnoreCase)) return false;
        // " Properties" too (kit 1.77.4): Alt+Enter's Properties window names itself throughout Windows,
        // which is why DbDo's Table Properties sat in the CommandEcho review as a gap in the Window group.
        if (sPlain.EndsWith(" Console", StringComparison.OrdinalIgnoreCase) || sPlain.EndsWith(" Summary", StringComparison.OrdinalIgnoreCase)
            || sPlain.EndsWith(" Properties", StringComparison.OrdinalIgnoreCase)
            // " Settings" and " Options" too (kit 1.364.0): by Microsoft's rule such a command takes no ellipsis -- it
            // only shows a window, which names itself -- so the ellipsis can no longer be what keeps it from echoing.
            || sPlain.EndsWith(" Settings", StringComparison.OrdinalIgnoreCase) || sPlain.EndsWith(" Options", StringComparison.OrdinalIgnoreCase)) return false;
        foreach (string sWindow in aWindowNames) if (string.Compare(sPlain, sWindow, true) == 0) return false;
        string[] aWords = sPlain.Split(' ');
        foreach (string sVerb in aFocusVerbs) if (string.Compare(aWords[0], sVerb, true) == 0) return false;
        foreach (string sVerb in aWindowVerbs) if (string.Compare(aWords[0], sVerb, true) == 0) return false;
        foreach (string sWord in aWords)
            foreach (string sSearch in aSearchWords) if (string.Compare(sWord, sSearch, true) == 0) return false;
        return true;
    }

    // ------------------------------------------------------------- presses

    // iPressCount: 1 for a first press, 2 for the same key again within the
    // kit's double-press window (Timing.multiPressMs, kit 1.362.0) in the same window, and so on. A key held
    // down is not a second press. Read it from inside a command.
    public static int iPressCount = 1;
    // bRunningCommand: true while runCommand clicks a command's menu item for a key (kit 1.87.7).
    // An app whose menu items are its commands (DbDo) resets iPressCount to 1 on a click only
    // when this is false -- a menu chosen by hand is one press -- and never for a routed key,
    // whose count of two or three must reach the command.
    public static bool bRunningCommand = false;
    private static Keys keyLast = Keys.None;
    private static int iTickLast = 0;
    private static object oWindowLast = null;

    // WHEN THE KEY WAS PRESSED, NOT WHEN IT WAS HANDLED (kit 1.313.0, 28 November 2026). testSay's run of 28 November
    // pressed Say Database twice 0.45 seconds apart, but the first press took 0.54 seconds to gather its answer, so the
    // second was handled 0.61 seconds after the first -- past Windows' double-click time -- and counted as a new first
    // press. GetMessageTime gives the moment Windows queued the key, on the same clock as Environment.TickCount, so time
    // the app spends answering the first press no longer splits a double press.
    [DllImport("user32.dll")]
    private static extern int GetMessageTime();

    // onPressNote: where a press that was NOT counted as a second press, though the same key came within a second and a
    // half, is explained -- the gap, the key and whether the window changed (kit 1.313.0). Unset, the kit's Log is used.
    public static Action<string> onPressNote = null;

    // EACH KEY'S OWN LAST PRESS (kit 1.319.0, 29 November 2026). Even with the repeat mark set aside (1.318.0), Say
    // Position (Alt+Delete) and Say Yield Marked (Alt+Shift+Y) were counted as first presses 82 ms after their first
    // press, with no note: the count compared a press only with the key just before it, and something reached the router
    // between the two presses of an Alt key that JAWS passes on (such as the key a program presses to keep Alt from
    // opening the menu bar). DbDo's reading keys, which kept a count of their own by key, counted every second press.
    // So a press is now compared with the same key's last press, in the same window, whatever came between; a key that
    // did come between is named in the log, so the run shows what it was.
    private static System.Collections.Generic.Dictionary<Keys, int> dKeyTick = new System.Collections.Generic.Dictionary<Keys, int>();
    private static System.Collections.Generic.Dictionary<Keys, int> dKeyCount = new System.Collections.Generic.Dictionary<Keys, int>();

    public static int notePress(Keys keyData, object oWindow, bool bAutoRepeat) {
        int iNow = Environment.TickCount;
        try { int iQueued = GetMessageTime(); if (iQueued != 0 && unchecked(iNow - iQueued) >= 0 && unchecked(iNow - iQueued) < 5000) iNow = iQueued; } catch (Exception) { }
        int iSameTick, iSameCount;
        bool bSeen = dKeyTick.TryGetValue(keyData, out iSameTick);
        if (!dKeyCount.TryGetValue(keyData, out iSameCount)) iSameCount = 0;
        int iGap = bSeen ? unchecked(iNow - iSameTick) : -1;
        bool bSameWindow = object.ReferenceEquals(oWindow, oWindowLast) || keyData == keyLast;
        // A KEY JAWS PASSES ON MAY LOOK HELD (kit 1.318.0): a key arrives with Windows' "was already down" mark, which also
        // marks a held key's repeats; the mark counts as a repeat only when the same key came less than 70 ms before.
        if (bAutoRepeat && !(bSeen && iGap >= 0 && iGap < 70)) {
            note("press: " + friendlyKey(keyData) + " was marked as a held key's repeat, " + iGap + " ms after its last press; counted as a press");
            bAutoRepeat = false;
        }
        if (bAutoRepeat) {
            iPressCount = 1;
        }
        else if (bSeen && bSameWindow && iGap > 0 && iGap <= Timing.multiPressMs()) {   // the kit's one window (kit 1.362.0)
            iPressCount = iSameCount + 1;
            if (keyLast != keyData) note("press: " + friendlyKey(keyData) + " is press " + iPressCount + ", " + iGap + " ms after its last, though " + friendlyKey(keyLast) + " came between");
        }
        else if (bSeen && iGap == 0 && keyLast == keyData) {
            iPressCount = iSameCount;   // the same message seen twice is one press
        }
        else {
            if (bSeen && iGap > 0 && iGap <= 1500 && (keyData & Keys.Modifiers) != Keys.None)
                note("press counted as a first press: " + friendlyKey(keyData) + ", " + iGap + " ms after its last ("
                     + Timing.multiPressWhy() + ")" + (bSameWindow ? "" : ", in another window"));
            iPressCount = 1;
        }
        dKeyTick[keyData] = iNow;
        dKeyCount[keyData] = iPressCount;
        keyLast = keyData;
        iTickLast = iNow;
        oWindowLast = oWindow;
        Say.iKeyPresses = iPressCount;   // Say spells a repeated line on a second press (kit 1.179.0)
        Say.iKeyPressTick = iNow;
        return iPressCount;
    }

    private static void note(string sText) {
        try { if (onPressNote != null) onPressNote(sText); else Log.line(sText); } catch (Exception) { }
    }

    // answer: what every Say command calls -- once ONE, TWO OR THREE PRESSES (kit
    // 1.73.8), the pattern NVDA's own reading commands use. NVDA's Report
    // Current Line speaks on one press, spells on two, and spells phonetically
    // on three; Read Window Title spells on two and copies on three. Homer
    // keeps one and two as NVDA does, and makes three show the answer in a
    // read-only window, where the screen reader can spell it phonetically,
    // review it and copy it -- so EdSharp's and HomerView's spelling on a
    // second press and DbDo's review window both survive. The first press
    // speaks the parts as separate utterances, at once; Escape closes the
    // window and returns to where you were.
    //
    // TWO PRESSES AT MOST (kit 1.176.0, 9 November 2026, Jamal's rule). The first press says everything. The second
    // depends on the answer: a short value -- one part, or a label and one part, of 40 characters or fewer after its
    // label -- is spelled, the value alone, not its label; anything longer is shown in the read-only window, where the
    // screen reader can review and spell it. A third press starts again. testSay heard the old second press spell
    // whole long answers, such as Say Database's full path, which no one can follow by ear.
    //
    // THE SAY-WORD, THEN THE ANSWER (kit 1.299.0, 26 November 2026, Jamal's pattern). The first press says the command's
    // word -- its name after "Say", as "Cell" for Say Cell, else the title the app passes -- as its own utterance, then
    // the answer as one or more utterances of their own; an answer's own label that repeats the word ("cell: 79") is
    // set aside, so the word is heard once. The second press does not say the word again: it spells the precise value
    // -- answerPrecise's, when the app gives one (FileDir's size in bytes, where the first press said "1 KB") -- or
    // shows a long one in the read-only window.
    public static bool answer(string sTitle, params string[] aParts) {
        return answerPrecise(sTitle, null, aParts);
    }

    // answerUnworded: answer's one-or-two-press pattern for a reading key that speaks no say-word first -- the
    // Narrator-style table keys, whose first press is the bare value as a screen reader's own table keys say it
    // (kit 1.313.0, 28 November 2026). DbDo's Row, Row Header and Cell Coordinates spoke through Say directly and so had
    // no second meaning: a second press said the same again, or nothing, where every Say key spells or shows. sTitle
    // names the window a long answer is shown in; sPrecise, when given, is what a second press spells or shows.
    private static bool bNoWord = false;
    public static bool answerUnworded(string sTitle, string sPrecise, params string[] aParts) {
        bNoWord = true;
        try { return answerPrecise(sTitle, sPrecise, aParts); }
        finally { bNoWord = false; }
    }

    public static bool answerPrecise(string sTitle, string sPrecise, params string[] aParts) {
        if (aParts == null) aParts = new string[0];
        string sWord = sayWord(sTitle);
        if (iPressCount == 2) {
            List<string> lsParts = new List<string>();
            foreach (string sPart in aParts) if (!string.IsNullOrEmpty(sPart) && sPart.Trim().Length > 0) lsParts.Add(sPart.Trim());
            string sValue = lsParts.Count == 1 ? lsParts[0] : (lsParts.Count == 2 && lsParts[0].EndsWith(":") ? lsParts[1] : "");
            if (lsParts.Count == 1) {
                int iColon = sValue.IndexOf(": ");
                if (iColon > 0) sValue = sValue.Substring(iColon + 2);
            }
            if (!string.IsNullOrEmpty(sPrecise)) sValue = sPrecise;
            if (sValue.Length > 0 && sValue.Length <= 40) Say.sayForced(spelled(sValue));
            else HelpDialog.show(Form.ActiveForm, sWord.Length > 0 ? sWord : sTitle, !string.IsNullOrEmpty(sPrecise) ? sPrecise : string.Join("\r\n", aParts));
            return true;
        }
        List<string> lsSay = new List<string>();
        if (sWord.Length > 0) lsSay.Add(sWord);
        bool bFirst = true;
        foreach (string sPart in aParts) {
            if (string.IsNullOrEmpty(sPart) || sPart.Trim().Length == 0) continue;
            string sSaid = sPart.Trim();
            if (bFirst && sWord.Length > 0) sSaid = withoutLabel(sSaid, sWord, sTitle);
            bFirst = false;
            if (sSaid.Length > 0) lsSay.Add(sSaid);
        }
        Say.say(lsSay.ToArray());
        return true;
    }

    // sayWord: the word a Say command speaks first -- the running command's name after "Say", else the title.
    public static string sayWord(string sTitle) {
        if (bNoWord) return "";
        string sName = (sRunningName ?? "").Replace("&", "").Trim();
        if (sName.EndsWith("...")) sName = sName.Substring(0, sName.Length - 3).Trim();
        if (sName.StartsWith("Say ", StringComparison.OrdinalIgnoreCase) && sName.Length > 4) return sName.Substring(4).Trim();
        string sWord = (sTitle ?? "").Trim();
        return string.Equals(sWord, "Information", StringComparison.OrdinalIgnoreCase) ? "" : sWord;   // a generic title is no word
    }

    // withoutLabel: an answer's first part without a leading "label:" that repeats the say-word or the title.
    private static string withoutLabel(string sPart, string sWord, string sTitle) {
        int iColon = sPart.IndexOf(':');
        if (iColon <= 0) return sPart;
        string sLabel = sPart.Substring(0, iColon).Trim();
        string sLastWord = sWord.IndexOf(' ') >= 0 ? sWord.Substring(sWord.LastIndexOf(' ') + 1) : sWord;
        if (string.Equals(sLabel, sWord, StringComparison.OrdinalIgnoreCase) || string.Equals(sLabel, sTitle ?? "", StringComparison.OrdinalIgnoreCase)
            || string.Equals(sLabel, sLastWord, StringComparison.OrdinalIgnoreCase))
            return sPart.Substring(iColon + 1).Trim();
        return sPart;
    }

    // spelled: text a screen reader reads one character at a time -- each
    // character followed by a space, and a space itself said as "space", so
    // "Fruit 3" is read "F r u i t space 3".
    public static string spelled(string sText) {
        if (string.IsNullOrEmpty(sText)) return "";
        StringBuilder sb = new StringBuilder();
        foreach (char ch in sText) {
            if (ch == '\r') continue;
            if (ch == ' ' || ch == '\t' || ch == '\n') sb.Append("space ");
            else { sb.Append(ch); sb.Append(' '); }
        }
        return sb.ToString().TrimEnd();
    }

    // ------------------------------------------------------------- again

    // The last input of an asking command (Go to, Jump, a search), kept per
    // window, so Alt plus the same letter can repeat it without asking. A
    // pair is registered by the app; none is assumed.
    private static Dictionary<string, string> dLastInput = new Dictionary<string, string>();
    private static Dictionary<object, string> dLastSearch = new Dictionary<object, string>();

    private static string inputKey(string sId, object oTarget) {
        int iTarget = oTarget == null ? 0 : System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(oTarget);
        return sId + "|" + iTarget.ToString();
    }

    public static bool rememberInput(string sId, object oTarget, string sValue) {
        dLastInput[inputKey(sId, oTarget)] = sValue == null ? "" : sValue;
        return true;
    }

    public static string recallInput(string sId, object oTarget) {
        string sValue;
        return dLastInput.TryGetValue(inputKey(sId, oTarget), out sValue) ? sValue : "";
    }

    // The search F3 and Shift+F3 repeat in a window: whichever registered
    // search ran last there. A command that is not a search never sets it.
    public static bool setLastSearch(object oTarget, string sSearchId) {
        if (oTarget != null) dLastSearch[oTarget] = sSearchId;
        return true;
    }

    public static string lastSearch(object oTarget) {
        string sId;
        return oTarget != null && dLastSearch.TryGetValue(oTarget, out sId) ? sId : "";
    }

    // forgetTarget: a window has closed; its repeat and search state go with it.
    public static bool forgetTarget(object oTarget) {
        if (oTarget == null) return false;
        dLastSearch.Remove(oTarget);
        string sSuffix = "|" + System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(oTarget).ToString();
        List<string> lsGone = new List<string>();
        foreach (string sKey in dLastInput.Keys) if (sKey.EndsWith(sSuffix)) lsGone.Add(sKey);
        foreach (string sKey in lsGone) dLastInput.Remove(sKey);
        if (object.ReferenceEquals(oWindowLast, oTarget)) oWindowLast = null;
        return true;
    }

    // ------------------------------------------------------------- typing in lists

    // A ListBox moves by the first letter only. This lets a person type the
    // start of an item -- "gra" for grapes -- within a second, as a ListView
    // and Windows Explorer allow.
    private static void attachTypeAhead(ListBox lb) {
        StringBuilder sbTyped = new StringBuilder();
        int[] aiLast = new int[] { 0 };
        lb.KeyPress += delegate(object oSender, KeyPressEventArgs evKey) {
            if (char.IsControl(evKey.KeyChar)) return;
            int iNow = Environment.TickCount;
            if (unchecked(iNow - aiLast[0]) > 1000) sbTyped.Length = 0;
            aiLast[0] = iNow;
            sbTyped.Append(evKey.KeyChar);
            string sTyped = sbTyped.ToString();
            int iCount = lb.Items.Count;
            if (iCount == 0) return;
            // One letter steps to the next match; a longer start stays put if
            // the current item still matches it.
            int iStart = lb.SelectedIndex < 0 ? 0 : lb.SelectedIndex + (sTyped.Length == 1 ? 1 : 0);
            for (int i = 0; i < iCount; i++) {
                int iTry = (iStart + i) % iCount;
                string sItem = ("" + lb.Items[iTry]).TrimStart();
                if (sItem.StartsWith(sTyped, StringComparison.CurrentCultureIgnoreCase)) {
                    lb.SelectedIndex = iTry;
                    break;
                }
            }
            evKey.Handled = true;
        };
    }

    // ------------------------------------------------------------- key names

    // parseKeys: "Shift+R or F2" -> two keys. Screen reader keys (JAWS+...,
    // NVDA+...) belong in the screen reader's own key map and are skipped
    // here; a key Windows has no code for is reported, not guessed.
    public static List<Keys> parseKeys(string sKeys, string sForName) {
        List<Keys> lsKeys = new List<Keys>();
        if (string.IsNullOrEmpty(sKeys)) return lsKeys;
        string[] aParts = sKeys.Split(new string[] { " or ", ", or ", "," }, StringSplitOptions.RemoveEmptyEntries);
        foreach (string sPart in aParts) {
            string sKey = sPart.Trim();
            if (sKey.Length == 0 || sKey.Equals("None", StringComparison.OrdinalIgnoreCase)) continue;
            if (sKey.IndexOf("JAWS", StringComparison.OrdinalIgnoreCase) >= 0
                || sKey.IndexOf("NVDA", StringComparison.OrdinalIgnoreCase) >= 0) continue;
            Keys k = (Keys)KeyName.toWinFormsKeys(sKey);
            if (k == Keys.None) {
                lsProblems.Add("The key " + sKey + " for " + sForName + " has no Windows code.");
                continue;
            }
            if (!lsKeys.Contains(k)) lsKeys.Add(k);
        }
        return lsKeys;
    }

    // friendlyKey: the Homer name of a key, from KeyName, the one table of
    // spellings -- taken from JAWS's own default.jkm: modifiers in
    // alphabetical order, Control spelled out, GraveAccent, Backslash,
    // SemiColon. Only a key KeyName has no name for is spelled here.
    public static string friendlyKey(Keys key) {
        string sName = KeyName.fromWinFormsKeys((int)key);
        if (sName.Length > 0) return sName;
        Keys keyBase = key & ~Keys.Modifiers;
        string sBase = baseKeyLabel(keyBase);
        if (sBase.Length == 0) return "";
        StringBuilder sb = new StringBuilder();
        if ((key & Keys.Alt) == Keys.Alt) sb.Append("Alt+");
        if ((key & Keys.Control) == Keys.Control) sb.Append("Control+");
        if ((key & Keys.Shift) == Keys.Shift) sb.Append("Shift+");
        sb.Append(sBase);
        return sb.ToString();
    }

    // baseKeyLabel: only the keys KeyName's table does not name.
    private static string baseKeyLabel(Keys keyBase) {
        if (keyBase == Keys.None) return "";
        if (keyBase >= Keys.NumPad0 && keyBase <= Keys.NumPad9) return "NumPad" + ((int)(keyBase - Keys.NumPad0)).ToString();
        switch (keyBase) {
            case Keys.OemBackslash: return "Backslash";
            case Keys.PrintScreen: return "PrintScreen";
            case Keys.CapsLock: return "CapsLock";
            case Keys.NumLock: return "NumLock";
            case Keys.Scroll: return "ScrollLock";
            case Keys.Clear: return "NumPad5";
            case Keys.Decimal: return "NumPadDelete";
        }
        return keyBase.ToString();
    }

    // ------------------------------------------------------------- owned keys

    // Keys that Windows or a screen reader takes before an app sees them, or
    // that mean one thing everywhere. The authoritative list, with each
    // entry's owner, context and allowed disposition, is the kit's
    // data\KeyOwnership.inix; scripts\checkKeys checks this table against it.
    // Only the entries that should stop a NEW binding are here: conventions
    // such as Control+C are kept by an app on purpose, and table or
    // laptop-layout keys are tested in their real control instead.
    private static readonly string[] aReserved = new string[] {
        "Alt+Escape|Windows: cycles windows",
        "Alt+Space|Windows: the window's system menu",
        "Alt+Dash|Windows: a document window's system menu",
        "Alt+Tab|Windows: switches apps",
        "Control+Escape|Windows: Start",
        "Control+Shift+Escape|Windows: Task Manager",
        "Control+Shift+0|Windows: a keyboard-layout hotkey on many machines with more than one language",
        "Alt+Delete|JAWS: Say Active Cursor -- override only through the app's JAWS allowlist",
        "Alt+Control+PageUp|JAWS: voice rate faster",
        "Alt+Control+PageDown|JAWS: voice rate slower",
        "Alt+Shift+UpArrow|JAWS: mouse up",
        "Alt+Shift+DownArrow|JAWS: mouse down",
        "Alt+Shift+LeftArrow|JAWS: mouse left",
        "Alt+Shift+RightArrow|JAWS: mouse right",
        "Shift+NumPad5|JAWS: says the current control's hotkey",
        "Control+Shift+F11|JAWS: system tray contents"
    };

    private static Dictionary<Keys, string> dReserved = null;

    // Keys an app overrides on purpose, through its JAWS key map allowlist.
    // Alt+Delete is the suite's (your ruling of 18 October 2026): the JAWS
    // default reports pixel coordinates, which mean nothing in a Homer list.
    public static List<Keys> lsAllowedOverrides = new List<Keys>(new Keys[] { Keys.Alt | Keys.Delete });

    public static string reservedReason(Keys k) {
        if (dReserved == null) {
            dReserved = new Dictionary<Keys, string>();
            foreach (string sEntry in aReserved) {
                string[] a = sEntry.Split('|');
                Keys kReserved = (Keys)KeyName.toWinFormsKeys(a[0]);
                if (kReserved != Keys.None) dReserved[kReserved] = a[1];
            }
        }
        string sWhy;
        return dReserved.TryGetValue(k, out sWhy) ? sWhy : "";
    }

    // jawsPassThroughLines: the [Common Keys] lines an app's .jkm needs so
    // that JAWS hands its allowlisted keys to the app.
    public static List<string> jawsPassThroughLines() {
        List<string> lsLines = new List<string>();
        foreach (Keys k in lsAllowedOverrides) {
            foreach (string sId in lsCommandOrder) {
                if (dCommands[sId].lsKeys.Contains(k)) {
                    lsLines.Add(friendlyKey(k) + "=TypeCurrentScriptKey");
                    break;
                }
            }
        }
        return lsLines;
    }

    // ------------------------------------------------------------- exports

    // exportInix: every command as the program actually declared it, for the
    // checker and the hotkey document. One section per command.
    public static bool exportInix(string sPath, string sAppName) {
        StringBuilder sb = new StringBuilder();
        sb.Append("; Commands exported by ").Append(sAppName).Append(" itself, ").Append(DateTime.Now.ToString("yyyy-MM-dd HH:mm")).Append("\r\n");
        sb.Append("; Written by KeyMap.exportInix; read by scripts\\checkKeys in the kit.\r\n\r\n");
        sb.Append("[Export]\r\napp=").Append(sAppName).Append("\r\nschema=1\r\n");
        foreach (string sId in lsCommandOrder) {
            Command c = dCommands[sId];
            sb.Append("\r\n[Command ").Append(c.sId).Append("]\r\n");
            sb.Append("name=").Append(c.sName).Append("\r\n");
            sb.Append("keys=").Append(c.keysText()).Append("\r\n");
            sb.Append("context=").Append(c.sContext).Append("\r\n");
            sb.Append("menu=").Append(c.sMenu).Append("\r\n");
            sb.Append("summary=").Append(c.sSummary.Replace("\r", " ").Replace("\n", " ")).Append("\r\n");
            if (c.sRepeat.Length > 0) sb.Append("repeat=").Append(c.sRepeat).Append("\r\n");
            if (c.bOpensDialog) sb.Append("opensDialog=yes\r\n");
        }
        if (lsProblems.Count > 0) {
            sb.Append("\r\n[Problems]\r\n");
            for (int i = 0; i < lsProblems.Count; i++) sb.Append("problem").Append((i + 1).ToString()).Append("=").Append(lsProblems[i]).Append("\r\n");
        }
        try {
            File.WriteAllText(sPath, sb.ToString(), new UTF8Encoding(true));
            return true;
        }
        catch (Exception oError) {
            Log.exception(oError);
            return false;
        }
    }

    // exportKeysPath: the file named after /exportkeys on this program's command line, or "" (kit 1.238.0,
    // 15 November 2026, the keyboard audit's Phase 1). DbDo, EdSharp and FileDir are not on the Homer frame, whose
    // runOrExport answered /exportkeys for the sample alone, so the suite's own apps could never show what they really
    // bind. Each now asks this before it becomes a single instance: an export must not be handed to a copy already
    // running, which would read "/exportkeys" as a file to open.
    public static string exportKeysPath() {
        string[] aArgs = Environment.GetCommandLineArgs();
        for (int i = 1; i < aArgs.Length - 1; i++) {
            string sSwitch = aArgs[i].ToLowerInvariant();
            if (sSwitch == "/exportkeys" || sSwitch == "-exportkeys" || sSwitch == "--exportkeys") return aArgs[i + 1];
        }
        return "";
    }

    // exportAndExit: when /exportkeys was given, write every command and key the program declared, as exportInix
    // does, and end the process -- 0 when the file was written, 1 when not -- before any window is shown. An app calls
    // it once its menus and keys are declared. Returns false, and does nothing, when no export was asked for.
    public static bool exportAndExit(string sAppName) {
        string sPath = exportKeysPath();
        if (sPath == "") return false;
        bool bWritten = exportInix(sPath, sAppName);
        Log.info("Exported " + lsCommandOrder.Count + " commands to " + sPath + (bWritten ? "" : " -- FAILED"));
        Environment.Exit(bWritten ? 0 : 1);
        return bWritten;
    }

    // hotkeySummary: command, keys and summary, one per line, sorted by name.
    public static string hotkeySummary() {
        List<Command> lsSorted = new List<Command>();
        foreach (string sId in lsCommandOrder) lsSorted.Add(dCommands[sId]);
        lsSorted.Sort(delegate(Command a, Command b) { return string.Compare(a.sName, b.sName, StringComparison.OrdinalIgnoreCase); });
        StringBuilder sb = new StringBuilder();
        foreach (Command c in lsSorted) {
            sb.Append(c.sName).Append(", ");
            sb.Append(c.lsKeys.Count > 0 ? c.keysText() : "no key");
            if (c.sContext != sAnywhere) sb.Append(" (").Append(c.sContext).Append(")");
            if (c.sSummary.Length > 0) sb.Append(": ").Append(c.sSummary);
            sb.Append("\r\n");
        }
        // Commands registered the old way, which have no Command record.
        foreach (KeyValuePair<string, Keys> kv in dCommandToKey) {
            if (dCommands.ContainsKey(toId(kv.Key))) continue;
            sb.Append(kv.Key).Append(", ").Append(kv.Value == Keys.None ? "no key" : friendlyKey(kv.Value));
            string sSummary = getSummary(kv.Key);
            if (sSummary.Length > 0) sb.Append(": ").Append(sSummary);
            sb.Append("\r\n");
        }
        return sb.ToString();
    }

    // ============================================================= the old members
    //
    // Kept for EdSharp and FileDir, which compile this file and call them
    // today. They write the same tables the new members read.

    public static Dictionary<string, Keys> dCommandToKey =
        new Dictionary<string, Keys>(StringComparer.OrdinalIgnoreCase);
    public static Dictionary<Keys, ToolStripMenuItem> dKeyToMenu =
        new Dictionary<Keys, ToolStripMenuItem>();
    public static Dictionary<ToolStripMenuItem, string> dMenuToCommand =
        new Dictionary<ToolStripMenuItem, string>();
    public static Dictionary<string, string> dCommandToSummary =
        new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
    public static Dictionary<string, string> dCommandToDescription =
        new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
    public static Dictionary<string, string> dCommandToContext =
        new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
    public static List<string> lsConflicts = new List<string>();

    // Key Describer mode: a key says what it would do instead of doing it.
    public static bool bKeyDescriber = false;

    public class KeyBinding {
        public Keys keyData;
        public string sCommand, sContext, sSummary, sDescription;
        public KeyBinding(string sContextIn, string sCommandIn, string sSummaryIn, string sDescriptionIn, Keys keyDataIn) {
            keyData = keyDataIn;
            sCommand = sCommandIn;
            sContext = string.IsNullOrEmpty(sContextIn) ? sGlobalContext : sContextIn;
            sSummary = sSummaryIn == null ? "" : sSummaryIn;
            sDescription = sDescriptionIn == null ? "" : sDescriptionIn;
        }
        public bool bUnbound { get { return keyData == Keys.None; } }
    }

    public static List<KeyBinding> lsExtraBindings = new List<KeyBinding>();

    public static void register(string sCommand, Keys keyData, ToolStripMenuItem menuItem, string sContext) {
        if (string.IsNullOrEmpty(sCommand)) return;
        dCommandToKey[sCommand] = keyData;
        if (menuItem != null) dMenuToCommand[menuItem] = sCommand;
        if (menuItem != null && keyData != Keys.None) {
            if (dKeyToMenu.ContainsKey(keyData)) { if (!lsConflicts.Contains(sCommand)) lsConflicts.Add(sCommand); }
            else dKeyToMenu[keyData] = menuItem;
        }
        dCommandToContext[sCommand] = string.IsNullOrEmpty(sContext) ? sGlobalContext : sContext;
    }

    public static void addBinding(KeyBinding binding) { if (binding != null) lsExtraBindings.Add(binding); }

    public static void setSummary(string sCommand, string sSummary) {
        if (string.IsNullOrEmpty(sCommand)) return;
        dCommandToSummary[sCommand] = sSummary == null ? "" : sSummary;
        Command c = commandById(toId(sCommand));
        if (c != null) c.sSummary = sSummary == null ? "" : sSummary;
    }

    public static string getSummary(string sCommand) {
        string sValue;
        if (sCommand != null && dCommandToSummary.TryGetValue(sCommand, out sValue)) return sValue;
        return "";
    }

    public static void setDescription(string sCommand, string sDescription) {
        if (string.IsNullOrEmpty(sCommand)) return;
        dCommandToDescription[sCommand] = sDescription == null ? "" : sDescription;
        Command c = commandById(toId(sCommand));
        if (c != null) c.sDescription = sDescription == null ? "" : sDescription;
    }

    public static string getDescription(string sCommand) {
        string sValue;
        if (sCommand != null && dCommandToDescription.TryGetValue(sCommand, out sValue)) return sValue;
        return "";
    }

    public static string getContext(string sCommand) {
        string sValue;
        if (sCommand != null && dCommandToContext.TryGetValue(sCommand, out sValue)) return sValue;
        return sGlobalContext;
    }

    public static Keys getKey(string sCommand) {
        Keys keyData;
        if (sCommand != null && dCommandToKey.TryGetValue(sCommand, out keyData)) return keyData;
        return Keys.None;
    }

    public static string commandForKey(Keys keyData) {
        ToolStripMenuItem menuItem;
        if (dKeyToMenu.TryGetValue(keyData, out menuItem)) {
            string sCommand;
            if (dMenuToCommand.TryGetValue(menuItem, out sCommand)) return sCommand;
        }
        Command c = findCommand(sAnywhere, keyData);
        return c == null ? "" : c.sName;
    }

    public static List<KeyBinding> bindings() {
        List<KeyBinding> lsRows = new List<KeyBinding>();
        foreach (KeyValuePair<string, Keys> pair in dCommandToKey)
            lsRows.Add(new KeyBinding(getContext(pair.Key), pair.Key, getSummary(pair.Key), getDescription(pair.Key), pair.Value));
        foreach (KeyBinding binding in lsExtraBindings) lsRows.Add(binding);
        return lsRows;
    }

    public static List<string> commands() { return new List<string>(dCommandToKey.Keys); }
}

} // namespace Homer (KeyMap.cs)
