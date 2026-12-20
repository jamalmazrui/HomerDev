// Lbc.cs -- portable Layout-By-Code dialog classes (LbcTextBox, LbcForm,
// HelpDialog, LbcDialog), shared source between EdSharp and DbDuo. Build it
// alongside the main source (csc ... EdSharp.cs Lbc.cs). Enhancements made in
// either project (e.g. addCheckListBox, the multi-select CheckedListBox adder)
// belong here so they port by copying this one file.
//
// PORTABILITY: the only external dependency is a Say class exposing
// say(...) / sayForced(...), which both EdSharp and DbDuo already provide.
// To move this file to DbDuo, change the single namespace line below to
// DbDuo's namespace; nothing else here is project-specific.

using System.Windows.Automation.Provider;
using Microsoft.Win32;
using System;
using System.Collections;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.Collections.Specialized;
using System.ComponentModel;
using System.Data;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Web;
using System.Windows.Forms;

namespace Homer {

public class LbcTextBox : TextBox
{
    // Tip: focus tip spoken by Shift+F1; set by the Lbc adders.
    public string Tip = "";

    // lsLookupValues: opt-in F4 / Alt+DownArrow pick list. When an
    // editor assigns the valid values for this control's table+field
    // pair (from the builtin defs table, e.g. maps.kind or
    // projects.kind), F4 opens an alphabetical pick list and replaces
    // the text with the chosen value -- the same pattern the multi-
    // field edit dialog offers, now available in any single Lbc text
    // line. Null or empty means no pick list for this control.
    public List<string> lsLookupValues = null;

    // ----- Text-control extra keys (HomerLbc_40 heritage) -----
    // Every Lbc text field gets this family of screen-reader
    // conveniences by being an LbcTextBox -- nothing is wired per
    // control, so a convenience added here reaches them all at once
    // (the modern replacement for HomerLbc's shared-handler + flag).
    // Copy takes the line WITHOUT its break (text payload); Cut and
    // Delete Line take the line WITH its break (removing the row),
    // then speak the line the caret lands on.
    //   Control+A        Select All          (ProcessCmdKey)
    //   Control+Shift+A  Unselect All        (ProcessCmdKey)
    //   Control+C        Copy: selection, else current line
    //   Alt+C            Copy Append: clipboard + selection-or-line
    //   Control+X        Cut: selection, else current line
    //   Alt+X            Cut Append: clipboard + what Cut removed
    //   Control+D        Delete Line (no clipboard)
    //   F8 / Shift+F8    Start / Complete Selection
    //   Control+F8       Copy All
    //   Alt+F8           Read All
    //   Alt+Y            Say Yield: line and character counts
    //   Alt+Apostrophe   Say Clipboard
    //   Shift+F1         Focus Tip
    //   Shift+F5         Run at Cursor: start the selection or the chunk at
    //                    the cursor (LbcRun, in LbcForm.ProcessCmdKey)
    // showLookupPick: open an alphabetical pick list of lsLookupValues
    // and, on OK, replace the text with the chosen value. Mirrors the
    // edit dialog's pickLookupValue so the F4 behavior is identical,
    // but is self-contained on the control so any single Lbc text line
    // can offer it just by assigning lsLookupValues.
    private void showLookupPick()
    {
        if (lsLookupValues == null || lsLookupValues.Count == 0) return;
        try
        {
            List<string> lsAlpha = new List<string>(lsLookupValues);
            lsAlpha.Sort(StringComparer.OrdinalIgnoreCase);   // pick list in alpha order
            using (LbcDialog dlgPick = new LbcDialog("Pick value", FindForm()))
            {
                ListBox lbPick = dlgPick.addListBox("Choose a value:", lsAlpha, Text);
                if (!string.Equals(dlgPick.runWithButtons(new string[] { "OK", "Cancel" }),
                        "OK", StringComparison.OrdinalIgnoreCase)) return;
                if (lbPick.SelectedItem == null) return;
                if (ReadOnly) { Say.say("Read-only"); return; }
                Text = lbPick.SelectedItem.ToString();
                SelectionStart = TextLength;
                SelectionLength = 0;
                Say.say(Text);
            }
        }
        catch (Exception exPick)
        { try { System.Diagnostics.Debug.WriteLine("showLookupPick failed: " + exPick.Message); } catch { } }
    }

    // Control+A / Control+Shift+A use ProcessCmdKey so they fire even
    // in multi-line and read-only boxes; the rest use OnKeyDown.
    protected override bool ProcessCmdKey(ref Message msg, Keys keyData)
    {
        if (keyData == (Keys.Control | Keys.A))
        { SelectAll(); Say.say("Selected all"); return true; }
        if (keyData == (Keys.Control | Keys.Shift | Keys.A))
        { SelectionLength = 0; Say.say("Selection cleared"); return true; }
        return base.ProcessCmdKey(ref msg, keyData);
    }

    protected override void OnKeyDown(KeyEventArgs evArgs)
    {
        base.OnKeyDown(evArgs);
        if (evArgs.Handled) return;
        int iLength;
        int iStart;
        string sLine;
        Keys key = evArgs.KeyData;
        // THE DIALOG'S ACCESS KEY COMES FIRST HERE TOO (kit 1.258.0, 18 November 2026). In every launch app Alt+C is
        // Choose output directory, but in the Source paths box it also appended the line to the clipboard, and said
        // so, before the button took it. An Alt+letter that a control of this window shows as its access key now goes
        // to that control alone, as LbcForm already rules for app keys; Alt+C, Alt+X and Alt+Y keep their text-box
        // meaning wherever no control claims the letter.
        if ((key & Keys.Modifiers) == Keys.Alt && FindForm() != null && LbcForm.ownsMnemonic(FindForm(), (char) (key & Keys.KeyCode))) return;

        if ((key == Keys.F4 || key == (Keys.Alt | Keys.Down))
            && lsLookupValues != null && lsLookupValues.Count > 0)
        {
            evArgs.Handled = true;
            evArgs.SuppressKeyPress = true;
            showLookupPick();
        }
        else if (key == (Keys.Control | Keys.C))
        {
            if (SelectionLength > 0) return;   // normal copy proceeds
            sLine = currentLineText();
            setClipboard(sLine);
            Say.say(sLine.Length == 0 ? "Copied blank line" : "Copied line");
        }
        else if (key == (Keys.Alt | Keys.C))
        {
            sLine = (SelectionLength > 0) ? SelectedText : currentLineText();
            setClipboard(clipboardJoin(sLine));
            Say.say("Appended to clipboard");
        }
        else if (key == (Keys.Control | Keys.X))
        {
            if (ReadOnly) { Say.say("Read-only"); return; }
            if (SelectionLength > 0) return;   // normal cut proceeds
            lineBounds(true, out iStart, out iLength);
            Select(iStart, iLength);
            Cut();
            SelectionStart = iStart;
            SelectionLength = 0;
            sayLanding();
        }
        else if (key == (Keys.Alt | Keys.X))
        {
            if (ReadOnly) { Say.say("Read-only"); return; }
            string sPrior = clipboardJoin("");
            if (SelectionLength == 0)
            {
                lineBounds(true, out iStart, out iLength);
                Select(iStart, iLength);
            }
            else iStart = SelectionStart;
            Cut();
            string sCut = "";
            try { sCut = Clipboard.GetText(); } catch { }
            setClipboard(sPrior + sCut);
            SelectionStart = iStart;
            SelectionLength = 0;
            sayLanding();
        }
        else if (key == (Keys.Control | Keys.D))
        {
            if (ReadOnly) { Say.say("Read-only"); return; }
            lineBounds(true, out iStart, out iLength);
            Text = Text.Remove(iStart, iLength);
            SelectionStart = Math.Min(iStart, TextLength);
            SelectionLength = 0;
            sayLanding();
        }
        else if (key == Keys.F8)
        {
            int iAnchor = SelectionStart + SelectionLength;
            Tag = iAnchor;
            Say.say("Start selection" + (iAnchor < TextLength ? " at " + Text[iAnchor] : ""));
        }
        else if (key == (Keys.Shift | Keys.F8))
        {
            if (!(Tag is int)) { Say.say("No selection start; press F8 first"); return; }
            int iAnchor2 = (int)Tag;
            int iCaret = SelectionStart + SelectionLength;
            Select(Math.Min(iAnchor2, iCaret), Math.Abs(iCaret - iAnchor2));
            Say.say(SelectionLength + (SelectionLength == 1 ? " character" : " characters"));
        }
        else if (key == (Keys.Control | Keys.F8))
        {
            setClipboard(Text);
            Say.say("Copied all");
        }
        else if (key == (Keys.Alt | Keys.F8))
        {
            Say.say(TextLength == 0 ? "Blank" : Text);
        }
        else if (key == (Keys.Alt | Keys.Y))
        {
            int iLines = Multiline ? Lines.Length : 1;
            Say.say(iLines + (iLines == 1 ? " line, " : " lines, ")
                + TextLength + (TextLength == 1 ? " character" : " characters"));
        }
        else if (key == (Keys.Alt | Keys.OemQuotes))
        {
            string sClip = "";
            try { sClip = Clipboard.GetText(); } catch { }
            Say.say(sClip.Length == 0 ? "Clipboard empty" : sClip);
        }
        else if (key == (Keys.Shift | Keys.F1))
        {
            // ONE SENTENCE, FROM ONE LOOKUP (2 November 2026): the same answer
            // every Lbc control gives, from configs\Hints.inix or the tip.
            string sTipNow = Tip;
            LbcHints.answer(FindForm(), "Shift+F1", "What This Does", LbcHints.allLevels(delegate(int iLevel) { return LbcHints.hintFor(this, sTipNow, iLevel); }));
        }
        // Homer structured-text line operations, active only in
        // multiline fields (notes, tags). Each acts on the selected
        // lines, or all lines when there is no selection. Keys are
        // the original Homer editor bindings. These mutate text, so
        // they no-op (with a spoken note) on read-only fields.
        else if (Multiline && key == (Keys.Alt | Keys.Shift | Keys.O))   applyLineOp(sortLines,    "Sorted");
        else if (Multiline && key == (Keys.Alt | Keys.Shift | Keys.Z))   applyLineOp(reverseLines, "Reversed");
        else if (Multiline && key == (Keys.Alt | Keys.Shift | Keys.K))   applyLineOp(uniqueLines,  "Kept unique,");
        else if (Multiline && key == (Keys.Alt | Keys.Shift | Keys.N))   applyLineOp(numberLines,  "Numbered");
        else if (Multiline && key == (Keys.Control | Keys.Shift | Keys.Enter)) applyLineOp(trimBlanks, "Trimmed");
        else return;

        evArgs.Handled = true;
        evArgs.SuppressKeyPress = true;
    }

    // applyLineOp: run a line transform over the selected lines, or
    // all lines when nothing is selected, replacing the text in
    // place (undoable) and speaking the resulting line count.
    private void applyLineOp(Func<string, string> op, string sVerb)
    {
        if (ReadOnly) { Say.say("Read-only"); return; }
        if (SelectionLength == 0) SelectAll();
        string sOut = op(SelectedText);
        SelectedText = sOut;
        int iLines = (sOut.Length == 0) ? 0 : sOut.Split('\n').Length;
        Say.say(sVerb + " " + iLines + (iLines == 1 ? " line" : " lines"));
    }

    // Line-transform helpers (pure). splitTextLines normalizes any
    // line-break flavor to a list; joinTextLines re-emits CRLF.
    private static List<string> splitTextLines(string sText)
    {
        List<string> lsLines = new List<string>();
        foreach (string sLine in sText.Replace("\r\n", "\n").Replace("\r", "\n").Split('\n'))
            lsLines.Add(sLine);
        return lsLines;
    }
    private static string joinTextLines(List<string> lsLines)
    {
        return string.Join("\r\n", lsLines.ToArray());
    }
    private static string sortLines(string sText)
    {
        List<string> lsLines = splitTextLines(sText);
        lsLines.Sort(StringComparer.OrdinalIgnoreCase);
        return joinTextLines(lsLines);
    }
    private static string reverseLines(string sText)
    {
        List<string> lsLines = splitTextLines(sText);
        lsLines.Reverse();
        return joinTextLines(lsLines);
    }
    private static string uniqueLines(string sText)
    {
        List<string> lsOut = new List<string>();
        HashSet<string> hSeen = new HashSet<string>();
        foreach (string sLine in splitTextLines(sText))
            if (hSeen.Add(sLine)) lsOut.Add(sLine);
        return joinTextLines(lsOut);
    }
    private static string trimBlanks(string sText)
    {
        List<string> lsOut = new List<string>();
        int iBlankRun = 0;
        foreach (string sLine in splitTextLines(sText))
        {
            string sTrim = sLine.Trim();
            if (sTrim.Length == 0)
            {
                iBlankRun++;
                if (iBlankRun <= 2) lsOut.Add("");
            }
            else { iBlankRun = 0; lsOut.Add(sTrim); }
        }
        return joinTextLines(lsOut);
    }
    private static string numberLines(string sText)
    {
        List<string> lsOut = new List<string>();
        int iNum = 0;
        foreach (string sLine in splitTextLines(sText))
        {
            iNum++;
            lsOut.Add(iNum + ". " + sLine);
        }
        return joinTextLines(lsOut);
    }

    // lineBounds: start index and length of the caret's line.
    // bIncludeBreak picks the Cut/Delete flavor (line plus its
    // terminator) versus the Copy flavor (text only).
    private bool lineBounds(bool bIncludeBreak, out int iStart, out int iLength)
    {
        int iEnd;
        int iIndex = SelectionStart + SelectionLength;
        int iRow = GetLineFromCharIndex(iIndex);
        iStart = GetFirstCharIndexFromLine(iRow);
        iEnd = GetFirstCharIndexFromLine(iRow + 1);
        if (iEnd <= 0) iEnd = TextLength;
        else if (!bIncludeBreak) iEnd--;
        if (iStart < 0) iStart = 0;
        iLength = iEnd - iStart;
        if (iLength < 0) iLength = 0;
        return true;
    }

    private string currentLineText()
    {
        int iLength;
        int iStart;
        lineBounds(false, out iStart, out iLength);
        return Text.Substring(iStart, iLength).TrimEnd('\r', '\n');
    }

    private void sayLanding()
    {
        string sLine = currentLineText();
        Say.say(sLine.Length == 0 ? "Blank" : sLine);
    }

    // clipboardJoin / setClipboard: shared by the text conveniences
    // here and by the Lbc list-box copy keys; static so both call
    // them without duplicating the bodies.
    internal static string clipboardJoin(string sAddition)
    {
        string sText = "";
        try { sText = Clipboard.GetText(); } catch { }
        if (sText.Length > 0 && !sText.EndsWith("\n")) sText += "\r\n";
        return sText + sAddition;
    }

    internal static bool setClipboard(string sText)
    {
        try { Clipboard.SetText(sText.Length == 0 ? " " : sText); return true; }
        catch { return false; }
    }
}

// =====================================================================
// LbcForm: shared base for every Lbc dialog. Adds Control+Enter as
// a universal "press OK" accelerator so the user can accept a dialog
// from anywhere in it without tabbing to the OK button -- notably in
// the sort-order dialog, where Enter on the Fields list does Add (not
// OK). The OK button is located by its DialogResult (preferred) or an
// "OK" label, deliberately NOT via the form's AcceptButton: some Lbc
// dialogs point AcceptButton at a different default (e.g. Add) while
// focus sits on a listbox, so AcceptButton is not a reliable handle
// for "OK". If no OK button is found, Control+Enter falls through
// untouched.
// LbcTrackBar: a slider that says what its value MEANS.
//
// A plain TrackBar reports its position to a screen reader as a percentage of
// its own range, which is almost never the number on the label: a rate of 100
// on a scale of 25 to 400 is announced as "20", and a volume of 70 out of 130
// as "53". Both are true of the slider and useless to the listener.
//
// valueText turns the value into the words the label promised -- "100 percent",
// "3 minutes" -- and the accessible object hands those to the reader instead.
public class LbcTrackBar : TrackBar
{
    public Func<int, string> valueText;

    protected override AccessibleObject CreateAccessibilityInstance()
    {
        return new LbcTrackBarAccessibleObject(this);
    }

    private class LbcTrackBarAccessibleObject : Control.ControlAccessibleObject
    {
        private LbcTrackBar bar;

        public LbcTrackBarAccessibleObject(LbcTrackBar barOwner) : base(barOwner)
        {
            bar = barOwner;
        }

        public override AccessibleRole Role { get { return AccessibleRole.Slider; } }

        public override string Value
        {
            get
            {
                try
                {
                    if (bar.valueText != null) return bar.valueText(bar.Value);
                    return bar.Value.ToString(System.Globalization.CultureInfo.InvariantCulture);
                }
                catch (Exception) { return ""; }
            }
        }
    }
}

public class LbcForm : Form
{
    // bHintsHandled: set by LbcDialog, which answers Shift+F1 itself with each control's own tip; a plain form built
    // on LbcForm -- an app's own dialog class -- leaves it false and LbcForm answers Shift+F1 (6 November 2026).
    public bool bHintsHandled = false;

    // commandKey: a key the dialog claims before any control sees it. Set it to
    // a function that returns true when it has dealt with the key.
    //
    // KeyPreview and a KeyDown handler are not always enough. A key a control
    // considers its own -- and a key Windows treats as a system or toggle key,
    // Scroll Lock among them -- can be swallowed before KeyDown is raised.
    // ProcessCmdKey runs ahead of all of that. This is also what DbDo and
    // EdSharp do with their own keys.
    public Func<Keys, bool> commandKey;

    // dialogKey: the dialog's own keys -- jump, keywords, filter -- claimed in
    // the same place, and for the same reason.
    public Func<Keys, bool> dialogKey;

    // WHERE AM I IN EVERY LBC WINDOW (5 November 2026). Alt+Shift+Slash was LbcDialog's alone, so a window built on
    // LbcForm directly -- DbDo's list pickers, its filter and command pickers, its error window -- could not answer it.
    // Now LbcForm answers it: through whereAmIText when the window belongs to an LbcDialog, which sets it to its own,
    // fuller Where Am I; otherwise by itself -- once the window, the control with focus, its value and place; twice
    // every control; three times the keys.
    public Func<Control, int, string> whereAmIText;

    public string whereAmIHere(Control ctlFocus, int iLevel)
    {
        List<Control> lControls = new List<Control>();
        collectTabStops(this, lControls);
        lControls.Sort(delegate(Control a, Control b) { return a.TabIndex.CompareTo(b.TabIndex); });
        string sTitle = (Text ?? "").Trim();
        if (iLevel >= 3)
            return sTitle + " keys: Tab and Shift+Tab move between the controls, and an underlined letter with Alt goes straight to one; "
                + "Enter presses the button with focus; Escape closes; Shift+F1 says what a control does; Control+Slash says where you are; pressed twice, either shows what it said in a window.";
        if (iLevel == 2)
        {
            List<string> lParts = new List<string>();
            foreach (Control ctl in lControls) lParts.Add(controlSaid(ctl));
            return sTitle + ", " + lControls.Count + (lControls.Count == 1 ? " control: " : " controls: ") + string.Join("; ", lParts.ToArray()) + ".";
        }
        string sSaid = (sTitle.Length > 0 ? sTitle : "This") + " window.";
        if (ctlFocus != null)
        {
            sSaid += " On " + controlSaid(ctlFocus);
            int iAt = lControls.IndexOf(ctlFocus);
            if (iAt >= 0) sSaid += ", " + (iAt + 1) + " of " + lControls.Count;
            sSaid += ".";
        }
        return sSaid;
    }

    private static void collectTabStops(Control ctlParent, List<Control> lOut)
    {
        foreach (Control ctl in ctlParent.Controls)
        {
            if (ctl.Visible && ctl.TabStop && ctl.CanSelect && !(ctl is Label)) lOut.Add(ctl);
            collectTabStops(ctl, lOut);
        }
    }

    private static string controlSaid(Control ctl)
    {
        string sName = LbcHints.plainName(!string.IsNullOrEmpty(ctl.AccessibleName) ? ctl.AccessibleName : (ctl is Button || ctl is CheckBox || ctl is RadioButton ? ctl.Text : ""));
        string sRole = LbcHints.roleOf(ctl), sValue = LbcHints.valueOf(ctl);
        return ((sName.Length > 0 ? sName + " " : "") + sRole + (sValue.Length > 0 ? ", " + sValue : "")).Trim();
    }

    // ownsMnemonic: whether a visible, enabled control under ctlRoot shows chKey as its access key.
    public static bool ownsMnemonic(Control ctlRoot, char chKey)
    {
        if (!char.IsLetterOrDigit(chKey)) return false;
        foreach (Control ctl in ctlRoot.Controls)
        {
            if (!ctl.Visible || !ctl.Enabled) continue;
            if (!string.IsNullOrEmpty(ctl.Text) && Control.IsMnemonic(chKey, ctl.Text)) return true;
            if (ctl.HasChildren && ownsMnemonic(ctl, chKey)) return true;
        }
        return false;
    }

    protected override bool ProcessCmdKey(ref Message msg, Keys keyData)
    {
        // WHERE AM I IS CONTROL+SLASH (kit 1.171.0, 9 November 2026), fewer keys than Alt+Shift+Slash: the first press
        // says everything -- the window, the control with focus, every control, the keys -- and a second press shows
        // it in a window to review.
        if (keyData == (Keys.Control | Keys.OemQuestion))
        {
            Control ctlNow = ActiveControl;
            while (ctlNow is ContainerControl && ((ContainerControl) ctlNow).ActiveControl != null) ctlNow = ((ContainerControl) ctlNow).ActiveControl;
            Control ctlFocus = ctlNow;
            string sAll = LbcHints.allLevels(delegate(int iLevel) {
                try { return whereAmIText != null ? whereAmIText(ctlFocus, iLevel) : whereAmIHere(ctlFocus, iLevel); }
                catch (Exception) { return whereAmIHere(ctlFocus, iLevel); }
            });
            return LbcHints.answer(this, "Control+Slash", "Where Am I", sAll);
        }
        // SHIFT+F1 ON ANY LBCFORM (6 November 2026): Alt+Shift+Slash worked on every form built on LbcForm, but Shift+F1
        // only in LbcDialog's own dialogs and text boxes, so an app's own dialog classes said nothing. The focused
        // control's hint comes from Hints.inix, or its own description, as in every Lbc dialog.
        if (keyData == (Keys.Shift | Keys.F1) && !bHintsHandled)
        {
            Control ctlHint = ActiveControl;
            while (ctlHint is ContainerControl && ((ContainerControl) ctlHint).ActiveControl != null) ctlHint = ((ContainerControl) ctlHint).ActiveControl;
            Control ctlFor = ctlHint ?? (Control) this;
            string sHint = LbcHints.allLevels(delegate(int iLevel) { return LbcHints.hintFor(ctlFor, "", iLevel); });
            return LbcHints.answer(this, "Shift+F1", "What This Does", sHint);
        }
        // A DIALOG'S OWN ACCESS KEY COMES FIRST (6 November 2026, a regression Jamal found in FileDir). FileDir binds
        // Alt+Y to Yield Files, and app commands were tried before the dialog's controls, so Alt+Y in "Create it?"
        // ran Yield Files instead of pressing Yes. Now an Alt+letter or Alt+digit that a visible, enabled control of
        // this dialog shows as its access key goes to that control, in every Homer app; any other key goes on as before.
        if ((keyData & Keys.Modifiers) == Keys.Alt && ownsMnemonic(this, (char) (keyData & Keys.KeyCode)))
            return base.ProcessCmdKey(ref msg, keyData);
        // RUN AT CURSOR ON SHIFT+F5 IN EVERY LBC TEXT BOX (kit 1.412.0, 7 December 2026, Jamal: "I want Shift+F5 to be an
        // Lbc hotkey for run-at-cursor, like in EdSharp, but implemented generally"). In a text box with focus, the
        // selection, or else the run of characters at the cursor, is started as EdSharp's Run at Cursor starts it: a web
        // address, an email address, a file or a folder. It comes before an app's own commands, so no app key takes
        // Shift+F5 inside a dialog; outside a text box Shift+F5 goes on as before.
        if (keyData == (Keys.Shift | Keys.F5))
        {
            Control ctlRun = ActiveControl;
            while (ctlRun is ContainerControl && ((ContainerControl) ctlRun).ActiveControl != null) ctlRun = ((ContainerControl) ctlRun).ActiveControl;
            TextBoxBase tbRun = ctlRun as TextBoxBase;
            if (tbRun != null)
            {
                LbcRun.atCursor(tbRun.SelectedText, tbRun.Text, tbRun.SelectionStart);
                return true;
            }
        }
        if (commandKey != null)
        {
            try { if (commandKey(keyData)) return true; }
            catch (Exception) { }
        }
        if (dialogKey != null)
        {
            try { if (dialogKey(keyData)) return true; }
            catch (Exception) { }
        }
        if (keyData == (Keys.Control | Keys.Enter))
        {
            Button btnOk = findButton(this, true);   // by DialogResult.OK
            if (btnOk == null) btnOk = findButton(this, false); // by "OK" label
            if (btnOk != null) { btnOk.PerformClick(); return true; }
        }
        return base.ProcessCmdKey(ref msg, keyData);
    }

    private static Button findButton(Control parent, bool bByDialogResult)
    {
        foreach (Control c in parent.Controls)
        {
            Button btn = c as Button;
            if (btn != null)
            {
                if (bByDialogResult)
                {
                    if (btn.DialogResult == DialogResult.OK) return btn;
                }
                else if (btn.Text != null
                    && btn.Text.Replace("&", "").Trim().Equals("OK", StringComparison.OrdinalIgnoreCase))
                    return btn;
            }
            Button nested = findButton(c, bByDialogResult);
            if (nested != null) return nested;
        }
        return null;
    }
}

// =====================================================================
public static class HelpDialog
{
    public static void show(IWin32Window owner, string sTitle, string sText)
    {
        using (Form dlg = new LbcForm())
        {
            // The caption IS the accessible name of a Form; setting AccessibleName
            // to the same text makes a screen reader announce the title twice.
            dlg.Text = sTitle;
            dlg.StartPosition = FormStartPosition.CenterParent;
            dlg.ClientSize = new Size(720, 540);
            dlg.MinimumSize = new Size(400, 300);
            dlg.FormBorderStyle = FormBorderStyle.Sizable;
            dlg.MaximizeBox = true;
            dlg.MinimizeBox = false;
            dlg.ShowInTaskbar = false;
            dlg.KeyPreview = true;

            LbcTextBox tb = new LbcTextBox();
            tb.Multiline = true;
            tb.ReadOnly = true;
            tb.ScrollBars = ScrollBars.Vertical;
            tb.WordWrap = true;
            tb.Font = new Font(FontFamily.GenericMonospace, 10f);
            tb.Text = sText;
            tb.TabIndex = 0;
            tb.SelectionStart = 0;
            tb.SelectionLength = 0;
            tb.Size = new Size(dlg.ClientSize.Width - 20, dlg.ClientSize.Height - 50);
            tb.Location = new Point(10, 10);
            tb.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right | AnchorStyles.Bottom;

            Button btnClose = new Button();
            btnClose.Text = "OK";
                        btnClose.DialogResult = DialogResult.OK;
            btnClose.Size = new Size(90, 28);
            btnClose.Anchor = AnchorStyles.Bottom | AnchorStyles.Right;
            btnClose.Location = new Point(dlg.ClientSize.Width - 100, dlg.ClientSize.Height - 38);
            btnClose.UseVisualStyleBackColor = true;
            btnClose.TabIndex = 1;

            dlg.Controls.Add(tb);
            dlg.Controls.Add(btnClose);
            dlg.AcceptButton = btnClose;
            dlg.CancelButton = btnClose;
            dlg.ActiveControl = tb;

            dlg.ShowDialog(owner);
        }
    }

    // showRecordView: the Show view's read-only record display
    // with view-cycle and record-navigation keys. Returns a
    // verdict the caller's loop acts on:
    //   0  closed (Escape / OK)            -> list
    //   1  F6 (forward in the cycle)       -> list (show is last)
    //   2  Shift+F6 (back in the cycle)    -> form
    //   3  Control+PageDown                -> next record
    //   4  Control+PageUp                  -> previous record
    // Separate from show() so help text and query results keep
    // their plain read-only dialog without these keys.
    public static int showRecordView(IWin32Window owner, string sTitle, string sText)
    {
        int iVerdict = 0;
        using (Form dlg = new LbcForm())
        {
            // The caption IS the accessible name of a Form; setting AccessibleName
            // to the same text makes a screen reader announce the title twice.
            dlg.Text = sTitle;
            dlg.StartPosition = FormStartPosition.CenterParent;
            dlg.ClientSize = new Size(720, 540);
            dlg.MinimumSize = new Size(400, 300);
            dlg.FormBorderStyle = FormBorderStyle.Sizable;
            dlg.MaximizeBox = true; dlg.MinimizeBox = false;
            dlg.ShowInTaskbar = false; dlg.KeyPreview = true;

            TextBox tb = new TextBox();
            tb.Multiline = true; tb.ReadOnly = true;
            tb.ScrollBars = ScrollBars.Vertical; tb.WordWrap = true;
            tb.Font = new Font(FontFamily.GenericMonospace, 10f);
            tb.Text = sText;
            tb.TabIndex = 0; tb.SelectionStart = 0; tb.SelectionLength = 0;
            tb.Size = new Size(dlg.ClientSize.Width - 20, dlg.ClientSize.Height - 50);
            tb.Location = new Point(10, 10);
            tb.Anchor = AnchorStyles.Top | AnchorStyles.Left | AnchorStyles.Right | AnchorStyles.Bottom;

            Button btnClose = new Button();
            btnClose.Text = "OK";             btnClose.DialogResult = DialogResult.OK;
            btnClose.Size = new Size(90, 28);
            btnClose.Anchor = AnchorStyles.Bottom | AnchorStyles.Right;
            btnClose.Location = new Point(dlg.ClientSize.Width - 100, dlg.ClientSize.Height - 38);
            btnClose.UseVisualStyleBackColor = true; btnClose.TabIndex = 1;

            dlg.KeyDown += delegate(object o, KeyEventArgs ev)
            {
                int v = 0;
                if (ev.KeyData == Keys.F6) v = 1;
                else if (ev.KeyData == (Keys.Shift | Keys.F6)) v = 2;
                else if (ev.KeyData == (Keys.Control | Keys.PageDown)) v = 3;
                else if (ev.KeyData == (Keys.Control | Keys.PageUp)) v = 4;
                else return;
                iVerdict = v;
                ev.Handled = true; ev.SuppressKeyPress = true;
                dlg.DialogResult = DialogResult.OK;
                dlg.Close();
            };

            dlg.Controls.Add(tb);
            dlg.Controls.Add(btnClose);
            dlg.AcceptButton = btnClose;
            dlg.CancelButton = btnClose;
            dlg.ActiveControl = tb;
            dlg.ShowDialog(owner);
        }
        return iVerdict;
    }
}

// =====================================================================
// LbcDialog: "Layout by Code" dialog builder.
//
// A reusable WinForms dialog that callers build by adding one
// control at a time. Each add* method appends a labeled row
// to a vertical stack, returns the inner editing control, and
// wires its accessible name from the label so screen readers
// announce the field correctly when the user tabs into it.
//
// After adding all controls, the caller invokes runOkCancel()
// which appends an OK/Cancel button band, shows the dialog
// modally, and returns true on OK. The caller then reads the
// final values directly from the control references it kept.
//
// Borrowed pattern from Jamal Mazrui's Layout by Code system
// (LbC), which exists in C#, Python, AutoIt, and JScript .NET
// versions and codifies the practice of laying out screen-
// reader-friendly dialogs by composing simple "add this
// control" calls in sequence rather than using a designer file.
//
// Features carried over from HomerLbc (the mature JScript .NET
// implementation):
//   - Focus tips: each add* method takes an optional tip string;
//     when the user tabs into the control, the tip appears in
//     a status bar at the bottom of the dialog. Screen readers
//     announce status-bar changes, so the tip is read aloud
//     without forcing a popup. Tips replace tooltip popups,
//     which JAWS often suppresses.
//   - Name-based widget lookup: every control is registered in
//     a Widgets dictionary keyed by an auto-generated name
//     (<Kind>_<CleanedLabel>) so callers can retrieve controls
//     by string name as well as by reference. Useful for
//     handlers that get the sender but not the original ref,
//     and for generic walkers (import/export, validation).
//   - Memo-vs-AcceptButton coordination: while focus is on a
//     multi-line TextBox (added via addTextMemo / addMemoBox),
//     the form's AcceptButton is temporarily cleared so Enter
//     inserts a newline instead of submitting; on LostFocus
//     the AcceptButton is restored. This is the Homer LbC
//     convention -- it lets memo editing feel natural while
//     still letting Enter submit from single-line fields.
//
// Conventions:
//   - Each labeled control gets a Label above it (not beside).
//     Uniform vertical rhythm, label-then-control reading order.
//   - The label text passes through unchanged (caller may
//     include '&' for mnemonic letters); the control's
//     AccessibleName strips '&' and trailing ':'.
//   - TabIndex is assigned in add order. WinForms Labels are
//     non-focusable and naturally skipped during tab traversal.
//   - The dialog auto-sizes its height to its contents up to
//     a cap; AutoScroll engages above the cap.
//   - Two naming patterns coexist: bare-control adders (addLabel,
//     addTextBox, addCheckBox) and labeled-control adders that
//     mirror Homer LbC (addInputBox, addMemoBox, addPickBox,
//     addComboPickBox). The labeled variants are aliases that
//     emit a Label first and then call the bare adder.
//
// Typical usage:
//
//   LbcDialog dlg = new LbcDialog("Configuration", this);
//   TextBox   tbMode = dlg.addInputBox("UI mode", "both", "How EdSharp launches");
//   CheckBox  cbBeep = dlg.addCheckBox("Beep on errors", true, "Audible cue on failure");
//   TextBox   tbNote = dlg.addMemoBox("Startup note", "", "Free-form text shown at launch");
//   if (dlg.runOkCancel())
//   {
//       string sMode = tbMode.Text;
//       bool   bBeep = cbBeep.Checked;
//       string sNote = tbNote.Text;
//       // ... persist or apply
//   }
//
//   // Or look up by name later:
//   TextBox tbAgain = dlg.getTextBox("TextBox_UI_mode");
// =====================================================================
// LbcMenuItem: a menu item whose accessible name carries its shortcut, and whose
// access letter is still reported.
//
// WHY. A screen reader reads a menu item's name, and the shortcut a sighted user
// sees at the right-hand edge is not part of that name. Programs that want the
// shortcut spoken have set AccessibleName to "Open Database   Control+O" -- and
// replacing the name hides the item's access letter, so the reader falls back
// to announcing the first letter instead, which often does not work. Leaving the
// name alone keeps the letter and loses the shortcut. Both are needed: the key is
// the fast way in, and a flat Homer menu is worth only as much as the keys a
// person can recall from it.
//
// So this item keeps its Text as written, with its ampersand, and answers the
// screen reader itself: the name is the caption plus the shortcut, and the
// keyboard shortcut is the access letter taken from the caption. Used for items
// that run a command. A submenu keeps the stock item, which announces itself as a
// submenu.
public class LbcMenuItem : ToolStripMenuItem
{
    public LbcMenuItem(string sText) : base(sText)
    {
        this.AccessibleRole = AccessibleRole.MenuItem;
    }

    protected override AccessibleObject CreateAccessibilityInstance()
    {
        return new LbcMenuItemAccessibleObject(this);
    }

    public class LbcMenuItemAccessibleObject : ToolStripItem.ToolStripItemAccessibleObject
    {
        private readonly LbcMenuItem oOwner;

        public LbcMenuItemAccessibleObject(LbcMenuItem oItem) : base(oItem)
        {
            oOwner = oItem;
        }

        public override string Name
        {
            get
            {
                string sText = (oOwner.Text ?? "").Replace("&&", "\u0001").Replace("&", "").Replace("\u0001", "&");
                if (sText.EndsWith("...")) sText = sText.Substring(0, sText.Length - 3).TrimEnd();
                string sKeys = oOwner.ShortcutKeyDisplayString;
                return string.IsNullOrEmpty(sKeys) ? sText : sText + "   " + sKeys;
            }
        }

        public override string KeyboardShortcut
        {
            get
            {
                System.Text.RegularExpressions.Match oMatch =
                    System.Text.RegularExpressions.Regex.Match(oOwner.Text ?? "", "&([^&])");
                return oMatch.Success ? oMatch.Groups[1].Value.ToUpperInvariant() : "";
            }
        }

        public override AccessibleStates State
        {
            get
            {
                AccessibleStates iState = base.State;
                if (oOwner.Checked) iState |= AccessibleStates.Checked;
                return iState;
            }
        }
    }
}

// LBCHINTS: WHAT THE CONTROL WITH FOCUS DOES, IN ONE SENTENCE (2 November 2026).
//
// Shift+F1 in any Lbc dialog says it. F1 lists every control with its full
// description and F7 picks one by name; Shift+F1 answers the narrower question
// a person asks halfway through a dialog -- "what does this button do?" -- in
// one sentence, without leaving the control. It came from Select Columns in
// DbDo, whose buttons Default, Main, Standard and All were forgotten between
// one visit and the next.
//
// THE HINTS LIVE IN configs\Hints.inix, shipped with the app and copied to the
// person's own configs on first use, so they can be read, edited and translated
// without touching code:
//
//   [Select Columns]                  the dialog's title, as its window shows it
//   Main fields = Shows the fields about the table's subject, hiding url, tags and the rest.
//   Search (Button) = ...             the kind in parentheses, only when two
//                                     controls of one dialog share a name
//   [All dialogs]                     names that mean the same everywhere
//
// A control with no hint written falls back to the first sentence of the tip it
// was given in code, and a control with neither says its name and kind, so
// Shift+F1 never answers with silence.
public static class LbcHints
{
    private static readonly Dictionary<Control, string[]> dNames = new Dictionary<Control, string[]>();
    // A HINT GIVEN BY THE CODE (17 November 2026): a button whose name carries a count, such as "Marked items (12)", can
    // have no line in Hints.inix of its own, so the dialog that makes it gives the hint itself, and Shift+F1 says it.
    private static readonly Dictionary<Control, string> dOwnHints = new Dictionary<Control, string>();
    public static void setHint(Control ctl, string sHint)
    {
        if (ctl == null || string.IsNullOrEmpty(sHint)) return;
        lock (dOwnHints) { dOwnHints[ctl] = sHint; }
    }
    private static readonly HashSet<string> setReported = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

    // The plain name and the kind of each control, kept as Lbc registers it.
    public static void register(Control ctl, string sKind, string sLabel)
    {
        if (ctl == null) return;
        string sPlain = plainName(sLabel);
        lock (dNames) { dNames[ctl] = new string[] { sPlain, sKind ?? "" }; }
        checkWords(sKind, sPlain);
    }

    public static string plainName(string sLabel)
    {
        string sPlain = (sLabel ?? "").Replace("&", "").Trim();
        while (sPlain.EndsWith(":") || sPlain.EndsWith("...") || sPlain.EndsWith(".")) sPlain = sPlain.TrimEnd(':', '.').Trim();
        return sPlain;
    }

    // TWO WORDS OR MORE (2 November 2026, a guideline on trial in DbDo): a name
    // of one word tells less than a name of two -- "Main" against "Main fields".
    // OK, Cancel, Help and Close are exempt, being the same in every dialog. A
    // name of one word is logged once per run, so a build's log lists what is
    // left to rename; nothing refuses it.
    private static void checkWords(string sKind, string sPlain)
    {
        if (sPlain.Length == 0) return;
        if (sPlain.Split(new char[] { ' ' }, StringSplitOptions.RemoveEmptyEntries).Length >= 2) return;
        foreach (string sExempt in new string[] { "OK", "Cancel", "Help", "Close" })
            if (string.Equals(sPlain, sExempt, StringComparison.OrdinalIgnoreCase)) return;
        string sKey = (sKind ?? "") + ":" + sPlain;
        lock (setReported) { if (!setReported.Add(sKey)) return; }
        try { Homer.Log.info("Two-word names: the " + (sKind ?? "control") + " named \"" + sPlain + "\" has one word"); } catch { }
    }

    private static string hintsFile()
    {
        // Found without Homer.Paths, which not every app that compiles Lbc has: the
        // person's own copy first (%LOCALAPPDATA%\<app>\configs), where an edited
        // hint wins, then the one shipped beside the program or one folder up.
        try
        {
            string sApp = System.IO.Path.GetFileNameWithoutExtension(Application.ExecutablePath);
            string sStart = Application.StartupPath;
            string sParent = System.IO.Path.GetDirectoryName(sStart) ?? sStart;
            foreach (string sFolder in new string[] {
                System.IO.Path.Combine(Homer.Paths.localAppData(), sApp),
                sStart, sParent })
            {
                string sTry = System.IO.Path.Combine(System.IO.Path.Combine(sFolder, "configs"), "Hints.inix");
                if (System.IO.File.Exists(sTry)) return sTry;
            }
        }
        catch { }
        return "";
    }

    // The one sentence: the dialog's own hint, then the shared one, then the
    // first sentence of the tip, then the name and kind.
    public static string sentenceFor(Control ctl, string sTip)
    {
        string sOwnHint;
        lock (dOwnHints) { if (ctl != null && dOwnHints.TryGetValue(ctl, out sOwnHint)) return sOwnHint; }
        string sPlain = "", sKind = "";
        string[] aName;
        lock (dNames) { if (ctl != null && dNames.TryGetValue(ctl, out aName)) { sPlain = aName[0]; sKind = aName[1]; } }
        if (sPlain.Length == 0 && ctl != null) sPlain = plainName(ctl.AccessibleName ?? ctl.Text ?? "");
        string sDialog = "";
        // A MAIN WINDOW'S HINTS (kit 1.182.0, 10 November 2026). A main window's title changes with what it shows -- a
        // table, a folder, a document -- and its list or text box often has no lasting name, so Shift+F1 there said "No
        // hint is written for it yet". A window that is an MDI frame or child also looks in the section [Main window],
        // and every section is also asked for the control's accessibility role, as "role List" or "role Text".
        string sMain = "";
        string sRole = "";
        try
        {
            Form frm = ctl == null ? null : ctl.FindForm();
            if (frm != null)
            {
                sDialog = (frm.Text ?? "").Trim();
                if (frm.IsMdiContainer || frm.MdiParent != null) sMain = "Main window";
            }
            if (ctl != null) sRole = "role " + ctl.AccessibilityObject.Role.ToString();
        }
        catch { }
        string sFile = hintsFile();
        if (sFile.Length > 0 && System.IO.File.Exists(sFile) && (sPlain.Length > 0 || sRole.Length > 0))
        {
            // A SECTION MAY NAME ANOTHER (kit 1.363.0, 3 December 2026): "See = Filter Records" in [And Condition] makes a
            // dialog that offers the same buttons under another title find their hints in one place, not a copy.
            string sSee = "";
            try { if (sDialog.Length > 0) sSee = (InixCodec.readValue(sFile, sDialog, "See", "") ?? "").Trim(); } catch { }
            foreach (string sSection in new string[] { sDialog, sSee, sMain, "All dialogs" })
            {
                if (sSection.Length == 0) continue;
                foreach (string sKey in new string[] { sPlain + " (" + sKind + ")", sPlain, sRole })
                {
                    if (sKey.Length == 0 || sKey == " ()") continue;
                    string sHint = "";
                    try { sHint = InixCodec.readValue(sFile, sSection, sKey, ""); } catch { }
                    if (!string.IsNullOrEmpty(sHint)) return sHint.Trim();
                }
            }
        }
        string sFirst = firstSentence(sTip);
        if (sFirst.Length > 0) return sFirst;
        if (sPlain.Length > 0) return sPlain + (sKind.Length > 0 ? ", " + sKind.ToLowerInvariant() : "") + ". No hint is written for it yet.";
        return "No hint for this control.";
    }

    public static string firstSentence(string sText)
    {
        string sAll = (sText ?? "").Trim();
        if (sAll.Length == 0) return "";
        int iEnd = -1;
        for (int i = 0; i < sAll.Length - 1; i++)
            if ((sAll[i] == '.' || sAll[i] == '?' || sAll[i] == '!') && char.IsWhiteSpace(sAll[i + 1])) { iEnd = i; break; }
        return iEnd < 0 ? sAll : sAll.Substring(0, iEnd + 1);
    }

    // PRESSED ONCE, TWICE, THREE TIMES (3 November 2026). Shift+F1 and Alt+Shift+Slash both answer more the
    // more often they are pressed in a row, as JAWS's own keys do. ONE WINDOW (kit 1.362.0): a press within the kit's
    // double-press window (Timing.multiPressMs, the same as every other key) of the last press of the same key counts
    // as the next, timed from when Windows queued the key; this was 1.2 seconds of its own, timed when handled.
    private static string sLastKey = "";
    private static int iTickLast = 0;
    private static int iCount;
    public static int pressCount(string sKey)
    {
        int iNow = Timing.pressTick();
        int iGap = unchecked(iNow - iTickLast);
        if (sKey == sLastKey && iGap >= 0 && iGap <= Timing.multiPressMs()) iCount = Math.Min(iCount + 1, 2);
        else iCount = 1;
        sLastKey = sKey; iTickLast = iNow;
        return iCount;
    }

    // A dialog's summaryScript is run by the app's own evaluator, when it registers one: DbDo registers its
    // JScript .NET evaluator, so Lbc itself needs no reference to Microsoft.JScript. The script sees $title,
    // $focus, $value and $count as strings and returns a sentence.
    public static Func<string, Dictionary<string, string>, string> scriptEvaluator;

    public static string roleOf(Control ctl)
    {
        if (ctl is Button) return "button";
        if (ctl is CheckedListBox) return "check list";
        if (ctl is CheckBox) return "check box";
        if (ctl is RadioButton) return "radio button";
        if (ctl is ListBox) return "list";
        if (ctl is ComboBox) return "combo box";
        if (ctl is TrackBar) return "slider";
        TextBox tb = ctl as TextBox;
        if (tb != null) return tb.Multiline ? "multi-line edit" : "edit";
        if (ctl is Label) return "text";
        return ctl == null ? "" : ctl.GetType().Name.ToLowerInvariant();
    }

    // What a control holds now, in a few words: a value, a choice, a state.
    public static string valueOf(Control ctl)
    {
        if (ctl == null) return "";
        string sState = ctl.Enabled ? "" : "unavailable";
        CheckedListBox clb = ctl as CheckedListBox;
        if (clb != null) return join(clb.CheckedItems.Count + " of " + clb.Items.Count + " checked", sState);
        CheckBox cb = ctl as CheckBox;
        if (cb != null) return join(cb.Checked ? "checked" : "not checked", sState);
        RadioButton rb = ctl as RadioButton;
        if (rb != null) return join(rb.Checked ? "selected" : "not selected", sState);
        ListBox lb = ctl as ListBox;
        if (lb != null)
            return join(lb.SelectedIndex < 0 ? "nothing selected, " + lb.Items.Count + (lb.Items.Count == 1 ? " item" : " items")
                : brief(Convert.ToString(lb.SelectedItem)) + ", " + (lb.SelectedIndex + 1) + " of " + lb.Items.Count, sState);
        ComboBox combo = ctl as ComboBox;
        if (combo != null) return join(combo.Text.Length == 0 ? "blank" : brief(combo.Text), sState);
        TrackBar bar = ctl as TrackBar;
        if (bar != null) return join(bar.Value.ToString(), sState);
        TextBox tb = ctl as TextBox;
        if (tb != null)
        {
            string sText = tb.Text.Length == 0 ? "blank" : brief(tb.Text);
            if (tb.Multiline && tb.Lines.Length > 1) sText += ", " + tb.Lines.Length + " lines";
            return join(sText, tb.ReadOnly ? join("read only", sState) : sState);
        }
        return sState;
    }

    private static string join(string sOne, string sTwo)
    {
        if (string.IsNullOrEmpty(sOne)) return sTwo ?? "";
        if (string.IsNullOrEmpty(sTwo)) return sOne;
        return sOne + ", " + sTwo;
    }

    private static string brief(string sText)
    {
        string sOne = System.Text.RegularExpressions.Regex.Replace(sText ?? "", @"\s+", " ").Trim();
        return sOne.Length <= 80 ? sOne : sOne.Substring(0, 77) + "...";
    }

    // The keys that work in a control, by its kind: Shift+F1 pressed three times.
    public static string keysFor(Control ctl)
    {
        if (ctl is Button) return "Space or Enter presses it.";
        if (ctl is CheckedListBox) return "Arrows move, Space marks or unmarks, and a letter jumps to an item that starts with it.";
        if (ctl is CheckBox) return "Space marks or unmarks it.";
        if (ctl is RadioButton) return "Arrows choose among the group.";
        if (ctl is ListBox) return "Arrows move, Home and End go to the first and last, a letter jumps, Control+J jumps by name, Control+F filters and F3 finds the next.";
        if (ctl is ComboBox) return "Alt+Down Arrow opens the choices, arrows move among them, and typing chooses one.";
        if (ctl is TrackBar) return "Arrows move by one step, Page Up and Page Down by more, Home and End to the ends.";
        TextBox tb = ctl as TextBox;
        if (tb != null) return tb.Multiline
            ? "Type to edit; Enter starts a new line, Control+Home and Control+End go to the top and bottom, and Alt+F8 says it all."
            : "Type to edit; Alt+F8 says it all, and Control+Enter presses the dialog's default button.";
        return "Tab moves on.";
    }

    // A HINT FOR EACH ITEM OF A LIST (3 November 2026): Shift+F1 on a list says the hint for the item selected,
    // such as a table's description in a list of tables, before anything said about the list itself.
    //
    // EVERY PICK LIST, EVERY HOMER APP (kit 1.436.0, 10 December 2026). Jamal: "enhance the Shift+F1 in all Homer apps
    // so that, if keyboard focus is on an item in a listbox, like a pick list of values, the hint gives information about
    // that specific item ... a single sentence summary of the current view item, helping the user decide whether to open
    // it." The dictionary of 3 November reached only the lists DbDo filled by hand. Now a hint for the item with focus
    // comes from, in turn:
    //   1. the list's own hints, by the item's text (setItemHints), as before;
    //   2. the list's describer (setItemDescriber), asked only when Shift+F1 is pressed, so a hint that costs a query or
    //      a look at the disk is paid for only when wanted -- pick, listDialog and pickValue take one from any caller;
    //   3. the app's describer (appItemDescriber), given the dialog's title, the list's name and the item, so an app can
    //      describe the items of every list it shows from one place;
    //   4. the item itself, when it is the path of a file or folder that exists: what it is, its size or how many items
    //      it holds, and when it changed -- so a list of folders or files says something useful with no code at all.
    // ListBox, CheckedListBox, ComboBox and ListView are all read. The hint is one sentence; the keys of the list are not
    // added after it, since the question asked is about the item.
    private static readonly Dictionary<Control, Dictionary<string, string>> dItemHints = new Dictionary<Control, Dictionary<string, string>>();
    private static readonly Dictionary<Control, Func<string, string>> dItemDescribers = new Dictionary<Control, Func<string, string>>();
    public static Func<string, string, string, string> appItemDescriber;
    public static void setItemHints(Control ctl, Dictionary<string, string> dHints)
    {
        if (ctl == null) return;
        lock (dItemHints) { if (dHints == null || dHints.Count == 0) dItemHints.Remove(ctl); else dItemHints[ctl] = dHints; }
    }
    public static void setItemDescriber(Control ctl, Func<string, string> fDescribe)
    {
        if (ctl == null) return;
        lock (dItemDescribers) { if (fDescribe == null) dItemDescribers.Remove(ctl); else dItemDescribers[ctl] = fDescribe; }
    }

    // The text of the item with focus in a list of any kind, or "" when the control is not a list or nothing is chosen.
    public static string focusedItem(Control ctl)
    {
        try
        {
            ListBox lb = ctl as ListBox;
            if (lb != null) return lb.SelectedItem == null ? "" : (lb.GetItemText(lb.SelectedItem) ?? "");
            ComboBox combo = ctl as ComboBox;
            if (combo != null) return combo.Text ?? "";
            ListView lv = ctl as ListView;
            if (lv != null)
            {
                ListViewItem item = lv.FocusedItem;
                if (item == null && lv.SelectedItems.Count > 0) item = lv.SelectedItems[0];
                return item == null ? "" : (item.Text ?? "");
            }
        }
        catch (Exception) { }
        return "";
    }

    public static string itemHint(Control ctl)
    {
        if (!(ctl is ListControl) && !(ctl is ListView)) return "";
        string sItem = focusedItem(ctl);
        if (sItem.Length == 0) return "";
        Dictionary<string, string> dHints;
        string sHint;
        lock (dItemHints) { if (!dItemHints.TryGetValue(ctl, out dHints)) dHints = null; }
        if (dHints != null && dHints.TryGetValue(sItem, out sHint) && !string.IsNullOrEmpty(sHint)) return sHint.Trim();
        Func<string, string> fDescribe;
        lock (dItemDescribers) { if (!dItemDescribers.TryGetValue(ctl, out fDescribe)) fDescribe = null; }
        if (fDescribe != null)
        {
            try { sHint = (fDescribe(sItem) ?? "").Trim(); if (sHint.Length > 0) return sHint; }
            catch (Exception exDescribe) { try { Homer.Log.info("Item hint: the list's describer failed for \"" + sItem + "\": " + exDescribe.Message); } catch { } }
        }
        if (appItemDescriber != null)
        {
            try
            {
                Form frm = ctl.FindForm();
                string sName = "";
                string[] aName;
                lock (dNames) { if (dNames.TryGetValue(ctl, out aName)) sName = aName[0]; }
                sHint = (appItemDescriber(frm == null ? "" : (frm.Text ?? ""), sName, sItem) ?? "").Trim();
                if (sHint.Length > 0) return sHint;
            }
            catch (Exception exApp) { try { Homer.Log.info("Item hint: the app's describer failed for \"" + sItem + "\": " + exApp.Message); } catch { } }
        }
        return pathHint(sItem);
    }

    // pathHint: one sentence about a file or folder that exists, or "" for anything else. A folder says how many folders
    // and files it holds; a file its size; both when they last changed. Nothing is said for a path that is not there.
    public static string pathHint(string sItem)
    {
        try
        {
            string sDrive = driveHint(sItem);
            if (sDrive.Length > 0) return sDrive;
            string sPath = (sItem ?? "").Trim().Trim('"');
            if (sPath.Length < 3 || sPath.IndexOfAny(System.IO.Path.GetInvalidPathChars()) >= 0) return "";
            if (!(sPath.Length > 2 && sPath[1] == ':') && !sPath.StartsWith("\\\\")) return "";
            if (System.IO.Directory.Exists(sPath))
            {
                System.IO.DirectoryInfo di = new System.IO.DirectoryInfo(sPath);
                int iFolders = 0, iFiles = 0;
                try { iFolders = di.GetDirectories().Length; iFiles = di.GetFiles().Length; } catch (Exception) { }
                return "Folder with " + countNoun(iFolders, "folder", "folders") + " and " + countNoun(iFiles, "file", "files")
                    + ", changed " + di.LastWriteTime.ToString("d MMMM yyyy") + ".";
            }
            if (System.IO.File.Exists(sPath))
            {
                System.IO.FileInfo fi = new System.IO.FileInfo(sPath);
                return "File, " + sizeText(fi.Length) + ", changed " + fi.LastWriteTime.ToString("d MMMM yyyy") + ".";
            }
        }
        catch (Exception) { }
        return "";
    }

    // driveHint (kit 1.441.0): a drive named by its letter, alone, with a colon or a backslash, or followed by a tab and more
    // (FileDir's drive list says "C<tab>Fixed<tab>Windows"): its kind, label, free space, size and file system, or "".
    public static string driveHint(string sItem)
    {
        try
        {
            System.Text.RegularExpressions.Match m = System.Text.RegularExpressions.Regex.Match(sItem ?? "", @"^\s*([A-Za-z])(:\\?|:)?(\t.*)?\s*$");
            if (!m.Success) return "";
            System.IO.DriveInfo di = null;
            foreach (System.IO.DriveInfo oDrive in System.IO.DriveInfo.GetDrives())
                if (oDrive.Name.StartsWith(m.Groups[1].Value, StringComparison.OrdinalIgnoreCase)) { di = oDrive; break; }
            if (di == null) return "";   // a letter that is no drive here: some other list's item
            string sKind = di.DriveType == System.IO.DriveType.Fixed ? "Fixed drive" : di.DriveType == System.IO.DriveType.Removable ? "Removable drive"
                : di.DriveType == System.IO.DriveType.Network ? "Network drive" : di.DriveType == System.IO.DriveType.CDRom ? "Disc drive"
                : di.DriveType == System.IO.DriveType.Ram ? "Memory drive" : "Drive";
            if (!di.IsReady) return sKind + ", not ready.";
            string sLabel = (di.VolumeLabel ?? "").Trim();
            return sKind + (sLabel.Length > 0 ? " " + sLabel : "") + ", " + sizeText(di.AvailableFreeSpace) + " free of " + sizeText(di.TotalSize)
                + ", " + di.DriveFormat + ".";
        }
        catch (Exception) { return ""; }
    }

    // verbHint (kit 1.441.0, moved from FileDir so EdSharp's Context Menu says the same): what an action on a file's
    // context menu does, for the verbs Windows commonly offers, and a plain sentence for any other.
    public static string verbHint(string sVerb)
    {
        string sPlain = (sVerb ?? "").Replace("&", "").Replace("...", "").Trim();
        switch (sPlain.ToLowerInvariant())
        {
            case "open": return "Opens the file with the program Windows uses for its type.";
            case "edit": return "Opens the file for editing, in the program Windows uses to edit its type.";
            case "print": return "Prints the file on your default printer.";
            case "printto": return "Prints the file on a printer you choose.";
            case "runas": return "Runs the program as administrator, after Windows asks you to allow it.";
            case "runasuser": return "Runs the program as another user, after asking for that user's name and password.";
            case "openwith": case "open with": return "Opens the file with a program you choose from a list.";
            case "openas": return "Opens the file as another type.";
            case "play": return "Plays the file in the program Windows uses for its type.";
            case "preview": return "Shows the file in a viewer without opening it for editing.";
            case "properties": return "Opens Windows' Properties dialog for the file.";
            case "find": return "Searches in the folder.";
            case "explore": return "Opens the folder in File Explorer.";
        }
        return sPlain.Length == 0 ? "" : "Runs the " + sPlain + " action that Windows offers for this file's type.";
    }

    // sendToHint (kit 1.441.0): an item of the Send To menu, which FileDir and EdSharp both offer.
    public static string sendToHint(string sItem)
    {
        return string.IsNullOrEmpty(sItem) ? "" : "Sends the file to " + sItem + ", a shortcut in your Send To folder.";
    }

    // valuesHint (kit 1.441.0): a describer for a list that shows names but stands for paths, such as recent files shown by
    // file name: the item shown is found among the names, and its path is described. A name shown twice is described by
    // its first path.
    // THE WHOLE PATH FIRST (kit 1.454.0, 12 December 2026, Jamal: "for the recent-files/folders commands of Homer Suite,
    // just list the base name (root.ext) but enable Shift+F1 to say the full path"). The list says only the name, so
    // Shift+F1 says where it is before what it is: "C:\Docs\Report.md. File, 12 KB, changed 3 December 2026."
    public static Func<string, string> valuesHint(IList<string> lsShown, IList<string> lsValues)
    {
        Dictionary<string, string> dValues = new Dictionary<string, string>(StringComparer.Ordinal);
        if (lsShown != null && lsValues != null)
            for (int i = 0; i < Math.Min(lsShown.Count, lsValues.Count); i++)
                if (lsShown[i] != null && !dValues.ContainsKey(lsShown[i])) dValues[lsShown[i]] = lsValues[i] ?? "";
        return delegate(string sItem) {
            string sValue;
            if (!dValues.TryGetValue(sItem ?? "", out sValue) || string.IsNullOrEmpty(sValue)) return "";
            string sAbout = pathHint(sValue);
            return sValue.TrimEnd('.') + "." + (sAbout.Length > 0 ? " " + sAbout : "");
        };
    }

    private static string countNoun(int iCount, string sOne, string sMany)
    {
        return iCount.ToString("N0") + " " + (iCount == 1 ? sOne : sMany);
    }

    private static string sizeText(long iBytes)
    {
        if (iBytes < 1024) return countNoun((int) iBytes, "byte", "bytes");
        if (iBytes < 1024L * 1024L) return (iBytes / 1024.0).ToString("0.#") + " KB";
        if (iBytes < 1024L * 1024L * 1024L) return (iBytes / (1024.0 * 1024.0)).ToString("0.#") + " MB";
        return (iBytes / (1024.0 * 1024.0 * 1024.0)).ToString("0.##") + " GB";
    }

    // Shift+F1: once, one sentence; twice, the whole description; three times, the keys.
    public static string hintFor(Control ctl, string sTip, int iLevel)
    {
        // An item's hint is the whole answer (kit 1.436.0): one sentence about the item, not the list's keys after it.
        string sItem = itemHint(ctl);
        if (sItem.Length > 0) return iLevel == 1 ? sItem : "";
        if (iLevel >= 3) return keysFor(ctl);
        if (iLevel == 2)
        {
            string sAll = (sTip ?? "").Trim();
            return sAll.Length > 0 ? sAll : sentenceFor(ctl, sTip);
        }
        return sentenceFor(ctl, sTip);
    }

    // ALL OF IT AT ONCE, THEN A WINDOW (kit 1.171.0, 9 November 2026). Jamal's rule for Shift+F1 and Control+Slash:
    // the first press reads everything -- he stops speech with Control when he has heard enough -- and a second
    // press shows the same text in a read-only window to review; there is no third press. allLevels gathers what
    // the three presses used to say, dropping a level already contained in what was gathered.
    public static string allLevels(Func<int, string> fText)
    {
        List<string> lsParts = new List<string>();
        for (int iLevel = 1; iLevel <= 3; iLevel++)
        {
            string sPart = "";
            try { sPart = (fText(iLevel) ?? "").Trim(); }
            catch (Exception) { sPart = ""; }
            if (sPart.Length == 0) continue;
            bool bKnown = false;
            for (int i = 0; i < lsParts.Count; i++)
            {
                if (lsParts[i].Contains(sPart)) { bKnown = true; break; }
                if (sPart.Contains(lsParts[i])) { lsParts[i] = sPart; bKnown = true; break; }
            }
            if (!bKnown) lsParts.Add(sPart);
        }
        return string.Join(" ", lsParts.ToArray());
    }

    // answer: speak sText on the first press of sKey; on a second press within the repeat time, show it in a
    // read-only window titled sTitle, where it can be reviewed line by line.
    public static bool answer(IWin32Window owner, string sKey, string sTitle, string sText)
    {
        int iCount = pressCount(sKey);
        if (string.IsNullOrEmpty(sText)) return true;
        // DETAILS IN MARKDOWN (kit 1.469.0, 13 December 2026): a hint may carry a summary and then details written in
        // Markdown, such as a command's passage from the app's guide. The marks are never spoken: the first press says
        // it all as plain text, and the second shows it with its paragraphs, headings and list items each on a line.
        if (iCount >= 2) HelpDialog.show(owner, sTitle, readableMarkdown(sText, false));
        else Say.sayForced(readableMarkdown(sText, true));
        return true;
    }

    // readableMarkdown: Markdown as a person reads it, its marks gone -- heading signs, list bullets, emphasis, code
    // ticks, heading identifiers and tags -- and a link or picture as its words. bSpeech joins the lines into one text
    // to say; otherwise each heading, paragraph and list item keeps a line of its own, with a blank line between
    // paragraphs. Text with no Markdown marks comes back as it was.
    public static string readableMarkdown(string sText, bool bSpeech)
    {
        string s = (sText ?? "").Replace("\r\n", "\n").Replace("\r", "\n");
        if (!System.Text.RegularExpressions.Regex.IsMatch(s, @"\*\*|\]\(|`|(^|\n)\s{0,3}(#{1,6}\s|[-*+]\s|\d+\.\s)|\{#"))
            return sText;
        List<string> lsLines = new List<string>();
        foreach (string sRaw in s.Split('\n'))
        {
            string sLine = sRaw.TrimEnd();
            sLine = System.Text.RegularExpressions.Regex.Replace(sLine, @"^\s{0,3}#{1,6}\s+", "");
            sLine = System.Text.RegularExpressions.Regex.Replace(sLine, @"\s*\{#[^}]*\}\s*$", "");
            sLine = System.Text.RegularExpressions.Regex.Replace(sLine, @"^(\s*)[-*+]\s+", "$1");
            sLine = System.Text.RegularExpressions.Regex.Replace(sLine, @"!?\[([^\]]*)\]\([^)]*\)", "$1");
            sLine = System.Text.RegularExpressions.Regex.Replace(sLine, @"<[^>]+>", "");
            sLine = sLine.Replace("**", "").Replace("__", "").Replace("`", "");
            sLine = System.Text.RegularExpressions.Regex.Replace(sLine, @"(?<![\p{L}\p{Nd}])[*_](?=\S)|(?<=\S)[*_](?![\p{L}\p{Nd}])", "");
            lsLines.Add(sLine);
        }
        string sOut = string.Join("\n", lsLines.ToArray());
        sOut = System.Text.RegularExpressions.Regex.Replace(sOut, @"\n{3,}", "\n\n").Trim();
        return bSpeech ? System.Text.RegularExpressions.Regex.Replace(sOut, @"\s+", " ").Trim() : sOut;
    }

    // For a window that is not an Lbc dialog, such as an app's main window.
    public static string sentenceForFocused(Form frm)
    {
        Control ctl = frm == null ? null : frm.ActiveControl;
        while (ctl is ContainerControl && ((ContainerControl) ctl).ActiveControl != null) ctl = ((ContainerControl) ctl).ActiveControl;
        string sTip = ctl == null ? "" : (ctl.AccessibleDescription ?? "");
        return sentenceFor(ctl, sTip);
    }
}

public class LbcDialog : IDisposable
{
    // Layout constants, all alphabetical. Sized for screen-reader
    // users who often run at 125-150% display scaling -- generous
    // padding makes the dialog readable without crowding labels.
    private const int DefaultButtonHeight = 28;
    private const int DefaultBandGap      = 6;
    // A text box inside a band shares its row with its label and its button,
    // so it cannot take the stack's full width (23 October 2026).
    private const int DefaultBandBoxWidth = 320;
    private const int DefaultButtonWidth  = 90;
    private const int DefaultDialogWidth  = 520;
    private const int DefaultLabelHeight  = 18;
    private const int DefaultLineHeight   = 24;
    private const int DefaultListHeight   = 100;
    private const int DefaultMaxHeight    = 600;
    // The widest a dialog grows to fit its widest band, before the band wraps.
    private const int DefaultMaxWidth     = 900;
    private const int DefaultMemoHeight   = 96;
    private const int DefaultNumericWidth = 100;
    private const int DefaultPadding      = 12;
    private const int DefaultRowGap       = 6;
    private const int DefaultStatusHeight = 22;

    // Layout state. Built up by add* calls, consumed by runX.
    // Alphabetical declarations.
    private Dictionary<Control, string> dFocusTips;
    private Dictionary<string, int>     dNameCounts;
    private Dictionary<string, Control> dWidgets;
    // Hints for runWithButtons' buttons, by plain label (17 November 2026); see hintButton.
    private Dictionary<string, string> dButtonHints = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
    public void hintButton(string sLabel, string sHint)
    {
        if (string.IsNullOrEmpty(sLabel)) return;
        dButtonHints[sLabel.Replace("&", "")] = sHint ?? "";
    }
    private Control                     ctlFirstFocusable;
    private Form                        frm;
    private IWin32Window                owner;
    private Button                      btnSavedAccept;
    private const int                   DefaultBandFieldWidth = 190;
    private const int                   DefaultSliderHeight = 45;
    private FlowLayoutPanel             pnlStack;

    // The band currently open, or null when controls are being stacked one
    // per row. A BAND is a horizontal series of related controls sharing one
    // row -- a label, its edit box, and the button that fills it in. This is
    // the layout concept LbC has carried since the AutoIt original, where
    // _lbcStartBand acted as a carriage return: controls flow rightwards
    // along the current band until a new band is started.
    //
    // It is null by default, so a dialog that never calls addBand behaves
    // exactly as before -- one control per row.
    private string                      sStatusExtra = "";
    private string                      sStatusTip = "";
    private FlowLayoutPanel             pnlBand = null;

    // A BAND BUTTON THAT CLOSES THE DIALOG -- Default settings in a launch
    // dialog -- reports its label here, and runWithButtons returns it as if it
    // were a button of the bottom row (23 October 2026).
    private string                      sBandResult = null;

    // True once a Help button has been placed in a band, so runWithButtons
    // does not add a second one to the bottom row. F1 still opens Help.
    private bool                        bHelpPlaced = false;

    // helpNote: lines a caller adds to the Help box, after the fields and
    // before the dialog keys -- a launch dialog's F11 and log locations.
    public string                       helpNote = "";
    private Label                       lblStatusBar;
    private int                         iTabIndex;
    // Most-recent case-insensitive substring searched via Ctrl+J
    // inside a pick-list. F3 / Shift+F3 advance / retreat through
    // matches. Shared across all list boxes in this dialog so the
    // user can chain searches across multiple lists.

    // True when this builder was handed an existing form -- an MDI child --
    // rather than making its own dialog. It changes two things and no more:
    // the window styles above are left alone, and the form is never shown here.
    private bool                        bAdopted = false;

    // AN MDI CHILD IS BUILT BY THIS SAME BUILDER.
    //
    // A dialog and an MDI child differ in how they are shown, not in how they
    // are laid out: both want add order to be focus order, a status line at the
    // foot, the list search, the line chords and the access keys. Passing a
    // form here adopts it instead of making one, so Mdi.cs gets the whole of
    // Lbc without a second implementation of it. Everything after the
    // window-style block below is identical for both.
    //
    // A dialog is finished with run, runOkCancel or runWithButtons, which show
    // it. An adopted form is finished with layoutIntoForm, which does the same
    // sizing and opening-focus work and does not show anything -- the frame
    // shows the child.
    public LbcDialog(string sTitle, IWin32Window ownerWindow)
        : this(sTitle, ownerWindow, null)
    {
    }

    public LbcDialog(string sTitle, IWin32Window ownerWindow, Form frmAdopt)
    {
        owner = ownerWindow;
        bAdopted = (frmAdopt != null);
        frm = frmAdopt ?? new LbcForm();
        LbcForm frmLbc = frm as LbcForm;
        if (frmLbc != null) frmLbc.whereAmIText = delegate(Control ctlFocus, int iLevel) { return whereAmI(ctlFocus, iLevel); };
        if (frmLbc != null) frmLbc.bHintsHandled = true;
        // The caption IS the accessible name of a Form.  Setting AccessibleName to
        // the same string made the reader speak the dialog title twice when the
        // dialog opened (once for the window caption, once for the name).  A screen
        // reader announces the title of a newly activated window by itself, so the
        // caption alone is both necessary and sufficient.
        if (!bAdopted)
        {
            frm.Text = sTitle ?? "";
            frm.StartPosition = FormStartPosition.CenterParent;
            frm.FormBorderStyle = FormBorderStyle.Sizable;
            frm.MaximizeBox = false;
            frm.MinimizeBox = false;
            frm.ShowInTaskbar = false;
        }
        frm.KeyPreview = true;
        // EdSharp-style text-edit hotkeys: route every keystroke
        // through onFormKeyDown so we can intercept Ctrl+C/X,
        // Alt+C/X/F8, F8/Shift+F8, Ctrl+F8, and Ctrl+D when the
        // focused control is a TextBox or memo. The handler is
        // a no-op for other controls and for keystrokes that
        // don't match the EdSharp hotkey set. Master enable flag
        // [Lbc] extraKeys in DbDo.inix, defaults Y.
        frm.KeyDown += new KeyEventHandler(onFormKeyDown);
        if (!bAdopted)
        {
            frm.MinimumSize = new Size(360, 200);
            frm.ClientSize = new Size(DefaultDialogWidth, 200);
        }

        // Status bar at the bottom of the form. Updates as the
        // user tabs through controls -- each control's focus
        // tip (set via the optional sTip argument on add*
        // methods) appears here when the control receives focus.
        // JAWS, NVDA, and Narrator pick up status-bar text via
        // UIA live-region semantics; we set AccessibleRole to
        // StatusBar so the announcement is appropriately routed.
        //
        // Added BEFORE the stack so its Dock=Bottom claims the
        // bottom area. The button row (added later in run*) is
        // also Dock=Bottom and pushes the status bar up by its
        // own height.
        lblStatusBar = new Label();
        lblStatusBar.Text = "";
        lblStatusBar.AccessibleRole = AccessibleRole.StatusBar;
        lblStatusBar.Dock = DockStyle.Bottom;
        lblStatusBar.Height = DefaultStatusHeight;
        lblStatusBar.TextAlign = ContentAlignment.MiddleLeft;
        lblStatusBar.Padding = new Padding(DefaultPadding, 2, DefaultPadding, 2);
        lblStatusBar.BorderStyle = BorderStyle.Fixed3D;
        frm.Controls.Add(lblStatusBar);

        // Vertical FlowLayoutPanel as the form's main container.
        // AutoScroll on so dialogs with many fields scroll instead
        // of overflowing the screen.
        pnlStack = new FlowLayoutPanel();
        pnlStack.AccessibleRole = AccessibleRole.Grouping;
        pnlStack.AccessibleName = "";
        pnlStack.FlowDirection = FlowDirection.TopDown;
        pnlStack.WrapContents = false;
        pnlStack.AutoScroll = true;
        pnlStack.Dock = DockStyle.Fill;
        pnlStack.Padding = new Padding(DefaultPadding);
        frm.Controls.Add(pnlStack);

        dFocusTips = new Dictionary<Control, string>();
        dNameCounts = new Dictionary<string, int>();
        dWidgets = new Dictionary<string, Control>(StringComparer.OrdinalIgnoreCase);
        iTabIndex = 0;
        ctlFirstFocusable = null;
        btnSavedAccept = null;
    }

    // ------- Add helpers -------
    //
    // Each adds one control (with optional label and tip) to the
    // vertical stack and returns the control so the caller can
    // stash a reference, attach event handlers, or query the
    // final value after dismissal.
    //
    // Naming pattern (mirrors Homer LbC):
    //   addX        -- bare control, no separate label above it
    //                  (X carries its own label, like CheckBox,
    //                  or no label is wanted)
    //   addXBox     -- labeled control: a Label is added first,
    //                  then the bare X (the convention from
    //                  Homer Lbc where "Box" suffix means
    //                  "with a label above")
    //
    // The Tip parameter, when given, is shown in the status bar
    // when the control receives focus.

    // addLabel: standalone explanatory text. Not focusable, so
    // tip is not applicable.
    // ===== Trigger letters, shared =========================================
    // The Homer rule for a control's Alt letter, in one place so buttons and
    // fields cannot come to different conclusions: the letter must BEGIN A
    // WORD -- the first word's initial by preference, a later word's initial
    // when that is taken -- and no two controls in a dialog may share one.
    // A letter from the middle of a word is not an acceptable fallback; when
    // every initial is taken the control goes without a letter, which is
    // honest, and the answer is to rename it.
    //
    // Lifted out of the button row, which had this reasoning inline, so the
    // field labels built at run time -- a script's variable names, say --
    // obey the same rule instead of blindly taking an ampersand in front.
    public static string markTriggerLetter(string sLabel, string sTaken)
    {
        string sBare = (sLabel ?? "").Replace("&", "");
        if (sBare.Length == 0) return sBare;
        bool bAtWordStart = true;
        for (int iLetter = 0; iLetter < sBare.Length; iLetter++)
        {
            char cHere = sBare[iLetter];
            if (!Char.IsLetterOrDigit(cHere)) { bAtWordStart = true; continue; }
            if (bAtWordStart && sTaken.IndexOf(Char.ToUpper(cHere)) < 0)
            {
                return sBare.Substring(0, iLetter) + "&" + sBare.Substring(iLetter);
            }
            bAtWordStart = false;
        }
        return sBare;
    } // markTriggerLetter method

    // Every label in a dialog, each given a letter no other one holds.
    // A label that already carries an ampersand keeps it, so a caller can
    // still decide for itself.
    public static List<string> markTriggerLetters(IList<string> lsLabels)
    {
        List<string> lsMarked = new List<string>();
        string sTaken = "";
        if (lsLabels == null) return lsMarked;
        foreach (string sLabel in lsLabels)
        {
            string sText = sLabel ?? "";
            int iAmp = sText.IndexOf('&');
            if (iAmp >= 0 && iAmp + 1 < sText.Length
                && sTaken.IndexOf(Char.ToUpper(sText[iAmp + 1])) < 0)
            {
                sTaken += Char.ToUpper(sText[iAmp + 1]);
                lsMarked.Add(sText);
                continue;
            }
            string sMarked = markTriggerLetter(sText, sTaken);
            int iMark = sMarked.IndexOf('&');
            if (iMark >= 0 && iMark + 1 < sMarked.Length) sTaken += Char.ToUpper(sMarked[iMark + 1]);
            lsMarked.Add(sMarked);
        }
        return lsMarked;
    } // markTriggerLetters method

    public Label addLabel(string sText)
    {
        Label lbl = new Label();
        lbl.Text = sText ?? "";
        lbl.AutoSize = false;
        lbl.Size = new Size(innerWidth(), DefaultLabelHeight);
        lbl.Margin = new Padding(0, 0, 0, DefaultRowGap);
        lbl.TextAlign = ContentAlignment.MiddleLeft;
        registerWidget(lbl, "Label", sText);
        bandTarget().Controls.Add(lbl);
        return lbl;
    }

    // addTextBox: bare single-line text input (no separate
    // Label above). Returns the TextBox.

    public TextBox addTextBox(string sValue, string sTip)
    {
        LbcTextBox tb = new LbcTextBox();
        tb.Text = sValue ?? "";
        tb.Size = new Size(pnlBand != null ? DefaultBandBoxWidth : innerWidth(), DefaultLineHeight);
        tb.TabIndex = iTabIndex++;
        tb.Margin = new Padding(0, 0, pnlBand != null ? DefaultBandGap : 0, DefaultRowGap);
        // Inherit the AccessibleName from the most recent Label,
        // if one was just added. Mirrors Homer LbC.
        Label lblLast = currentLabelOrNull();
        tb.GotFocus += handleGotFocus;
        registerWidget(tb, "TextBox", nameFromLabel());
        if (!string.IsNullOrEmpty(sTip)) { dFocusTips[tb] = sTip; tb.Tip = sTip; }
        bandTarget().Controls.Add(tb);
        if (ctlFirstFocusable == null) ctlFirstFocusable = tb;
        return tb;
    }

    // addInlineInputBox: labeled single-line text input where
    // the label and the text box share one row. Layout:
    //
    //   [Label:        ] [____textbox____________________]
    //
    // Used by the record edit dialog (New-Record / Set-Record)
    // for single-line fields, per the user-guide layout rule:
    // single-line fields put "Label: " inline with the textbox,
    // while multi-line fields put the label on the row above
    // the (taller) memo box. Inline placement gives the screen
    // reader a tight, scannable layout: Tab moves to the field
    // and JAWS announces "Label: <value>" without the user
    // hearing the bare label as a separate Tab stop.
    //
    // Implementation: a TableLayoutPanel with one row, two
    // columns. The label column is auto-sized to fit its text;
    // the textbox column fills the remaining width. The whole
    // panel is added as a single row to the outer FlowLayoutPanel.
    public TextBox addInlineInputBox(string sLabel, string sValue, string sTip)
    {
        TableLayoutPanel pnlRow = new TableLayoutPanel();
        pnlRow.AccessibleRole = AccessibleRole.Grouping;
        pnlRow.AccessibleName = "";
        pnlRow.ColumnCount = 2;
        pnlRow.RowCount = 1;
        pnlRow.AutoSize = true;
        pnlRow.AutoSizeMode = AutoSizeMode.GrowAndShrink;
        pnlRow.Margin = new Padding(0, 0, 0, DefaultRowGap);
        pnlRow.ColumnStyles.Clear();
        pnlRow.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
        pnlRow.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100f));
        pnlRow.Width = innerWidth();

        Label lbl = new Label();
        lbl.Text = (sLabel ?? "").TrimEnd();
        if (!lbl.Text.EndsWith(":")) lbl.Text = lbl.Text + ":";
        lbl.AutoSize = true;
        lbl.TextAlign = ContentAlignment.MiddleLeft;
        lbl.Margin = new Padding(0, 4, DefaultPadding, 0);
        pnlRow.Controls.Add(lbl, 0, 0);

        LbcTextBox tb = new LbcTextBox();
        tb.Text = sValue ?? "";
        tb.Dock = DockStyle.Fill;
        tb.TabIndex = iTabIndex++;
        tb.Margin = new Padding(0, 0, 0, 0);
        tb.GotFocus += handleGotFocus;
        // ITS OWN LABEL NAMES IT (3 November 2026): nameFromLabel looks for the band's current label, which this
        // row does not set, so every inline field was registered as "field" and Where Am I said "On field edit".
        registerWidget(tb, "TextBox", string.IsNullOrEmpty(nameFromLabel()) ? (lbl.Text ?? "") : nameFromLabel());
        if (!string.IsNullOrEmpty(sTip)) { dFocusTips[tb] = sTip; tb.Tip = sTip; }
        pnlRow.Controls.Add(tb, 1, 0);

        bandTarget().Controls.Add(pnlRow);
        if (ctlFirstFocusable == null) ctlFirstFocusable = tb;
        return tb;
    }

    // addInputBox: labeled single-line text input. Adds a Label
    // first, then a TextBox whose AccessibleName comes from the
    // Label. Equivalent to AddInputBox in Homer LbC.
    //
    // Note: for the record edit dialog, callers should prefer
    // addInlineInputBox (label and textbox on one row). This
    // older addInputBox method (label above textbox) is still
    // used by some dialogs where vertical rhythm matters.
    public TextBox addInputBox(string sLabel, string sValue, string sTip)
    {
        addFieldLabel(sLabel);
        TextBox tb = addTextBox(sValue, sTip);
        // The label inheritance happened in addTextBox via
        // currentLabelOrNull. Set AccessibleName explicitly
        // here too as belt-and-suspenders.
        return tb;
    }

    // 2-arg overload (no tip). Convenient for dialogs where the
    // label is self-explanatory and no extra tooltip is needed.
    public TextBox addInputBox(string sLabel, string sValue)
    {
        return addInputBox(sLabel, sValue, null);
    }

    // addTextLine: alias for addInputBox without a tip. Kept
    // for backward compatibility with the earlier API.
    public TextBox addTextLine(string sLabel, string sValue)
    {
        return addInputBox(sLabel, sValue, null);
    }

    // addMemo: bare multi-line text input. Coordinates with
    // AcceptButton so Enter inside the memo inserts a newline
    // instead of submitting the dialog.
    public TextBox addMemo(string sValue, string sTip)
    {
        LbcTextBox tb = new LbcTextBox();
        tb.Text = sValue ?? "";
        tb.Multiline = true;
        tb.AcceptsReturn = true;
        tb.AcceptsTab = false;
        tb.ScrollBars = ScrollBars.Vertical;
        tb.WordWrap = true;
        tb.Size = new Size(innerWidth(), DefaultMemoHeight);
        tb.TabIndex = iTabIndex++;
        tb.Margin = new Padding(0, 0, 0, DefaultRowGap);
        Label lblLast = currentLabelOrNull();
        tb.GotFocus += handleMemoGotFocus;
        tb.LostFocus += handleMemoLostFocus;
        registerWidget(tb, "Memo", nameFromLabel());
        if (!string.IsNullOrEmpty(sTip)) { dFocusTips[tb] = sTip; tb.Tip = sTip; }
        bandTarget().Controls.Add(tb);
        if (ctlFirstFocusable == null) ctlFirstFocusable = tb;
        return tb;
    }

    // addMemoBox: labeled multi-line text input. Equivalent to
    // AddMemoBox in Homer LbC.
    public TextBox addMemoBox(string sLabel, string sValue, string sTip)
    {
        addFieldLabel(sLabel);
        TextBox tb = addMemo(sValue, sTip);
        return tb;
    }

    // addTextMemo: alias for addMemoBox without a tip. Kept for
    // backward compatibility.
    public TextBox addTextMemo(string sLabel, string sValue)
    {
        return addMemoBox(sLabel, sValue, null);
    }

    // addCheckBox: boolean toggle. The label is part of the
    // checkbox itself (WinForms convention).
    public CheckBox addCheckBox(string sLabel, bool bValue, string sTip)
    {
        CheckBox cb = new CheckBox();
        cb.Text = sLabel ?? "";
        cb.Checked = bValue;
        cb.AutoSize = false;
        cb.Size = new Size(innerWidth(), DefaultLineHeight);
        cb.TabIndex = iTabIndex++;
        cb.Margin = new Padding(0, 0, 0, DefaultRowGap);
        cb.GotFocus += handleGotFocus;
        registerWidget(cb, "CheckBox", sLabel);
        if (!string.IsNullOrEmpty(sTip)) dFocusTips[cb] = sTip;
        bandTarget().Controls.Add(cb);
        if (ctlFirstFocusable == null) ctlFirstFocusable = cb;
        return cb;
    }

    // addCheckBox without tip: backward compat.
    public CheckBox addCheckBox(string sLabel, bool bValue)
    {
        return addCheckBox(sLabel, bValue, null);
    }

    // addListBox: bare pick-one list (no Label).
    public ListBox addListBox(IList<string> lsNames, string sSelected, string sTip)
    {
        ListBox lb = new ListBox();
        lb.Size = new Size(innerWidth(), DefaultListHeight);
        lb.TabIndex = iTabIndex++;
        lb.Margin = new Padding(0, 0, 0, DefaultRowGap);
        populateListBox(lb, lsNames, sSelected);
        rememberListChoice(lb, lsNames, sSelected);
        Label lblLast = currentLabelOrNull();
        lb.GotFocus += handleGotFocus;
        // Find-in-list keys. Ctrl+J prompts for a case-insensitive
        // substring; F3 advances to the next match; Shift+F3 the
        // previous. Mirrors the data list's Jump-to and Find-Next
        // chords. Useful when picking from long lists (Alternate
        // Menu, Choose Table on a large schema).
        lb.KeyDown += new KeyEventHandler(handleListBoxFindKeys);
        lb.KeyDown += new KeyEventHandler(handleListBoxCopyKeys);
        registerWidget(lb, "ListBox", nameFromLabel());
        if (!string.IsNullOrEmpty(sTip)) dFocusTips[lb] = sTip;
        bandTarget().Controls.Add(lb);
        if (ctlFirstFocusable == null) ctlFirstFocusable = lb;
        return lb;
    }

    // fieldClaimsLetter: whether a label or other control outside the button row has c as its access key.
    private static bool fieldClaimsLetter(Control ctlParent, Control ctlSkip, char c)
    {
        foreach (Control ctl in ctlParent.Controls)
        {
            if (ctl == ctlSkip) continue;
            string sText = ctl.Text ?? "";
            int iAmp = sText.IndexOf('&');
            while (iAmp >= 0 && iAmp + 1 < sText.Length && sText[iAmp + 1] == '&') iAmp = sText.IndexOf('&', iAmp + 2);
            if ((ctl is Label || ctl is ButtonBase) && iAmp >= 0 && iAmp + 1 < sText.Length && Char.ToUpper(sText[iAmp + 1]) == Char.ToUpper(c)) return true;
            if (ctl.HasChildren && fieldClaimsLetter(ctl, ctlSkip, c)) return true;
        }
        return false;
    }

    // addCheckListBox: a multi-select list as a CheckedListBox. Each
    // item toggles with Space (CheckOnClick also toggles on click), and
    // screen readers announce the checked state -- the accessible multi-
    // selection primitive the single-select addListBox does not provide.
    // lsChecked holds indices to pre-check; pass null for none.
    // addCheckListBox(label, items, checked, tip): the labelled form. A
    // check list is a tab stop, so under the Homer guidelines it carries
    // a trigger letter of its own, which lives in its label.
    public CheckedListBox addCheckListBox(string sLabel, IList<string> lsNames, IList<int> lsChecked, string sTip)
    {
        addFieldLabel(sLabel);
        CheckedListBox clb = addCheckListBox(lsNames, lsChecked, sTip);
        return clb;
    }

    public CheckedListBox addCheckListBox(IList<string> lsNames, IList<int> lsChecked, string sTip)
    {
        CheckedListBox clb = new CheckedListBox();
        clb.Size = new Size(innerWidth(), DefaultListHeight);
        clb.TabIndex = iTabIndex++;
        clb.Margin = new Padding(0, 0, 0, DefaultRowGap);
        clb.CheckOnClick = true;
        foreach (string sName in lsNames) clb.Items.Add(sName);
        if (lsChecked != null) foreach (int iCheck in lsChecked) if (iCheck >= 0 && iCheck < clb.Items.Count) clb.SetItemChecked(iCheck, true);
        if (clb.Items.Count > 0) clb.SelectedIndex = 0;
        Label lblLast = currentLabelOrNull();
        clb.GotFocus += handleGotFocus;
        registerWidget(clb, "CheckedListBox", nameFromLabel());
        if (!string.IsNullOrEmpty(sTip)) dFocusTips[clb] = sTip;
        bandTarget().Controls.Add(clb);
        if (ctlFirstFocusable == null) ctlFirstFocusable = clb;
        return clb;
    }

    // handleListBoxCopyKeys: Control+C copies the current list
    // item's text to the clipboard; Alt+C appends it (clipboard,
    // CRLF, item), mirroring the text-control family so every
    // Lbc control answers the same chords.
    private void handleListBoxCopyKeys(object sender, KeyEventArgs evArgs)
    {
        ListBox lb = sender as ListBox;
        if (lb == null) return;
        if (evArgs.KeyData != (Keys.Control | Keys.C)
            && evArgs.KeyData != (Keys.Alt | Keys.C)) return;
        string sItem = (lb.SelectedItem != null) ? lb.SelectedItem.ToString() : "";
        if (sItem.Length == 0) { Say.say("No item"); }
        else if (evArgs.KeyData == (Keys.Control | Keys.C))
        { LbcTextBox.setClipboard(sItem); Say.say("Copied item"); }
        else
        { LbcTextBox.setClipboard(LbcTextBox.clipboardJoin(sItem)); Say.say("Appended to clipboard"); }
        evArgs.Handled = true;
        evArgs.SuppressKeyPress = true;
    }

    // ------- Finding and filtering in a list -------
    //
    // A long list is unusable without these, and a screen reader user needs
    // them more than anyone: reading sixty lines to find one is the difference
    // between a list and a wall. The keys are the ones FileDir's own directory
    // window uses, so one habit serves both:
    //
    //   Control+J          find a substring, forwards
    //   Control+Shift+J    find a substring, backwards
    //   F3, Shift+F3       the same substring again, on and back
    //   Control+F          show only the items that match
    //   Control+Shift+F    show everything again
    //
    // FILTERING CHANGES WHICH ROWS ARE SHOWN, so a caller that maps rows to
    // anything of its own must ask listSourceIndex rather than trusting the
    // row number. That is why the full list is kept here rather than left in
    // the control.

    private class ListState
    {
        public List<string> lsAll = new List<string>();
        // WHAT A JUMP SEARCHES IS NOT ALWAYS WHAT THE LIST SHOWS. A track shows
        // its title; the name of the person in it may be somewhere else
        // entirely. A caller can supply a line of searchable text per item --
        // everything it knows, as long as it likes -- and the list still shows
        // the short version. Left unset, the two are the same.
        public List<string> lsSearch = new List<string>();
        public List<int> liRows = new List<int>();   // visible row -> place in lsAll
        public string sFilter = "";
    }

    private Dictionary<ListBox, ListState> dListStates = new Dictionary<ListBox, ListState>();

    // primaryList: the list the jump, find and filter keys act on, wherever the
    // cursor happens to be.
    //
    // A dialog built around one list -- a player around its queue -- should
    // answer Control+J with that list from any control in it. Left unset, the
    // keys act on whichever list has focus, which is right for a dialog with
    // several.
    public ListBox primaryList;

    private ListState stateFor(ListBox lb)
    {
        ListState state;
        if (dListStates.TryGetValue(lb, out state)) return state;
        state = new ListState();
        foreach (object oItem in lb.Items) state.lsAll.Add((oItem ?? "").ToString());
        state.lsSearch.AddRange(state.lsAll);
        for (int i = 0; i < state.lsAll.Count; i++) state.liRows.Add(i);
        dListStates[lb] = state;
        return state;
    }

    // setListItems: replace what a list holds, and forget any filter on it.
    // A caller that rebuilds a list -- because it sorted it, say -- should come
    // through here so the find and filter machinery knows what is there now.
    public void setListItems(ListBox lb, IList<string> lsItems)
    {
        setListItems(lb, lsItems, null);
    }

    // lsSearchText, when given, is what Jump and Filter look through: one line
    // per item, holding whatever the caller thinks worth finding by.
    public void setListItems(ListBox lb, IList<string> lsItems, IList<string> lsSearchText)
    {
        if (lb == null) return;
        ListState state = new ListState();
        foreach (string sItem in lsItems) state.lsAll.Add(sItem ?? "");
        if (lsSearchText != null && lsSearchText.Count == state.lsAll.Count)
            foreach (string sText in lsSearchText) state.lsSearch.Add(sText ?? "");
        else state.lsSearch.AddRange(state.lsAll);
        for (int i = 0; i < state.lsAll.Count; i++) state.liRows.Add(i);
        dListStates[lb] = state;
        lb.BeginUpdate();
        try
        {
            lb.Items.Clear();
            foreach (string sItem in state.lsAll) lb.Items.Add(sItem);
            if (lb.Items.Count > 0) lb.SelectedIndex = 0;
        }
        finally { lb.EndUpdate(); }
    }

    // setListItemsKeepingFilter: replace what a list holds, as setListItems does, then apply again the filter it
    // had, so a list re-sorted by a button -- the Alternate Menu's order buttons -- stays narrowed to what the
    // person asked for (kit 1.173.0).
    public void setListItemsKeepingFilter(ListBox lb, IList<string> lsItems)
    {
        if (lb == null) return;
        string sFilter = dListStates.ContainsKey(lb) ? dListStates[lb].sFilter : "";
        setListItems(lb, lsItems);
        if (sFilter.Length > 0) applyFilter(lb, sFilter);
    }

    // listSourceIndex: which item a visible row really is. With no filter the
    // answer is the row itself; with one it is not.
    public int listSourceIndex(ListBox lb, int iRow)
    {
        if (lb == null || iRow < 0) return -1;
        ListState state = stateFor(lb);
        if (iRow >= state.liRows.Count) return -1;
        return state.liRows[iRow];
    }

    // listIsFiltered: whether a list is showing a subset.
    public bool listIsFiltered(ListBox lb)
    {
        if (lb == null) return false;
        return stateFor(lb).sFilter.Length > 0;
    }

    // applyFilter: show only the items that match.
    //
    // THE SAME SYNTAX AS KEYWORDS, AND FOR THE SAME REASON. Filter used a plain
    // substring test, so "chap*" found nothing at all: no line contains a star.
    // Meanwhile the directory window's own filter has taken wildcards for
    // years, and Keywords here takes & and | and *. Three commands that narrow
    // a list by text should not need three sets of rules, and the one anybody
    // would guess is the one already written down.
    //
    // Jump is deliberately left out of that: it is the plain substring jump it
    // is in FileDir, where the whole point is typing a few letters fast.
    private void applyFilter(ListBox lb, string sFilter)
    {
        ListState state = stateFor(lb);
        string sLower = (sFilter ?? "").ToLowerInvariant();
        List<int> liRows = new List<int>();
        for (int i = 0; i < state.lsAll.Count; i++)
        {
            // A line is a name; where the list knows more about an item than its line
            // shows, all of that is read as text (31 October 2026).
            bool bRicher = i < state.lsSearch.Count && state.lsSearch[i] != state.lsAll[i];
            if (sLower.Length == 0 || (bRicher ? Search.isMatch(state.lsSearch[i], sFilter, false) : Search.isMatch(state.lsAll[i], sFilter, true))) liRows.Add(i);
        }
        // A FILTER THAT MATCHES NOTHING IS NOT APPLIED. An empty list is a
        // dead end with no way back that is obvious from inside it, and the
        // count is a real answer on its own.
        if (liRows.Count == 0)
        {
            Say.say("0 matches. The list is unchanged.");
            return;
        }
        state.sFilter = sLower;
        state.liRows = liRows;
        lb.BeginUpdate();
        try
        {
            lb.Items.Clear();
            foreach (int iSource in liRows) lb.Items.Add(state.lsAll[iSource]);
            lb.SelectedIndex = 0;
        }
        finally { lb.EndUpdate(); }
        if (sLower.Length == 0) Say.say(Util.stringPlural("item", liRows.Count));
        else Say.say(liRows.Count + " of " + Util.stringPlural("item", state.lsAll.Count));
    }

    // listKeyHandled: do the jump, find or filter this key asks for, and say
    // whether it was one of them.
    // TWO SEARCHES, NOT ONE.
    //
    // Jump looks at the line the list SHOWS -- the title of a track -- and is
    // for going to something you can name. Find looks at everything the caller
    // knows about the item, which for a track is its presenter, its episode
    // number, its address and whatever the source document said about it. The
    // two answer different questions and each keeps its own last ten answers.
    //
    // F3 repeats whichever was used last, which is the Homer convention: one
    // key for "again", and it means the thing you just did.
    private string sJumpTerm = "";
    private string sFindTerm = "";
    private bool bLastWasFind = false;

    private bool listKeyHandled(ListBox lb, Keys k)
    {
        if (lb == null)
        {
            // Only worth a line when the key was one of ours and there was no
            // list to use it on; anything else is every keystroke in the log.
            if (k == Keys.F3 || k == (Keys.Shift | Keys.F3) || k == (Keys.Control | Keys.J)
                || k == (Keys.Control | Keys.Shift | Keys.J) || k == (Keys.Control | Keys.F)
                || k == (Keys.Control | Keys.Shift | Keys.F))
                Log.info("Lbc: " + k.ToString() + " pressed, but the control with focus is not a list.");
            return false;
        }
        // THE SAME KEYS AS FILEDIR'S DIRECTORY WINDOW, meaning the same things.
        // Control+J jumps by name, Control+K searches content, Control+F filters
        // and Control+Shift+F clears the filter. A person who knows one window
        // knows the other.
        if (k == (Keys.Control | Keys.J)) { promptAndSearch(lb, true, false); return true; }
        if (k == (Keys.Control | Keys.Shift | Keys.J)) { promptAndSearch(lb, false, false); return true; }
        if (k == (Keys.Control | Keys.K)) { promptAndSearch(lb, true, true); return true; }
        if (k == (Keys.Control | Keys.Shift | Keys.K)) { promptAndSearch(lb, false, true); return true; }
        if (k == Keys.F3) { searchAgain(lb, true); return true; }
        if (k == (Keys.Shift | Keys.F3)) { searchAgain(lb, false); return true; }
        if (k == (Keys.Control | Keys.F))
        {
            // The prompt says what it takes, because a syntax nobody is told
            // about is a syntax nobody uses.
            string sWanted = promptWithHistory("Filter", "Filter: " + Search.Syntax,
                "listFilter", stateFor(lb).sFilter);
            if (sWanted != null) applyFilter(lb, sWanted);
            return true;
        }
        if (k == (Keys.Control | Keys.Shift | Keys.F))
        {
            ListState stateNow = stateFor(lb);
            if (stateNow.sFilter.Length == 0) Say.say("No filter to clear");
            else { stateNow.sFilter = ""; applyFilter(lb, ""); }
            return true;
        }
        return false;
    }

    private void handleListBoxFindKeys(object sender, KeyEventArgs evArgs)
    {
        ListBox lb = sender as ListBox;
        if (lb == null) return;
        Keys k = evArgs.KeyData;
        if (!listKeyHandled(lb, k)) return;
        evArgs.Handled = true;
        evArgs.SuppressKeyPress = true;
    }

    // ------- Remembering what was asked before -------
    //
    // Nobody wants to type the same substring twice. Each kind of prompt keeps
    // its own short history, newest first, and the box that asks is a combo
    // box, so the last ten answers are one Down Arrow away.
    //
    // WHERE THE HISTORY IS KEPT IS THE APPLICATION'S BUSINESS, not this
    // class's. An application that wants it to survive the session sets these
    // two, as FileDir does with its .inix; one that does not gets a history
    // that lasts as long as the program runs.
    public static Func<string, List<string>> historyRead;
    public static Action<string, List<string>> historyWrite;

    private const int iHistoryDepth = 10;
    private static Dictionary<string, List<string>> dHistorySession = new Dictionary<string, List<string>>();

    // KEPT ACROSS SESSIONS BY DEFAULT (kit 1.300.0, 26 November 2026, Jamal: Control+Shift+O and Control+T in DbDo
    // forgot their last choice). Only FileDir filed its history, through historyRead and historyWrite, so in DbDo,
    // EdSharp and every other app a pick list's last choice lasted one session. With no hooks, the kit now keeps the
    // history itself in %LOCALAPPDATA%\<App>\configs\History.inix, one tab-separated line a key under [History].
    private static string defaultHistoryFile()
    {
        try { return System.IO.Path.Combine(Paths.configs(), "History.inix"); } catch (Exception) { return ""; }
    }

    private static List<string> historyFor(string sKey)
    {
        if (historyRead != null)
        {
            try
            {
                List<string> lsFiled = historyRead(sKey);
                if (lsFiled != null) return lsFiled;
            }
            catch (Exception) { }
        }
        else if (!dHistorySession.ContainsKey(sKey))
        {
            string sFile = defaultHistoryFile();
            List<string> lsKept = new List<string>();
            try
            {
                if (sFile.Length > 0 && System.IO.File.Exists(sFile))
                    foreach (string sPart in InixCodec.readValue(sFile, "History", sKey, "").Split('\t')) if (sPart.Length > 0) lsKept.Add(sPart);
            }
            catch (Exception) { }
            dHistorySession[sKey] = lsKept;
        }
        List<string> lsHere;
        if (!dHistorySession.TryGetValue(sKey, out lsHere)) { lsHere = new List<string>(); dHistorySession[sKey] = lsHere; }
        return lsHere;
    }

    private static void historyAdd(string sKey, string sValue)
    {
        if (string.IsNullOrEmpty(sValue)) return;
        List<string> lsNow = new List<string>(historyFor(sKey));
        // Newest first, no repeats, and never more than ten: a history longer
        // than that is a list to search rather than a shortcut.
        for (int i = lsNow.Count - 1; i >= 0; i--)
            if (string.Equals(lsNow[i], sValue, StringComparison.OrdinalIgnoreCase)) lsNow.RemoveAt(i);
        lsNow.Insert(0, sValue);
        while (lsNow.Count > iHistoryDepth) lsNow.RemoveAt(lsNow.Count - 1);
        dHistorySession[sKey] = lsNow;
        if (historyWrite != null)
        {
            try { historyWrite(sKey, lsNow); }
            catch (Exception) { }
        }
        else
        {
            string sFile = defaultHistoryFile();
            try { if (sFile.Length > 0) InixCodec.writeValue(sFile, "History", sKey, string.Join("\t", lsNow.ToArray())); }
            catch (Exception) { }
        }
    }

    // THE LAST CHOICE IN A PICK LIST (6 November 2026). A list that offers the same things each time starts on the
    // one chosen last -- Go to Special Folder on AppData Local, say -- even in a later session when the app files
    // its history, as FileDir does. The same short history as the prompts, under its own key.
    public static string lastChoice(string sKey)
    {
        List<string> lsPast = historyFor("Pick" + sKey);
        return lsPast.Count > 0 ? lsPast[0] : "";
    }
    // lastChoiceIn: the most recent choice under the key that the list still holds, or "". Several lists may share
    // a title -- FileDir calls many of its lists Pick -- so the newest choice may belong to another list; the
    // history goes back several choices, and the newest one this list offers is the one it means.
    public static string lastChoiceIn(string sKey, IEnumerable<string> lsItems)
    {
        if (lsItems == null) return "";
        List<string> lsHave = new List<string>(lsItems);
        foreach (string sPast in historyFor("Pick" + sKey))
            foreach (string sItem in lsHave)
                if (string.Equals(sItem, sPast, StringComparison.OrdinalIgnoreCase)) return sItem;
        return "";
    }
    public static void noteChoice(string sKey, string sValue)
    {
        historyAdd("Pick" + sKey, sValue);
    }

    // promptWithHistory: ask for one line, with the last ten answers on hand.
    // Returns null when the person changes their mind.
    public string promptWithHistory(string sTitle, string sPrompt, string sHistoryKey, string sInitial)
    {
        string sAnswer = null;
        using (Form prompt = new LbcForm())
        {
            // The caption IS the accessible name of a Form; setting the
            // property to the same text makes a reader announce it twice.
            prompt.Text = sTitle;
            prompt.FormBorderStyle = FormBorderStyle.FixedDialog;
            prompt.StartPosition = FormStartPosition.CenterParent;
            prompt.MinimizeBox = false;
            prompt.MaximizeBox = false;
            prompt.ClientSize = new Size(400, 110);
            prompt.KeyPreview = true;
            Label lbl = new Label();
            // A PROMPT IS TEXT, NOT A CAPTION (1 November 2026): the Filter prompt said
            // "with & or | or *", and the ampersand was taken as an access-key marker --
            // JAWS read "with  or" and "Alt+". No prompt here gives its box an access key.
            lbl.UseMnemonic = false;
            lbl.Text = sPrompt;
            lbl.AutoSize = true;
            lbl.Location = new Point(12, 12);
            ComboBox cbo = new ComboBox();
            cbo.DropDownStyle = ComboBoxStyle.DropDown;
            cbo.Location = new Point(12, 36);
            cbo.Size = new Size(376, 21);
            foreach (string sPast in historyFor(sHistoryKey)) cbo.Items.Add(sPast);
            cbo.Text = sInitial ?? "";
            cbo.SelectAll();
            Button btnOk = new Button();
            btnOk.Text = "OK";
            btnOk.DialogResult = DialogResult.OK;
            btnOk.Location = new Point(232, 70);
            Button btnCancel = new Button();
            btnCancel.Text = "Cancel";
            btnCancel.DialogResult = DialogResult.Cancel;
            btnCancel.Location = new Point(313, 70);
            prompt.Controls.Add(lbl);
            prompt.Controls.Add(cbo);
            prompt.Controls.Add(btnOk);
            prompt.Controls.Add(btnCancel);
            prompt.AcceptButton = btnOk;
            prompt.CancelButton = btnCancel;
            if (prompt.ShowDialog(frm) != DialogResult.OK) return null;
            sAnswer = cbo.Text ?? "";
        }
        historyAdd(sHistoryKey, sAnswer);
        return sAnswer;
    }

    // promptAndSearch: ask for a substring and go to it.
    //
    // bOverEverything says which of the two searches this is: false looks at
    // the lines the list shows, true looks at everything the caller knows about
    // each item. Each keeps its own history, so the box offers the words that
    // belong to the question being asked.
    private void promptAndSearch(ListBox lb, bool bForward, bool bOverEverything)
    {
        string sTitle = bOverEverything
            ? (bForward ? "Keywords" : "Keywords back")
            : (bForward ? "Jump" : "Jump back");
        string sKey = bOverEverything ? "listKeywords" : "listJump";
        string sWas = bOverEverything ? sFindTerm : sJumpTerm;
        string sWanted = promptWithHistory(sTitle,
            bOverEverything ? "Text, with & or | or *:" : "Text:", sKey, sWas);
        if (sWanted == null) return;
        if (sWanted.Length == 0) return;
        if (bOverEverything) sFindTerm = sWanted; else sJumpTerm = sWanted;
        bLastWasFind = bOverEverything;
        Log.info("Lbc: " + sTitle + " for " + sWanted);
        goToMatch(lb, bForward, bOverEverything, sWanted, true);
    }

    // searchAgain: F3 and Shift+F3, repeating whichever search was last used.
    private void searchAgain(ListBox lb, bool bForward)
    {
        string sTerm = bLastWasFind ? sFindTerm : sJumpTerm;
        Log.info("Lbc: again, " + (bLastWasFind ? "find" : "jump") + " for " + sTerm);
        if (string.IsNullOrEmpty(sTerm))
        {
            // Nothing to repeat means the person wants to search and reached
            // for the nearer key. Ask, rather than refuse.
            promptAndSearch(lb, bForward, bLastWasFind);
            return;
        }
        goToMatch(lb, bForward, bLastWasFind, sTerm, false);
    }

    private void goToMatch(ListBox lb, bool bForward, bool bOverEverything, string sTerm, bool bFirst)
    {
        // From where the cursor is, not from the top: the answer wanted is
        // nearly always the next one. NO WRAPPING (kit 1.470.0): past the last
        // item, or before the first, is "No match", and the cursor stays put.
        int iFound = findInListBoxFrom(lb, lb.SelectedIndex, bForward, sTerm, bOverEverything);
        if (iFound < 0) { Log.info("Lbc: no match for " + sTerm + (bForward ? " below" : " above") + " item " + lb.SelectedIndex); Search.sayNoMatch(); }
        else moveTo(lb, iFound);
    }

    // moveTo: put the cursor of a list on an item, and leave the keyboard where
    // it was.
    //
    // FOCUS BELONGS TO THE PERSON. A search that drags focus into the list has
    // also decided where they should be working, and getting back is their
    // problem. So the list's own cursor moves and nothing else does -- and when
    // the list is not the control with focus, the item is spoken, because a
    // screen reader only announces a list line when the list is where the
    // cursor is.
    // keywordsMatch: FileDir's keyword syntax, which is deliberately not a
    // regular expression.
    //
    //   red & blue    both words, anywhere, in any order
    //   red | blue    either word
    //   re*d          a word with anything in the middle
    //
    // & and | are not mixed: whichever appears first decides how the whole line
    // is read, which keeps the rule to one sentence and needs no brackets. This
    // is the syntax FileDir's own Keywords command uses on file contents, and
    // the same one is used here on what is known about each item.
    public static bool keywordsMatch(string sHaystack, string sPattern)
    {
        // THE HOMER SEARCH SYNTAX (31 October 2026): Search, below, is now the one
        // matcher; this name stays for the apps that call it. Keywords reads text,
        // so every term may match anywhere. An empty pattern still finds nothing.
        if (string.IsNullOrEmpty(sPattern)) return false;
        return Search.isMatch(sHaystack, sPattern, false);
    }

    private void moveTo(ListBox lb, int iRow)
    {
        if (lb == null || iRow < 0 || iRow >= lb.Items.Count) return;
        bool bHasFocus = lb.Focused;
        lb.SelectedIndex = iRow;
        if (!bHasFocus) Say.say((lb.Items[iRow] ?? "").ToString());
    }

    // findInListBoxFrom: the nearest match after (or before) iCursor, never going round; -1 for none.
    private int findInListBoxFrom(ListBox lb, int iCursor, bool bForward, string sNeedle, bool bOverEverything)
    {
        int n = lb.Items.Count;
        if (n == 0 || string.IsNullOrEmpty(sNeedle)) return -1;
        ListState state = stateFor(lb);
        foreach (int j in Search.directionalOrder(iCursor, n, bForward))
        {
            // Jump reads the line as shown; Keywords reads everything known
            // about the item, which is a different string and usually a longer
            // one, and reads it with the keyword syntax rather than as one
            // substring.
            string sItem = (lb.Items[j] ?? "").ToString();
            if (bOverEverything && j < state.liRows.Count && state.liRows[j] < state.lsSearch.Count)
                sItem = state.lsSearch[state.liRows[j]];
            sItem = sItem.ToLowerInvariant();
            // Jump reads the line as a name; Keywords reads all that is known as
            // text. Both in the Homer search syntax (31 October 2026); a plain
            // word is still the plain substring Jump always was.
            bool bHit = bOverEverything
                ? Search.isMatch(sItem, sNeedle, false)
                : Search.isMatch(sItem, sNeedle, true);
            if (bHit) return j;
        }
        return -1;
    }

    // addPickBox: labeled pick-one list. Equivalent to AddPickBox
    // in Homer LbC.
    public ListBox addPickBox(string sLabel, IList<string> lsNames, string sSelected, string sTip)
    {
        addFieldLabel(sLabel);
        ListBox lb = addListBox(lsNames, sSelected, sTip);
        return lb;
    }

    // addListBox(label, items, selected): backward-compat
    // 3-arg form that maps to addPickBox without a tip.
    public ListBox addListBox(string sLabel, IList<string> lsNames, string sSelected)
    {
        return addPickBox(sLabel, lsNames, sSelected, null);
    }

    // addComboBox: bare drop-down pick-one. DropDownList style
    // so the user can only pick from the list.
    public ComboBox addComboBox(IList<string> lsNames, string sSelected, string sTip)
    {
        ComboBox cb = new ComboBox();
        cb.DropDownStyle = ComboBoxStyle.DropDownList;
        cb.Size = new Size(innerWidth(), DefaultLineHeight);
        cb.TabIndex = iTabIndex++;
        cb.Margin = new Padding(0, 0, 0, DefaultRowGap);
        populateComboBox(cb, lsNames, sSelected);
        Label lblLast = currentLabelOrNull();
        cb.GotFocus += handleGotFocus;
        // CONTROL+F2 OPENS A PICK BOX TOO (kit 1.456.0, 12 December 2026): Pick Value's key, beside F4 and Alt+DownArrow,
        // which a combo box answers already, so a settings field picks the same way whether it is a box or a list.
        cb.KeyDown += delegate(object oSender, KeyEventArgs evKey) {
            if (evKey.KeyData != (Keys.Control | Keys.F2)) return;
            evKey.Handled = true;
            evKey.SuppressKeyPress = true;
            ((ComboBox) oSender).DroppedDown = true;
        };
        registerWidget(cb, "ComboBox", nameFromLabel());
        if (!string.IsNullOrEmpty(sTip)) dFocusTips[cb] = sTip;
        bandTarget().Controls.Add(cb);
        if (ctlFirstFocusable == null) ctlFirstFocusable = cb;
        return cb;
    }

    // addComboEditBox: a combo box in the older and fuller sense -- a box
    // you may TYPE in, with a list beside it of the values already known.
    // The value starts at sValue whether or not that value is in the list,
    // so a caller may offer a default nobody has used before.
    //
    // The list is sorted alphabetically without regard to case, so Apple,
    // banana and Cherry fall in that order rather than in the order that
    // puts every capital letter first. That ordering is the one a person
    // scanning a list expects, and the one the shell's own lists use.
    //
    // Distinct from addComboPickBox, which allows only the listed values,
    // and from addComboHistoryBox, whose list is what was typed before
    // rather than what is allowed.
    public ComboBox addComboEditBox(string sLabel, IList<string> lsNames, string sValue, string sTip)
    {
        addFieldLabel(sLabel);
        ComboBox cb = new ComboBox();
        cb.DropDownStyle = ComboBoxStyle.DropDown;
        cb.Size = new Size(innerWidth(), DefaultLineHeight);
        cb.TabIndex = iTabIndex++;
        cb.Margin = new Padding(0, 0, 0, DefaultRowGap);
        cb.AutoCompleteMode = AutoCompleteMode.SuggestAppend;
        cb.AutoCompleteSource = AutoCompleteSource.ListItems;
        foreach (string sOne in sortedIgnoringCase(lsNames)) cb.Items.Add(sOne);
        cb.Text = sValue ?? "";
        cb.GotFocus += handleGotFocus;
        registerWidget(cb, "ComboBox", nameFromLabel());
        if (!string.IsNullOrEmpty(sTip)) dFocusTips[cb] = sTip;
        bandTarget().Controls.Add(cb);
        if (ctlFirstFocusable == null) ctlFirstFocusable = cb;
        return cb;
    }

    // sortedIgnoringCase: a copy of the list in alphabetical order with
    // upper and lower case treated alike. Shared so the stacked and banded
    // paths sort the same way.
    public static List<string> sortedIgnoringCase(IList<string> lsNames)
    {
        List<string> lsSorted = new List<string>();
        if (lsNames != null) foreach (string sOne in lsNames) lsSorted.Add(sOne);
        lsSorted.Sort(StringComparer.CurrentCultureIgnoreCase);
        return lsSorted;
    }

    // addComboPickBox: labeled drop-down pick-one. Equivalent
    // to AddComboPickBox in Homer LbC.
    public ComboBox addComboPickBox(string sLabel, IList<string> lsNames, string sSelected, string sTip)
    {
        addFieldLabel(sLabel);
        ComboBox cb = addComboBox(lsNames, sSelected, sTip);
        return cb;
    }

    // addComboBox(label, items, selected): backward-compat
    // 3-arg form that maps to addComboPickBox without a tip.
    public ComboBox addComboBox(string sLabel, IList<string> lsNames, string sSelected)
    {
        return addComboPickBox(sLabel, lsNames, sSelected, null);
    }

    // addComboHistoryBox: labeled editable combo for text input with a
    // dropdown of recent entries (newest first). The field pre-fills
    // with sValue and selects it, so typing replaces; Down or Alt+Down
    // browses the history. This is the Windows Run-dialog pattern,
    // which screen readers announce as a single edit combo. Pair with
    // Homer.InputHistory for loading and recording the entries.
    public ComboBox addComboHistoryBox(string sLabel, IList<string> lsRecent, string sValue, string sTip)
    {
        addFieldLabel(sLabel);
        ComboBox cb = new ComboBox();
        cb.DropDownStyle = ComboBoxStyle.DropDown;
        cb.Size = new Size(innerWidth(), DefaultLineHeight);
        cb.TabIndex = iTabIndex++;
        cb.Margin = new Padding(0, 0, 0, DefaultRowGap);
        if (lsRecent != null)
            foreach (string sOne in lsRecent)
                if (!string.IsNullOrEmpty(sOne)) cb.Items.Add(sOne);
        cb.Text = sValue ?? "";
        cb.AccessibleDescription = "Down arrow selects from recent entries";
        cb.GotFocus += delegate(object oSender, EventArgs evArgs) { cb.SelectAll(); };
        cb.GotFocus += handleGotFocus;
        registerWidget(cb, "ComboBox", nameFromLabel());
        if (!string.IsNullOrEmpty(sTip)) dFocusTips[cb] = sTip;
        bandTarget().Controls.Add(cb);
        if (ctlFirstFocusable == null) ctlFirstFocusable = cb;
        return cb;
    }

    // addRadioButton: one option in a radio-button group. The
    // first call after a non-RadioButton control starts a new
    // group automatically (WinForms convention).
    public RadioButton addRadioButton(string sLabel, bool bChecked, string sTip)
    {
        RadioButton rb = new RadioButton();
        rb.Text = sLabel ?? "";
        rb.Checked = bChecked;
        rb.AutoSize = false;
        rb.Size = new Size(innerWidth(), DefaultLineHeight);
        rb.TabIndex = iTabIndex++;
        rb.Margin = new Padding(0, 0, 0, DefaultRowGap);
        rb.GotFocus += handleGotFocus;
        registerWidget(rb, "RadioButton", sLabel);
        if (!string.IsNullOrEmpty(sTip)) dFocusTips[rb] = sTip;
        bandTarget().Controls.Add(rb);
        if (ctlFirstFocusable == null) ctlFirstFocusable = rb;
        return rb;
    }

    // addRadioButton without tip: backward compat.
    public RadioButton addRadioButton(string sLabel, bool bChecked)
    {
        return addRadioButton(sLabel, bChecked, null);
    }

    // addNumericUpDown: typed integer input with min/max bounds
    // and spinner. Equivalent to AddNumericUpDown in Homer LbC.
    public NumericUpDown addNumericUpDown(string sLabel, int iValue,
                                          int iMin, int iMax, string sTip)
    {
        if (!string.IsNullOrEmpty(sLabel)) addFieldLabel(sLabel);
        NumericUpDown nud = new NumericUpDown();
        nud.Minimum = iMin;
        nud.Maximum = iMax;
        nud.Value = Math.Max(iMin, Math.Min(iMax, iValue));
        nud.Size = new Size(DefaultNumericWidth, DefaultLineHeight);
        nud.TabIndex = iTabIndex++;
        nud.Margin = new Padding(0, 0, 0, DefaultRowGap);
        nud.GotFocus += handleGotFocus;
        registerWidget(nud, "NumericUpDown", sLabel);
        if (!string.IsNullOrEmpty(sTip)) dFocusTips[nud] = sTip;
        bandTarget().Controls.Add(nud);
        if (ctlFirstFocusable == null) ctlFirstFocusable = nud;
        return nud;
    }

    // Start a new horizontal band. Controls added after this call sit side
    // by side on one row, until the next addBand or addSeparator. Returns
    // the band panel so a caller can adjust it if it wants to.
    // addSlider: a track bar with a Label above it.
    //
    // A slider is the right control for a quantity with a range and no exact
    // value worth typing -- how loud, how fast, how far a jump moves. Windows
    // gives it arrow keys, Page Up and Page Down, Home and End, and announces
    // the number as it changes, so nothing here speaks.
    public TrackBar addSlider(string sLabel, int iValue, int iMinimum, int iMaximum, int iStep, string sTip)
    {
        return addSlider(sLabel, iValue, iMinimum, iMaximum, iStep, sTip, null);
    }

    // fnValueText turns the slider's number into what a person would say --
    // "150 percent", "35 percent of the way through". Without it a reader
    // announces the position as a percentage of the range, which is a different
    // number and a misleading one.
    public TrackBar addSlider(string sLabel, int iValue, int iMinimum, int iMaximum, int iStep, string sTip,
        Func<int, string> fnValueText)
    {
        addFieldLabel(sLabel);
        LbcTrackBar bar = new LbcTrackBar();
        bar.valueText = fnValueText;
        bar.Minimum = iMinimum;
        bar.Maximum = iMaximum;
        bar.SmallChange = (iStep > 0) ? iStep : 1;
        bar.LargeChange = bar.SmallChange * 5;
        bar.TickFrequency = bar.SmallChange * 5;
        bar.TickStyle = TickStyle.None;
        if (iValue < iMinimum) iValue = iMinimum;
        if (iValue > iMaximum) iValue = iMaximum;
        bar.Value = iValue;
        bar.AutoSize = false;
        bar.Width = (pnlBand != null) ? DefaultBandFieldWidth : innerWidth();
        bar.Height = DefaultSliderHeight;
        bar.Margin = new Padding(0, 0, DefaultRowGap, DefaultRowGap);
        bar.TabIndex = iTabIndex++;
        bar.GotFocus += handleGotFocus;
        registerWidget(bar, "Slider", cleanLabel(sLabel));
        if (!string.IsNullOrEmpty(sTip)) dFocusTips[bar] = sTip;
        bandTarget().Controls.Add(bar);
        if (ctlFirstFocusable == null) ctlFirstFocusable = bar;
        return bar;
    }

    public FlowLayoutPanel addBand()
    {
        endBand();
        pnlBand = new FlowLayoutPanel();
        pnlBand.AccessibleRole = AccessibleRole.Grouping;
        pnlBand.AccessibleName = "";
        pnlBand.FlowDirection = FlowDirection.LeftToRight;
        // A BAND READS LEFT TO RIGHT AND WRAPS ONLY WHEN IT MUST. The dialog
        // widens to fit its widest band, up to DefaultMaxWidth; a band wider
        // than that continues on the next line, in the same reading order.
        pnlBand.WrapContents = true;
        pnlBand.MaximumSize = new Size(DefaultMaxWidth - DefaultPadding * 2 - 24, 0);
        pnlBand.AutoSize = true;
        pnlBand.AutoSizeMode = AutoSizeMode.GrowAndShrink;
        pnlBand.Margin = new Padding(0, 0, 0, DefaultRowGap);
        pnlBand.Padding = new Padding(0);
        pnlStack.Controls.Add(pnlBand);
        return pnlBand;
    }

    // Close the open band, so later controls go back to one per row.
    public void endBand() { pnlBand = null; }

    // Where the next control goes: the open band, or the stack.
    private Control bandTarget()
    {
        return pnlBand != null ? (Control) pnlBand : (Control) pnlStack;
    }

    // A push button on the current band -- the "..." button that fills in the
    // edit box beside it. Placed here rather than left to the caller so it
    // joins the tab order in the right place automatically.
    // addButton: a button with no tip of its own.
    //
    // A button in a BAND is a command that does work and leaves the dialog
    // standing -- Next track, Stop playback -- rather than a way out along the
    // bottom. Most carry a tip; this overload is for the ones whose caption
    // says the whole of it.
    public Button addButton(string sLabel) { return addButton(sLabel, null); }

    public Button addButton(string sLabel, string sTip)
    {
        Button btn = new Button();
        string sPlain = (sLabel ?? "").Replace("&", "");
        btn.Text = sLabel;
        btn.AutoSize = true;
        btn.AutoSizeMode = AutoSizeMode.GrowAndShrink;
        btn.MinimumSize = new Size(DefaultButtonWidth, DefaultLineHeight);
        btn.TabIndex = iTabIndex++;
        btn.UseVisualStyleBackColor = true;
        btn.Margin = new Padding(DefaultBandGap, 0, 0, 0);
        btn.GotFocus += handleGotFocus;
        registerWidget(btn, "Button", sPlain);
        if (!string.IsNullOrEmpty(sTip)) { dFocusTips[btn] = sTip; }
        bandTarget().Controls.Add(btn);
        return btn;
    }

    // addClosingButton: a button in a band that closes the dialog and reports
    // its label, as a bottom-row button does -- Default settings, which is not
    // a commit button and so, following Microsoft's dialog guidance, does not
    // sit with OK and Cancel (23 October 2026).
    public Button addClosingButton(string sLabel, string sTip)
    {
        Button btn = addButton(sLabel, sTip);
        string sPlain = (sLabel ?? "").Replace("&", "");
        btn.Click += delegate(object o, EventArgs e)
        {
            sBandResult = sPlain;
            frm.DialogResult = DialogResult.OK;
            frm.Close();
        };
        return btn;
    }

    // addChoiceButton: A CHOICE THAT SAYS WHAT IT HOLDS (23 November 2026, for DbDo's column groups). A button on a
    // line of its own, as wide as the dialog allows, whose caption is the choice and, in parentheses, what it holds:
    // "Look columns (name, country)". A long detail wraps onto further lines inside the button, so nothing is cut
    // off. It closes the dialog like a bottom-row button and reports the choice WITHOUT the detail, so callers test
    // "Look columns" as before, and Shift+F1 finds the choice's hint by that same name. The access key is the
    // caller's ampersand, so Alt+letter still chooses in one keystroke -- the reason this is a stack of buttons and
    // not a list box with an activate button, which would take two keys and lose the letters and the hints. The
    // detail's own ampersands are doubled, so a column named "R&B" is shown, not taken for an access key.
    public Button addChoiceButton(string sLabel, string sDetail)
    {
        Button btn = new Button();
        string sPlain = (sLabel ?? "").Replace("&", "");
        btn.Text = (sLabel ?? "") + (string.IsNullOrEmpty(sDetail) ? "" : " (" + sDetail.Replace("&", "&&") + ")");
        btn.AutoSize = false;
        btn.TextAlign = ContentAlignment.MiddleLeft;
        btn.TabIndex = iTabIndex++;
        btn.UseVisualStyleBackColor = true;
        btn.Margin = new Padding(0, 0, 0, DefaultRowGap);
        btn.GotFocus += handleGotFocus;
        registerWidget(btn, "Button", sPlain);
        bandTarget().Controls.Add(btn);
        // Sized once it has its parent's font: as wide as one line of the caption needs, from the dialog's usual
        // width up to its widest; then as tall as the caption, wrapped at that width, needs.
        const int iTextInset = 16;
        int iMaxWidth = DefaultMaxWidth - DefaultPadding * 2 - 24;
        Size szLine = TextRenderer.MeasureText(btn.Text, btn.Font);
        int iWidth = Math.Max(innerWidth(), Math.Min(iMaxWidth, szLine.Width + iTextInset));
        Size szWrapped = TextRenderer.MeasureText(btn.Text, btn.Font, new Size(iWidth - iTextInset, 0), TextFormatFlags.WordBreak);
        btn.Size = new Size(iWidth, Math.Max(DefaultButtonHeight, szWrapped.Height + 12));
        btn.Click += delegate(object o, EventArgs e)
        {
            sBandResult = sPlain;
            frm.DialogResult = DialogResult.OK;
            frm.Close();
        };
        if (ctlFirstFocusable == null) ctlFirstFocusable = btn;
        return btn;
    }

    // addHelpButton: Help as a button in a band rather than in the bottom row.
    // It opens the same Help box as F1 and leaves the dialog standing; with it
    // placed, runWithButtons adds no second Help button (23 October 2026).
    public Button addHelpButton(string sLabel, string sTip)
    {
        Button btn = addButton(string.IsNullOrEmpty(sLabel) ? "&Help" : sLabel, sTip);
        btn.Click += delegate(object o, EventArgs e) { showHelp(); };
        bHelpPlaced = true;
        return btn;
    }


    // addSeparator: a thin horizontal divider, for visually
    // grouping related fields. Not focusable.
    public void addSeparator()
    {
        endBand();
        Label sep = new Label();
        sep.Size = new Size(innerWidth(), 2);
        sep.BorderStyle = BorderStyle.Fixed3D;
        sep.Margin = new Padding(0, DefaultRowGap, 0, DefaultRowGap);
        bandTarget().Controls.Add(sep);
    }

    // ------- Widget lookup helpers -------
    //
    // Every widget added via add* methods is registered in
    // dWidgets under an auto-generated name of the form
    // <Kind>_<CleanedLabel>. These helpers let callers fetch
    // widgets by name without having to keep references.
    //
    // The name generator strips non-alphanumeric chars from
    // the label, replaces spaces with underscore, and appends
    // a 2/3/... suffix on collisions.

    public Control findControl(string sName)
    {
        if (string.IsNullOrEmpty(sName)) return null;
        Control ctl;
        if (dWidgets.TryGetValue(sName, out ctl)) return ctl;
        return null;
    }

    public TextBox       getTextBox(string sName)       { return findControl(sName) as TextBox; }
    public CheckBox      getCheckBox(string sName)      { return findControl(sName) as CheckBox; }
    public ComboBox      getComboBox(string sName)      { return findControl(sName) as ComboBox; }
    public ListBox       getListBox(string sName)       { return findControl(sName) as ListBox; }
    public RadioButton   getRadioButton(string sName)   { return findControl(sName) as RadioButton; }
    public NumericUpDown getNumericUpDown(string sName) { return findControl(sName) as NumericUpDown; }
    public Label         getLabel(string sName)         { return findControl(sName) as Label; }

    // Snapshot of every widget added so far, keyed by name.
    // Useful for callers that want to walk the whole dialog.
    public IDictionary<string, Control> widgets
    { get { return new Dictionary<string, Control>(dWidgets); } }

    // ------- Finish and show -------

    // runOkCancel: convenience wrapper. Returns true on OK.
    // layoutIntoForm: finish an adopted form -- size it to what was added and
    // set the control that opens with the focus -- without showing it. The
    // frame shows an MDI child, so this must not call ShowDialog.
    public bool layoutIntoForm()
    {
        if (ctlFirstFocusable != null) frm.ActiveControl = ctlFirstFocusable;
        Control ctlFocusLater = ctlInitialFocus != null ? ctlInitialFocus : ctlFirstFocusable;
        if (ctlFocusLater != null)
        {
            Control ctlOpenOn = ctlFocusLater;
            frm.Shown += delegate(object o, EventArgs e)
            {
                try
                {
                    ctlOpenOn.Focus();
                    TextBoxBase tbOpen = ctlOpenOn as TextBoxBase;
                    if (tbOpen != null && !tbOpen.ReadOnly && tbOpen.Text.Length > 0)
                    {
                        // A field opens selected; a document opens on its first
                        // line. The same Homer rule as for a dialog.
                        if (tbOpen.Multiline) { tbOpen.SelectionStart = 0; tbOpen.SelectionLength = 0; }
                        else tbOpen.SelectAll();
                    }
                }
                catch { }
            };
        }
        return true;
    }

    // THE LAST CHOICE IN EVERY PICK LIST (26 November 2026). A Homer pick list opens on the item chosen there
    // last time, and on its first item when there is no last time. Open Table in DbDo opened on whatever
    // table came first, not the one opened last, because only some lists remembered. Now every pick-one
    // list an LbcDialog makes remembers, keyed by the dialog's title and the list's label, and the choice is
    // noted when the dialog closes on any button but Cancel, Close or Help. A caller that starts a list on
    // something particular -- the current value of a cell, say -- keeps that start: the memory is used only
    // when the caller gives no start, or gives the first item. The history persists through the app's
    // historyRead and historyWrite hooks, or else the kit's own History.inix.
    private Dictionary<ListBox, string> dRememberedLists = new Dictionary<ListBox, string>();
    private void rememberListChoice(ListBox lb, IList<string> lsNames, string sSelected)
    {
        if (lsNames == null || lsNames.Count == 0) return;
        if (!string.IsNullOrEmpty(sSelected) && !string.Equals(sSelected, lsNames[0], StringComparison.OrdinalIgnoreCase)) return;
        string sKey = listChoiceKey(frm.Text, nameFromLabel());
        if (sKey.Length == 0) return;
        dRememberedLists[lb] = sKey;
        string sLast = lastChoiceIn(sKey, lsNames);
        if (sLast.Length == 0) return;
        for (int i = 0; i < lb.Items.Count; i++) if (string.Equals(lb.Items[i].ToString(), sLast, StringComparison.OrdinalIgnoreCase)) { lb.SelectedIndex = i; break; }
    }
    // listChoiceKey: letters and digits of the title and label, the same key LbcAsk.listDialog uses.
    private static string listChoiceKey(string sTitle, string sLabel)
    {
        System.Text.StringBuilder sb = new System.Text.StringBuilder();
        foreach (char c in (sTitle ?? "") + (sLabel ?? "")) if (char.IsLetterOrDigit(c)) sb.Append(c);
        return sb.ToString();
    }
    // noteListChoices: file the item each remembering list is on. runOkCancel and runWithButtons call it; a
    // dialog run with its own buttons (runPlain) calls it from the button that acts.
    public void noteListChoices()
    {
        foreach (KeyValuePair<ListBox, string> kv in dRememberedLists)
        {
            try { if (kv.Key.SelectedIndex >= 0) noteChoice(kv.Value, kv.Key.Items[kv.Key.SelectedIndex].ToString()); }
            catch (Exception) { }
        }
    }
    private void noteListChoicesFor(string sButton)
    {
        if (string.IsNullOrEmpty(sButton)) return;
        foreach (string sNot in new string[] { "Cancel", "Close", "Help" }) if (string.Equals(sButton, sNot, StringComparison.OrdinalIgnoreCase)) return;
        noteListChoices();
    }

    public bool runOkCancel()
    {
        return string.Equals(runWithButtons(new string[] { "OK", "Cancel" }),
                             "OK", StringComparison.OrdinalIgnoreCase);
    }

    // runWithButtons: add a button band at the bottom, show
    // modally, return the label of the button the user pressed
    // (or "" on Escape/close-box). The first label is the
    // AcceptButton (Enter); any "Cancel" or "Close" label is
    // the CancelButton (Escape).
    // Initial-focus override: when set, this control receives
    // focus once the dialog is shown (Focus() before Shown is a
    // no-op). Form-view record navigation uses it to land on
    // the same field across reopen cycles.
    private Control ctlInitialFocus;
    public void setInitialFocus(Control ctl) { ctlInitialFocus = ctl; }

    // wireUniversalKeys: Control+Enter, F1, Control+Home, Control+End and F7,
    // handled at form level. Every way of running a dialog wires these, so a
    // dialog that builds its own buttons is no poorer for it.
    // focusedControl: which control the keyboard is in, for a caller that needs
    // to know before claiming a key. Space belongs to a button that has focus
    // and to a box being typed in; anywhere else a dialog may take it.
    public Control focusedControl()
    {
        return deepActiveControl();
    }

    // deepActiveControl: the control that actually has focus.
    //
    // Form.ActiveControl is NOT that. It gives the active child of the form,
    // which for these dialogs is the panel holding everything, and asking it
    // for a ListBox got null every time -- which is the other half of why the
    // find keys did nothing. The chain has to be walked to the bottom.
    private Control deepActiveControl()
    {
        Control ctl = frm.ActiveControl;
        while (ctl is ContainerControl && ((ContainerControl) ctl).ActiveControl != null)
            ctl = ((ContainerControl) ctl).ActiveControl;
        // A band or the stack is a plain Panel rather than a ContainerControl,
        // so the focused control is found by asking the form what has focus.
        if (!(ctl is ListBox))
        {
            Control ctlFocused = findFocused(frm);
            if (ctlFocused != null) ctl = ctlFocused;
        }
        return ctl;
    }

    private static Control findFocused(Control ctlParent)
    {
        foreach (Control ctl in ctlParent.Controls)
        {
            if (ctl.Focused) return ctl;
            Control ctlInner = findFocused(ctl);
            if (ctlInner != null) return ctlInner;
        }
        return null;
    }

    private void wireUniversalKeys(Button btnDefault, bool bHelpHere)
    {
        // The jump, find and filter keys go through ProcessCmdKey, where
        // nothing can take them first.
        LbcForm lbcFrm = frm as LbcForm;
        if (lbcFrm != null)
            lbcFrm.dialogKey = delegate(Keys keyData)
            { return listKeyHandled(primaryList != null ? primaryList : deepActiveControl() as ListBox, keyData); };
        frm.KeyPreview = true;
        frm.KeyDown += delegate(object sender, KeyEventArgs evArgs)
        {
            // CONTROL+HOME AND CONTROL+END BELONG TO THE CONTROL THAT HAS
            // THEM. In a list they mean the first and last item, in every
            // Windows program and in FileDir, DbDo and EdSharp alike; in a
            // multiline box they mean the top and bottom of the text. Only
            // where the control has no use for them do they move between the
            // dialog's fields.
            Control ctlNow = deepActiveControl();
            TextBox tbActive = ctlNow as TextBox;
            bool bInMemo = (tbActive != null) && tbActive.Multiline;
            bool bInList = (ctlNow is ListBox);
            if (evArgs.KeyData == (Keys.Control | Keys.Enter) && btnDefault != null)
            {
                evArgs.Handled = true;
                evArgs.SuppressKeyPress = true;
                btnDefault.PerformClick();
            }
            else if (evArgs.KeyData == Keys.F1 && bHelpHere)
            {
                evArgs.Handled = true;
                evArgs.SuppressKeyPress = true;
                showHelp();
            }
            else if (evArgs.KeyData == (Keys.Shift | Keys.F1) && !(ctlNow is LbcTextBox))
            {
                // WHAT THIS CONTROL DOES, in one sentence, from any control
                // (2 November 2026). A text box answers for itself, the same way.
                evArgs.Handled = true;
                evArgs.SuppressKeyPress = true;
                Control ctlHintNow = ctlNow;
                string sTipNow = tipOf(ctlNow);
                LbcHints.answer(frm, "Shift+F1", "What This Does", LbcHints.allLevels(delegate(int iLevel) { return LbcHints.hintFor(ctlHintNow, sTipNow, iLevel); }));
            }
            else if (evArgs.KeyData == (Keys.Control | Keys.OemQuestion))
            {
                // WHERE AM I: Control+Slash in every Lbc dialog of every Homer app (9 November 2026; it was
                // Alt+Shift+Slash). Everything on the first press, a window to review on the second.
                evArgs.Handled = true;
                evArgs.SuppressKeyPress = true;
                Control ctlWhere = ctlNow;
                LbcHints.answer(frm, "Control+Slash", "Where Am I", LbcHints.allLevels(delegate(int iLevel) { return whereAmI(ctlWhere, iLevel); }));
            }
            else if (evArgs.KeyData == (Keys.Control | Keys.Home) && !bInMemo && !bInList)
            {
                evArgs.Handled = true;
                evArgs.SuppressKeyPress = true;
                focusFieldEdge(true);
            }
            else if (evArgs.KeyData == (Keys.Control | Keys.End) && !bInMemo && !bInList)
            {
                evArgs.Handled = true;
                evArgs.SuppressKeyPress = true;
                focusFieldEdge(false);
            }
            else if (evArgs.KeyData == Keys.F7)
            {
                evArgs.Handled = true;
                evArgs.SuppressKeyPress = true;
                pickFocusControl();
            }

        };
    }


    // runPlain: show a dialog that builds its own buttons.
    //
    // runWithButtons puts a row along the bottom and closes the dialog on any
    // of them, which is right for OK and Cancel and wrong for a dialog whose
    // buttons are commands. Here the caller has already added its buttons with
    // addButton; it says which one Enter should press and which one Escape
    // should press, and the dialog does the rest.
    public void runPlain(Button btnDefaultButton, Button btnCancelButton)
    {
        if (btnDefaultButton != null) frm.AcceptButton = btnDefaultButton;
        if (btnCancelButton != null) frm.CancelButton = btnCancelButton;
        wireUniversalKeys(btnDefaultButton, true);

        // The band engine sizes and places everything; a dialog that builds its
        // own buttons is laid out the same way as one that does not.
        layoutIntoForm();

        // ONE PLACE FOR FOCUS TO START. Setting ActiveControl and then focusing
        // something again once the window is up gives a screen reader two
        // arrivals to announce, and the dialog is read out twice -- which is
        // what opening the player sounded like.
        Control ctlStart = (ctlInitialFocus != null) ? ctlInitialFocus : ctlFirstFocusable;
        if (ctlStart != null) frm.ActiveControl = ctlStart;
        frm.ShowDialog(owner);
    }

    // close: shut the dialog from a button of the caller's own.
    public void close()
    {
        try { frm.Close(); }
        catch (Exception) { }
    }

    public string runWithButtons(string[] aButtonLabels)
    {
        return runWithButtons(aButtonLabels, true);
    }

    // Every Lbc dialog carries a Help button, placed rightmost in
    // the button row per Windows layout convention (and reachable
    // as Alt+H or F1). It describes the dialog's fields with
    // their tips plus the universal dialog keys. bAddHelp lets
    // the help dialog itself opt out, preventing recursion.
    public string runWithButtons(string[] aButtonLabels, bool bAddHelp)
    {
        return runWithButtons(aButtonLabels, bAddHelp, null);
    }

    // sDefaultLabel names the button Enter presses from anywhere. With
    // null, it is the first label -- so an app lists OK first. Passing
    // a label lets a Yes/No box keep the natural Yes-then-No order while
    // making No the default when that is the safer answer.
    public string runWithButtons(string[] aButtonLabels, bool bAddHelp, string sDefaultLabel)
    {
        string[] aGivenLabels = aButtonLabels;
        if (bAddHelp && !bHelpPlaced && Array.IndexOf(aButtonLabels, "Help") < 0)
        {
            List<string> lsAll = new List<string>(aButtonLabels);
            lsAll.Add("Help");
            aButtonLabels = lsAll.ToArray();
        }
        FlowLayoutPanel pnlButtonRow = new FlowLayoutPanel();
        pnlButtonRow.AccessibleRole = AccessibleRole.Grouping;
        pnlButtonRow.AccessibleName = "";
        pnlButtonRow.FlowDirection = FlowDirection.RightToLeft;
        pnlButtonRow.AutoSize = false;
        pnlButtonRow.Dock = DockStyle.Bottom;
        pnlButtonRow.Height = DefaultButtonHeight + DefaultPadding * 2;
        pnlButtonRow.Padding = new Padding(DefaultPadding);

        string sResult = "";
        Button btnAccept = null;
        // THE CALLER'S DEFAULT IS KEPT (12 October 2026, from an audit). A dialog that set its own default button
        // before running -- HomerDev's Send and Open, the player's Play -- had it replaced here by the first footer
        // button, so Enter in HomerDev's question box pressed Close. A default set by the caller now stays the
        // default, for Enter and for Control+Enter alike.
        Button btnCallerDefault = (sDefaultLabel == null) ? frm.AcceptButton as Button : null;
        Button btnCancel = null;
        Button btnNo = null;

        // Add buttons right-to-left so the visual order reads
        // left-to-right as given. RightToLeft FlowDirection
        // puts the first-added at the right; we want first-
        // given at the left, so iterate in reverse.
        //
        // Tab order is a separate matter, and it must follow the ORDER
        // GIVEN rather than the order added: one tab from the last field
        // should reach OK, then Cancel, and only then Help. Adding in
        // reverse used to number them backwards, so Help came first --
        // an odd thing to meet when you have finished typing.
        int[] aTabIndexes = new int[aButtonLabels.Length];
        for (int iGiven = 0; iGiven < aButtonLabels.Length; iGiven++) aTabIndexes[iGiven] = iTabIndex++;
        for (int i = aButtonLabels.Length - 1; i >= 0; i--)
        {
            string sLabel = aButtonLabels[i] ?? "";
            string sPlain = sLabel.Replace("&", "");
            Button btn = new Button();
            // The caller's own ampersand decides the access key, so a
            // dialog can avoid collisions -- "Cop&y" when Cancel already
            // has C. With no ampersand given, the first letter is used.
            // OK and Cancel are the exceptions: they get no access key at
            // all, because Control+Enter and Escape are their keys, and
            // an unnecessary Alt+O or Alt+C would only take a letter
            // another button may need.
            // Close too (6 November 2026): Escape is its key, as it is Cancel's.
            bool bNoAccessKey = string.Equals(sPlain, "OK", StringComparison.OrdinalIgnoreCase)
                             || string.Equals(sPlain, "Cancel", StringComparison.OrdinalIgnoreCase)
                             || string.Equals(sPlain, "Close", StringComparison.OrdinalIgnoreCase);
            if (bNoAccessKey) btn.Text = sPlain;
            else if (sLabel.IndexOf('&') >= 0) btn.Text = sLabel;
            else btn.Text = "&" + sPlain;
            // A label built at run time -- the name of the current
            // compiler, say -- can land on a letter another button
            // already claims, and two buttons answering one key is worse
            // than a button with none. The clash is resolved by moving
            // to the label's next unused letter, and if every letter is
            // taken the access key is dropped rather than duplicated.
            // Help takes Alt+H only when no field claims H (house rule, 29 October 2026; kit 1.414.0): a dialog
            // with an &Hour: list, such as the date and time picker, leaves Help on F1 alone.
            if (string.Equals(sPlain, "Help", StringComparison.OrdinalIgnoreCase) && btn.Text.IndexOf('&') >= 0
                && fieldClaimsLetter(frm, pnlButtonRow, 'H')) btn.Text = sPlain;
            int iAmp = btn.Text.IndexOf('&');
            if (iAmp >= 0 && iAmp + 1 < btn.Text.Length)
            {
                string sTaken = "";
                foreach (Control ctlDone in pnlButtonRow.Controls)
                {
                    int iOther = ctlDone.Text.IndexOf('&');
                    if (iOther >= 0 && iOther + 1 < ctlDone.Text.Length) sTaken += Char.ToUpper(ctlDone.Text[iOther + 1]);
                }
                if (sTaken.IndexOf(Char.ToUpper(btn.Text[iAmp + 1])) >= 0)
                {
                    // The next free word initial, by the shared rule above.
                    btn.Text = markTriggerLetter(btn.Text, sTaken);
                }
            }
            btn.Size = new Size(DefaultButtonWidth, DefaultButtonHeight);
            btn.TabIndex = aTabIndexes[i];
            btn.Margin = new Padding(DefaultRowGap, 0, 0, 0);
            btn.UseVisualStyleBackColor = true;

            string sCaptured = sLabel.Replace("&", "");
            if (bAddHelp && string.Equals(sCaptured, "Help", StringComparison.OrdinalIgnoreCase))
            {
                btn.Click += delegate(object o, EventArgs e) { showHelp(); };
            }
            else
            {
                btn.Click += delegate(object o, EventArgs e) {
                    if (string.Equals(sCaptured.Replace("&", ""), "OK", StringComparison.OrdinalIgnoreCase) && !checkPatterns()) return;
                    sResult = sCaptured;
                    frm.DialogResult = DialogResult.OK;
                    frm.Close();
                };
            }
            registerWidget(btn, "Button", sCaptured);
            string sOwnHint;
            if (dButtonHints.TryGetValue(sCaptured, out sOwnHint)) LbcHints.setHint(btn, sOwnHint);
            pnlButtonRow.Controls.Add(btn);
            if (i == 0 && sDefaultLabel == null) btnAccept = btn;
            if (sDefaultLabel != null && string.Equals(sCaptured, sDefaultLabel, StringComparison.OrdinalIgnoreCase)) btnAccept = btn;
            if (string.Equals(sCaptured, "Cancel", StringComparison.OrdinalIgnoreCase)
                || string.Equals(sCaptured, "Close", StringComparison.OrdinalIgnoreCase))
                btnCancel = btn;
            if (string.Equals(sCaptured, "No", StringComparison.OrdinalIgnoreCase)) btnNo = btn;
        }
        // ESCAPE ANSWERS NO (kit 1.315.0, 28 November 2026). A Yes and No question has no Cancel button, so Escape did
        // nothing: DbDo's "Delete the current record?" stayed open through Escape, focus on Yes, and the next Alt+Y --
        // meant for Say Yield -- answered Yes and deleted a record during testSay. Escape is Cancel's key from any control
        // in an Lbc dialog; with no Cancel, the safe answer, No, is what it presses.
        if (btnCancel == null && btnNo != null) btnCancel = btnNo;
        frm.Controls.Add(pnlButtonRow);
        if (btnCallerDefault != null) btnAccept = btnCallerDefault;
        if (btnAccept != null) frm.AcceptButton = btnAccept;
        if (btnCancel != null) frm.CancelButton = btnCancel;
        // Control+Enter presses the accept button regardless of
        // keyboard focus -- including inside a multi-line memo,
        // where plain Enter inserts a newline (AcceptsReturn) and
        // never reaches the AcceptButton. This is the classic
        // windowing-guidelines rule (Enter and Control+Return both
        // invoke the default action, Control+Return covering the
        // multiline case), and it gives every Lbc dialog one
        // universal "submit from anywhere" chord.
        // Universal dialog keys, handled at form level:
        //   Control+Enter  press the accept button from anywhere
        //                  (covers memos, where plain Enter
        //                  inserts a newline)
        //   F1             show the dialog's Help
        //   Control+Home   focus the FIRST field (excluding the
        //   Control+End    button row) / the LAST field -- except
        //                  inside a multi-line memo, where these
        //                  chords keep their caret meaning
        //                  (start / end of text), which a text
        //                  editor's muscle memory expects.
        //   F7             list every focusable control in
        //                  navigation order; OK moves focus to
        //                  the chosen one.
        wireUniversalKeys(btnAccept, bAddHelp);
        // Single-button confirmation dialogs (e.g., the read-only
        // memo dialog used by Invoke-Script and the speech-only
        // double-press) typically only carry an "OK" button. With
        // no explicit Cancel button, the user would otherwise
        // have to Tab to OK and press Enter or Space to dismiss
        // -- Escape would do nothing. Wire that one button as
        // BOTH AcceptButton and CancelButton so Escape, Enter,
        // and the click all close the dialog with the same
        // result. This matches the LbcDialog principle "minimum
        // keystrokes to dismiss" and the user expectation that
        // Escape always works.
        if (btnCancel == null && btnAccept != null
            && aGivenLabels.Length == 1)
            frm.CancelButton = btnAccept;

        int iContentHeight = computeStackHeight();
        int iTotalHeight = iContentHeight + pnlButtonRow.Height
                         + lblStatusBar.Height + 8;
        if (iTotalHeight > DefaultMaxHeight) iTotalHeight = DefaultMaxHeight;
        if (iTotalHeight < 200) iTotalHeight = 200;
        frm.ClientSize = new Size(computeStackWidth(), iTotalHeight);

        if (ctlFirstFocusable != null) frm.ActiveControl = ctlFirstFocusable;
        // THE FIELD THAT OPENS WITH THE FOCUS HAS ITS TEXT SELECTED.
        //
        // Windows convention for a data-entry field: highlighting the whole
        // value lets somebody type, or paste with Control+V, and replace what
        // was there -- or press Tab to leave it alone. WinForms selects the
        // text when a box is reached by Tab, but not when the box is simply
        // made the active control before the form opens, which is how this
        // one starts. So it is done explicitly, on Shown.
        //
        // A MULTILINE box is the exception. Its value is a document, not a
        // field, and the Homer rule is that the caret opens on the FIRST
        // line of it rather than at the end or across the whole of it.
        //
        // Only where there is something to select, and only for an editable
        // box: selecting the whole of a read-only field says nothing useful.
        Control ctlFocusLater = ctlInitialFocus != null ? ctlInitialFocus : ctlFirstFocusable;
        if (ctlFocusLater != null)
        {
            Control ctlOpenOn = ctlFocusLater;
            frm.Shown += delegate(object o, EventArgs e)
            {
                try
                {
                    ctlOpenOn.Focus();
                    TextBoxBase tbOpen = ctlOpenOn as TextBoxBase;
                    if (tbOpen != null && !tbOpen.ReadOnly && tbOpen.Text.Length > 0)
                    {
                        if (tbOpen.Multiline) { tbOpen.SelectionStart = 0; tbOpen.SelectionLength = 0; }
                        else tbOpen.SelectAll();
                    }
                }
                catch { }
            };
        }
        frm.ShowDialog(owner);
        if (sResult == "" && sBandResult != null) sResult = sBandResult;
        noteListChoicesFor(sResult);
        return sResult;
    }

    // commandKey: hand the dialog a key to claim before its controls see it.
    // See LbcForm.commandKey for why KeyPreview is not always enough. The
    // dialog wraps its form, so the app sets this here and never has to know
    // which class holds the override.
    public Func<Keys, bool> commandKey
    {
        set { LbcForm lbcFrm = frm as LbcForm; if (lbcFrm != null) lbcFrm.commandKey = value; }
    }

    // form: outer access for callers who need to tweak something
    // the high-level API doesn't expose (e.g., add an Icon).
    public Form form { get { return frm; } }

    public void Dispose()
    {
        if (frm != null) { frm.Dispose(); frm = null; }
    }

    // ------- Internal helpers (kept private) -------

    // currentLabelOrNull: the most-recently-added Label, if the
    // last control added was a Label. Returns null if the last
    // control was something else (or the stack is empty). Used
    // by bare-control adders to inherit the accessible name
    // from an immediately-preceding Label, mirroring the Homer
    // LbC convention where AddTextBox after AddLabel automatically
    // gets the label's AccessibleName.
    private Label currentLabelOrNull()
    {
        Control ctlWhere = bandTarget();
        int iCount = ctlWhere.Controls.Count;
        if (iCount == 0) return null;
        return ctlWhere.Controls[iCount - 1] as Label;
    }

    // handleGotFocus: status-bar tip update on focus.
    // showHelp: the Help button / F1 target. Lists the dialog's
    // fields in layout order with their focus tips, then the
    // universal dialog keys. Shown in a read-only memo so the
    // user can arrow through it line by line; the help dialog
    // suppresses its own Help button (bAddHelp false) to avoid
    // recursion.
    public void showHelp()
    {
        string sTip;
        StringBuilder sbHelp = new StringBuilder();
        sbHelp.AppendLine("Fields in this dialog:");
        foreach (Control ctl in stackFields())
        {
            if (ctl is Label) continue;
            string sName = fieldName(ctl);
            sbHelp.Append("  ").Append(sName);
            if (dFocusTips.TryGetValue(ctl, out sTip) && !string.IsNullOrEmpty(sTip))
                sbHelp.Append(" -- ").Append(sTip);
            sbHelp.AppendLine();
        }
        if (!string.IsNullOrEmpty(helpNote))
        {
            sbHelp.AppendLine();
            sbHelp.AppendLine(helpNote.TrimEnd());
        }
        sbHelp.AppendLine();
        sbHelp.AppendLine("Dialog keys:");
        sbHelp.AppendLine("  Control+Enter presses the accept button from anywhere.");
        sbHelp.AppendLine("  Control+Home and Control+End move to the first and last field (outside multi-line text, where they move the caret).");
        sbHelp.AppendLine("  Escape cancels. F1 shows this help.");
        sbHelp.AppendLine("  F7 lists the dialog's controls in navigation order; choose one and press OK to focus it (type a letter to jump in the list).");
        sbHelp.AppendLine("  In text fields: Control+C copies the current line when nothing is selected, Alt+C appends, Control+X cuts the line, Control+D deletes it, F8 and Shift+F8 start and complete a selection, Control+F8 copies all, Alt+F8 reads all, Alt+Y says counts, Shift+F1 speaks the field tip.");
        sbHelp.AppendLine("  In lists: Control+C copies the current item, Alt+C appends it; Control+J then F3 search the list.");
        // VERSION, AND THE OFFER TO UPDATE. When the app has configured
        // Elevate, the box ends with what version this is and whether a
        // newer one is on the web, and its buttons become Yes and No:
        // Yes is the default when a newer version exists, No when this is
        // the newest. When the web could not be checked, OK alone, as
        // before. Yes fetches the setup program and starts it.
        int iVersionOutcome = Elevate.isConfigured ? Elevate.check() : Elevate.iNotConfigured;
        string sVersionLine = Elevate.describe(iVersionOutcome);
        bool bOfferUpdate = iVersionOutcome == Elevate.iNewer || iVersionOutcome == Elevate.iCurrent;
        if (sVersionLine != "")
        {
            sbHelp.AppendLine();
            sbHelp.AppendLine("Version:");
            sbHelp.Append("  ").AppendLine(sVersionLine);
            if (bOfferUpdate) sbHelp.AppendLine("  Update to the version on the web now? Yes fetches it and starts its setup program.");
        }
        using (LbcDialog dlgHelp = new LbcDialog("Help: " + frm.Text, frm))
        {
            TextBox tbHelp = dlgHelp.addMemo(sbHelp.ToString(), null);
            tbHelp.ReadOnly = true;
            if (!bOfferUpdate)
            {
                dlgHelp.runWithButtons(new string[] { "OK" }, false);
                return;
            }
            string sAnswer = dlgHelp.runWithButtons(new string[] { "Yes", "No" }, false,
                iVersionOutcome == Elevate.iNewer ? "Yes" : "No");
            if (!string.Equals(sAnswer, "Yes", StringComparison.OrdinalIgnoreCase)) return;
            if (!Elevate.update())
                MessageBox.Show(frm, "The setup program could not be fetched. It is at " + Elevate.repoUrl + "/releases.", "Version", MessageBoxButtons.OK, MessageBoxIcon.Information);
        }
    }

    // pickFocusControl: the F7 control list. Presents every
    // focusable control in the dialog -- content fields first in
    // navigation (tab) order, then the button row in visual
    // left-to-right order -- in a list box. The ListBox's native
    // type-a-letter behavior gives navigation by initial letter;
    // invoking OK moves focus to the chosen control. The idiom
    // mirrors a screen reader's elements list (JAWS Insert+F7),
    // scoped to the dialog. The chooser suppresses its own Help
    // button to stay lightweight; F7 inside it simply lists the
    // chooser's controls, which is harmless.
    private void pickFocusControl()
    {
        Dictionary<string, Control> dByName = new Dictionary<string, Control>();
        List<string> lsNames = new List<string>();
        string sCurrent = null;
        foreach (Control ctl in stackFields())
            addFocusEntry(ctl, lsNames, dByName);
        // The button row is a sibling FlowLayoutPanel whose
        // Controls collection is stored right-to-left (see
        // runWithButtons); reverse it for navigation order.
        foreach (Control ctlTop in frm.Controls)
        {
            FlowLayoutPanel pnlRow = ctlTop as FlowLayoutPanel;
            if (pnlRow == null || pnlRow == pnlStack) continue;
            List<Control> lsRow = new List<Control>();
            foreach (Control ctl in pnlRow.Controls) lsRow.Add(ctl);
            lsRow.Reverse();
            foreach (Control ctl in lsRow) addFocusEntry(ctl, lsNames, dByName);
        }
        if (lsNames.Count == 0) { Say.say("No focusable controls"); return; }
        Control ctlActive = frm.ActiveControl;
        foreach (KeyValuePair<string, Control> pair in dByName)
        {
            if (pair.Value == ctlActive) { sCurrent = pair.Key; break; }
        }
        using (LbcDialog dlgPick = new LbcDialog("Controls: " + frm.Text, frm))
        {
            ListBox lb = dlgPick.addListBox("Choose a control to focus:",
                lsNames, sCurrent != null ? sCurrent : lsNames[0]);
            if (!string.Equals(dlgPick.runWithButtons(new string[] { "OK", "Cancel" }, false),
                    "OK", StringComparison.OrdinalIgnoreCase)) return;
            string sChosen = (lb.SelectedItem != null) ? lb.SelectedItem.ToString() : null;
            Control ctlTarget;
            if (sChosen != null && dByName.TryGetValue(sChosen, out ctlTarget))
                ctlTarget.Focus();
        }
    }

    // pressButton: programmatically invoke a button-row button
    // by its label (mnemonics ignored) -- the hook form-view
    // keys use to close-with-save (OK) or close-discarding
    // (Cancel) from inside a field handler, reusing the
    // button's own wiring.
    public bool pressButton(string sLabel)
    {
        foreach (Control ctlTop in frm.Controls)
        {
            FlowLayoutPanel pnlRow = ctlTop as FlowLayoutPanel;
            if (pnlRow == null || pnlRow == pnlStack) continue;
            foreach (Control ctl in pnlRow.Controls)
            {
                Button btn = ctl as Button;
                if (btn != null && string.Equals(btn.Text.Replace("&", ""), sLabel,
                        StringComparison.OrdinalIgnoreCase))
                { btn.PerformClick(); return true; }
            }
        }
        return false;
    }

    // addFocusEntry: register one focusable control under a
    // unique display name (AccessibleName, else button text, else
    // type name; duplicates get a numeric suffix).
    private void addFocusEntry(Control ctl, List<string> lsNames, Dictionary<string, Control> dByName)
    {
        if (ctl is Label || !ctl.CanSelect || !ctl.Visible) return;
        string sBase = fieldName(ctl);
        string sName = sBase;
        int iSuffix = 2;
        while (dByName.ContainsKey(sName)) { sName = sBase + " " + iSuffix; iSuffix++; }
        lsNames.Add(sName);
        dByName[sName] = ctl;
    }

    // focusFieldEdge: Control+Home/End target -- the first or
    // last selectable field in the content stack. The button row
    // lives outside pnlStack, so OK, Cancel, and Help are
    // excluded by construction.
    private void focusFieldEdge(bool bFirst)
    {
        Control ctlTarget = null;
        foreach (Control ctl in stackFields())
        {
            if (ctl is Label || !ctl.CanSelect) continue;
            ctlTarget = ctl;
            if (bFirst) break;
        }
        if (ctlTarget != null) ctlTarget.Focus();
    }

    // setStatusText: put a message on the dialog's status line --
    // the same line that shows focus tips, so the user already
    // knows where to look (and JAWS users can reread it with the
    // say-status-bar hotkey).
    public void setStatusText(string sText)
    {
        sStatusTip = sText ?? "";
        paintStatus();
    }

    // appendStatus: add a message to the status line, after whatever is
    // already there.
    //
    // Speech is gone the moment it is said. McTwit answered that years ago: a
    // command clears the status line and writes its own name there, and every
    // message it produces afterwards is both spoken and appended, so the line
    // ends up holding the whole of what was said. A screen reader has a key for
    // reading the status bar, so the person can go back over it at their own
    // pace instead of asking the program to say it all again.
    //
    // The next control to take focus replaces the line with its own tip, which
    // is right: the transcript belongs to the command that produced it.
    // setStatusExtra: a standing note on the status line, kept beside whatever
    // tip the control with focus put there.
    //
    // For a dialog that has something worth reporting continuously -- what is
    // playing, and how far in. It is NOT a live region and nothing announces
    // it: it sits there to be read with the screen reader's own key for the
    // status line, when the person wants it and not before.
    public void setStatusExtra(string sText)
    {
        sStatusExtra = sText ?? "";
        paintStatus();
    }

    private void paintStatus()
    {
        // A STATUS LINE CARRIES STATUS, AND NOTHING ELSE.
        //
        // It held two things: the dialog's standing note, and the tip for the
        // control with focus. Putting the note first was not enough -- the tip
        // is a sentence of instruction, and somebody who presses the key for
        // the status line wants to know where playback is, not to be told again
        // what the queue does. Where a dialog has a note, the note is the whole
        // line. Where it has none, the tip still has a place to be read, which
        // is what tips were for in dialogs that report nothing.
        if (lblStatusBar == null) return;
        lblStatusBar.Text = (!string.IsNullOrEmpty(sStatusExtra)) ? sStatusExtra : (sStatusTip ?? "");
    }


    public void appendStatus(string sText)
    {
        if (lblStatusBar == null || string.IsNullOrEmpty(sText)) return;
        sStatusTip = (sStatusTip.Length > 0) ? (sStatusTip + "   " + sText) : sText;
        paintStatus();
    }


    private void handleGotFocus(object sender, EventArgs evArgs)
    {
        Control ctl = sender as Control;
        string sTip = "";
        if (ctl != null) dFocusTips.TryGetValue(ctl, out sTip);
        sStatusTip = sTip ?? "";
        paintStatus();
    }


    // handleMemoGotFocus: while a memo has focus, Enter must
    // insert a newline instead of submitting. Clear the form's
    // AcceptButton (remembering it for restore on LostFocus).
    // Also update the status bar.
    private void handleMemoGotFocus(object sender, EventArgs evArgs)
    {
        // ENTER IS ONLY TAKEN AWAY FROM A BOX THAT CAN USE IT. The default
        // button is cleared while a memo has focus so that Enter makes a new
        // line instead of submitting -- which is right for a box being written
        // in, and wrong for a read-only one, where Enter did nothing at all.
        TextBox tbArriving = sender as TextBox;
        bool bWritable = (tbArriving != null) && !tbArriving.ReadOnly;
        if (bWritable)
        {
            if (frm.AcceptButton != null)
                btnSavedAccept = frm.AcceptButton as Button;
            frm.AcceptButton = null;
        }
        handleGotFocus(sender, evArgs);

        // A MULTILINE BOX STARTS AT ITS BEGINNING.
        //
        // WinForms leaves the caret where the text ended, so arriving at a memo
        // by Tab put the cursor at the bottom of it, and a screen reader user
        // reading from there is reading the end of something they have not yet
        // heard the start of. Set just after the control finishes arriving,
        // because setting it during the focus event is undone by the control's
        // own handling.
        TextBox tb = sender as TextBox;
        if (tb == null || !tb.Multiline) return;
        try
        {
            tb.BeginInvoke((MethodInvoker) delegate
            {
                try { tb.SelectionStart = 0; tb.SelectionLength = 0; tb.ScrollToCaret(); }
                catch (Exception) { }
            });
        }
        catch (Exception) { }
    }

    // handleMemoLostFocus: restore the AcceptButton when the
    // memo loses focus, so Enter from a subsequent single-line
    // field submits as expected.
    private void handleMemoLostFocus(object sender, EventArgs evArgs)
    {
        if (btnSavedAccept != null && frm.AcceptButton == null)
            frm.AcceptButton = btnSavedAccept;
    }

    // ------- EdSharp-style text-edit hotkeys -------
    //
    // When the focused control inside the LbcDialog is a single-
    // line TextBox (Name starts with "TextBox_") or a multi-line
    // memo (Name starts with "Memo_"), the following hotkeys are
    // recognized in addition to standard text-edit behavior:
    //
    //   Ctrl+C    Copy. If text is selected, copy selection
    //             (default behavior). If no selection, copy the
    //             current line to the clipboard.
    //   Alt+C     Append to clipboard. If selected, append the
    //             selection; if no selection, append the current
    //             line. Preserves the existing clipboard content;
    //             the new piece is added on a fresh line.
    //   Ctrl+X    Cut. If selected, cut the selection (default).
    //             If no selection, cut the current line and
    //             speak the next line as feedback.
    //   Alt+X     Cut + append. Like Alt+C but removes the cut
    //             text from the buffer after appending.
    //   F8        Mark the start of a selection at the current
    //             caret position. The position is stashed in
    //             tb.Tag. The character at the start is spoken
    //             as a confirmation.
    //   Shift+F8  Complete the selection from the saved start to
    //             the current caret. Highlights the range; the
    //             length is announced.
    //   Ctrl+F8   Copy ALL text in the field to the clipboard.
    //             Status bar reports "Copy All".
    //   Alt+F8    Speak ALL text in the field via the live
    //             region. Status bar reports "Read All".
    //   Ctrl+D    Delete the current line. The next line is
    //             spoken as feedback so the user knows where the
    //             caret ended up.
    //
    // None of the above conflicts with standard control behavior:
    // F8, Shift+F8, Ctrl+F8, Alt+F8 are unbound in standard
    // WinForms TextBoxes; Ctrl+D is unbound; the Ctrl+C / Ctrl+X
    // overrides only act when there is no selection (the standard
    // Copy and Cut don't do anything without a selection); the
    // Alt+ variants are unbound. Pattern adapted from HomerLbc's
    // EdSharp-style hotkeys; see HomerLbc_40.js lines 995-1162.
    //
    // Master enable flag: [Lbc] extraKeys in DbDo.inix, default Y.
    // When N, all of the above hotkeys are passed through to
    // standard control handling.

    private static bool? bExtraKeysCached = null;
    private static bool isExtraKeysOn()
    {
        if (bExtraKeysCached.HasValue) return bExtraKeysCached.Value;
        bool bDefault = true;
        try
        {
            string sIniPath = Path.Combine(
                Path.GetDirectoryName(Application.ExecutablePath) ?? ".",
                "EdSharp.inix");
            if (!File.Exists(sIniPath)) { bExtraKeysCached = bDefault; return bDefault; }
            bool bInLbcSection = false;
            foreach (string sLine in File.ReadAllLines(sIniPath))
            {
                string sTrim = sLine.Trim();
                if (sTrim.Length == 0 || sTrim.StartsWith(";") || sTrim.StartsWith("#")) continue;
                if (sTrim.StartsWith("["))
                {
                    bInLbcSection = sTrim.Equals("[Lbc]", StringComparison.OrdinalIgnoreCase);
                    continue;
                }
                if (!bInLbcSection) continue;
                int iEq = sTrim.IndexOf('=');
                if (iEq <= 0) continue;
                string sName = sTrim.Substring(0, iEq).Trim();
                if (!sName.Equals("extraKeys", StringComparison.OrdinalIgnoreCase)) continue;
                string sVal = sTrim.Substring(iEq + 1).Trim();
                if (sVal.Length == 0) { bExtraKeysCached = bDefault; return bDefault; }
                char c = sVal[0];
                bExtraKeysCached = !(c == 'N' || c == 'n' || c == '0' || c == 'F' || c == 'f');
                return bExtraKeysCached.Value;
            }
        }
        catch { /* tolerate; fall through to default */ }
        bExtraKeysCached = bDefault;
        return bDefault;
    }

    // textEditEligible: is the focused control a single-line text
    // box or a multi-line memo that DbDo registered via the
    // standard add* methods? Pattern matches the Name prefix that
    // registerWidget assigns (TextBox_ or Memo_).
    private static TextBox textEditEligible(Control ctl)
    {
        TextBox tb = ctl as TextBox;
        if (tb == null) return null;
        string sName = tb.Name ?? "";
        if (!sName.StartsWith("TextBox_") && !sName.StartsWith("Memo_")) return null;
        if (tb.ReadOnly) return null;
        return tb;
    }

    // onFormKeyDown: form-level KeyDown handler for the LbcDialog.
    // Frm.KeyPreview is on, so this fires before the focused
    // control sees the key. We intercept the nine EdSharp-style
    // chords listed in the section header and pass everything
    // else through.
    private void onFormKeyDown(object sender, KeyEventArgs evArgs)
    {
        if (!isExtraKeysOn()) return;
        // GetFocus via active control on the form.
        Control ctl = getActiveControl();
        TextBox tb = textEditEligible(ctl);
        if (tb == null) return;

        Keys k = evArgs.KeyData;
        bool bHandled = true;

        if      (k == Keys.F8)                          textEditStartSelection(tb);
        else if (k == (Keys.Shift   | Keys.F8))         textEditCompleteSelection(tb);
        else if (k == (Keys.Control | Keys.F8))         textEditCopyAll(tb);
        else if (k == (Keys.Alt     | Keys.F8))         textEditReadAll(tb);
        else if (k == (Keys.Control | Keys.C))          { if (tb.SelectionLength > 0) bHandled = false; else textEditCopyLine(tb); }
        else if (k == (Keys.Alt     | Keys.C))          textEditAppendLineToClipboard(tb);
        else if (k == (Keys.Control | Keys.X))          { if (tb.SelectionLength > 0) bHandled = false; else textEditCutLine(tb); }
        else if (k == (Keys.Alt     | Keys.X))          textEditCutAppend(tb);
        else if (k == (Keys.Control | Keys.D))          textEditDeleteLine(tb);
        else                                            bHandled = false;

        if (bHandled)
        {
            evArgs.Handled = true;
            evArgs.SuppressKeyPress = true;
        }
    }

    // getActiveControl: walk the active-control chain to find the
    // deepest focused control. Form.ActiveControl can return a
    // container; we descend through ContainerControls to the leaf.
    private Control getActiveControl()
    {
        Control ctl = frm.ActiveControl;
        while (ctl is ContainerControl)
        {
            Control child = ((ContainerControl)ctl).ActiveControl;
            if (child == null || child == ctl) break;
            ctl = child;
        }
        return ctl;
    }

    // Compute the (start, length) of the line containing the
    // current caret in tb. Used by every line-oriented hotkey.
    // The line END is computed as the start of the NEXT line
    // minus 1 (to exclude the trailing newline), or the end of
    // the text when on the last line.
    private static void textEditCurrentLineRange(TextBox tb, out int iStart, out int iLength)
    {
        int iCaret = tb.SelectionStart + tb.SelectionLength;
        int iRow = tb.GetLineFromCharIndex(iCaret);
        iStart = tb.GetFirstCharIndexFromLine(iRow);
        int iEnd = tb.GetFirstCharIndexFromLine(iRow + 1);
        if (iEnd <= 0) iEnd = tb.TextLength;
        else iEnd--;
        iLength = iEnd - iStart;
        if (iLength < 0) iLength = 0;
    }

    // F8 -- mark the start of a selection at the current caret.
    // The position is stored in tb.Tag as a boxed int. The char
    // at the start is spoken as a confirmation.
    private void textEditStartSelection(TextBox tb)
    {
        int iCaret = tb.SelectionStart + tb.SelectionLength;
        tb.Tag = iCaret;
        lblStatusBar.Text = "Start Selection";
        string sCh = iCaret < tb.TextLength ? tb.Text.Substring(iCaret, 1) : "end";
        Say.say("Start selection " + sCh);
    }

    // Shift+F8 -- complete a selection from the saved start to
    // the current caret. If no start was saved, fall back to
    // marking start at the current caret (so the user can press
    // F8 then Shift+F8 after another navigation step in either
    // order). Length is announced.
    private void textEditCompleteSelection(TextBox tb)
    {
        if (tb.Tag == null)
        {
            textEditStartSelection(tb);
            return;
        }
        int iStart;
        try { iStart = (int)tb.Tag; }
        catch { textEditStartSelection(tb); return; }
        int iEnd = tb.SelectionStart + tb.SelectionLength;
        if (iEnd < iStart) { int t = iStart; iStart = iEnd; iEnd = t; }
        int iLength = iEnd - iStart;
        tb.Select(iStart, iLength);
        lblStatusBar.Text = "Complete Selection, " + iLength + " character" + (iLength == 1 ? "" : "s");
        Say.say("Selected " + iLength + " character" + (iLength == 1 ? "" : "s"));
    }

    // Ctrl+F8 -- copy ALL text in the field to the clipboard.
    private void textEditCopyAll(TextBox tb)
    {
        try
        {
            Clipboard.SetText(tb.Text.Length == 0 ? " " : tb.Text);
            lblStatusBar.Text = "Copy All";
            Say.say("Copied all, " + tb.TextLength + " character" + (tb.TextLength == 1 ? "" : "s"));
        }
        catch { Say.say("Could not copy"); }
    }

    // Alt+F8 -- speak ALL text in the field via the live region.
    private void textEditReadAll(TextBox tb)
    {
        lblStatusBar.Text = "Read All";
        Say.say(tb.Text);
    }

    // Ctrl+C with no selection -- copy the current line.
    private void textEditCopyLine(TextBox tb)
    {
        int iStart, iLength;
        textEditCurrentLineRange(tb, out iStart, out iLength);
        string sLine = tb.Text.Substring(iStart, iLength);
        try { Clipboard.SetText(sLine.Length == 0 ? " " : sLine); }
        catch { Say.say("Could not copy"); return; }
        lblStatusBar.Text = "Copy Line";
        Say.say("Copied line");
    }

    // Alt+C -- append the current line (or selection) to the
    // existing clipboard contents, separated by a newline.
    private void textEditAppendLineToClipboard(TextBox tb)
    {
        string sExisting;
        try { sExisting = Clipboard.GetText() ?? ""; }
        catch { sExisting = ""; }
        if (sExisting.Length > 0 && !sExisting.EndsWith("\n")) sExisting += "\r\n";
        string sAdd;
        if (tb.SelectionLength > 0)
        {
            sAdd = tb.SelectedText;
        }
        else
        {
            int iStart, iLength;
            textEditCurrentLineRange(tb, out iStart, out iLength);
            sAdd = tb.Text.Substring(iStart, iLength);
        }
        try { Clipboard.SetText(sExisting + sAdd); }
        catch { Say.say("Could not append"); return; }
        lblStatusBar.Text = "Append to Clipboard";
        Say.say("Appended");
    }

    // Ctrl+X with no selection -- cut the current line.
    private void textEditCutLine(TextBox tb)
    {
        int iStart, iLength;
        textEditCurrentLineRange(tb, out iStart, out iLength);
        // Include the trailing newline if there is a next line
        // so the cut doesn't leave a blank line behind.
        int iCutLen = iLength;
        if (iStart + iLength < tb.TextLength)
            iCutLen = iLength + 1; // include "\n" or "\r"
        // Account for possible "\r\n" sequence -- TextBox uses
        // "\r\n" line endings on Windows; the row index treats
        // a single "\r\n" as one line break, so iEnd-1 already
        // excludes the "\n"; we also strip the "\r" by extending
        // by 1.
        if (iCutLen > 0 && iStart + iCutLen < tb.TextLength
            && tb.Text[iStart + iCutLen] == '\n')
            iCutLen++;
        string sLine = tb.Text.Substring(iStart, iCutLen);
        try { Clipboard.SetText(sLine.Length == 0 ? " " : sLine); }
        catch { Say.say("Could not cut"); return; }
        tb.Text = tb.Text.Remove(iStart, iCutLen);
        tb.SelectionStart = Math.Min(iStart, tb.TextLength);
        tb.SelectionLength = 0;
        lblStatusBar.Text = "Cut Line";
        // Speak the next line as feedback (the line that's now
        // at the caret).
        int iNextStart, iNextLen;
        textEditCurrentLineRange(tb, out iNextStart, out iNextLen);
        string sNext = tb.Text.Substring(iNextStart, iNextLen);
        Say.say(sNext.Length > 0 ? "Cut, now: " + sNext : "Cut, end of text");
    }

    // Alt+X -- cut current line / selection AND append to
    // clipboard. After the cut, the clipboard holds existing
    // contents plus the cut text (separator is a newline).
    private void textEditCutAppend(TextBox tb)
    {
        string sExisting;
        try { sExisting = Clipboard.GetText() ?? ""; }
        catch { sExisting = ""; }
        if (sExisting.Length > 0 && !sExisting.EndsWith("\n")) sExisting += "\r\n";

        string sAdd;
        int iStart, iLength;
        if (tb.SelectionLength > 0)
        {
            iStart = tb.SelectionStart;
            iLength = tb.SelectionLength;
            sAdd = tb.SelectedText;
        }
        else
        {
            textEditCurrentLineRange(tb, out iStart, out iLength);
            sAdd = tb.Text.Substring(iStart, iLength);
            // Include trailing "\n" so cut doesn't leave blank line
            if (iStart + iLength < tb.TextLength) iLength++;
            if (iLength > 0 && iStart + iLength < tb.TextLength
                && tb.Text[iStart + iLength] == '\n') iLength++;
        }
        try { Clipboard.SetText(sExisting + sAdd); }
        catch { Say.say("Could not append"); return; }
        tb.Text = tb.Text.Remove(iStart, iLength);
        tb.SelectionStart = Math.Min(iStart, tb.TextLength);
        tb.SelectionLength = 0;
        lblStatusBar.Text = "Cut and Append";
        Say.say("Cut, appended");
    }

    // Ctrl+D -- delete the current line; speak the next line as
    // feedback. Does not touch the clipboard.
    private void textEditDeleteLine(TextBox tb)
    {
        int iStart, iLength;
        textEditCurrentLineRange(tb, out iStart, out iLength);
        int iCutLen = iLength;
        if (iStart + iLength < tb.TextLength) iCutLen++;
        if (iCutLen > 0 && iStart + iCutLen < tb.TextLength
            && tb.Text[iStart + iCutLen] == '\n') iCutLen++;
        tb.Text = tb.Text.Remove(iStart, iCutLen);
        tb.SelectionStart = Math.Min(iStart, tb.TextLength);
        tb.SelectionLength = 0;
        lblStatusBar.Text = "Delete Line";
        int iNextStart, iNextLen;
        textEditCurrentLineRange(tb, out iNextStart, out iNextLen);
        string sNext = tb.Text.Substring(iNextStart, iNextLen);
        Say.say(sNext.Length > 0 ? "Deleted, now: " + sNext : "Deleted, end of text");
    }

    // registerWidget: store the control under an auto-generated
    // name <Kind>_<CleanedLabel> in dWidgets. On collisions a
    // numeric suffix is appended (TextBox_Name, TextBox_Name_2).
    // fieldName: what to call a control in Help and in the F7 list.
    //
    // Taken from the Label above it, or from its own caption, at the moment it
    // is needed. NOT from AccessibleName, which is deliberately left alone: a
    // control whose accessible name repeats its own caption or its label is a
    // control some screen readers announce twice.
    // stackFields: every control the person can reach, in keyboard order, with
    // bands and inline rows flattened. Help, the F7 control list and
    // Control+Home / Control+End all read the dialog through this, so a control
    // inside a band is as reachable as one on the stack.
    private List<Control> stackFields()
    {
        List<Control> lsAll = new List<Control>();
        foreach (Control ctl in pnlStack.Controls)
        {
            // A container the person cannot focus -- a band, or the row an
            // inline input box makes -- is opened up; anything they can focus
            // is taken as it is, even though a spin box has children of its own.
            if (!ctl.CanSelect && ctl.Controls.Count > 0)
                foreach (Control ctlInner in ctl.Controls) lsAll.Add(ctlInner);
            else lsAll.Add(ctl);
        }
        return lsAll;
    }

    private string fieldName(Control ctl)
    {
        if (ctl == null) return "";
        if (!string.IsNullOrEmpty(ctl.AccessibleName)) return ctl.AccessibleName;
        Label lblBefore = null;
        foreach (Control ctlEach in stackFields())
        {
            if (ctlEach == ctl) break;
            Label lbl = ctlEach as Label;
            if (lbl != null) lblBefore = lbl;
        }
        if (!(ctl is Button) && !(ctl is CheckBox) && !(ctl is RadioButton)
            && lblBefore != null && !string.IsNullOrEmpty(lblBefore.Text))
            return cleanLabel(lblBefore.Text);
        if (!string.IsNullOrEmpty(ctl.Text)) return cleanLabel(ctl.Text);
        return ctl.GetType().Name;
    }

    // nameFromLabel: what to file a control under, taken from the Label added
    // just before it. Used only for the programmer-facing name and the F7 list;
    // nothing is written to AccessibleName, which stays empty so a screen
    // reader reads the label itself and reads it once.
    private string nameFromLabel()
    {
        Label lbl = currentLabelOrNull();
        return (lbl != null && !string.IsNullOrEmpty(lbl.Text)) ? cleanLabel(lbl.Text) : "";
    }

    // WHERE AM I, IN ANY LBC DIALOG (3 November 2026). Alt+Shift+Slash -- Alt and the question mark -- the same
    // key in every Homer app, free in JAWS, NVDA and Windows and in every app's own keys:
    //   once         the dialog, what it is for, any context the app's summaryScript adds, and the control with
    //                focus: its name, kind, value and place, such as "3 of 9";
    //   twice        every control in Tab order, with its kind and what it holds now;
    //   three times  the keys the whole dialog answers.
    // What it is for comes from the dialog's first line of text, or else the first sentence of its help note.
    public string summaryScript = "";

    // PATTERNS, CHECKED ONLY WHEN OK IS PRESSED (3 November 2026). addPattern gives a field a .NET regular
    // expression and a sentence to say when its value does not match. Nothing is checked while typing or moving;
    // pressing OK, or Control+Enter, checks every pattern in the order the fields were added; a message box names
    // every failure (see checkPatterns), the first failing field then takes focus with its text selected, and the
    // dialog stays open. AN EMPTY VALUE IS
    // TESTED TOO (3 November 2026), so a pattern can make a field required -- ^\s*\S refuses a blank -- and a
    // pattern that allows a blank says so with ^$| in front. A read-only field is not checked. A pattern that is not a valid
    // expression fails with a sentence that says so, rather than letting a broken check pass everything.
    private readonly List<object[]> lsPatterns = new List<object[]>();
    public void addPattern(Control ctl, string sPattern, string sMessage)
    {
        if (ctl == null || string.IsNullOrEmpty(sPattern)) return;
        lsPatterns.Add(new object[] { ctl, sPattern, sMessage ?? "" });
    }

    // setPattern: a field's pattern replaced while the dialog is open (4 November 2026) -- DbDo's Alt+Shift+P edits the
    // focused field's pattern, and the new one must be the one OK checks. An empty pattern removes it.
    public void setPattern(Control ctl, string sPattern, string sMessage)
    {
        if (ctl == null) return;
        lsPatterns.RemoveAll(a => a[0] == ctl);
        if (!string.IsNullOrEmpty(sPattern)) lsPatterns.Add(new object[] { ctl, sPattern, sMessage ?? "" });
    }

    // patternOf: the pattern OK will check for a field, or "" when it has none.
    public string patternOf(Control ctl)
    {
        foreach (object[] a in lsPatterns) if (a[0] == ctl) return (string) a[1];
        return "";
    }

    // EVERY FIELD CHECKED, ONE MESSAGE, THEN THE FIRST BAD FIELD (5 December 2026, Jamal: "activation of the submit or
    // OK button of the dialog should prompt checks against all regex patterns if defined, and in the case of a
    // failure, there should be an explanatory messagebox and then focus should be moved automatically to the first
    // field that violated a regex"). Until now the first failure was only spoken, and the dialog stopped looking. Now
    // OK checks every pattern; a message box names each field that does not fit and says why, one line a field, in the
    // order the fields come; when it is closed, the first of them takes focus with its text selected, so typing
    // replaces it. A message box is read in full by every screen reader and stays until it is closed, where a spoken
    // sentence can be cut off by the next one. The kit's own speech and log still say which field failed.
    public bool checkPatterns()
    {
        Control ctlFirst = null;
        List<string> lsProblems = new List<string>();
        foreach (object[] aOne in lsPatterns)
        {
            Control ctl = (Control) aOne[0];
            string sPattern = (string) aOne[1], sMessage = (string) aOne[2];
            TextBoxBase tb = ctl as TextBoxBase;
            if (tb != null && tb.ReadOnly) continue;
            if (!ctl.Enabled || !ctl.Visible) continue;
            string sValue = ctl.Text ?? "";
            bool bMatch;
            string sSay;
            try { bMatch = System.Text.RegularExpressions.Regex.IsMatch(sValue, sPattern); sSay = sMessage; }
            catch (Exception exceptionPattern) { bMatch = false; sSay = "The pattern for this field is not a valid pattern: " + exceptionPattern.Message; }
            if (bMatch) continue;
            string sName = nameOf(ctl);
            // The opening says what is wrong; the caller's sentence, such as what the field is for, follows it.
            string sOpening = sValue.Length == 0 ? "This field cannot be left blank." : "This value does not fit.";
            sSay = string.IsNullOrEmpty(sSay) ? sOpening : (sSay.StartsWith("The pattern for this field is not") ? sSay : sOpening + " " + sSay);
            try { Homer.Log.info("Lbc: " + sName + " failed its pattern " + sPattern); } catch { }
            lsProblems.Add(sName + ": " + sSay);
            if (ctlFirst == null) ctlFirst = ctl;
        }
        if (ctlFirst == null) return true;
        string sText = lsProblems.Count == 1
            ? lsProblems[0]
            : lsProblems.Count + " fields need a change:\n\n" + string.Join("\n", lsProblems.ToArray());
        if (lsProblems.Count > 1) sText += "\n\nAfter OK, the focus goes to the first of them.";
        try { LbcMessage.show(frm, sText, "Check the fields", MessageBoxButtons.OK, MessageBoxIcon.Warning); }
        catch { Say.sayForced(lsProblems[0]); }
        try
        {
            ctlFirst.Focus();
            TextBoxBase tbFirst = ctlFirst as TextBoxBase;
            if (tbFirst != null) tbFirst.SelectAll();
        }
        catch { }
        return false;
    }

    private string tipOf(Control ctl)
    {
        string sTip;
        if (ctl != null && dFocusTips.TryGetValue(ctl, out sTip)) return sTip;
        return ctl == null ? "" : (ctl.AccessibleDescription ?? "");
    }

    private List<Control> orderedControls()
    {
        List<Control> lsOut = new List<Control>();
        foreach (Control ctl in dWidgets.Values)
            if (!(ctl is Label) && ctl.Visible) lsOut.Add(ctl);
        return lsOut;
    }

    // The label just before a control in its own row or band, when the control has no name of its own.
    private static string labelBefore(Control ctl)
    {
        if (ctl == null || ctl.Parent == null) return "";
        string sLast = "";
        foreach (Control ctlSibling in ctl.Parent.Controls)
        {
            if (ctlSibling == ctl) return sLast;
            Label lbl = ctlSibling as Label;
            if (lbl != null) sLast = LbcHints.plainName(lbl.Text);
        }
        return "";
    }

    private string nameOf(Control ctl)
    {
        string sName = LbcHints.plainName(ctl.AccessibleName ?? "");
        if (sName.Length == 0) sName = LbcHints.plainName(ctl is Button || ctl is CheckBox || ctl is RadioButton ? ctl.Text : "");
        if (sName.Length == 0) sName = labelBefore(ctl);
        if (sName.Length == 0)
        {
            string sKey = ctl.Name ?? "";
            int iUnder = sKey.IndexOf('_');
            sName = (iUnder >= 0 ? sKey.Substring(iUnder + 1) : sKey).Replace("_", " ");
        }
        return sName;
    }

    // purpose and summaryText (kit 1.220.0): a dialog may say what it is for, and add a summary of its state that its
    // controls alone do not make plain. Control+Slash says them after the title. A launch app's dialog sets both: what
    // it is for, then the job as it stands -- how many sources, what is marked, where the results go.
    public string purpose = "";
    public Func<string> summaryText;

    private string purposeOf()
    {
        if (!string.IsNullOrEmpty(purpose)) return purpose;
        foreach (Control ctl in dWidgets.Values)
        {
            Label lbl = ctl as Label;
            if (lbl == null) continue;
            string sText = (lbl.Text ?? "").Replace("&", "").Trim();
            if (sText.Length > 0 && !sText.EndsWith(":")) return LbcHints.firstSentence(sText);
        }
        return LbcHints.firstSentence(helpNote ?? "");
    }

    public string whereAmI(Control ctlFocus, int iLevel)
    {
        List<Control> lsControls = orderedControls();
        string sTitle = (frm.Text ?? "").Trim();
        if (iLevel >= 3)
        {
            string sDefault = frm.AcceptButton is Button ? LbcHints.plainName(((Button) frm.AcceptButton).Text) : "the default button";
            return sTitle + " keys: Control+Enter presses " + sDefault + "; Escape cancels; F1 opens help; F7 lists the controls to jump to; "
                + "Tab and Shift+Tab move between them, and an underlined letter with Alt goes straight to one. "
                + "Shift+F1 says what a control does, and Control+Slash says where you are; pressed twice, either shows what it said in a window.";
        }
        if (iLevel == 2)
        {
            System.Text.StringBuilder sbAll = new System.Text.StringBuilder();
            sbAll.Append(sTitle).Append(", ").Append(lsControls.Count).Append(lsControls.Count == 1 ? " control: " : " controls: ");
            for (int i = 0; i < lsControls.Count; i++)
            {
                Control ctl = lsControls[i];
                string sValue = LbcHints.valueOf(ctl);
                sbAll.Append(nameOf(ctl)).Append(" ").Append(LbcHints.roleOf(ctl));
                if (sValue.Length > 0) sbAll.Append(", ").Append(sValue);
                sbAll.Append(i < lsControls.Count - 1 ? "; " : ".");
            }
            return sbAll.ToString();
        }
        System.Text.StringBuilder sb = new System.Text.StringBuilder();
        sb.Append(sTitle.Length > 0 ? sTitle + " dialog. " : "Dialog. ");
        string sPurpose = purposeOf();
        if (sPurpose.Length > 0) sb.Append(sPurpose.EndsWith(".") || sPurpose.EndsWith("?") ? sPurpose + " " : sPurpose + ". ");
        if (summaryText != null)
        {
            string sSummary = "";
            try { sSummary = (summaryText() ?? "").Trim(); } catch (Exception) { }
            if (sSummary.Length > 0) sb.Append(sSummary.EndsWith(".") ? sSummary + " " : sSummary + ". ");
        }
        if (!string.IsNullOrEmpty(summaryScript) && LbcHints.scriptEvaluator != null)
        {
            try
            {
                Dictionary<string, string> dVars = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
                dVars["title"] = sTitle;
                dVars["focus"] = ctlFocus == null ? "" : nameOf(ctlFocus);
                dVars["value"] = LbcHints.valueOf(ctlFocus);
                dVars["count"] = lsControls.Count.ToString();
                string sExtra = (LbcHints.scriptEvaluator(summaryScript, dVars) ?? "").Trim();
                if (sExtra.Length > 0) sb.Append(sExtra.EndsWith(".") ? sExtra + " " : sExtra + ". ");
            }
            catch (Exception exceptionScript) { try { Homer.Log.info("Lbc: summaryScript failed: " + exceptionScript.Message); } catch { } }
        }
        if (ctlFocus != null)
        {
            int iAt = lsControls.IndexOf(ctlFocus);
            string sValue = LbcHints.valueOf(ctlFocus);
            sb.Append("On ").Append(nameOf(ctlFocus)).Append(" ").Append(LbcHints.roleOf(ctlFocus));
            if (sValue.Length > 0) sb.Append(", ").Append(sValue);
            if (iAt >= 0) sb.Append(", ").Append(iAt + 1).Append(" of ").Append(lsControls.Count);
            sb.Append(".");
        }
        return sb.ToString().Trim();
    }

    private void registerWidget(Control ctl, string sKind, string sLabel)
    {
        string sClean = makeIdentifier(sLabel);
        string sBase = sKind + "_" + sClean;
        string sName = sBase;
        int iCount;
        if (dNameCounts.TryGetValue(sBase, out iCount) && iCount > 0)
            sName = sBase + "_" + (iCount + 1);
        dNameCounts[sBase] = (dNameCounts.ContainsKey(sBase) ? dNameCounts[sBase] : 0) + 1;
        ctl.Name = sName;
        dWidgets[sName] = ctl;
        LbcHints.register(ctl, sKind, sLabel);
    }

    // makeIdentifier: turn a label into a programmer-friendly
    // identifier suffix. Strips '&' and ':', maps any run of
    // non-alphanumeric to a single underscore, trims leading
    // and trailing underscores, falls back to "field" on empty.
    private static string makeIdentifier(string sLabel)
    {
        if (string.IsNullOrEmpty(sLabel)) return "field";
        StringBuilder sb = new StringBuilder();
        bool bLastWasUnderscore = true; // suppress leading
        foreach (char c in sLabel)
        {
            if (char.IsLetterOrDigit(c)) { sb.Append(c); bLastWasUnderscore = false; }
            else if (!bLastWasUnderscore) { sb.Append('_'); bLastWasUnderscore = true; }
        }
        string s = sb.ToString();
        if (s.EndsWith("_")) s = s.Substring(0, s.Length - 1);
        return s.Length > 0 ? s : "field";
    }

    // The horizontal space inside the stack panel for a control,
    // accounting for padding and a scrollbar reservation.
    private int innerWidth()
    {
        return DefaultDialogWidth - DefaultPadding * 2 - 24;
    }

    // cleanLabel: strip '&' mnemonic markers and trailing ':'
    // before using a label as an AccessibleName.
    private string cleanLabel(string sLabel)
    {
        if (string.IsNullOrEmpty(sLabel)) return "";
        string s = sLabel.Replace("&", "");
        if (s.EndsWith(":")) s = s.Substring(0, s.Length - 1);
        return s.Trim();
    }

    // addFieldLabel: emit a Label above a field control. Reused
    // by every labeled-control adder (addInputBox, addMemoBox,
    // addPickBox, addComboPickBox, addNumericUpDown).
    //
    // THE LABEL GOES WHERE ITS FIELD GOES, JUST BEFORE IT (23 October 2026).
    // It used to go on the stack whatever was open, so a field inside a band
    // had its label AFTER the band: the screen reader met the box with no
    // name, then the band's button, then the stray label -- which is why a
    // launch dialog's Source paths box said nothing on Insert+Tab, Browse
    // seemed to come first, and the Output directory box seemed missing.
    // Windows names an edit box from the label just before it in the same
    // parent, in creation and tab order, so the label is put in the band and
    // numbered just ahead of the box. AccessibleName stays empty, so the name
    // is read once.
    private void addFieldLabel(string sText)
    {
        if (string.IsNullOrEmpty(sText)) return;
        Label lbl = new Label();
        lbl.Text = sText;
        lbl.TextAlign = ContentAlignment.MiddleLeft;
        lbl.TabIndex = iTabIndex++;
        if (pnlBand != null)
        {
            lbl.AutoSize = true;
            lbl.Margin = new Padding(0, 4, DefaultBandGap, 0);
        }
        else
        {
            lbl.AutoSize = false;
            lbl.Size = new Size(innerWidth(), DefaultLabelHeight);
            lbl.Margin = new Padding(0, 0, 0, 0);
        }
        bandTarget().Controls.Add(lbl);
    }

    // populateListBox: shared logic for filling a ListBox with
    // strings and pre-selecting one.
    private void populateListBox(ListBox lb, IList<string> lsNames, string sSelected)
    {
        if (lsNames == null) return;
        foreach (string sN in lsNames) lb.Items.Add(sN);
        int iSel = -1;
        if (!string.IsNullOrEmpty(sSelected))
        {
            for (int i = 0; i < lb.Items.Count; i++)
            {
                if (string.Equals(lb.Items[i].ToString(), sSelected,
                        StringComparison.OrdinalIgnoreCase))
                { iSel = i; break; }
            }
        }
        if (iSel < 0 && lb.Items.Count > 0) iSel = 0;
        if (iSel >= 0) lb.SelectedIndex = iSel;
    }

    // populateComboBox: shared logic for filling a ComboBox.
    private void populateComboBox(ComboBox cb, IList<string> lsNames, string sSelected)
    {
        if (lsNames == null) return;
        foreach (string sN in lsNames) cb.Items.Add(sN);
        int iSel = -1;
        if (!string.IsNullOrEmpty(sSelected))
        {
            for (int i = 0; i < cb.Items.Count; i++)
            {
                if (string.Equals(cb.Items[i].ToString(), sSelected,
                        StringComparison.OrdinalIgnoreCase))
                { iSel = i; break; }
            }
        }
        if (iSel < 0 && cb.Items.Count > 0) iSel = 0;
        if (iSel >= 0) cb.SelectedIndex = iSel;
    }

    // computeStackHeight: sum heights of stack children plus
    // margins. Used to choose an initial dialog height.
    // computeStackWidth: wide enough for the widest band, never narrower than
    // the usual dialog and never wider than DefaultMaxWidth (23 October 2026).
    private int computeStackWidth()
    {
        int iWidest = DefaultDialogWidth - DefaultPadding * 2 - 24;
        foreach (Control c in pnlStack.Controls)
        {
            int iWidth = (c.AutoSize ? c.PreferredSize.Width : c.Width) + c.Margin.Horizontal;
            if (iWidth > iWidest) iWidest = iWidth;
        }
        int iDialog = iWidest + DefaultPadding * 2 + 24;
        if (iDialog > DefaultMaxWidth) iDialog = DefaultMaxWidth;
        if (iDialog < DefaultDialogWidth) iDialog = DefaultDialogWidth;
        return iDialog;
    }

    private int computeStackHeight()
    {
        int iTotal = pnlStack.Padding.Vertical;
        foreach (Control c in pnlStack.Controls)
            iTotal += c.Height + c.Margin.Vertical;
        return iTotal + 8;
    }
}

// =====================================================================
// LbcBandLayout: IniForm's layout arithmetic, kept.
//
// IniForm arranged controls into horizontal BANDS and worked out every
// position itself, in Windows dialog units. LbcDialog instead gives each
// control a row of its own. Both are wanted, so both are here, and the
// two are named in parallel: LbcInixForm's Layout property chooses
// between buildStack and buildBand, runStack and runBand.
//
// NAMES. The names come from the PowerBASIC original wherever it had
// one, so a reader with IniForm.bas open recognises what is happening:
// dialogGroupControls, dialogSizeControls and dialogPositionControls are
// its three passes, in its order; the DialogBand record's fields keep
// their meanings; i_borderPad, i_labelPad, xSpace and the rest keep
// theirs. What changes is only the spelling, into Camel Type: lower
// camel case for methods and properties, and a Hungarian prefix on every
// variable, so i_borderPad becomes iBorderPad and a_dlgBand becomes
// laBands.
//
// VERIFIED. Run against the Customer Information sample, this reproduces
// all eighteen positions and sizes that IniForm itself recorded in its
// output.ini, and the form size of 421 by 286, exactly.
//
// Two details were needed for that, and both are easy to lose:
//
//   * The even-spacing division rounds in PowerBASIC, which ROUNDS HALF
//     TO EVEN when it assigns to a Long. Truncating puts the buttons one
//     or two units left of where IniForm put them; rounding half up puts
//     a lone control one unit right. Only banker's rounding matches.
//
//   * A band's shared width -- the width every button in a band takes so
//     that they match -- was written to the band but READ from an array
//     indexed by CONTROL, so the maximum was taken against an unrelated
//     slot that was almost always zero. A band therefore took its LAST
//     control's width rather than its widest. With OK before Cancel that
//     is the same answer by luck; with Cancel before OK it clips the
//     wider caption. The documented intent is plain, so the intent is
//     what is implemented, and the slip is not carried forward.
// =====================================================================
public class LbcBandLayout
{
    // One control, as the layout needs to see it. The caller fills the
    // first group; the three passes fill the rest, in dialog units.
    public class Item
    {
        public string sAlign = "";        // r or d, worked out when empty
        public string sCaption = "";
        public string sKind = "edit";
        public string sTip = "";
        public bool bNoLabel = false;
        public int iMask = 0;             // a width in characters, when given
        public List<string> lsRange = new List<string>();

        public int iBand, iLeft, iTop, iWidth, iHeight;
        public int iLabelLeft, iLabelTop, iLabelWidth, iLabelHeight;
        public bool bHasLabel = false;
    }

    // IniForm's DialogBand record, field for field.
    public class DialogBand
    {
        public int iBottom, iButtonWidth, iCheckWidth, iCount, iCtlWidth;
        public int iDlgWidth, iHeight, iRadioWidth, iTop, iXSpace;
    }

    // IniForm's defaults, in dialog units, with its own names.
    public int iBorderPad = 7;
    public int iButtonHeight = 14;
    public int iCheckHeight = 14;
    public int iEditHeight = 12;
    public int iEditWidth = 100;
    public int iLabelHeight = 8;
    public int iLabelPad = 4;
    public int iLabelWidth = 40;          // grows to the widest caption plus 4
    public int iListHeight = 50;
    public int iListWidth = 100;
    public int iMemoHeight = 50;
    public int iMemoWidth = 100;
    public int iMultiHeight = 50;
    public int iMultiWidth = 100;
    public int iRadioHeight = 14;
    public int iStatusHeight = 12;
    public bool bWantStatus = true;

    public int iBandCount, iDlgHeight, iDlgWidth, iStatusWidth;

    private Dictionary<int, DialogBand> ldBands = new Dictionary<int, DialogBand>();
    private List<Item> lsItems = new List<Item>();
    private Item itemStatus = null;

    // captionWidth: IniForm's estimate, four units a character plus four.
    // Deliberately not a font measurement: the whole layout is built on
    // this figure, and measuring instead would move everything.
    public static int captionWidth(string sCaption)
    {
        return 4 * ((sCaption ?? "").Length) + 4;
    } // captionWidth method

    // roundHalfToEven: divide the way PowerBASIC did when it put a
    // fraction into a Long -- round, and send an exact half to the even
    // side. This is what places every control where IniForm placed it.
    public static int roundHalfToEven(int iNumerator, int iDenominator)
    {
        if (iDenominator == 0) return 0;
        int iFloor = (int) Math.Floor((double) iNumerator / iDenominator);
        double dRemainder = (double) iNumerator / iDenominator - iFloor;
        if (Math.Abs(dRemainder - 0.5) < 0.000000001)
            return (iFloor % 2 == 0) ? iFloor : iFloor + 1;
        return (int) Math.Round((double) iNumerator / iDenominator, MidpointRounding.AwayFromZero);
    } // roundHalfToEven method

    // isFieldControl: the four that get a label made for them, because
    // they carry no caption of their own.
    public static bool isFieldControl(string sKind)
    {
        return sKind == "list" || sKind == "multi" || sKind == "edit" || sKind == "memo";
    } // isFieldControl method

    // dialogGroupControls: IniForm's first pass. Decide which band each
    // control belongs to, and the widths a band shares among its buttons,
    // check boxes or radio buttons.
    public int dialogGroupControls()
    {
        ldBands.Clear();
        int iBand = 1;
        iStatusWidth = 0;
        string sPrevControl = "";
        for (int iCtl = 0; iCtl < lsItems.Count; iCtl++)
        {
            Item item = lsItems[iCtl];
            string sAlign = (item.sAlign ?? "").Trim().ToLower();
            if (sAlign != "r" && sAlign != "d")
                sAlign = (item.sKind == sPrevControl && !isFieldControl(item.sKind)) ? "r" : "d";
            item.sAlign = sAlign;
            if (iCtl > 0 && sAlign == "d") iBand++;
            if (!ldBands.ContainsKey(iBand)) ldBands[iBand] = new DialogBand();
            DialogBand band = ldBands[iBand];
            band.iCount++;
            item.iBand = iBand;
            int iWidth = captionWidth(item.sCaption);
            iStatusWidth = Math.Max(iStatusWidth, (item.sTip ?? "").Length + 8);
            // Read from the BAND, which is the correction described above.
            if (item.sKind == "button") band.iButtonWidth = Math.Max(band.iButtonWidth, iWidth);
            else if (item.sKind == "check") band.iCheckWidth = Math.Max(band.iCheckWidth, iWidth);
            else if (item.sKind == "radio") band.iRadioWidth = Math.Max(band.iRadioWidth, iWidth);
            else if (isFieldControl(item.sKind)) iLabelWidth = Math.Max(iLabelWidth, iWidth + 4);
            sPrevControl = item.sKind;
        }
        itemStatus = null;
        if (bWantStatus)
        {
            iBand++;
            itemStatus = new Item();
            itemStatus.sKind = "status";
            itemStatus.sCaption = "status";
            itemStatus.sAlign = "d";
            itemStatus.iBand = iBand;
            lsItems.Add(itemStatus);
            ldBands[iBand] = new DialogBand();
            ldBands[iBand].iCount = 1;
        }
        iBandCount = iBand;
        return iBandCount;
    } // dialogGroupControls method

    // dialogSizeControls: IniForm's second pass. Size every control, and
    // the band that holds it, and so the dialog.
    public int dialogSizeControls()
    {
        iDlgWidth = 0;
        foreach (Item item in lsItems)
        {
            DialogBand band = ldBands[item.iBand];
            switch (item.sKind)
            {
                case "button": item.iWidth = band.iButtonWidth; item.iHeight = iButtonHeight; break;
                case "check":  item.iWidth = band.iCheckWidth;  item.iHeight = iCheckHeight;  break;
                case "radio":  item.iWidth = band.iRadioWidth;  item.iHeight = iRadioHeight;  break;
                case "label":  item.iWidth = captionWidth(item.sCaption); item.iHeight = iLabelHeight; break;
                case "status": item.iWidth = iStatusWidth; item.iHeight = iStatusHeight; break;
                default:
                    if (!item.bNoLabel)
                    {
                        // labelSet, in IniForm: the label made for a control
                        // that has no caption of its own. Ten units tall
                        // against a list, twelve against a box, which are its
                        // figures.
                        item.bHasLabel = true;
                        item.iLabelWidth = iLabelWidth;
                        item.iLabelHeight = (item.sKind == "list" || item.sKind == "multi") ? 10 : 12;
                        band.iCtlWidth += iLabelWidth + iLabelPad;
                        band.iDlgWidth += iLabelWidth + iLabelPad;
                    }
                    if (item.sKind == "list" || item.sKind == "multi")
                    {
                        if (item.lsRange == null || item.lsRange.Count == 0)
                            item.iWidth = (item.sKind == "list") ? iListWidth : iMultiWidth;
                        else
                        {
                            int iWidest = 0;
                            foreach (string sOne in item.lsRange)
                                iWidest = Math.Max(iWidest, 8 + 4 * sOne.Length);
                            item.iWidth = iWidest;
                        }
                        item.iHeight = (item.sKind == "list") ? iListHeight : iMultiHeight;
                    }
                    else
                    {
                        item.iWidth = (item.iMask > 0) ? 4 * item.iMask + 4
                                    : ((item.sKind == "memo") ? iMemoWidth : iEditWidth);
                        item.iHeight = (item.sKind == "memo") ? iMemoHeight : iEditHeight;
                    }
                    break;
            }
            band.iHeight = Math.Max(band.iHeight, item.iHeight);
            band.iCtlWidth += item.iWidth;
            band.iDlgWidth += item.iWidth + iBorderPad;
            iDlgWidth = Math.Max(iDlgWidth, band.iDlgWidth);
        }
        iDlgWidth += iBorderPad;
        if (itemStatus != null) itemStatus.iWidth = iDlgWidth;
        return iDlgWidth;
    } // dialogSizeControls method

    // dialogPositionControls: IniForm's third pass. Place each band down
    // the form, and spread the controls of a band evenly across it -- the
    // same gap between neighbours as between the outer ones and the
    // borders, which is what xSpace holds.
    public int dialogPositionControls()
    {
        int iBottomPrev = 0;
        iDlgHeight = 0;
        for (int iBand = 1; iBand <= iBandCount; iBand++)
        {
            DialogBand band = ldBands[iBand];
            bool bStatusBand = (iBand == iBandCount && itemStatus != null);
            band.iTop = iBottomPrev + (bStatusBand ? 2 * iBorderPad : iBorderPad);
            band.iBottom = band.iTop + band.iHeight;
            iBottomPrev = band.iBottom;
            iDlgHeight = band.iBottom;
            band.iXSpace = roundHalfToEven(iDlgWidth - band.iCtlWidth, band.iCount + 1);
            int iX = band.iXSpace;
            foreach (Item item in lsItems)
            {
                if (item.iBand != iBand) continue;
                if (item.bHasLabel)
                {
                    item.iLabelLeft = iX;
                    item.iLabelTop = band.iTop;
                    iX += item.iLabelWidth + iLabelPad;
                }
                item.iLeft = iX;
                item.iTop = band.iTop;
                iX += item.iWidth + band.iXSpace;
            }
        }
        iDlgHeight += iBorderPad;
        if (itemStatus != null) itemStatus.iLeft = 0;
        return iDlgHeight;
    } // dialogPositionControls method

    // measure: the three passes, in IniForm's order. Kept as one call
    // because that is how a caller wants it; the passes stay separate and
    // public because that is how they can be checked.
    public List<Item> measure(List<Item> lsGiven)
    {
        lsItems = (lsGiven != null) ? lsGiven : new List<Item>();
        dialogGroupControls();
        dialogSizeControls();
        dialogPositionControls();
        return lsItems;
    } // measure method
} // class LbcBandLayout

// =====================================================================
// LbcBandDialog: a dialog laid out in bands, the counterpart to
// LbcDialog's stack.
//
// The two are deliberately parallel. LbcDialog adds a control per row and
// lets a FlowLayoutPanel place it; LbcBandDialog asks LbcBandLayout where
// everything goes and places it there. The add methods carry the same
// names and the same arguments, so a caller can be pointed at either --
// which is what LbcInixForm's Layout property does.
//
// What each keeps that the other cannot:
//
//   * The stack guarantees that reading order, tab order and visual order
//     are one order. It cannot put two controls side by side.
//   * The band arrangement can, and can line up the colons of a column of
//     labels, which is what IniForm's equal label widths were for. In
//     return the eye and the tab key may take different paths across a
//     band, which is why the stack remains the default.
//
// Everything the two share stays shared: the trigger-letter rule, the
// focus tips in a status bar, F1 describing every field, Control+Enter
// and Escape, and OK and Cancel without access keys of their own.
//
// Dialog units become pixels through the Windows base units, measured
// from the form's own font at run time rather than assumed. IniForm could
// assume 8 point MS Sans Serif; a dialog now may be at any scaling, and
// measuring is what keeps the proportions the arithmetic was written for.
// =====================================================================
public class LbcBandDialog : IDisposable
{
    private Form frm;
    private IWin32Window owner;
    private Label lblStatusBar;
    private List<LbcBandLayout.Item> lsItems = new List<LbcBandLayout.Item>();
    private List<Control> lsControls = new List<Control>();
    private List<Label> lsLabels = new List<Label>();
    private Dictionary<Control, string> dFocusTips = new Dictionary<Control, string>();
    private LbcBandLayout layout = new LbcBandLayout();
    private string sTitle;
    private string sPressed = "";
    private double dUnitX = 1.5, dUnitY = 1.625;

    public LbcBandLayout Layout { get { return layout; } }

    public LbcBandDialog(string sFormTitle, IWin32Window ownerWindow)
    {
        sTitle = sFormTitle ?? "";
        owner = ownerWindow;
    } // constructor

    // A control and the description the layout needs of it, added
    // together. The caller names the kind, as the .inix definition does.
    public LbcBandLayout.Item addItem(string sKind, string sCaption, Control ctl,
                                      string sTip, List<string> lsRange, bool bNoLabel)
    {
        LbcBandLayout.Item item = new LbcBandLayout.Item();
        item.sKind = sKind;
        item.sCaption = (sCaption ?? "").Replace("&", "");
        item.sTip = sTip ?? "";
        item.bNoLabel = bNoLabel;
        if (lsRange != null) item.lsRange = lsRange;
        lsItems.Add(item);
        lsControls.Add(ctl);
        if (ctl != null)
        {
            // NO NAME OF ITS OWN. The caption is on the control or on the
            // Label before it, and a name repeating either is read twice.
            if (!string.IsNullOrEmpty(item.sTip)) dFocusTips[ctl] = item.sTip;
        }
        return item;
    } // addItem method

    // Windows base units for the form's font, which is how a dialog unit
    // becomes a pixel. The documented method: measure the 52 letters and
    // divide, rather than assume the 8 point figures IniForm could rely on.
    private void measureBaseUnits(Control ctlReference)
    {
        try
        {
            Size sz = TextRenderer.MeasureText(
                "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
                ctlReference.Font);
            int iBaseX = (sz.Width / 26 + 1) / 2;
            int iBaseY = sz.Height;
            if (iBaseX > 0) dUnitX = iBaseX / 4.0;
            if (iBaseY > 0) dUnitY = iBaseY / 8.0;
        }
        catch (Exception) { }
    } // measureBaseUnits method

    private int toPixelsX(int iUnits) { return (int) Math.Round(iUnits * dUnitX); }
    private int toPixelsY(int iUnits) { return (int) Math.Round(iUnits * dUnitY); }

    // run: measure, place, show. Returns the caption of the button
    // pressed, or "" when the form was cancelled.
    public string run(string[] aButtonLabels)
    {
        frm = new Form();
        frm.Text = sTitle;
        frm.FormBorderStyle = FormBorderStyle.FixedDialog;
        frm.MaximizeBox = false;
        frm.MinimizeBox = false;
        frm.StartPosition = FormStartPosition.CenterScreen;
        frm.KeyPreview = true;
        frm.AutoScaleMode = AutoScaleMode.Font;

        // Buttons are controls of the layout too, exactly as they were in
        // IniForm -- a band of their own at the foot of the form.
        List<Button> lsButtons = new List<Button>();
        if (aButtonLabels != null)
        {
            List<string> lsMarked = LbcDialog.markTriggerLetters(new List<string>(aButtonLabels));
            for (int i = 0; i < aButtonLabels.Length; i++)
            {
                string sPlain = (aButtonLabels[i] ?? "").Replace("&", "");
                Button btn = new Button();
                bool bNoKey = string.Equals(sPlain, "OK", StringComparison.OrdinalIgnoreCase)
                           || string.Equals(sPlain, "Cancel", StringComparison.OrdinalIgnoreCase);
                btn.Text = bNoKey ? sPlain : lsMarked[i];
                btn.Tag = sPlain;
                btn.Click += handleButtonClick;
                lsButtons.Add(btn);
                addItem("button", sPlain, btn, "", null, true);
                if (string.Equals(sPlain, "OK", StringComparison.OrdinalIgnoreCase)) frm.AcceptButton = btn;
                if (string.Equals(sPlain, "Cancel", StringComparison.OrdinalIgnoreCase)) frm.CancelButton = btn;
            }
        }

        measureBaseUnits(frm);
        layout.measure(lsItems);

        // Place everything the arithmetic decided. The status item is the
        // last one when the layout asked for it; it becomes the status bar
        // rather than an ordinary control.
        for (int i = 0; i < lsItems.Count; i++)
        {
            LbcBandLayout.Item item = lsItems[i];
            Control ctl = (i < lsControls.Count) ? lsControls[i] : null;
            if (item.sKind == "status")
            {
                lblStatusBar = new Label();
                lblStatusBar.AccessibleRole = AccessibleRole.StatusBar;
                lblStatusBar.BorderStyle = BorderStyle.Fixed3D;
                lblStatusBar.TextAlign = ContentAlignment.MiddleLeft;
                lblStatusBar.Location = new Point(toPixelsX(item.iLeft), toPixelsY(item.iTop));
                lblStatusBar.Size = new Size(toPixelsX(item.iWidth), toPixelsY(item.iHeight) + 6);
                frm.Controls.Add(lblStatusBar);
                continue;
            }
            if (ctl == null) continue;
            if (item.bHasLabel)
            {
                Label lbl = new Label();
                lbl.Text = item.sCaption + ":";
                // Right-aligned within its own width, which is what put the
                // colons of a column of labels under one another.
                lbl.TextAlign = ContentAlignment.MiddleRight;
                lbl.Location = new Point(toPixelsX(item.iLabelLeft), toPixelsY(item.iLabelTop));
                lbl.Size = new Size(toPixelsX(item.iLabelWidth), toPixelsY(item.iLabelHeight) + 4);
                frm.Controls.Add(lbl);
                lsLabels.Add(lbl);
            }
            ctl.Location = new Point(toPixelsX(item.iLeft), toPixelsY(item.iTop));
            ctl.Size = new Size(toPixelsX(item.iWidth), toPixelsY(item.iHeight));
            ctl.GotFocus += handleGotFocus;
            frm.Controls.Add(ctl);
        }

        frm.ClientSize = new Size(toPixelsX(layout.iDlgWidth), toPixelsY(layout.iDlgHeight) + 8);
        frm.KeyDown += handleKeyDown;
        sPressed = "";
        frm.ShowDialog(owner);
        return sPressed;
    } // run method

    private void handleButtonClick(object sender, EventArgs e)
    {
        Button btn = sender as Button;
        sPressed = (btn != null && btn.Tag != null) ? System.Convert.ToString(btn.Tag) : "";
        if (frm != null) frm.Close();
    } // handleButtonClick method

    private void handleGotFocus(object sender, EventArgs e)
    {
        Control ctl = sender as Control;
        if (lblStatusBar == null || ctl == null) return;
        lblStatusBar.Text = dFocusTips.ContainsKey(ctl) ? dFocusTips[ctl] : "";
    } // handleGotFocus method

    private void handleKeyDown(object sender, KeyEventArgs e)
    {
        // The same two keys the stacked dialog uses, so a person moving
        // between the two forms of dialog is never asked to learn a second
        // pair.
        if (e.KeyCode == Keys.Escape) { sPressed = ""; if (frm != null) frm.Close(); }
        else if (e.KeyCode == Keys.Enter && e.Control && frm != null && frm.AcceptButton != null)
            ((Button) frm.AcceptButton).PerformClick();
        else if (e.KeyCode == Keys.F1) showFieldHelp();
    } // handleKeyDown method

    private void showFieldHelp()
    {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < lsItems.Count; i++)
        {
            LbcBandLayout.Item item = lsItems[i];
            if (item.sKind == "status" || item.sKind == "button") continue;
            sb.Append(item.sCaption);
            if (item.sTip.Length > 0) sb.Append(": " + item.sTip);
            sb.Append("\r\n");
        }
        MessageBox.Show(frm, sb.ToString(), sTitle + " fields");
    } // showFieldHelp method

    public void Dispose()
    {
        if (frm != null) { frm.Dispose(); frm = null; }
    } // Dispose method
} // class LbcBandDialog

// =====================================================================
// LbcInixForm: a dialog described by a file rather than by code.
//
// This is IniForm brought forward. IniForm (Jamal Mazrui, 2005-2015,
// PowerBASIC) took a .ini file naming a handful of controls and built a
// real Windows dialog from it, then wrote what the user chose to a second
// .ini file -- so any language that could write a text file could put up
// an accessible form. Nothing else quite like it existed.
//
// What changes here, and why:
//
//   * .inix rather than .ini. The list of items in a list box no longer
//     has to be crammed onto one line separated by vertical bars, and no
//     longer needs a companion .txt file when the text is long or
//     contains a bar. An .inix value may span lines, so a range or a memo
//     is written as it reads. The bar is still accepted, so every
//     IniForm definition still works.
//
//   * WinForms rather than raw dialog templates. IniForm computed Win32
//     dialog units and built a template by hand, which is why it was
//     32-bit only. Every control here is an ordinary WinForms control
//     placed by LbcDialog, so the form is whatever the host program is,
//     and on a modern build that is 64-bit.
//
//   * Layout is LbcDialog's, not IniForm's. IniForm arranged controls
//     into horizontal bands, with align=r putting a control beside the
//     previous one. Lbc deliberately gives each control its own row, so
//     that reading order, tab order and visual order are the same order.
//     That guarantee is worth more than the horizontal packing, so
//     align=r is accepted and recorded but does not move a control
//     beside another. Buttons are the exception, and they were already
//     the exception: LbcDialog puts the whole button row on one line.
//
//   * More control types, same syntax. IniForm had nine: label, button,
//     check, radio, list, multi, edit, memo, status. Added here are
//     combo (a drop-down list, which suits a long list of choices better
//     than a list box), spin (a number with a range), heading and
//     separator (for grouping), and password, which was a Misc value in
//     IniForm and is a control type here as well.
//
// The spacing rules IniForm published are kept, translated out of dialog
// units into the pixels LbcDialog uses: a border of one padding unit
// around the form, one row gap between controls, and every control
// stretched to a common width so that labels line up. The rules that
// only made sense for hand-placed controls -- right-aligned label text,
// equal widths within a band -- go with the bands.
// =====================================================================
public class LbcInixForm
{
    // What a control section can say. Alphabetical, as Homer files are.
    // caption  -- the displayed name, when it differs from the section name
    // control  -- the type; edit when not given, as in IniForm
    // help     -- longer text, read by F1 when there is no tip
    // max      -- the largest value a spin control accepts
    // min      -- the smallest value a spin control accepts
    // misc     -- password, readonly, or sort, separated by vertical bars
    // range    -- the items of a list, combo or multi
    // selection-- which items of the range start selected
    // step     -- how much a spin control moves by
    // tip      -- the line shown in the status bar when the control has focus
    // value    -- what the control holds to begin with

    // Which arithmetic lays the form out. The two paths are named in
    // parallel throughout: buildStack and buildBand, runStack and runBand,
    // with build and run choosing between them by this property.
    //
    // Stack is the default because it is the one that guarantees reading
    // order, tab order and visual order are the same order. Band is
    // IniForm's, kept whole: it can put controls side by side and line up
    // a column of label colons, and a definition written for IniForm
    // laid out this way looks as it did.
    public enum FormLayout { Stack, Band }
    public FormLayout Layout = FormLayout.Stack;

    public string Title = "Form";
    public List<string> ButtonLabels = new List<string>();
    public Dictionary<string, string> Results =
        new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
    public string ButtonPressed = "";

    private List<InixCodec.Section> lsSections;
    private List<string> lsFieldNames = new List<string>();
    private Dictionary<string, Control> dFields =
        new Dictionary<string, Control>(StringComparer.OrdinalIgnoreCase);
    private Dictionary<string, string> dKinds =
        new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);

    public LbcInixForm(List<InixCodec.Section> lsDefinition)
    {
        lsSections = (lsDefinition != null) ? lsDefinition : new List<InixCodec.Section>();
    }

    // items: the range or selection of a control, however it was written.
    // An .inix value spanning lines gives one item per line, which is the
    // readable way; IniForm's vertical bars still work, which is the
    // compatible way; and a single line with commas is read as a list too,
    // because that is what InixCodec.getArray already does everywhere else.
    public static List<string> items(string sValue)
    {
        List<string> lsItems = new List<string>();
        if (string.IsNullOrEmpty(sValue)) return lsItems;
        string sNorm = sValue.Replace("\r\n", "\n").Replace("\r", "\n");
        string[] aParts;
        if (sNorm.IndexOf('\n') >= 0)     aParts = sNorm.Split('\n');
        else if (sNorm.IndexOf('|') >= 0) aParts = sNorm.Split('|');
        else if (sNorm.IndexOf(',') >= 0) aParts = sNorm.Split(',');
        else                              aParts = new string[] { sNorm };
        foreach (string sPart in aParts)
        {
            string sItem = (sPart == null ? "" : sPart).Trim();
            if (sItem.Length > 0) lsItems.Add(sItem);
        }
        return lsItems;
    } // items method

    // text: a multi-line value for a memo.
    //
    // The .inix rule is that a multi-line value is read VERBATIM, from the
    // start of its first line to the end of its last. Nothing is trimmed,
    // left or right, at read or at write. Any trimming is the using
    // program's own decision, made afterwards and on purpose.
    //
    // This method makes exactly one such decision, and it is IniForm's:
    // a SINGLE-line value containing vertical bars is a value with line
    // breaks written the old way, so the bars become line breaks. A value
    // that already spans lines is left completely alone, because it has
    // said what it means. Its leading spaces are content, which is why a
    // memo whose text should not be indented is written flush left or
    // between fences.
    //
    // A range is different and trims each item, which is items() below:
    // that IS the using program deciding, for a list of choices where
    // surrounding space could only be an accident of layout.
    public static string text(string sValue)
    {
        if (string.IsNullOrEmpty(sValue)) return "";
        string sNorm = sValue.Replace("\r\n", "\n").Replace("\r", "\n");
        if (sNorm.IndexOf('\n') < 0 && sNorm.IndexOf('|') >= 0) sNorm = sNorm.Replace("|", "\n");
        return sNorm.Replace("\n", "\r\n");
    } // text method

    private static bool has(string sMisc, string sWord)
    {
        if (string.IsNullOrEmpty(sMisc)) return false;
        foreach (string s in sMisc.Split('|', ','))
            if (string.Equals(s.Trim(), sWord, StringComparison.OrdinalIgnoreCase)) return true;
        return false;
    } // has method

    // Which items of a range start selected. IniForm accepted positions
    // (1-based) or the item text itself, and both are accepted here.
    private static List<string> chosen(List<string> lsRange, string sSelection)
    {
        List<string> lsChosen = new List<string>();
        foreach (string sOne in items(sSelection))
        {
            int iPosition;
            if (int.TryParse(sOne, out iPosition) && iPosition >= 1 && iPosition <= lsRange.Count)
                lsChosen.Add(lsRange[iPosition - 1]);
            else if (lsRange.Contains(sOne)) lsChosen.Add(sOne);
        }
        return lsChosen;
    } // chosen method

    private static int number(string sValue, int iFallback)
    {
        int i;
        return int.TryParse((sValue ?? "").Trim(), out i) ? i : iFallback;
    } // number method

    // build: turn the definition into a dialog. Returns the dialog, ready
    // to run, so a caller that wants to add something of its own still can.
    public LbcDialog buildStack(IWin32Window owner)
    {
        ButtonLabels.Clear();
        lsFieldNames.Clear();
        dFields.Clear();
        dKinds.Clear();

        // The first section describes the form itself, as in IniForm, and
        // is recognised by control=form or simply by being first.
        int iFirstControl = 0;
        if (lsSections.Count > 0)
        {
            InixCodec.Section secForm = lsSections[0];
            string sKind = (secForm.get("control") ?? "").Trim().ToLower();
            bool bIsForm = (sKind == "form") || (secForm.get("control") == null && secForm.Pairs.Count == 0)
                        || (sKind == "" && secForm.get("value") == null && secForm.get("range") == null);
            if (bIsForm) { Title = secForm.Name; iFirstControl = 1; }
        }

        LbcDialog dlg = new LbcDialog(Title, owner);

        // Every label is gathered first so the trigger letters can be
        // decided together: a letter must begin a word and no two controls
        // may share one, which cannot be judged one control at a time.
        List<string> lsLabels = new List<string>();
        List<InixCodec.Section> lsControls = new List<InixCodec.Section>();
        for (int i = iFirstControl; i < lsSections.Count; i++)
        {
            InixCodec.Section sec = lsSections[i];
            string sKind = (sec.get("control") ?? "edit").Trim().ToLower();
            if (sKind == "form" || sKind == "status") continue;
            string sCaption = sec.get("caption");
            if (string.IsNullOrEmpty(sCaption)) sCaption = sec.Name;
            if (sKind == "button") { ButtonLabels.Add(sCaption); continue; }
            lsControls.Add(sec);
            lsLabels.Add(sCaption);
        }
        List<string> lsMarked = LbcDialog.markTriggerLetters(lsLabels);

        for (int i = 0; i < lsControls.Count; i++)
        {
            InixCodec.Section sec = lsControls[i];
            string sName = sec.Name;
            string sKind = (sec.get("control") ?? "edit").Trim().ToLower();
            string sLabel = lsMarked[i];
            string sValue = sec.get("value") ?? "";
            string sMisc = sec.get("misc") ?? "";
            string sTip = sec.get("tip") ?? "";
            if (sTip.Length == 0) sTip = (sec.get("help") ?? "").Replace("|", " ");
            List<string> lsRange = items(sec.get("range"));
            if (has(sMisc, "sort")) lsRange.Sort(StringComparer.CurrentCultureIgnoreCase);
            // NoLabel, from IniForm, for a control that fills the form and
            // whose section name would only repeat the title. The visible
            // label is dropped, but the control is still NAMED for a screen
            // reader, which IniForm could not promise -- an unlabelled
            // control that announces nothing is not a saving.
            bool bNoLabel = has(sMisc, "nolabel");
            Control ctl = null;

            switch (sKind)
            {
                case "label":
                    dlg.addLabel(sLabel.Replace("&", ""));
                    continue;
                case "heading":
                    dlg.addSeparator();
                    dlg.addLabel(sLabel.Replace("&", ""));
                    continue;
                case "separator":
                    dlg.addSeparator();
                    continue;
                case "check":
                    ctl = dlg.addCheckBox(sLabel, number(sValue, 0) != 0, sTip);
                    break;
                case "radio":
                    ctl = dlg.addRadioButton(sLabel, number(sValue, 0) != 0, sTip);
                    break;
                case "list":
                    ctl = dlg.addPickBox(sLabel, lsRange, firstOf(chosen(lsRange, sec.get("selection")), sValue), sTip);
                    break;
                case "combo":
                    // A box you may type in, with the known values beside it,
                    // sorted without regard to case. The starting value need
                    // not be one of them.
                    ctl = dlg.addComboEditBox(sLabel, lsRange,
                        firstOf(chosen(lsRange, sec.get("selection")), sValue), sTip);
                    break;
                case "droplist":
                    // Pick one of the listed values and nothing else.
                    ctl = dlg.addComboPickBox(sLabel, LbcDialog.sortedIgnoringCase(lsRange),
                        firstOf(chosen(lsRange, sec.get("selection")), sValue), sTip);
                    break;
                case "multi":
                    List<int> lsChecked = new List<int>();
                    List<string> lsPicked = chosen(lsRange, sec.get("selection"));
                    for (int j = 0; j < lsRange.Count; j++)
                        if (lsPicked.Contains(lsRange[j])) lsChecked.Add(j);
                    ctl = bNoLabel ? (Control) dlg.addCheckListBox(lsRange, lsChecked, sTip)
                                   : (Control) dlg.addCheckListBox(sLabel, lsRange, lsChecked, sTip);
                    break;
                case "memo":
                    ctl = bNoLabel ? (Control) dlg.addMemo(text(sValue), sTip)
                                   : (Control) dlg.addMemoBox(sLabel, text(sValue), sTip);
                    break;
                case "spin":
                    // Lbc's numeric control has no step of its own, so a
                    // step key in the definition is honoured on the control
                    // after it is made rather than silently ignored.
                    NumericUpDown nud = dlg.addNumericUpDown(sLabel, number(sValue, 0),
                        number(sec.get("min"), 0), number(sec.get("max"), 100), sTip);
                    nud.Increment = number(sec.get("step"), 1);
                    ctl = nud;
                    break;
                case "password":
                default:
                    TextBox txt = dlg.addInputBox(sLabel, sValue, sTip);
                    // Password was a Misc value in IniForm and is a control
                    // type here as well, since that is how people think of it.
                    if (sKind == "password" || has(sMisc, "password")) txt.UseSystemPasswordChar = true;
                    if (has(sMisc, "readonly")) txt.ReadOnly = true;
                    ctl = txt;
                    break;
            }
            if (ctl == null) continue;
            // Only a control built with no Label needs a name of its own; one
            // with a Label carries it already, and a name on top is read twice.
            if (bNoLabel) ctl.AccessibleName = sName;
            lsFieldNames.Add(sName);
            dFields[sName] = ctl;
            dKinds[sName] = (sKind == "password") ? "edit" : sKind;
        }
        return dlg;
    } // build method

    // buildBand: the same definition, laid out IniForm's way. It makes the
    // controls itself rather than through LbcDialog's add methods, because
    // those place as they add and here the placing comes afterwards, once
    // the whole form has been measured. The controls are the same ones.
    public void buildBand(LbcBandDialog dlg)
    {
        ButtonLabels.Clear();
        lsFieldNames.Clear();
        dFields.Clear();
        dKinds.Clear();

        int iFirstControl = firstControlIndex();
        List<InixCodec.Section> lsControls = new List<InixCodec.Section>();
        List<string> lsLabels = new List<string>();
        for (int i = iFirstControl; i < lsSections.Count; i++)
        {
            InixCodec.Section sec = lsSections[i];
            string sKind = (sec.get("control") ?? "edit").Trim().ToLower();
            if (sKind == "form" || sKind == "status") continue;
            string sCaption = sec.get("caption");
            if (string.IsNullOrEmpty(sCaption)) sCaption = sec.Name;
            if (sKind == "button") { ButtonLabels.Add(sCaption); continue; }
            lsControls.Add(sec);
            lsLabels.Add(sCaption);
        }
        List<string> lsMarked = LbcDialog.markTriggerLetters(lsLabels);

        for (int i = 0; i < lsControls.Count; i++)
        {
            InixCodec.Section sec = lsControls[i];
            string sName = sec.Name;
            string sKind = (sec.get("control") ?? "edit").Trim().ToLower();
            string sLabel = lsMarked[i];
            string sCaption = lsLabels[i];
            string sValue = sec.get("value") ?? "";
            string sMisc = sec.get("misc") ?? "";
            string sTip = sec.get("tip") ?? "";
            if (sTip.Length == 0) sTip = (sec.get("help") ?? "").Replace("|", " ");
            List<string> lsRange = items(sec.get("range"));
            if (has(sMisc, "sort")) lsRange.Sort(StringComparer.CurrentCultureIgnoreCase);
            bool bNoLabel = has(sMisc, "nolabel");
            List<string> lsPicked = chosen(lsRange, sec.get("selection"));
            Control ctl = null;
            string sLayoutKind = sKind;

            switch (sKind)
            {
                case "label":
                case "heading":
                case "separator":
                    Label lbl = new Label();
                    lbl.Text = (sKind == "separator") ? "" : sCaption;
                    ctl = lbl;
                    sLayoutKind = "label";
                    bNoLabel = true;
                    break;
                case "check":
                    CheckBox chk = new CheckBox();
                    chk.Text = sLabel;
                    chk.Checked = number(sValue, 0) != 0;
                    ctl = chk;
                    bNoLabel = true;
                    break;
                case "radio":
                    RadioButton rad = new RadioButton();
                    rad.Text = sLabel;
                    rad.Checked = number(sValue, 0) != 0;
                    ctl = rad;
                    bNoLabel = true;
                    break;
                case "list":
                    ListBox lst = new ListBox();
                    foreach (string sOne in lsRange) lst.Items.Add(sOne);
                    if (lsPicked.Count > 0) lst.SelectedItem = lsPicked[0];
                    else if (sValue.Length > 0 && lsRange.Contains(sValue)) lst.SelectedItem = sValue;
                    // A pick list with nothing given starts on its first item, never on no item at all.
                    if (lst.SelectedIndex < 0 && lst.Items.Count > 0) lst.SelectedIndex = 0;
                    ctl = lst;
                    break;
                case "combo":
                case "droplist":
                    ComboBox cbo = new ComboBox();
                    cbo.DropDownStyle = (sKind == "combo")
                        ? ComboBoxStyle.DropDown : ComboBoxStyle.DropDownList;
                    if (sKind == "combo")
                    {
                        cbo.AutoCompleteMode = AutoCompleteMode.SuggestAppend;
                        cbo.AutoCompleteSource = AutoCompleteSource.ListItems;
                    }
                    foreach (string sOne in LbcDialog.sortedIgnoringCase(lsRange)) cbo.Items.Add(sOne);
                    if (lsPicked.Count > 0) cbo.SelectedItem = lsPicked[0];
                    else if (sValue.Length > 0 && lsRange.Contains(sValue)) cbo.SelectedItem = sValue;
                    else if (sKind == "combo") cbo.Text = sValue;
                    ctl = cbo;
                    sLayoutKind = "list";
                    break;
                case "multi":
                    CheckedListBox clb = new CheckedListBox();
                    clb.CheckOnClick = true;
                    foreach (string sOne in lsRange)
                        clb.Items.Add(sOne, lsPicked.Contains(sOne));
                    ctl = clb;
                    sLayoutKind = "multi";
                    break;
                case "memo":
                    TextBox mem = new TextBox();
                    mem.Multiline = true;
                    mem.ScrollBars = ScrollBars.Vertical;
                    mem.AcceptsReturn = true;
                    mem.Text = text(sValue);
                    if (has(sMisc, "readonly")) mem.ReadOnly = true;
                    ctl = mem;
                    break;
                case "spin":
                    NumericUpDown nud = new NumericUpDown();
                    nud.Minimum = number(sec.get("min"), 0);
                    nud.Maximum = number(sec.get("max"), 100);
                    nud.Increment = number(sec.get("step"), 1);
                    nud.Value = Math.Max(nud.Minimum, Math.Min(nud.Maximum, number(sValue, 0)));
                    ctl = nud;
                    sLayoutKind = "edit";
                    break;
                case "password":
                default:
                    TextBox txt = new TextBox();
                    txt.Text = sValue;
                    if (sKind == "password" || has(sMisc, "password")) txt.UseSystemPasswordChar = true;
                    if (has(sMisc, "readonly")) txt.ReadOnly = true;
                    ctl = txt;
                    sLayoutKind = "edit";
                    break;
            }
            if (ctl == null) continue;
            dlg.addItem(sLayoutKind, sCaption, ctl, sTip, lsRange, bNoLabel);
            if (sKind == "label" || sKind == "heading" || sKind == "separator") continue;
            lsFieldNames.Add(sName);
            dFields[sName] = ctl;
            dKinds[sName] = (sKind == "password") ? "edit" : sKind;
        }
    } // buildBand method

    // firstControlIndex: whether the first section describes the form
    // itself, as IniForm's did, or is already a control.
    private int firstControlIndex()
    {
        if (lsSections.Count == 0) return 0;
        InixCodec.Section secForm = lsSections[0];
        string sKind = (secForm.get("control") ?? "").Trim().ToLower();
        bool bIsForm = (sKind == "form") || (secForm.get("control") == null && secForm.Pairs.Count == 0)
                    || (sKind == "" && secForm.get("value") == null && secForm.get("range") == null);
        if (!bIsForm) return 0;
        Title = secForm.Name;
        return 1;
    } // firstControlIndex method

    // gatherResults: read every field, whichever layout put it on screen.
    // Shared so the two paths cannot answer differently.
    private void gatherResults()
    {
        foreach (string sName in lsFieldNames)
        {
            Control ctl = dFields[sName];
            RadioButton rad = ctl as RadioButton;
            CheckBox chk = ctl as CheckBox;
            CheckedListBox clb = ctl as CheckedListBox;
            if (rad != null) { Results[sName] = rad.Checked ? "1" : "0"; continue; }
            if (chk != null) { Results[sName] = chk.Checked ? "1" : "0"; continue; }
            if (clb != null)
            {
                List<string> lsTicked = new List<string>();
                foreach (object oItem in clb.CheckedItems) lsTicked.Add(System.Convert.ToString(oItem));
                Results[sName] = string.Join("\n", lsTicked.ToArray());
                continue;
            }
            Results[sName] = ctl.Text;
        }
    } // gatherResults method

    private static string firstOf(List<string> lsChosen, string sFallback)
    {
        return (lsChosen != null && lsChosen.Count > 0) ? lsChosen[0] : (sFallback ?? "");
    } // firstOf method

    // run: build the dialog, show it, and gather what the user chose.
    // Returns the button pressed, or "" when the form was cancelled.
    public string run(IWin32Window owner)
    {
        return (Layout == FormLayout.Band) ? runBand(owner) : runStack(owner);
    } // run method

    // runBand: IniForm's arrangement, through LbcBandLayout. The controls
    // are the same controls; only who decides where they go differs.
    public string runBand(IWin32Window owner)
    {
        LbcBandDialog dlg = new LbcBandDialog(Title, owner);
        buildBand(dlg);
        string sPressedBand = dlg.run(ButtonLabels.ToArray());
        ButtonPressed = (sPressedBand ?? "").Replace("&", "");
        Results.Clear();
        if (ButtonPressed.Length == 0
            || string.Equals(ButtonPressed, "Cancel", StringComparison.OrdinalIgnoreCase))
        {
            dlg.Dispose();
            return ButtonPressed;
        }
        gatherResults();
        Results[ButtonPressed] = "1";
        dlg.Dispose();
        return ButtonPressed;
    } // runBand method

    public string runStack(IWin32Window owner)
    {
        LbcDialog dlg = buildStack(owner);
        string sPressed;
        if (ButtonLabels.Count > 0) sPressed = dlg.runWithButtons(ButtonLabels.ToArray());
        else sPressed = dlg.runOkCancel() ? "OK" : "";
        ButtonPressed = (sPressed ?? "").Replace("&", "");
        Results.Clear();
        if (ButtonPressed.Length == 0 || string.Equals(ButtonPressed, "Cancel", StringComparison.OrdinalIgnoreCase))
        {
            dlg.Dispose();
            return ButtonPressed;
        }
        gatherResults();
        Results[ButtonPressed] = "1";
        dlg.Dispose();
        return ButtonPressed;
    } // runStack method

    // resultsSection: what the user chose, ready to be written as .inix.
    // One section named Results, as IniForm produced, with a key per
    // control. A multi-selection answer spans lines, which .inix allows
    // and .ini did not.
    public InixCodec.Section resultsSection()
    {
        InixCodec.Section sec = new InixCodec.Section("Results");
        foreach (string sName in lsFieldNames)
            sec.Pairs.Add(new InixCodec.Pair(sName, Results.ContainsKey(sName) ? Results[sName] : ""));
        if (ButtonPressed.Length > 0) sec.Pairs.Add(new InixCodec.Pair(ButtonPressed, "1"));
        return sec;
    } // resultsSection method

    // The three methods IniForm's COM server published, under their own
    // names, so a caller written against it needs nothing new learnt:
    // runForm shows a form from a file and returns whether it was
    // completed, showResults displays what came back, and getResult
    // fetches one answer by the control's name.
    public bool runForm(string sSource, IWin32Window owner)
    {
        return runFile(sSource, owner).Length > 0;
    } // runForm method

    public void showResults(IWin32Window owner)
    {
        StringBuilder sb = new StringBuilder();
        foreach (string sName in lsFieldNames)
            sb.Append(sName + " = " + (Results.ContainsKey(sName) ? Results[sName] : "") + "\r\n");
        MessageBox.Show(owner as IWin32Window, sb.ToString(), Title + " results");
    } // showResults method

    public string getResult(string sKey)
    {
        return Results.ContainsKey(sKey) ? Results[sKey] : "";
    } // getResult method

    // runFile: the whole of IniForm's command line behaviour, in one call.
    // Give it the path of a definition and it shows the form and writes the
    // answers beside it, replacing "_input" with "_output" in the name, or
    // adding "_output" when the name says nothing.
    //
    // Returns the button pressed, or "" when the form was cancelled, in
    // which case no output file is written -- a cancelled form should leave
    // no answers lying about to be mistaken for real ones.
    // runFile on an instance: the same work, but this object keeps the
    // answers so getResult and showResults can be asked afterwards.
    public string runFile(string sInputPath, IWin32Window owner)
    {
        lsSections = InixCodec.read(sInputPath);
        string sPressed = run(owner);
        if (sPressed.Length == 0) return "";
        writeResults(sInputPath);
        return sPressed;
    } // runFile method (instance)

    // writeResults: the answers, beside the definition, with _input in the
    // name changed to _output, or _output added when the name says nothing.
    public void writeResults(string sInputPath)
    {
        string sDir = Path.GetDirectoryName(sInputPath);
        string sStem = Path.GetFileNameWithoutExtension(sInputPath);
        string sExtension = Path.GetExtension(sInputPath);
        if (sStem.EndsWith("_input", StringComparison.OrdinalIgnoreCase))
            sStem = sStem.Substring(0, sStem.Length - "_input".Length) + "_output";
        else sStem += "_output";
        List<InixCodec.Section> lsOut = new List<InixCodec.Section>();
        lsOut.Add(resultsSection());
        InixCodec.writeAsConfig(Path.Combine(sDir, sStem + sExtension), lsOut);
    } // writeResults method

    // runFileOnce: the same thing without keeping an object, for a caller
    // that wants only the button and will read the output file itself.
    public static string runFileOnce(string sInputPath, IWin32Window owner)
    {
        LbcInixForm frm = new LbcInixForm(InixCodec.read(sInputPath));
        return frm.runFile(sInputPath, owner);
    } // runFileOnce method
} // class LbcInixForm

// =====================================================================
// LbcListView: the Lbc-enhanced ListView that embodies DbDo's
// "db cursor" concept.
//
// The db cursor is the user's position in the current recordset:
// a current ROW and a current COLUMN.
//
//   Row    -- always the ListView's single focused row. Whenever
//             the recordset has at least one row, exactly one row
//             carries both keyboard focus and ListView selection
//             (ensureCursorRow enforces the invariant). ListView
//             selection is purely the cursor; multi-row selection
//             semantics belong to DbDo's mark infrastructure (the
//             standard boolean 'marked' column, Set Mark
//             Control+M, Clear Mark, Toggle Marked Control+Space,
//             and the marked-navigation family).
//   Column -- a virtual construct: the standard ListView has no
//             cell focus, so the current column lives here as
//             cursorColumn (0-based display-column index) and is
//             voiced rather than drawn. The owning form keeps the
//             ADO absolutePosition (1-based) as the row's source
//             of truth and mirrors it to the focused row.
//
// Column-preservation principle: the cursor column persists
// across row movement (arrows, PageUp/PageDown, jumps, refresh)
// and changes only when a command explicitly or implicitly says
// otherwise (Home/End, Alt+Control+LeftArrow/RightArrow, the
// corner moves, type-ahead column targeting, or a table switch
// restoring that table's remembered column by name).
// =====================================================================
public class LbcListView : ListView
{
    // Fields
    private int iCursorColumn = 0;

    // cursorColumn: 0-based index of the db cursor's current
    // column among the displayed columns. Clamped on set.
    public int cursorColumn
    {
        get { return iCursorColumn; }
        set
        {
            int iMax = (Columns.Count > 0) ? Columns.Count - 1 : 0;
            if (value < 0) value = 0;
            if (value > iMax) value = iMax;
            iCursorColumn = value;
        }
    }

    // cursorRowIndex: 0-based index of the db cursor's row (the
    // focused row), or -1 when the list is empty.
    public int cursorRowIndex
    {
        get
        {
            if (FocusedItem != null) return FocusedItem.Index;
            if (SelectedIndices.Count > 0) return SelectedIndices[0];
            return -1;
        }
    }

    // ensureCursorRow: enforce the invariant that a non-empty
    // list always has exactly one row carrying both focus and
    // selection. Returns true when a row holds the cursor on
    // exit. Safe in VirtualMode (SelectedIndices.Add and Items[i]
    // both work against virtual items).
    public bool ensureCursorRow()
    {
        int iRow;
        if (VirtualListSize <= 0 && !VirtualMode && Items.Count == 0) return false;
        if (VirtualMode && VirtualListSize <= 0) return false;
        iRow = cursorRowIndex;
        if (iRow < 0) iRow = 0;
        try
        {
            if (SelectedIndices.Count == 0) SelectedIndices.Add(iRow);
            if (FocusedItem == null) Items[iRow].Focused = true;
            // Force the native selected + focused state so screen
            // readers see a real selection, not the focused-but-
            // unselected state that managed selection leaves in
            // VirtualMode (which JAWS announced as "Unselected").
            selectAndFocusNative(iRow);
        }
        catch { return false; }
        return true;
    }

    // ---- Native selection state (VirtualMode) ----
    // WinForms' SelectedIndices.Add sets the managed selection, but
    // in VirtualMode the native list-item state that MSAA / UIA
    // (and therefore JAWS) read for "selected" is not reliably set
    // until the control is focused and the user acts (pressing
    // Space). That left the current row announced as "Unselected"
    // on first open. Sending LVM_SETITEMSTATE with LVIS_SELECTED |
    // LVIS_FOCUSED reproduces exactly what Space does, so the row
    // reads as selected immediately and on every programmatic move.
    private const int iLvmFirst = 0x1000;
    private const int iLvmSetItemState = iLvmFirst + 43;
    private const int iLvisFocused = 0x0001;
    private const int iLvisSelected = 0x0002;

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Auto)]
    private struct LVITEM
    {
        public int mask;
        public int iItem;
        public int iSubItem;
        public int state;
        public int stateMask;
        public IntPtr pszText;
        public int cchTextMax;
        public int iImage;
        public IntPtr lParam;
        public int iIndent;
        public int iGroupId;
        public int cColumns;
        public IntPtr puColumns;
        public IntPtr piColFmt;
        public int iGroup;
    }

    [DllImport("user32.dll", CharSet = CharSet.Auto)]
    private static extern IntPtr SendMessage(IntPtr hWnd, int iMsg, IntPtr wParam, ref LVITEM lvi);

    // selectAndFocusNative: force native LVIS_SELECTED | LVIS_FOCUSED
    // on the given 0-based row. Only state and stateMask are used by
    // LVM_SETITEMSTATE. Best-effort; never throws.
    public void selectAndFocusNative(int iIndex)
    {
        if (iIndex < 0 || !IsHandleCreated) return;
        if (VirtualMode && iIndex >= VirtualListSize) return;
        try
        {
            LVITEM lvi = new LVITEM();
            lvi.stateMask = iLvisSelected | iLvisFocused;
            lvi.state = iLvisSelected | iLvisFocused;
            SendMessage(this.Handle, iLvmSetItemState, (IntPtr)iIndex, ref lvi);
        }
        catch { }
    }
}

// =====================================================================
// LaunchDialog: the one dialog of every Homer LAUNCH APP (23 October 2026).
//
// A launch app takes source paths and settings, runs a process, writes files
// and folders into an output directory the user names, reports in a Results
// box and closes: 2htm, BatCon, extCheck, HomerScribe, urlCheck and urlFido.
// Their dialogs had drifted apart. This class builds the parts they share, so
// every one has the same bands, names, letters and keys; an app adds only its
// own transformation controls between the source and output bands.
//
// THE BANDS, in reading and tab order (help\LaunchDialog.md has the reasons):
//   1. Source:      "&Source paths:" box, "&Browse local source" button
//   2. Transforms:  the app's checkboxes choosing what is done to the sources
//   3. More:        the app's other controls shaping that work
//   4. Output:      "&Output directory:" box, "&Choose output directory" button
//   5. Operation:   "&Force replacements", "&Use configuration",
//                   "&View output directory" checkboxes (alphabetical)
//   6. Commands:    "&Default settings", "&Help" buttons (alphabetical)
//   7. Commit:      OK and Cancel alone, right-aligned, no access keys
// An empty band is simply not added.
//
// WHY OK AND CANCEL STAND ALONE. Microsoft's Windows dialog guidance puts
// commit buttons in one right-aligned row along the bottom, allows only
// buttons that act on the whole window there, and asks for a clear
// separation between buttons that close the window and buttons that do not.
// Help and Default settings leave the dialog open (Default settings reopens it
// with the defaults), so they have a band of their own above the row.
//
// LETTERS. The standard controls keep the same Alt letters in every app:
// S, B, O, C, F, U, V, D and H. An app's own control that comes first and
// claims one of them keeps it, by the Homer rule that the first control to
// claim a letter keeps it; the standard control then takes its next word's
// initial, or goes without. OK and Cancel have no letter: Control+Enter and
// Escape press them from any control.
//
// KEYS. Control+Enter presses OK and Escape presses Cancel from any control;
// F1 opens Help; F11 checks the web for a newer version from anywhere, though
// no control shows it. The Help box says so, and says where the runtime logs
// are kept, since logging is automatic.
//
// RESULTS. Every run ends with showResults: a message box titled
// "<App> Results" whose one OK button has the focus, so Enter, Space or
// Escape dismisses it, after which the app closes.
public class LaunchDialog : IDisposable
{
    // The Results box shows at most this many lines; the rest are written to
    // a file whose path the box gives.
    private const int iResultsLineLimit = 15;

    public string appName;
    public Button browseButton;
    public Button chooseButton;
    public Button defaultSettingsButton;
    public LbcDialog dialog;
    public CheckBox forceBox;
    public Button helpButton;
    public Environment.SpecialFolder knownFolder = Environment.SpecialFolder.MyDocuments;
    public TextBox outputBox;
    public bool ownPickers = false;
    public TextBox sourceBox;
    public Action sourceChosen;
    public string sourceFilter = "All files (*.*)|*.*";
    public string sourcePick = "files";
    public CheckBox useConfigBox;
    public CheckBox viewOutputBox;

    // appKey: a key the app claims for itself, after Escape and F11.
    public Func<Keys, bool> appKey;

    public LaunchDialog(string sAppName)
    {
        appName = sAppName ?? "";
        dialog = new LbcDialog(appName, null);
        dialog.helpNote = helpNote(appName);
        // WHERE AM I IN A LAUNCH APP (kit 1.220.0): Control+Slash says what the dialog is for, then the job as it
        // stands, the same way in 2htm, BatCon, extCheck, HomerScribe, urlCheck and urlFido.
        dialog.purpose = "Choose the sources, what to do with them and where the results go; Control+Enter starts.";
        dialog.summaryText = jobSummary;
    }

    // THE SAME TIP FOR THE SAME CONTROL IN EVERY LAUNCH APP (kit 1.220.0). An app that passes "" for a standard
    // control's tip gets these; one that passes its own keeps it. Each is one sentence for Shift+F1.
    // ONE NAME, ONE SENTENCE (kit 1.221.0, the author's ruling of 12 November 2026: the same command has the same name,
    // description and binding in every launch app). Choose output directory, Use configuration and View output
    // directory do the same thing everywhere, so every app takes these; Source paths and Output directory say what
    // that app reads and writes, so an app may give its own; Browse local source's sentence is made from what it picks
    // and where it opens (browseTipFor). The switches' sentences are the same words for the command line.
    public const string sourceTip = "The files, folders, patterns or web addresses to work on, separated by semicolons or new lines, typed as they are, no quotes needed; a folder means every file in it.";
    public const string outputTip = "The directory the results are written to; it is made if it does not exist.";
    public const string chooseTip = "Pick the output directory in a standard folder dialog.";
    public const string useConfigTip = "Load the saved settings at startup, and save them when you press OK.";
    public const string viewOutputTip = "Open the output directory in File Explorer when the run is done.";
    public const string forceSwitch = "Do the work again for a source whose result is already there, replacing the old result; without it, that source is skipped and its result kept.";
    public const string useConfigSwitch = "Load the saved settings at startup, and in the dialog save them when you press OK.";
    public const string viewOutputSwitch = "Open the output directory in File Explorer when the run is done.";
    public const string defaultSettingsSwitch = "Forget the saved settings and stop.";
    public const string helpSwitch = "Show these switches and stop.";

    // browseTipFor: Browse local source's sentence, from what it picks and the folder it opens in when Source paths is
    // empty, so it is right for every app without each wording its own.
    public string browseTipFor()
    {
        string sFolder = knownFolder == Environment.SpecialFolder.MyVideos ? "Videos" : knownFolder == Environment.SpecialFolder.MyMusic ? "Music"
            : knownFolder == Environment.SpecialFolder.MyPictures ? "Pictures" : "Documents";
        string sWhat = sourcePick == "list" ? "Pick a text file that lists the sources, one per line," : sourcePick == "folder" ? "Pick a folder of sources" : "Pick one or more source files";
        return sWhat + " in a standard dialog; it opens where Source paths points, else in your " + sFolder + " folder.";
    }

    // sourcePaths: the sources the Source paths box names, by the kit's Sources rules (Paths.cs, kit 1.422.0): separated
    // by semicolons or new lines, verbatim, no quotes needed; an @list replaced by its lines. A folder means the files in
    // it and below it; a wildcard pattern, the files it matches; a web address, or a domain such as acb.org, stays a web
    // address. At most 10,000.
    public string[] sourcePaths()
    {
        List<string> lsOut = new List<string>();
        foreach (string sSource in Sources.items(sourceBox == null ? "" : sourceBox.Text))
        {
            string sKind = Sources.kindOf(sSource);
            if (sKind == Sources.Folder || sKind == Sources.Pattern) lsOut.AddRange(Sources.expandFiles(sSource, sKind == Sources.Folder));
            else if (sKind == Sources.Url) lsOut.Add(Sources.normalizeUrl(sSource));
            else lsOut.Add(sSource);
            if (lsOut.Count >= 10000) { lsOut.RemoveRange(10000, lsOut.Count - 10000); break; }
        }
        return lsOut.ToArray();
    }

    // jobSummary: the job as it stands, for Control+Slash.
    public string jobSummary()
    {
        List<string> lsSaid = new List<string>();
        string[] aSources = sourcePaths();
        if (aSources.Length == 0) lsSaid.Add("No sources yet");
        else lsSaid.Add(aSources.Length + (aSources.Length == 1 ? " source, " : " sources, the first ") + Path.GetFileName(aSources[0]));
        List<string> lsMarked = new List<string>();
        Stack<Control> stControls = new Stack<Control>();
        if (dialog.form != null) stControls.Push(dialog.form);
        List<CheckBox> lsBoxes = new List<CheckBox>();
        while (stControls.Count > 0)
        {
            Control ctl = stControls.Pop();
            CheckBox chk = ctl as CheckBox;
            if (chk != null && chk != forceBox && chk != useConfigBox && chk != viewOutputBox) lsBoxes.Add(chk);
            foreach (Control ctlChild in ctl.Controls) stControls.Push(ctlChild);
        }
        lsBoxes.Sort(delegate(CheckBox a, CheckBox b) { return a.TabIndex.CompareTo(b.TabIndex); });
        foreach (CheckBox chk in lsBoxes) if (chk.Checked) lsMarked.Add(LbcHints.plainName(chk.Text));
        if (lsBoxes.Count > 0) lsSaid.Add(lsMarked.Count == 0 ? "Nothing marked to do" : "Marked: " + string.Join(", ", lsMarked.ToArray()));
        string sOutput = outputBox == null ? "" : outputBox.Text.Trim();
        lsSaid.Add(sOutput.Length == 0 ? "No output directory yet" : "Output directory: " + sOutput);
        if (forceBox != null) lsSaid.Add("Force replacements " + (forceBox.Checked ? "marked" : "unmarked"));
        return string.Join(". ", lsSaid.ToArray()) + ".";
    }

    // ---- the standard bands ----------------------------------------------

    // Band 1. sPick says what Browse local source picks: "files" (several
    // files, filtered by sourceFilter), "list" (one file, such as a url list)
    // or "folder". Set ownPickers when the app wires Browse and Choose itself
    // (urlCheck does, because the shell pickers hang under pythonnet).
    public TextBox addSourceBand(string sValue, string sTip, string sBrowseTip)
    {
        dialog.addBand();
        sourceBox = dialog.addInputBox(markFree("&Source paths:"), sValue, string.IsNullOrEmpty(sTip) ? sourceTip : sTip);
        browseButton = dialog.addButton(markFree("&Browse local source"), string.IsNullOrEmpty(sBrowseTip) ? browseTipFor() : sBrowseTip);
        dialog.endBand();
        if (!ownPickers) browseButton.Click += delegate(object o, EventArgs e) { browseSource(); };
        return sourceBox;
    }

    // Band 4.
    public TextBox addOutputBand(string sValue, string sTip, string sChooseTip)
    {
        dialog.addBand();
        outputBox = dialog.addInputBox(markFree("&Output directory:"), sValue, string.IsNullOrEmpty(sTip) ? outputTip : sTip);
        chooseButton = dialog.addButton(markFree("&Choose output directory"), string.IsNullOrEmpty(sChooseTip) ? chooseTip : sChooseTip);
        dialog.endBand();
        if (!ownPickers) chooseButton.Click += delegate(object o, EventArgs e) { chooseOutput(); };
        return outputBox;
    }

    // FORCE REPLACEMENTS, THE SAME IN EVERY APP (24 October 2026). Unchecked, a
    // source whose result is already in the output directory is skipped, its
    // result kept, and counted in the Results box with keptLine's hint.
    // Checked, the work is done again, and the old result is kept aside until
    // the new one is complete, so a failed run never loses both. It is the first
    // checkbox of the operation band, beside Use configuration and View output
    // directory, because, like them, it governs the run as a whole rather than
    // what is done to each source; help\LaunchDialog.md weighs the other place.
    public const string forceTip = "Do the work again for a source whose result is already there, replacing the old result once the new one is complete. Unmarked, that source is skipped and its result kept.";

    // keptLine: the Results box's line for results kept because Force
    // replacements was off -- "Skipped 2 files whose results were already
    // there. Mark Force replacements, or use -f, to replace them." Empty for 0.
    public static string keptLine(int iCount, string sNoun)
    {
        if (iCount <= 0) return "";
        string sNouns = iCount == 1 ? sNoun : sNoun + "s";
        return "Skipped " + iCount + " " + sNouns + (iCount == 1 ? " whose result was" : " whose results were")
            + " already there. Mark Force replacements, or use -f, to replace " + (iCount == 1 ? "it." : "them.");
    }

    // Bands 5 and 6. A null tip leaves that checkbox out, for an app with no
    // such choice; an empty Force tip gives the standard one, forceTip.
    public bool addOperationBands(bool bForce, string sForceTip, bool bUseConfig, string sConfigTip,
        bool bViewOutput, string sViewTip)
    {
        if (sForceTip != null || sConfigTip != null || sViewTip != null)
        {
            dialog.addBand();
            if (sForceTip != null) forceBox = dialog.addCheckBox(markFree("&Force replacements"), bForce, sForceTip == "" ? forceTip : sForceTip);
            if (sConfigTip != null) useConfigBox = dialog.addCheckBox(markFree("&Use configuration"), bUseConfig, sConfigTip == "" ? useConfigTip : sConfigTip);
            if (sViewTip != null) viewOutputBox = dialog.addCheckBox(markFree("&View output directory"), bViewOutput, sViewTip == "" ? viewOutputTip : sViewTip);
            dialog.endBand();
        }
        dialog.addBand();
        defaultSettingsButton = dialog.addClosingButton(markFree("&Default settings"),
            "Put every field back as it was out of the box, and forget any saved configuration.");
        helpButton = dialog.addHelpButton(markFree("&Help"),
            "Each field with its tip, the dialog keys, where the logs are kept, and the version check (F1 here too).");
        dialog.endBand();
        return true;
    }

    // run: show the dialog. Returns "OK", "Cancel" or "Default settings".
    public string run()
    {
        dialog.commandKey = delegate(Keys k)
        {
            if (k == Keys.Escape)
            {
                // ESCAPE CANCELS FROM ANY CONTROL, claimed before a control can
                // keep it for itself.
                dialog.form.DialogResult = DialogResult.Cancel;
                dialog.form.Close();
                return true;
            }
            if (k == Keys.F11)
            {
                // F11: is there a newer version on the web? (Elevate sounds
                // like eleven.) When its setup program starts, this copy steps
                // aside.
                if (!Elevate.isConfigured) { Say.say("No version check is set up"); return true; }
                if (Elevate.offer(dialog.form))
                {
                    dialog.form.DialogResult = DialogResult.Cancel;
                    dialog.form.Close();
                }
                return true;
            }
            return appKey != null && appKey(k);
        };
        string sButton = dialog.runWithButtons(new string[] { "OK", "Cancel" }, true);
        if (string.IsNullOrEmpty(sButton)) sButton = "Cancel";
        return sButton;
    }

    public void Dispose()
    {
        if (dialog != null) dialog.Dispose();
        dialog = null;
    }

    // ---- pickers -----------------------------------------------------------

    // browseSource: Browse local source, starting where the field points,
    // else in the app's known folder (Documents unless the app says).
    public bool browseSource()
    {
        string sStart = startFolder(sourceBox.Text, knownFolder);
        string sPicked = null;
        if (sourcePick == "folder")
        {
            using (FolderBrowserDialog dlgFolder = new FolderBrowserDialog())
            {
                dlgFolder.Description = "Choose a folder of sources";
                dlgFolder.ShowNewFolderButton = false;
                dlgFolder.SelectedPath = sStart;
                if (dlgFolder.ShowDialog(dialog.form) == DialogResult.OK) sPicked = dlgFolder.SelectedPath;
            }
        }
        else
        {
            using (OpenFileDialog dlgFile = new OpenFileDialog())
            {
                dlgFile.Title = sourcePick == "list" ? "Choose a list of sources" : "Choose sources";
                dlgFile.Filter = sourceFilter;
                dlgFile.Multiselect = sourcePick != "list";
                dlgFile.CheckFileExists = true;
                dlgFile.InitialDirectory = sStart;
                if (dlgFile.ShowDialog(dialog.form) == DialogResult.OK)
                {
                    // Written by the Sources rules: semicolons between, no quotes (kit 1.422.0).
                    sPicked = Sources.join(dlgFile.FileNames);
                }
            }
        }
        if (sPicked != null)
        {
            sourceBox.Text = sPicked;
            if (sourceChosen != null) sourceChosen();
        }
        sourceBox.Focus();
        return sPicked != null;
    }

    // chooseOutput: Choose output directory, starting at the field's folder,
    // else the app's known folder.
    public bool chooseOutput()
    {
        bool bChosen = false;
        using (FolderBrowserDialog dlgFolder = new FolderBrowserDialog())
        {
            dlgFolder.Description = "Choose the output directory";
            dlgFolder.ShowNewFolderButton = true;
            dlgFolder.SelectedPath = startFolder(outputBox.Text, knownFolder);
            if (dlgFolder.ShowDialog(dialog.form) == DialogResult.OK)
            {
                outputBox.Text = dlgFolder.SelectedPath;
                bChosen = true;
            }
        }
        outputBox.Focus();
        return bChosen;
    }

    // ---- shared helpers ----------------------------------------------------

    // markFree: a standard label with its usual letter, or the next free word
    // initial when an earlier control holds that letter, or none.
    private string markFree(string sLabel)
    {
        string sTaken = takenLetters(dialog.form);
        int iAmp = sLabel.IndexOf('&');
        if (iAmp >= 0 && iAmp + 1 < sLabel.Length && sTaken.IndexOf(Char.ToUpper(sLabel[iAmp + 1])) < 0) return sLabel;
        return LbcDialog.markTriggerLetter(sLabel, sTaken);
    }

    private static string takenLetters(Control ctlParent)
    {
        StringBuilder sbTaken = new StringBuilder();
        foreach (Control ctl in ctlParent.Controls)
        {
            string sText = ctl.Text ?? "";
            int iAmp = sText.IndexOf('&');
            if (iAmp >= 0 && iAmp + 1 < sText.Length && !(ctl is TextBox)) sbTaken.Append(Char.ToUpper(sText[iAmp + 1]));
            if (ctl.Controls.Count > 0) sbTaken.Append(takenLetters(ctl));
        }
        return sbTaken.ToString();
    }

    private static string quoted(string sPath)
    {
        return (sPath ?? "").IndexOf(' ') >= 0 ? "\"" + sPath + "\"" : (sPath ?? "");
    }

    // knownFolderPath: a Windows known folder, or the current folder when it
    // cannot be found.
    public static string knownFolderPath(Environment.SpecialFolder oFolder)
    {
        try
        {
            string sPath = Environment.GetFolderPath(oFolder);
            if (!string.IsNullOrEmpty(sPath) && Directory.Exists(sPath)) return sPath;
            sPath = Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
            if (!string.IsNullOrEmpty(sPath) && Directory.Exists(sPath)) return sPath;
        }
        catch (Exception) { }
        return Directory.GetCurrentDirectory();
    }

    // startFolder: where a picker opens -- the folder the field's first path
    // names or lies in, else the known folder. Microsoft's advice is to open
    // where the user already is, and otherwise in the known folder for the
    // kind of content.
    public static string startFolder(string sFieldText, Environment.SpecialFolder oFolder)
    {
        try
        {
            string sText = (sFieldText ?? "").Trim();
            List<string> lsGiven = Sources.split(sText);   // the first source, by the kit's Sources rules
            string sFirst = lsGiven.Count > 0 ? lsGiven[0] : "";
            if (sFirst.StartsWith("@")) sFirst = sFirst.Substring(1);
            sFirst = Environment.ExpandEnvironmentVariables(sFirst);
            // A web address is not a folder to start in; a drive's colon is the second character, a scheme's comes later.
            if (sFirst != "" && sFirst.IndexOf(':') <= 1)
            {
                if (sFirst.IndexOfAny(new char[] { '*', '?' }) >= 0) sFirst = Path.GetDirectoryName(sFirst) ?? "";
                if (sFirst != "" && Directory.Exists(sFirst)) return Path.GetFullPath(sFirst);
                string sParent = sFirst != "" ? Path.GetDirectoryName(sFirst) : "";
                if (!string.IsNullOrEmpty(sParent) && Directory.Exists(sParent)) return Path.GetFullPath(sParent);
            }
        }
        catch (Exception) { }
        return knownFolderPath(oFolder);
    }

    // logFolder: where a launch app's runtime logs are kept.
    public static string logFolder(string sAppName)
    {
        return Path.Combine(Path.Combine(Homer.Paths.localAppData(), sAppName), "logs");
    }

    // helpNote: the lines a launch dialog adds to its Help box.
    public static string helpNote(string sAppName)
    {
        return "F11 checks the web for a newer version of " + sAppName + " and offers to install it. It works from any control, though no control shows it.\r\n"
             + "Logging is automatic: every run writes a log in %LOCALAPPDATA%\\" + sAppName + "\\logs, named "
             + sAppName + "-yyyyMMdd-HHmmss.log for the date and time it started, so the newest is last in alphabetical order.";
    }

    // confirmOutput: offer to make an output directory that does not exist yet, Yes by default; false sends the
    // person back to the dialog (kit 1.258.0, 18 November 2026). BatCon, extCheck, urlCheck and urlFido each had a
    // copy, in Windows message boxes that answered neither Shift+F1 nor Control+Slash, and they called the same
    // thing a folder in one and a directory in another. Now one Lbc question says it the same way in every app, in
    // the words of the Output directory box.
    public static bool confirmOutput(string sAppName, string sFolder)
    {
        string sCandidate = (sFolder ?? "").Trim();
        if (sCandidate.Length >= 2 && sCandidate[0] == '"' && sCandidate[sCandidate.Length - 1] == '"')
            sCandidate = sCandidate.Substring(1, sCandidate.Length - 2).Trim();
        if (sCandidate.Length == 0) return true;
        try { if (Directory.Exists(sCandidate)) return true; } catch (Exception) { return true; }
        if (LbcMessage.show(Form.ActiveForm, "Create the output directory " + sCandidate + "?", sAppName, MessageBoxButtons.YesNo,
            MessageBoxIcon.Question, MessageBoxDefaultButton.Button1) != DialogResult.Yes)
        {
            Log.info("Output directory not created, at the person's answer: " + sCandidate);
            return false;
        }
        try
        {
            Directory.CreateDirectory(sCandidate);
            Log.info("Output directory created: " + sCandidate);
            return true;
        }
        catch (Exception oError)
        {
            Log.info("Output directory could not be created: " + sCandidate + ": " + oError.Message);
            LbcMessage.show(Form.ActiveForm, "Could not create the output directory " + sCandidate + ": " + oError.Message, sAppName,
                MessageBoxButtons.OK, MessageBoxIcon.Warning);
            return false;
        }
    }

    // finish: the end of every GUI launch -- the Results box, then, once it is
    // closed, the output directory in File Explorer when View output directory
    // was checked. The folder opens after the box rather than before it, so
    // Explorer does not take the focus away from the results. The caller exits
    // when this returns.
    public static bool finish(string sAppName, string sText, bool bProblem, string sViewFolder)
    {
        showResults(sAppName, sText, bProblem);
        if (string.IsNullOrEmpty(sViewFolder)) return true;
        try
        {
            if (Directory.Exists(sViewFolder)) Process.Start("explorer.exe", "\"" + sViewFolder + "\"");
        }
        catch (Exception) { }
        return true;
    }

    // showResults: the Results box that ends every launch. One OK button,
    // focused, so Enter, Space or Escape closes it; the caller then exits.
    // A long report is cut to its first lines in the box, and written whole
    // to a file in the log folder whose path the box gives.
    public static bool showResults(string sAppName, string sText, bool bProblem)
    {
        string sBody = string.IsNullOrEmpty(sText) ? "Done." : sText.TrimEnd();
        string[] aLines = sBody.Replace("\r\n", "\n").Split('\n');
        if (aLines.Length > iResultsLineLimit)
        {
            string sFile = "";
            try
            {
                string sFolder = logFolder(sAppName);
                Directory.CreateDirectory(sFolder);
                sFile = Path.Combine(sFolder, sAppName + "-" + DateTime.Now.ToString("yyyyMMdd-HHmmss") + "-results.txt");
                File.WriteAllText(sFile, sBody.Replace("\r\n", "\n").Replace("\n", "\r\n") + "\r\n", new UTF8Encoding(true));
            }
            catch (Exception) { sFile = ""; }
            StringBuilder sbShort = new StringBuilder();
            for (int i = 0; i < iResultsLineLimit; i++) sbShort.Append(aLines[i]).Append("\r\n");
            int iMore = aLines.Length - iResultsLineLimit;
            sbShort.Append("\r\n").Append(iMore).Append(iMore == 1 ? " more line" : " more lines");
            if (sFile != "") sbShort.Append(" in the full results:\r\n").Append(sFile);
            else sbShort.Append(" in the log.");
            sBody = sbShort.ToString();
        }
        // A hidden topmost owner brings the box to the front, since the app's
        // own dialog has already closed and Windows may not give it the focus.
        using (Form frmOwner = new Form())
        {
            frmOwner.ShowInTaskbar = false;
            frmOwner.TopMost = true;
            frmOwner.StartPosition = FormStartPosition.CenterScreen;
            frmOwner.Size = new Size(1, 1);
            frmOwner.Opacity = 0;
            frmOwner.Show();
            frmOwner.Activate();
            MessageBox.Show(frmOwner, sBody, sAppName + " Results", MessageBoxButtons.OK,
                bProblem ? MessageBoxIcon.Warning : MessageBoxIcon.Information);
        }
        return true;
    }
}

// =====================================================================
// LaunchProgress: the one progress window of every Homer launch app
// (23 October 2026, help\LaunchDialog.md). Between OK and the Results box a
// launch app shows this window, says what it is doing, keeps Windows
// responsive, and lets the person work elsewhere without being talked over.
//
// THE RULES, from HomerScribe's months of use, 2htm's and urlFido's progress
// windows, and Microsoft's progress guidance:
//   * ONE WINDOW, "<App>, <status>". Its title always says where things stand,
//     so Alt+Tab and the reader's Say Title (Insert+T) answer "how far?" at any
//     moment without waiting to be told.
//   * A STATUS BOX that takes the focus: a read-only line holding the latest
//     status, so Insert+Tab reads it again. It is the first control, rather than
//     Cancel, because Microsoft's keyboard guidance says the opening focus must
//     not be on a control with a destructive result.
//   * CANCEL, with no access key: Escape presses it from anywhere in the window.
//     Microsoft asks for a way to cancel any blocking job longer than ten
//     seconds. The app checks `cancelled` between items and stops cleanly.
//   * SPOKEN ONLY WHILE THIS PROGRAM IS IN FRONT. Say speaks through JAWS or NVDA
//     whatever window has the focus, so the window asks first: when the person
//     has gone to another program, the title and status box are still updated
//     but nothing is said. Coming back (Alt+Tab) speaks the latest status once.
//   * NOT A TORRENT. The first three messages and every change of phase are
//     spoken at once, so the start of a run is never silent; after that, a step
//     is spoken at most every `speakGapSeconds` (the kit's paced gaps by default), and the newest
//     waiting message wins. Nothing spoken is longer than 300 characters.
//   * THE MESSAGE PUMP. Setting text is not enough: until the message queue is
//     pumped, Windows has not repainted the window or told anyone its title
//     changed. Every status call pumps (Application.DoEvents), at most ten times
//     a second, and a long silent step should call pump() now and then. The
//     window's only command sets a flag, so pumping cannot re-enter the work.
//   * EVERY STATUS IS LOGGED, with whether it was spoken, so a log shows exactly
//     what the person heard.
// Counts say work DONE: "Budget.pdf, 2 of 5 done, 40%" while the third file
// runs, so 100 percent never shows while the last item is still in progress.
//
// THE PERCENTAGE IS SPOKEN (24 October 2026, the author's ruling, departing from
// Microsoft's guidance as little as possible). Microsoft keeps the percentage out
// of status text because the progress bar beside it already shows it. This window
// has that progress bar, as Microsoft asks; but a screen reader user hears a
// progress bar as a percentage, and "40%" is the quickest way to know how much is
// done and how much remains, which is what planning needs. So the percentage goes
// where a screen reader user meets it: in the spoken status, the title and the
// status box.
//
// TIME LEFT, as Microsoft's Windows 7 progress guidance recommends: once a counted
// job has run 20 seconds and finished something, the status adds an estimate,
// "about 3 min left", in HomerScribe's words for time ("11 min", "1 hour 5 min"),
// and "under a minute left" near the end. It is rounded, never falsely precise.
public class LaunchProgress : IDisposable
{
    private const int iEarlyMessages = 3;
    private const int iPumpGapMs = 100;
    private const int iSpokenLimit = 300;
    private const int iEstimateAfterSeconds = 20;

    [DllImport("user32.dll")]
    private static extern IntPtr GetForegroundWindow();

    [DllImport("user32.dll")]
    private static extern uint GetWindowThreadProcessId(IntPtr hWindow, out uint iProcessId);

    private string appName = "";
    private Button btnCancel;
    private volatile bool bCancelled = false;
    // ITS OWN THREAD (25 October 2026, the author's report: the status line could not be kept in focus; focus left as
    // soon as it was read, leaving activation ambiguous between windows). The window ran on the thread doing the work,
    // pumped only between steps, so during a long step it stopped answering Windows, which treated it as not responding
    // and moved the focus on. It now runs on a thread of its own with its own message loop, so it always answers; every
    // change the work makes to it is passed across with BeginInvoke, and oLock keeps the speech pacing consistent
    // between the two threads.
    private System.Threading.Thread thUi;
    private readonly object oLock = new object();
    private DateTime dtLastPump = DateTime.MinValue;
    private DateTime dtLastSpoken = DateTime.MinValue;
    private DateTime dtCountedSince = DateTime.MinValue;
    private Form frm;
    private ProgressBar pbDone;
    private int iSpokenSoFar = 0;
    private string sLatest = "";
    private string sPending = "";
    private string sPhase = "";
    private TextBox tbStatus;
    private System.Windows.Forms.Timer tmrFlush;

    // logLine: where each status goes in the app's log -- the app's Log.info,
    // or its own logger from Python. Lbc does not write to Log itself, because
    // not every program that compiles Lbc compiles Log.
    public Action<string> logLine;

    // speakGapSeconds: the least time between spoken steps. 0, the default since kit 1.362.0, follows the kit's paced
    // gaps (Timing.progressGapSeconds: 5 seconds for the first half minute, then 10, then 30 past two minutes); a
    // number fixes the gap, for a program that needs one.
    public int speakGapSeconds = 0;
    private readonly Stopwatch swSinceStart = Stopwatch.StartNew();

    // cancelled: true once Cancel or Escape is pressed. Check it between items.
    public bool cancelled { get { return bCancelled; } }

    // latest: the last status shown.
    public string latest { get { return sLatest; } }

    public LaunchProgress(string sAppName, string sFirstStatus) : this(sAppName, sFirstStatus, null)
    {
    }

    public LaunchProgress(string sAppName, string sFirstStatus, Action<string> logTo)
    {
        appName = sAppName ?? "";
        logLine = logTo;
        System.Threading.ManualResetEvent oReady = new System.Threading.ManualResetEvent(false);
        thUi = new System.Threading.Thread(delegate()
        {
            buildWindow();
            frm.Shown += delegate(object o, EventArgs e) { frm.Activate(); tbStatus.Focus(); oReady.Set(); };
            try { Application.Run(frm); } catch (Exception) { }
            oReady.Set();
        });
        thUi.SetApartmentState(System.Threading.ApartmentState.STA);
        thUi.IsBackground = true;
        thUi.Name = appName + " progress";
        thUi.Start();
        oReady.WaitOne(10000);
        status(string.IsNullOrEmpty(sFirstStatus) ? "Starting" : sFirstStatus);
    }

    // buildWindow: the window and its controls, made on the window's own thread.
    private void buildWindow()
    {
        frm = new Form();
        frm.FormBorderStyle = FormBorderStyle.FixedDialog;
        frm.StartPosition = FormStartPosition.CenterScreen;
        frm.MaximizeBox = false;
        frm.MinimizeBox = true;
        frm.ShowInTaskbar = true;
        frm.ClientSize = new Size(520, 120);
        frm.Font = SystemFonts.MessageBoxFont;
        frm.KeyPreview = true;

        Label lblStatus = new Label();
        lblStatus.Text = "&Status:";
        lblStatus.AutoSize = true;
        lblStatus.Location = new Point(12, 16);
        lblStatus.TabIndex = 0;
        frm.Controls.Add(lblStatus);

        tbStatus = new TextBox();
        tbStatus.ReadOnly = true;
        tbStatus.Location = new Point(80, 12);
        tbStatus.Size = new Size(428, 24);
        tbStatus.TabIndex = 1;
        frm.Controls.Add(tbStatus);

        // The progress bar Microsoft asks for. It has no visible text, so it is
        // the one control here given an accessible name. Marquee until a count
        // or fraction is known.
        pbDone = new ProgressBar();
        pbDone.Location = new Point(12, 48);
        pbDone.Size = new Size(496, 18);
        pbDone.Minimum = 0;
        pbDone.Maximum = 100;
        pbDone.Style = ProgressBarStyle.Marquee;
        pbDone.AccessibleName = "Progress";
        pbDone.TabStop = false;
        frm.Controls.Add(pbDone);

        btnCancel = new Button();
        btnCancel.Text = "Cancel";
        btnCancel.Size = new Size(96, 28);
        btnCancel.Location = new Point(412, 80);
        btnCancel.TabIndex = 2;
        btnCancel.UseVisualStyleBackColor = true;
        btnCancel.Click += delegate(object o, EventArgs e) { cancel(); };
        frm.Controls.Add(btnCancel);
        frm.CancelButton = btnCancel;
        // The close box cancels too, rather than leaving the work running unseen.
        frm.FormClosing += delegate(object o, FormClosingEventArgs e)
        {
            if (e.CloseReason == CloseReason.UserClosing && frm != null && !bClosing) { e.Cancel = true; cancel(); }
        };
        // Coming back to the window says where things stand, once.
        frm.Activated += delegate(object o, EventArgs e)
        {
            if (sLatest != "" && iSpokenSoFar > 0) speakNow(sLatest, "on return");
        };

        Say.attach(frm);
        tmrFlush = new System.Windows.Forms.Timer();
        tmrFlush.Interval = 1000;
        tmrFlush.Tick += delegate(object o, EventArgs e) { flushIfDue(); };
        tmrFlush.Start();

        frm.Text = appName;
    }

    // onUi: a change to the window, made on the window's thread.
    private void onUi(MethodInvoker oChange)
    {
        try
        {
            if (frm == null || frm.IsDisposed || !frm.IsHandleCreated) return;
            if (frm.InvokeRequired) frm.BeginInvoke(oChange); else oChange();
        }
        catch (Exception) { }
    }

    private bool bClosing = false;

    // status: a new phase, with no count -- "Starting Edge", "Reading the page".
    // Spoken at once (when in front), since a change of phase is news.
    public bool status(string sText)
    {
        if (string.IsNullOrEmpty(sText)) return false;
        sPhase = sText;
        show(sText);
        speakNow(sText, "phase");
        return true;
    }

    // step: one item of a counted job. iDone counts items already finished.
    // "Budget.pdf, 2 of 5 done, 40%, about 3 min left".
    public bool step(string sItem, int iDone, int iTotal)
    {
        string sText = (string.IsNullOrEmpty(sItem) ? "" : sItem + ", ") + iDone + " of " + iTotal + " done"
            + measured((double)iDone, (double)iTotal);
        return report(sText);
    }

    // fraction: progress measured some other way -- seconds of a recording,
    // bytes of a download. "Film.mp4, 11 min, 23%, about 36 min left" when
    // sWhere is "Film.mp4, 11 min".
    public bool fraction(string sWhere, double nDone, double nTotal)
    {
        string sText = (sWhere ?? "") + measured(nDone, nTotal);
        if (sText.StartsWith(", ")) sText = sText.Substring(2);
        return report(sText);
    }

    private bool report(string sText)
    {
        show(sText);
        if (iSpokenSoFar < iEarlyMessages) { speakNow(sText, "early"); return true; }
        lock (oLock) { sPending = sText; }
        flushIfDue();
        return true;
    }

    // measured: ", 40%" and, when it can be estimated honestly, the time left;
    // also moves the progress bar.
    private string measured(double nDone, double nTotal)
    {
        if (nTotal <= 0) return "";
        if (nDone < 0) nDone = 0;
        if (nDone > nTotal) nDone = nTotal;
        int iPercent = (int)(nDone * 100.0 / nTotal);
        onUi(delegate()
        {
            if (pbDone == null) return;
            if (pbDone.Style != ProgressBarStyle.Continuous) pbDone.Style = ProgressBarStyle.Continuous;
            pbDone.Value = iPercent;
        });
        if (dtCountedSince == DateTime.MinValue) dtCountedSince = DateTime.Now;
        string sText = ", " + iPercent + "%";
        double nSeconds = DateTime.Now.Subtract(dtCountedSince).TotalSeconds;
        if (nDone > 0 && nDone < nTotal && nSeconds >= iEstimateAfterSeconds)
        {
            double nLeft = nSeconds * (nTotal - nDone) / nDone;
            // No "about" (25 October 2026, the author's ruling): every estimate is understood to be rounded, and the
            // word cost two syllables in every update.
            sText += nLeft < 60.0 ? ", under a minute left" : ", " + spokenTime(nLeft) + " left";
        }
        return sText;
    }

    // spokenTime: HomerScribe's words for a length of time -- "11 min",
    // "1 hour", "2 hours 5 min" -- shared so every launch app says time alike.
    // Under a minute gives "".
    public static string spokenTime(double nSeconds)
    {
        if (nSeconds < 60.0) return "";
        if (nSeconds < 3600.0) return ((int)Math.Round(nSeconds / 60.0)).ToString() + " min";
        int iHours = (int)(nSeconds / 3600.0);
        int iMinutes = (int)Math.Round((nSeconds - iHours * 3600.0) / 60.0);
        if (iMinutes >= 60) { iHours = iHours + 1; iMinutes = 0; }
        string sSaid = iHours.ToString() + (iHours == 1 ? " hour" : " hours");
        if (iMinutes > 0) sSaid = sSaid + " " + iMinutes.ToString() + " min";
        return sSaid;
    }

    // pump: let Windows repaint and deliver messages during a long silent step.
    public bool pump()
    {
        if (DateTime.Now.Subtract(dtLastPump).TotalMilliseconds < iPumpGapMs) return false;
        dtLastPump = DateTime.Now;
        try { Application.DoEvents(); } catch (Exception) { }
        return true;
    }

    public bool cancel()
    {
        if (bCancelled) return false;
        bCancelled = true;
        onUi(delegate() { btnCancel.Enabled = false; });
        status("Cancelling after the current item");
        return true;
    }

    public void Dispose()
    {
        bClosing = true;
        // The window closes on its own thread, which then ends its message loop; this waits briefly for it.
        onUi(delegate()
        {
            try { if (tmrFlush != null) { tmrFlush.Stop(); tmrFlush.Dispose(); } } catch (Exception) { }
            try { frm.Close(); } catch (Exception) { }
        });
        try { if (thUi != null) thUi.Join(3000); } catch (Exception) { }
        frm = null;
        try { Application.DoEvents(); } catch (Exception) { }
    }

    // isInFront: is a window of this program the one the person is using?
    public static bool isInFront()
    {
        try
        {
            IntPtr hFront = GetForegroundWindow();
            if (hFront == IntPtr.Zero) return false;
            uint iOwner = 0;
            GetWindowThreadProcessId(hFront, out iOwner);
            return iOwner == (uint)Process.GetCurrentProcess().Id;
        }
        catch (Exception) { return false; }
    }

    private void show(string sText)
    {
        if (sText == sLatest) { pump(); return; }
        sLatest = sText;
        try { if (logLine != null) logLine("Status: " + sText); } catch (Exception) { }
        onUi(delegate()
        {
            tbStatus.Text = sText;
            frm.Text = appName + ", " + sText;
        });
        dtLastPump = DateTime.MinValue;
        pump();
    }

    // flushIfDue runs on either thread -- the work's, at each step, and the window's timer between steps.
    private void flushIfDue()
    {
        string sText;
        lock (oLock)
        {
            if (sPending == "") return;
            int iGap = speakGapSeconds > 0 ? speakGapSeconds : Timing.progressGapSeconds(swSinceStart.Elapsed.TotalSeconds);
            if (DateTime.Now.Subtract(dtLastSpoken).TotalSeconds < iGap) return;
            sText = sPending;
            sPending = "";
        }
        speakNow(sText, "step");
    }

    private void speakNow(string sText, string sWhy)
    {
        string sSaid = sText.Length > iSpokenLimit ? sText.Substring(0, iSpokenLimit) : sText;
        if (!isInFront())
        {
            try { if (logLine != null) logLine("  not spoken (" + sWhy + "): " + appName + " is not the window in front"); } catch (Exception) { }
            return;
        }
        lock (oLock)
        {
            sPending = "";
            dtLastSpoken = DateTime.Now;
            iSpokenSoFar++;
        }
        try { Say.say(sSaid); } catch (Exception) { }
    }
}

// ============================================================================
// Search: THE HOMER SEARCH SYNTAX (31 October 2026). One way to say what you
// are looking for, in every Homer search that is not a regular expression:
//
//   red            red, anywhere, case aside
//   re*d  ch?p     * any run of characters, ? any one character
//   red & blue     both                     (& binds before |, so
//   red | blue     either                    red & blue | green is
//   !draft         not draft                 (red and blue) or green)
//   "a & b"        exactly what is inside the quotes, symbols and all
//
// ONE RULE FOR WHERE A WILDCARD APPLIES. Searching a NAME -- a file name, a line
// of a list, one field -- a term with a wildcard must match the whole name, as
// file patterns always have: *.md is a name ending in .md, chap* one starting
// with chap. Searching TEXT -- a file's contents, a whole record -- every term
// may match anywhere. A term without a wildcard matches anywhere in both. So a
// plain word behaves the same everywhere, and *.md means what a Windows user
// expects it to.
//
// WHY NOT ONE OF THE OLD SYNTAXES. FileDir's folder filter matched whole names
// and took | but not &; the list filter matched anywhere and took both; ? was
// promised in help and worked nowhere but File Find; mixing & and | let any |
// silently win; and a quote or a bracket in a name could break a filter. This
// keeps every pattern that worked before working the same way, except that a
// line mixing & and | now groups as written.
// ============================================================================
public static class Search
{
    // THE HOMER PATTERN (named 26 November 2026, the parallel of a regex pattern): the search syntax every Homer
    // program shares. The syntax in one line, for prompts and help.
    public const string Syntax = "& both, | either, ! not, * any characters, ? one character, \"quotes\" exact, \"words\"~n near";
    // FieldSyntax: what a Homer pattern adds where there are fields, as in a DbDo table (26 November 2026). Each reuses a
    // symbol of DbDo's filter form: % contains, = is.
    public const string FieldSyntax = "% letters anywhere, field: whole word, field% letters, field= exactly";

    // NO WRAPPING (kit 1.470.0, 20 December 2026, Jamal: "The purpose of having separate commands for a forward and
    // reverse search is so that they are meaningful. If no match is found, e.g., with F3 to search for the next match
    // forward, then I should just hear the direct speech message 'No Match'. I want this behavior in all forward and
    // backward searches, including in listboxes such as alternate-menu."). A forward search looks from just after the
    // cursor to the end, a backward one from just before it to the start, and neither goes round; finding nothing
    // leaves the cursor where it was and says NoMatch, the same two words in every Homer program. First-letter
    // navigation in a list is the control's own behavior, not a search command, and keeps going round as Windows does.
    public const string NoMatch = "No match";

    // sayNoMatch: what every Homer forward or backward search says when it finds nothing.
    public static void sayNoMatch() { Say.say(NoMatch); }

    // directionalOrder: the positions a forward or backward search looks at, from iCursor (the current position, or -1
    // for none) in a list of iCount, nearest first and never going round. Forward from -1 starts at the top; backward
    // from -1 starts at the bottom.
    public static List<int> directionalOrder(int iCursor, int iCount, bool bForward) {
        List<int> li = new List<int>();
        if (iCount <= 0) return li;
        if (bForward) { for (int i = Math.Max(iCursor + 1, 0); i < iCount; i++) li.Add(i); }
        else { int iFrom = iCursor < 0 ? iCount - 1 : Math.Min(iCursor - 1, iCount - 1); for (int i = iFrom; i >= 0; i--) li.Add(i); }
        return li;
    }

    // A term: its text, with * and ? outside quotes held as the two marker
    // characters below so a quoted * stays a star.
    public class Term
    {
        public string sText = "";
        public bool bNot = false;
        public bool bWild = false;
        // THE HOMER PATTERN'S FIELD AND NEAR PARTS (1.294.0, 26 November 2026, Jamal: broaden the syntax with simple,
        // intuitive extensions, reusing the filter form's symbols). Each is set only as the parse finds it:
        //   sField, cFieldOp   title:word (':' the whole word), title%conv ('%' letters anywhere in the field),
        //                      title=Letters to the Editor ('=' exactly); recognized only when the caller names its
        //                      fields and the word before the symbol is one, so 50% or x=y stays text;
        //   bLetters           %brail: letters anywhere in any field, even inside words -- what a term already means
        //                      in Keywords, and what makes a full-text search check letters rather than whole words;
        //                      recognized, like the fields, only where there are fields;
        //   iNear              "guide uber"~10: the words within that many words of each other, Lucene's spelling of
        //                      FTS5's NEAR; a quoted term followed by ~ and a number.
        public string sField = "";
        public char cFieldOp = '\0';
        public bool bLetters = false;
        public int iNear = 0;
    }

    private const char cAny = '\u0001';
    private const char cOne = '\u0002';
    private static Dictionary<string, Regex> dRegexCache = new Dictionary<string, Regex>();

    // parse: the pattern as alternatives (|), each a list of terms that must all
    // match (&). An empty pattern gives no alternatives.
    public static List<List<Term>> parse(string sPattern)
    {
        return parse(sPattern, null);
    }

    // literal (kit 1.363.0, 3 December 2026): a value to search for as itself, as a pattern. A value with a symbol of the
    // syntax -- & | ! * ? : % = ~ -- is put in quotes, so "AT&T" is found as
    // AT&T rather than AT and T; a value holding a quote of its own cannot be quoted, so its symbols are left to be
    // read as written. Only the first line of a value is used, at most 200 characters, since a pattern is one line.
    // DbDo uses it when Jump or Keywords has no text yet and the current cell's value is searched instead.
    public static string literal(string sValue)
    {
        string sLine = (sValue ?? "").Replace("\r\n", "\n").Split('\n')[0];
        if (sLine.Length > 200) sLine = sLine.Substring(0, 200);
        sLine = sLine.Trim();
        if (sLine.Length == 0 || sLine.IndexOf('"') >= 0) return sLine;
        return sLine.IndexOfAny("&|!*?:%=~".ToCharArray()) >= 0 ? "\"" + sLine + "\"" : sLine;
    }

    // parse with fields: lsFields names the fields a caller can search, so field: field% and field= and a leading %
    // are read as the Homer pattern's field parts; null, as for a file name or a document, reads them as text.
    public static List<List<Term>> parse(string sPattern, ICollection<string> lsFields)
    {
        List<List<Term>> llAlternatives = new List<List<Term>>();
        List<Term> lTerms = new List<Term>();
        StringBuilder sb = new StringBuilder();
        bool bInQuotes = false, bNot = false, bStarted = false, bWild = false, bQuoted = false, bLetters = false;
        string sField = "";
        char cFieldOp = '\0';
        int iNear = 0;
        string s = sPattern ?? "";
        for (int i = 0; i <= s.Length; i++)
        {
            char c = (i < s.Length) ? s[i] : '\0';
            bool bEnd = (i == s.Length);
            if (!bEnd && bInQuotes)
            {
                if (c == '"') bInQuotes = false; else sb.Append(c);
                continue;
            }
            if (!bEnd && c == '"') { bInQuotes = true; bStarted = true; bQuoted = true; continue; }
            // "words"~n: near, after a quoted term.
            if (!bEnd && c == '~' && bQuoted && i + 1 < s.Length && char.IsDigit(s[i + 1]))
            {
                int iTo = i + 1;
                while (iTo < s.Length && char.IsDigit(s[iTo])) iTo++;
                int.TryParse(s.Substring(i + 1, iTo - i - 1), out iNear);
                i = iTo - 1;
                continue;
            }
            // field: field% field= and a leading %, where the caller has fields.
            if (!bEnd && lsFields != null && sField.Length == 0 && !bQuoted && (c == ':' || c == '%' || c == '='))
            {
                string sHead = sb.ToString().Trim(' ', '\t');
                string sMatched = null;
                if (sHead.Length > 0 && !bWild)
                    foreach (string sCandidate in lsFields) if (string.Equals(sCandidate, sHead, StringComparison.OrdinalIgnoreCase)) { sMatched = sCandidate; break; }
                if (sMatched != null) { sField = sMatched; cFieldOp = c; sb.Length = 0; bStarted = false; continue; }
                if (c == '%' && sHead.Length == 0 && !bLetters) { bLetters = true; continue; }
            }
            if (bEnd || c == '&' || c == '|')
            {
                string sTerm = sb.ToString();
                // Spaces at the edges of an unquoted term are only spacing; inside
                // quotes they were appended as they are and survive the trim
                // because a quoted term is never empty-checked by its edges alone.
                string sTrim = sTerm.Trim(' ', '\t');
                if (bStarted && sTerm.Length > 0 && sTrim.Length == 0) sTrim = sTerm;
                if (sTrim.Length > 0)
                {
                    Term t = new Term();
                    t.sText = sTrim; t.bNot = bNot; t.bWild = bWild;
                    t.sField = sField; t.cFieldOp = cFieldOp; t.bLetters = bLetters; t.iNear = iNear;
                    lTerms.Add(t);
                }
                sb.Length = 0; bNot = false; bStarted = false; bWild = false; bQuoted = false; bLetters = false; sField = ""; cFieldOp = '\0'; iNear = 0;
                if (bEnd || c == '|')
                {
                    if (lTerms.Count > 0) llAlternatives.Add(lTerms);
                    lTerms = new List<Term>();
                }
                continue;
            }
            if (c == '!' && !bStarted && sb.ToString().Trim().Length == 0) { bNot = true; sb.Length = 0; continue; }
            if (c == '*') { sb.Append(cAny); bWild = true; bStarted = true; continue; }
            if (c == '?') { sb.Append(cOne); bWild = true; bStarted = true; continue; }
            if (c != ' ' && c != '\t') bStarted = true;
            sb.Append(c);
        }
        return llAlternatives;
    }

    // isMatch: whether a target matches a pattern. bName: the target is a name
    // (a wildcard term must match all of it); otherwise it is text. Case aside
    // unless bCaseSensitive. An empty pattern matches everything.
    public static bool isMatch(string sTarget, string sPattern, bool bName)
    {
        return isMatch(sTarget, sPattern, bName, false);
    }

    public static bool isMatch(string sTarget, string sPattern, bool bName, bool bCaseSensitive)
    {
        List<List<Term>> llAlternatives = parse(sPattern);
        if (llAlternatives.Count == 0) return true;
        return isMatch(sTarget, llAlternatives, bName, bCaseSensitive);
    }

    // isMatch with a pattern already parsed, for a search over many targets.
    public static bool isMatch(string sTarget, List<List<Term>> llAlternatives, bool bName, bool bCaseSensitive)
    {
        if (llAlternatives == null || llAlternatives.Count == 0) return true;
        if (sTarget == null) sTarget = "";
        foreach (List<Term> lTerms in llAlternatives)
        {
            bool bAll = true;
            foreach (Term t in lTerms)
            {
                bool bHit = termMatchAs(sTarget, t, bName, bCaseSensitive);
                if (t.bNot) bHit = !bHit;
                if (!bHit) { bAll = false; break; }
            }
            if (bAll) return true;
        }
        return false;
    }

    // isMatchRecord: a record's fields against a pattern parsed with those fields (26 November 2026). A term with a
    // field is tested on that field alone, by its symbol; a term without one on the whole record as one text, each
    // field on its own line, as Keywords has always read it.
    public static bool isMatchRecord(IDictionary<string, string> dValues, List<List<Term>> llAlternatives, bool bCaseSensitive)
    {
        if (llAlternatives == null || llAlternatives.Count == 0) return true;
        StringBuilder sbAll = new StringBuilder();
        Dictionary<string, string> dByName = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        foreach (KeyValuePair<string, string> kv in dValues) { sbAll.Append(kv.Value ?? "").Append('\n'); dByName[kv.Key] = kv.Value ?? ""; }
        string sAll = sbAll.ToString();
        foreach (List<Term> lTerms in llAlternatives)
        {
            bool bAll = true;
            foreach (Term t in lTerms)
            {
                string sValue;
                bool bHit = t.sField.Length > 0
                    ? termMatchAs(dByName.TryGetValue(t.sField, out sValue) ? sValue : "", t, false, bCaseSensitive)
                    : termMatchAs(sAll, t, false, bCaseSensitive);
                if (t.bNot) bHit = !bHit;
                if (!bHit) { bAll = false; break; }
            }
            if (bAll) return true;
        }
        return false;
    }

    // termMatchAs: one term by its own kind, before any ! is applied: near, a whole word (field:), exactly (field=),
    // or else as termMatch has always matched -- letters anywhere in a text, the whole of a name for a wildcard.
    public static bool termMatchAs(string sTarget, Term t, bool bName, bool bCaseSensitive)
    {
        if (t.iNear > 0) return nearMatch(sTarget, t, bCaseSensitive);
        if (t.cFieldOp == ':') return wordMatch(sTarget, t, bCaseSensitive);
        if (t.cFieldOp == '=')
            return t.bWild ? termMatch(sTarget, t, true, bCaseSensitive)
                           : string.Equals((sTarget ?? "").Trim(), t.sText, bCaseSensitive ? StringComparison.Ordinal : StringComparison.OrdinalIgnoreCase);
        if (t.cFieldOp == '%' || t.bLetters) return termMatch(sTarget, t, false, bCaseSensitive);
        return termMatch(sTarget, t, bName, bCaseSensitive);
    }

    // wordMatch: the term as whole words, so art finds art and not start; a star stays inside the word (conv* finds
    // convention), a question mark one letter.
    public static bool wordMatch(string sTarget, Term t, bool bCaseSensitive)
    {
        string sKey = "W" + (bCaseSensitive ? "C" : "I") + t.sText;
        Regex rx;
        if (!dRegexCache.TryGetValue(sKey, out rx))
        {
            StringBuilder sb = new StringBuilder(@"(?<!\w)");
            foreach (char c in t.sText)
            {
                if (c == cAny) sb.Append(@"\w*");
                else if (c == cOne) sb.Append(@"\w");
                else sb.Append(Regex.Escape(c.ToString()));
            }
            sb.Append(@"(?!\w)");
            RegexOptions opts = RegexOptions.CultureInvariant;
            if (!bCaseSensitive) opts |= RegexOptions.IgnoreCase;
            rx = new Regex(sb.ToString(), opts);
            if (dRegexCache.Count > 500) dRegexCache.Clear();
            dRegexCache[sKey] = rx;
        }
        return rx.IsMatch(sTarget ?? "");
    }

    // nearMatch: "a b c"~n -- every word of the term within the text, at most n other words between the first and
    // the last, as FTS5's NEAR counts; a star at a word's end takes any word starting so.
    public static bool nearMatch(string sTarget, Term t, bool bCaseSensitive)
    {
        string[] asWanted = t.sText.Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
        if (asWanted.Length == 0) return false;
        StringComparison cmp = bCaseSensitive ? StringComparison.Ordinal : StringComparison.OrdinalIgnoreCase;
        List<int[]> lHits = new List<int[]>();   // {position, which wanted word}
        int iPos = 0;
        foreach (Match m in Regex.Matches(sTarget ?? "", @"\w+"))
        {
            for (int k = 0; k < asWanted.Length; k++)
            {
                string sWord = asWanted[k];
                bool bPrefix = sWord.Length > 0 && sWord[sWord.Length - 1] == cAny;
                string sStem = sWord.TrimEnd(cAny);
                if (bPrefix ? m.Value.StartsWith(sStem, cmp) : string.Equals(m.Value, sStem, cmp)) lHits.Add(new int[] { iPos, k });
            }
            iPos++;
        }
        // The narrowest stretch holding every wanted word.
        int[] aCounts = new int[asWanted.Length];
        int iHave = 0, iLeft = 0;
        for (int iRight = 0; iRight < lHits.Count; iRight++)
        {
            if (aCounts[lHits[iRight][1]]++ == 0) iHave++;
            while (iHave == asWanted.Length)
            {
                if (lHits[iRight][0] - lHits[iLeft][0] - (asWanted.Length - 1) <= t.iNear) return true;
                if (--aCounts[lHits[iLeft][1]] == 0) iHave--;
                iLeft++;
            }
        }
        return false;
    }

    // ftsTerm: one term as SQLite FTS5 writes it, or "" when the full-text index cannot say it -- letters inside words
    // (% and field%), exactly (field=), a wildcard before a word's end, or a field the index does not hold -- so the
    // caller tests that term on its fields instead (26 November 2026). lsIndexColumns: the index's columns.
    public static string ftsTerm(Term t, ICollection<string> lsIndexColumns)
    {
        if (t.bLetters || t.cFieldOp == '%' || t.cFieldOp == '=') return "";
        string sColumn = "";
        if (t.cFieldOp == ':')
        {
            if (lsIndexColumns == null) return "";
            foreach (string sCandidate in lsIndexColumns) if (string.Equals(sCandidate, t.sField, StringComparison.OrdinalIgnoreCase)) sColumn = sCandidate;
            if (sColumn.Length == 0) return "";
        }
        string sText = t.sText;
        string sQuery;
        if (t.iNear > 0)
        {
            List<string> lsWords = new List<string>();
            foreach (string sWord in sText.Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries))
            {
                string sStem = sWord.TrimEnd(cAny);
                if (sStem.IndexOf(cAny) >= 0 || sStem.IndexOf(cOne) >= 0 || sStem.Length == 0) return "";
                lsWords.Add("\"" + sStem.Replace("\"", "\"\"") + "\"" + (sStem.Length < sWord.Length ? "*" : ""));
            }
            sQuery = "NEAR(" + string.Join(" ", lsWords.ToArray()) + ", " + t.iNear + ")";
        }
        else
        {
            bool bPrefix = false;
            while (sText.Length > 0 && sText[sText.Length - 1] == cAny) { sText = sText.Substring(0, sText.Length - 1); bPrefix = true; }
            if (sText.IndexOf(cAny) >= 0 || sText.IndexOf(cOne) >= 0) return "";
            sText = sText.Trim();
            if (sText.Length == 0) return "";
            sQuery = "\"" + sText.Replace("\"", "\"\"") + "\"" + (bPrefix ? "*" : "");
        }
        return sColumn.Length > 0 ? sColumn + " : " + sQuery : sQuery;
    }

    // termMatch: one term, before any ! is applied.
    public static bool termMatch(string sTarget, Term t, bool bName, bool bCaseSensitive)
    {
        if (!t.bWild)
            return sTarget.IndexOf(t.sText, bCaseSensitive ? StringComparison.Ordinal : StringComparison.OrdinalIgnoreCase) >= 0;
        string sKey = (bName ? "N" : "T") + (bCaseSensitive ? "C" : "I") + t.sText;
        Regex rx;
        if (!dRegexCache.TryGetValue(sKey, out rx))
        {
            StringBuilder sb = new StringBuilder();
            foreach (char c in t.sText)
            {
                if (c == cAny) sb.Append(".*?");
                else if (c == cOne) sb.Append(".");
                else sb.Append(Regex.Escape(c.ToString()));
            }
            string sRx = bName ? "^" + sb.ToString() + "$" : sb.ToString();
            RegexOptions opts = RegexOptions.Singleline | RegexOptions.CultureInvariant;
            if (!bCaseSensitive) opts |= RegexOptions.IgnoreCase;
            rx = new Regex(sRx, opts);
            if (dRegexCache.Count > 500) dRegexCache.Clear();
            dRegexCache[sKey] = rx;
        }
        return rx.IsMatch(sTarget);
    }

    // likePattern: one term as a SQL LIKE pattern with \ as its escape, for an
    // app that searches a database: % and _ in the term are characters, * and ?
    // become % and _, and only a wildcard term searched as a name is anchored.
    public static string likePattern(Term t, bool bName)
    {
        StringBuilder sb = new StringBuilder();
        foreach (char c in t.sText)
        {
            if (c == cAny) sb.Append('%');
            else if (c == cOne) sb.Append('_');
            else if (c == '\\' || c == '%' || c == '_') sb.Append('\\').Append(c);
            else sb.Append(c);
        }
        return (bName && t.bWild) ? sb.ToString() : "%" + sb.ToString() + "%";
    }

    // FULL-TEXT SEARCH IN THE HOMER SYNTAX (1.293.2, 26 November 2026, Jamal: "translate the existing keyword syntax of
    // & * | into the appropriate FTS syntax, so the user only has to use more syntax if they want other functionality,
    // but they still benefit from FTS"). A database with an SQLite FTS5 index, such as DbDo's BrailleForum, is searched
    // with the pattern a person already types for Keywords:
    //     guide dog            the words together, as typed: the FTS5 phrase "guide dog"
    //     guide dog & uber     both: "guide dog" AND "uber"
    //     uber | lyft          either: "uber" OR "lyft"
    //     braille & !display   leaving out: "braille" NOT "display"
    //     advoca*              any word that starts so: "advoca"*
    // & before | groups as written, as in every Homer search. What FTS5 cannot say is refused with the reason, for the
    // caller to search the Homer way instead: a star or ? inside or before a word (FTS5 matches word starts only), and
    // a search of nothing but ! terms. A pattern already written in FTS5's own language -- AND, OR, NOT or NEAR in
    // capitals, a parenthesis, a column: or a ^ -- is left as it is (isFullTextSyntax), so the extra powers stay one
    // step away. Matching is by whole words, not letters inside them: the difference full-text search makes.

    // isFullTextSyntax: whether a pattern is written in FTS5's own language rather than the Homer syntax.
    public static bool isFullTextSyntax(string sPattern)
    {
        string s = sPattern ?? "";
        // A colon is no longer FTS5's alone (26 November 2026): title: is a Homer pattern's field. A parenthesis, a ^ or an
        // operator in capitals still means the index's own language.
        if (s.IndexOfAny(new char[] { '(', ')', '^' }) >= 0) return true;
        return Regex.IsMatch(s, @"(^|[\s""])(AND|OR|NOT|NEAR)($|[\s""(])");
    }

    // toFullText: a Homer pattern as an FTS5 query, or "" with sProblem saying why it cannot be one.
    public static string toFullText(string sPattern, out string sProblem)
    {
        sProblem = "";
        List<List<Term>> llAlternatives = parse(sPattern);
        if (llAlternatives.Count == 0) { sProblem = "there is nothing to search for"; return ""; }
        List<string> lsAlternatives = new List<string>();
        foreach (List<Term> lTerms in llAlternatives)
        {
            List<string> lsWith = new List<string>(), lsWithout = new List<string>();
            foreach (Term t in lTerms)
            {
                string sText = t.sText;
                bool bPrefix = false;
                while (sText.Length > 0 && sText[sText.Length - 1] == cAny) { sText = sText.Substring(0, sText.Length - 1); bPrefix = true; }
                if (sText.IndexOf(cAny) >= 0 || sText.IndexOf(cOne) >= 0)
                { sProblem = plainText(t) + " has a star or question mark inside or before a word, and full-text search matches only the starts of words"; return ""; }
                sText = sText.Trim();
                if (sText.Length == 0) { sProblem = plainText(t) + " has no letters to search for"; return ""; }
                string sFts = "\"" + sText.Replace("\"", "\"\"") + "\"" + (bPrefix ? "*" : "");
                if (t.bNot) lsWithout.Add(sFts); else lsWith.Add(sFts);
            }
            if (lsWith.Count == 0) { sProblem = "a search made only of ! terms says what to leave out but not what to find"; return ""; }
            string sAlternative = string.Join(" AND ", lsWith.ToArray());
            foreach (string sOut in lsWithout) sAlternative += " NOT " + sOut;
            lsAlternatives.Add(llAlternatives.Count > 1 ? "(" + sAlternative + ")" : sAlternative);
        }
        return string.Join(" OR ", lsAlternatives.ToArray());
    }

    // likeBody: a term as the inside of a SQL LIKE pattern, with \ as its escape and no % added at either end, for a
    // caller that places it itself, as DbDo does between spaces for a whole word (field:).
    public static string likeBody(Term t)
    {
        StringBuilder sb = new StringBuilder();
        foreach (char c in t.sText)
        {
            if (c == cAny) sb.Append('%');
            else if (c == cOne) sb.Append('_');
            else if (c == '\\' || c == '%' || c == '_') sb.Append('\\').Append(c);
            else sb.Append(c);
        }
        return sb.ToString();
    }

    // plainText: a term as the person typed it, for messages and logs.
    public static string plainText(Term t)
    {
        string sText = t.sText.Replace(cAny, '*').Replace(cOne, '?');
        if (t.iNear > 0) sText = "\"" + sText + "\"~" + t.iNear;
        return (t.bNot ? "!" : "") + (t.sField.Length > 0 ? t.sField + t.cFieldOp : (t.bLetters ? "%" : "")) + sText;
    }
}

// LbcMessage: MessageBox.Show's own arguments and answers, shown as an Lbc dialog (5 November 2026), so a message
// answers Control+Slash, Shift+F1, Control+Enter and Escape like every other Homer dialog. A short message is a line
// of text, said as the dialog opens; a long one, or one of several lines, is a read-only box the screen reader reads
// when it takes focus. Should the dialog fail, Windows's own message box shows it, so no message is ever lost.
public static class LbcMessage
{
    // Without an owner, as MessageBox.Show allows (5 November 2026): DbDo's startup notice of recovered copies has none.
    public static DialogResult show(string sText) { return show((IWin32Window) null, sText, "", MessageBoxButtons.OK, MessageBoxIcon.None, MessageBoxDefaultButton.Button1); }
    public static DialogResult show(string sText, string sTitle) { return show((IWin32Window) null, sText, sTitle, MessageBoxButtons.OK, MessageBoxIcon.None, MessageBoxDefaultButton.Button1); }
    public static DialogResult show(string sText, string sTitle, MessageBoxButtons buttons) { return show((IWin32Window) null, sText, sTitle, buttons, MessageBoxIcon.None, MessageBoxDefaultButton.Button1); }
    public static DialogResult show(string sText, string sTitle, MessageBoxButtons buttons, MessageBoxIcon icon) { return show((IWin32Window) null, sText, sTitle, buttons, icon, MessageBoxDefaultButton.Button1); }
    public static DialogResult show(string sText, string sTitle, MessageBoxButtons buttons, MessageBoxIcon icon, MessageBoxDefaultButton defaultButton) { return show((IWin32Window) null, sText, sTitle, buttons, icon, defaultButton); }

    public static DialogResult show(IWin32Window owner, string sText) { return show(owner, sText, "", MessageBoxButtons.OK, MessageBoxIcon.None, MessageBoxDefaultButton.Button1); }
    public static DialogResult show(IWin32Window owner, string sText, string sTitle) { return show(owner, sText, sTitle, MessageBoxButtons.OK, MessageBoxIcon.None, MessageBoxDefaultButton.Button1); }
    public static DialogResult show(IWin32Window owner, string sText, string sTitle, MessageBoxButtons buttons) { return show(owner, sText, sTitle, buttons, MessageBoxIcon.None, MessageBoxDefaultButton.Button1); }
    public static DialogResult show(IWin32Window owner, string sText, string sTitle, MessageBoxButtons buttons, MessageBoxIcon icon) { return show(owner, sText, sTitle, buttons, icon, MessageBoxDefaultButton.Button1); }

    // showOnTop: a message in front of every other window, for a program with no window of its own in front -- a
    // launch app waiting while the person signs in to a site in Microsoft Edge, or reporting from behind Edge
    // (kit 1.258.0, 18 November 2026). bookFido, urlCheck, urlFido and HomerScribe each built a hidden, topmost
    // owner for a Windows message box, which answered neither Shift+F1 nor Control+Slash; now they share this one,
    // an Lbc dialog like every other. The owner is taken to the front first, so the dialog it owns opens in front
    // and the screen reader reads it.
    public static DialogResult showOnTop(string sText, string sTitle, MessageBoxButtons buttons, MessageBoxIcon icon)
    {
        if (System.Threading.Thread.CurrentThread.GetApartmentState() != System.Threading.ApartmentState.STA)
        {
            DialogResult oAnswer = DialogResult.None;
            System.Threading.Thread oThread = new System.Threading.Thread(delegate() { oAnswer = showOnTop(sText, sTitle, buttons, icon); });
            oThread.SetApartmentState(System.Threading.ApartmentState.STA);
            oThread.IsBackground = true;
            oThread.Start();
            oThread.Join();
            return oAnswer;
        }
        Form frmOwner = null;
        try
        {
            frmOwner = new Form();
            frmOwner.TopMost = true;
            frmOwner.ShowInTaskbar = false;
            frmOwner.FormBorderStyle = FormBorderStyle.None;
            frmOwner.StartPosition = FormStartPosition.CenterScreen;
            frmOwner.Size = new Size(1, 1);
            frmOwner.Opacity = 0;
            frmOwner.Show();
            try { Util.forceWindow(frmOwner.Handle); } catch (Exception) { }
            return show(frmOwner, sText, sTitle, buttons, icon, MessageBoxDefaultButton.Button1);
        }
        finally
        {
            if (frmOwner != null) try { frmOwner.Close(); frmOwner.Dispose(); } catch (Exception) { }
        }
    }

    // native: THE STANDARD WINDOWS MESSAGE BOX (6 November 2026, at Jamal's request). Its Yes and No answer Y and N, with or
    // without Alt, by Windows itself, with no Homer key routing in the way: FileDir's "Create it?" still lost Alt+Y to
    // the app's Yield Files after kit 1.154.0. Owned by the window in front, so a screen reader reads it as part of the app.
    public static DialogResult native(IWin32Window owner, string sText, string sTitle, MessageBoxButtons buttons, MessageBoxIcon icon, MessageBoxDefaultButton defaultButton)
    {
        if (owner == null && Form.ActiveForm != null) owner = Form.ActiveForm;
        return owner == null ? MessageBox.Show(sText ?? "", sTitle ?? "", buttons, icon, defaultButton)
                             : MessageBox.Show(owner, sText ?? "", sTitle ?? "", buttons, icon, defaultButton);
    }

    public static DialogResult show(IWin32Window owner, string sText, string sTitle, MessageBoxButtons buttons, MessageBoxIcon icon, MessageBoxDefaultButton defaultButton)
    {
        // ON A THREAD OF ITS OWN WHEN NEED BE (kit 1.258.0, 18 November 2026). A dialog needs a single-threaded
        // apartment; bookFido's messages come after an await, on a pool thread, and the kit's conversion alert can
        // come from a worker. There the dialog runs on a new STA thread of its own, without an owner, since a window
        // cannot own one on another thread; the caller waits for the answer as before.
        if (System.Threading.Thread.CurrentThread.GetApartmentState() != System.Threading.ApartmentState.STA)
        {
            DialogResult oAnswer = DialogResult.None;
            System.Threading.Thread oThread = new System.Threading.Thread(delegate() { oAnswer = show(null, sText, sTitle, buttons, icon, defaultButton); });
            oThread.SetApartmentState(System.Threading.ApartmentState.STA);
            oThread.IsBackground = true;
            oThread.Start();
            oThread.Join();
            return oAnswer;
        }
        string[] aLabels;
        DialogResult[] aResults;
        switch (buttons)
        {
            case MessageBoxButtons.OKCancel: aLabels = new string[] { "OK", "Cancel" }; aResults = new DialogResult[] { DialogResult.OK, DialogResult.Cancel }; break;
            case MessageBoxButtons.YesNo: aLabels = new string[] { "&Yes", "&No" }; aResults = new DialogResult[] { DialogResult.Yes, DialogResult.No }; break;
            case MessageBoxButtons.YesNoCancel: aLabels = new string[] { "&Yes", "&No", "Cancel" }; aResults = new DialogResult[] { DialogResult.Yes, DialogResult.No, DialogResult.Cancel }; break;
            case MessageBoxButtons.RetryCancel: aLabels = new string[] { "&Retry", "Cancel" }; aResults = new DialogResult[] { DialogResult.Retry, DialogResult.Cancel }; break;
            case MessageBoxButtons.AbortRetryIgnore: aLabels = new string[] { "&Abort", "&Retry", "&Ignore" }; aResults = new DialogResult[] { DialogResult.Abort, DialogResult.Retry, DialogResult.Ignore }; break;
            default: aLabels = new string[] { "OK" }; aResults = new DialogResult[] { DialogResult.OK }; break;
        }
        int iDefault = defaultButton == MessageBoxDefaultButton.Button3 ? 2 : defaultButton == MessageBoxDefaultButton.Button2 ? 1 : 0;
        if (iDefault >= aLabels.Length) iDefault = 0;
        string sBody = sText ?? "";
        try
        {
            string sKind = (icon == MessageBoxIcon.Error) ? "Error. " : (icon == MessageBoxIcon.Warning) ? "Warning. " : "";
            using (LbcDialog dlg = new LbcDialog(string.IsNullOrEmpty(sTitle) ? "Message" : sTitle, owner))
            {
                bool bLong = sBody.Length > 160 || sBody.IndexOf('\n') >= 0;
                if (bLong)
                {
                    // "Message text", two words (30 November 2026): DbDo's log flagged the one-word "Message" under the two-word
                    // control-name guideline when a library install reported its result.
                    TextBox tb = dlg.addMemoBox("&Message text:", (sKind + sBody).Replace("\r\n", "\n").Replace("\n", "\r\n"), null);
                    tb.ReadOnly = true;
                }
                else
                {
                    dlg.addLabel(sKind + sBody);
                    dlg.form.Shown += delegate(object o, EventArgs e) { Say.say(sKind + sBody); };
                }
                string sChosen = (dlg.runWithButtons(aLabels, false, aLabels[iDefault].Replace("&", "")) ?? "").Replace("&", "");
                for (int i = 0; i < aLabels.Length; i++)
                    if (string.Equals(aLabels[i].Replace("&", ""), sChosen, StringComparison.OrdinalIgnoreCase)) return aResults[i];
                // Escape: Cancel where there is one, else No, else the one button there is.
                foreach (DialogResult r in aResults) if (r == DialogResult.Cancel) return r;
                foreach (DialogResult r in aResults) if (r == DialogResult.No) return r;
                return aResults[0];
            }
        }
        catch (Exception)
        {
            return MessageBox.Show(owner, sBody, sTitle ?? "", buttons, icon, defaultButton);
        }
    }
}

// LbcAsk: the standard dialogs every Homer app can ask with (kit 1.186.0, 10 November 2026). They began as FileDir's
// Dialogs.cs class Lbc, a layer over LbcDialog; they live here so EdSharp, DbDo and new apps ask the same way, and
// FileDir's copy is gone. Methods are in Camel Type. An app fills the hooks at startup: oMainForm, its main window,
// which owns the dialogs; fSay, its speech; fReadSetting and fWriteSetting, where input history is kept; and
// fRecentFolders, its recent folders. Left empty, each hook has a plain default: the kit's Say, no kept history,
// no recent folders.
// ------- LbcRun: Run at Cursor, the selection or the chunk at the cursor -------
//
// SHIFT+F5 IN EVERY LBC TEXT BOX (kit 1.412.0, 7 December 2026), from EdSharp's Run at Cursor, which now calls it too.
// A chunk is the run of characters at the cursor between white space, as EdSharp has long defined it. The text is
// tidied -- line breaks dropped, angle brackets and a closing period trimmed, "www." made a web address and a bare email
// address a mailto: link -- then shown in a box to confirm or change, and started as Windows starts what is opened:
// a web address in the browser, an email address in the mail program, a file in its program, a folder in its window.
public static class LbcRun {
    // chunkAt: the run of non-white-space characters that holds the cursor, or ends just before it.
    public static string chunkAt(string sText, int iIndex) {
        if (string.IsNullOrEmpty(sText)) return "";
        if (iIndex < 0) iIndex = 0;
        if (iIndex > sText.Length) iIndex = sText.Length;
        if (iIndex == sText.Length || char.IsWhiteSpace(sText[iIndex])) {
            if (iIndex > 0 && !char.IsWhiteSpace(sText[iIndex - 1])) iIndex--;
            else return "";
        }
        int iStart = iIndex, iEnd = iIndex;
        while (iStart > 0 && !char.IsWhiteSpace(sText[iStart - 1])) iStart--;
        while (iEnd < sText.Length && !char.IsWhiteSpace(sText[iEnd])) iEnd++;
        return sText.Substring(iStart, iEnd - iStart);
    }

    // target: the text tidied into what Windows can start.
    public static string target(string sText) {
        string s = Regex.Replace(sText ?? "", "(\r|\n)", "");
        s = Regex.Replace(s, "^(<| )+", "");
        s = Regex.Replace(s, "(>| |\\.)+$", "");
        s = s.Trim();
        if (s.Contains("://")) return s;
        if (s.StartsWith("www.", StringComparison.OrdinalIgnoreCase)) return "http://" + s;
        if (s.Contains("@") && !s.StartsWith("mailto", StringComparison.OrdinalIgnoreCase)) return "mailto:" + s;
        return s;
    }

    // atCursor: Run at Cursor for a text box's selection, else its chunk at the cursor. True when something was started.
    public static bool atCursor(string sSelected, string sText, int iIndex) {
        bool bSelected = !string.IsNullOrEmpty(sSelected);
        string sTitle = bSelected ? "Run Selected at Cursor" : "Run Chunk at Cursor";
        string sRun = target(bSelected ? sSelected : chunkAt(sText, iIndex));
        string sResult = (LbcAsk.input(sTitle, "Path", sRun) ?? "").Trim();
        if (sResult.Length == 0) return false;
        try {
            Process.Start(sResult);
            try { Log.info("Run at Cursor: " + sResult); } catch { }
            return true;
        }
        catch (Exception ex) {
            try { Log.warn("Run at Cursor: " + sResult + ": " + ex.Message); } catch { }
            LbcAsk.message("Run at Cursor", "Could not run " + sResult + ": " + ex.Message);
            return false;
        }
    }
}

public static class LbcAsk {
// pickDateTime (kit 1.414.0, 7 December 2026, Jamal's design): a dialog of list boxes -- Year, Month and Day for a
// date, Hour, Minute and Second for a time, all six for both -- that composes a value in SQLite's own text forms:
// yyyy-MM-dd, HH:mm:ss, or yyyy-MM-dd HH:mm:ss. Years run newest first, the other parts in ascending order. Each list
// opens on the part of sCurrent, else of now; Day holds only the days of the month chosen, and keeps its place when
// Year or Month changes. Month and Minute share the letter M, so Month, met first, keeps Alt+M and Minute has no
// access key when both are there, by the suite's rule that the first to claim a letter keeps it; in a time alone,
// Minute takes Alt+M. OK, or Control+Enter from any list, returns the value; Cancel or Escape returns null.
public static string pickDateTime(string sTitle, bool bDate, bool bTime, string sCurrent) {
    return pickDateTime(sTitle, bDate ? 3 : 0, bTime, sCurrent);
}

// pickDateTime with iDateParts (kit 1.414.0, 7 December 2026): 3 asks for a whole date, 2 for a year and month, 1 for
// a year alone, and 0 for no date -- for a catalog date such as 1952 or 1952-06, or a year field such as born or year.
public static string pickDateTime(string sTitle, int iDateParts, bool bTime, string sCurrent) {
    const int iFirstYear = 1900;
    const int iYearsAhead = 10;
    iDateParts = Math.Max(0, Math.Min(3, iDateParts));
    bool bDate = iDateParts > 0;
    if (!bDate && !bTime) return null;
    DateTime dtNow = DateTime.Now;
    int iYear = dtNow.Year, iMonth = dtNow.Month, iDay = dtNow.Day, iHour = dtNow.Hour, iMinute = dtNow.Minute, iSecond = dtNow.Second;
    string sValue = (sCurrent ?? "").Trim();
    Match oDate = Regex.Match(sValue, @"^([0-9]{4})(?:-([0-9]{1,2})(?:-([0-9]{1,2}))?)?");
    if (oDate.Success) {
        iYear = int.Parse(oDate.Groups[1].Value);
        if (oDate.Groups[2].Success) iMonth = Math.Max(1, Math.Min(12, int.Parse(oDate.Groups[2].Value)));
        if (oDate.Groups[3].Success) iDay = Math.Max(1, int.Parse(oDate.Groups[3].Value));
    }
    Match oTime = Regex.Match(sValue, @"(?:^|[ T])([0-9]{1,2}):([0-9]{2})(?::([0-9]{2}))?");
    if (oTime.Success) {
        iHour = Math.Min(23, int.Parse(oTime.Groups[1].Value));
        iMinute = Math.Min(59, int.Parse(oTime.Groups[2].Value));
        iSecond = oTime.Groups[3].Success ? Math.Min(59, int.Parse(oTime.Groups[3].Value)) : 0;
    }
    List<string> lsYears = new List<string>();
    int iTop = Math.Max(dtNow.Year + iYearsAhead, iYear);
    int iBottom = Math.Min(iFirstYear, iYear);
    for (int i = iTop; i >= iBottom; i--) lsYears.Add(i.ToString());
    List<string> lsMonths = numbers(1, 12);
    List<string> lsHours = numbers(0, 23);
    List<string> lsSixty = numbers(0, 59);
    using (LbcDialog dlg = new LbcDialog(string.IsNullOrEmpty(sTitle) ? (bDate && bTime ? "Pick Date and Time" : iDateParts == 1 ? "Pick Year" : bDate ? "Pick Date" : "Pick Time") : sTitle, ownerForm())) {
        ListBox lbYear = null, lbMonth = null, lbDay = null, lbHour = null, lbMinute = null, lbSecond = null;
        if (bDate) {
            lbYear = dlg.addListBox("&Year:", lsYears, iYear.ToString());
            if (iDateParts >= 2) lbMonth = dlg.addListBox("&Month:", lsMonths, iMonth.ToString("00"));
            if (iDateParts >= 3) {
                int iDays = DateTime.DaysInMonth(iYear, iMonth);
                lbDay = dlg.addListBox("&Day:", numbers(1, iDays), Math.Min(iDay, iDays).ToString("00"));
                ListBox lbYearKept = lbYear, lbMonthKept = lbMonth, lbDayKept = lbDay;
                EventHandler fnDays = delegate(object oSender, EventArgs evArgs) { fitDays(lbYearKept, lbMonthKept, lbDayKept); };
                lbYear.SelectedIndexChanged += fnDays;
                lbMonth.SelectedIndexChanged += fnDays;
            }
        }
        if (bTime) {
            lbHour = dlg.addListBox("&Hour:", lsHours, iHour.ToString("00"));
            lbMinute = dlg.addListBox(iDateParts >= 2 ? "Minute:" : "&Minute:", lsSixty, iMinute.ToString("00"));
            lbSecond = dlg.addListBox("&Second:", lsSixty, iSecond.ToString("00"));
        }
        // A list that opens on its first item may restore the last pick, so each part is chosen again here.
        if (bDate) selectText(lbYear, iYear.ToString());
        if (lbMonth != null) selectText(lbMonth, iMonth.ToString("00"));
        if (lbDay != null) { fitDays(lbYear, lbMonth, lbDay); selectText(lbDay, Math.Min(iDay, lbDay.Items.Count).ToString("00")); }
        if (bTime) { selectText(lbHour, iHour.ToString("00")); selectText(lbMinute, iMinute.ToString("00")); selectText(lbSecond, iSecond.ToString("00")); }
        if (!string.Equals(dlg.runWithButtons(new string[] { "OK", "Cancel" }), "OK", StringComparison.OrdinalIgnoreCase)) return null;
        string sDate = bDate ? picked(lbYear) : "";
        if (lbMonth != null) sDate += "-" + picked(lbMonth);
        if (lbDay != null) sDate += "-" + picked(lbDay);
        string sTime = bTime ? (picked(lbHour) + ":" + picked(lbMinute) + ":" + picked(lbSecond)) : "";
        return bDate && bTime ? sDate + " " + sTime : bDate ? sDate : sTime;
    }
}

// pickValue (kit 1.414.0, 7 December 2026): pick one of lsValues for a field, opening on sCurrent when it is listed --
// never on the pick remembered from another record, since the field's own value is the one being changed. lsShown, when
// given and as long, holds what each value is shown and spoken as (Yes for 1, say); the value itself is returned.
// sLabel names the list (DbDo passes the field's name). Returns null when cancelled or when there is nothing to pick.
public static string pickValue(string sTitle, string sLabel, IList<string> lsValues, IList<string> lsShown, string sCurrent) {
    return pickValue(sTitle, sLabel, lsValues, lsShown, sCurrent, null);
}
// With a describer (kit 1.436.0): fHint is given the item as shown and answers Shift+F1 on it with one sentence.
public static string pickValue(string sTitle, string sLabel, IList<string> lsValues, IList<string> lsShown, string sCurrent, Func<string, string> fHint) {
    if (lsValues == null || lsValues.Count == 0) return null;
    List<string> lsNames = new List<string>((lsShown != null && lsShown.Count == lsValues.Count) ? lsShown : lsValues);
    int iAt = -1;
    for (int i = 0; i < lsValues.Count; i++) if (string.Equals(lsValues[i], sCurrent ?? "", StringComparison.OrdinalIgnoreCase)) { iAt = i; break; }
    using (LbcDialog dlg = new LbcDialog(string.IsNullOrEmpty(sTitle) ? "Pick Value" : sTitle, ownerForm())) {
        ListBox lb = dlg.addPickBox(fieldLabel(string.IsNullOrEmpty(sLabel) ? "Values" : sLabel), lsNames, iAt >= 0 ? lsNames[iAt] : lsNames[0], null);
        if (fHint != null) LbcHints.setItemDescriber(lb, fHint);
        lb.SelectedIndex = Math.Max(0, iAt);
        dlg.primaryList = lb;
        if (!dlg.runOkCancel()) return null;
        return lb.SelectedIndex >= 0 ? lsValues[lb.SelectedIndex] : null;
    }
}

// numbers: iFirst to iLast as two-digit text, ascending.
static List<string> numbers(int iFirst, int iLast) {
    List<string> ls = new List<string>();
    for (int i = iFirst; i <= iLast; i++) ls.Add(i.ToString("00"));
    return ls;
}

// selectText: select the item whose text is s, if there is one.
static void selectText(ListBox lb, string s) {
    int i = lb.Items.IndexOf(s);
    if (i >= 0) lb.SelectedIndex = i;
}

static string picked(ListBox lb) {
    return (lb != null && lb.SelectedItem != null) ? lb.SelectedItem.ToString() : "";
}

// fitDays: Day holds the days of the year and month chosen, keeping its day, or the last day when that is gone.
static void fitDays(ListBox lbYear, ListBox lbMonth, ListBox lbDay) {
    int iYear, iMonth, iDay;
    if (!int.TryParse(picked(lbYear), out iYear) || !int.TryParse(picked(lbMonth), out iMonth)) return;
    int iDays = DateTime.DaysInMonth(iYear, iMonth);
    if (lbDay.Items.Count == iDays) return;
    if (!int.TryParse(picked(lbDay), out iDay)) iDay = 1;
    lbDay.BeginUpdate();
    lbDay.Items.Clear();
    for (int i = 1; i <= iDays; i++) lbDay.Items.Add(i.ToString("00"));
    lbDay.SelectedIndex = Math.Min(iDay, iDays) - 1;
    lbDay.EndUpdate();
}


public static Form oMainForm = null;
public static Func<object, bool, bool> fSay = null;
public static Func<string, string, string> fReadSetting = null;
public static Action<string, string, string> fWriteSetting = null;
public static Func<IEnumerable<string>> fRecentFolders = null;

// pick: one item from a list, shown by one name and answered with another -- aDisplay is what the list says, aValue
// what comes back, the same when aDisplay is null (kit 1.189.0, 10 November 2026). EdSharp and FileDir each had a
// Pick of their own: EdSharp's labelled its list, as a Homer list must be, but answered by row, so a list narrowed
// with Control+F gave back the wrong item; FileDir's answered by the item but had no label. This one does both: the
// &Choices pick box, with jump, search and filter, answered through listSourceIndex. iIndex is the item selected at
// first, counted in the list as shown. Returns "" when cancelled.
public static string pick(string sTitle, string[] aValue, bool bSort) { return pick(sTitle, aValue, null, bSort, 0); }
public static string pick(string sTitle, string[] aValue, bool bSort, int iIndex) { return pick(sTitle, aValue, null, bSort, iIndex); }
public static string pick(string sTitle, string[] aValue, string[] aDisplay, bool bSort, int iIndex) { return pick(sTitle, aValue, aDisplay, bSort, iIndex, null); }
// With a describer (kit 1.436.0): fHint is given the item as shown and answers Shift+F1 on it with one sentence.
public static string pick(string sTitle, string[] aValue, string[] aDisplay, bool bSort, int iIndex, Func<string, string> fHint) {
if (aValue == null || aValue.Length == 0) return "";
string[] aShown = (aDisplay != null && aDisplay.Length == aValue.Length) ? aDisplay : aValue;
List<int> lsOrder = new List<int>();
for (int i = 0; i < aShown.Length; i++) lsOrder.Add(i);
if (bSort) lsOrder.Sort(delegate(int a, int b) { int iCompare = string.Compare(aShown[a], aShown[b], StringComparison.OrdinalIgnoreCase); return iCompare != 0 ? iCompare : a.CompareTo(b); });
List<string> lsNames = new List<string>();
foreach (int iAt in lsOrder) lsNames.Add(aShown[iAt]);
string sSelected = (iIndex >= 0 && iIndex < lsNames.Count) ? lsNames[iIndex] : lsNames[0];
// THE LAST CHOICE, ELSE THE FIRST (kit 1.300.0, 26 November 2026): as listDialog does, a caller that opens the list on
// its first item gets the item chosen last in the list of this title instead, when it is still there.
string sChoiceKey = choiceKey(sTitle, "");
if (iIndex <= 0) {
string sLast = LbcDialog.lastChoiceIn(sChoiceKey, lsNames);
if (sLast.Length > 0) sSelected = sLast;
}
// NAMES THAT STAND FOR PATHS (kit 1.441.0): a list shown by one name and answered with another -- EdSharp's Recent
// Files, Favorites and Go to Folder, shown by file name and answered with the path -- is described by its path when the
// caller gives no describer of its own, so Shift+F1 on a recent file says its size and when it changed.
if (fHint == null && aShown != aValue) fHint = LbcHints.valuesHint(aShown, aValue);
using (LbcDialog dlg = new LbcDialog(sTitle, ownerForm())) {
ListBox lb = dlg.addPickBox("&Choices", lsNames, sSelected, "");
if (fHint != null) LbcHints.setItemDescriber(lb, fHint);
lb.SelectedIndex = Math.Max(0, lsNames.IndexOf(sSelected));
dlg.primaryList = lb;
if (!dlg.runOkCancel()) {
say("Cancel", true);
return "";
}
int iRow = dlg.listSourceIndex(lb, lb.SelectedIndex);
if (iRow < 0 || iRow >= lsOrder.Count) return "";
LbcDialog.noteChoice(sChoiceKey, lsNames[iRow]);
return aValue[lsOrder[iRow]];
}
} // pick method

// choose: a question with a row of answers (kit 1.190.0, 10 November 2026), from FileDir's Dialog.Choose; EdSharp's had
// the same shape but ignored iDefault, so its chosen default button never took. A Cancel is added when the caller lists
// none. The answer comes back as the caller wrote it ("&Try anyway"); Escape gives the caller's own "Cancel" when it
// listed one, and "" otherwise. The answer chosen is spoken.
public static string choose(string sTitle, string sText, string[] aButtons, int iDefault) {
if (aButtons == null || aButtons.Length == 0) return "";
List<string> lsButtons = new List<string>(aButtons);
bool bOwnCancel = false;
foreach (string sOne in aButtons) if (sOne.Replace("&", "").Equals("Cancel", StringComparison.OrdinalIgnoreCase)) bOwnCancel = true;
if (!bOwnCancel) lsButtons.Add("Cancel");
int iAt = (iDefault >= 0 && iDefault < aButtons.Length) ? iDefault : 0;
string sPressed;
using (LbcDialog dlg = new LbcDialog(sTitle, ownerForm())) {
if (!string.IsNullOrEmpty(sText)) dlg.addLabel(sText);
sPressed = dlg.runWithButtons(lsButtons.ToArray(), false, aButtons[iAt].Replace("&", ""));
}
if (string.IsNullOrEmpty(sPressed)) sPressed = "Cancel";
if (sPressed == "Cancel" && !bOwnCancel) return "";
foreach (string sOne in aButtons) {
if (sOne.Replace("&", "") == sPressed) {
say(sPressed);
return sOne;
}
}
return "";
} // choose method

// markedOrCurrent: the Homer Suite's one question when a command could act on the marked items or on the current one
// (17 November 2026). Jamal marks files or records for a batch copy, move or zip, meets one he wants to treat on its
// own, and the command took every marked one because some were marked. Now, when marked ones are in view and the
// current one is not among them, the command asks:
//   - The title is the command's name, so the question itself says which command is about to run.
//   - "Marked items (12)" is the default, so Enter does what the command did before; the count says how many it takes.
//   - "Current item", or the letter C, takes only the one the cursor is on.
//   - Cancel and Help, as in every Lbc choice dialog; Shift+F1 says each button's hint and Control+Slash says where you
//     are, as in every Lbc dialog.
// ASKED WHENEVER ANY ARE MARKED (17 November 2026, evening). The first version asked only when the current one was not
// marked, and so stayed silent when Jamal pressed Control+Z in FileDir with folders marked and the cursor on one of
// them, and after Mark All. He wants the question whenever marked ones are in view: Enter still takes the batch, so it
// costs one key, and the command name in the title confirms what is about to run. It is not asked when the one marked
// item is the current one, since both buttons would mean the same. bCurrentMarked says which sentence the dialog shows.
// sSingular and sPlural name what is marked -- "item" and "items" in FileDir, "record" and "records" in DbDo. The
// answer is "marked", "current", or "" for Cancel.
public static string markedOrCurrent(string sTitle, int iMarked, string sSingular, string sPlural) {
return markedOrCurrent(sTitle, iMarked, sSingular, sPlural, false);
} // markedOrCurrent method

public static string markedOrCurrent(string sTitle, int iMarked, string sSingular, string sPlural, bool bCurrentMarked) {
string sOne = string.IsNullOrEmpty(sSingular) ? "item" : sSingular;
string sMany = string.IsNullOrEmpty(sPlural) ? sOne + "s" : sPlural;
string sMarkedLabel = "&Marked " + sMany + " (" + iMarked + ")";
string sCurrentLabel = "&Current " + sOne;
string sPressed;
using (LbcDialog dlg = new LbcDialog(string.IsNullOrEmpty(sTitle) ? "Marked or Current" : sTitle, ownerForm())) {
dlg.addLabel("The current " + sOne + (bCurrentMarked ? " is one of the marked." : " is not marked."));
dlg.hintButton(sMarkedLabel, "Acts on the " + iMarked + " marked " + (iMarked == 1 ? sOne : sMany) + " in view; Enter chooses this.");
dlg.hintButton(sCurrentLabel, "Acts on the current " + sOne + " only, and leaves the marks as they are; the letter C chooses this.");
sPressed = dlg.runWithButtons(new string[] { sMarkedLabel, sCurrentLabel, "Cancel" }, true, sMarkedLabel.Replace("&", ""));
}
if (!string.IsNullOrEmpty(sPressed) && sPressed.StartsWith("Marked", StringComparison.OrdinalIgnoreCase)) return "marked";
if (!string.IsNullOrEmpty(sPressed) && sPressed.StartsWith("Current", StringComparison.OrdinalIgnoreCase)) return "current";
say("Cancel", true);
return "";
} // markedOrCurrent method

// message: a message in a box, title first, as EdSharp's and FileDir's Dialog.Show had it (kit 1.190.0, 10 November
// 2026); show, from FileDir's older layer, takes the text first. With no title, the window is named for the program.
public static void message(object oText) { message(Application.ProductName, oText); }
public static void message(object oTitle, object oText) {
LbcMessage.show(Convert.ToString(oText), Convert.ToString(oTitle));
} // message method

// input and multiInput: one field, or several, each with its own history when given a key (kit 1.191.0, 10 November
// 2026), from EdSharp's Dialog.Input and MultiInput. A field may offer a list of choices and a focus tip; trigger
// letters are given by LbcDialog's shared rule. History is kept as FileDir's and EdSharp's always was -- section
// "Recent" plus the key, through fReadSetting and fWriteSetting -- so what a person typed before is still offered.


public static string[] multiInput(string sTitle, string[] aLabel, string[] aValue, string[][] aaChoice, string[] aTip) {
// MultiInput where a field may offer a list of choices rather than free
// text. Built from Lbc primitives so it inherits what they do: reading
// order matching tab order, the automatic Help button, F1 describing every
// field, Control+Enter and Escape.
//
// Two Homer form rules are honoured here that the plain overload could not:
// every field gets a trigger letter that BEGINS A WORD and that no other
// field holds, by Lbc's shared rule rather than an ampersand pushed in
// front of whatever the label happens to be; and every field gets a focus
// tip, since F1 has nothing to describe without one.
List<string> lsLabels = new List<string>();
foreach (string sLabel in aLabel) lsLabels.Add(sLabel);
List<string> lsMarked = LbcDialog.markTriggerLetters(lsLabels);
LbcDialog dlg = new LbcDialog(sTitle, ownerForm());
List<Control> lBoxes = new List<Control>();
for (int i = 0; i < aLabel.Length; i++) {
string sVal = (aValue != null && i < aValue.Length && aValue[i] != null) ? aValue[i] : "";
string sTip = (aTip != null && i < aTip.Length && aTip[i] != null) ? aTip[i] : "";
string[] aChoice = (aaChoice != null && i < aaChoice.Length) ? aaChoice[i] : null;
if (aChoice != null && aChoice.Length > 0) lBoxes.Add(dlg.addComboPickBox(lsMarked[i], aChoice, sVal, sTip));
else lBoxes.Add(dlg.addInputBox(lsMarked[i], sVal, sTip));
}
List<string> lReturn = new List<string>();
if (dlg.runOkCancel()) foreach (Control ctl in lBoxes) lReturn.Add(ctl.Text);
dlg.Dispose();
return lReturn.ToArray();
} // MultiInput method (choices overload)

public static string[] multiInput(string sTitle, string[] aLabel, string[] aValue) {
LbcDialog dlg = new LbcDialog(sTitle, ownerForm());
List<TextBox> lBoxes = new List<TextBox>();
for (int i = 0; i < aLabel.Length; i++) {
string sVal = (aValue != null && i < aValue.Length && aValue[i] != null) ? aValue[i] : "";
lBoxes.Add(dlg.addInputBox(aLabel[i], sVal));
}
List<string> lReturn = new List<string>();
if (dlg.runOkCancel()) foreach (TextBox txt in lBoxes) lReturn.Add(txt.Text);
dlg.Dispose();
return lReturn.ToArray();
} // MultiInput method

public static string[] multiInput(string sTitle, string[] aLabel, string[] aValue, string[] aHistoryKey) {
if (aHistoryKey == null) return multiInput(sTitle, aLabel, aValue);
int iCount = Homer.InputHistory.clampCount(readSetting("General", "historyCount"));
LbcDialog dlg = new LbcDialog(sTitle, ownerForm());
List<Control> lBoxes = new List<Control>();
for (int i = 0; i < aLabel.Length; i++) {
string sVal = (aValue != null && i < aValue.Length && aValue[i] != null) ? aValue[i] : "";
string sKey = (i < aHistoryKey.Length) ? aHistoryKey[i] : null;
if (String.IsNullOrEmpty(sKey)) { lBoxes.Add(dlg.addInputBox(aLabel[i], sVal)); continue; }
string sSection = "Recent" + sKey;
List<string> lRecent = Homer.InputHistory.load(delegate(string sSlot) { return readSetting(sSection, sSlot); }, iCount);
lBoxes.Add(dlg.addComboHistoryBox(aLabel[i], lRecent, sVal, ""));
}
List<string> lReturn = new List<string>();
if (dlg.runOkCancel()) {
for (int i = 0; i < lBoxes.Count; i++) {
string sText = lBoxes[i].Text;
lReturn.Add(sText);
string sKey = (i < aHistoryKey.Length) ? aHistoryKey[i] : null;
if (String.IsNullOrEmpty(sKey) || sText == null || sText.Trim().Length == 0) continue;
string sSection = "Recent" + sKey;
List<string> lRecent = Homer.InputHistory.load(delegate(string sSlot) { return readSetting(sSection, sSlot); }, iCount);
lRecent = Homer.InputHistory.push(lRecent, sText.Trim(), iCount);
Homer.InputHistory.store(lRecent, delegate(string sSlot, string sSlotValue) { writeSetting(sSection, sSlot, sSlotValue); }, iCount);
}
}
dlg.Dispose();
return lReturn.ToArray();
} // MultiInput method (history overload)
// fMapDrive: maps a network share to a drive letter, for the folder dialog when a \\server\share path is typed;
// FileDir sets it to its NetworkDrive. Left empty, the dialog says mapping is not available here.
public static Func<string, string, bool> fMapDrive = null;

private static bool sayDefault(object oText, bool bGlobal) {
string sText = Convert.ToString(oText);
if (bGlobal) Say.sayForced(sText); else Say.say(sText);
return true;
}
private static string readSetting(string sSection, string sKey) {
try { return fReadSetting == null ? "" : (fReadSetting(sSection, sKey) ?? ""); } catch { return ""; }
}
private static void writeSetting(string sSection, string sKey, string sValue) {
try { if (fWriteSetting != null) fWriteSetting(sSection, sKey, sValue); } catch { }
}

// ---- utility shims to the portable Homer toolkit / App speech ----

public static bool say(object oText) { return fSay == null ? sayDefault(oText, false) : fSay(oText, false); }
public static bool say(object oText, bool bGlobal) { return fSay == null ? sayDefault(oText, bGlobal) : fSay(oText, bGlobal); }
public static bool equiv(string s1, string s2) { return Homer.Util.stringEquiv(s1, s2); }
public static string pluralize(int iCount, string sItem) { return Homer.Util.stringPlural(sItem, iCount); }
public static string file2String(string sFile) { return Homer.Util.file2String(sFile); }
public static int setForegroundWindow(int iHandle) { return Homer.Util.setForegroundWindow(iHandle); }
public static object createObject(string sProgID) { return Homer.Util.createObject(sProgID); }
public static object callMethod(object o, string sMethod, object[] aArgs) { return Homer.Util.callMethod(o, sMethod, aArgs); }
public static object callMethod(object o, string sMethod, string sValue) { return Homer.Util.callMethod(o, sMethod, sValue); }
public static object callMethod(object o, string sMethod) { return Homer.Util.callMethod(o, sMethod); }
public static object getProperty(object o, string sProperty) { return Homer.Util.getProperty(o, sProperty); }
public static object setProperty(object o, string sProperty, object[] aArgs) { return Homer.Util.setProperty(o, sProperty, aArgs); }

public static string key2String(Keys keyData) {
return TypeDescriptor.GetConverter(typeof(Keys)).ConvertToString(keyData);
} // Key2String method

public static Keys string2Key(string sKey) {
return (Keys) TypeDescriptor.GetConverter(typeof(Keys)).ConvertFromString(sKey);
} // String2Key method

public static void swap(ref int i1, ref int i2) {
int i = i1;
i1 = i2;
i2 = i;
} // Swap method

public static string getTempFolder() {
object oSystem = createObject("Scripting.FileSystemObject");
object oDir = callMethod(oSystem, "GetSpecialFolder", new object[] {2});
return (string) getProperty(oDir, "Path");
} // GetTempFolder method

// mapDrive2Share stayed with FileDir's NetworkDrive (10 November 2026): it needs that class, and no app calls it.

public static string folderBrowseDialog(string sTitle, string sDefaultDir, bool bNewFolderButton) {
string sReturn = "";
FolderBrowserDialog dlg = new FolderBrowserDialog();
dlg.Description = sTitle;
dlg.ShowNewFolderButton = bNewFolderButton;
dlg.SelectedPath = sDefaultDir;
if (dlg.ShowDialog() == DialogResult.OK) sReturn = dlg.SelectedPath;
return sReturn;
} // FolderBrowseDialog method

// pickFolder (kit 1.416.0, 7 December 2026): a folder, chosen in the Windows Open dialog rather than the older folder
// tree of folderBrowseDialog, which is slow and awkward with a screen reader. The file name box says "Choose this
// folder"; move to the folder, or type its path, and press Enter. Starts in sDefaultDir when it exists. Returns the
// folder's full path, or null when cancelled.
public static string pickFolder(string sTitle, string sDefaultDir) {
    const string sChooseName = "Choose this folder";
    using (OpenFileDialog dlg = new OpenFileDialog()) {
        dlg.Title = string.IsNullOrEmpty(sTitle) ? "Choose Folder" : sTitle;
        dlg.ValidateNames = false;
        dlg.CheckFileExists = false;
        dlg.CheckPathExists = true;
        dlg.FileName = sChooseName;
        if (!string.IsNullOrEmpty(sDefaultDir) && Directory.Exists(sDefaultDir)) dlg.InitialDirectory = sDefaultDir;
        if (dlg.ShowDialog(ownerForm()) != DialogResult.OK) return null;
        string sPicked = dlg.FileName ?? "";
        if (Directory.Exists(sPicked)) return sPicked;
        string sDir = Path.GetDirectoryName(sPicked);
        return string.IsNullOrEmpty(sDir) ? null : sDir;
    }
}

// pickFile (kit 1.416.0, 7 December 2026): a file, chosen in the Windows Open dialog, starting at sCurrent when that
// file or its folder exists. Returns the file's full path, or null when cancelled.
public static string pickFile(string sTitle, string sCurrent) {
    using (OpenFileDialog dlg = new OpenFileDialog()) {
        dlg.Title = string.IsNullOrEmpty(sTitle) ? "Choose File" : sTitle;
        dlg.Filter = "All files (*.*)|*.*";
        string sNow = (sCurrent ?? "").Trim();
        if (File.Exists(sNow)) { dlg.FileName = Path.GetFileName(sNow); dlg.InitialDirectory = Path.GetDirectoryName(sNow); }
        else if (Directory.Exists(sNow)) dlg.InitialDirectory = sNow;
        if (dlg.ShowDialog(ownerForm()) != DialogResult.OK) return null;
        return dlg.FileName;
    }
}

// ---- message boxes ----

public static void show(object oText) {
show(oText, "Show");
} // Show method

public static void show(object oText, object oTitle) {
Homer.LbcMessage.show(oText.ToString(), oTitle.ToString());
} // Show method

public static string confirmDialog(string sTitle, string sText, string sDefault) {
// THE STANDARD WINDOWS CONFIRMATION AGAIN (6 November 2026, Jamal's request): Y and N answer at once, Alt or not,
// through the kit's LbcMessage.native, which wraps the Windows message box.
switch (Homer.LbcMessage.native(ownerForm(), sText, sTitle, MessageBoxButtons.YesNoCancel, MessageBoxIcon.Question, (sDefault == "N" ? MessageBoxDefaultButton.Button2 : MessageBoxDefaultButton.Button1))) {
case DialogResult.Yes :
return "Y";
case DialogResult.No :
return "N";
}
return "";
} // ConfirmDialog method

// ---- who a dialog belongs to ----

// ownerForm: the window a dialog should belong to.
//
// These dialogs used to be shown with no owner and then dragged to the front
// with SetForegroundWindow from their own Shown handler. Both halves of that
// were wrong for a screen reader. An unowned dialog is a separate top-level
// window, so opening one reads as leaving the program and arriving somewhere
// new; forcing it to the foreground a second time, after Windows had already
// put it there, raises a second window event, and the reader announces the
// title again. That is how one dialog title came to be spoken more than once.
//
// Giving the dialog an owner also makes CenterParent mean what it says: with
// no owner it silently behaves like CenterScreen.
//
// Form.ActiveForm first, so a dialog opened from inside another dialog belongs
// to that dialog rather than to the main window.
public static Form ownerForm() {
try {
Form frmActive = Form.ActiveForm;
if (frmActive != null && !frmActive.IsDisposed && frmActive.IsHandleCreated) return frmActive;
if (oMainForm != null && !oMainForm.IsDisposed && oMainForm.IsHandleCreated) return oMainForm;
}
catch {}
return null;
} // ownerForm method

// ---- file dialogs ----

public static string openFileDialog(string sTitle, string sDefaultFile, string sFilter, int iIndex) {
string sReturn = "";
OpenFileDialog dlg = new OpenFileDialog();
// The title the caller gives is the dialog's (kit 1.416.0, 7 December 2026); it had been left unused.
if (!string.IsNullOrEmpty(sTitle)) dlg.Title = sTitle;
if (File.Exists(sDefaultFile)) {
dlg.FileName = sDefaultFile;
string sDefaultDir = Path.GetDirectoryName(sDefaultFile);
if (Directory.Exists(sDefaultDir)) dlg.InitialDirectory = sDefaultDir;
}
dlg.Filter = sFilter;
dlg.ShowReadOnly = false;
dlg.ReadOnlyChecked = false;
dlg.RestoreDirectory = true;
if (dlg.ShowDialog() == DialogResult.OK) sReturn = dlg.FileName;
return sReturn;
} // OpenFileDialog method

public static string saveFileDialog(string sTitle, string sDefaultFile, string sFilter, int iIndex, bool bConfirmReplace) {
string sReturn = "";
SaveFileDialog dlg = new SaveFileDialog();
dlg.AddExtension = true;
dlg.CheckFileExists = false;
dlg.CheckPathExists = true;
dlg.CreatePrompt = false;
dlg.OverwritePrompt = bConfirmReplace;
dlg.FileName = sDefaultFile;
string sDefaultDir = Directory.GetCurrentDirectory();
if (sDefaultFile != "") sDefaultDir = Path.GetDirectoryName(sDefaultFile);
dlg.InitialDirectory = sDefaultDir;
if (sFilter == "") sFilter = "All files (*.*)|*.*";
dlg.Filter = sFilter;
dlg.FilterIndex = iIndex;
dlg.RestoreDirectory = true;
dlg.ValidateNames = true;
if (dlg.ShowDialog() == DialogResult.OK) sReturn = dlg.FileName;
return sReturn;
} // SaveFileDialog method

// ---- input / field dialogs ----

public static string input(string sTitle, string sLabel, string sValue) {
return input(sTitle, sLabel, sValue, null);
} // InputDialog method

// InputDialog with input history: when sHistoryKey is given (for example
// "Jump"), the input control is an editable combo box whose dropdown holds
// up to historyCount recent entries for that command, newest first. The
// entries persist through the FileDir settings layer in section
// [Recent<key>] as slot keys term1, term2, and so on, the same layout DbDo
// uses. [General] historyCount sets the depth; default 10, ceiling 100.
// Password prompts and callers that pass no key keep the plain text box,
// so passwords are never recorded.
// ONE INPUT (kit 1.192.0, 10 November 2026): inputDialog, from FileDir, and input, from EdSharp, asked the same
// question two ways; this is the one, under the name EdSharp used. A prompt naming a password hides what is typed, and
// cancelling is said.
public static string input(string sTitle, string sLabel, string sValue, string sHistoryKey) {
// One line of input, built on the kit's LbcDialog.
//
// With a history key the field is an editable combo whose list holds the
// recent answers for that command, newest first -- the Windows Run-dialog
// pattern. The history is kept where it always was, in [Recent<key>] of
// FileDir.ini as term1, term2 and so on, so nobody loses what they had typed.
// A label containing "Password" gets a masked box and no history, so a
// password is never recorded. Returns the text, or "" when cancelled.
string sPrompt = fieldLabel(sLabel);
bool bPassword = sPrompt.Contains("Password");
bool bHistory = !string.IsNullOrEmpty(sHistoryKey) && !bPassword;
int iCount = Homer.InputHistory.DefaultCount;
string sSection = null;
List<string> lsRecent = null;
if (bHistory) {
iCount = Homer.InputHistory.clampCount(readSetting("General", "historyCount"));
sSection = "Recent" + sHistoryKey;
lsRecent = Homer.InputHistory.load(delegate(string sKey) { return readSetting(sSection, sKey); }, iCount);
}
string sResult = "";
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle, ownerForm())) {
ComboBox cmb = null;
TextBox txt = null;
if (bHistory) cmb = dlg.addComboHistoryBox(sPrompt, lsRecent, sValue ?? "", null);
else {
txt = dlg.addInputBox(sPrompt, sValue ?? "", null);
if (bPassword) txt.UseSystemPasswordChar = true;
}
if (!dlg.runOkCancel()) {
say("Cancel", true);
return "";
}
sResult = (cmb != null) ? cmb.Text : txt.Text;
}
if (bHistory && sResult != null && sResult.Trim().Length > 0) {
lsRecent = Homer.InputHistory.push(lsRecent, sResult.Trim(), iCount);
Homer.InputHistory.store(lsRecent, delegate(string sKey, string sVal) { writeSetting(sSection, sKey, sVal); }, iCount);
}
return sResult;
} // InputDialog method (history overload)

// fieldLabel: a label as a field shows it, with the colon these dialogs have
// always had, and no second colon when the caller wrote one.
private static string fieldLabel(string sLabel) {
string sText = (sLabel ?? "").Trim();
if (sText.Length == 0) return "";
return sText.EndsWith(":") ? sText : sText + ":";
} // fieldLabel method

public static ArrayList fieldDialog(string sTitle, string[] sLabelList, string[] sValueList) {
return fieldDialog(sTitle, sLabelList, sValueList, false);
} // FieldDialog method

public static ArrayList fieldDialog(string sTitle, string[] sLabelList, string[] sValueList, bool bPassword) {
// Several lines of input at once, built on the kit's LbcDialog: one labelled
// field per value, in order. Returns the values in the same order, or an
// empty list when the dialog is cancelled, as it always has.
//
// A label containing "Password" gets a masked box, as before. The count in the
// title is kept too -- "Rename (3)" -- unless the caller ends the title with a
// space, which is how a caller has always asked for no count.
ArrayList sResultList = new ArrayList();
if (sLabelList == null || sLabelList.Length == 0) return sResultList;
if (sTitle.Length > 0 && sTitle.Length == sTitle.TrimEnd().Length) sTitle += " (" + sValueList.Length + ")";
List<TextBox> lsFields = new List<TextBox>();
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle.TrimEnd(), ownerForm())) {
for (int i = 0; i < sLabelList.Length; i++) {
string sPrompt = fieldLabel(sLabelList[i]);
string sValue = (sValueList != null && i < sValueList.Length) ? sValueList[i] : "";
TextBox txt = dlg.addInputBox(sPrompt, sValue ?? "", null);
if (sPrompt.Contains("Password")) txt.UseSystemPasswordChar = true;
lsFields.Add(txt);
}
if (!dlg.runOkCancel()) {
say("Cancel", true);
return sResultList;
}
foreach (TextBox txt in lsFields) sResultList.Add(txt.Text);
}
return sResultList;
} // FieldDialog method

// settingsDialog: Edit Settings, the one entry to an app's settings (kit 1.237.0, 15 November 2026, the keyboard
// audit's A4, agreed by Claude and ChatGPT). EdSharp and FileDir had two commands, Edit Settings (Alt+Shift+E) for a
// dialog and Edit Settings File (Alt+Shift+F2) for the file itself, and EdSharp's asked which file. Now the dialog is
// the entry, and the files are buttons in it: each label in aFileButton -- "Settings &file", or a compiler's file --
// sits left of OK, Cancel and Help, so Enter and Control+Enter still mean OK and the common case is no slower.
// Returns the values in order when OK is pressed, and an empty array otherwise; sFileButton is the file button
// pressed, without its ampersand, or "" when none was. A label containing "Password" gets a masked box, as in
// fieldDialog. DbDo already offers its file among its own Settings buttons, and HomerView opens its file directly.
public static string[] settingsDialog(string sTitle, string[] aLabel, string[] aValue, string[] aFileButton, out string sFileButton) {
return settingsDialog(sTitle, aLabel, aValue, aFileButton, null, out sFileButton);
} // settingsDialog method

// PICK A SETTING'S VALUE (kit 1.456.0, 12 December 2026, Jamal: "Make sure each settings field in the edit-settings
// dialog is responsive to the Control+F2 command if appropriate, e.g., for choosing a default yield-encoding setting",
// and "The other MDI apps should implement the edit-settings dialog similarly."). aPicker runs beside aLabel: a field
// with a picker answers Control+F2 -- DbDo's Pick Value key, in the F2 family that edits -- and F4 and Alt+DownArrow,
// the Windows keys that open a list, as DbDo's record form does. Typing still works, so a power user loses nothing.
// The field's focus tip says "Control+F2 picks a value." A null picker, or a null aPicker, leaves a field as before.
// choicePicker, yesNoPicker and filePicker make the common kinds; an app may write its own SettingPicker.
public delegate string SettingPicker(string sLabel, string sValue);

public static string[] settingsDialog(string sTitle, string[] aLabel, string[] aValue, string[] aFileButton, SettingPicker[] aPicker, out string sFileButton) {
List<TextBox> lsFields = new List<TextBox>();
List<string> lsButtons = new List<string>();
string sChosen;
sFileButton = "";
if (aFileButton != null) foreach (string sButton in aFileButton) lsButtons.Add(sButton);
lsButtons.Add("OK");
lsButtons.Add("Cancel");
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle, ownerForm())) {
for (int i = 0; i < (aLabel == null ? 0 : aLabel.Length); i++) {
string sPrompt = fieldLabel(aLabel[i]);
string sValue = (aValue != null && i < aValue.Length && aValue[i] != null) ? aValue[i] : "";
SettingPicker picker = (aPicker != null && i < aPicker.Length) ? aPicker[i] : null;
TextBox txt = dlg.addInputBox(sPrompt, sValue, picker != null ? "Control+F2 picks a value." : null);
if (sPrompt.Contains("Password")) txt.UseSystemPasswordChar = true;
if (picker != null) addSettingPicker(txt, sPrompt.Replace("&", "").Trim().TrimEnd(':').Trim(), picker);
lsFields.Add(txt);
}
sChosen = (dlg.runWithButtons(lsButtons.ToArray(), true, "OK") ?? "").Replace("&", "");
if (sChosen == "OK") {
List<string> lsValues = new List<string>();
foreach (TextBox txt in lsFields) lsValues.Add(txt.Text);
Log.info(sTitle + ": OK, " + lsValues.Count + " values");
return lsValues.ToArray();
}
}
if (sChosen != "" && sChosen != "Cancel" && sChosen != "Help") sFileButton = sChosen;
Log.info(sTitle + ": " + (sFileButton != "" ? "the " + sFileButton + " button" : "cancelled"));
return new string[0];
} // settingsDialog method

// The pick keys on one settings field. A value picked replaces the field's text, with the caret at its end; the screen
// reader says the field again as focus comes back to it, so nothing more is spoken.
static void addSettingPicker(TextBox txt, string sLabel, SettingPicker picker) {
txt.KeyDown += delegate(object oSender, KeyEventArgs evKey) {
if (evKey.KeyData != (Keys.Control | Keys.F2) && evKey.KeyData != Keys.F4 && evKey.KeyData != (Keys.Alt | Keys.Down)) return;
evKey.Handled = true;
evKey.SuppressKeyPress = true;
TextBox tb = oSender as TextBox;
if (tb == null || tb.ReadOnly) return;
string sPicked = null;
try { sPicked = picker(sLabel, tb.Text); }
catch (Exception ex) { Log.info("Pick for " + sLabel + " failed: " + ex.Message); }
if (sPicked == null) return;
tb.Text = sPicked;
tb.SelectionStart = tb.TextLength;
Log.info("Picked for " + sLabel + ": " + sPicked);
};
} // addSettingPicker method

// choicePicker: a pick list of fixed values. Each choice is a value, or a value, a tab and what it means; the list shows
// "value (meaning)", the value first so first-letter navigation finds it, and a blank value as "blank (meaning)". The
// list opens on the field's current value, matched without regard to case. Returns null when cancelled, so picking the
// blank choice is told apart from cancelling.
public static SettingPicker choicePicker(params string[] aChoice) {
List<string> lsValues = new List<string>();
List<string> lsShown = new List<string>();
foreach (string sChoice in aChoice ?? new string[0]) {
string[] aParts = (sChoice ?? "").Split(new char[] {'\t'}, 2);
string sValue = aParts[0];
string sMeaning = aParts.Length > 1 ? aParts[1].Trim() : "";
string sName = sValue.Length > 0 ? sValue : "blank";
lsValues.Add(sValue);
lsShown.Add(sMeaning.Length > 0 ? sName + " (" + sMeaning + ")" : sName);
}
return delegate(string sLabel, string sCurrent) {
if (lsValues.Count == 0) return null;
string[] aIndex = new string[lsValues.Count];
for (int i = 0; i < aIndex.Length; i++) aIndex[i] = i.ToString();
int iAt = 0;
for (int i = 0; i < lsValues.Count; i++) if (string.Equals(lsValues[i], (sCurrent ?? "").Trim(), StringComparison.OrdinalIgnoreCase)) { iAt = i; break; }
string sIndex = pick(sLabel, aIndex, lsShown.ToArray(), false, iAt);
if (sIndex.Length == 0) return null;
return lsValues[int.Parse(sIndex)];
};
} // choicePicker method

// yesNoPicker: Yes or No, written the way the field already writes it -- Y and N, y and n, or Yes and No -- since apps
// differ and each reads its own form back.
public static SettingPicker yesNoPicker() {
return delegate(string sLabel, string sCurrent) {
string sNow = (sCurrent ?? "").Trim();
bool bWord = sNow.Length > 1;
bool bLower = sNow.Length > 0 && sNow == sNow.ToLower();
string sYes = bWord ? "Yes" : "Y", sNo = bWord ? "No" : "N";
if (bLower) { sYes = sYes.ToLower(); sNo = sNo.ToLower(); }
bool bNowYes = sNow.StartsWith("y", StringComparison.OrdinalIgnoreCase);
string sPicked = pick(sLabel, new string[] {"y", "n"}, new string[] {"Yes", "No"}, false, bNowYes || sNow.Length == 0 ? 0 : 1);
if (sPicked.Length == 0) return null;
return sPicked == "y" ? sYes : sNo;
};
} // yesNoPicker method

// filePicker: a file, chosen in the Windows Open dialog, starting at the field's current file -- for a setting that
// names a program, such as a text editor.
public static SettingPicker filePicker() {
return delegate(string sLabel, string sCurrent) { return pickFile(sLabel, sCurrent); };
} // filePicker method

public static List<string> listInputDialog(string sTitle, string sListLabel, string[] sValueList, string sInputLabel, string sValue, bool bSorted, int iDefaultIndex) {
// A choice and a value together -- the units and the number, say. Built on the
// kit's LbcDialog. Returns two strings, the item chosen and the text typed, or
// an empty list when cancelled.
List<string> listResults = new List<string>();
List<string> lsItems = new List<string>(sValueList ?? new string[0]);
if (bSorted) lsItems = Homer.LbcDialog.sortedIgnoringCase(lsItems);
string sSelected = (iDefaultIndex >= 0 && iDefaultIndex < lsItems.Count) ? lsItems[iDefaultIndex] : (lsItems.Count > 0 ? lsItems[0] : "");
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle, ownerForm())) {
ListBox lb = dlg.addPickBox(fieldLabel(sListLabel), lsItems, sSelected, null);
dlg.primaryList = lb;
string sPrompt = fieldLabel(sInputLabel);
TextBox txt = dlg.addInputBox(sPrompt, sValue ?? "", null);
if (sPrompt.Contains("Password")) txt.UseSystemPasswordChar = true;
if (!dlg.runOkCancel()) {
say("Cancel", true);
return listResults;
}
listResults.Add(lb.SelectedItem == null ? "" : lb.SelectedItem.ToString());
listResults.Add(txt.Text);
}
return listResults;
} // ListInputDialog method

// ---- info dialog ----

public static void infoDialog(string sTitle, string sValue, bool bSelectText) {
// A report to read: the kit's read-only viewer. It opens on the first line
// rather than with everything selected, which is the Homer rule for a text box
// -- bSelectText is kept in the signature so no caller changes, and Control+A
// still selects the lot when that is what is wanted.
Homer.HelpDialog.show(ownerForm(), sTitle, sValue ?? "");
} // InfoDialog method

// ---- answer dialog ----

public static void answerDialog(string sTitle, string sLabel, string sText) {
// A long answer to read, move around in and copy from: the kit's read-only
// viewer, which opens on the first line, keeps Control+C, and closes on Enter
// or Escape. The label, when there is one, becomes the first line, since the
// window title already says what the dialog is.
string sBody = string.IsNullOrEmpty(sLabel) ? (sText ?? "") : (sLabel + "\r\n\r\n" + (sText ?? ""));
Homer.HelpDialog.show(ownerForm(), sTitle, sBody);
} // AnswerDialog method

// ---- button dialog ----

public static string buttonDialog(string sTitle, string sText, string[] sButtonList, int iDefaultButton) {
// A question with a row of answers. Built on the kit's LbcDialog.
//
// THE CONTRACT IS KEPT EXACTLY, because every caller switches on it: the
// answer comes back as the caller wrote it, ampersand and all ("&Yes"), and a
// cancel comes back as "". The kit returns the plain label, so the plain label
// is matched back to the caller's own.
if (sButtonList == null || sButtonList.Length == 0) return "";
List<string> lsButtons = new List<string>(sButtonList);
lsButtons.Add("Cancel");
int iDefault = (iDefaultButton >= 0 && iDefaultButton < sButtonList.Length) ? iDefaultButton : 0;
string sDefault = sButtonList[iDefault].Replace("&", "");
string sPressed;
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle, ownerForm())) {
if (!string.IsNullOrEmpty(sText)) dlg.addLabel(sText);
sPressed = dlg.runWithButtons(lsButtons.ToArray(), false, sDefault);
}
if (string.IsNullOrEmpty(sPressed) || sPressed == "Cancel") {
say("Cancel", true);
return "";
}
foreach (string sButton in sButtonList) {
if (sButton.Replace("&", "") == sPressed) return sButton;
}
return sPressed;
} // ButtonDialog method

public static object[] listButtonDialog(string sTitle, object[] aValue, string[] aDisplay, string[] aButton, bool bSort, int iIndex) {
// A list and a row of actions to take on the item chosen. Built on the kit's
// LbcDialog. Returns the item's value and the button's label exactly as the
// caller wrote it ("&Activate"), since callers switch on that; an empty array
// when cancelled. The count goes in the title unless it ends with a space.
object[] aResult = {};
if (aValue == null || aValue.Length == 0 || aButton == null || aButton.Length == 0) return aResult;
List<string> lsItems = new List<string>();
if (aDisplay == null) foreach (object oItem in aValue) lsItems.Add(System.Convert.ToString(oItem));
else lsItems.AddRange(aDisplay);
if (bSort) lsItems = Homer.LbcDialog.sortedIgnoringCase(lsItems);
string sSelected = (iIndex >= 0 && iIndex < lsItems.Count) ? lsItems[iIndex] : lsItems[0];
if (sTitle.Length > 0 && sTitle.Length == sTitle.TrimEnd().Length) sTitle += " (" + aValue.Length + ")";
List<string> lsButtons = new List<string>(aButton);
lsButtons.Add("Cancel");
string sPressed;
string sChosen = "";
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle.TrimEnd(), ownerForm())) {
ListBox lb = dlg.addListBox(lsItems, sSelected, null);
dlg.primaryList = lb;
sPressed = dlg.runWithButtons(lsButtons.ToArray(), false, aButton[0].Replace("&", ""));
if (lb.SelectedItem != null) sChosen = lb.SelectedItem.ToString();
}
if (string.IsNullOrEmpty(sPressed) || sPressed == "Cancel") {
say("Cancel", true);
return aResult;
}
string sButton = sPressed;
foreach (string sOne in aButton) if (sOne.Replace("&", "") == sPressed) sButton = sOne;
object oValue;
if (aDisplay == null) oValue = sChosen;
else {
int iValue = Array.IndexOf(aDisplay, sChosen);
if (iValue < 0) return aResult;
oValue = aValue[iValue];
}
say(sPressed, true);
return new object[] {oValue, sButton};
} // ListButtonDialog method

// ---- multi-select list dialogs ----

public static ArrayList multiListDialog(string sTitle, string sLabel, string[] sValueList, bool bSorted, int iDefaultIndex, int[] iSelectList) {
// Choose several items from a list. A CHECKED list rather than a multi-select
// one: a screen reader says "checked" and "not checked" for each item, where a
// multi-select list leaves the person to remember which lines Space turned on.
// Built on the kit's LbcDialog. The indexes to pre-check and to start on refer
// to the list as shown, sorted or not, as they always have. Returns the chosen
// items in list order, or an empty list when cancelled.
ArrayList sResultList = new ArrayList();
if (sValueList == null || sValueList.Length == 0) return sResultList;
List<string> lsItems = new List<string>(sValueList);
if (bSorted) lsItems = Homer.LbcDialog.sortedIgnoringCase(lsItems);
List<int> lsChecked = new List<int>();
if (iSelectList != null) foreach (int iAt in iSelectList) if (iAt >= 0 && iAt < lsItems.Count) lsChecked.Add(iAt);
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle, ownerForm())) {
CheckedListBox clb = string.IsNullOrEmpty(sLabel)
? dlg.addCheckListBox(lsItems, lsChecked, null)
: dlg.addCheckListBox(fieldLabel(sLabel), lsItems, lsChecked, null);
if (iDefaultIndex >= 0 && iDefaultIndex < clb.Items.Count) clb.SelectedIndex = iDefaultIndex;
if (!dlg.runOkCancel()) {
say("Cancel", true);
return sResultList;
}
for (int i = 0; i < clb.Items.Count; i++) if (clb.GetItemChecked(i)) sResultList.Add(clb.Items[i].ToString());
}
return sResultList;
} // MultiListDialog method

public static List<int> multiListDialog(string sTitle, string[] aValues, bool bSorted) {
// Choose several items; the answer is their positions in the list as shown.
// A checked list, built on the kit's LbcDialog. Empty when cancelled.
List<int> listResults = new List<int>();
if (aValues == null || aValues.Length == 0) return listResults;
List<string> lsItems = new List<string>(aValues);
if (bSorted) lsItems = Homer.LbcDialog.sortedIgnoringCase(lsItems);
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle, ownerForm())) {
CheckedListBox clb = dlg.addCheckListBox(lsItems, new List<int>(), null);
if (!dlg.runOkCancel()) {
say("Cancel", true);
return listResults;
}
for (int i = 0; i < clb.Items.Count; i++) if (clb.GetItemChecked(i)) listResults.Add(i);
}
return listResults;
} // MultiListDialog method

// ---- list / check dialogs (delegate to Dialog helpers) ----

public static string listDialog(string sTitle, string sLabel, string[] sValueList, bool bSorted, int iDefaultIndex) {
return listDialog(sTitle, sLabel, sValueList, bSorted, iDefaultIndex, null);
}
// With a describer (kit 1.436.0): fHint is given an item and answers Shift+F1 on it with one sentence.
public static string listDialog(string sTitle, string sLabel, string[] sValueList, bool bSorted, int iDefaultIndex, Func<string, string> fHint) {
// Pick one item from a list. Built on the kit's LbcDialog, so the list gets
// what every Homer list has: Control+J to jump by name, Control+K to search,
// Control+F to filter, F3 to repeat, and F1 for help on the dialog.
//
// With no label the list names itself, which is the one case the kit gives a
// control an accessible name; with one, the label before it does that job.
// Returns the chosen item, or "" when the dialog is cancelled.
if (sValueList == null || sValueList.Length == 0) return "";
List<string> lsItems = new List<string>(sValueList);
if (bSorted) lsItems = Homer.LbcDialog.sortedIgnoringCase(lsItems);
string sSelected = (iDefaultIndex >= 0 && iDefaultIndex < lsItems.Count) ? lsItems[iDefaultIndex] : lsItems[0];
// THE LAST CHOICE REMEMBERED (6 November 2026, a regression Jamal reported). A list a caller opens on its first item
// starts instead on the item chosen last time in the list of that title, kept across sessions in FileDir's .inix by
// the kit's history; a caller that names an item still gets that item.
string sChoiceKey = choiceKey(sTitle, sLabel);
if (iDefaultIndex <= 0) {
string sLast = Homer.LbcDialog.lastChoiceIn(sChoiceKey, lsItems);
if (sLast.Length > 0) sSelected = sLast;
}
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle, ownerForm())) {
ListBox lb = string.IsNullOrEmpty(sLabel)
? dlg.addListBox(lsItems, sSelected, null)
: dlg.addPickBox(fieldLabel(sLabel), lsItems, sSelected, null);
if (fHint != null) Homer.LbcHints.setItemDescriber(lb, fHint);
dlg.primaryList = lb;
if (!dlg.runOkCancel()) return "";
string sPicked = (lb.SelectedItem == null) ? "" : lb.SelectedItem.ToString();
if (sPicked.Length > 0) Homer.LbcDialog.noteChoice(sChoiceKey, sPicked);
return sPicked;
}
} // ListDialog method
// choiceKey: a list's key for its remembered choice, from its title and label, letters and digits only.
private static string choiceKey(string sTitle, string sLabel) {
System.Text.StringBuilder sb = new System.Text.StringBuilder();
foreach (char c in (sTitle ?? "") + (sLabel ?? "")) if (char.IsLetterOrDigit(c)) sb.Append(c);
return sb.ToString();
} // choiceKey method

public static string[] multiCheckDialog(string sTitle, string[] aValues, int[] aSelect, bool bSort, int iIndex) {
// Check several items; the answer is the checked items themselves. Built on
// the kit's LbcDialog. Empty when cancelled.
if (aValues == null || aValues.Length == 0) return new string[0];
List<string> lsItems = new List<string>(aValues);
if (bSort) lsItems = Homer.LbcDialog.sortedIgnoringCase(lsItems);
List<int> lsChecked = new List<int>();
if (aSelect != null) foreach (int iAt in aSelect) if (iAt >= 0 && iAt < lsItems.Count) lsChecked.Add(iAt);
List<string> lsResult = new List<string>();
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle, ownerForm())) {
CheckedListBox clb = dlg.addCheckListBox(lsItems, lsChecked, null);
if (iIndex >= 0 && iIndex < clb.Items.Count) clb.SelectedIndex = iIndex;
if (!dlg.runOkCancel()) {
say("Cancel", true);
return new string[0];
}
for (int i = 0; i < clb.Items.Count; i++) if (clb.GetItemChecked(i)) lsResult.Add(clb.Items[i].ToString());
}
return lsResult.ToArray();
} // MultiCheckDialog method

// ---- special folder picker ----

[DllImport("shell32.dll", CharSet = CharSet.Unicode)]
private static extern int SHGetKnownFolderPath(
[MarshalAs(UnmanagedType.LPStruct)] Guid rfid, uint dwFlags, IntPtr hToken, out IntPtr ppszPath);

// The known folders, by their official identifier and the name Windows uses
// for each, with a qualifier added where two would otherwise read alike.
//
// WHY A LIST RATHER THAN AN ENUMERATION. This used to walk Shell.Application
// namespaces 0 to 99 and then the Environment.SpecialFolder enumeration, and
// take whatever names those gave. The two disagree about naming, so the list
// mixed "Documents" with "MyDocuments" and "CommonApplicationData"; it offered
// whatever numbered slots happened to exist on that machine; and it could not
// offer Downloads at all, because .NET's enumeration has no member for it.
//
// SHGetKnownFolderPath is the modern way and knows every one of these. A folder
// that does not exist on this machine is left out, so an old Windows shows a
// shorter list rather than broken entries.
//
// THE NAMES ARE UNIQUE, case insensitively, and the list is written already in
// the order it will be shown. "Documents" and "Documents, Public" sort next to
// each other and both begin with the word a person is looking for, which
// matters when the list is being read aloud or navigated by first letter.
private static readonly string[,] aKnownFolders = {
{"3D Objects", "31C0DD25-9439-4F12-BF41-7FF4EDA38722"},
{"Administrative Tools", "724EF170-A42D-4FEF-9F26-B60E846FBA4F"},
{"Administrative Tools, Common", "D0384E7D-BAC3-4797-8F14-CBA229B392B5"},
{"Application Data, Local", "F1B32785-6FBA-4FCF-9D55-7B8E7F157091"},
{"Application Data, LocalLow", "A520A1A4-1780-4FF6-BD18-167343C5AF16"},
{"Application Data, Roaming", "3EB685DB-65F9-4CF6-A03A-E3EF65729F3D"},
{"Common Files", "F7F1ED05-9F6D-47A2-AAAE-29D317C6F066"},
{"Common Files, 32-bit", "DE974D24-D9C6-4D3E-BF91-F4455120B917"},
{"Contacts", "56784854-C6CB-462B-8169-88E350ACB882"},
{"Desktop", "B4BFCC3A-DB2C-424C-B029-7FE99A87C641"},
{"Desktop, Public", "C4AA340D-F20F-4863-AFEF-F87EF2E6BA25"},
{"Documents", "FDD39AD0-238F-46AF-ADB4-6C85480369C7"},
{"Documents, Public", "ED4824AF-DCE4-45A8-81E2-FC7965083634"},
{"Downloads", "374DE290-123F-4565-9164-39C4925E467B"},
{"Downloads, Public", "3D644C9B-1FB8-4F30-9B45-F670235F79C0"},
{"Favorites", "1777F761-68AD-4D8A-87BD-30B759FA33DD"},
{"Fonts", "FD228CB7-AE11-4AE3-864C-16F3910AB8FE"},
{"History, Internet", "D9DC8A3B-B784-432E-A781-5A1130A75963"},
{"Links", "BFB9D5E0-C6A9-404C-B2B2-AE6DB6AF4968"},
{"Music", "4BD8D571-6D19-48D3-BE97-422220080E43"},
{"Music, Public", "3214FAB5-9757-4298-BB61-92A9DEAA44FF"},
{"Network Shortcuts", "C5ABBF53-E17F-4121-8900-86626FC2C973"},
{"OneDrive", "A52BBA46-E9E1-435F-B3D9-28DAA648C0F6"},
{"Pictures", "33E28130-4E1E-4676-835A-98395C3BC3BB"},
{"Pictures, Public", "B6EBFB86-6907-413C-9AF7-4FC2ABF07CC5"},
{"Printer Shortcuts", "9274BD8D-CFD1-41C3-B35E-B13F55A758F4"},
{"Program Data", "62AB5D82-FDC1-4DC3-A9DD-070D1D495D97"},
{"Program Files", "905E63B6-C1BF-494E-B29C-65B732D3D21A"},
{"Program Files, 32-bit", "7C5A40EF-A0FB-4BFC-874A-C0F2E0B9FA8E"},
{"Programs, Start Menu", "A77F5D77-2E2B-44C3-A6A2-ABA601054A51"},
{"Programs, Start Menu, Common", "0139D44E-6AFE-49F2-8690-3DAFCAE6FFB8"},
{"Public", "DFDF76A2-C82A-4D63-906A-5644AC457385"},
{"Quick Launch", "52A4F021-7B75-48A9-9F6B-4B87A210BC8F"},
{"Recent Items", "AE50C081-EBD2-438A-8655-8A092E34987A"},
{"Saved Games", "4C5C32FF-BB9D-43B0-B5B4-2D72E54EAAA4"},
{"Searches", "7D1D3A04-DEBB-4115-95CF-2F29DA2920DA"},
{"Send To", "8983036C-27C0-404B-8F08-102D10DCFD74"},
{"Start Menu", "625B53C3-AB48-4EC1-BA1F-A1EF4146FC19"},
{"Start Menu, Common", "A4115719-D62E-491D-AA7C-E74B8BE3B067"},
{"Startup", "B97D20BB-F46A-4C97-BA10-5E3608430854"},
{"Startup, Common", "82A5EA35-D9CD-47C5-9629-E15D2F714E6E"},
{"System32", "1AC14E77-02E7-4E5D-B744-2EB1AE5198B7"},
{"System32, 32-bit", "D65231B0-B2F1-4857-A4CE-A8E7C6EA7D27"},
{"Templates", "A63293E8-664E-48DB-A079-DF759E0509F7"},
{"Templates, Common", "B94237E7-57AC-4347-9151-B08C6C32D1F7"},
{"Temporary Internet Files", "352481E8-33BE-4251-BA85-6007CAEDCF9D"},
{"User Profile", "5E6C858F-0E22-4760-9AFE-EA3317B67173"},
{"Videos", "18989B1D-99B5-455B-841C-AB7C74E4DDFC"},
{"Videos, Public", "2400183A-6185-49FB-A2D8-4A392A602BA3"},
{"Windows", "F38BF404-1D43-42F2-9305-67DE0B28FC23"},
};

public static string pickSpecialFolder() {
List<string> lsNames = new List<string>();
List<string> lsPaths = new List<string>();
List<string> lsSeen = new List<string>();

for (int i = 0; i < aKnownFolders.GetLength(0); i++) {
string sPath = KnownFolderPath(aKnownFolders[i, 1]);
if (sPath.Length == 0) continue;
if (!Directory.Exists(sPath)) continue;
// Several identifiers can point at one folder on some installations, and the
// same place twice under two names is a list nobody wants to read.
string sKey = sPath.ToLower().TrimEnd('\\');
if (lsSeen.Contains(sKey)) continue;
lsSeen.Add(sKey);
lsNames.Add(aKnownFolders[i, 0]);
lsPaths.Add(sPath);
}

// The temporary folder is not a known folder, and is worth having.
string sTemp = getTempFolder();
if (sTemp.Length > 0 && Directory.Exists(sTemp)
&& !lsSeen.Contains(sTemp.ToLower().TrimEnd('\\'))) {
lsNames.Add("Temporary Files");
lsPaths.Add(sTemp);
}

if (lsNames.Count == 0) return "";
string[] aNames = lsNames.ToArray();
string[] aPaths = lsPaths.ToArray();
// Sorted by the dialog, which does it case insensitively.
bool bSorted = true;
// Its own title, so its remembered choice is not the window list's ("Pick" serves that too).
// Shift+F1 on a folder's name says where it is and what it holds (kit 1.436.0).
string sName = listDialog("Special Folder", "", aNames, bSorted, 0, delegate(string sItem) {
int iAt = Array.IndexOf(aNames, sItem);
if (iAt < 0) return "";
string sAbout = Homer.LbcHints.pathHint(aPaths[iAt]);
return aPaths[iAt] + (sAbout.Length > 0 ? ", " + char.ToLowerInvariant(sAbout[0]) + sAbout.Substring(1) : ".");
});
if (sName.Length == 0) return "";
int iName = Array.IndexOf(aNames, sName);
if (iName < 0) return "";
return aPaths[iName];
} // PickSpecialFolder method

private static string KnownFolderPath(string sGuid) {
// The folder for one identifier, or an empty string when this Windows has no
// such folder. Never throws: an unknown identifier on an older Windows is an
// ordinary outcome, not a fault.
IntPtr pPath = IntPtr.Zero;
try {
if (SHGetKnownFolderPath(new Guid(sGuid), 0, IntPtr.Zero, out pPath) != 0) return "";
return Marshal.PtrToStringUni(pPath);
}
catch (Exception) {
return "";
}
finally {
if (pPath != IntPtr.Zero) Marshal.FreeCoTaskMem(pPath);
}
} // KnownFolderPath method

// ---- directory dialog (FileDir-specific: Current/Recent/Quick/Special) ----

// sTypedFile: when the last directoryDialog was answered with the path of a file, that file; "" otherwise (kit 1.270.0,
// 22 November 2026). The dialog returns the file's folder, and a program that opens or goes to it can then land on
// the file, as FileDir does.
public static string sTypedFile = "";

public static string directoryDialog(string sTitle, string sLabel, string sValue) {
sTypedFile = "";
// A folder: typed, browsed for, or picked from the folders open now, the
// folders visited recently, the Quick folders, or the special folders. Built
// on the kit's LbcDialog with runPlain, because five of its buttons do work and
// leave the dialog open rather than closing it.
//
// Behaviour kept exactly: the typed box completes folder names; OK on a UNC
// path offers to map it to a free drive letter; OK on a folder that does not
// exist offers to create it; OK on nothing leaves the dialog open. Returns the
// folder, or "" when cancelled.
string sResult = "";
using (Homer.LbcDialog dlg = new Homer.LbcDialog(sTitle, ownerForm())) {
TextBox txt = dlg.addInputBox(fieldLabel(sLabel), sValue ?? "", null);
// A PLAIN EDIT BOX (6 November 2026). Folder-name autocomplete made the box behave like a combo box with JAWS, and
// typing C or C: in Unarchive To was lost; every other Lbc text box types normally. Browse, Current, Recent, Quick
// and Special still pick a folder.

dlg.addBand();
Button btnBrowse = dlg.addButton("&Browse", "Browse for the folder in the Windows folder picker");
Button btnCurrent = dlg.addButton("&Current", "Pick from the folders open now");
Button btnRecent = dlg.addButton("&Recent", "Pick from the folders visited recently");
Button btnQuick = dlg.addButton("&Quick", "Pick from the Quick folders");
Button btnSpecial = dlg.addButton("&Special", "Pick a special folder, such as Documents or Downloads");
dlg.endBand();

dlg.addBand();
Button btnOK = dlg.addButton("OK");
Button btnCancel = dlg.addButton("Cancel");
dlg.endBand();

btnBrowse.Click += delegate(object o, EventArgs e) {
string sPicked = folderBrowseDialog("", txt.Text.Trim().Length > 0 ? txt.Text.Trim() : sValue, false);
if (sPicked.Length > 0) txt.Text = sPicked;
txt.Select();
};
btnCurrent.Click += delegate(object o, EventArgs e) {
List<string> lsDirs = new List<string>();
if (oMainForm != null) foreach (Form child in oMainForm.MdiChildren) if (Directory.Exists(child.Text)) lsDirs.Add(child.Text);
string sDir = pickFolder(lsDirs);
if (sDir.Length == 0) return;
sResult = sDir;
dlg.close();
};
btnRecent.Click += delegate(object o, EventArgs e) {
string sDir = pickFolder(fRecentFolders == null ? new List<string>() : new List<string>(fRecentFolders()));
if (sDir.Length == 0) return;
sResult = sDir;
dlg.close();
};
btnQuick.Click += delegate(object o, EventArgs e) {
List<string> lsDirs = new List<string>();
try {
string sQuickDir = Path.GetFullPath(Homer.Paths.localAppData() + "\\" + Application.ProductName + "\\Quick");
foreach (string sLink in Directory.GetFiles(sQuickDir, "*.lnk")) {
object oLink = createObject("WScript.Shell");
oLink = callMethod(oLink, "CreateShortcut", new object[] {sLink});
string sDir = (string) getProperty(oLink, "TargetPath");
if (Directory.Exists(sDir)) lsDirs.Add(sDir);
}
}
catch (Exception) {}
string sPicked = pickFolder(lsDirs);
if (sPicked.Length == 0) return;
sResult = sPicked;
dlg.close();
};
btnSpecial.Click += delegate(object o, EventArgs e) {
string sDir = pickSpecialFolder();
if (sDir.Length == 0) return;
sResult = sDir;
dlg.close();
};
btnOK.Click += delegate(object o, EventArgs e) {
// ANY PATH AS PEOPLE HAVE IT (22 November 2026, Jamal's request): a file: url from a browser, forward slashes,
// quotes from Explorer's Copy as Path and %variables% all become a Windows path, through Util.localPath.
string sTyped = Util.localPath(txt.Text);
sTypedFile = "";
// A FILE'S PATH MEANS ITS FOLDER: the folder is returned, and the file, when it exists, is kept in sTypedFile so the
// program can put the focus on it. A path whose last part has an extension and whose folder exists is taken as a
// file too, even when the file is gone, rather than offering to create a folder named like a file.
if (sTyped != "" && !Directory.Exists(sTyped)) {
string sParent = "";
try { sParent = Path.GetDirectoryName(sTyped) ?? ""; } catch (Exception) { sParent = ""; }
if (sParent.Length > 0 && Directory.Exists(sParent) && (File.Exists(sTyped) || Path.HasExtension(sTyped))) {
if (File.Exists(sTyped)) sTypedFile = sTyped;
sTyped = sParent;
}
}
if (sTyped != "" && !Directory.Exists(sTyped)) {
if (sTyped.StartsWith(@"\\")) {
string sUnmapped = "A B C D E F G H I J K L M N O P Q R S T U V W X Y Z ";
foreach (DriveInfo d in DriveInfo.GetDrives()) sUnmapped = sUnmapped.Replace(d.Name.Substring(0, 1) + " ", "");
string sDrive = listDialog("Pick Drive to Map", "", sUnmapped.Trim().Split(' '), true, 0);
if (sDrive.Length == 0) return;
try { if (fMapDrive == null) show("Mapping a network drive is not available here.", "Map Drive"); else fMapDrive(sDrive, sTyped); }
catch (Exception ex) { show(ex.Message, "Error"); }
}
else if (confirmDialog("Confirm", "Cannot find folder " + sTyped + "\nCreate it?", "Y") == "Y") {
try { new DirectoryInfo(sTyped).Create(); }
catch (Exception ex) { show(ex.Message, "Error"); }
}
}
if (Directory.Exists(sTyped)) {
sResult = sTyped;
dlg.close();
}
else {
txt.SelectAll();
txt.Select();
}
};
btnCancel.Click += delegate(object o, EventArgs e) {
say("Cancel", true);
sResult = "";
dlg.close();
};
dlg.runPlain(btnOK, btnCancel);
}
return sResult;
} // DirectoryDialog method

// pickFolder: choose one folder from a list, shown by its own name -- or by its
// full path for a drive root, whose name would be empty. "" when cancelled or
// when there is nothing to choose from.
private static string pickFolder(List<string> lsDirs) {
if (lsDirs == null || lsDirs.Count == 0) return "";
List<string> lsNames = new List<string>();
foreach (string sDir in lsDirs) lsNames.Add(sDir.EndsWith(@":\") ? sDir : Path.GetFileName(sDir));
string sName = listDialog("Pick", "", lsNames.ToArray(), true, 0);
if (sName.Length == 0) return "";
int iAt = lsNames.IndexOf(sName);
return (iAt >= 0) ? lsDirs[iAt] : "";
} // pickFolder method

}

// FIELD AND RECORD SEPARATORS FOR ROWS OF TEXT (kit 1.364.0, 3 December 2026).
//
// Copying records to the clipboard and writing them to a plain text file need a field separator and a record
// separator. Jamal asked for the best pair, judged by Homer's habit of verbatim text with nothing escaped -- inix's
// way -- for values that may hold several lines, Markdown, urls and Say commands. The choices compared:
//
//   Comma and newline (CSV, RFC 4180): commas fill prose and urls, so values are quoted and quotes doubled. Escaping.
//   Tab and newline (TSV): what spreadsheets, Word tables and editors paste best, and a tab is almost never typed in
//     a value. But IANA's TSV allows no tab or line break inside a value, so a note of two lines breaks the row;
//     DbDo used to put a literal \n in its place, which changed the text.
//   Pipe and newline: pipes are Markdown's table cells, and still no line breaks.
//   Visible symbols such as the Unicode pictures of the separators (U+241F, U+241E, as USV does): printable, so they
//     can be typed into data, and screen readers name them oddly.
//   The ASCII separators, Unit Separator (31, U+001F) between fields and Record Separator (30, U+001E) between
//     records: made for exactly this in 1963, never typed in text, so any value -- tabs, line breaks, Markdown, a url,
//     a Say command -- goes in verbatim, with nothing escaped. Their cost: they are invisible, and a spreadsheet does
//     not split on them.
//
// THE CONCLUSION, INIX'S OWN: a default that suits most data, and an automatic fallback, as an inix list switches from
// the ` fence to the triple quote when an item holds a `. The defaults are Tab between fields and a line break between
// records, because most values are one line and that is what other programs paste. When any value holds the field
// separator or a line break the records would split on, the whole copy uses the ASCII pair instead -- each Record
// Separator followed by a line break, so each record still starts a line in an editor -- and nothing is escaped or
// changed. split() reads either form: text holding a Unit or Record Separator is read by them, other text by the
// separators given. Both are settings an app offers (DbDo: FieldSeparator and RecordSeparator in [General], Edit
// Settings); fromName takes a name from aNames or any literal text.
//
// THE FORM FEED BETWEEN RECORDS (kit 1.469.53, 19 December 2026; Jamal asked for the pros and cons of the vertical tab
// between fields and the form feed between records, then for the recommendation Homer-wide). The fallback now puts a
// form feed and a line break between records -- the section break EdSharp's Control+PageDown and Control+PageUp
// already move by, so a copied record is a section there -- and keeps the unit separator between fields. The vertical
// tab was not chosen: Word writes it for a manual line break (Shift+Enter), so text pasted from Word could split a
// field without a word said. A value that itself holds a form feed (Word writes one for a page break) makes that copy
// use the record separator instead, so nothing is ever split or changed. split() reads all three forms, and
// "Form feed" is a choice for the record separator setting. Neither control character survives XML, so .docx, .xlsx
// and .htm conversions are never handed this text; .csv and .tsv keep RFC 4180.
public static class Delimited
{
    public const string sUnitSeparator = "\u001F";
    public const string sRecordSeparator = "\u001E";
    public const string sFormFeedRecord = "\f\r\n";
    public static readonly string[] aNames = { "Tab", "Newline", "Blank line", "Form feed", "Unit separator", "Record separator", "Pipe", "Comma", "Semicolon" };

    // fromName: the separator a setting names; a value not in aNames is taken literally, \t and \n spelled as such.
    public static string fromName(string sName, string sDefault)
    {
        string sTrim = (sName ?? "").Trim();
        if (sTrim.Length == 0) return sDefault;
        switch (sTrim.ToLowerInvariant().Replace(" ", "").Replace("-", ""))
        {
            case "tab": return "\t";
            case "newline": case "linebreak": case "crlf": return "\r\n";
            case "blankline": return "\r\n\r\n";
            case "formfeed": case "ff": case "pagebreak": return sFormFeedRecord;
            case "unitseparator": case "us": return sUnitSeparator;
            case "recordseparator": case "rs": return sRecordSeparator + "\r\n";
            case "pipe": return "|";
            case "comma": return ",";
            case "semicolon": return ";";
        }
        return sTrim.Replace("\\t", "\t").Replace("\\n", "\r\n");
    }

    // nameOf: the name a separator is shown by, for a setting's box and for speech.
    public static string nameOf(string sSeparator)
    {
        foreach (string sName in aNames) if (fromName(sName, null) == sSeparator) return sName;
        return sSeparator ?? "";
    }

    private static string lf(string s) { return (s ?? "").Replace("\r\n", "\n").Replace("\r", "\n"); }

    // collides: true when a value cannot be written verbatim between these separators.
    private static bool collides(string sValue, string sField, string sRecord)
    {
        string sValueLf = lf(sValue), sRecordLf = lf(sRecord), sFieldLf = lf(sField);
        if (sFieldLf.Length > 0 && sValueLf.Contains(sFieldLf)) return true;
        if (sRecordLf == "\n" && sValueLf.Contains("\n")) return true;
        if (sRecordLf.Length > 0 && sValueLf.Contains(sRecordLf.Trim('\n').Length > 0 ? sRecordLf.Trim('\n') : sRecordLf)) return true;
        if (sRecordLf.StartsWith("\n") && (sValueLf.StartsWith("\n") || sValueLf.EndsWith("\n"))) return true;
        return false;
    }

    // join: rows of values as one text. bFellBack is true when a value held a separator, so the ASCII pair was used.
    // A value holding a Unit or Record Separator itself -- control characters no one types -- has it made a space,
    // the one change ever made, and counted in iChanged.
    public static string join(IList<IList<string>> lRows, string sField, string sRecord, out bool bFellBack, out int iChanged)
    {
        bFellBack = false;
        iChanged = 0;
        if (string.IsNullOrEmpty(sField)) sField = "\t";
        if (string.IsNullOrEmpty(sRecord)) sRecord = "\r\n";
        foreach (IList<string> lRow in lRows)
        {
            foreach (string sValue in lRow)
                if (sValue != null && collides(sValue, lRow.Count > 1 ? sField : "", sRecord)) { bFellBack = true; break; }
            if (bFellBack) break;
        }
        // The form feed between records, unless a value holds one; then the record separator, as before.
        bool bValueHasFormFeed = false;
        if (bFellBack)
            foreach (IList<string> lRow in lRows)
                foreach (string sValue in lRow)
                    if (sValue != null && sValue.IndexOf('\f') >= 0) bValueHasFormFeed = true;
        string sUseField = bFellBack ? sUnitSeparator : sField;
        string sUseRecord = bFellBack ? (bValueHasFormFeed ? sRecordSeparator + "\r\n" : sFormFeedRecord) : sRecord;
        StringBuilder sb = new StringBuilder();
        for (int iRow = 0; iRow < lRows.Count; iRow++)
        {
            if (iRow > 0) sb.Append(sUseRecord);
            IList<string> lRow = lRows[iRow];
            for (int iCol = 0; iCol < lRow.Count; iCol++)
            {
                if (iCol > 0) sb.Append(sUseField);
                string sValue = lRow[iCol] ?? "";
                if (sValue.IndexOf('\u001F') >= 0 || sValue.IndexOf('\u001E') >= 0)
                {
                    iChanged++;
                    sValue = sValue.Replace('\u001F', ' ').Replace('\u001E', ' ');
                }
                if (bFellBack) sValue = sValue.Replace("\r\n", "\n").Replace("\r", "\n").Replace("\n", "\r\n");
                sb.Append(sValue);
            }
        }
        return sb.ToString();
    }

    public static string join(IList<IList<string>> lRows, string sField, string sRecord, out bool bFellBack)
    {
        int iChanged;
        return join(lRows, sField, sRecord, out bFellBack, out iChanged);
    }

    // split: text back into rows. Text holding a Unit or Record Separator is read by them, whatever is passed;
    // otherwise by sField and sRecord. A last empty record, from a trailing separator, is dropped.
    public static List<List<string>> split(string sText, string sField, string sRecord)
    {
        List<List<string>> lRows = new List<List<string>>();
        string sAll = sText ?? "";
        if (sAll.StartsWith("﻿")) sAll = sAll.Substring(1);
        string[] aRecords;
        string sSplitField;
        // ASCII FORM: a unit or record separator anywhere, or a form feed in text without the field separator given
        // (text with tabs and a stray page break from Word is still read by the separators given).
        string sFieldGiven = lf(string.IsNullOrEmpty(sField) ? "\t" : sField);
        bool bAscii = sAll.IndexOf('\u001E') >= 0 || sAll.IndexOf('\u001F') >= 0
            || (sAll.IndexOf('\f') >= 0 && lf(sAll).IndexOf(sFieldGiven) < 0);
        if (bAscii)
        {
            aRecords = sAll.IndexOf('\u001E') >= 0 ? sAll.Split('\u001E') : sAll.Split('\f');
            for (int i = 1; i < aRecords.Length; i++)
            {
                if (aRecords[i].StartsWith("\r\n")) aRecords[i] = aRecords[i].Substring(2);
                else if (aRecords[i].StartsWith("\n")) aRecords[i] = aRecords[i].Substring(1);
            }
            sSplitField = sUnitSeparator;
        }
        else
        {
            string sRecordLf = lf(string.IsNullOrEmpty(sRecord) ? "\r\n" : sRecord);
            aRecords = lf(sAll).Split(new string[] { sRecordLf }, StringSplitOptions.None);
            sSplitField = string.IsNullOrEmpty(sField) ? "\t" : lf(sField);
        }
        foreach (string sRec in aRecords)
            lRows.Add(new List<string>(sRec.Split(new string[] { sSplitField }, StringSplitOptions.None)));
        while (lRows.Count > 0 && lRows[lRows.Count - 1].Count == 1 && lRows[lRows.Count - 1][0].Trim().Length == 0)
            lRows.RemoveAt(lRows.Count - 1);
        return lRows;
    }

    // fellBackWords: the sentence an app says after a copy that fell back, the same in every app.
    public static string fellBackWords()
    {
        return "Some values hold tabs or line breaks, so they are kept whole, with the unit separator between values and a form feed between records.";
    }
}

} // namespace Homer (Lbc.cs)
