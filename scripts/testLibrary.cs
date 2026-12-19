// testLibrary.cs: proves exec\CSharp\Library.cs (kit 1.333.0), cycle 3 of the database library plan: the client
// against a local fixture, before anything is published. scripts\testLibrary.py compiles it with the .NET Framework's
// own C# 5 compiler, beside Inix.cs and Library.cs, runs it, and keeps every line it prints in
// logs\HomerDev-testLibrary-<time>.log. Each check prints PASS or FAIL with what was expected and what happened.
//
// THE FIXTURE. A folder in %TEMP% plays GitHub: a registry, and a release folder per database, each holding <id>.zip.
// A file transport maps the library's release address onto that folder, so every byte takes the path a real download
// takes after the network. The databases are small files that begin with SQLite's header; the app's own check is a
// stand-in that reads an identity line inside them, as DbDo will read the id from the database's facts.
using Homer;
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;
using System.Threading;

internal static class TestLibrary
{
    static readonly string sPrefix = "https://github.com/JamalMazrui/DbDoLibrary/releases/download/";
    static int iPassed = 0, iFailed = 0;
    static string sFixture = "", sRelease = "", sRoot = "";
    static HashSet<string> setOpen = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
    static long iFreeBytes = long.MaxValue;

    static bool check(string sName, bool bOk, string sExpected, string sActual)
    {
        if (bOk) { iPassed++; Console.WriteLine("PASS " + sName); }
        else { iFailed++; Console.WriteLine("FAIL " + sName + " -- expected " + sExpected + "; got " + sActual); }
        return bOk;
    }

    static bool same(string sName, string sExpected, string sActual) { return check(sName, sExpected == sActual, sExpected, sActual); }

    // A pretend database: SQLite's 16-byte header, then an identity line and filler, so sizes and hashes are real.
    static byte[] fakeDatabase(string sId, string sVersion, int iFiller)
    {
        StringBuilder sb = new StringBuilder("SQLite format 3\0");
        sb.Append("id=" + sId + "\nversion=" + sVersion + "\n");
        sb.Append(new string('x', iFiller));
        return Encoding.ASCII.GetBytes(sb.ToString());
    }

    // A release: <release>\<id>-<version>\<id>.zip holding <id>.db, and its registry section.
    static string release(string sId, string sVersion, string sKind, byte[] aDb, string sEntryName, bool bTwoEntries)
    {
        string sTag = sId + "-" + sVersion;
        string sFolder = Path.Combine(sRelease, sTag);
        Directory.CreateDirectory(sFolder);
        string sDb = Path.Combine(sFixture, sId + "-" + sVersion + ".db");
        File.WriteAllBytes(sDb, aDb);
        string sZip = Path.Combine(sFolder, sId + ".zip");
        if (File.Exists(sZip)) File.Delete(sZip);
        using (ZipArchive archive = ZipFile.Open(sZip, ZipArchiveMode.Create))
        {
            archive.CreateEntryFromFile(sDb, sEntryName ?? (sId + ".db"));
            if (bTwoEntries) archive.CreateEntryFromFile(sDb, "extra.txt");
        }
        return "[" + sId + "]\ntitle=" + sId + " title\nkind=" + sKind + "\noffer=recommended\nversion=" + sVersion
            + "\nurl=" + sPrefix + sTag + "/" + sId + ".zip\nsize=" + new FileInfo(sZip).Length + "\nsha256=" + Library.fileSha256(sZip)
            + "\ndbSize=" + aDb.Length + "\ndbSha256=" + Library.fileSha256(sDb) + "\nlicense=CC BY-SA 4.0\nsource=the fixture\n\n";
    }

    static Library newClient()
    {
        Library library = new Library(sRoot, "TestLibrary");
        library.sAppVersion = "2026.11.30.1";
        library.fIsOpen = delegate(string sPath) { return setOpen.Contains(Path.GetFullPath(sPath)); };
        library.fFreeBytes = delegate(string sPath) { return iFreeBytes; };
        library.fShippedVersion = delegate(string sId) { return sId == "Shipped" ? "2026.11.29.1" : sId == "Unproven" ? "" : ""; };
        library.fShippedPath = delegate(string sId) { return sId == "Shipped" || sId == "Unproven" ? Path.Combine(sFixture, "shipped", sId + ".db") : ""; };
        library.fCheckDatabase = delegate(string sPath, string sExpectedId)
        {
            LibraryAudit audit = new LibraryAudit();
            string sText = Encoding.ASCII.GetString(File.ReadAllBytes(sPath));
            int iAt = sText.IndexOf("id=");
            string sFound = iAt < 0 ? "" : sText.Substring(iAt + 3, sText.IndexOf('\n', iAt) - iAt - 3);
            if (sExpectedId.Length > 0 && !string.Equals(sFound, sExpectedId, StringComparison.OrdinalIgnoreCase))
                audit.lsProblems.Add("its identity is " + (sFound.Length > 0 ? sFound : "missing") + ", not " + sExpectedId);
            if (sText.IndexOf("url-field") < 0) audit.lsAdvice.Add("a table lacks a url field");
            return audit;
        };
        library.fLog = delegate(string sText) { Console.WriteLine("log " + sText); };
        return library;
    }

    static LibraryRegistry readFresh(Library library, string sRegistry, LibraryFileTransport transport)
    {
        File.WriteAllText(Path.Combine(sFixture, "library.inix"), sRegistry, new UTF8Encoding(true));
        string sProblem;
        LibraryRegistry registry = library.readRegistry(transport, "https://raw.githubusercontent.com/JamalMazrui/DbDoLibrary/main/library.inix", sPrefix, out sProblem);
        if (registry == null) Console.WriteLine("registry problem: " + sProblem);
        return registry;
    }

    static int Main()
    {
        try { return run(); }
        catch (Exception oError) { Console.WriteLine("FAIL the test stopped: " + oError); return 1; }
        finally { try { if (sFixture.Length > 0 && Directory.Exists(sFixture)) Directory.Delete(sFixture, true); } catch (Exception) { } }
    }

    static int run()
    {
        sFixture = Path.Combine(Path.GetTempPath(), "HomerDev-testLibrary-" + Guid.NewGuid().ToString("N"));
        sRelease = Path.Combine(sFixture, "releases");
        sRoot = Path.Combine(sFixture, "managed");
        Directory.CreateDirectory(sRelease);
        Directory.CreateDirectory(Path.Combine(sFixture, "shipped"));
        Console.WriteLine("fixture " + sFixture);
        LibraryFileTransport transport = new LibraryFileTransport();
        transport.dPrefixes[sPrefix] = sRelease;
        transport.dPrefixes["https://raw.githubusercontent.com/JamalMazrui/DbDoLibrary/main/"] = sFixture;
        Library library = newClient();
        CancellationToken none = CancellationToken.None;

        // ---- identity and versions ----
        check("safe id WCAG", Library.isSafeId("WCAG"), "true", "false");
        check("unsafe id con", !Library.isSafeId("con"), "false", "true");
        check("unsafe id Global", !Library.isSafeId("Global"), "false", "true");
        check("unsafe id 1abc", !Library.isSafeId("1abc"), "false", "true");
        check("version order", Library.compareVersions("2026.12.1.1", "2026.11.30.2") > 0, "newer", "older");
        same("path from a file address", @"C:\x\a.db", Library.pathFromInput("file:///C:/x/a.db"));

        // ---- the registry ----
        string sHead = "; the fixture's registry\nformat=1\napp=TestLibrary\n\n";
        string sWcag1 = release("WCAG", "2026.11.29.1", "knowledge base", fakeDatabase("WCAG", "2026.11.29.1", 5000), null, false);
        string sTrail1 = release("RecipeTrail", "2026.11.29.1", "trail", fakeDatabase("RecipeTrail", "2026.11.29.1", 3000), null, false);
        string sShipped = release("Shipped", "2026.11.29.1", "knowledge base", fakeDatabase("Shipped", "2026.11.29.1", 1000), null, false);
        string sUnproven = release("Unproven", "2026.11.29.1", "sample", fakeDatabase("Unproven", "2026.11.29.1", 1000), null, false);
        File.WriteAllBytes(Path.Combine(sFixture, "shipped", "Shipped.db"), fakeDatabase("Shipped", "2026.11.29.1", 1000));
        File.WriteAllBytes(Path.Combine(sFixture, "shipped", "Unproven.db"), fakeDatabase("Unproven", "", 1000));
        string sProblem;
        check("registry refused without a format", LibraryRegistry.parse(sWcag1, sPrefix, out sProblem) == null, "refused", "accepted");
        check("registry refused with a duplicate", LibraryRegistry.parse(sHead + sWcag1 + sWcag1, sPrefix, out sProblem) == null && sProblem.Contains("twice"), "refused: twice", sProblem);
        check("registry refused with an address outside the library", LibraryRegistry.parse(sHead + sWcag1.Replace(sPrefix, "https://example.com/"), sPrefix, out sProblem) == null && sProblem.Contains("outside"), "refused: outside", sProblem);
        check("registry refused with an unknown kind", LibraryRegistry.parse(sHead + sWcag1.Replace("knowledge base", "game"), sPrefix, out sProblem) == null && sProblem.Contains("kind"), "refused: kind", sProblem);
        check("registry refused with a newer format", LibraryRegistry.parse(sHead.Replace("format=1", "format=2") + sWcag1, sPrefix, out sProblem) == null && sProblem.Contains("newer"), "refused: newer", sProblem);
        LibraryRegistry registry = readFresh(library, sHead + sWcag1 + sTrail1 + sShipped + sUnproven, transport);
        check("registry read fresh", registry != null && registry.bFresh && registry.lEntries.Count == 4, "4 entries, fresh", registry == null ? "none" : registry.lEntries.Count + " entries");
        if (registry == null) return finish();

        // ---- the resolver ----
        same("verb for an absent database", "Install", library.verbFor(registry.find("WCAG")));
        same("verb for a shipped copy of the same version", "Reinstall", library.verbFor(registry.find("Shipped")));
        same("verb for a shipped copy with no proven version", "Adopt", library.verbFor(registry.find("Unproven")));
        same("Shipped opens the shipped copy before any library copy", Path.Combine(sFixture, "shipped", "Shipped.db"), library.resolvePath("Shipped"));

        // ---- installing ----
        LibraryResult result = library.install(registry, registry.find("WCAG"), transport, null, none);
        check("WCAG installed", result.bDone && result.sOutcome == "installed", "installed", result.sOutcome + " " + result.sProblem);
        same("WCAG's hash matches the registry's", registry.find("WCAG").sDbSha256, File.Exists(library.databasePath("WCAG")) ? Library.fileSha256(library.databasePath("WCAG")) : "no file");
        same("WCAG's verb is now Reinstall", "Reinstall", library.verbFor(registry.find("WCAG")));
        check("the app's advice is reported", result.lsAdvice.Count == 1, "1 advice", result.lsAdvice.Count + " advice");
        string[] asLeft = Directory.GetFiles(Path.GetDirectoryName(library.databasePath("WCAG")));
        same("nothing left beside WCAG but WCAG.db", "WCAG.db", asLeft.Length == 1 ? Path.GetFileName(asLeft[0]) : asLeft.Length + " files");
        same("Shipped opens the library copy once it is installed, a tie going to the library",
            library.databasePath("Shipped"), library.install(registry, registry.find("Shipped"), transport, null, none).bDone ? library.resolvePath("Shipped") : "not installed");

        // A newer WCAG; the old copy must survive every failure before the swap.
        string sWcagBefore = Library.fileSha256(library.databasePath("WCAG"));
        string sWcag2 = release("WCAG", "2026.11.30.1", "knowledge base", fakeDatabase("WCAG", "2026.11.30.1", 6000), null, false);
        registry = readFresh(library, sHead + sWcag2 + sTrail1, transport);
        same("verb for an older copy", "Update", library.verbFor(registry.find("WCAG")));

        LibraryEntry wrongHash = registry.find("WCAG");
        string sGoodSha = wrongHash.sSha256;
        wrongHash.sSha256 = new string('0', 64);
        result = library.install(registry, wrongHash, transport, null, none);
        check("wrong zip hash rejected", result.sOutcome == "rejected" && result.sProblem.Contains("SHA-256"), "rejected: SHA-256", result.sOutcome + ": " + result.sProblem);
        wrongHash.sSha256 = sGoodSha;
        same("WCAG kept after a wrong hash", sWcagBefore, Library.fileSha256(library.databasePath("WCAG")));

        iFreeBytes = 10;
        result = library.install(registry, registry.find("WCAG"), transport, null, none);
        check("low disk space refused before the transfer", result.sOutcome == "failed" && result.sProblem.Contains("room"), "failed: room", result.sOutcome + ": " + result.sProblem);
        iFreeBytes = long.MaxValue;

        setOpen.Add(Path.GetFullPath(library.databasePath("WCAG")));
        result = library.install(registry, registry.find("WCAG"), transport, null, none);
        check("open in a window deferred", result.sOutcome == "deferred", "deferred", result.sOutcome + ": " + result.sProblem);
        setOpen.Clear();

        File.WriteAllText(library.databasePath("WCAG") + "-journal", "");
        result = library.install(registry, registry.find("WCAG"), transport, null, none);
        check("journal file beside it deferred", result.sOutcome == "deferred" && result.sProblem.Contains("journal"), "deferred: journal", result.sOutcome + ": " + result.sProblem);
        File.Delete(library.databasePath("WCAG") + "-journal");

        using (Mutex other = new Mutex(false, "Local\\Homer.Library.TestLibrary.wcag"))
        {
            bool bTaken = false;
            Thread holder = new Thread(delegate() { other.WaitOne(); bTaken = true; Thread.Sleep(1500); other.ReleaseMutex(); });
            holder.Start();
            while (!bTaken) Thread.Sleep(10);
            result = library.install(registry, registry.find("WCAG"), transport, null, none);
            check("another instance's lock deferred", result.sOutcome == "deferred" && result.sProblem.Contains("another"), "deferred: another", result.sOutcome + ": " + result.sProblem);
            holder.Join();
        }

        using (CancellationTokenSource cancel = new CancellationTokenSource())
        {
            cancel.Cancel();
            result = library.install(registry, registry.find("WCAG"), transport, null, cancel.Token);
            check("cancel stops before replacing", result.sOutcome == "cancelled", "cancelled", result.sOutcome + ": " + result.sProblem);
        }
        same("WCAG kept after every refusal", sWcagBefore, Library.fileSha256(library.databasePath("WCAG")));

        string sTwo = release("RecipeTrail", "2026.11.30.1", "trail", fakeDatabase("RecipeTrail", "2026.11.30.1", 3000), null, true);
        result = library.install(readFresh(library, sHead + sTwo, transport), LibraryRegistry.parse(sHead + sTwo, sPrefix, out sProblem).find("RecipeTrail"), transport, null, none);
        check("a zip of two files rejected", result.sOutcome == "rejected" && result.sProblem.Contains("2 files"), "rejected: 2 files", result.sOutcome + ": " + result.sProblem);
        string sWrongId = release("RecipeTrail", "2026.11.30.2", "trail", fakeDatabase("JobTrail", "2026.11.30.2", 3000), null, false);
        LibraryRegistry wrongIdRegistry = readFresh(library, sHead + sWrongId, transport);
        result = library.install(wrongIdRegistry, wrongIdRegistry.find("RecipeTrail"), transport, null, none);
        check("a database with the wrong identity rejected", result.sOutcome == "rejected" && result.sProblem.Contains("identity"), "rejected: identity", result.sOutcome + ": " + result.sProblem);
        same("no RecipeTrail placed by a rejected install", "False", File.Exists(library.databasePath("RecipeTrail")).ToString());

        // The real update, with progress heard.
        registry = readFresh(library, sHead + sWcag2 + sTrail1, transport);
        long iLastProgress = 0;
        result = library.install(registry, registry.find("WCAG"), transport, delegate(long iDone, long iTotal) { iLastProgress = iDone; }, none);
        check("WCAG updated", result.bDone && result.sVersion == "2026.11.30.1", "installed 2026.11.30.1", result.sOutcome + " " + result.sVersion + " " + result.sProblem);
        check("progress reported", iLastProgress == registry.find("WCAG").iSize, registry.find("WCAG").iSize.ToString(), iLastProgress.ToString());
        same("WCAG's record says 2026.11.30.1", "2026.11.30.1", library.installedVersion("WCAG"));

        // ---- offline ----
        File.Delete(Path.Combine(sFixture, "library.inix"));
        string sOffline;
        LibraryRegistry cached = library.readRegistry(transport, "https://raw.githubusercontent.com/JamalMazrui/DbDoLibrary/main/library.inix", sPrefix, out sOffline);
        check("offline: the last good registry is kept for browsing", cached != null && !cached.bFresh, "cached, not fresh", cached == null ? "none" : "fresh=" + cached.bFresh);
        if (cached != null)
        {
            result = library.install(cached, cached.find("RecipeTrail"), transport, null, none);
            check("offline: nothing downloads from a cached registry", result.sOutcome == "skipped", "skipped", result.sOutcome + ": " + result.sProblem);
        }

        // ---- a crash in the middle of a swap ----
        string sLive = library.databasePath("WCAG");
        string sBackup = sLive + ".crash.backup";
        File.Copy(sLive, sBackup);
        File.WriteAllText(sLive, "half written");
        string sManifest = File.ReadAllText(library.manifestPath, Encoding.UTF8);
        // Only WCAG's section, the last in alphabetical order, is made to look mid-swap. InixCodec writes "key = value"
        // (the first cycle's test looked for "state=installed", found nothing, and so had made no crash to mend).
        int iWcagAt = sManifest.IndexOf("[WCAG]");
        File.WriteAllText(library.manifestPath, sManifest.Substring(0, iWcagAt) + sManifest.Substring(iWcagAt).Replace("state = installed", "state = swapping\r\nbackup = " + sBackup + "\r\nnewSha256 = " + new string('1', 64) + "\r\nnewVersion = 2026.12.1.1"), new UTF8Encoding(true));
        check("the crash was staged", File.ReadAllText(library.manifestPath, Encoding.UTF8).Contains("state = swapping"), "state = swapping", "not staged");
        List<string> lsMended = library.recover();
        check("a crash mid-swap is mended from the backup", lsMended.Count >= 1 && lsMended[0].Contains("put back"), "old copy put back", string.Join(" | ", lsMended.ToArray()));
        check("the restored copy is a database again", Library.hasSqliteHeader(sLive), "SQLite header", "none");
        same("its version is the one before the swap", "2026.11.30.1", library.installedVersion("WCAG"));

        // ---- the audit Get Database and installs share (kit 1.337.0) ----
        List<string[]> lsMaster = new List<string[]>();
        lsMaster.Add(new string[] { "table", "defs", "CREATE TABLE defs (def_id INTEGER PRIMARY KEY, src, tbl, fld, val)" });
        lsMaster.Add(new string[] { "table", "stations", "CREATE TABLE stations (station_id INTEGER PRIMARY KEY, name, url)" });
        lsMaster.Add(new string[] { "table", "stations_fts", "CREATE VIRTUAL TABLE stations_fts USING fts5(name, content='stations')" });
        lsMaster.Add(new string[] { "table", "stations_fts_data", "CREATE TABLE 'stations_fts_data'(id INTEGER PRIMARY KEY, block BLOB)" });
        Dictionary<string, List<string>> dColumns = new Dictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase);
        dColumns["defs"] = new List<string> { "def_id", "src", "tbl", "fld", "val" };
        dColumns["stations"] = new List<string> { "station_id", "name", "url" };
        dColumns["stations_fts_data"] = new List<string> { "id", "block" };
        LibraryAudit audit = Library.auditSchema("ok", lsMaster, dColumns, new Dictionary<string, string>());
        check("a database following the pattern passes the audit", audit.lsProblems.Count == 0 && audit.lsAdvice.Count == 0, "no problems, no advice",
            string.Join("; ", audit.lsProblems.ToArray()) + " | " + string.Join("; ", audit.lsAdvice.ToArray()));
        audit = Library.auditSchema("*** in database main *** Page 3 is never used", lsMaster, dColumns, null);
        check("a damaged database is refused", audit.lsProblems.Count == 1 && audit.lsProblems[0].Contains("damaged"), "damaged", string.Join("; ", audit.lsProblems.ToArray()));
        List<string[]> lsExtension = new List<string[]>(lsMaster);
        lsExtension.Add(new string[] { "table", "vecs", "CREATE VIRTUAL TABLE vecs USING vec0(e float[4])" });
        Dictionary<string, string> dViews = new Dictionary<string, string>();
        dViews["view_sounds"] = "no such function: soundex2";
        audit = Library.auditSchema("ok", lsExtension, dColumns, dViews);
        check("an extension's virtual table and a view that does not open are refused", audit.lsProblems.Count == 2
            && audit.lsProblems.Exists(delegate(string s) { return s.Contains("vec0"); }) && audit.lsProblems.Exists(delegate(string s) { return s.Contains("soundex2"); }),
            "vec0 and soundex2", string.Join("; ", audit.lsProblems.ToArray()));
        List<string[]> lsBare = new List<string[]>();
        lsBare.Add(new string[] { "table", "people", "CREATE TABLE people (name)" });
        Dictionary<string, List<string>> dBare = new Dictionary<string, List<string>>();
        dBare["people"] = new List<string> { "name" };
        audit = Library.auditSchema("ok", lsBare, dBare, null);
        check("a plain SQLite file passes with advice", audit.lsProblems.Count == 0 && audit.lsAdvice.Count == 3, "0 problems, 3 advice",
            audit.lsProblems.Count + " problems, " + audit.lsAdvice.Count + " advice: " + string.Join("; ", audit.lsAdvice.ToArray()));
        audit = Library.auditSchema("ok", new List<string[]>(), new Dictionary<string, List<string>>(), null);
        check("a database with no table of its own is refused", audit.lsProblems.Exists(delegate(string s) { return s.Contains("no table"); }), "no table", string.Join("; ", audit.lsProblems.ToArray()));

        // ---- removing ----
        string sEditable = Path.Combine(sFixture, "editable", "RecipeTrail.db");
        Directory.CreateDirectory(Path.GetDirectoryName(sEditable));
        File.WriteAllBytes(sEditable, fakeDatabase("RecipeTrail", "", 9000));
        registry = readFresh(library, sHead + sWcag2 + sTrail1 + sShipped, transport);
        library.install(registry, registry.find("RecipeTrail"), transport, null, none);
        result = library.remove("RecipeTrail");
        check("RecipeTrail removed", result.bDone, "removed", result.sOutcome + ": " + result.sProblem);
        check("the editable copy with its records is kept", File.Exists(sEditable) && new FileInfo(sEditable).Length > 9000, "kept", File.Exists(sEditable) ? "changed" : "gone");
        result = library.remove("Elsewhere");
        check("a database the library did not install is not removed", result.sOutcome == "refused", "refused", result.sOutcome);
        result = library.remove("Shipped");
        check("removing the library copy of a shipped database says the shipped copy opens next", result.bDone && string.Join(" ", result.lsLog.ToArray()).Contains("ships"), "ships", string.Join(" | ", result.lsLog.ToArray()));
        same("and the shipped copy is what opens", Path.Combine(sFixture, "shipped", "Shipped.db"), library.resolvePath("Shipped"));
        check("the shipped copy itself is untouched", File.Exists(Path.Combine(sFixture, "shipped", "Shipped.db")), "present", "gone");

        // ---- a renamed database (17 December 2026): an installed copy under its former name moves to the new name ----
        string sOldBooks = release("OldBooks", "2026.12.12.1", "knowledge base", fakeDatabase("OldBooks", "2026.12.12.1", 800), null, false);
        LibraryRegistry oldRegistry = readFresh(library, sHead + sOldBooks, transport);
        check("OldBooks installed under its old name", oldRegistry != null && library.install(oldRegistry, oldRegistry.find("OldBooks"), transport, null, none).bDone, "installed", "not installed");
        string sNewBooks = release("NewBooks", "2026.12.16.1", "knowledge base", fakeDatabase("NewBooks", "2026.12.16.1", 900), null, false).Replace("dbSha256=", "formerly=OldBooks\ndbSha256=");
        check("a registry with an unsafe former name is refused", LibraryRegistry.parse(sHead + sNewBooks.Replace("formerly=OldBooks", "formerly=con"), sPrefix, out sProblem) == null && sProblem.Contains("former"), "refused: former", sProblem);
        LibraryRegistry newRegistry = readFresh(library, sHead + sNewBooks, transport);
        check("the new registry is read", newRegistry != null && newRegistry.find("NewBooks") != null && newRegistry.find("NewBooks").sFormerly == "OldBooks", "NewBooks formerly OldBooks", newRegistry == null ? "none" : "read");
        check("the old copy is gone from its old name", !File.Exists(library.databasePath("OldBooks")) && library.manifestEntry("OldBooks") == null, "gone", "still there");
        check("the old copy is under the new name", File.Exists(library.databasePath("NewBooks")) && Encoding.ASCII.GetString(File.ReadAllBytes(library.databasePath("NewBooks"))).Contains("id=OldBooks"), "moved", "missing");
        same("the moved copy's version is 0", "0", library.installedVersion("NewBooks"));
        same("the old path leads to the new one", library.databasePath("NewBooks"), library.renamedPath(library.databasePath("OldBooks")));
        same("a path never moved leads nowhere", "", library.renamedPath(library.databasePath("Elsewhere")));
        if (newRegistry != null) {
            same("the library offers Update for it", "Update", library.verbFor(newRegistry.find("NewBooks")));
            result = library.install(newRegistry, newRegistry.find("NewBooks"), transport, null, none);
            check("Update brings the new content", result.bDone && Encoding.ASCII.GetString(File.ReadAllBytes(library.databasePath("NewBooks"))).Contains("id=NewBooks"), "updated", result.sOutcome + " " + result.sProblem);
        }
        check("a second reading moves nothing", library.adoptRenamed().Count == 0, "nothing", "a move");

        // ---- reference databases follow the library (kit 1.469.39, 18 December 2026) ----
        same("a knowledgebase's kind is read from the registry", "knowledgebase", library.kindOf("NewBooks"));
        check("a knowledgebase is a reference", library.isReference("NewBooks"), "reference", "not");
        same("a former name leads to the new one", "NewBooks", library.newNameFor("OldBooks"));
        same("a name never used leads nowhere", "", library.newNameFor("Elsewhere"));
        same("an unsafe name leads nowhere", "", library.newNameFor("con"));
        {
            string sNewer = release("NewBooks", "2026.12.18.1", "knowledge base", fakeDatabase("NewBooks", "2026.12.18.1", 950), null, false).Replace("dbSha256=", "formerly=OldBooks\ndbSha256=");
            string sTrailHere = release("MyTrail", "2026.12.1.1", "trail", fakeDatabase("MyTrail", "2026.12.1.1", 700), null, false);
            LibraryRegistry trailRegistry = readFresh(library, sHead + sNewer + sTrailHere, transport);
            if (trailRegistry != null) library.install(trailRegistry, trailRegistry.find("MyTrail"), transport, null, none);
            string sTrailNewer = release("MyTrail", "2026.12.18.1", "trail", fakeDatabase("MyTrail", "2026.12.18.1", 720), null, false);
            string sNotHere = release("NotHere", "2026.12.18.1", "knowledge base", fakeDatabase("NotHere", "2026.12.18.1", 600), null, false);
            LibraryRegistry laterRegistry = readFresh(library, sHead + sNewer + sTrailNewer + sNotHere, transport);
            List<LibraryResult> lUpdated = library.updateReferences(laterRegistry, transport, none);
            check("a newer knowledgebase updates itself", lUpdated.Count == 1 && lUpdated[0].sId == "NewBooks" && lUpdated[0].bDone && library.installedVersion("NewBooks") == "2026.12.18.1", "NewBooks 2026.12.18.1", lUpdated.Count + " results, NewBooks " + library.installedVersion("NewBooks"));
            same("a trail waits for the person's choice", "2026.12.1.1", library.installedVersion("MyTrail"));
            check("a knowledgebase never installed is not fetched", !File.Exists(library.databasePath("NotHere")), "not fetched", "fetched");
            LibraryRegistry staleRegistry = laterRegistry;
            if (staleRegistry != null) staleRegistry.bFresh = false;
            check("a registry not read fresh updates nothing", library.updateReferences(staleRegistry, transport, none).Count == 0, "nothing", "something");
        }

        // ---- share links from cloud drives (kit 1.343.0): Get Database takes the link as the service gives it ----
        same("Dropbox dl=0 becomes dl=1", "https://www.dropbox.com/scl/fi/abc/Recipes.db?rlkey=xyz&dl=1", Web.directDownloadUrl("https://www.dropbox.com/scl/fi/abc/Recipes.db?rlkey=xyz&dl=0"));
        same("Dropbox with no dl gets dl=1", "https://www.dropbox.com/s/abc/Recipes.db?dl=1", Web.directDownloadUrl("https://www.dropbox.com/s/abc/Recipes.db"));
        same("Google Drive's file link becomes its download address", "https://drive.usercontent.google.com/download?id=1AbC_d-9&export=download&confirm=t", Web.directDownloadUrl("https://drive.google.com/file/d/1AbC_d-9/view?usp=sharing"));
        same("Google Drive's open?id= link too", "https://drive.usercontent.google.com/download?id=1AbC&export=download&confirm=t", Web.directDownloadUrl("https://drive.google.com/open?id=1AbC"));
        same("OneDrive gets download=1", "https://1drv.ms/u/c/abc/XyZ?e=Qw&download=1", Web.directDownloadUrl("https://1drv.ms/u/c/abc/XyZ?e=Qw"));
        same("Box's shared link becomes its static link", "https://app.box.com/shared/static/abc123", Web.directDownloadUrl("https://app.box.com/s/abc123"));
        same("any other address is unchanged", "https://example.org/Recipes.zip", Web.directDownloadUrl("https://example.org/Recipes.zip"));
        same("the service is named", "Google Drive", Web.cloudServiceName("https://drive.google.com/file/d/1AbC/view"));

        return finish();
    }

    static int finish()
    {
        Console.WriteLine("testLibrary: " + iPassed + " passed, " + iFailed + " failed");
        return iFailed == 0 ? 0 : 1;
    }
}
