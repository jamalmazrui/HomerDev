"""testReportTemplate: proves the report language, exec\\CSharp\\ReportTemplate.cs (kit 1.450.0, 11 December 2026).

    testReportTemplate      fetch Handlebars.Net, compile and run scripts\\testReportTemplate.cs; exit 0 when every check passes

Jamal asked for a report language that is not whitespace-dependent and joins Markdown with Handlebars. ReportTemplate.cs
is that language, and this proves it in every kit build before any app compiles it: the front matter, standalone block
tags, plurals, totals, groups, a script expression seeing its record, a dollar sign and indentation kept, and no HTML
escaping. Handlebars.Net comes pinned through the kit's own getNuGet, the way an app's build fetches it, so the test
also proves the fetch; it fetches into a temporary folder, so the kit keeps no packages. It compiles with the Roslyn csc of Visual Studio's Build Tools, since Handlebars.Net's delegates
use C# 7.2's in parameters, which the .NET Framework's own C# 5 compiler cannot call.

Every line goes to logs\\HomerDev-testReportTemplate-<time>.log: the computer, the fetch, the compiler and its
messages, and each check with its expected and actual values. On a computer that is not Windows it says so and passes."""

import datetime, glob, os, platform, shutil, subprocess, sys, tempfile, traceback

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sRoot = os.path.dirname(sScriptDir)
if sScriptDir not in sys.path: sys.path.insert(0, sScriptDir)
from kind import writableLogDir
sLogDir = writableLogDir(sRoot)
sLog = os.path.join(sLogDir, "HomerDev-testReportTemplate-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
sHandlebarsId, sHandlebarsVersion, sHandlebarsDll = "Handlebars.Net", "2.1.4", "Handlebars.dll"


def logLine(sText):
    with open(sLog, "a", encoding="utf-8") as oFile: oFile.write(datetime.datetime.now().isoformat(timespec="milliseconds") + "  " + sText + "\n")
    return True


def sayLine(sText):
    print(sText)
    logLine("CONSOLE: " + sText)
    return True


def findRoslynCsc():
    """The Roslyn csc.exe of Visual Studio 2022, Build Tools first, as the apps' builds look for it. "" when none."""
    lsBases = [os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"), os.environ.get("ProgramFiles", r"C:\Program Files")]
    for sBase in lsBases:
        for sEdition in ("BuildTools", "Community", "Professional", "Enterprise"):
            sPath = os.path.join(sBase, "Microsoft Visual Studio", "2022", sEdition, "MSBuild", "Current", "Bin", "Roslyn", "csc.exe")
            if os.path.isfile(sPath): return sPath
    for sPath in glob.glob(os.path.join(lsBases[0], "Microsoft Visual Studio", "*", "*", "MSBuild", "Current", "Bin", "Roslyn", "csc.exe")):
        return sPath
    return ""


def main():
    logLine("testReportTemplate %s, python %s, %s, cwd %s, args %s" % (sys.argv[0], sys.version.split()[0], platform.platform(), os.getcwd(), sys.argv[1:]))
    if os.name != "nt":
        sayLine("The report language test needs Windows and its csc.exe; not run here.")
        return 0
    sCsc = findRoslynCsc()
    if not sCsc:
        sayLine("The report language test could not run: no Roslyn csc.exe from Visual Studio 2022 Build Tools.")
        return 1
    logLine("compiler %s" % sCsc)
    sWork = tempfile.mkdtemp(prefix="HomerDev-testReportTemplate-")
    try:
        lsFetch = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(sScriptDir, "getNuGet.ps1"),
                   "-Id", sHandlebarsId, "-Version", sHandlebarsVersion, "-Dll", sHandlebarsDll, "-Out", sWork]
        logLine("fetch: " + subprocess.list2cmdline(lsFetch))
        oFetch = subprocess.run(lsFetch, capture_output=True, text=True, timeout=600, cwd=sWork)
        for sLine in ((oFetch.stdout or "") + (oFetch.stderr or "")).splitlines(): logLine("getNuGet: " + sLine)
        logLine("getNuGet exit %d" % oFetch.returncode)
        # System.ValueTuple, the one assembly Handlebars.Net's Framework build names, beside the test as an app's exec
        # holds it (DbDo's from PdfPig); on .NET Framework 4.7 and later it forwards to the Framework's own.
        lsTuple = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(sScriptDir, "getNuGet.ps1"),
                   "-Id", "System.ValueTuple", "-Version", "4.5.0", "-Dll", "System.ValueTuple.dll", "-Out", sWork]
        oTuple = subprocess.run(lsTuple, capture_output=True, text=True, timeout=600, cwd=sWork)
        for sLine in ((oTuple.stdout or "") + (oTuple.stderr or "")).splitlines(): logLine("getNuGet: " + sLine)
        logLine("getNuGet System.ValueTuple exit %d" % oTuple.returncode)
        sDll = os.path.join(sWork, sHandlebarsDll)
        if oFetch.returncode != 0 or not os.path.isfile(sDll):
            sayLine("The report language test could not fetch %s %s. See %s" % (sHandlebarsId, sHandlebarsVersion, sLog))
            return 1
        lsSources = [os.path.join(sRoot, "exec", "CSharp", "ReportTemplate.cs"), os.path.join(sScriptDir, "testReportTemplate.cs")]
        for sSource in lsSources:
            if not os.path.isfile(sSource):
                sayLine("The report language test could not run: %s is missing." % sSource)
                return 1
            logLine("source %s, %d bytes" % (sSource, os.path.getsize(sSource)))
        sExe = os.path.join(sWork, "testReportTemplate.exe")
        lsCommand = [sCsc, "/nologo", "/out:" + sExe, "/reference:System.Core.dll",
                     "/reference:" + sDll] + lsSources
        logLine("compile: " + subprocess.list2cmdline(lsCommand))
        oDone = subprocess.run(lsCommand, capture_output=True, text=True, timeout=300)
        for sLine in ((oDone.stdout or "") + (oDone.stderr or "")).splitlines(): logLine("csc: " + sLine)
        logLine("csc exit %d" % oDone.returncode)
        if oDone.returncode != 0 or not os.path.isfile(sExe):
            lsErrors = [s.strip() for s in (oDone.stdout or "").splitlines() if " error " in s]
            for sError in lsErrors[:5]: sayLine("Report language compile error: " + sError)
            sayLine("The report language did not compile. See " + sLog)
            return 1
        oRun = subprocess.run([sExe], capture_output=True, text=True, timeout=120, cwd=sWork)
        lsFailed, sSummary = [], ""
        for sLine in (oRun.stdout or "").splitlines():
            logLine("test: " + sLine)
            if sLine.startswith("FAIL "): lsFailed.append(sLine[5:])
            if sLine.startswith("testReportTemplate: ") and " passed, " in sLine: sSummary = sLine[len("testReportTemplate: "):]
        for sLine in (oRun.stderr or "").splitlines(): logLine("test stderr: " + sLine)
        logLine("test exit %d" % oRun.returncode)
        for sLine in lsFailed: sayLine("Report language test FAIL " + sLine)
        if oRun.returncode != 0 or lsFailed or not sSummary:
            sayLine("The report language test failed (%s). See %s" % (sSummary or "exit %d" % oRun.returncode, sLog))
            return 1
        sayLine("The report language passed its test: %s." % sSummary)
        return 0
    finally:
        shutil.rmtree(sWork, ignore_errors=True)


if __name__ == "__main__":
    try: iCode = main()
    except Exception as oError:
        logLine(traceback.format_exc())
        sayLine("The report language test stopped with: %s" % oError)
        iCode = 1
    sys.exit(iCode)
