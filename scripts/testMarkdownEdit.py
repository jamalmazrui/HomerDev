"""testMarkdownEdit: proves the kit's Markdown editing, exec\\CSharp\\MarkdownEdit.cs (kit 1.468.0, 13 December 2026).

    testMarkdownEdit   compile and run scripts\\testMarkdownEdit.cs; exit 0 when every check passes

Bold, italic, headings, lists, lazy block quotes, endnotes, links, images, citations, identifiers and the table of
contents, each a change to text that EdSharp, and any Homer app with a Markdown box, applies to its own control. The test
compiles with the .NET Framework's own csc.exe at C# 5, as the apps build. Every line goes to
logs\\HomerDev-testMarkdownEdit-<time>.log; on a computer that is not Windows it says so and passes, since there is no csc.exe."""

import datetime, os, platform, subprocess, sys, tempfile, traceback

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sRoot = os.path.dirname(sScriptDir)
if sScriptDir not in sys.path: sys.path.insert(0, sScriptDir)
from kind import writableLogDir
sLogDir = writableLogDir(sRoot)   # the kit's logs, or %LOCALAPPDATA%\\HomerDev\\logs for a kit in Program Files (1.239.0)
sLog = os.path.join(sLogDir, "HomerDev-testMarkdownEdit-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))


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
    logLine("testMarkdownEdit %s, python %s, %s, cwd %s, args %s" % (sys.argv[0], sys.version.split()[0], platform.platform(), os.getcwd(), sys.argv[1:]))
    if os.name != "nt":
        sayLine("The Markdown editing test needs Windows and its csc.exe; not run here.")
        return 0
    sCsc = findFrameworkCsc()
    if not sCsc:
        sayLine("The Markdown editing test could not run: no .NET Framework csc.exe under %SystemRoot%\\Microsoft.NET.")
        return 1
    lsSources = [os.path.join(sRoot, "exec", "CSharp", "MarkdownEdit.cs"), os.path.join(sScriptDir, "testMarkdownEdit.cs")]
    for sSource in lsSources:
        if not os.path.isfile(sSource):
            sayLine("The Markdown editing test could not run: %s is missing." % sSource)
            return 1
        logLine("source %s, %d bytes, modified %s" % (sSource, os.path.getsize(sSource), datetime.datetime.fromtimestamp(os.path.getmtime(sSource)).isoformat(timespec="seconds")))
    sExe = os.path.join(tempfile.gettempdir(), "HomerDev-testMarkdownEdit.exe")
    lsCommand = [sCsc, "/nologo", "/langversion:5", "/out:" + sExe, "/reference:System.Core.dll"] + lsSources
    logLine("compile: " + subprocess.list2cmdline(lsCommand))
    oDone = subprocess.run(lsCommand, capture_output=True, text=True, timeout=300)
    for sLine in ((oDone.stdout or "") + (oDone.stderr or "")).splitlines(): logLine("csc: " + sLine)
    logLine("csc exit %d" % oDone.returncode)
    if oDone.returncode != 0 or not os.path.isfile(sExe):
        lsErrors = [s for s in (oDone.stdout or "").splitlines() if " error " in s]
        sayLine("The Markdown editing did not compile at C# 5" + (": " + lsErrors[0].strip() if lsErrors else "") + ". See " + sLog)
        return 1
    oRun = subprocess.run([sExe], capture_output=True, text=True, timeout=120)
    lsFailed = []
    sSummary = ""
    for sLine in (oRun.stdout or "").splitlines():
        logLine("test: " + sLine)
        if sLine.startswith("FAIL "): lsFailed.append(sLine[5:])
        if sLine.startswith("testMarkdownEdit: ") and " passed, " in sLine: sSummary = sLine[len("testMarkdownEdit: "):]
    for sLine in (oRun.stderr or "").splitlines(): logLine("test stderr: " + sLine)
    logLine("test exit %d" % oRun.returncode)
    try: os.remove(sExe)
    except OSError: pass
    for sLine in lsFailed: sayLine("Structured data test FAIL " + sLine)
    if oRun.returncode != 0 or lsFailed or not sSummary:
        sayLine("The Markdown editing test failed (%s). See %s" % (sSummary or "exit %d" % oRun.returncode, sLog))
        return 1
    sayLine("The Markdown editing passed its test: %s." % sSummary)
    return 0


if __name__ == "__main__":
    try: iCode = main()
    except Exception as oError:
        logLine(traceback.format_exc())
        sayLine("The Markdown editing test stopped with: %s" % oError)
        iCode = 1
    sys.exit(iCode)
