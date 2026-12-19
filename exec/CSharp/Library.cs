// Library.cs -- the client of a Homer app's database library, for Homer Tools (kit 1.333.0, 30 November 2026; auditSchema and Get Database's role, 1.337.0).
//
// Copyright 2006-2026 by Jamal Mazrui
// MIT License. See License.md, which carries the terms in full.
//
// WHY THIS EXISTS
//
// DbDo's library offers public databases from GitHub releases, listed in a registry file, library.inix, the way an
// installer offers its components (the plan agreed with ChatGPT, DbDoLibrary_Claude3.md). This is the client: it reads
// the registry, decides each database's verb (Install, Update, Reinstall), installs one database safely, removes one,
// and recovers after a crash. Its auditSchema holds the rules a shared database is audited by, which DbDo's Get Database
// (Jamal, 30 November 2026: "after auditing it for conformance with DbDo specs, ensuring it is a valid db file") and
// this client's install both apply.
//
// It lives in the kit so any Homer app with databases to share can use it, and so the kit's testLibrary proves it in
// every kit build against a local fixture (cycle 3 of the plan), before anything is published.
//
// WHAT IT HOLDS NO KNOWLEDGE OF. It opens no database and holds no driver: the app passes checkDatabase, which opens
// the file the app's way (DbDo by ODBC) and says what is wrong with it. This class checks what needs no driver: the
// SQLite header, sizes, hashes, the zip's contents and the identity rule. It shows no dialog: the app's dialog calls it
// and speaks its results.
//
// THE MANAGED FOLDER. Each database lives at <root>\<id>\<id>.db, and <root>\installed.inix records, per id, what the
// library put there: version, hash, origin (library or added), source and when. Only a database recorded there is ever
// removed; editable copies, notes, settings and shipped templates are never touched.
//
// SAFE REPLACEMENT, in order: check free space; take the database's lock (a named mutex, shared by every instance of
// the app); refuse while it is open in a window or journal files sit beside it; download into a uniquely named file in
// the same folder; check size and SHA-256; check the zip holds exactly <id>.db at the size the registry gives; expand it
// beside the live file; check its hash, header and the app's own check; record "swapping" in installed.inix; swap it in
// with File.Replace, keeping the old copy as a backup; record "installed"; delete the backup. A crash in between is
// mended by recover() at the next start: the live file's hash says which side of the swap it is on.
//
// C# 5, as the .NET Framework's own csc compiles it for DbDo, EdSharp and FileDir.

using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Net;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;

namespace Homer {

// One database offered by the registry.
public sealed class LibraryEntry {
    public bool bAvailable = true;
    public long iDbSize, iSize;
    public string sDbSha256 = "", sId = "", sKind = "", sLicense = "", sNeeds = "", sOffer = "", sSha256 = "", sShip = "",
        sSource = "", sSummary = "", sTitle = "", sUrl = "", sVersion = "";
    // formerly: the names this database had before, comma separated (17 December 2026, BestBooks became BestBooks2026).
    public string sFormerly = "";
}

// The outcome of one action, for the app's Results message and its log.
public sealed class LibraryResult {
    public bool bDone;
    public string sId = "", sOutcome = "", sProblem = "", sVersion = "";
    public List<string> lsAdvice = new List<string>();
    public List<string> lsLog = new List<string>();

    public LibraryResult note(string sText) { lsLog.Add(sText); return this; }
    public LibraryResult fail(string sOutcomeGiven, string sProblemGiven) {
        bDone = false; sOutcome = sOutcomeGiven; sProblem = sProblemGiven; lsLog.Add(sOutcomeGiven + ": " + sProblemGiven); return this;
    }
    public LibraryResult succeed(string sOutcomeGiven) { bDone = true; sOutcome = sOutcomeGiven; lsLog.Add(sOutcomeGiven); return this; }
}

// What the app's own check found in a database: problems refuse it; advice is told but does not.
public sealed class LibraryAudit {
    public List<string> lsAdvice = new List<string>();
    public List<string> lsProblems = new List<string>();
}

// How a file reaches the managed folder. The fixture copies from a folder; the web transport downloads.
public interface ILibraryTransport {
    // Fetches sUrl into sTarget, calling fProgress with bytes so far and bytes expected (0 when unknown). Answers ""
    // on success, else what went wrong.
    string fetch(string sUrl, string sTarget, Action<long, long> fProgress, CancellationToken token);
}

// A local file, a file:/// address, or an address under a mapped prefix (the fixture's stand-in for GitHub).
public sealed class LibraryFileTransport : ILibraryTransport {
    public Dictionary<string, string> dPrefixes = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);

    public string localPath(string sUrl) {
        foreach (KeyValuePair<string, string> kv in dPrefixes)
            if (sUrl.StartsWith(kv.Key, StringComparison.OrdinalIgnoreCase)) return Path.Combine(kv.Value, sUrl.Substring(kv.Key.Length).Replace('/', Path.DirectorySeparatorChar));
        return Library.pathFromInput(sUrl);
    }

    public string fetch(string sUrl, string sTarget, Action<long, long> fProgress, CancellationToken token) {
        string sFrom = localPath(sUrl);
        if (!File.Exists(sFrom)) return "no file at " + sFrom;
        long iTotal = new FileInfo(sFrom).Length, iDone = 0;
        byte[] aBuffer = new byte[1024 * 1024];
        using (FileStream fIn = File.OpenRead(sFrom))
        using (FileStream fOut = new FileStream(sTarget, FileMode.CreateNew, FileAccess.Write)) {
            int iRead;
            while ((iRead = fIn.Read(aBuffer, 0, aBuffer.Length)) > 0) {
                if (token.IsCancellationRequested) return "cancelled";
                fOut.Write(aBuffer, 0, iRead);
                iDone += iRead;
                if (fProgress != null) fProgress(iDone, iTotal);
            }
        }
        return "";
    }
}

// An https address, redirects followed (GitHub sends a release asset on to its storage host).
public sealed class LibraryWebTransport : ILibraryTransport {
    public string sUserAgent = "Homer-Library";
    public int iTimeoutMs = 60000;

    public string fetch(string sUrl, string sTarget, Action<long, long> fProgress, CancellationToken token) {
        if (!sUrl.StartsWith("https://", StringComparison.OrdinalIgnoreCase) && !sUrl.StartsWith("http://", StringComparison.OrdinalIgnoreCase))
            return "not a web address: " + sUrl;
        try {
            ServicePointManager.SecurityProtocol |= SecurityProtocolType.Tls12;
            HttpWebRequest request = (HttpWebRequest)WebRequest.Create(sUrl);
            request.UserAgent = sUserAgent;
            request.AllowAutoRedirect = true;
            request.Timeout = iTimeoutMs;
            request.ReadWriteTimeout = iTimeoutMs;
            using (HttpWebResponse response = (HttpWebResponse)request.GetResponse())
            using (Stream sIn = response.GetResponseStream())
            using (FileStream fOut = new FileStream(sTarget, FileMode.CreateNew, FileAccess.Write)) {
                long iTotal = response.ContentLength > 0 ? response.ContentLength : 0, iDone = 0;
                byte[] aBuffer = new byte[256 * 1024];
                int iRead;
                while ((iRead = sIn.Read(aBuffer, 0, aBuffer.Length)) > 0) {
                    if (token.IsCancellationRequested) return "cancelled";
                    fOut.Write(aBuffer, 0, iRead);
                    iDone += iRead;
                    if (fProgress != null) fProgress(iDone, iTotal);
                }
            }
            return "";
        } catch (WebException oError) {
            HttpWebResponse response = oError.Response as HttpWebResponse;
            return response != null ? "the web answered " + (int)response.StatusCode + " " + response.StatusDescription : oError.Message;
        } catch (Exception oError) {
            return oError.Message;
        }
    }
}

// The registry, read and checked.
public sealed class LibraryRegistry {
    public const string Format = "1";
    public const long MaxRegistryBytes = 1024 * 1024;
    public bool bFresh;
    public string sApp = "", sReadAt = "";
    public List<LibraryEntry> lEntries = new List<LibraryEntry>();

    public LibraryEntry find(string sId) {
        foreach (LibraryEntry entry in lEntries) if (string.Equals(entry.sId, sId, StringComparison.OrdinalIgnoreCase)) return entry;
        return null;
    }

    // parse: the registry's text, checked as the plan asks -- a known format, no duplicate names, known kinds, every
    // address inside the library repository's release downloads, every name a safe identity. Answers null and sets
    // sProblem when anything is wrong, since a registry half believed is worse than none.
    public static LibraryRegistry parse(string sText, string sAllowedPrefix, out string sProblem) {
        sProblem = "";
        if (sText == null || sText.Length == 0) { sProblem = "the registry is empty"; return null; }
        if (Encoding.UTF8.GetByteCount(sText) > MaxRegistryBytes) { sProblem = "the registry is larger than 1 MB"; return null; }
        List<InixCodec.Section> lsSections = InixCodec.parseLines(sText.Replace("\r\n", "\n").Split('\n'));
        LibraryRegistry registry = new LibraryRegistry();
        string sFormat = "";
        HashSet<string> setSeen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (InixCodec.Section section in lsSections) {
            if (string.Equals(section.Name, "Global", StringComparison.OrdinalIgnoreCase)) {
                sFormat = section.get("format") ?? "";
                registry.sApp = section.get("app") ?? "";
                continue;
            }
            string sId = section.Name ?? "";
            if (!Library.isSafeId(sId)) { sProblem = "the registry names an unsafe identity, " + sId; return null; }
            if (!setSeen.Add(sId)) { sProblem = "the registry names " + sId + " twice"; return null; }
            LibraryEntry entry = new LibraryEntry();
            entry.sId = sId;
            entry.sTitle = section.get("title") ?? sId;
            entry.sKind = section.get("kind") ?? "";
            entry.sOffer = section.get("offer") ?? "extra";
            entry.sShip = section.get("ship") ?? "";
            entry.sSummary = section.get("summary") ?? "";
            entry.sVersion = section.get("version") ?? "";
            entry.sUrl = section.get("url") ?? "";
            entry.sSha256 = (section.get("sha256") ?? "").ToLowerInvariant();
            entry.sDbSha256 = (section.get("dbSha256") ?? "").ToLowerInvariant();
            entry.sLicense = section.get("license") ?? "";
            entry.sSource = section.get("source") ?? "";
            entry.sNeeds = section.get("needs") ?? "";
            entry.sFormerly = section.get("formerly") ?? "";
            foreach (string sOld in entry.sFormerly.Split(new char[] { ',' }, StringSplitOptions.RemoveEmptyEntries))
                if (!Library.isSafeId(sOld.Trim())) { sProblem = sId + " names an unsafe former name, " + sOld.Trim(); return null; }
            entry.bAvailable = !string.Equals(section.get("available") ?? "", "no", StringComparison.OrdinalIgnoreCase);
            long.TryParse(section.get("size") ?? "", NumberStyles.Integer, CultureInfo.InvariantCulture, out entry.iSize);
            long.TryParse(section.get("dbSize") ?? "", NumberStyles.Integer, CultureInfo.InvariantCulture, out entry.iDbSize);
            // KNOWLEDGEBASE, ONE WORD (13 December 2026, Jamal): the library's words are now knowledgebases and trails.
            // The registry keeps writing "knowledge base", which every DbDo already installed accepts, and "knowledgebase"
            // is accepted as well, so a later registry may write it once those installs have updated.
            if (entry.sKind == "knowledgebase") entry.sKind = "knowledge base";
            if (entry.sKind != "knowledge base" && entry.sKind != "trail" && entry.sKind != "sample") { sProblem = sId + " has an unknown kind, " + entry.sKind; return null; }
            if (Library.versionKey(entry.sVersion) == null) { sProblem = sId + " has no version the library can read"; return null; }
            if (entry.bAvailable) {
                if (!entry.sUrl.StartsWith(sAllowedPrefix, StringComparison.OrdinalIgnoreCase)) { sProblem = sId + "'s address is outside the library: " + entry.sUrl; return null; }
                if (entry.iSize <= 0 || entry.iDbSize <= 0) { sProblem = sId + " has no size"; return null; }
                if (!Regex.IsMatch(entry.sSha256, "^[0-9a-f]{64}$")) { sProblem = sId + " has no SHA-256"; return null; }
            }
            registry.lEntries.Add(entry);
        }
        if (sFormat != Format) { sProblem = sFormat.Length == 0 ? "the registry does not say its format" : "the registry's format, " + sFormat + ", is newer than this program knows"; return null; }
        registry.lEntries.Sort(delegate(LibraryEntry a, LibraryEntry b) { return string.Compare(a.sTitle.ToLowerInvariant(), b.sTitle.ToLowerInvariant(), StringComparison.Ordinal); });
        return registry;
    }
}

public sealed class Library {
    public const string Added = "added", FromLibrary = "library", Installed = "installed", Swapping = "swapping";
    public static readonly byte[] aSqliteHeader = Encoding.ASCII.GetBytes("SQLite format 3\0");
    public static readonly string[] asReserved = { "aux", "con", "global", "nul", "prn",
        "com1", "com2", "com3", "com4", "com5", "com6", "com7", "com8", "com9", "lpt1", "lpt2", "lpt3", "lpt4", "lpt5", "lpt6", "lpt7", "lpt8", "lpt9" };
    public const long MaxDatabaseBytes = 2L * 1024 * 1024 * 1024;

    // What the app supplies. Each has a safe default, so the fixture sets only what it tests.
    public string sApp = "Homer", sAppVersion = "", sRoot = "";
    public Func<string, string, LibraryAudit> fCheckDatabase = null;   // (path, expected id or "") -> what is wrong
    public Func<string, bool> fIsOpen = null;                           // a path open in one of the app's windows
    public Func<string, long> fFreeBytes = null;                        // free bytes on the drive of a path
    public Func<string, string> fShippedVersion = null;                 // id -> the proven version of a shipped copy, or ""
    public Func<string, string> fShippedPath = null;                    // id -> the shipped copy's path, or ""
    public Action<string> fLog = null;

    public Library(string sRootGiven, string sAppGiven) { sRoot = sRootGiven; sApp = sAppGiven; }

    public string manifestPath { get { return Path.Combine(sRoot, "installed.inix"); } }
    public string databasePath(string sId) { return Path.Combine(Path.Combine(sRoot, sId), sId + ".db"); }
    public string registryCachePath { get { return Path.Combine(sRoot, "library.inix"); } }

    private void log(string sText) { if (fLog != null) fLog("library: " + sText); }

    // ---- identity, versions, hashes --------------------------------------------------------------------------------

    // kindWord: a library kind as people read it (13 December 2026): "knowledgebase", one word, like database; "trail";
    // "sample". The registry's value for the first stays "knowledge base", for the DbDo already installed.
    public static string kindWord(string sKind)
    {
        string s = (sKind ?? "").Trim().ToLowerInvariant();
        if (s == "knowledge base" || s == "knowledgebase") return "knowledgebase";
        return s;
    }

    // isSafeId: letters, digits, hyphen and underscore, starting with a letter, at most 64, never a Windows device
    // name or Global -- the same rule as the kit's publishLibrary.
    public static bool isSafeId(string sId) {
        if (string.IsNullOrEmpty(sId) || !Regex.IsMatch(sId, "^[A-Za-z][A-Za-z0-9_-]{0,63}$")) return false;
        foreach (string s in asReserved) if (string.Equals(s, sId, StringComparison.OrdinalIgnoreCase)) return false;
        return true;
    }

    // versionKey: yyyy.m.d.n as numbers, so 2026.12.1.1 sorts after 2026.11.30.2. Null when unreadable.
    public static long[] versionKey(string sVersion) {
        if (string.IsNullOrEmpty(sVersion)) return null;
        string[] aParts = sVersion.Trim().Split('.');
        long[] aKey = new long[aParts.Length];
        for (int i = 0; i < aParts.Length; i++) if (!long.TryParse(aParts[i], NumberStyles.None, CultureInfo.InvariantCulture, out aKey[i])) return null;
        return aKey;
    }

    // compareVersions: below zero when a is older, zero when the same, above zero when newer; "" is oldest.
    public static int compareVersions(string sA, string sB) {
        long[] aA = versionKey(sA), aB = versionKey(sB);
        if (aA == null || aB == null) return (aA == null ? 0 : 1) - (aB == null ? 0 : 1);
        for (int i = 0; i < Math.Max(aA.Length, aB.Length); i++) {
            long iA = i < aA.Length ? aA[i] : 0, iB = i < aB.Length ? aB[i] : 0;
            if (iA != iB) return iA < iB ? -1 : 1;
        }
        return 0;
    }

    public static string fileSha256(string sPath) {
        using (SHA256 sha = SHA256.Create())
        using (FileStream f = File.OpenRead(sPath)) {
            StringBuilder sb = new StringBuilder();
            foreach (byte b in sha.ComputeHash(f)) sb.Append(b.ToString("x2"));
            return sb.ToString();
        }
    }

    // hasSqliteHeader: the 16 bytes every SQLite 3 database begins with.
    public static bool hasSqliteHeader(string sPath) {
        try {
            byte[] aRead = new byte[16];
            using (FileStream f = File.OpenRead(sPath)) { if (f.Read(aRead, 0, 16) != 16) return false; }
            for (int i = 0; i < 16; i++) if (aRead[i] != aSqliteHeader[i]) return false;
            return true;
        } catch (IOException) { return false; }
    }

    // pathFromInput: what a person typed as a path, the Homer way (22 November 2026): / or \, and a browser's
    // file:/// address made a Windows path.
    public static string pathFromInput(string sInput) {
        string s = (sInput ?? "").Trim().Trim('"');
        if (s.StartsWith("file:", StringComparison.OrdinalIgnoreCase)) {
            try { s = new Uri(s).LocalPath; } catch (UriFormatException) { s = s.Substring(5).TrimStart('/'); }
        }
        return s.Replace('/', Path.DirectorySeparatorChar);
    }

    public static bool isWebAddress(string sInput) {
        string s = (sInput ?? "").Trim();
        return s.StartsWith("https://", StringComparison.OrdinalIgnoreCase) || s.StartsWith("http://", StringComparison.OrdinalIgnoreCase);
    }

    // ---- the record of what the library installed -------------------------------------------------------------------

    public List<InixCodec.Section> readManifest() {
        try { return File.Exists(manifestPath) ? InixCodec.read(manifestPath) : new List<InixCodec.Section>(); }
        catch (Exception oError) { log("installed.inix not read: " + oError.Message); return new List<InixCodec.Section>(); }
    }

    public InixCodec.Section manifestEntry(string sId) {
        foreach (InixCodec.Section section in readManifest()) if (string.Equals(section.Name, sId, StringComparison.OrdinalIgnoreCase)) return section;
        return null;
    }

    private bool writeManifestEntry(string sId, Dictionary<string, string> dValues) {
        List<InixCodec.Section> lsSections = readManifest();
        lsSections.RemoveAll(delegate(InixCodec.Section s) { return string.Equals(s.Name, sId, StringComparison.OrdinalIgnoreCase); });
        if (dValues != null) {
            InixCodec.Section section = new InixCodec.Section(sId);
            List<string> lsKeys = new List<string>(dValues.Keys);
            lsKeys.Sort(StringComparer.OrdinalIgnoreCase);
            foreach (string sKey in lsKeys) if (!string.IsNullOrEmpty(dValues[sKey])) section.Pairs.Add(new InixCodec.Pair(sKey, dValues[sKey]));
            lsSections.Add(section);
        }
        lsSections.Sort(delegate(InixCodec.Section a, InixCodec.Section b) { return string.Compare(a.Name.ToLowerInvariant(), b.Name.ToLowerInvariant(), StringComparison.Ordinal); });
        Directory.CreateDirectory(sRoot);
        InixCodec.writeAsConfig(manifestPath, lsSections);
        return true;
    }

    private static Dictionary<string, string> valuesOf(InixCodec.Section section) {
        Dictionary<string, string> d = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        if (section != null) foreach (InixCodec.Pair pair in section.Pairs) d[pair.Key] = pair.Value;
        return d;
    }

    public string installedVersion(string sId) {
        InixCodec.Section section = manifestEntry(sId);
        return section == null || !File.Exists(databasePath(sId)) ? "" : (section.get("version") ?? "");
    }

    // ---- the registry ------------------------------------------------------------------------------------------------

    // readRegistry: a fresh copy through the transport, kept as the last good copy; when that fails, the last good
    // copy, marked not fresh -- browsable, but no download is offered from it.
    public LibraryRegistry readRegistry(ILibraryTransport transport, string sRegistryUrl, string sAllowedPrefix, out string sProblem) {
        sProblem = "";
        Directory.CreateDirectory(sRoot);
        string sFetched = Path.Combine(sRoot, "library.inix." + Guid.NewGuid().ToString("N") + ".reading");
        try {
            string sFetchProblem = transport.fetch(sRegistryUrl, sFetched, null, CancellationToken.None);
            if (sFetchProblem.Length == 0) {
                string sProblemParsed;
                LibraryRegistry fresh = LibraryRegistry.parse(File.ReadAllText(sFetched, Encoding.UTF8), sAllowedPrefix, out sProblemParsed);
                if (fresh != null) {
                    File.Copy(sFetched, registryCachePath, true);
                    adoptRenamed();
                    fresh.bFresh = true;
                    fresh.sReadAt = DateTime.Now.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture);
                    log("registry read fresh: " + fresh.lEntries.Count + " entries");
                    return fresh;
                }
                sProblem = sProblemParsed;
            } else sProblem = sFetchProblem;
        } catch (Exception oError) {
            sProblem = oError.Message;
        } finally {
            try { if (File.Exists(sFetched)) File.Delete(sFetched); } catch (IOException) { }
        }
        log("registry not read fresh: " + sProblem);
        if (File.Exists(registryCachePath)) {
            string sCachedProblem;
            LibraryRegistry cached = LibraryRegistry.parse(File.ReadAllText(registryCachePath, Encoding.UTF8), sAllowedPrefix, out sCachedProblem);
            if (cached != null) {
                cached.bFresh = false;
                cached.sReadAt = File.GetLastWriteTime(registryCachePath).ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture);
                return cached;
            }
        }
        return null;
    }

    // ---- the resolver: one answer for the dialog's verb and for which copy opens ---------------------------------------

    // verbFor: Install, Update, Reinstall or Adopt, or a state that offers no action -- Newer (what is here is newer),
    // Withdrawn, or Needs (a newer version of the app). A shipped copy counts only when the app proves its version.
    public string verbFor(LibraryEntry entry) {
        if (!entry.bAvailable) return "Withdrawn";
        if (entry.sNeeds.Length > 0 && sAppVersion.Length > 0 && compareVersions(sAppVersion, entry.sNeeds) < 0) return "Needs";
        string sHere = installedVersion(entry.sId);
        string sShipped = fShippedVersion != null ? (fShippedVersion(entry.sId) ?? "") : "";
        if (compareVersions(sShipped, sHere) > 0) sHere = sShipped;
        // A shipped copy whose version cannot be proven stays usable, and is offered for adoption by choice: Adopt,
        // which the dialog leaves unmarked (the plan's "no version at all" case).
        if (sHere.Length == 0) return fShippedPath != null && (fShippedPath(entry.sId) ?? "").Length > 0 ? "Adopt" : "Install";
        int iCompare = compareVersions(sHere, entry.sVersion);
        return iCompare < 0 ? "Update" : iCompare == 0 ? "Reinstall" : "Newer";
    }

    // resolvePath: the copy the app opens for a database: the higher version of the library copy and a proven shipped
    // copy, the library copy winning a tie, so Reinstall means something. "" when neither is here.
    public string resolvePath(string sId) {
        string sLibrary = File.Exists(databasePath(sId)) ? databasePath(sId) : "";
        string sShipped = fShippedPath != null ? (fShippedPath(sId) ?? "") : "";
        if (sShipped.Length > 0 && !File.Exists(sShipped)) sShipped = "";
        if (sLibrary.Length == 0) return sShipped;
        if (sShipped.Length == 0) return sLibrary;
        string sShippedVersion = fShippedVersion != null ? (fShippedVersion(sId) ?? "") : "";
        return compareVersions(sShippedVersion, installedVersion(sId)) > 0 ? sShipped : sLibrary;
    }

    // ---- installing ----------------------------------------------------------------------------------------------------

    private Mutex lockFor(string sId) {
        return new Mutex(false, "Local\\Homer.Library." + sApp + "." + sId.ToLowerInvariant());
    }

    private static string journalBeside(string sDb) {
        foreach (string sSuffix in new string[] { "-journal", "-shm", "-wal" }) if (File.Exists(sDb + sSuffix)) return Path.GetFileName(sDb + sSuffix);
        return "";
    }

    private long freeBytes(string sPath) {
        if (fFreeBytes != null) return fFreeBytes(sPath);
        try { return new DriveInfo(Path.GetPathRoot(Path.GetFullPath(sPath))).AvailableFreeSpace; } catch (Exception) { return long.MaxValue; }
    }

    // install: one database from the registry, by its verb. A registry not read fresh offers nothing.
    public LibraryResult install(LibraryRegistry registry, LibraryEntry entry, ILibraryTransport transport, Action<long, long> fProgress, CancellationToken token) {
        LibraryResult result = new LibraryResult();
        result.sId = entry.sId; result.sVersion = entry.sVersion;
        if (registry == null || !registry.bFresh) return result.fail("skipped", "the library's list could not be read just now, so nothing is downloaded");
        string sVerb = verbFor(entry);
        if (sVerb == "Withdrawn" || sVerb == "Needs" || sVerb == "Newer") return result.fail("skipped", sVerb == "Withdrawn" ? "this version was withdrawn" : sVerb == "Needs" ? "it needs a newer version of " + sApp : "the copy here is newer");
        return placeDatabase(entry.sId, entry.sUrl, true, entry.iSize, entry.sSha256, entry.iDbSize, entry.sDbSha256, entry.sVersion, FromLibrary, entry.sUrl, transport, fProgress, token, result);
    }

    // ADDING FROM A PATH OR ADDRESS IS GET DATABASE'S (30 November 2026). This client once had its own addFrom, written
    // the day Jamal asked for a dialog that adds a database from a path or url; DbDo already had that command, Get
    // Database (Control+Shift+G, 26 November), which also brings a database's companion files. Two ways to add one
    // database broke Homer DRY, so addFrom was retired; what Get Database lacked, the audit, is auditSchema below,
    // which Get Database and this client's install both use.

    // placeDatabase: the safe replacement every install and addition shares. Sizes and hashes of 0 or "" are not
    // checked (an added file has no registry to say them); everything else is.
    private LibraryResult placeDatabase(string sId, string sFrom, bool bZip, long iSize, string sSha256, long iDbSize, string sDbSha256,
                                        string sVersion, string sOrigin, string sSource, ILibraryTransport transport,
                                        Action<long, long> fProgress, CancellationToken token, LibraryResult result) {
        string sLive = databasePath(sId);
        string sFolder = Path.GetDirectoryName(sLive);
        string sDownload = "", sStaged = "", sBackup = "";
        Mutex mutex = null;
        bool bHeld = false;
        try {
            Directory.CreateDirectory(sFolder);
            // 1. Room for the download, the new copy and a backup of the old one.
            long iNeed = Math.Max(iSize, 1) + Math.Max(iDbSize, iSize) * 2;
            if (File.Exists(sLive)) iNeed = Math.Max(iNeed, new FileInfo(sLive).Length * 2);
            long iFree = freeBytes(sFolder);
            if (iFree < iNeed) return result.fail("failed", string.Format(CultureInfo.InvariantCulture, "not enough room on the drive: {0:0.0} MB needed, {1:0.0} MB free", iNeed / 1e6, iFree / 1e6));
            // 2. The lock, shared by every instance of the app, checked again once held.
            mutex = lockFor(sId);
            try { bHeld = mutex.WaitOne(0); } catch (AbandonedMutexException) { bHeld = true; }
            if (!bHeld) return result.fail("deferred", "another " + sApp + " window is working on " + sId + "; try again when it is done");
            if (fIsOpen != null && fIsOpen(sLive)) return result.fail("deferred", sId + " is open in a window; close it and try again");
            string sJournal = journalBeside(sLive);
            if (sJournal.Length > 0) return result.fail("deferred", sId + " has " + sJournal + " beside it, a sign it is in use or was not closed cleanly");
            // 3. The transfer, into a uniquely named file in the same folder.
            string sUnique = Guid.NewGuid().ToString("N");
            sDownload = Path.Combine(sFolder, sId + "." + sUnique + (bZip ? ".zip" : ".db") + ".download");
            string sFetchProblem = transport.fetch(sFrom, sDownload, fProgress, token);
            if (sFetchProblem == "cancelled" || token.IsCancellationRequested) return result.fail("cancelled", "stopped before anything was replaced");
            if (sFetchProblem.Length > 0) return result.fail("failed", "the download failed: " + sFetchProblem);
            long iGot = new FileInfo(sDownload).Length;
            result.note("downloaded " + iGot + " bytes");
            if (iSize > 0 && iGot != iSize) return result.fail("rejected", "the download is " + iGot + " bytes, not the " + iSize + " the library lists");
            if (sSha256.Length > 0 && fileSha256(sDownload) != sSha256) return result.fail("rejected", "the download's SHA-256 does not match the library's");
            // 4. The database itself: expanded from the zip, or the download as it came.
            sStaged = Path.Combine(sFolder, sId + "." + sUnique + ".db.staged");
            if (bZip) {
                string sZipProblem = expandOne(sDownload, sId, sOrigin == FromLibrary, iDbSize, sStaged);
                if (sZipProblem.Length > 0) return result.fail("rejected", sZipProblem);
            } else File.Move(sDownload, sStaged);
            if (sDbSha256.Length > 0 && fileSha256(sStaged) != sDbSha256) return result.fail("rejected", "the database's SHA-256 does not match the library's");
            if (!hasSqliteHeader(sStaged)) return result.fail("rejected", "it is not an SQLite database");
            // THE HASH BEFORE THE AUDIT (30 November 2026). Jamal's first install from DbDo failed here: DbDo's audit read
            // the staged file through ODBC, and the connection, kept for reuse after it was closed, still held the file,
            // so hashing it afterwards was refused. The audit only reads, so the hash is taken first; and the swap below
            // waits briefly for a handle that is being let go.
            string sNewSha = fileSha256(sStaged);
            // 5. The app's own audit: problems refuse it, advice is reported.
            if (fCheckDatabase != null) {
                LibraryAudit audit = fCheckDatabase(sStaged, sOrigin == FromLibrary ? sId : "");
                if (audit != null) {
                    result.lsAdvice.AddRange(audit.lsAdvice);
                    if (audit.lsProblems.Count > 0) return result.fail("rejected", string.Join("; ", audit.lsProblems.ToArray()));
                }
            }
            if (token.IsCancellationRequested) return result.fail("cancelled", "stopped before anything was replaced");
            if (fIsOpen != null && fIsOpen(sLive)) return result.fail("deferred", sId + " was opened in a window during the download; close it and try again");
            // 6. The swap, recorded first so a crash can be mended.
            Dictionary<string, string> dOld = valuesOf(manifestEntry(sId));
            Dictionary<string, string> dSwap = new Dictionary<string, string>(dOld, StringComparer.OrdinalIgnoreCase);
            sBackup = File.Exists(sLive) ? sLive + "." + sUnique + ".backup" : "";
            dSwap["state"] = Swapping; dSwap["newSha256"] = sNewSha; dSwap["newVersion"] = sVersion; dSwap["backup"] = sBackup;
            dSwap["newOrigin"] = sOrigin; dSwap["newSource"] = sSource;
            writeManifestEntry(sId, dSwap);
            swapIn(sStaged, sLive, sBackup);
            sStaged = "";
            Dictionary<string, string> dDone = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
            dDone["state"] = Installed; dDone["version"] = sVersion; dDone["sha256"] = sNewSha; dDone["origin"] = sOrigin;
            dDone["source"] = sSource; dDone["when"] = DateTime.Now.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture);
            writeManifestEntry(sId, dDone);
            if (sBackup.Length > 0) { try { File.Delete(sBackup); } catch (IOException) { } }
            log(sId + " " + (sOrigin == Added ? "added" : "installed") + ", version " + sVersion + ", from " + sSource);
            result.sVersion = sVersion;
            return result.succeed(sOrigin == Added ? "added" : "installed");
        } catch (Exception oError) {
            log(sId + " not placed: " + oError);
            return result.fail("failed", oError.Message);
        } finally {
            foreach (string sLeft in new string[] { sDownload, sStaged }) {
                try { if (sLeft.Length > 0 && File.Exists(sLeft)) File.Delete(sLeft); } catch (IOException) { }
            }
            if (mutex != null) { if (bHeld) mutex.ReleaseMutex(); mutex.Dispose(); }
        }
    }

    // swapIn: the staged file into place, the old one kept as the backup. A handle another part of the app is letting go
    // of -- a database driver's pooled connection -- can hold a file for a moment, so a refused swap is tried again,
    // up to five times over about three seconds, after asking .NET to finish releasing what it has dropped.
    private void swapIn(string sStaged, string sLive, string sBackup) {
        for (int iTry = 1; ; iTry++) {
            try {
                if (sBackup.Length > 0) File.Replace(sStaged, sLive, sBackup, true); else File.Move(sStaged, sLive);
                if (iTry > 1) log("swap succeeded on try " + iTry);
                return;
            } catch (IOException oError) {
                if (iTry >= 5) throw;
                log("swap try " + iTry + " refused, tried again: " + oError.Message);
                GC.Collect();
                GC.WaitForPendingFinalizers();
                Thread.Sleep(600);
            }
        }
    }

    // expandOne: the zip must hold exactly one file. From the library it must be <id>.db at the listed size; added, any
    // one .db. Answers "" or what is wrong. The entry is written by name to a path this code chooses, so a crafted name
    // in the zip cannot place a file anywhere else.
    private static string expandOne(string sZip, string sId, bool bStrict, long iDbSize, string sTarget) {
        try {
            using (ZipArchive archive = ZipFile.OpenRead(sZip)) {
                if (archive.Entries.Count != 1) return "the zip holds " + archive.Entries.Count + " files, not just the database";
                ZipArchiveEntry entry = archive.Entries[0];
                string sName = entry.FullName.Replace('\\', '/');
                if (bStrict && !string.Equals(sName, sId + ".db", StringComparison.OrdinalIgnoreCase)) return "the zip holds " + sName + ", not " + sId + ".db";
                if (!bStrict && !sName.EndsWith(".db", StringComparison.OrdinalIgnoreCase) && !sName.EndsWith(".sqlite", StringComparison.OrdinalIgnoreCase) && !sName.EndsWith(".sqlite3", StringComparison.OrdinalIgnoreCase))
                    return "the zip holds " + sName + ", not a database";
                if (iDbSize > 0 && entry.Length != iDbSize) return "the database in the zip is " + entry.Length + " bytes, not the " + iDbSize + " the library lists";
                if (entry.Length > MaxDatabaseBytes) return "the database in the zip is 2 GB or larger";
                using (Stream sIn = entry.Open())
                using (FileStream fOut = new FileStream(sTarget, FileMode.CreateNew, FileAccess.Write)) sIn.CopyTo(fOut);
                if (new FileInfo(sTarget).Length != entry.Length) return "the database did not expand to its full size";
            }
            return "";
        } catch (InvalidDataException) {
            return "the zip is damaged";
        }
    }

    // ---- the audit of a shared database (30 November 2026) ------------------------------------------------------------

    // The modules SQLite carries itself; a virtual table using any other needs an extension other readers may lack.
    public static readonly string[] asBuiltInModules = { "fts3", "fts4", "fts5", "fts5vocab", "rtree", "rtree_i32" };
    public static readonly string[] asOwnTables = { "defs", "files", "maps" };

    // auditSchema: what is wrong with a database, and what could be better, from what the app read with its own driver:
    // the first line of PRAGMA quick_check; each sqlite_master row as { type, name, sql }; each table's column names;
    // and the error, if any, from opening each view. Problems refuse it; advice is told and does not.
    //   Problems: damage; a virtual table needing an extension; a view that does not open; no table of its own.
    //   Advice:   no defs table, so no field descriptions or settings; a table with no url field or no id field, which
    //             DbDo's pattern gives every table. Advice is capped at 8 lines, the rest counted, so speech stays short.
    public static LibraryAudit auditSchema(string sQuickCheck, List<string[]> lsMaster, Dictionary<string, List<string>> dColumns, Dictionary<string, string> dViewErrors) {
        LibraryAudit audit = new LibraryAudit();
        string sCheck = (sQuickCheck ?? "").Trim();
        if (!string.Equals(sCheck, "ok", StringComparison.OrdinalIgnoreCase)) audit.lsProblems.Add("it is damaged: " + (sCheck.Length > 0 ? sCheck : "its integrity check gave no answer"));
        HashSet<string> setVirtual = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        List<string> lsTables = new List<string>();
        foreach (string[] aRow in lsMaster ?? new List<string[]>()) {
            if (aRow == null || aRow.Length < 3) continue;
            string sType = aRow[0] ?? "", sName = aRow[1] ?? "", sSql = aRow[2] ?? "";
            if (sName.StartsWith("sqlite_", StringComparison.OrdinalIgnoreCase)) continue;
            Match oVirtual = Regex.Match(sSql, @"^\s*CREATE\s+VIRTUAL\s+TABLE\s+.*?\bUSING\s+([A-Za-z0-9_]+)", RegexOptions.IgnoreCase | RegexOptions.Singleline);
            if (oVirtual.Success) {
                setVirtual.Add(sName);
                if (Array.IndexOf(asBuiltInModules, oVirtual.Groups[1].Value.ToLowerInvariant()) < 0)
                    audit.lsProblems.Add("table " + sName + " needs the SQLite extension " + oVirtual.Groups[1].Value + ", which other readers may lack");
            } else if (sType == "table") lsTables.Add(sName);
        }
        // A full-text index's shadow tables (name_data, name_idx, name_content, name_docsize, name_config) are its own.
        lsTables.RemoveAll(delegate(string sTable) {
            foreach (string sVirtual in setVirtual) if (sTable.StartsWith(sVirtual + "_", StringComparison.OrdinalIgnoreCase)) return true;
            return false;
        });
        if (dViewErrors != null) foreach (KeyValuePair<string, string> kv in dViewErrors) if (!string.IsNullOrEmpty(kv.Value)) audit.lsProblems.Add("view " + kv.Key + " does not open: " + kv.Value);
        List<string> lsUser = lsTables.FindAll(delegate(string sTable) { return Array.IndexOf(asOwnTables, sTable.ToLowerInvariant()) < 0; });
        if (lsUser.Count == 0) audit.lsProblems.Add("it holds no table of its own");
        List<string> lsAdvice = new List<string>();
        if (!lsTables.Exists(delegate(string sTable) { return string.Equals(sTable, "defs", StringComparison.OrdinalIgnoreCase); }))
            lsAdvice.Add("it has no defs table, so its fields have no descriptions or settings");
        lsUser.Sort(StringComparer.OrdinalIgnoreCase);
        foreach (string sTable in lsUser) {
            List<string> lsCols;
            if (dColumns == null || !dColumns.TryGetValue(sTable, out lsCols)) continue;
            bool bUrl = lsCols.Exists(delegate(string c) { return string.Equals(c, "url", StringComparison.OrdinalIgnoreCase); });
            bool bId = lsCols.Exists(delegate(string c) { return string.Equals(c, "id", StringComparison.OrdinalIgnoreCase) || c.EndsWith("_id", StringComparison.OrdinalIgnoreCase); });
            if (!bId) lsAdvice.Add("table " + sTable + " has no id field");
            if (!bUrl) lsAdvice.Add("table " + sTable + " has no url field");
        }
        if (lsAdvice.Count > 8) { int iMore = lsAdvice.Count - 8; lsAdvice = lsAdvice.GetRange(0, 8); lsAdvice.Add("and " + iMore + " more like these"); }
        audit.lsAdvice.AddRange(lsAdvice);
        return audit;
    }

    // ---- removing and recovering ----------------------------------------------------------------------------------------

    // remove: only a database the library installed or added, and only its file and record; the folder goes too when
    // nothing else is in it. Says which copy the app will open next.
    public LibraryResult remove(string sId) {
        LibraryResult result = new LibraryResult();
        result.sId = sId;
        InixCodec.Section section = manifestEntry(sId);
        string sLive = databasePath(sId);
        if (section == null) return result.fail("refused", sId + " was not installed by the library, so the library does not remove it");
        Mutex mutex = lockFor(sId);
        bool bHeld = false;
        try {
            try { bHeld = mutex.WaitOne(0); } catch (AbandonedMutexException) { bHeld = true; }
            if (!bHeld) return result.fail("deferred", "another " + sApp + " window is working on " + sId);
            if (fIsOpen != null && fIsOpen(sLive)) return result.fail("deferred", sId + " is open in a window; close it and try again");
            string sJournal = journalBeside(sLive);
            if (sJournal.Length > 0) return result.fail("deferred", sId + " has " + sJournal + " beside it");
            if (File.Exists(sLive)) File.Delete(sLive);
            writeManifestEntry(sId, null);
            string sFolder = Path.GetDirectoryName(sLive);
            try { if (Directory.Exists(sFolder) && Directory.GetFileSystemEntries(sFolder).Length == 0) Directory.Delete(sFolder); } catch (IOException) { }
            string sNext = resolvePath(sId);
            result.sOutcome = "removed";
            result.note(sNext.Length > 0 ? "the copy " + sApp + " ships opens from now on" : "no copy is left");
            log(sId + " removed");
            return result.succeed("removed");
        } catch (Exception oError) {
            return result.fail("failed", oError.Message);
        } finally {
            if (bHeld) mutex.ReleaseMutex();
            mutex.Dispose();
        }
    }

    // ---- a database that was renamed ------------------------------------------------------------------------------------

    // A RENAMED DATABASE FOLLOWS ITS NAME (17 December 2026). BestBooks became BestBooks2026 on 16 December, but a copy
    // the library had installed as BestBooks stayed in data\BestBooks, so DbDo still listed and spoke "BestBooks", and the
    // library offered BestBooks2026 as new beside it. A registry entry now names its former names (formerly=BestBooks),
    // and the library moves an installed former copy to the new name: its folder, its file and its record. The moved
    // record's version is 0, so the library offers Update, which brings the database under its new name with its new
    // content. Nothing moves when the new name is already here, when the old copy is open or has a journal beside it,
    // or when the library did not install the old copy, since a person's own database is never touched.
    // Done at the start of the app (recover) and whenever a fresh registry is read. Answers a line per move, for the log.
    public List<string> adoptRenamed() {
        List<string> lsDone = new List<string>();
        if (!File.Exists(registryCachePath)) return lsDone;
        List<InixCodec.Section> lsSections;
        try { lsSections = InixCodec.read(registryCachePath); } catch (Exception oError) { log("adoptRenamed: the registry was not read: " + oError.Message); return lsDone; }
        foreach (InixCodec.Section section in lsSections) {
            string sNew = section.Name ?? "";
            string sFormerly = section.get("formerly") ?? "";
            if (sFormerly.Length == 0 || !isSafeId(sNew)) continue;
            foreach (string sOldRaw in sFormerly.Split(new char[] { ',' }, StringSplitOptions.RemoveEmptyEntries)) {
                string sOld = sOldRaw.Trim();
                if (!isSafeId(sOld) || string.Equals(sOld, sNew, StringComparison.OrdinalIgnoreCase)) continue;
                InixCodec.Section oldRecord = manifestEntry(sOld);
                string sOldDb = databasePath(sOld), sNewDb = databasePath(sNew);
                if (oldRecord == null || !File.Exists(sOldDb)) continue;
                if (manifestEntry(sNew) != null || File.Exists(sNewDb)) { lsDone.Add(sOld + ": left where it is, since " + sNew + " is already here"); continue; }
                if (fIsOpen != null && fIsOpen(sOldDb)) { lsDone.Add(sOld + ": not moved to " + sNew + " while it is open"); continue; }
                string sJournal = journalBeside(sOldDb);
                if (sJournal.Length > 0) { lsDone.Add(sOld + ": not moved to " + sNew + ", since " + sJournal + " is beside it"); continue; }
                Mutex mutex = lockFor(sOld);
                bool bHeld = false;
                try {
                    try { bHeld = mutex.WaitOne(0); } catch (AbandonedMutexException) { bHeld = true; }
                    if (!bHeld) { lsDone.Add(sOld + ": not moved, since another " + sApp + " window is working on it"); continue; }
                    string sOldFolder = Path.GetDirectoryName(sOldDb), sNewFolder = Path.GetDirectoryName(sNewDb);
                    if (Directory.Exists(sNewFolder)) {
                        File.Move(sOldDb, sNewDb);
                        try { if (Directory.GetFileSystemEntries(sOldFolder).Length == 0) Directory.Delete(sOldFolder); } catch (IOException) { }
                    } else {
                        Directory.Move(sOldFolder, sNewFolder);
                        File.Move(Path.Combine(sNewFolder, sOld + ".db"), sNewDb);
                    }
                    Dictionary<string, string> dValues = valuesOf(oldRecord);
                    dValues["formerly"] = sOld;
                    dValues["formerVersion"] = dValues.ContainsKey("version") ? dValues["version"] : "";
                    dValues["version"] = "0";
                    dValues["state"] = Installed;
                    dValues["when"] = DateTime.Now.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture);
                    writeManifestEntry(sNew, dValues);
                    writeManifestEntry(sOld, null);
                    lsDone.Add(sOld + ": moved to its new name, " + sNew + "; Update brings its new content");
                } catch (Exception oError) {
                    lsDone.Add(sOld + ": not moved to " + sNew + ": " + oError.Message);
                } finally {
                    if (bHeld) mutex.ReleaseMutex();
                    mutex.Dispose();
                }
            }
        }
        foreach (string s in lsDone) log("adoptRenamed: " + s);
        return lsDone;
    }

    // renamedPath: where a database the library moved to its new name now is, given its old path; "" when it was not
    // moved. An app that remembers the old path -- DbDo's last session, Recent Files -- follows it (17 December 2026:
    // DbDo reopened data\BestBooks\BestBooks.db at every start, so the old copy was always open and never moved).
    public string renamedPath(string sOldPath) {
        if (string.IsNullOrEmpty(sOldPath) || File.Exists(sOldPath)) return "";
        string sOld = Path.GetFileNameWithoutExtension(sOldPath);
        if (!string.Equals(Path.GetFullPath(sOldPath), Path.GetFullPath(databasePath(sOld)), StringComparison.OrdinalIgnoreCase)) return "";
        foreach (InixCodec.Section section in readManifest()) {
            if (!string.Equals(section.get("formerly") ?? "", sOld, StringComparison.OrdinalIgnoreCase)) continue;
            string sNew = databasePath(section.Name);
            if (File.Exists(sNew)) return sNew;
        }
        return "";
    }

    // ---- reference databases follow the library (18 December 2026) ------------------------------------------------------

    // REFERENCE DATABASES UPDATE THEMSELVES. Jamal, 18 December 2026: "Certainly do what is needed to correct this type
    // of problem. Obviously, the user would not be adding to, or editing, the best books of 2026." A shipped reference
    // database (FollowTemplate = yes) already followed each newer install, but one from the library waited for Get
    // Database's Update, and its working copy, with no .inix beside the downloaded template to say FollowTemplate, never
    // took the new download. Now the library's own kind says it: a knowledgebase is a reference, its newer versions are
    // downloaded by the app in the background (updateReferences), and the app's copy follows the template (isReference).
    // A trail or a sample is the person's to change, and still waits for their choice.

    // registryEntries: the last good registry, read from the cache with no address check, for questions about names
    // and kinds only; nothing is ever downloaded from it.
    private List<InixCodec.Section> registryEntries() {
        try { return File.Exists(registryCachePath) ? InixCodec.read(registryCachePath) : new List<InixCodec.Section>(); }
        catch (Exception oError) { log("the cached registry was not read: " + oError.Message); return new List<InixCodec.Section>(); }
    }

    // kindOf: the registry's kind for a database, as kindWord gives it, or "" when the library does not list it.
    public string kindOf(string sId) {
        foreach (InixCodec.Section section in registryEntries())
            if (string.Equals(section.Name, sId, StringComparison.OrdinalIgnoreCase)) return kindWord(section.get("kind") ?? "");
        return "";
    }

    // isReference: whether the library lists a database as a knowledgebase, whose copy follows each newer version.
    public bool isReference(string sId) { return kindOf(sId) == "knowledgebase"; }

    // newNameFor: the name a database has now, when the library lists sOld as a former name; "" when it does not. The
    // registry's formerly= answers first, then the record of a copy the library moved, so a name renamed twice is found.
    public string newNameFor(string sOld) {
        if (!isSafeId(sOld ?? "")) return "";
        foreach (InixCodec.Section section in registryEntries()) {
            foreach (string sName in (section.get("formerly") ?? "").Split(new char[] { ',' }, StringSplitOptions.RemoveEmptyEntries))
                if (string.Equals(sName.Trim(), sOld, StringComparison.OrdinalIgnoreCase) && isSafeId(section.Name)) return section.Name;
        }
        foreach (InixCodec.Section section in readManifest())
            if (string.Equals(section.get("formerly") ?? "", sOld, StringComparison.OrdinalIgnoreCase)) return section.Name;
        return "";
    }

    // updateReferences: every knowledgebase with a newer version in a freshly read registry, installed in turn, when a copy
    // is already here (the library's, or one the app shipped); a database never installed is not fetched unasked. One
    // that is open, or busy in another window, is deferred by install's own rules and tried at the next start. Answers
    // the result of each attempt, for the app to log and to say what was updated.
    public List<LibraryResult> updateReferences(LibraryRegistry registry, ILibraryTransport transport, CancellationToken token) {
        List<LibraryResult> lResults = new List<LibraryResult>();
        if (registry == null || !registry.bFresh) { log("updateReferences: the registry was not read fresh, so nothing is updated"); return lResults; }
        foreach (LibraryEntry entry in registry.lEntries) {
            if (token.IsCancellationRequested) break;
            if (kindWord(entry.sKind) != "knowledgebase") continue;
            if (verbFor(entry) != "Update") continue;
            log("updateReferences: " + entry.sId + " " + installedVersion(entry.sId) + " to " + entry.sVersion);
            LibraryResult result = install(registry, entry, transport, null, token);
            log("updateReferences: " + entry.sId + ": " + result.sOutcome + (result.bDone ? "" : " (" + result.sProblem + ")"));
            lResults.Add(result);
        }
        return lResults;
    }

    // recover: at the start of the app, any swap a crash interrupted is finished or undone, by the live file's hash.
    // Answers a line per database mended, for the log.
    public List<string> recover() {
        List<string> lsDone = adoptRenamed();
        foreach (InixCodec.Section section in readManifest()) {
            Dictionary<string, string> d = valuesOf(section);
            if (!d.ContainsKey("state") || d["state"] != Swapping) continue;
            string sId = section.Name, sLive = databasePath(sId);
            string sBackup = d.ContainsKey("backup") ? d["backup"] : "";
            string sNewSha = d.ContainsKey("newSha256") ? d["newSha256"] : "";
            try {
                if (File.Exists(sLive) && fileSha256(sLive) == sNewSha) {
                    Dictionary<string, string> dDone = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
                    dDone["state"] = Installed; dDone["version"] = d.ContainsKey("newVersion") ? d["newVersion"] : "";
                    dDone["sha256"] = sNewSha; dDone["origin"] = d.ContainsKey("newOrigin") ? d["newOrigin"] : FromLibrary;
                    dDone["source"] = d.ContainsKey("newSource") ? d["newSource"] : ""; dDone["when"] = DateTime.Now.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture);
                    writeManifestEntry(sId, dDone);
                    if (sBackup.Length > 0 && File.Exists(sBackup)) File.Delete(sBackup);
                    lsDone.Add(sId + ": the new copy was in place; its record is finished");
                } else if (sBackup.Length > 0 && File.Exists(sBackup)) {
                    if (File.Exists(sLive)) File.Delete(sLive);
                    File.Move(sBackup, sLive);
                    Dictionary<string, string> dOld = new Dictionary<string, string>(d, StringComparer.OrdinalIgnoreCase);
                    foreach (string sKey in new string[] { "backup", "newOrigin", "newSha256", "newSource", "newVersion" }) dOld.Remove(sKey);
                    dOld["state"] = Installed;
                    writeManifestEntry(sId, dOld.ContainsKey("version") ? dOld : null);
                    lsDone.Add(sId + ": the old copy was put back");
                } else {
                    writeManifestEntry(sId, null);
                    if (File.Exists(sLive) && fileSha256(sLive) != sNewSha) lsDone.Add(sId + ": its record was dropped, since the file there is not one the library placed");
                    else lsDone.Add(sId + ": its record was dropped");
                }
            } catch (Exception oError) {
                lsDone.Add(sId + ": not mended: " + oError.Message);
            }
        }
        foreach (string s in lsDone) log("recover: " + s);
        return lsDone;
    }
}

}
