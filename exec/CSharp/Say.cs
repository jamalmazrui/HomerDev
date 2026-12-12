// Say.cs (speech subsystem: Say + UIA notification support) -- portable, reusable across EdSharp, DbDuo, and other C#
// projects. Say.sayForced dispatches JAWS COM -> NVDA controller client -> native UIA notification. attach(Form) once at startup. No app dependencies.
// Namespace Homer is the shared toolkit namespace; reference it with
// `using Homer;`. To reuse elsewhere, copy this file as-is.

using System.Windows.Automation.Provider;
using Microsoft.Win32;
// ASSEMBLIES: the System.Speech.dll the build script locates by full path, and
// UIAutomationProvider.dll with UIAutomationTypes.dll for the Narrator route.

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

public static class Say
{
    private static Label lbl;
    // Form reference saved at attach time so the pure-UIA path can
    // raise notifications from the form's AccessibleObject rather
    // than the 1x1 Label's. Narrator is particular about
    // notification source: it tends to honor notifications from
    // a top-level window's AccessibleObject and ignore them from
    // marginal hidden controls. JAWS and NVDA are more permissive
    // and pick up either source.
    private static Form frmOwner;

    // Reflection cache for AccessibleObject.RaiseAutomationNotification
    // was removed in v1.0.87 when the UIA path switched to native
    // P/Invoke against UIAutomationCore.dll. See dispatchNativeUia
    // Notification and the NotificationHostControl / AnnouncerProvider
    // classes below.

    // Attach the live region to a form. Called once during form
    // construction. The Label is a real on-screen control with
    // LiveSetting=Polite; WinForms automatically raises the UIA
    // LiveRegionChanged event when the Label's Text changes,
    // which JAWS, NVDA, and Narrator all listen for.
    //
    // Placement: 1x1 at the form origin (0, 0). The Label sits
    // tucked under the MenuStrip so it is visually unnoticeable
    // to sighted users, but stays inside the form's client area,
    // which guarantees it participates in the UIA tree. (A
    // far-off-screen Location can sometimes be pruned from the
    // tree by WinForms.)
    public static void attach(Form frm)
    {
        if (lbl != null) return;
        frmOwner = frm;
        lbl = new Label();
        lbl.AutoSize = false;
        lbl.Size = new Size(1, 1);
        lbl.Location = new Point(0, 0);
        lbl.TabStop = false;
        lbl.Visible = true;
        lbl.Text = "";
        lbl.AccessibleName = "";
        lbl.AccessibleRole = AccessibleRole.StaticText;
        // Live region turned OFF.  The announcement is made solely by the UIA
        // Notification event (see sayViaUia).  Leaving this Assertive meant any
        // change to the label's Text raised LiveRegionChanged as well, so one
        // message produced two UIA events and a UIA-listening reader spoke it
        // twice.  The label is kept only as the element the notification is
        // raised against.
        lbl.LiveSetting = System.Windows.Forms.Automation.AutomationLiveSetting.Off;
        frm.Controls.Add(lbl);
        // Force the handle to be created so the AccessibleObject
        // is wired up before the first say() call. Without this,
        // the very first announcement can race ahead of UIA tree
        // initialization and be missed.
        IntPtr hForce = lbl.Handle;
    }

    // Push a string to the live region. The Label's Text change
    // auto-raises the UIA LiveRegionChanged event (because
    // LiveSetting was set to Polite at attach time), and we also
    // fire the UIA Notification event by reflection as a belt-
    // and-suspenders fallback. If the live region was never
    // attached (e.g., CLI-only mode), the call is silently
    // ignored.
    //
    // The say() pipeline. Determines which screen reader is
    // currently running and speaks through that reader's own
    // API so the speech uses the user's configured voice and
    // verbosity. No SAPI fallback -- if no screen reader is
    // running, no speech happens. Per-reader paths:
    //
    //   1. JAWS:     FreedomSci.JawsApi COM object's SayString.
    //                Detection: FindWindow("JFWUI2"), which is
    //                JAWS's top-level UI window class. Avoids the
    //                cost of creating the COM object just to test.
    //
    //   2. NVDA:     nvdaControllerClient.dll P/Invoke. The DLL
    //                must be shipped alongside DbDo.exe. NVDA
    //                does NOT expose a COM API; the controller
    //                client is the documented IPC channel.
    //                Detection: nvdaController_testIfRunning()
    //                returns 0 when NVDA is running.
    //
    //   3. Narrator: UIA Notification event via
    //                AccessibleObject.RaiseAutomationNotification.
    //                Narrator does not have a per-app API; it
    //                listens to UIA events. RaiseAutomationNotification
    //                is the documented "announce this text now"
    //                event. Also reaches NVDA and JAWS in their
    //                UIA-enabled modes, but we already covered
    //                those by direct API, so this is effectively
    //                the Narrator path.
    //                Detection: SystemParametersInfo SPI_GETSCREENREADER
    //                returns true when any screen reader is
    //                running. We use this only as a "does anything
    //                care?" hint -- the Notification event is
    //                cheap to fire whether or not Narrator is on.
    //
    // The Label-based live-region path that previous versions
    // used (Label.LiveSetting=Assertive) is preserved as part of
    // the Narrator path because some configurations of NVDA and
    // JAWS in UIA-only mode listen for LiveRegionChanged in
    // addition to / instead of their direct APIs.
    //
    // Priority order: if JAWS is detected, JAWS speaks and we
    // stop (we don't want JAWS to also receive a UIA Notification
    // and speak twice). Same for NVDA. Otherwise UIA Notification
    // fires for Narrator (and any other UIA-listening reader).
    // onSpoken: where each utterance is logged. A runtime log that records what
    // the program said, as well as what the user pressed, is the program's own
    // half of the story; the screen reader's speech history is the other half.
    // Set it to the app's log writer. Unset, the kit's Log is used.
    public static Action<string> onSpoken = null;

    // noteUnspoken: a message an app chose not to speak -- its window not in front, say -- written to the runtime log
    // with the reason, so the log holds everything the app would have said (10 November 2026). It replaces the
    // speech.log EdSharp and FileDir kept for what they did not speak.
    public static void noteUnspoken(string sText, string sWhy)
    {
        logSpoken(sText ?? "", " (not spoken: " + sWhy + ")");
    }

    // sayFromWorker (kit 1.342.0, 30 November 2026): speech from a thread other than the window's, for progress said
    // while the window's thread is busy -- SpokenWait's ticks while DbDo's grid loads a table of documents. The JAWS API
    // object Say keeps was made on the window's thread, and a call through it from another thread waits for that thread,
    // which is the one that is busy, so this thread makes and keeps its own. NVDA's controller client is a plain DLL call
    // and needs nothing more. Narrator and SAPI are not used here: a tick is a courtesy, never worth a risk to the work.
    [ThreadStatic] private static object oWorkerJawsApi;

    public static void sayFromWorker(string sText)
    {
        if (string.IsNullOrEmpty(sText)) return;
        logSpoken(sText, " (from a waiting thread)");
        try
        {
            if (isJawsRunning())
            {
                if (oWorkerJawsApi == null)
                {
                    Type comType = Type.GetTypeFromProgID("FreedomSci.JawsApi");
                    if (comType != null) oWorkerJawsApi = Activator.CreateInstance(comType);
                }
                if (oWorkerJawsApi != null) { dynamic oJaws = oWorkerJawsApi; oJaws.SayString(sText, false); return; }
            }
            if (isNvdaRunning()) nvdaController_speakText(sText);
        }
        catch (Exception) { oWorkerJawsApi = null; }
    }

    // releaseWorkerSpeech: lets go of this thread's JAWS API object; SpokenWait calls it as its thread ends.
    public static void releaseWorkerSpeech()
    {
        try { if (oWorkerJawsApi != null) Marshal.FinalReleaseComObject(oWorkerJawsApi); } catch (Exception) { }
        oWorkerJawsApi = null;
    }

    private static void logSpoken(string sText, string sHow)
    {
        try
        {
            string sLine = "say" + sHow + ": " + sText;
            if (onSpoken != null) onSpoken(sLine); else Log.line(sLine);
        }
        catch (Exception) { }
    }

    // ---- NOT TWICE: the shared guard against repeated speech ----
    //
    // Two things have made Homer programs say the same thing twice, over and
    // over, for years:
    //
    //   1. An accessible name set to words the control already carries -- its
    //      caption, or the label beside it. That is a mistake in the app, and
    //      no guard here can undo it; Lbc no longer does it and the app audits
    //      check for it.
    //   2. Direct speech that says what the screen reader is about to say
    //      anyway: the window title as a dialog opens, the name of the control
    //      that just took focus, or the same sentence twice in a breath.
    //
    // This guard handles the second. A line is dropped when it repeats the last
    // line within a second and a half, or when it is the title of the window in
    // front or the name of the control with focus. Both are things the reader
    // announces on its own.
    //
    // sayForced is never guarded: a toggle that answers "Marked" twice running
    // is answering a question each time, and silence there would be a bug.
    // Anything dropped is logged, so a missing announcement can be traced.
    public static int guardMillis = 1500;
    private static string sLastGuarded = "";
    private static long iLastGuardedTicks = 0;

    private static string flatten(string sText)
    {
        if (sText == null) return "";
        System.Text.StringBuilder sb = new System.Text.StringBuilder();
        foreach (char c in sText) if (char.IsLetterOrDigit(c)) sb.Append(char.ToLowerInvariant(c));
        return sb.ToString();
    }

    private static string focusWords()
    {
        try
        {
            Form oForm = Form.ActiveForm;
            if (oForm == null) return "";
            Control oFocused = oForm.ActiveControl;
            string sName = "";
            if (oFocused != null)
            {
                sName = oFocused.AccessibleName;
                if (string.IsNullOrEmpty(sName)) sName = oFocused.Text;
            }
            return (oForm.Text ?? "") + "\u0001" + (sName ?? "");
        }
        catch (Exception) { return ""; }
    }

    private static bool alreadySaid(string sText)
    {
        string sFlat = flatten(sText);
        if (sFlat.Length == 0) return false;
        long iNow = DateTime.UtcNow.Ticks / TimeSpan.TicksPerMillisecond;
        if (sFlat == sLastGuarded && (iNow - iLastGuardedTicks) < guardMillis)
        {
            logSpoken(sText, " (dropped: the same line a moment ago)");
            return true;
        }
        foreach (string sPart in focusWords().Split('\u0001'))
        {
            if (sPart.Length == 0) continue;
            if (flatten(sPart) == sFlat)
            {
                logSpoken(sText, " (dropped: the screen reader says this itself)");
                return true;
            }
        }
        sLastGuarded = sFlat;
        iLastGuardedTicks = iNow;
        return false;
    }

    // iKeyPresses: how many times in a row the last key was pressed, as KeyMap counted it; 1 when no KeyMap runs.
    public static int iKeyPresses = 1;
    public static int iKeyPressTick = 0;   // when it was counted; a count older than 2 seconds no longer applies

    // spelledText: each character with a space after it, "space" for a space -- the same as KeyMap.spelled.
    public static string spelledText(string sText)
    {
        if (string.IsNullOrEmpty(sText)) return "";
        StringBuilder sb = new StringBuilder();
        foreach (char ch in sText)
        {
            if (ch == '\r') continue;
            if (ch == ' ' || ch == '\t' || ch == '\n') sb.Append("space ");
            else { sb.Append(ch); sb.Append(' '); }
        }
        return sb.ToString().TrimEnd();
    }

    public static void say(string sText)
    {
        // A SECOND PRESS SPELLS WHAT THE FIRST SAID (kit 1.178.0, 9 November 2026). A Say command that speaks its
        // answer directly -- "filter: none", "bookmark: none" -- said the same line again on a quick second press, and
        // the guard against repeats dropped it, so the second press was silent. When the key was pressed twice and the
        // line repeats, its value is spelled instead, as KeyMap.answer does for the commands that go through it.
        // Say knows nothing of KeyMap, so it compiles alone, as the conversion classes and the template app compile it:
        // KeyMap.notePress sets iKeyPresses as it counts each press (kit 1.179.0).
        if (iKeyPresses == 2 && unchecked(Environment.TickCount - iKeyPressTick) <= 2000
            && !string.IsNullOrEmpty(sText) && flatten(sText) == sLastGuarded) {
            string sValue = sText;
            int iColon = sValue.IndexOf(": ");
            if (iColon > 0) sValue = sValue.Substring(iColon + 2);
            if (sValue.Length <= 40) { sayForced(spelledText(sValue)); return; }
            // A LONG LINE PRESSED TWICE IS SAID AGAIN, NOT DROPPED (kit 1.313.0, 28 November 2026). DbDo's Row Header,
            // a title and an author, was silent on its second press: too long to spell, and the guard against repeats
            // took it for an echo. A deliberate second press always gets an answer.
            sayForced(sText);
            return;
        }
        if (alreadySaid(sText)) return;
        // NO EXTRA-SPEECH SWITCH (10 November 2026, Jamal's ruling): every message a Homer app speaks was chosen for
        // the app, the screen reader and Windows together, and kept short, so none is optional; the switch is gone.
        sayForced(sText);
    }

    // sayForced: bypass the Extra-Speech gate. Used for two
    // narrow purposes: the Toggle-Extra-Speech command's own
    // confirmation (so the user hears "extra speech off" when
    // turning it off), and the Test-Reader command (which must
    // produce speech to be diagnostic).
    public static void sayForced(string sText)
    {
        string sNew = sText ?? "";
        logSpoken(sNew, "");
        if (isJawsRunning() && jawsSay(sNew)) { sLastPath = "JAWS COM"; return; }
        if (isNvdaRunning() && nvdaSay(sNew)) { sLastPath = "NVDA controller client"; return; }
        // Fall through to the UIA path for Narrator and any
        // unrecognized UIA-aware reader. Also useful as a debug
        // signal: if you have a screen reader running that's
        // detectable via SPI_GETSCREENREADER but not JAWS or
        // NVDA, this is the path that reaches it.
        sayViaUia(sNew);
        sLastPath = "UIA Notification + LiveRegionChanged (Narrator and others)";
        // Optional SAPI backup (off by default; see bUseSapiAsBackup). Speaks
        // only when no screen reader is detected, so it never doubles a live
        // reader and gives audible output where a bare UIA Notification would
        // be silent. This is SayIt's UseSAPIAsBackup behavior, modernized.
        if (bUseSapiAsBackup && !isJawsRunning() && !isNvdaRunning() && !isAnyScreenReaderActive())
            if (sapiSay(sNew)) sLastPath = "SAPI backup (no screen reader detected)";
    }

    // sayParts: speak each unit as its OWN direct-speech message
    // rather than concatenating into one run-on string. Both JAWS
    // (SayString flush=false) and the NVDA controller client queue
    // successive messages, so the units come out in order with a
    // natural pause between them, which is markedly more
    // intelligible. Each unit passes through the same Extra-Speech
    // gate as say(); empty units are skipped so a missing piece
    // doesn't leave a dead pause. This is the preferred way to
    // voice any announcement built of logical units -- a cell's
    // header / row / value, a list of columns, a column's values.
    // ONE UTTERANCE PER STRING. A reader gives each string it is handed its
    // own phrase, with its own start and end, and that is what makes three
    // facts sound like three facts. say(a, b, c) speaks a, then b, then c,
    // each through the reader separately; nothing is inserted between them,
    // so it costs no time. A single string is still one utterance. Prefer
    // this over joining the parts with commas: a comma is a pause the
    // synthesizer decides on, and it is not always heard.
    public static void say(params string[] aParts)
    {
        if (aParts == null) return;
        foreach (string sPart in aParts)
            if (!string.IsNullOrEmpty(sPart)) say(sPart);
    }

    public static void sayParts(IEnumerable<string> parts)
    {
        if (parts == null) return;
        foreach (string sPart in parts)
            if (!string.IsNullOrEmpty(sPart)) say(sPart);
    }

    public static void sayParts(params string[] aParts)
    {
        sayParts((IEnumerable<string>)aParts);
    }

    // sayForcedParts: sayParts, past the Extra Speech gate (kit 1.166.0). For
    // speech a person asked for, such as the Key Describer's answer, which must
    // be heard even with extra speech off. One utterance per non-empty string.
    public static void sayForcedParts(params string[] aParts)
    {
        if (aParts == null) return;
        foreach (string sPart in aParts)
            if (!string.IsNullOrEmpty(sPart)) sayForced(sPart);
    }


    // Optional SAPI text-to-speech backup, modeled on SayIt's UseSAPIAsBackup
    // property. Off by default, so the JAWS -> NVDA -> UIA cascade is exactly
    // as before. When true, sayForced falls back to SAPI.SPVoice only when no
    // screen reader is detected at all -- a guaranteed-audio last resort.
    public static bool bUseSapiAsBackup = false;

    // Records which path the most recent say() call used. The
    // Test-Reader command displays this so the user can confirm
    // whether they are hearing speech through the direct JAWS
    // COM call, the direct NVDA controller client, or the
    // generic UIA Notification fallback.
    private static string sLastPath = "(none yet)";
    public static string lastSpeechPath()
    {
        return sLastPath;
    }

    // Diagnostic snapshot of the speech pipeline. Returns a
    // multi-line string covering which readers are detected,
    // which DLL is loadable, and which path the most recent
    // say() used. Test-Reader presents this in a MessageBox.
    public static string speechDiagnostic()
    {
        StringBuilder sb = new StringBuilder();
        sb.AppendLine("Speech pipeline diagnostic");
        sb.AppendLine();
        sb.AppendLine("JAWS running (window class JFWUI2 found): " + (isJawsRunning() ? "yes" : "no"));
        sb.AppendLine("JAWS COM ProgID FreedomSci.JawsApi reachable: "
            + ((oJawsApi != null) ? "yes (cached)" : "(not yet probed or unavailable)"));
        sb.AppendLine();
        bool bNvdaDll = false;
        try { nvdaController_testIfRunning(); bNvdaDll = true; }
        catch (DllNotFoundException) { bNvdaDll = false; }
        catch { bNvdaDll = true; }
        sb.AppendLine("nvdaControllerClient.dll loadable: " + (bNvdaDll ? "yes" : "no (place nvdaControllerClient.dll beside the program to speak through NVDA)"));
        sb.AppendLine("NVDA running (controller client says so): " + (isNvdaRunning() ? "yes" : "no"));
        sb.AppendLine();
        // SystemParametersInfo SPI_GETSCREENREADER: a generic
        // "some screen reader is on" probe. Independent of JAWS
        // or NVDA detection.
        sb.AppendLine("Windows reports any screen reader active: " + (isAnyScreenReaderActive() ? "yes" : "no"));
        sb.AppendLine();
        sb.AppendLine("Most recent say() used path: " + sLastPath);
        return sb.ToString();
    }

    // speechFacts: the same checks as key and value pairs, for the log header.
    // The diagnostic above is text for a person; these are facts for a log,
    // named alike in every Homer program (1.43.21).
    public static List<KeyValuePair<string, string>> speechFacts()
    {
        List<KeyValuePair<string, string>> loFacts = new List<KeyValuePair<string, string>>();
        bool bNvdaDll = false;
        try { nvdaController_testIfRunning(); bNvdaDll = true; }
        catch (DllNotFoundException) { bNvdaDll = false; }
        catch { bNvdaDll = true; }
        loFacts.Add(new KeyValuePair<string, string>("jawsRunning", isJawsRunning() ? "yes" : "no"));
        loFacts.Add(new KeyValuePair<string, string>("nvdaClient", bNvdaDll ? "loaded" : "missing"));
        loFacts.Add(new KeyValuePair<string, string>("nvdaRunning", isNvdaRunning() ? "yes" : "no"));
        loFacts.Add(new KeyValuePair<string, string>("screenReaderFlag", isAnyScreenReaderActive() ? "yes" : "no"));
        return loFacts;
    }

    // SystemParametersInfo SPI_GETSCREENREADER (action 70).
    [DllImport("user32.dll", CharSet = CharSet.Auto)]
    private static extern bool SystemParametersInfo(int iAction, int iParam, ref bool bResult, int iUpdate);
    private const int SPI_GETSCREENREADER = 70;
    private static bool isAnyScreenReaderActive()
    {
        try
        {
            bool bActive = false;
            if (SystemParametersInfo(SPI_GETSCREENREADER, 0, ref bActive, 0))
                return bActive;
        }
        catch { }
        return false;
    }

    // ---- JAWS: detection + speak ----
    // JAWS exposes a top-level UI window of class "JFWUI2". This
    // is the cheap detection path -- FindWindow does not require
    // COM startup. (Creating FreedomSci.JawsApi when JAWS is not
    // running is slow and produces a misleading "succeeded but
    // nobody listening" object.)
    [DllImport("user32.dll", CharSet = CharSet.Auto)]
    private static extern IntPtr FindWindow(string sClass, string sTitle);
    private static bool isJawsRunning()
    {
        try { return FindWindow("JFWUI2", null) != IntPtr.Zero; }
        catch { return false; }
    }

    // Speak through JAWS. The COM object is cached after first
    // successful creation. If COM creation succeeds, we re-use
    // the object across calls; if SayString throws (JAWS
    // crashed or was closed mid-session), reset and let the
    // next call try again.
    private static object oJawsApi;
    private static object oSapiVoice;
    private static bool jawsSay(string sText) { return jawsSay(sText, true); }

    private static bool jawsSay(string sText, bool bBraille)
    {
        if (string.IsNullOrEmpty(sText)) return false;
        try
        {
            if (oJawsApi == null)
            {
                Type comType = Type.GetTypeFromProgID("FreedomSci.JawsApi");
                if (comType == null) return false;
                oJawsApi = Activator.CreateInstance(comType);
                if (oJawsApi == null) return false;
            }
            dynamic oJaws = oJawsApi;
            // SayString(text, flush). flush=false queues politely
            // rather than interrupting whatever JAWS is reading.
            object result = oJaws.SayString(sText, false);
            // WHAT IS SPOKEN IS ALSO BRAILLED (kit 1.92.3): JAWS's own BrailleMessage function, through the API's
            // RunFunction, flashes the message on the display for three seconds. Unconfirmed on every JAWS
            // version, so a failure here is ignored and never stops the speech.
            if (bBraille) try { oJaws.RunFunction("BrailleMessage(\"" + sText.Replace("\"", "'").Replace("\r", " ").Replace("\n", " ") + "\", 0, 3000)"); } catch { }
            return result != null && (bool)result;
        }
        catch
        {
            oJawsApi = null;
            return false;
        }
    }

    // ---- SAPI: guaranteed text-to-speech backup (optional) ----
    // Mirrors SayIt's SAPISay: late-bound SAPI.SPVoice, spoken
    // asynchronously (SVSFlagsAsync = 1) so it never blocks the UI
    // thread. Reached only when bUseSapiAsBackup is on and no screen
    // reader is present.
    private static bool sapiSay(string sText)
    {
        if (string.IsNullOrEmpty(sText)) return false;
        try
        {
            if (oSapiVoice == null)
            {
                Type comType = Type.GetTypeFromProgID("SAPI.SPVoice");
                if (comType == null) return false;
                oSapiVoice = Activator.CreateInstance(comType);
                if (oSapiVoice == null) return false;
            }
            dynamic oVoice = oSapiVoice;
            oVoice.Speak(sText, 1);
            return true;
        }
        catch
        {
            oSapiVoice = null;
            return false;
        }
    }

    // ---- NVDA: detection + speak ----
    // NVDA ships a Controller Client DLL with C-style exports.
    // Starting in NVDA 2026.1 the DLL is named simply
    // nvdaControllerClient.dll (no architecture suffix); earlier
    // releases shipped it as nvdaControllerClient64.dll for x64
    // hosts and nvdaControllerClient32.dll for x86. NVDA's own
    // current C# example uses the unsuffixed name and that is
    // what the DbDo build script downloads and bundles. Place
    // the DLL next to DbDo.exe and the DllImport finds it via
    // the standard Windows DLL search order. If the DLL is
    // missing, DllNotFoundException is caught silently and the
    // NVDA path is unavailable.
    //
    // testIfRunning returns 0 when NVDA is running, non-zero
    // otherwise (it's a Windows error code). speakText takes
    // a wide-char string and returns 0 on success.
    [DllImport("nvdaControllerClient.dll", CharSet = CharSet.Unicode, EntryPoint = "nvdaController_testIfRunning")]
    private static extern int nvdaController_testIfRunning();
    [DllImport("nvdaControllerClient.dll", CharSet = CharSet.Unicode, EntryPoint = "nvdaController_speakText")]
    private static extern int nvdaController_speakText([MarshalAs(UnmanagedType.LPWStr)] string sText);
    // WHAT IS SPOKEN IS ALSO BRAILLED (kit 1.92.3, from QUILL's GATE-BRAILLE): a message spoken through NVDA
    // is flashed on the braille display too, so a deaf-blind user, or anyone reading by braille, is not left
    // out of what the program says. nvdaController_brailleMessage is in NVDA's controller client API.
    [DllImport("nvdaControllerClient.dll", CharSet = CharSet.Unicode, EntryPoint = "nvdaController_brailleMessage")]
    private static extern int nvdaController_brailleMessage([MarshalAs(UnmanagedType.LPWStr)] string sText);
    [DllImport("nvdaControllerClient.dll", CharSet = CharSet.Unicode, EntryPoint = "nvdaController_cancelSpeech")]
    private static extern int nvdaController_cancelSpeech();

    private static bool bNvdaProbed;
    private static bool bNvdaDllPresent;
    private static bool isNvdaRunning()
    {
        // First call: probe whether the DLL is loadable at all.
        // Subsequent calls skip the probe and just call
        // testIfRunning, which is cheap and reliable.
        if (!bNvdaProbed)
        {
            bNvdaProbed = true;
            try
            {
                int iResult = nvdaController_testIfRunning();
                bNvdaDllPresent = true;
                return iResult == 0;
            }
            catch (DllNotFoundException)
            {
                bNvdaDllPresent = false;
                return false;
            }
            catch { bNvdaDllPresent = false; return false; }
        }
        if (!bNvdaDllPresent) return false;
        try { return nvdaController_testIfRunning() == 0; }
        catch { return false; }
    }

    private static bool nvdaSay(string sText) { return nvdaSay(sText, true); }

    private static bool nvdaSay(string sText, bool bBraille)
    {
        if (string.IsNullOrEmpty(sText)) return false;
        if (!bNvdaDllPresent) return false;
        try
        {
            bool bSpoken = nvdaController_speakText(sText) == 0;
            if (bBraille) try { nvdaController_brailleMessage(sText); } catch { }
            return bSpoken;
        }
        catch { return false; }
    }

    // sayQueued: one unit of a long reading (kit 1.251.0, 17 November 2026), for ReadAloud. It goes to the reader's
    // queue like sayForced, but past the repeat guard -- two records with the same value must both be heard -- without
    // a log line each, since a reading of fifty thousand values would bury the log (ReadAloud logs the reading
    // instead), and without a braille flash each, which would replace itself faster than anyone could read it.
    public static bool sayQueued(string sText) { return sayQueuedAs(sText, " (reading)"); }

    // sayQueuedAs: sayQueued with its own tag in the log (kit 1.364.0), so a menu item's description, queued behind
    // the reader's own words for the item, is logged as " (menu)" and not as part of a reading.
    public static bool sayQueuedAs(string sText, string sTag)
    {
        if (string.IsNullOrEmpty(sText)) return false;
        // EVERY PART IN THE LOG (kit 1.313.0, 28 November 2026): testSay's Say Column read 46 values and the app's log
        // held none of them, so the walk's report showed the app as silent. Each part is logged as it is handed over.
        logSpoken(sText, sTag ?? "");
        if (isJawsRunning() && jawsSay(sText, false)) return true;
        if (isNvdaRunning() && nvdaSay(sText, false)) return true;
        sayViaUia(sText);
        return true;
    }

    // stopSpeech: silence the screen reader now, its queue included (kit 1.251.0). JAWS's API has StopSpeech and
    // NVDA's controller client cancelSpeech; Narrator and the rest have nothing to call.
    public static void stopSpeech()
    {
        try { if (isJawsRunning() && oJawsApi != null) { dynamic oJaws = oJawsApi; oJaws.StopSpeech(); } } catch { }
        try { if (isNvdaRunning()) nvdaController_cancelSpeech(); } catch { }
    }

    // ---- Narrator / generic UIA path ----
    // Fire the UIA Notification event, and ONLY that event.  This is the path
    // used when neither JAWS nor NVDA is running, so it must not double-speak:
    // exactly one announcement is raised per message.
    private static void sayViaUia(string sText)
    {
        if (lbl == null) return;
        if (lbl.IsDisposed) return;
        try
        {
            if (lbl.InvokeRequired)
            {
                lbl.Invoke(new Action<string>(sayViaUia), new object[] { sText });
                return;
            }
            // Raise the UIA Notification event ONLY.  Writing the label's Text used
            // to be the announcement mechanism, but the label is an ASSERTIVE live
            // region, so that write also raises LiveRegionChanged: two UIA events
            // for one message, which a UIA-listening reader speaks TWICE.  The
            // native UIA Notification reaches Narrator (and any other UIA reader) on
            // its own, so the live-region write is gone.  The label itself stays --
            // it is the element the notification is raised against -- but its text is
            // never changed now, so it raises no event of its own.
            raiseUiaNotification(sText);
        }
        catch { }
    }

    // raiseUiaNotification: legacy entry point used by sayViaUia
    // (which is invoked from say() as a Narrator-only fallback when
    // neither JAWS COM nor NVDA controller-client is reachable).
    // The historical reflection-on-Label path was a documented
    // dead end on .NET Framework 4.8: only Label / LinkLabel /
    // GroupBox / ProgressBar honor AccessibleObject.RaiseAutomation
    // Notification on that runtime, and even then the dispatch did
    // not reach Narrator reliably on Windows 11.
    //
    // v1.0.87 replaces the body with a native-P/Invoke call to
    // UiaRaiseNotificationEvent against a fresh per-call custom
    // IRawElementProviderSimple. That technique reaches all three
    // readers (verified by ChatGPT's reference sample, which the
    // user confirmed worked end to end). The reflection path is
    // gone; the method signature stays so sayViaUia's call site
    // doesn't have to change.
    private static void raiseUiaNotification(string sText)
    {
        dispatchNativeUiaNotification(sText, /*All*/ 2);
    }

    // sayUiaString: pure-UIA speech path. Fires the UIA
    // RaiseAutomationNotification event directly, without going
    // through JAWS COM, NVDA controller client, or the Label/
    // LiveRegionChanged intermediary. Use for testing the UIA
    // path in isolation or when the caller wants a single,
    // simple announcement that doesn't depend on JAWS or NVDA
    // being detected.
    //
    // Reaches JAWS, NVDA, and Narrator in their UIA-listening
    // modes (which is their default). Does NOT go through
    // JAWS's FreedomSci.JawsApi.SayString or NVDA's
    // nvdaControllerClient.dll, so this path is independent of
    // any per-screen-reader API.
    //
    // Inspired by the WPF approach in Kelly Ford's UIANotifications
    // demo (https://github.com/kellylford/TheWorkBench/tree/main/UiaNotifyDemo).
    // The WinForms equivalent uses AccessibleObject's
    // RaiseAutomationNotification instead of WPF's
    // UIElementAutomationPeer.RaiseNotificationEvent, but the
    // underlying UIA event is the same.
    //
    // Source element: the form's own AccessibleObject (not the
    // hidden 1x1 Label that the legacy say() path uses). Narrator
    // honors notifications from top-level windows but tends to
    // ignore them from marginal hidden controls. JAWS and NVDA
    // accept either. Processing mode is "All" (value 2), matching
    // the behavior of the legacy sayViaUia path that DbDo's
    // Narrator fallback was already using successfully -- "All"
    // means deliver to every listener without queue restrictions.
    // sayUiaString: pure-UIA speech path. Fires the UIA
    // notification event directly via native UIAutomationCore.dll,
    // bypassing JAWS COM, NVDA controller client, and the legacy
    // reflection-on-AccessibleObject technique that previous
    // versions (v1.0.76 - v1.0.86) used. The new path is adapted
    // from ChatGPT's verified reference sample which reaches
    // JAWS, NVDA, and Narrator on the same machine.
    //
    // Why it works where the managed RaiseAutomationNotification
    // failed: on .NET Framework 4.8, AccessibleObject.RaiseAutomation
    // Notification is honored only by Label / LinkLabel / GroupBox /
    // ProgressBar, and even those reach Narrator inconsistently.
    // The native UiaRaiseNotificationEvent (in UIAutomationCore.dll)
    // has no such restriction; given a fully-implemented
    // IRawElementProviderSimple anchored to a real window through
    // WM_GETOBJECT, the screen reader's UIA listener picks the
    // event up directly.
    //
    // Reaches JAWS, NVDA, and Narrator in their UIA-listening
    // modes. Does NOT go through JAWS's FreedomSci.JawsApi.SayString
    // or NVDA's nvdaControllerClient.dll.
    public static void sayUiaString(string sText)
    {
        dispatchNativeUiaNotification(sText, /*All*/ 2);
    }

    // sayUiaStringForced: like sayUiaString but uses the
    // ImportantMostRecent processing mode, which screen readers
    // treat as "interrupt current speech and say this now." Use
    // for time-critical announcements (errors, completion of a
    // long operation the user is waiting on).
    public static void sayUiaStringForced(string sText)
    {
        dispatchNativeUiaNotification(sText, /*ImportantMostRecent*/ 1);
    }

    // dispatchNativeUiaNotification: the actual native UIA path.
    // Adapted from ChatGPT-generated reference sample (which the
    // user confirmed works for JAWS, NVDA, and Narrator on Windows
    // 11 with .NET Framework 4.8). Bypasses the managed
    // AccessibleObject.RaiseAutomationNotification API entirely.
    //
    //   1. Create a fresh hidden NotificationHostControl (custom
    //      Control subclass that overrides WndProc to respond to
    //      WM_GETOBJECT by returning a custom IRawElementProvider
    //      Simple). The control is added to the form's Controls
    //      so it has a real window handle; UIA's source-validity
    //      check passes because WM_GETOBJECT returns a provider
    //      genuinely associated with the hwnd.
    //   2. Call UiaRaiseNotificationEvent (P/Invoke into
    //      UIAutomationCore.dll) with the provider as the source.
    //   3. Retain the host on a small ring so it survives long
    //      enough for the screen reader's async UIA listener to
    //      finish reading the Name property. We keep the last 5
    //      hosts before disposing the oldest. The unique sequence
    //      number on each host also prevents UIA from deduping
    //      "same source + same text" pairs.
    //
    // Threading: must run on the UI thread (creating Controls and
    // adding to frmOwner.Controls is a UI-thread operation). If
    // called from a worker thread, marshal via frmOwner.BeginInvoke.
    //
    // Why a fresh host per call (and not a reused pool): ChatGPT's
    // empirical investigation (uia_notify_winforms_repeat_fix
    // sample, "Most Important Behavioral Finding" in its findings
    // doc) determined that reusing a provider for multiple
    // announcements causes screen readers / UIA to silently drop
    // later events, even when the text differs. The dedupe
    // heuristic appears to operate per-source-HWND, so any reuse
    // -- whether a single host or a small pool cycled
    // round-robin -- will eventually drop announcements when two
    // consecutive calls land on the same host. A fresh control
    // per call is the only pattern proven to work for JAWS, NVDA,
    // and Narrator simultaneously.
    //
    // The cost is small in absolute terms: creating a 1x1 Control
    // with an HWND is on the order of tenths of a millisecond and
    // a few KB of managed memory. The retention ring caps the live
    // host count at 5; older hosts are disposed and their HWNDs
    // released. For a database manager where announcements fire
    // on user actions (cell moves, refreshes, edits), this is
    // invisible in normal usage. Do not "optimize" this to a
    // shared host -- it has been tried and it breaks Narrator and
    // NVDA after the first announcement.
    private static System.Collections.Generic.List<NotificationHostControl> lsOldHosts
        = new System.Collections.Generic.List<NotificationHostControl>();
    private static int iNotificationSequence;

    private static void dispatchNativeUiaNotification(string sText, int iProcessing)
    {
        if (string.IsNullOrEmpty(sText)) return;
        if (frmOwner == null || frmOwner.IsDisposed) return;
        if (frmOwner.InvokeRequired)
        {
            try
            {
                frmOwner.BeginInvoke(new Action(delegate()
                {
                    dispatchNativeUiaNotification(sText, iProcessing);
                }));
            }
            catch { /* form may be tearing down; non-fatal */ }
            return;
        }
        try
        {
            iNotificationSequence++;
            NotificationHostControl host = new NotificationHostControl(
                iNotificationSequence, sText);
            host.Left = 0;
            host.Top = 0;
            frmOwner.Controls.Add(host);
            host.CreateControl();  // force hwnd allocation
            lsOldHosts.Add(host);

            // Retain the last 5 hosts. Disposing immediately can
            // cause UIA / the screen reader to lose the source
            // before reading the Name property asynchronously.
            while (lsOldHosts.Count > 5)
            {
                NotificationHostControl old = lsOldHosts[0];
                lsOldHosts.RemoveAt(0);
                try
                {
                    if (frmOwner != null && !frmOwner.IsDisposed)
                        frmOwner.Controls.Remove(old);
                }
                catch { }
                try { old.Dispose(); } catch { }
            }

            // Fully qualify the enum types: both
            // System.Windows.Forms.Automation and
            // System.Windows.Automation define same-named enums
            // (AutomationNotificationKind, AutomationNotification
            // Processing). The UIAutomationCore.dll P/Invoke
            // expects the System.Windows.Automation versions.
            System.Windows.Automation.AutomationNotificationProcessing proc =
                (iProcessing == 1)
                    ? System.Windows.Automation.AutomationNotificationProcessing.ImportantMostRecent
                    : System.Windows.Automation.AutomationNotificationProcessing.All;
            string sActivityId = "EdSharp." + iNotificationSequence.ToString() + "." + Guid.NewGuid().ToString("N");
            UiaNative.UiaRaiseNotificationEvent(
                host.ProviderAnnouncer,
                System.Windows.Automation.AutomationNotificationKind.Other,
                proc,
                sText,
                sActivityId);
        }
        catch { /* native UIA dispatch failures are non-fatal */ }
    }
}

// =====================================================================
// Native UIA dispatch helpers (v1.0.87). Adapted from ChatGPT's
// reference sample that the user confirmed reaches JAWS, NVDA, and
// Narrator simultaneously on Windows 11 with .NET Framework 4.8.
//
// NotificationHostControl is a 1x1 invisible Control that owns a
// genuine HWND. By overriding WndProc to respond to WM_GETOBJECT,
// it returns a custom IRawElementProviderSimple (AnnouncerProvider)
// when UIA queries the window. UIA / the screen reader sees a
// legitimate UIA element in the tree, so when we call
// UiaRaiseNotificationEvent against that provider, the event
// reaches all three readers.
//
// AnnouncerProvider is the IRawElementProviderSimple implementation.
// It exposes a minimal but complete set of UIA properties: Name
// (the message text), AutomationId, ControlType=Text, FrameworkId,
// IsControlElement=true, IsContentElement=true. HostRawElementProvider
// anchors the provider to the host window via
// AutomationInteropProvider.HostProviderFromHandle.
//
// UiaNative.UiaRaiseNotificationEvent is a P/Invoke binding to the
// native function in UIAutomationCore.dll. The managed wrapper
// AccessibleObject.RaiseAutomationNotification on .NET Framework
// 4.8 only works for four specific control types (Label, LinkLabel,
// GroupBox, ProgressBar) and even then doesn't reach Narrator
// reliably; the native function has no such restriction.
// =====================================================================
public class NotificationHostControl : Control
{
    private const int iWmGetObject = 0x003D;
    private AnnouncerProvider providerAnnouncer;
    public int iSequence;
    public string sMessageText;

    public NotificationHostControl(int iSeq, string sMsg)
    {
        this.TabStop = false;
        this.Width = 1;
        this.Height = 1;
        this.Text = "EdSharp notification host " + iSeq.ToString();
        this.AccessibleName = sMsg;
        this.iSequence = iSeq;
        this.sMessageText = sMsg;
        this.providerAnnouncer = null;
    }

    public AnnouncerProvider ProviderAnnouncer
    {
        get
        {
            ensureProvider();
            return providerAnnouncer;
        }
    }

    protected override void OnHandleCreated(EventArgs e)
    {
        base.OnHandleCreated(e);
        ensureProvider();
    }

    protected override void WndProc(ref Message m)
    {
        if (m.Msg == iWmGetObject)
        {
            ensureProvider();
            m.Result = AutomationInteropProvider.ReturnRawElementProvider(
                this.Handle, m.WParam, m.LParam, providerAnnouncer);
            return;
        }
        base.WndProc(ref m);
    }

    private void ensureProvider()
    {
        if (providerAnnouncer == null && this.IsHandleCreated)
        {
            providerAnnouncer = new AnnouncerProvider(this.Handle, iSequence, sMessageText);
        }
    }
}

public class AnnouncerProvider : IRawElementProviderSimple
{
    private const int iAutomationIdProperty   = 30011;
    private const int iControlTypeProperty    = 30003;
    private const int iFrameworkIdProperty    = 30024;
    private const int iIsContentElementProperty = 30017;
    private const int iIsControlElementProperty = 30016;
    private const int iNameProperty           = 30005;
    private const int iTextControlType        = 50020;

    private IntPtr hWindow;
    private int iSequence;
    private string sName;

    public AnnouncerProvider(IntPtr hWnd, int iSeq, string sNameIn)
    {
        this.hWindow = hWnd;
        this.iSequence = iSeq;
        this.sName = sNameIn;
    }

    public ProviderOptions ProviderOptions
    {
        get { return ProviderOptions.ServerSideProvider; }
    }

    public IRawElementProviderSimple HostRawElementProvider
    {
        get { return AutomationInteropProvider.HostProviderFromHandle(hWindow); }
    }

    public object GetPatternProvider(int iPatternId)
    {
        return null;
    }

    public object GetPropertyValue(int iPropertyId)
    {
        if (iPropertyId == iNameProperty)              return sName;
        if (iPropertyId == iAutomationIdProperty)      return "EdSharpNotification" + iSequence.ToString();
        if (iPropertyId == iControlTypeProperty)       return iTextControlType;
        if (iPropertyId == iFrameworkIdProperty)       return "WinForms";
        if (iPropertyId == iIsControlElementProperty)  return true;
        if (iPropertyId == iIsContentElementProperty)  return true;
        return null;
    }
}

public static class UiaNative
{
    [DllImport("UIAutomationCore.dll", PreserveSig = true)]
    public static extern int UiaRaiseNotificationEvent(
        IRawElementProviderSimple provider,
        System.Windows.Automation.AutomationNotificationKind notificationKind,
        System.Windows.Automation.AutomationNotificationProcessing notificationProcessing,
        [MarshalAs(UnmanagedType.BStr)] string displayString,
        [MarshalAs(UnmanagedType.BStr)] string activityId);
}

// =====================================================================
// Merged from the former Jaws.cs: the JAWS script-family installer
// shared by EdSharp, FileDir, and DbDo. Lives here so every app that
// speaks also carries its JAWS settings installer in one file.
// =====================================================================

// =====================================================================
// JawsSettingsInstaller: copy the app's .jkm and .jss script files
// into every installed JAWS user-settings folder and run scompile.exe
// to produce the .jsb there. The sAppName parameter names the script
// family (DbDo, EdSharp, or FileDir) and the per-app log folder. The Pascal-Script equivalent that
// shipped with v1.0.39 worked but lived inside DbDo_setup.iss;
// moving it to C# lets the user re-trigger it later without
// re-running the full installer, and consolidates the JAWS-
// version-discovery logic in one place.
//
// Invoked two ways:
//   - From the installer's [Run] section as
//     `DbDo.exe --install-jaws-settings`, which runs the install
//     and exits without launching the GUI.
//   - From the Help menu's "Install JAWS settings" command, which
//     re-runs the install (for users who upgraded JAWS to a new
//     year-version after installing DbDo).
//
// Returns a multi-line report of what was done. Caller chooses
// whether to show it (the menu version pops a dialog; the CLI
// version prints it).
// =====================================================================
public static class JawsSettingsInstaller
{
    // Find scompile.exe for a given JAWS year-version. Tries the
    // registry value HKLM\Software\Freedom Scientific\JAWS\<ver>\
    // Target first, then falls back to {pf}\Freedom Scientific\
    // JAWS\<ver>\scompile.exe.
    private static string findScompilePath(string sVersion)
    {
        try
        {
            using (Microsoft.Win32.RegistryKey key = Microsoft.Win32.Registry.LocalMachine
                .OpenSubKey(@"Software\Freedom Scientific\JAWS\" + sVersion))
            {
                if (key != null)
                {
                    string sTarget = key.GetValue("Target") as string;
                    if (!string.IsNullOrEmpty(sTarget))
                    {
                        string sCompile = System.IO.Path.Combine(sTarget, "scompile.exe");
                        if (System.IO.File.Exists(sCompile)) return sCompile;
                    }
                }
            }
        }
        catch { /* registry access can fail under low privilege; fall through */ }

        string sPf = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
        string sFallback = System.IO.Path.Combine(sPf,
            @"Freedom Scientific\JAWS\" + sVersion + @"\scompile.exe");
        if (System.IO.File.Exists(sFallback)) return sFallback;
        return null;
    }

    // Backward-compatible entry: the app ships only <App>.jkm and
    // <App>.jss, with no support files or library scripts. DbDo uses
    // this form.
    public static string install(string sAppName, string sAppFolder, out int iCopied, out int iCompiled)
    {
        return install(sAppName, sAppFolder, null, null, out iCopied, out iCompiled);
    }

    // Full entry. aSupportFiles are extra files copied beside the
    // scripts into each JAWS settings folder: documentation (.jsd),
    // configuration (.jcf), and include headers (.jsh) that scompile
    // must find next to the script. aLibraryScripts are base names
    // (no extension) of scripts copied AND compiled BEFORE the app's
    // own script; required when the app script pulls a library in
    // with Use, because Use loads the compiled .jsb. FileDir, for
    // example, passes Homer as a library: FileDir.jss says
    // Use "Homer.jsb", so Homer.jss must compile first.
    // Records every path placed in a per-app log under
    // %LOCALAPPDATA%\<App>\jawsSettings.log so the matching uninstall can
    // remove exactly those files.
    public static string install(string sAppName, string sAppFolder, string[] aSupportFiles, string[] aLibraryScripts, out int iCopied, out int iCompiled)
    {
        iCopied = 0;
        iCompiled = 0;
        System.Text.StringBuilder sb = new System.Text.StringBuilder();
        System.Collections.Generic.List<string> lLog = new System.Collections.Generic.List<string>();

        string sJawsRoot = System.IO.Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
            @"Freedom Scientific\JAWS");
        if (!System.IO.Directory.Exists(sJawsRoot))
        {
            sb.AppendLine("JAWS does not appear to be installed for the current user.");
            sb.AppendLine("(No folder at " + sJawsRoot + ")");
            return sb.ToString();
        }

        string sJkmSource = System.IO.Path.Combine(sAppFolder, sAppName + ".jkm");
        string sJssSource = System.IO.Path.Combine(sAppFolder, sAppName + ".jss");
        if (!System.IO.File.Exists(sJkmSource))
        {
            sb.AppendLine(sAppName + ".jkm not found in " + sAppFolder + ".");
            return sb.ToString();
        }
        if (!System.IO.File.Exists(sJssSource))
        {
            sb.AppendLine(sAppName + ".jss not found in " + sAppFolder + ".");
            return sb.ToString();
        }

        // Drop entries whose source files are absent, warning once
        // each, so a missing optional file cannot abort the install.
        System.Collections.Generic.List<string> lSupport = new System.Collections.Generic.List<string>();
        if (aSupportFiles != null)
            foreach (string sOne in aSupportFiles)
            {
                if (System.IO.File.Exists(System.IO.Path.Combine(sAppFolder, sOne))) lSupport.Add(sOne);
                else sb.AppendLine("WARN: support file " + sOne + " not found in " + sAppFolder + "; skipped.");
            }
        System.Collections.Generic.List<string> lLibraries = new System.Collections.Generic.List<string>();
        if (aLibraryScripts != null)
            foreach (string sOne in aLibraryScripts)
            {
                if (System.IO.File.Exists(System.IO.Path.Combine(sAppFolder, sOne + ".jss"))) lLibraries.Add(sOne);
                else sb.AppendLine("WARN: library script " + sOne + ".jss not found in " + sAppFolder + "; skipped.");
            }

        foreach (string sVersionPath in System.IO.Directory.GetDirectories(sJawsRoot))
        {
            string sVersion = System.IO.Path.GetFileName(sVersionPath);
            string sSettingsPath = System.IO.Path.Combine(sVersionPath, "Settings");
            if (!System.IO.Directory.Exists(sSettingsPath)) continue;
            string sScompile = findScompilePath(sVersion);

            foreach (string sLangPath in System.IO.Directory.GetDirectories(sSettingsPath))
            {
                string sLang = System.IO.Path.GetFileName(sLangPath);

                // Support files first: include headers must be in
                // place before any script compiles.
                foreach (string sOne in lSupport)
                {
                    string sTarget = System.IO.Path.Combine(sLangPath, sOne);
                    try { System.IO.File.Copy(System.IO.Path.Combine(sAppFolder, sOne), sTarget, true); iCopied++; lLog.Add(sTarget); }
                    catch (Exception ex) { sb.AppendLine("FAIL: copy " + sOne + " to " + sTarget + ": " + ex.Message); }
                }

                // Library scripts next, compiled before the app
                // script, because Use loads the compiled .jsb.
                foreach (string sOne in lLibraries)
                {
                    string sLibJss = System.IO.Path.Combine(sLangPath, sOne + ".jss");
                    string sLibJsb = System.IO.Path.Combine(sLangPath, sOne + ".jsb");
                    bool bLibCopied = false;
                    try { System.IO.File.Copy(System.IO.Path.Combine(sAppFolder, sOne + ".jss"), sLibJss, true); bLibCopied = true; iCopied++; lLog.Add(sLibJss); }
                    catch (Exception ex) { sb.AppendLine("FAIL: copy " + sOne + ".jss to " + sLibJss + ": " + ex.Message); }
                    if (bLibCopied && !string.IsNullOrEmpty(sScompile))
                    {
                        if (compileScript(sScompile, sLangPath, sOne + ".jss", sLibJsb, sb)) { iCompiled++; lLog.Add(sLibJsb); }
                    }
                }

                string sJkmTarget = System.IO.Path.Combine(sLangPath, sAppName + ".jkm");
                string sJssTarget = System.IO.Path.Combine(sLangPath, sAppName + ".jss");
                string sJsbTarget = System.IO.Path.Combine(sLangPath, sAppName + ".jsb");

                bool bJkmOk = false, bJssOk = false, bJsbOk = false;
                try { System.IO.File.Copy(sJkmSource, sJkmTarget, true); bJkmOk = true; iCopied++; lLog.Add(sJkmTarget); }
                catch (Exception ex) { sb.AppendLine("FAIL: copy jkm to " + sJkmTarget + ": " + ex.Message); }
                try { System.IO.File.Copy(sJssSource, sJssTarget, true); bJssOk = true; iCopied++; lLog.Add(sJssTarget); }
                catch (Exception ex) { sb.AppendLine("FAIL: copy jss to " + sJssTarget + ": " + ex.Message); }

                if (bJssOk && !string.IsNullOrEmpty(sScompile))
                {
                    if (compileScript(sScompile, sLangPath, sAppName + ".jss", sJsbTarget, sb)) { bJsbOk = true; iCompiled++; lLog.Add(sJsbTarget); }
                }
                else if (bJssOk && string.IsNullOrEmpty(sScompile))
                {
                    sb.AppendLine("WARN: scompile.exe not found for JAWS " + sVersion
                        + "; placed jss but did not compile (run scompile manually).");
                }

                sb.AppendLine("JAWS " + sVersion + " / " + sLang + ": "
                    + (bJkmOk ? "jkm " : "no-jkm ")
                    + (bJssOk ? "jss " : "no-jss ")
                    + (bJsbOk ? "jsb" : "no-jsb"));
            }
        }

        // Persist the log so the matching uninstall step can
        // remove exactly the files we placed.
        try
        {
            string sLogPath = getLogPath(sAppName);
            System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(sLogPath));
            System.IO.File.WriteAllLines(sLogPath, lLog);
        }
        catch (Exception ex) { sb.AppendLine("WARN: could not write log: " + ex.Message); }

        return sb.ToString();
    }

    // compileScript: run scompile.exe on one script inside a settings
    // folder. Returns true when the compiled file appears; appends a
    // FAIL line to the report otherwise.
    private static bool compileScript(string sScompile, string sLangPath, string sScriptFile, string sJsbPath, System.Text.StringBuilder sb)
    {
        try
        {
            System.Diagnostics.ProcessStartInfo psi =
                new System.Diagnostics.ProcessStartInfo(sScompile, sScriptFile);
            psi.WorkingDirectory = sLangPath;
            psi.UseShellExecute = false;
            psi.CreateNoWindow = true;
            psi.RedirectStandardOutput = true;
            psi.RedirectStandardError = true;
            using (System.Diagnostics.Process proc = System.Diagnostics.Process.Start(psi))
            {
                proc.WaitForExit(10000);
                if (proc.HasExited && proc.ExitCode == 0 && System.IO.File.Exists(sJsbPath)) return true;
                string sErr = proc.HasExited ? proc.StandardError.ReadToEnd() : "(timed out)";
                sb.AppendLine("FAIL: compile " + sJsbPath + " - " + sErr.Trim());
                return false;
            }
        }
        catch (Exception ex)
        {
            sb.AppendLine("FAIL: compile " + sJsbPath + ": " + ex.Message);
            return false;
        }
    }

    // Uninstall: read the log, delete each path listed, then
    // delete the log itself. Mirrors what the Pascal Script
    // CurUninstallStepChanged did in v1.0.39.
    public static string uninstall(string sAppName, out int iDeleted)
    {
        iDeleted = 0;
        System.Text.StringBuilder sb = new System.Text.StringBuilder();
        string sLogPath = getLogPath(sAppName);
        if (!System.IO.File.Exists(sLogPath))
        {
            sb.AppendLine("No jawsSettings.log found; nothing to remove.");
            return sb.ToString();
        }
        try
        {
            string[] aPaths = System.IO.File.ReadAllLines(sLogPath);
            foreach (string sPath in aPaths)
            {
                if (string.IsNullOrWhiteSpace(sPath)) continue;
                try
                {
                    if (System.IO.File.Exists(sPath))
                    {
                        System.IO.File.Delete(sPath);
                        iDeleted++;
                        sb.AppendLine("removed " + sPath);
                    }
                }
                catch (Exception ex) { sb.AppendLine("FAIL: " + sPath + ": " + ex.Message); }
            }
            try { System.IO.File.Delete(sLogPath); } catch { /* tolerate */ }
            try { System.IO.Directory.Delete(System.IO.Path.GetDirectoryName(sLogPath), false); }
            catch { /* only succeeds if empty; ok either way */ }
        }
        catch (Exception ex) { sb.AppendLine("FAIL: read log: " + ex.Message); }
        return sb.ToString();
    }

    // THE LOCAL TREE ONLY (1.43.49): a Homer app keeps nothing of its own under
    // %APPDATA% (Roaming). A record an earlier version left there is moved to
    // %LOCALAPPDATA%\<App>\jawsSettings.log the first time it is looked for,
    // so an uninstall still finds every file it placed. (The JAWS settings
    // folders themselves stay where JAWS keeps them, under Roaming; they are
    // JAWS's, not the app's.)
    private static string getLogPath(string sAppName)
    {
        string sLocal = System.IO.Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
            sAppName + @"\jawsSettings.log");
        try
        {
            string sOld = System.IO.Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
                sAppName + @"\jawsSettings.log");
            if (!System.IO.File.Exists(sLocal) && System.IO.File.Exists(sOld))
            {
                System.IO.Directory.CreateDirectory(System.IO.Path.GetDirectoryName(sLocal));
                System.IO.File.Move(sOld, sLocal);
                try { System.IO.Directory.Delete(System.IO.Path.GetDirectoryName(sOld), false); } catch { }
            }
        }
        catch { }
        return sLocal;
    }
}

// =====================================================================
// READ ALOUD (kit 1.251.0, 17 November 2026): a long reading -- every record in view, every value in a column --
// spoken one unit at a time, each its own utterance, so a pause falls between values and between records, and stopped
// the moment a key is pressed.
//
// WHY NOT HAND THE READER EVERYTHING AT ONCE. Say.say(parts) queues every part at once, which is right for a few, but
// a reading of fifty thousand values takes many seconds just to hand over, and whatever is handed over after a key
// press flushed the reader's queue is spoken anyway: the reading would resume after the user stopped it. So ReadAloud
// keeps only about fifteen seconds of speech queued ahead, topping it up every fifty milliseconds, and stops topping
// it up at the first key.
//
// HOW A KEY IS NOTICED. Windows' GetLastInputInfo changes with every key or mouse event anywhere. The keys that
// started the reading (Alt+L) are still down when it starts, so nothing counts until every key is up; after that, any
// change not explained by the mouse moving is a key, and the reading ends. The screen reader's own handling of that key
// stops its speech, as it always does; for Control, which says nothing of its own, ReadAloud also tells JAWS or NVDA to
// stop at once, so the queue is surely empty.
// =====================================================================
public static class ReadAloud
{
    [StructLayout(LayoutKind.Sequential)]
    private struct LASTINPUTINFO { public uint cbSize; public uint dwTime; }
    [DllImport("user32.dll")] private static extern bool GetLastInputInfo(ref LASTINPUTINFO plii);
    [DllImport("user32.dll")] private static extern short GetAsyncKeyState(int vKey);

    private const int iCharsPerSecond = 50, iLeadMillis = 15000, iPauseMillis = 150, iTickMillis = 50;
    private const int vkControl = 0x11;

    private static bool bArmed;
    private static Action<int, bool> fFinished;
    private static bool bExhausted;
    private static int iSent;
    private static long iQueuedUntil;
    private static uint iInputBaseline;
    private static IEnumerator<string> oParts;
    private static Point ptMouse;
    private static string sName = "";
    private static System.Windows.Forms.Timer oTimer;

    // bReading: true while a reading is running or its queued speech is still expected.
    public static bool bReading { get { return oTimer != null; } }

    // start: read the parts, one utterance each, empty ones skipped. sReadingName names it in the log. fDone, when given,
    // hears how many parts were handed to the reader and whether a key stopped the reading.
    // PARTS ARE TAKEN AS THEY ARE NEEDED (18 November 2026). DbDo's Say Column on a table of 38,000 radio stations
    // gathered every value before the first was spoken, eight seconds in which Windows called DbDo Not Responding.
    // The parts are now drawn from the sequence only as the reader's queue runs low, about fifteen seconds ahead, so
    // an app may pass a lazy sequence (a method that yields) and the first part is spoken at once, however long the list.
    public static void start(string sReadingName, IEnumerable<string> parts, Action<int, bool> fDone)
    {
        stop(false);
        sName = sReadingName ?? "";
        fFinished = fDone;
        iSent = 0;
        bArmed = false;
        bExhausted = false;
        iQueuedUntil = Environment.TickCount;
        oParts = parts == null ? null : parts.GetEnumerator();
        try { Log.info("ReadAloud: " + sName + " started"); } catch { }
        oTimer = new System.Windows.Forms.Timer();
        topUp();
        if (bExhausted && iSent == 0) { finish(false); return; }
        for (int vk = 1; vk < 256; vk++) GetAsyncKeyState(vk);
        oTimer.Interval = iTickMillis;
        oTimer.Tick += onTick;
        oTimer.Start();
    }

    // stop: end the reading now. bSilence also empties the reader's queue.
    public static void stop(bool bSilence)
    {
        if (oTimer == null) return;
        if (bSilence) Say.stopSpeech();
        finish(true);
    }

    private static uint lastInput()
    {
        LASTINPUTINFO oInfo = new LASTINPUTINFO();
        oInfo.cbSize = (uint)Marshal.SizeOf(typeof(LASTINPUTINFO));
        return GetLastInputInfo(ref oInfo) ? oInfo.dwTime : 0;
    }

    private static bool anyKeyDown()
    {
        for (int vk = 8; vk < 256; vk++)
            if ((GetAsyncKeyState(vk) & 0x8000) != 0) return true;
        return false;
    }

    private static void onTick(object oSender, EventArgs e)
    {
        if (oTimer == null) return;
        if (!bArmed)
        {
            // The keys that started the reading are still down: wait for every key to be up.
            if (anyKeyDown()) { topUp(); return; }
            bArmed = true;
            iInputBaseline = lastInput();
            ptMouse = Cursor.Position;
            GetAsyncKeyState(vkControl);
        }
        else if (lastInput() != iInputBaseline)
        {
            if (Cursor.Position != ptMouse && !anyKeyDown())
            {
                // The mouse moved; that is no reason to stop.
                iInputBaseline = lastInput();
                ptMouse = Cursor.Position;
            }
            else
            {
                bool bControl = (GetAsyncKeyState(vkControl) & 0x8001) != 0;
                try { Log.info("ReadAloud: " + sName + " stopped by a key" + (bControl ? " (Control)" : "") + " after " + iSent + " parts"); } catch { }
                if (bControl) Say.stopSpeech();
                finish(true);
                return;
            }
        }
        topUp();
        if (bExhausted && Environment.TickCount - iQueuedUntil > 1000) finish(false);
    }

    // topUp: hand the reader parts until about fifteen seconds of speech are waiting, by an estimate deliberately on
    // the fast side, so a fast reader is never left waiting between parts.
    private static void topUp()
    {
        long iNow = Environment.TickCount;
        if (iQueuedUntil < iNow) iQueuedUntil = iNow;
        while (!bExhausted && iQueuedUntil - iNow < iLeadMillis)
        {
            string sPart = nextPart();
            if (sPart == null) { bExhausted = true; break; }
            iSent++;
            Say.sayQueued(sPart);
            iQueuedUntil += sPart.Length * 1000 / iCharsPerSecond + iPauseMillis;
        }
    }

    // nextPart: the next part that is not empty, or null at the end. A part that throws ends the reading, logged.
    private static string nextPart()
    {
        if (oParts == null) return null;
        try
        {
            while (oParts.MoveNext()) if (!string.IsNullOrEmpty(oParts.Current)) return oParts.Current;
        }
        catch (Exception ex) { try { Log.info("ReadAloud: " + sName + " could not get its next part: " + ex.Message); } catch { } }
        return null;
    }

    private static void finish(bool bStopped)
    {
        if (oTimer != null) { oTimer.Stop(); oTimer.Dispose(); oTimer = null; }
        if (!bStopped) try { Log.info("ReadAloud: " + sName + " finished, " + iSent + " parts"); } catch { }
        Action<int, bool> fDone = fFinished;
        fFinished = null;
        if (oParts != null) { try { oParts.Dispose(); } catch { } oParts = null; }
        if (fDone != null) try { fDone(iSent, bStopped); } catch { }
    }
}

// TIMING (kit 1.362.0, 2 December 2026): the one place every Homer app gets its double-press window and how often it
// speaks progress, so all of them behave alike. Jamal asked for consistent timing from the kit, frequent enough for a
// person who sees no progress bar or busy pointer, but not so frequent that it adds verbosity or takes time from the work.
//
// DOUBLE PRESS. JAWS and NVDA both count a second press of the same key within half a second; NVDA 2024.4 made that
// window a setting, "Multiple key press timeout", because people with limited dexterity could not press twice quickly
// enough. Homer apps had three windows of their own: Windows' double-click time in the key router, 1.2 seconds in Lbc's
// hints, and 2 seconds in DbDo's virtual-cell key. multiPressMs is now the one window: the longest of half a second,
// Windows' double-click time (the Mouse setting a person already uses to slow double clicks) and NVDA's own timeout when
// it has been set in nvda.ini, so a person who has asked either one for more time gets it here too, capped at 2 seconds.
// Like JAWS, a Homer app acts on the first press at once and never waits to see if a second will come, so a longer
// window costs nothing on a single press. Presses are timed from when Windows queued the key (pressTick), so time the
// app spends answering the first press does not split a double press.
//
// PROGRESS. Nielsen's limits: an answer within 1 second keeps the flow; past 10 seconds attention wanders and a person
// needs to know how far the work has got. Sighted users get that from a bar that moves continuously; a screen reader
// user gets only what is said. Orca speaks a progress bar every 10 seconds by default; Doug Lee's JGauge for JAWS
// repeats a stalled bar after 5 seconds; NVDA beeps on every change. A user on the Orca list put it well: quick news
// for fast work, much slower news for long work. So progressGapSeconds backs off: 5 seconds apart for the first half
// minute, when "has it hung?" is the live question; then 10 seconds until two minutes; then 30 seconds, when the person
// has turned to other things and a steady voice is only noise. The start ("Loading") is said at once and the end is
// always said. ProgressPacer keeps the clock, so a loop only asks it whether a line is due -- one clock read, no timer
// thread, nothing taken from the work.
public static class Timing
{
    public const int iMultiPressCeilingMs = 2000, iMultiPressFloorMs = 500;
    public const int iProgressFirstSeconds = 5, iProgressLongSeconds = 30, iProgressMiddleSeconds = 10;
    public const int iProgressLongAfter = 120, iProgressMiddleAfter = 30;
    private static int iMultiPress = 0;

    [DllImport("user32.dll")]
    private static extern int GetDoubleClickTime();
    [DllImport("user32.dll", EntryPoint = "GetMessageTime")]
    private static extern int getQueuedTime();

    // multiPressMs: the window, in milliseconds, within which a second press of the same key counts as a double press.
    public static int multiPressMs()
    {
        if (iMultiPress > 0) return iMultiPress;
        int iWindows = 0, iNvda = 0;
        try { iWindows = GetDoubleClickTime(); } catch (Exception) { }
        try { iNvda = nvdaMultiPressMs(); } catch (Exception) { }
        iMultiPress = Math.Min(iMultiPressCeilingMs, Math.Max(iMultiPressFloorMs, Math.Max(iWindows, iNvda)));
        return iMultiPress;
    }

    // multiPressWhy: how the window was chosen, for an app's log.
    public static string multiPressWhy()
    {
        int iWindows = 0, iNvda = 0;
        try { iWindows = GetDoubleClickTime(); } catch (Exception) { }
        try { iNvda = nvdaMultiPressMs(); } catch (Exception) { }
        return "double-press window " + multiPressMs() + " ms (Windows double-click time " + iWindows + " ms"
            + (iNvda > 0 ? ", NVDA multiple key press timeout " + iNvda + " ms" : ", no NVDA timeout set") + ")";
    }

    // nvdaMultiPressMs: NVDA's "Multiple key press timeout", from [keyboard] multiPressTimeout in an installed NVDA's
    // nvda.ini; 0 when NVDA is not configured or the line is absent (NVDA then uses 500 ms).
    private static int nvdaMultiPressMs()
    {
        string sIni = Path.Combine(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "nvda"), "nvda.ini");
        if (!File.Exists(sIni)) return 0;
        bool bKeyboard = false;
        foreach (string sRaw in File.ReadAllLines(sIni))
        {
            string sLine = sRaw.Trim();
            if (sLine.StartsWith("[")) { bKeyboard = string.Compare(sLine, "[keyboard]", true) == 0; continue; }
            if (!bKeyboard) continue;
            Match m = Regex.Match(sLine, @"^multiPressTimeout\s*=\s*(\d+)", RegexOptions.IgnoreCase);
            if (m.Success) return int.Parse(m.Groups[1].Value);
        }
        return 0;
    }

    // pressTick: when Windows queued the key being handled, on Environment.TickCount's clock; now, if that is unknown.
    public static int pressTick()
    {
        int iNow = Environment.TickCount;
        try { int iQueued = getQueuedTime(); if (iQueued != 0 && unchecked(iNow - iQueued) >= 0 && unchecked(iNow - iQueued) < 5000) return iQueued; } catch (Exception) { }
        return iNow;
    }

    // progressGapSeconds: the least time between spoken progress lines, nElapsed seconds into the work.
    public static int progressGapSeconds(double nElapsed)
    {
        if (nElapsed < iProgressMiddleAfter) return iProgressFirstSeconds;
        if (nElapsed < iProgressLongAfter) return iProgressMiddleSeconds;
        return iProgressLongSeconds;
    }

    // timeLeftWords: ", 2 min left" from the share done so far and the time taken; "" when too early or under a minute.
    public static string timeLeftWords(double nShare, double nElapsed)
    {
        if (nShare <= 0.02 || nShare >= 1 || nElapsed < 5) return "";
        double nLeft = nElapsed * (1 - nShare) / nShare;
        return nLeft >= 60 ? ", " + (int)Math.Round(nLeft / 60) + " min left" : "";
    }
}

// ProgressPacer: one per long task. Ask due() at each step (cheap); when it says true, speak a line and call said().
//
//     ProgressPacer pacer = new ProgressPacer();
//     foreach (...) { ...; if (pacer.due()) { Say.say(...); pacer.said(); } }
public sealed class ProgressPacer
{
    private readonly Stopwatch sw = Stopwatch.StartNew();
    private double nLastSaid = 0;

    public double elapsed { get { return sw.Elapsed.TotalSeconds; } }

    public bool due()
    {
        double nNow = sw.Elapsed.TotalSeconds;
        return nNow - nLastSaid >= Timing.progressGapSeconds(nNow);
    }

    public void said() { nLastSaid = sw.Elapsed.TotalSeconds; }

    // nextGapMs: how long until the next line is due, for a thread that sleeps between lines.
    public int nextGapMs()
    {
        double nNow = sw.Elapsed.TotalSeconds;
        double nWait = nLastSaid + Timing.progressGapSeconds(nNow) - nNow;
        return Math.Max(100, (int)(nWait * 1000));
    }
}

// SpokenWait (kit 1.342.0, 30 November 2026): speech while a program waits on one long step it cannot divide -- a
// database driver loading a table, say -- so a screen reader user hears that work goes on, as a sighted user sees a
// busy pointer. Jamal: "simply indicate that a process is occurring like Loading and then either give percent
// updates, or estimate the time remaining or say the time that has occurred periodically". A step that cannot report
// its own progress has no percent and no honest estimate, so the time so far is what is said:
//
//     using (new SpokenWait("Loading")) { ...the long step... }
//
// says "Loading" at once, then "5 seconds", "10 seconds" and so on, at the kit's paced gaps (Timing, kit 1.362.0: every
// 5 seconds for the first half minute, then 10, then 30 past two minutes), until the step ends; past a
// minute, "1 min 5 seconds", in HomerScribe's word for minutes. The ticks are said from a thread of the waiter's own,
// since the window's thread is the busy one (Say.sayFromWorker). Five seconds is LaunchProgress's least gap between
// spoken steps: often enough that a pause never seems a hang, rare enough to be no torrent. Control, as ever, stops
// whatever is being said. A wait that outlives iLongestSeconds stops speaking, in case its owner never ends it.
public sealed class SpokenWait : IDisposable
{
    private const int iLongestSeconds = 1800;
    private readonly System.Threading.ManualResetEvent evDone = new System.Threading.ManualResetEvent(false);
    private readonly System.Threading.Thread thTicks;
    private readonly int iGapSeconds;
    private bool bDisposed;

    public SpokenWait(string sFirst) : this(sFirst, 0)
    {
    }

    public SpokenWait(string sFirst, int iSeconds)
    {
        iGapSeconds = Math.Max(0, iSeconds);   // 0: the kit's paced gaps (Timing.progressGapSeconds)
        if (!string.IsNullOrEmpty(sFirst)) Say.sayForced(sFirst);
        thTicks = new System.Threading.Thread(tick);
        thTicks.IsBackground = true;
        thTicks.Name = "SpokenWait";
        thTicks.SetApartmentState(System.Threading.ApartmentState.STA);
        thTicks.Start();
    }

    // elapsedWords: "5 seconds", "1 min", "1 min 5 seconds"; the noun matches the count.
    public static string elapsedWords(int iSeconds)
    {
        int iMinutes = iSeconds / 60, iRest = iSeconds % 60;
        string sSeconds = iRest == 1 ? "1 second" : iRest + " seconds";
        if (iMinutes == 0) return sSeconds;
        return iMinutes + " min" + (iRest > 0 ? " " + sSeconds : "");
    }

    private void tick()
    {
        ProgressPacer pacer = new ProgressPacer();
        try
        {
            while (!evDone.WaitOne(iGapSeconds > 0 ? iGapSeconds * 1000 : pacer.nextGapMs()))
            {
                if (iGapSeconds == 0 && !pacer.due()) continue;
                int iStep = iGapSeconds > 0 ? iGapSeconds : Timing.iProgressFirstSeconds;
                int iSeconds = (int)Math.Round(pacer.elapsed / iStep) * iStep;
                if (iSeconds > iLongestSeconds) break;
                Say.sayFromWorker(elapsedWords(iSeconds));
                pacer.said();
            }
        }
        catch (Exception) { }
        finally { Say.releaseWorkerSpeech(); }
    }

    public void Dispose()
    {
        if (bDisposed) return;
        bDisposed = true;
        evDone.Set();
        try { thTicks.Join(3000); } catch (Exception) { }
    }
}

// MENU DESCRIPTIONS, SPOKEN AS THE FOCUS MOVES (kit 1.364.0, 3 December 2026).
//
// An app shows the description of the menu item with the focus on its status bar, but a screen reader reads the item
// -- its name, its key and its letter -- and not the status bar, so the description was there only for the eyes.
// Jamal asked for it to be heard as one arrows through a menu, under JAWS, NVDA or Narrator alike. focused() is called
// with the description each time an item gets the focus; after iDelayMs with no further move, the description goes to
// the reader's queue through Say.sayQueuedAs -- JAWS's and NVDA's own speech, else a UI Automation notification for
// Narrator -- so it follows the reader's words for the item and never cuts them off. The delay is what lets a person
// arrow past items without hearing each description: a new item, or the menu closing, cancels the one pending, and
// the readers themselves silence queued speech at the next key press.
//
// bEnabled is the app's setting (DbDo: SpeakMenuDescriptions in [General], Edit Settings). The text is the same
// description the status bar, Control+F1, the Alternate Menu and the hotkey list use; the caller passes it, so there
// is one description per command everywhere.
public static class MenuSpeech
{
    public static bool bEnabled = true;
    public static int iDelayMs = 450;
    private static System.Windows.Forms.Timer tmrPending;
    private static string sPending = "";

    public static void focused(string sDescription)
    {
        if (!bEnabled || string.IsNullOrEmpty(sDescription)) { cancel(); return; }
        sPending = sDescription.Trim();
        if (tmrPending == null)
        {
            tmrPending = new System.Windows.Forms.Timer();
            tmrPending.Tick += delegate(object oSender, EventArgs evArgs)
            {
                tmrPending.Stop();
                string sNow = sPending;
                sPending = "";
                if (sNow.Length > 0) Say.sayQueuedAs(sNow, " (menu)");
            };
        }
        tmrPending.Stop();
        tmrPending.Interval = Math.Max(50, iDelayMs);
        tmrPending.Start();
    }

    public static void cancel()
    {
        sPending = "";
        itemLast = null;
        if (tmrPending != null) tmrPending.Stop();
    }

    // watchItem (kit 1.371.0, 3 December 2026): calls aSelected each time the item becomes the selected one, by arrow
    // key or by mouse. DbDo had wired its menu descriptions to MouseEnter, which Windows Forms raises for the mouse
    // only, so with the keyboard nothing was said: its walk of 3 December heard "File menu, new database" and no
    // description, and its log had none. A menu item repaints when it is selected or left, so its Paint event, with
    // the Selected property, is the one signal both keys and mouse give -- EdSharp's and FileDir's way, now the kit's.
    // An item repaints often while selected; it is reported once until another item is selected or the menu closes.
    private static System.Windows.Forms.ToolStripItem itemLast;

    public static void watchItem(System.Windows.Forms.ToolStripMenuItem mi, Action aSelected)
    {
        if (mi == null || aSelected == null) return;
        mi.Paint += delegate(object oSender, System.Windows.Forms.PaintEventArgs evArgs)
        {
            if (!mi.Selected) { if (object.ReferenceEquals(itemLast, mi)) itemLast = null; return; }
            if (object.ReferenceEquals(itemLast, mi)) return;
            itemLast = mi;
            try { aSelected(); } catch (Exception oError) { try { Homer.Log.exception(oError); } catch { } }
        };
    }

    // SHIFT+F1 IN A MENU (kit 1.451.0, 11 December 2026). Jamal: "make sure that Shift+F1 works in the Shift+F10 context
    // menu and in the main menu system, giving the full description of the item with focus. However, please do not
    // monkeypatch the Windows API to do this -- only if this is a supported context for trapping Shift+F1." It is: while
    // a Windows Forms menu is open, its keys go to the open ToolStrip (the menu bar, or the drop-down showing), which
    // raises its ordinary KeyDown event for a key that menus do not use themselves, and Shift+F1 is one. So watchHelp
    // handles the public KeyDown event of a menu bar or context menu and of every drop-down under it, as each opens; no
    // hook, no subclassing, nothing below Windows Forms' own API. The item said is the one Selected in that strip.
    //
    // THE FULL DESCRIPTION, NOT THE SHORT ONE. Arrowing onto an item already says its one-line summary after a pause
    // (focused, above); Shift+F1 says everything known: the summary, then the longer description, as the Alternate Menu
    // shows them. An app supplies its own words through fDescribeItem (DbDo's summaryFor and descriptionFor, EdSharp's
    // and FileDir's key summaries; MdiFrame's, the kit's KeyMap command for the item); without one, the item's
    // description or tooltip answers, and never silence: an item with no words says its own name and "has no description".
    public static Func<System.Windows.Forms.ToolStripItem, string> fDescribeItem;
    private static System.Collections.Generic.List<System.Windows.Forms.ToolStrip> lWatched = new System.Collections.Generic.List<System.Windows.Forms.ToolStrip>();

    public static void watchHelp(System.Windows.Forms.ToolStrip oStrip)
    {
        if (oStrip == null || lWatched.Contains(oStrip)) return;
        lWatched.Add(oStrip);
        oStrip.KeyDown += onMenuKeyDown;
        oStrip.Disposed += delegate(object oSender, EventArgs evArgs) { lWatched.Remove(oStrip); };
        oStrip.ItemAdded += delegate(object oSender, System.Windows.Forms.ToolStripItemEventArgs evArgs) { watchDropDown(evArgs.Item); };
        foreach (System.Windows.Forms.ToolStripItem oItem in oStrip.Items) watchDropDown(oItem);
    }

    private static void watchDropDown(System.Windows.Forms.ToolStripItem oItem)
    {
        System.Windows.Forms.ToolStripDropDownItem oDrop = oItem as System.Windows.Forms.ToolStripDropDownItem;
        if (oDrop == null) return;
        // Watched when it opens, so a menu filled or rebuilt later is covered too; one already filled, at once.
        oDrop.DropDownOpening += delegate(object oSender, EventArgs evArgs) { watchHelp(oDrop.DropDown); };
        if (oDrop.HasDropDownItems) watchHelp(oDrop.DropDown);
    }

    private static void onMenuKeyDown(object oSender, System.Windows.Forms.KeyEventArgs evArgs)
    {
        if (evArgs.KeyData != (System.Windows.Forms.Keys.Shift | System.Windows.Forms.Keys.F1)) return;
        evArgs.Handled = true;
        evArgs.SuppressKeyPress = true;
        cancel();
        System.Windows.Forms.ToolStrip oStrip = oSender as System.Windows.Forms.ToolStrip;
        System.Windows.Forms.ToolStripItem oSelected = null;
        if (oStrip != null) foreach (System.Windows.Forms.ToolStripItem oItem in oStrip.Items) if (oItem.Selected) { oSelected = oItem; break; }
        string sText = describeItem(oSelected);
        try { Homer.Log.info("Menu Shift+F1: " + itemName(oSelected) + " -- " + sText); } catch { }
        Say.sayForced(sText);
    }

    // describeItem: everything known about a menu item, as Shift+F1 says it.
    public static string describeItem(System.Windows.Forms.ToolStripItem oItem)
    {
        if (oItem == null) return "No menu item has focus.";
        string sText = "";
        if (fDescribeItem != null) { try { sText = (fDescribeItem(oItem) ?? "").Trim(); } catch (Exception oError) { try { Homer.Log.exception(oError); } catch { } } }
        if (sText.Length == 0) sText = joinSentences(oItem.AccessibleDescription, oItem.ToolTipText);
        System.Windows.Forms.ToolStripDropDownItem oDrop = oItem as System.Windows.Forms.ToolStripDropDownItem;
        if (sText.Length == 0 && oDrop != null && oDrop.HasDropDownItems)
            sText = itemName(oItem) + " opens a submenu of " + oDrop.DropDownItems.Count + (oDrop.DropDownItems.Count == 1 ? " item." : " items.");
        return sText.Length > 0 ? sText : itemName(oItem) + " has no description.";
    }

    // joinSentences: a summary and a longer description as one answer, each ending in a full stop, the second left
    // out when it only repeats the first.
    public static string joinSentences(string sFirst, string sSecond)
    {
        string sOne = (sFirst ?? "").Trim(), sTwo = (sSecond ?? "").Trim();
        if (sTwo.Length > 0 && string.Equals(sTwo.TrimEnd('.'), sOne.TrimEnd('.'), StringComparison.OrdinalIgnoreCase)) sTwo = "";
        if (sOne.Length > 0 && !sOne.EndsWith(".") && !sOne.EndsWith("?") && !sOne.EndsWith("!")) sOne += ".";
        return (sOne + (sOne.Length > 0 && sTwo.Length > 0 ? " " : "") + sTwo).Trim();
    }

    private static string itemName(System.Windows.Forms.ToolStripItem oItem)
    {
        if (oItem == null) return "";
        string sName = (oItem.Text ?? "").Replace("&&", "\u0001").Replace("&", "").Replace("\u0001", "&").Trim();
        if (sName.EndsWith("...")) sName = sName.Substring(0, sName.Length - 3).TrimEnd();
        return sName;
    }
}

} // namespace Homer
