"""testStructuredData: proves the kit's schema.org reader, exec\\CSharp\\StructuredData.cs (kit 1.345.0, 30 November 2026).

    testStructuredData   compile and run scripts\\testStructuredData.cs; exit 0 when every check passes

Cycle 1 of JobTrail's posting reader: a job page's JSON-LD (schema.org JobPosting, the de facto format, which Google's
job search reads) is found and read into plain fields -- employer, title, location, pay in words, dates, employment
type, reference, url, description -- from sample pages in the shapes job sites use. Any saved page in
notes\\pages (.htm or .html), the kit's folder that is never pushed, is read as well and its fields logged,
so a real LinkedIn, Indeed or employer page shows what it gives without being published. The test compiles with the .NET Framework's own csc.exe at C# 5, as the apps build.

Every line goes to logs\\HomerDev-testStructuredData-<time>.log: the computer, the compiler and its messages, each check
with its expected and actual values, and each page's fields. The build runs this and fails when a check fails; on a
computer that is not Windows it says so and passes, since there is no csc.exe."""

import datetime, os, platform, subprocess, sys, tempfile, traceback

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sRoot = os.path.dirname(sScriptDir)
if sScriptDir not in sys.path: sys.path.insert(0, sScriptDir)
from kind import writableLogDir
sLogDir = writableLogDir(sRoot)   # the kit's logs, or %LOCALAPPDATA%\\HomerDev\\logs for a kit in Program Files (1.239.0)
sLog = os.path.join(sLogDir, "HomerDev-testStructuredData-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))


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
    logLine("testStructuredData %s, python %s, %s, cwd %s, args %s" % (sys.argv[0], sys.version.split()[0], platform.platform(), os.getcwd(), sys.argv[1:]))
    if os.name != "nt":
        sayLine("The structured data test needs Windows and its csc.exe; not run here.")
        return 0
    sCsc = findFrameworkCsc()
    if not sCsc:
        sayLine("The structured data test could not run: no .NET Framework csc.exe under %SystemRoot%\\Microsoft.NET.")
        return 1
    lsSources = [os.path.join(sRoot, "exec", "CSharp", "StructuredData.cs"), os.path.join(sScriptDir, "testStructuredData.cs")]
    for sSource in lsSources:
        if not os.path.isfile(sSource):
            sayLine("The structured data test could not run: %s is missing." % sSource)
            return 1
        logLine("source %s, %d bytes, modified %s" % (sSource, os.path.getsize(sSource), datetime.datetime.fromtimestamp(os.path.getmtime(sSource)).isoformat(timespec="seconds")))
    sExe = os.path.join(tempfile.gettempdir(), "HomerDev-testStructuredData.exe")
    lsCommand = [sCsc, "/nologo", "/langversion:5", "/out:" + sExe, "/reference:System.Core.dll"] + lsSources
    logLine("compile: " + subprocess.list2cmdline(lsCommand))
    oDone = subprocess.run(lsCommand, capture_output=True, text=True, timeout=300)
    for sLine in ((oDone.stdout or "") + (oDone.stderr or "")).splitlines(): logLine("csc: " + sLine)
    logLine("csc exit %d" % oDone.returncode)
    if oDone.returncode != 0 or not os.path.isfile(sExe):
        lsErrors = [s for s in (oDone.stdout or "").splitlines() if " error " in s]
        sayLine("The structured data reader did not compile at C# 5" + (": " + lsErrors[0].strip() if lsErrors else "") + ". See " + sLog)
        return 1
    oRun = subprocess.run([sExe, os.path.join(sRoot, "notes", "pages")], capture_output=True, text=True, timeout=120)
    lsFailed = []
    sSummary = ""
    for sLine in (oRun.stdout or "").splitlines():
        logLine("test: " + sLine)
        if sLine.startswith("FAIL "): lsFailed.append(sLine[5:])
        if sLine.startswith("testStructuredData: ") and " passed, " in sLine: sSummary = sLine[len("testStructuredData: "):]
    for sLine in (oRun.stderr or "").splitlines(): logLine("test stderr: " + sLine)
    logLine("test exit %d" % oRun.returncode)
    try: os.remove(sExe)
    except OSError: pass
    for sLine in lsFailed: sayLine("Structured data test FAIL " + sLine)
    if oRun.returncode != 0 or lsFailed or not sSummary:
        sayLine("The structured data test failed (%s). See %s" % (sSummary or "exit %d" % oRun.returncode, sLog))
        return 1
    iPages = len([s for s in (oRun.stdout or "").splitlines() if s.startswith("PAGE ")])
    sayLine("The structured data reader passed its test: %s%s." % (sSummary, (", and read %d saved page%s" % (iPages, "" if iPages == 1 else "s")) if iPages else ""))
    return 0


if __name__ == "__main__":
    try: iCode = main()
    except Exception as oError:
        logLine(traceback.format_exc())
        sayLine("The structured data test stopped with: %s" % oError)
        iCode = 1
    sys.exit(iCode)
