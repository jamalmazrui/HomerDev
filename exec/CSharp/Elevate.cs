// Elevate.cs -- is there a newer version on the web, and would you like it?
//
// HomerDev shared class. "Elevate" is the Homer word for updating a program to
// its newest release (F11: elevate sounds like eleven). One class does it for
// every Homer app: ask GitHub for the latest release, compare it with the
// version this program was built from, and when asked, fetch the setup
// program and start it.
//
// AN APP CONFIGURES IT ONCE, at startup:
//
//   Elevate.configure("JamalMazrui", "HomerScribe", BuildVersion.Version);
//
// After that Lbc's Help box adds a version section and offers the update, and
// an app can call Elevate.check() or Elevate.update() from its own F11.
//
// THE CHECK NEVER HANGS THE PROGRAM. It uses its own request with a short
// timeout rather than Web.getPage's minute, because it runs inside a Help box
// on a machine that may be offline. A failed check is an answer ("could not
// be checked"), not an exception.
//
// WHAT COUNTS AS THE LATEST: the release GitHub marks latest, at
// api.github.com/repos/<owner>/<repo>/releases/latest. Its tag_name, with a
// leading "v" removed, is the version; its asset named <repo>_setup.exe is
// what update() fetches. The JSON is read with two small regular expressions
// rather than a parser, because those two fields are all that is wanted and a
// parser is a dependency.
//
// THE DOWNLOAD IS CHECKED BEFORE IT RUNS (kit 1.273.0, 22 November 2026, a
// learning from ScanMaster). GitHub lists each asset's size and, for newer
// releases, its SHA-256 digest. update() compares the file it fetched with
// both, and a file that does not match is deleted rather than started, so a
// cut-off or altered download never runs. A release without a digest is
// checked by size alone, as before nothing was checked at all.

// A CHECK AT LAUNCH (kit 1.411.0, 6 December 2026, Jamal's request: "Make every Homer app silently check for an update
// when launching"; revised 7 December 2026, kit 1.413.0: "If present, say 'F11 to elevate'. If not, say 'Latest
// version'."). configure starts it, so every app that configures Elevate gets it with no code of its own. It runs on a
// background thread, says nothing when the web cannot be reached, and speaks only through the app's own window, once one is open and the
// app has had four seconds to say its own opening words -- so a command-line run, which opens no window, stays silent.
// An answer is kept for an hour in %LOCALAPPDATA%\HomerDev\elevate-<repo>.txt, so a build's many test launches do not
// spend GitHub's sixty unsigned questions an hour. F11 itself always asks afresh.

using System;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using System.Windows.Forms;

namespace Homer
{
    public static class Elevate
    {
        // The outcome of a check, so callers can word themselves.
        public const int iNotConfigured = -2;
        public const int iCheckFailed = -1;
        public const int iCurrent = 0;
        public const int iNewer = 1;

        const int iTimeoutMs = 8000;
        const string sApiFormat = "https://api.github.com/repos/{0}/{1}/releases/latest";

        static long iSetupSizeFound = 0;
        static string sLatestFound = "";
        static string sOwner = "";
        static string sRepo = "";
        static string sSetupDigestFound = "";
        static string sSetupUrlFound = "";
        static string sThisVersion = "";

        public static bool isConfigured
        {
            get { return sOwner != "" && sRepo != "" && sThisVersion != ""; }
        }

        public static string thisVersion { get { return sThisVersion; } }
        public static string latestVersion { get { return sLatestFound; } }
        public static string setupUrl { get { return sSetupUrlFound; } }

        public static string repoUrl
        {
            get { return "https://github.com/" + sOwner + "/" + sRepo; }
        }

        public static bool configure(string sOwnerIn, string sRepoIn, string sVersionIn)
        {
            sOwner = (sOwnerIn ?? "").Trim();
            sRepo = (sRepoIn ?? "").Trim();
            sThisVersion = (sVersionIn ?? "").Trim();
            sLatestFound = "";
            sSetupUrlFound = "";
            sSetupDigestFound = "";
            iSetupSizeFound = 0;
            if (isConfigured) startLaunchCheck();
            return isConfigured;
        }

        // ---- the silent check at launch ----

        const int iLaunchQuietMs = 4000;
        const int iLaunchWaitMs = 60000;
        // THE TWO ANSWERS (kit 1.413.0, 7 December 2026, Jamal's revision): "F11 to elevate" when a newer release is on
        // the web, "Latest version" when this one is the newest. Offline, or refused, it still says nothing.
        const string sLaunchNewer = "F11 to elevate";
        const string sLaunchLatest = "Latest version";
        static readonly object oCheckLock = new object();
        static bool bLaunchStarted = false;

        // Set false before configure to skip the launch check (a program with no F11, or a test).
        public static bool launchCheck = true;

        static void startLaunchCheck()
        {
            if (!launchCheck || bLaunchStarted) return;
            // A test script's launch (recordWalk, uiCheck, the Axe scans) sets HomerLaunchCheck=0, so no version answer
            // lands in what it records (kit 1.413.0).
            if (Environment.GetEnvironmentVariable("HomerLaunchCheck") == "0") return;
            bLaunchStarted = true;
            int iStartTick = Environment.TickCount;
            try
            {
                System.Threading.Thread oThread = new System.Threading.Thread(delegate() { launchCheckWork(iStartTick); });
                oThread.IsBackground = true;
                oThread.Name = "Elevate launch check";
                oThread.Start();
            }
            catch { }
        }

        static string cachePath()
        {
            string sBase = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            if (string.IsNullOrEmpty(sBase)) return "";
            return Path.Combine(Path.Combine(sBase, "HomerDev"), "elevate-" + sRepo + ".txt");
        }

        static string cachedLatest()
        {
            // The latest version found within the hour, or "".
            try
            {
                string sPath = cachePath();
                if (sPath == "" || !File.Exists(sPath)) return "";
                if ((DateTime.UtcNow - File.GetLastWriteTimeUtc(sPath)).TotalMinutes > 60) return "";
                return File.ReadAllText(sPath).Trim();
            }
            catch { return ""; }
        }

        static void keepLatest(string sLatest)
        {
            try
            {
                string sPath = cachePath();
                if (sPath == "" || sLatest == "") return;
                Directory.CreateDirectory(Path.GetDirectoryName(sPath));
                File.WriteAllText(sPath, sLatest);
            }
            catch { }
        }

        static void launchCheckWork(int iStartTick)
        {
            try
            {
                string sLatest = cachedLatest();
                if (sLatest == "")
                {
                    int iOutcome = check();
                    if (iOutcome != iCurrent && iOutcome != iNewer) return;   // offline or refused: silent
                    sLatest = sLatestFound;
                    keepLatest(sLatest);
                }
                bool bNewer = isNewer(sLatest, sThisVersion);
                // Wait for the app's window, and for its own opening words to be said.
                Form oForm = null;
                while (unchecked(Environment.TickCount - iStartTick) < iLaunchWaitMs)
                {
                    try { if (Application.OpenForms.Count > 0) oForm = Application.OpenForms[0]; } catch { oForm = null; }
                    if (oForm != null && oForm.IsHandleCreated && unchecked(Environment.TickCount - iStartTick) >= iLaunchQuietMs) break;
                    oForm = null;
                    System.Threading.Thread.Sleep(250);
                }
                if (oForm == null) return;   // no window: a command-line run stays silent
                string sSentence = bNewer ? sLaunchNewer : sLaunchLatest;
                oForm.BeginInvoke((MethodInvoker)delegate() { speakLaunch(sSentence); });
            }
            catch { }
        }

        static void speakLaunch(string sSentence)
        {
            // Through the kit's Say, found when it runs, so Elevate still compiles alone.
            try
            {
                Type oSay = Type.GetType("Homer.Say");
                if (oSay == null)
                    foreach (System.Reflection.Assembly oAssembly in AppDomain.CurrentDomain.GetAssemblies())
                    {
                        oSay = oAssembly.GetType("Homer.Say");
                        if (oSay != null) break;
                    }
                if (oSay == null) return;
                System.Reflection.MethodInfo oMethod = oSay.GetMethod("sayForced", new Type[] { typeof(string) });
                if (oMethod != null) oMethod.Invoke(null, new object[] { sSentence });
            }
            catch { }
        }

        public static int check()
        {
            // Asks GitHub once. Returns one of the outcome constants (iCurrent, iNewer and the rest); on iCurrent
            // or iNewer, latestVersion and setupUrl are filled in.
            if (!isConfigured) return iNotConfigured;
            lock (oCheckLock) { return checkLocked(); }
        }

        static int checkLocked()
        {
            // check's work, one at a time: the launch check and F11 may ask at once.
            Match oAsset, oTag;
            string sBody, sJsonTag, sJsonUrl;
            sBody = fetch(string.Format(sApiFormat, sOwner, sRepo));
            if (sBody == "") return iCheckFailed;
            oTag = Regex.Match(sBody, "\"tag_name\"\\s*:\\s*\"([^\"]+)\"");
            if (!oTag.Success) return iCheckFailed;
            sJsonTag = oTag.Groups[1].Value.Trim();
            if (sJsonTag.StartsWith("v") || sJsonTag.StartsWith("V")) sJsonTag = sJsonTag.Substring(1);
            sLatestFound = sJsonTag;
            // The setup program among the assets: <repo>_setup.exe, any case.
            oAsset = Regex.Match(sBody, "\"browser_download_url\"\\s*:\\s*\"([^\"]*" + Regex.Escape(sRepo) + "_setup\\.exe)\"", RegexOptions.IgnoreCase);
            sJsonUrl = oAsset.Success ? oAsset.Groups[1].Value : "";
            sSetupUrlFound = sJsonUrl;
            sSetupDigestFound = "";
            iSetupSizeFound = 0;
            if (oAsset.Success)
            {
                // The asset's own fields come before its browser_download_url, after the one before it.
                int iStart = sBody.LastIndexOf("\"browser_download_url\"", Math.Max(0, oAsset.Index - 1), StringComparison.Ordinal);
                string sAssetText = sBody.Substring(iStart < 0 ? 0 : iStart + 1, oAsset.Index - (iStart < 0 ? 0 : iStart + 1));
                Match oSize = Regex.Match(sAssetText, "\"size\"\\s*:\\s*(\\d+)");
                Match oDigest = Regex.Match(sAssetText, "\"digest\"\\s*:\\s*\"sha256:([0-9a-fA-F]{64})\"");
                long iSize;
                if (oSize.Success && long.TryParse(oSize.Groups[1].Value, out iSize)) iSetupSizeFound = iSize;
                if (oDigest.Success) sSetupDigestFound = oDigest.Groups[1].Value.ToLowerInvariant();
            }
            keepLatest(sLatestFound);
            return isNewer(sLatestFound, sThisVersion) ? iNewer : iCurrent;
        }

        public static bool isNewer(string sRemote, string sLocal)
        {
            // True when sRemote is a later version than sLocal. Versions that do
            // not parse compare as text, so a strange tag still gets an answer.
            Version oLocal, oRemote;
            if (Version.TryParse(sRemote, out oRemote) && Version.TryParse(sLocal, out oLocal)) return oRemote > oLocal;
            return string.CompareOrdinal(sRemote, sLocal) > 0;
        }

        public static string describe(int iOutcome)
        {
            // The sentence the Help box shows for an outcome of check().
            if (iOutcome == iNotConfigured) return "";
            if (iOutcome == iCheckFailed) return "This is version " + sThisVersion + ". The web could not be checked for a newer one.";
            if (iOutcome == iNewer) return "This is version " + sThisVersion + ". Version " + sLatestFound + " is on the web.";
            return "This is version " + sThisVersion + ", the newest on the web.";
        }

        public static bool update()
        {
            // Fetches the setup program found by check() into the temporary
            // folder and starts it. The setup program asks for elevation itself
            // and closes this program when it needs to. Returns false when
            // nothing could be started; the caller says so.
            string sFile;
            if (sSetupUrlFound == "" && check() < iCurrent) return false;
            if (sSetupUrlFound == "") return false;
            sFile = Path.Combine(Path.GetTempPath(), sRepo + "_setup.exe");
            try
            {
                if (File.Exists(sFile)) File.Delete(sFile);
                using (WebClient oClient = new WebClient())
                {
                    oClient.Headers[HttpRequestHeader.UserAgent] = Web.userAgent();
                    oClient.DownloadFile(sSetupUrlFound, sFile);
                }
                if (!File.Exists(sFile) || new FileInfo(sFile).Length == 0) return false;
                if (!matchesRelease(sFile))
                {
                    try { File.Delete(sFile); } catch (Exception) { }
                    return false;
                }
                Process.Start(sFile);
                return true;
            }
            catch { return false; }
        }

        static bool matchesRelease(string sFile)
        {
            // True when the fetched setup program has the size and SHA-256 digest GitHub lists for it; a value
            // GitHub did not list is not checked. The outcome goes to the log either way.
            long iLength = new FileInfo(sFile).Length;
            if (iSetupSizeFound > 0 && iLength != iSetupSizeFound)
            {
                Log.info("Elevate: the setup program is " + iLength + " bytes, but the release lists " + iSetupSizeFound + "; not started");
                return false;
            }
            if (sSetupDigestFound == "")
            {
                Log.info("Elevate: the release lists no digest; the setup program was checked by size alone");
                return true;
            }
            string sHash;
            using (SHA256 oSha = SHA256.Create())
            using (FileStream oStream = File.OpenRead(sFile))
            {
                sHash = BitConverter.ToString(oSha.ComputeHash(oStream)).Replace("-", "").ToLowerInvariant();
            }
            if (sHash != sSetupDigestFound)
            {
                Log.info("Elevate: the setup program's SHA-256 is " + sHash + ", but the release lists " + sSetupDigestFound + "; not started");
                return false;
            }
            Log.info("Elevate: the setup program matches the release's size and SHA-256 digest");
            return true;
        }

        public static bool offer(IWin32Window oOwner)
        {
            // The whole conversation in one call, for an F11 handler: check,
            // say what was found, and update if the person says yes. Returns
            // true when the setup program was started.
            DialogResult oAnswer;
            int iOutcome;
            iOutcome = check();
            if (iOutcome == iNotConfigured) return false;
            if (iOutcome == iCheckFailed)
            {
                LbcMessage.show(oOwner, describe(iOutcome), "Version", MessageBoxButtons.OK, MessageBoxIcon.Information);
                return false;
            }
            oAnswer = LbcMessage.show(oOwner, describe(iOutcome) + "\r\n\r\nUpdate to it now?", "Version",
                MessageBoxButtons.YesNo, MessageBoxIcon.Question,
                iOutcome == iNewer ? MessageBoxDefaultButton.Button1 : MessageBoxDefaultButton.Button2);
            if (oAnswer != DialogResult.Yes) return false;
            if (update()) return true;
            LbcMessage.show(oOwner, "The setup program could not be fetched. It is at " + repoUrl + "/releases.", "Version",
                MessageBoxButtons.OK, MessageBoxIcon.Information);
            return false;
        }

        static string fetch(string sUrl)
        {
            // GitHub's API refuses a request with no User-Agent, so one is
            // sent; the short timeout is the point of this method.
            try
            {
                Web.configure();
                HttpWebRequest oRequest = (HttpWebRequest)WebRequest.Create(sUrl);
                oRequest.Method = "GET";
                oRequest.UserAgent = Web.userAgent();
                oRequest.Accept = "application/vnd.github+json";
                oRequest.Timeout = iTimeoutMs;
                oRequest.ReadWriteTimeout = iTimeoutMs;
                using (HttpWebResponse oResponse = (HttpWebResponse)oRequest.GetResponse())
                using (StreamReader oReader = new StreamReader(oResponse.GetResponseStream()))
                {
                    return oReader.ReadToEnd();
                }
            }
            catch { return ""; }
        }
    }
}
