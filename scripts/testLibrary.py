"""testLibrary: proves the database library's client, exec\\CSharp\\Library.cs (kit 1.333.0, 30 November 2026).

    testLibrary         compile and run scripts\\testLibrary.cs; exit 0 when every check passes

Cycle 3 of the library plan (DbDoLibrary_Claude3.md): the client is proved against a local fixture before anything is
published. The test compiles with the .NET Framework's own csc.exe at C# 5, the compiler DbDo, EdSharp and FileDir build
with, beside exec\\CSharp\\Inix.cs and Library.cs. In a fixture folder that plays GitHub, it reads and refuses
registries, decides each verb, installs and updates, rejects a wrong hash, a two-file zip and a wrong identity, defers
for an open window, a journal file and another instance's lock, refuses low disk space, cancels, reads offline, mends a
crash mid-swap, audits shared databases by the rules Get Database also uses, and removes only what the library
placed, keeping an editable copy and the shipped copy.

Every line goes to logs\\HomerDev-testLibrary-<time>.log: the computer, the compiler and its messages, and each check
with its expected and actual values. The build runs this and fails when it fails; on a computer that is not Windows it
says so and passes, since there is no csc.exe."""

import datetime, os, platform, subprocess, sys, tempfile, traceback

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sRoot = os.path.dirname(sScriptDir)
if sScriptDir not in sys.path: sys.path.insert(0, sScriptDir)
from kind import writableLogDir
sLogDir = writableLogDir(sRoot)   # the kit's logs, or %LOCALAPPDATA%\\HomerDev\\logs for a kit in Program Files (1.239.0)
sLog = os.path.join(sLogDir, "HomerDev-testLibrary-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))


def logLine(sText):
    with open(sLog, "a", encoding="utf-8") as oFile: oFile.write(datetime.datetime.now().isoformat(timespec="milliseconds") + "  " + sText + "\n")
    return True


def sayLine(sText):
    print(sText)
    logLine("CONSOLE: " + sText)
    return True


def findFrameworkCsc():
    """The .NET Framework 4 csc.exe, 64-bit first. Returns "" when there is none."""
    sWindows = os.environ.get("SystemRoot", r"C:\Windows")
    for sFolder in ("Framework64", "Framework"):
        sPath = os.path.join(sWindows, "Microsoft.NET", sFolder, "v4.0.30319", "csc.exe")
        if os.path.isfile(sPath): return sPath
    return ""


def main():
    logLine("testLibrary %s, python %s, %s, cwd %s, args %s" % (sys.argv[0], sys.version.split()[0], platform.platform(), os.getcwd(), sys.argv[1:]))
    if os.name != "nt":
        sayLine("The library client test needs Windows and its csc.exe; not run here.")
        return 0
    sCsc = findFrameworkCsc()
    if not sCsc:
        sayLine("The library client test could not run: no .NET Framework csc.exe under %SystemRoot%\\Microsoft.NET.")
        return 1
    lsSources = [os.path.join(sRoot, "exec", "CSharp", "Inix.cs"), os.path.join(sRoot, "exec", "CSharp", "Library.cs"), os.path.join(sRoot, "exec", "CSharp", "Web.cs"),
                 os.path.join(sScriptDir, "testLibrary.cs")]
    for sSource in lsSources:
        if not os.path.isfile(sSource):
            sayLine("The library client test could not run: %s is missing." % sSource)
            return 1
        logLine("source %s, %d bytes, modified %s" % (sSource, os.path.getsize(sSource), datetime.datetime.fromtimestamp(os.path.getmtime(sSource)).isoformat(timespec="seconds")))
    sExe = os.path.join(tempfile.gettempdir(), "HomerDev-testLibrary.exe")
    lsCommand = [sCsc, "/nologo", "/langversion:5", "/out:" + sExe, "/reference:System.Core.dll", "/reference:System.Xml.dll",
                 "/reference:System.IO.Compression.dll", "/reference:System.IO.Compression.FileSystem.dll"] + lsSources
    logLine("compile: " + subprocess.list2cmdline(lsCommand))
    oDone = subprocess.run(lsCommand, capture_output=True, text=True, timeout=300)
    for sLine in ((oDone.stdout or "") + (oDone.stderr or "")).splitlines(): logLine("csc: " + sLine)
    logLine("csc exit %d" % oDone.returncode)
    if oDone.returncode != 0 or not os.path.isfile(sExe):
        lsErrors = [s for s in (oDone.stdout or "").splitlines() if " error " in s]
        sayLine("The library client did not compile at C# 5" + (": " + lsErrors[0].strip() if lsErrors else "") + ". See " + sLog)
        return 1
    oRun = subprocess.run([sExe], capture_output=True, text=True, timeout=120)
    lsFailed = []
    sSummary = ""
    for sLine in (oRun.stdout or "").splitlines():
        logLine("test: " + sLine)
        if sLine.startswith("FAIL "): lsFailed.append(sLine[5:])
        if sLine.startswith("testLibrary: ") and " passed, " in sLine: sSummary = sLine[len("testLibrary: "):]
    for sLine in (oRun.stderr or "").splitlines(): logLine("test stderr: " + sLine)
    logLine("test exit %d" % oRun.returncode)
    try: os.remove(sExe)
    except OSError: pass
    for sLine in lsFailed: sayLine("Library test FAIL " + sLine)
    if oRun.returncode != 0 or lsFailed or not sSummary:
        sayLine("The library client test failed (%s). See %s" % (sSummary or "exit %d" % oRun.returncode, sLog))
        return 1
    sayLine("The library client passed its test: %s, against a local fixture." % sSummary)
    return 0


if __name__ == "__main__":
    try: iCode = main()
    except Exception as oError:
        logLine(traceback.format_exc())
        sayLine("The library client test stopped with: %s" % oError)
        iCode = 1
    sys.exit(iCode)
