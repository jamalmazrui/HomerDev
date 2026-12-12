"""testReportTemplate: proves the report language, exec\\CSharp\\ReportTemplate.cs (kit 1.450.0, 11 December 2026).

    testReportTemplate      fetch Handlebars.Net, compile and run scripts\\testReportTemplate.cs; exit 0 when every check passes

Jamal asked for a report language that is not whitespace-dependent and joins Markdown with Handlebars. ReportTemplate.cs
is that language, and this proves it in every kit build before any app compiles it: the front matter, standalone block
tags, plurals, totals, groups, a script expression seeing its record, a dollar sign and indentation kept, and no HTML
escaping. Handlebars.Net comes pinned through the kit's own getNuGet, the way an app's build fetches it, so the test
also proves the fetch; it fetches into a temporary folder, so the kit keeps no packages. It compiles with the Roslyn csc of Visual Studio's Build Tools, since Handlebars.Net's delegates
use C# 7.2's in parameters, which the .NET Framework's own C# 5 compiler cannot call.

INIX TABLES IN MARKDOWN (1.452.0, from the extended-Markdown reports Claude and ChatGPT wrote for Jamal). The same eight cases go
through both twins of the expansion -- InixTable.expandMarkdownText in C#, expandMarkdownText in conversion.py -- and
each output must equal the one expected below: a plain block, a block quoted inside a longer fence (left alone), a
block never closed (left alone, and reported), a named block (left alone), a Global caption and fields, a multi-line
cell (a grid table), a tilde fence, and a block with no section. The Python twin is checked on any computer; the C#
twin where the test compiles. The report checks add a hard line break, a fenced code block, and a script that fails.
One check only informs: whether Handlebars.Net prints \\{{name}} as a literal {{name}}, as Handlebars.js documents;
its answer is logged and said, and decides what Developer.md may promise, but does not fail the build.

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


lInixCases = [
    ("plain block", "Intro\n```inix\n[]\nname=KEXP\ncity=Seattle\n[]\nname=WFUV\ncity=New York\n```\nEnd",
     "Intro\r\n\r\n| name | city |\r\n| --- | --- |\r\n| KEXP | Seattle |\r\n| WFUV | New York |\r\n\r\nEnd\r\n"),
    ("quoted in a longer fence", "````markdown\n```inix\n[]\ncity=Seattle\n```\n````",
     "````markdown\r\n```inix\r\n[]\r\ncity=Seattle\r\n```\r\n````\r\n"),
    ("never closed", "```inix\n[]\na=1", "```inix\r\n[]\r\na=1\r\n"),
    ("named block", "```inix stations\n[]\na=1\n```", "```inix stations\r\n[]\r\na=1\r\n```\r\n"),
    ("caption and fields", "```inix\n[Global]\ncaption=Cities\nfields=city\n[]\nname=A\ncity=B\n```",
     "\r\n| city |\r\n| --- |\r\n| B |\r\n\r\n: Cities\r\n\r\n"),
    ("multi-line cell", "```inix\n[]\nname=A\nnotes=`\nline one\nline two\n`\n```",
     "\r\n+------+----------+\r\n| name | notes    |\r\n+======+==========+\r\n| A    | line one |\r\n|      | line two |\r\n+------+----------+\r\n\r\n"),
    ("tilde fence", "~~~inix\n[]\na=1\n~~~", "\r\n| a |\r\n| --- |\r\n| 1 |\r\n\r\n"),
    ("no section", "```inix\ncity=Seattle\n```", "\r\n| city |\r\n| --- |\r\n| Seattle |\r\n\r\n"),
]


def escaped(sText):
    return (sText or "").replace("\r", "\\r").replace("\n", "\\n")


def checkPythonTwin():
    """The Python expansion against the expected outputs. Returns the number of failures."""
    sPython = os.path.join(sRoot, "exec", "Python")
    if sPython not in sys.path: sys.path.insert(0, sPython)
    import conversion
    iFailed = 0
    for sName, sInput, sExpected in lInixCases:
        sActual = conversion.expandMarkdownText(sInput)
        bProblem = bool(conversion.lsExpandProblems)
        if sName == "never closed" and not bProblem: sActual += " (and no problem was reported)"
        if sActual == sExpected: logLine("PASS inix in Markdown, Python: " + sName)
        else:
            iFailed += 1
            sayLine("Inix in Markdown, Python, FAIL %s: expected %s, got %s" % (sName, escaped(sExpected), escaped(sActual)))
    return iFailed


def main():
    logLine("testReportTemplate %s, python %s, %s, cwd %s, args %s" % (sys.argv[0], sys.version.split()[0], platform.platform(), os.getcwd(), sys.argv[1:]))
    iPythonFailed = checkPythonTwin()
    if iPythonFailed:
        sayLine("The Python twin of inix tables in Markdown failed %d of %d cases. See %s" % (iPythonFailed, len(lInixCases), sLog))
        return 1
    sayLine("The Python twin of inix tables in Markdown passed all %d cases." % len(lInixCases))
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
        for iCase, (sName, sInput, sExpected) in enumerate(lInixCases, 1):
            with open(os.path.join(sWork, "inixcase-%d.md" % iCase), "w", encoding="utf-8", newline="") as oFile: oFile.write(sName + "\n" + sInput)
        lsSources = [os.path.join(sRoot, "exec", "CSharp", "Inix.cs"), os.path.join(sRoot, "exec", "CSharp", "ReportTemplate.cs"),
                     os.path.join(sScriptDir, "testReportTemplate.cs")]
        for sSource in lsSources:
            if not os.path.isfile(sSource):
                sayLine("The report language test could not run: %s is missing." % sSource)
                return 1
            logLine("source %s, %d bytes" % (sSource, os.path.getsize(sSource)))
        sExe = os.path.join(sWork, "testReportTemplate.exe")
        lsCommand = [sCsc, "/nologo", "/out:" + sExe, "/reference:System.Core.dll", "/reference:System.Xml.dll",
                     "/reference:System.IO.Compression.dll", "/reference:System.IO.Compression.FileSystem.dll",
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
        dExpected = dict((sName, sExpected) for sName, sInput, sExpected in lInixCases)
        setSeen = set()
        for sLine in (oRun.stdout or "").splitlines():
            logLine("test: " + sLine)
            if sLine.startswith("FAIL "): lsFailed.append(sLine[5:])
            if sLine.startswith("INFO "): sayLine("Report language: " + sLine[5:])
            if sLine.startswith("INIXCASE "):
                sName, _, sActual = sLine[9:].partition("=")
                setSeen.add(sName)
                if sName not in dExpected: lsFailed.append("inix in Markdown, C#: an unknown case, " + sName)
                elif sActual != escaped(dExpected[sName]): lsFailed.append("inix in Markdown, C#: %s: expected %s, got %s" % (sName, escaped(dExpected[sName]), sActual))
        for sName in dExpected:
            if sName not in setSeen: lsFailed.append("inix in Markdown, C#: the case %s gave no answer" % sName)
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
