// Paths.cs -- part of the shared Homer toolkit (namespace Homer).
//
// WHERE A HOMER APP PUTS ITS FILES, AND WHY THE NAMES ARE WHAT THEY ARE.
//
// A screen reader user moves through a folder listing by first letter. Nine
// folders whose names all begin with the same letter cost nine keystrokes each
// time; nine whose initials differ cost one. So every folder in the Homer
// layout starts with a different letter, and the letter is the fast way in:
//
//     c  configs     settings that decide how the program starts
//     d  data        databases and seed data
//     h  help        the documents: the guide, the tutorials, the history
//     e  exec        the program itself: .exe, .dll, .py, .vbs
//     s  scripts     scripts, add-ons and plugins that change behaviour later
//     l  logs        one file per session
//     r  results     what the program produced
//     t  templates   files a user copies and fills in
//     w  work        scratch: what one run leaves, the next run deletes
//
// ONE LETTER, ONE FOLDER (1.203.0, his ruling of 11 November 2026). The scratch
// folder was called temp, sharing its t with templates. Now t means templates and
// nothing else, in both trees, and scratch is work: w was free. A new session may
// delete whatever an earlier one left in work; clearWork does so once, at startup,
// and also deletes a temp folder an older version left in the per-user tree.
//
// THREE TREES, AND WHAT EACH HOLDS.
//
//   The INSTALLED tree, %ProgramFiles%\<App>, read-only to the user:
//       <App>\configs  <App>\data  <App>\exec  <App>\help
//       <App>\scripts  <App>\templates
//       and the documents at its root, where a person looking for the ReadMe
//       expects to find it.
//
//   The PER-USER tree, %LOCALAPPDATA%\<App>, which the program owns and writes:
//       <App>\configs  <App>\data  <App>\scripts  <App>\logs
//       <App>\results  <App>\work
//       No exec, no templates: those are shipped, not made.
//
//   The DEVELOPMENT folder, <App> on any drive and at any depth, stays flat. It is a git repository, and
//   every tool that reads one -- the compiler, the installer script, the
//   release script -- expects the source at the top. The structure is what the
//   build SHIPS INTO, not what the developer works in.
//
// READING AND WRITING. A setting shipped with the program is read from the
// installed tree; the user's own copy is written to the per-user tree and read
// first. configFile below does exactly that, which is the pattern every Homer
// app needs and none should write twice.
//
//     using Homer;
//     Paths.start("JobDo");
//     string sInix = Paths.configFile("JobDo.inix");   // the user's, else the shipped one
//     string sOut  = Paths.results();                  // where output goes
//     Paths.clearWork();                               // at startup, once
//
// Nothing here throws. A folder that cannot be made comes back as a path that
// does not exist, and the caller's own error handling deals with it.

using System;
using System.IO;
using System.Reflection;

namespace Homer {

public static class Paths
{
    private static string sAppName = "";

    // ------- starting -------

    // start: name the app, which is all this class needs. Call it once, beside
    // Log.start. Without it the name is taken from the running executable.
    public static bool start(string sAppNameGiven)
    {
        sAppName = (sAppNameGiven ?? "").Trim();
        return sAppName != "";
    }

    public static string appName
    {
        get
        {
            if (sAppName != "") return sAppName;
            try
            {
                Assembly oAssembly = Assembly.GetEntryAssembly();
                if (oAssembly != null)
                    sAppName = Path.GetFileNameWithoutExtension(oAssembly.Location);
            }
            catch (Exception)
            {
            }
            if (sAppName == "") sAppName = "Homer";
            return sAppName;
        }
    }

    // ------- the two trees -------

    // installedFolder: where the program was installed, which is the folder the
    // executable sits in, or its parent when the executable is in exec.
    public static string installedFolder
    {
        get
        {
            string sHere = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
            if (string.Equals(Path.GetFileName(sHere), "exec", StringComparison.OrdinalIgnoreCase))
                return Path.GetDirectoryName(sHere);
            return sHere;
        }
    }

    // localAppData: where the per-user trees are, normally %LOCALAPPDATA%.
    // A SANDBOX FOR TESTS (kit 1.462.0, 13 December 2026). A tutorial walk that the build plays and films pressed
    // Control+Shift+O and Enter in DbDo, and added a record to the person's own copy of AmericanPlaces, since its
    // per-user tree was the real one. When the HomerLocalAppData environment variable names a folder -- recordWalk
    // sets it for every walk the build plays -- that folder stands for %LOCALAPPDATA%, so the app's data, settings,
    // recent files and logs are the sandbox's, and nothing of the person's is touched.
    public static string localAppData()
    {
        string sSandbox = Environment.GetEnvironmentVariable("HomerLocalAppData");
        if (!string.IsNullOrEmpty(sSandbox))
        {
            try { Directory.CreateDirectory(sSandbox); } catch { }
            return sSandbox;
        }
        return Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
    }

    // userFolder: %LOCALAPPDATA%\<App>, which the program owns.
    public static string userFolder
    {
        get
        {
            return Path.Combine(localAppData(), appName);
        }
    }

    // ------- the folders, by the letter a user types -------
    //
    // Each returns a path in the PER-USER tree and makes it when it is missing,
    // because these are the ones a program writes to. The shipped counterparts
    // are below, and they are never created.

    public static string configs() { return madeUnder(userFolder, "configs"); }
    public static string data() { return madeUnder(userFolder, "data"); }
    public static string scripts() { return madeUnder(userFolder, "scripts"); }
    public static string logs() { return madeUnder(userFolder, "logs"); }
    public static string results() { return madeUnder(userFolder, "results"); }
    public static string work() { return madeUnder(userFolder, "work"); }
    public static string temp() { return work(); }   // the old name of work (1.203.0)

    // The shipped folders, read-only, never created here: a program that has to
    // create its own templates folder has no templates.
    public static string shippedConfigs() { return Path.Combine(installedFolder, "configs"); }
    public static string shippedData() { return Path.Combine(installedFolder, "data"); }
    public static string shippedExec() { return Path.Combine(installedFolder, "exec"); }
    // homerProgram: another Homer app's program -- its Program Files folder, under exec as the
    // Homer layout puts it or at the top as EdSharp's does, then Windows' registered App Paths;
    // "" when it is not installed. Here since 1.85.2, so media conversion can ask for HomerScribe
    // without the window frame; SuiteCommands.homerProgram calls this.
    public static string homerProgram(string sApp) {
        foreach (Environment.SpecialFolder oFolder in new Environment.SpecialFolder[] { Environment.SpecialFolder.ProgramFiles, Environment.SpecialFolder.ProgramFilesX86 }) {
            string sRoot = Environment.GetFolderPath(oFolder);
            if (string.IsNullOrEmpty(sRoot)) continue;
            foreach (string sTry in new string[] { System.IO.Path.Combine(sRoot, sApp, "exec", sApp + ".exe"), System.IO.Path.Combine(sRoot, sApp, sApp + ".exe") })
                if (System.IO.File.Exists(sTry)) return sTry;
        }
        try {
            using (Microsoft.Win32.RegistryKey oKey = Microsoft.Win32.Registry.LocalMachine.OpenSubKey(@"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\" + sApp + ".exe")) {
                string sValue = oKey == null ? null : oKey.GetValue("") as string;
                if (!string.IsNullOrEmpty(sValue) && System.IO.File.Exists(sValue.Trim('"'))) return sValue.Trim('"');
            }
        } catch (Exception) { }
        return "";
    }

    public static string shippedHelp() { return Path.Combine(installedFolder, "help"); }
    public static string shippedScripts() { return Path.Combine(installedFolder, "scripts"); }
        public static string shippedTemplates() { return Path.Combine(installedFolder, "templates"); }
    // userTemplates: %LOCALAPPDATA%\<App>\templates, templates installed for this person apart from the program
    // (1.293.1, 25 November 2026) -- a database too large to ship in the installer, such as DbDo's BrailleForum, put
    // here by a build on the developer's computer or, later, by a download. The program treats them as it treats the
    // shipped ones: it reads them and never writes them, and, like the shipped folder, it is not created here.
    public static string userTemplates() { return Path.Combine(userFolder, "templates"); }

    private static string madeUnder(string sParent, string sChild)
    {
        string sPath = Path.Combine(sParent, sChild);
        try { Directory.CreateDirectory(sPath); } catch (Exception) { }
        return sPath;
    }

    // ------- the pattern every app needs -------

    // configFile: the user's copy of a settings file, falling back to the one
    // that shipped with the program.
    //
    // This is the whole of "read the shipped default, write the user's change",
    // and it is written here once rather than in every app. The answer is always
    // a path in the per-user tree when one exists there, so a caller may write
    // to what it gets back.
    public static string configFile(string sFileName)
    {
        string sUser = Path.Combine(configs(), sFileName);
        if (File.Exists(sUser)) return sUser;
        string sShipped = Path.Combine(shippedConfigs(), sFileName);
        if (File.Exists(sShipped))
        {
            try { File.Copy(sShipped, sUser); return sUser; } catch (Exception) { }
            return sShipped;
        }
        return sUser;
    }

    // clearWork: empty the work folder, at startup, once, and delete the temp folder
    // an older version kept beside it. clearTemp is its old name.
    //
    // Anything still in there is what a previous run could not clean up after
    // itself, which is exactly what the folder is for: a crash leaves its
    // half-written files somewhere known rather than somewhere shared.
    // ------- only the local tree -------

    // moveFromRoaming: A HOMER APP KEEPS NOTHING UNDER %APPDATA% (1.43.49).
    // Its settings, data, scripts and logs are all under %LOCALAPPDATA%\<App>,
    // the tree this class names. An earlier version that kept files under
    // %APPDATA%\<App> -- the Roaming tree -- has them moved here the first
    // time the new version starts: each file to the same place under the local
    // tree, unless a file is already there, in which case the Roaming copy is
    // left and reported. The Roaming folder is removed once it is empty.
    // Returns one line per action, for the log; an empty list when there was
    // nothing to move. Call it once, after Log.start and before any setting is
    // read.
    public static System.Collections.Generic.List<string> moveFromRoaming()
    {
        System.Collections.Generic.List<string> lsLines = new System.Collections.Generic.List<string>();
        try
        {
            string sRoaming = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), appName);
            if (!Directory.Exists(sRoaming)) return lsLines;
            string sLocal = userFolder;
            foreach (string sFile in Directory.GetFiles(sRoaming, "*", SearchOption.AllDirectories))
            {
                string sRelative = sFile.Substring(sRoaming.Length).TrimStart('\\');
                string sTarget = Path.Combine(sLocal, sRelative);
                try
                {
                    if (File.Exists(sTarget))
                    {
                        lsLines.Add("roaming kept file=" + sFile + " reason=\"a file of that name is already at " + sTarget + "\"");
                        continue;
                    }
                    Directory.CreateDirectory(Path.GetDirectoryName(sTarget));
                    File.Move(sFile, sTarget);
                    lsLines.Add("roaming moved file=" + sFile + " to=" + sTarget);
                }
                catch (Exception oError)
                {
                    lsLines.Add("roaming kept file=" + sFile + " reason=\"" + oError.Message + "\"");
                }
            }
            // Folders now empty, deepest first, then the app's Roaming folder.
            string[] aFolders = Directory.GetDirectories(sRoaming, "*", SearchOption.AllDirectories);
            Array.Sort(aFolders, delegate(string sOne, string sTwo) { return sTwo.Length.CompareTo(sOne.Length); });
            foreach (string sFolder in aFolders)
            {
                try { if (Directory.GetFileSystemEntries(sFolder).Length == 0) Directory.Delete(sFolder); } catch (Exception) { }
            }
            try
            {
                if (Directory.GetFileSystemEntries(sRoaming).Length == 0)
                {
                    Directory.Delete(sRoaming);
                    lsLines.Add("roaming removed folder=" + sRoaming);
                }
            }
            catch (Exception) { }
        }
        catch (Exception oError)
        {
            lsLines.Add("roaming ERROR " + oError.Message);
        }
        return lsLines;
    }

    public static int clearWork()
    {
        int iRemoved = 0;
        try
        {
            DirectoryInfo oWork = new DirectoryInfo(work());
            foreach (FileInfo oFile in oWork.GetFiles())
            {
                try { oFile.Delete(); iRemoved++; } catch (Exception) { }
            }
            foreach (DirectoryInfo oFolder in oWork.GetDirectories())
            {
                try { oFolder.Delete(true); iRemoved++; } catch (Exception) { }
            }
            string sOld = Path.Combine(userFolder, "temp");
            if (Directory.Exists(sOld))
            {
                try { Directory.Delete(sOld, true); iRemoved++; } catch (Exception) { }
            }
        }
        catch (Exception)
        {
        }
        return iRemoved;
    }

    public static int clearTemp() { return clearWork(); }   // the old name of clearWork (1.203.0)

    // workFile: a name inside work that nothing else is using. tempFile is its old name.
    public static string workFile(string sExtension)
    {
        if (sExtension == null) sExtension = ".tmp";
        if (!sExtension.StartsWith(".")) sExtension = "." + sExtension;
        return Path.Combine(work(), appName + "-" +
            DateTime.Now.ToString("yyyyMMdd-HHmmss-fff") + sExtension);
    }

    public static string tempFile(string sExtension) { return workFile(sExtension); }
}

// =====================================================================================================================
// SOURCES -- ONE WAY TO READ A LAUNCH APP'S SOURCE PATHS (kit 1.422.0, 8 December 2026).
//
// Jamal: "a standard, smart way of interpreting source paths across all launch apps". Each launch app had its own
// splitter -- 2htm, extCheck and urlFido split on spaces and wanted double quotes around a path with a space, BatCon and
// HomerScribe had theirs -- so the same box meant different things in different apps. These are the rules, in one place,
// for every app (Python's paths.py has the same functions):
//
//   A LIST. Sources are separated by new lines or semicolons: the box takes "C:\My Docs; acb.org", and a list file holds
//   one a line. Spaces do not separate, so a path is typed verbatim and NO QUOTES ARE NEEDED: "C:\My Docs\a b.pdf" is one
//   source. Quotes are still accepted and removed, so an older saved box or a command line with them reads the same.
//   WHY NOT SPACES. A space is legal and common in Windows paths and a semicolon almost never is, so a semicolon can
//   separate reliably and a space cannot; Windows itself separates the folders of PATH with semicolons.
//   OLDER, SPACE-SEPARATED BOXES STILL WORK. A piece that is not itself a source, holding spaces, is split on spaces when
//   every word is a source on its own -- "acb.org afb.org nfb.org wbu.ngo", as urlFido and urlCheck offered it -- and
//   kept whole otherwise, so a mistyped path is reported as one path, not as three strange words.
//   A semicolon inside a real file name is kept: a line that exists on disk whole is never split.
//
//   WHAT A SOURCE IS, decided by looking, not guessing: the file system first, then the shape of the text.
//     folder    an existing folder: it stands for every file in it, as if \* followed (expandFiles does this)
//     file      an existing file
//     pattern   a path with * or ? in its last part, such as C:\Docs\*.pdf
//     list      @ and a file, such as @C:\urls.txt: each line of the file is a source; blank lines and lines starting
//               with # or ; are skipped. The @ is the usual mark of a response file, and it keeps a list apart from a
//               .txt file an app converts
//     url       a scheme (https://, http://, file://, ftp://), or an abbreviation of one: a domain, such as acb.org or
//               www.acb.org/news, becomes https://acb.org/news. reachableUrl tries https://www. and then http:// when
//               the first does not answer
//     missing   none of these: a path that is not there, said so plainly
//   A name like notes.txt that is not on disk is a missing file, not the web site notes.txt: a last part that is a common
//   file extension is never read as a domain.
//
//   A DOMAIN THAT MOVED is mended with a note, from dMovedDomains: wbu.org, which the World Blind Union no longer uses,
//   becomes wbu.ngo, its domain now -- saved boxes from older versions held wbu.org and failed.
//
//   %VARIABLES% are expanded, and a relative path is taken from the current folder, as a command prompt would.
// =====================================================================================================================
public static class Sources {
    public const string Folder = "folder", File = "file", Pattern = "pattern", List = "list", Url = "url", Missing = "missing";

    public static readonly System.Collections.Generic.Dictionary<string, string> dMovedDomains =
        new System.Collections.Generic.Dictionary<string, string>(StringComparer.OrdinalIgnoreCase) { { "wbu.org", "wbu.ngo" }, { "www.wbu.org", "wbu.ngo" } };

    static readonly string[] aFileExtensions = { "bat", "cmd", "csv", "doc", "docm", "docx", "epub", "exe", "htm", "html", "ini",
        "inix", "jpeg", "jpg", "js", "json", "log", "m4a", "md", "mov", "mp3", "mp4", "odt", "pdf", "png", "ppt", "pptx", "py",
        "rtf", "srt", "tsv", "txt", "wav", "xhtml", "xls", "xlsx", "xml", "zip" };

    static readonly System.Text.RegularExpressions.Regex reDomain = new System.Text.RegularExpressions.Regex(
        @"^(?<host>([a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?\.)+(?<tld>[a-z]{2,63}))(?<rest>(:\d+)?([/?#]\S*)?)$",
        System.Text.RegularExpressions.RegexOptions.IgnoreCase);

    // split: the sources a box or command line holds, each trimmed and unquoted, in order, duplicates kept.
    public static System.Collections.Generic.List<string> split(string sText) {
        var lOut = new System.Collections.Generic.List<string>();
        if (string.IsNullOrWhiteSpace(sText)) return lOut;
        foreach (string sLineRaw in sText.Replace("\r\n", "\n").Replace('\r', '\n').Split('\n')) {
            string sLine = unquote(sLineRaw);
            if (sLine.Length == 0) continue;
            if (kindOf(sLine) != Missing) { lOut.Add(sLine); continue; }
            foreach (string sPieceRaw in sLine.Split(';')) {
                string sPiece = unquote(sPieceRaw);
                if (sPiece.Length == 0) continue;
                if (sPiece.IndexOf('"') >= 0) { lOut.AddRange(quotedWords(sPiece)); continue; }
                if (kindOf(sPiece) != Missing || !System.Text.RegularExpressions.Regex.IsMatch(sPiece, @"\s")) { lOut.Add(sPiece); continue; }
                string[] aWords = System.Text.RegularExpressions.Regex.Split(sPiece, @"\s+");
                bool bAll = true;
                foreach (string sWord in aWords) if (sWord.Length > 0 && kindOf(sWord) == Missing) { bAll = false; break; }
                if (bAll) { foreach (string sWord in aWords) if (sWord.Length > 0) lOut.Add(sWord); }
                else lOut.Add(sPiece);
            }
        }
        return lOut;
    }

    // items: split, with each @list replaced by the sources it holds (lists within lists, three deep at most). What an app
    // reads its box with.
    public static System.Collections.Generic.List<string> items(string sText) { return flatten(split(sText), 0); }

    static System.Collections.Generic.List<string> flatten(System.Collections.Generic.List<string> lIn, int iDepth) {
        var lOut = new System.Collections.Generic.List<string>();
        foreach (string s in lIn) {
            if (iDepth < 3 && kindOf(s) == List) lOut.AddRange(flatten(listItems(s), iDepth + 1));
            else lOut.Add(s);
        }
        return lOut;
    }

    // join: sources written back into a box, separated by semicolons, verbatim, no quotes.
    public static string join(System.Collections.Generic.IEnumerable<string> lSources) {
        var lKept = new System.Collections.Generic.List<string>();
        foreach (string s in lSources) if (!string.IsNullOrWhiteSpace(s)) lKept.Add(s.Trim());
        return string.Join("; ", lKept.ToArray());
    }

    // kindOf: folder, file, pattern, list, url or missing, by the rules above.
    public static string kindOf(string sSource) {
        string s = unquote(sSource);
        if (s.Length == 0) return Missing;
        if (s.StartsWith("@") && s.Length > 1 && System.IO.File.Exists(localPath(s.Substring(1)))) return List;
        if (System.Text.RegularExpressions.Regex.IsMatch(s, @"^(https?|ftp|file)://", System.Text.RegularExpressions.RegexOptions.IgnoreCase)) return Url;
        string sLocal = localPath(s);
        try {
            if (System.IO.Directory.Exists(sLocal)) return Folder;
            if (System.IO.File.Exists(sLocal)) return File;
            string sLast = System.IO.Path.GetFileName(sLocal);
            if (sLast.IndexOfAny(new[] { '*', '?' }) >= 0) {
                string sDir = System.IO.Path.GetDirectoryName(sLocal);
                if (string.IsNullOrEmpty(sDir)) sDir = System.IO.Directory.GetCurrentDirectory();
                if (System.IO.Directory.Exists(sDir)) return Pattern;
            }
        } catch { }
        return domainUrl(s) != "" ? Url : Missing;
    }

    // normalizeUrl: a url as it should be fetched -- an abbreviation given its scheme, a moved domain mended -- or "".
    public static string normalizeUrl(string sSource) {
        string s = unquote(sSource);
        if (s.Length == 0) return "";
        var oScheme = System.Text.RegularExpressions.Regex.Match(s, @"^(?<scheme>(https?|ftp|file)://)(?<host>[^/:?#]+)(?<rest>.*)$", System.Text.RegularExpressions.RegexOptions.IgnoreCase);
        if (oScheme.Success) {
            string sMoved;
            if (dMovedDomains.TryGetValue(oScheme.Groups["host"].Value, out sMoved)) return oScheme.Groups["scheme"].Value + sMoved + oScheme.Groups["rest"].Value;
            return s;
        }
        return domainUrl(s);
    }

    // movedNote: a sentence saying a domain was mended, or "".
    public static string movedNote(string sSource) {
        string s = unquote(sSource).ToLowerInvariant();
        foreach (var kv in dMovedDomains)
            if (System.Text.RegularExpressions.Regex.IsMatch(s, @"(^|//)" + System.Text.RegularExpressions.Regex.Escape(kv.Key.ToLowerInvariant()) + @"($|[/:?#])"))
                return kv.Key + " has moved, so " + kv.Value + " is used in its place.";
        return "";
    }

    static string domainUrl(string s) {
        var oMatch = reDomain.Match(s);
        if (!oMatch.Success) return "";
        string sHost = oMatch.Groups["host"].Value, sRest = oMatch.Groups["rest"].Value;
        if (sRest.Length == 0 && Array.IndexOf(aFileExtensions, oMatch.Groups["tld"].Value.ToLowerInvariant()) >= 0) return "";
        string sMoved;
        if (dMovedDomains.TryGetValue(sHost, out sMoved)) sHost = sMoved;
        return "https://" + sHost.ToLowerInvariant() + sRest;
    }

    // reachableUrl: the first of the url, its https://www. form and its http:// form that answers, or the url itself when
    // none does (the app then reports the failure as it would have). Only a url the person abbreviated -- no scheme typed
    // -- is varied; a url typed whole is used as typed.
    public static string reachableUrl(string sSource, int iTimeoutMs = 8000) {
        string sUrl = normalizeUrl(sSource);
        if (sUrl == "") return "";
        bool bAbbreviated = !System.Text.RegularExpressions.Regex.IsMatch(unquote(sSource), @"^[a-z]+://", System.Text.RegularExpressions.RegexOptions.IgnoreCase);
        if (!bAbbreviated || answers(sUrl, iTimeoutMs)) return sUrl;
        string sHostRest = sUrl.Substring("https://".Length);
        var lTry = new System.Collections.Generic.List<string>();
        if (!sHostRest.StartsWith("www.", StringComparison.OrdinalIgnoreCase)) lTry.Add("https://www." + sHostRest);
        lTry.Add("http://" + sHostRest);
        foreach (string sTry in lTry) if (answers(sTry, iTimeoutMs)) return sTry;
        return sUrl;
    }

    static bool answers(string sUrl, int iTimeoutMs) {
        try {
            Web.configure();
            var oRequest = (System.Net.HttpWebRequest) System.Net.WebRequest.Create(sUrl);
            oRequest.Method = "GET";
            oRequest.Timeout = iTimeoutMs;
            oRequest.UserAgent = Web.userAgent();
            oRequest.AllowAutoRedirect = true;
            using (var oResponse = (System.Net.HttpWebResponse) oRequest.GetResponse()) return (int) oResponse.StatusCode < 400;
        } catch (System.Net.WebException oError) {
            var oResponse = oError.Response as System.Net.HttpWebResponse;
            // A server that answers at all, even 403 to a program, is there: the app's own fetch decides the rest.
            return oResponse != null && (int) oResponse.StatusCode != 404 && (int) oResponse.StatusCode < 500;
        } catch { return false; }
    }

    // expandFiles: the local files a source stands for -- a folder's files (and its subfolders' when bRecurse), a
    // pattern's matches, a file itself -- sorted case-insensitively. A url, list or missing source gives none.
    public static System.Collections.Generic.List<string> expandFiles(string sSource, bool bRecurse = false) {
        var lOut = new System.Collections.Generic.List<string>();
        string sLocal = localPath(unquote(sSource));
        var oOption = bRecurse ? System.IO.SearchOption.AllDirectories : System.IO.SearchOption.TopDirectoryOnly;
        try {
            switch (kindOf(sSource)) {
                case Folder: lOut.AddRange(System.IO.Directory.GetFiles(sLocal, "*", oOption)); break;
                case File: lOut.Add(System.IO.Path.GetFullPath(sLocal)); break;
                case Pattern:
                    string sDir = System.IO.Path.GetDirectoryName(sLocal);
                    if (string.IsNullOrEmpty(sDir)) sDir = System.IO.Directory.GetCurrentDirectory();
                    lOut.AddRange(System.IO.Directory.GetFiles(sDir, System.IO.Path.GetFileName(sLocal), oOption));
                    break;
            }
        } catch { }
        lOut.Sort(StringComparer.OrdinalIgnoreCase);
        return lOut;
    }

    // listItems: the sources a list file (@file) holds, one a line.
    public static System.Collections.Generic.List<string> listItems(string sSource) {
        var lOut = new System.Collections.Generic.List<string>();
        string s = unquote(sSource);
        if (s.StartsWith("@")) s = s.Substring(1);
        try {
            foreach (string sLineRaw in System.IO.File.ReadAllLines(localPath(s))) {
                string sLine = sLineRaw.Trim();
                if (sLine.Length == 0 || sLine.StartsWith("#") || sLine.StartsWith(";")) continue;
                lOut.AddRange(split(sLine));
            }
        } catch { }
        return lOut;
    }

    static string unquote(string s) {
        s = (s ?? "").Trim();
        if (s.Length >= 2 && s[0] == '"' && s[s.Length - 1] == '"') s = s.Substring(1, s.Length - 2).Trim();
        return s;
    }

    static string localPath(string s) {
        s = Environment.ExpandEnvironmentVariables(unquote(s));
        if (s.StartsWith("file://", StringComparison.OrdinalIgnoreCase)) { try { s = new Uri(s).LocalPath; } catch { } }
        return s;
    }

    static System.Collections.Generic.IEnumerable<string> quotedWords(string s) {
        foreach (System.Text.RegularExpressions.Match o in System.Text.RegularExpressions.Regex.Matches(s, "\"([^\"]*)\"|(\\S+)")) {
            string sWord = o.Groups[1].Success ? o.Groups[1].Value.Trim() : o.Groups[2].Value;
            if (sWord.Length > 0) yield return sWord;
        }
    }
}

} // namespace Homer (Paths.cs)
