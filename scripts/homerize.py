r"""homerize.py -- make a legacy project a Homer project, so build_release works in its folder.

WHY (28 November 2026, Jamal, after build_release failed in his wcag_in_a_book folder: "Please convert to a homer
project so that command works. Do this generally to help me convert legacy projects to Homer projects."). His older
projects -- a Python script that makes a book, a 2015 command-line tool -- have a program and a repository but none of
what build_release runs: no build.cmd, no installer script, no RepoFiles.txt, no help folder. newHomerApp makes those
for a new app; this does the same for a project that already exists, without touching its program or its history.

    scripts\homerize                       the project in the current folder
    scripts\homerize C:\wcag_in_a_book     another one, on any drive
    scripts\homerize --dry                 say what would be done, and do nothing

WHAT IT DOES, IN ORDER, every step logged:

  1. Reads the project: its name (the folder's), its program (<Name>.py or <Name>.cs at the top), whether the program
     opens windows or writes to a console, the files git tracks, and the GitHub repository it pushes to. A folder whose
     name is not its program's or repository's is stopped with a plain message: every kit script takes the project's
     name from its folder, so C:\wcag_in_book cannot release wcag_in_a_book.
  2. Moves the documents a Homer project keeps in help\ there: announce.md becomes help\Announce.md, history.md
     help\History.md, and so on, under the names the Homer document set uses; an .htm made from one is removed, since
     the build makes it again beside the new .md. ReadMe.md and License.md stay at the top.
  3. Runs the kit's newHomerApp on the folder, which writes what a Homer app has and the project lacks: build.cmd,
     <Name>_setup.iss, version.txt, accept.inix, RepoFiles.txt, LocalFiles.txt, .gitattributes, License.md (MIT) and
     the starters of the document set. It never overwrites a file, so the program and its documents stay as they are.
  4. Fits what newHomerApp wrote to the program it found:
       - build.cmd: a console program is built as one (--console), and only the kit modules the program imports are
         bundled -- none, for a legacy program that imports none;
       - <Name>_setup.iss: a GUID of its own for AppId; for a console program, no desktop shortcut, no hotkey and no
         Launch box, since starting a command-line tool from the desktop runs it with no arguments;
       - RepoFiles.txt: every file git already carries is named, so nothing published is dropped from the repository;
       - LocalFiles.txt: a folder the program makes for its own work (wcag_work) and Python's caches stay on this disk;
       - help\History.md: one entry saying the project became a Homer project, with no invented history before it;
       - the ten tutorial skeletons newHomerApp writes are removed: a converted tool gets its walks when it has them.
  5. Says what to do next: run build_release, and read the build's log when a step fails.

WHAT IT DOES NOT DO: change the program's code, rename the folder, or push. The first build_release does the rest, and
its logs show what the next cycle should fix -- the kit's test-and-learn way.

THE LOG is logs\HomerDev-homerize-<stamp>.log in the kit, as every kit tool logs; the console says one line a step.
"""

import datetime
import glob
import os
import platform
import re
import shutil
import subprocess
import sys
import uuid

sHere = os.path.dirname(os.path.abspath(__file__))
sKit = os.path.dirname(sHere)
oLog = None
bDry = False

# The documents a Homer project keeps in help\, by the lowercase stem a legacy project may give them.
dHelpNames = {"announce": "Announce", "developer": "Developer", "faq": "FAQ", "history": "History", "hotkeys": "Hotkeys",
              "tutorials": "Tutorials"}
# Kit modules a Python program may import, which build.cmd then bundles.
lsKitModules = ["elevate", "inix", "lbc", "lbcnet", "log", "mdi", "paths", "say", "util", "web"]
# Signs that a program opens windows rather than writing to a console.
reWindowsPython = re.compile(r"^\s*(?:import|from)\s+(?:tkinter|wx|lbc|lbcnet|mdi|clr|PyQt\d|PySide\d)\b", re.M)


def log(sText):
    if oLog: oLog.write(datetime.datetime.now().strftime("%H:%M:%S") + " " + sText + "\n"); oLog.flush()
    return True


def say(sText):
    print(sText, flush=True)
    return log("SAY " + sText)


def readText(sPath):
    try: return open(sPath, "rb").read().decode("utf-8-sig", errors="replace")
    except OSError: return ""


def writeHomer(sPath, sText):
    """A file in the Homer encoding: UTF-8 with a byte order mark and CRLF, except .cmd and .bat, which take no mark."""
    if bDry: log("DRY would write %s" % sPath); return True
    sText = sText.replace("\r\n", "\n").replace("\n", "\r\n")
    bCmd = sPath.lower().endswith((".cmd", ".bat"))
    open(sPath, "w", encoding="utf-8" if bCmd else "utf-8-sig", newline="").write(sText)
    log("WROTE %s" % sPath)
    return True


def git(sRoot, lsArgs):
    try:
        oRun = subprocess.run(["git", "-C", sRoot] + lsArgs, capture_output=True, text=True, timeout=60)
        log("RUN git %s: exit %d" % (" ".join(lsArgs), oRun.returncode))
        return oRun.stdout if oRun.returncode == 0 else ""
    except Exception as oError:
        log("RUN git %s: could not run (%s)" % (" ".join(lsArgs), oError))
        return ""


def moveFile(sFrom, sTo):
    if bDry: log("DRY would move %s to %s" % (sFrom, sTo)); return False
    os.makedirs(os.path.dirname(sTo), exist_ok=True)
    shutil.move(sFrom, sTo)
    log("MOVED %s to %s" % (sFrom, sTo))
    return True


def migrateDocuments(sRoot):
    """Step 2: the documents a Homer project keeps in help, moved there under their Homer names. Answers how many."""
    iMoved = 0
    for sName in sorted(os.listdir(sRoot)):
        sStem, sExt = os.path.splitext(sName)
        if sExt.lower() != ".md" or sStem.lower() not in dHelpNames: continue
        sTo = os.path.join(sRoot, "help", dHelpNames[sStem.lower()] + ".md")
        if os.path.exists(sTo):
            # A copy already moved, as by an earlier run, is removed from the top; a different one is kept, and said.
            if readText(os.path.join(sRoot, sName)).replace("\r\n", "\n").strip() == readText(sTo).replace("\r\n", "\n").strip():
                if not bDry: os.remove(os.path.join(sRoot, sName))
                log("REMOVED %s: help\\%s holds the same text" % (sName, os.path.basename(sTo)))
            else:
                say("%s and help\\%s differ, so both are kept; merge them by hand and delete %s." % (sName, os.path.basename(sTo), sName))
            continue
        if moveFile(os.path.join(sRoot, sName), sTo): iMoved += 1
        for sHtm in (sStem + ".htm", sStem + ".html"):
            if os.path.isfile(os.path.join(sRoot, sHtm)):
                if not bDry: os.remove(os.path.join(sRoot, sHtm))
                log("REMOVED %s: the build makes help\\%s.htm from the moved .md" % (sHtm, dHelpNames[sStem.lower()]))
    return iMoved


def coveredBy(sPath, lsEntries):
    """Whether a path git tracks is named by a RepoFiles.txt line: the path itself, or a folder above it."""
    sLower = sPath.replace("\\", "/").lower()
    for sEntry in lsEntries:
        sEntry = sEntry.strip().replace("\\", "/").lower()
        if not sEntry or sEntry.startswith("#"): continue
        if sEntry == sLower or (sEntry.endswith("/") and sLower.startswith(sEntry)): return True
    return False


def appendLines(sPath, sHeading, lsLines):
    if not lsLines: return 0
    sText = readText(sPath).rstrip("\r\n") + "\n\n" + sHeading + "\n" + "\n".join(lsLines) + "\n"
    writeHomer(sPath, sText)
    return len(lsLines)


# Packages whose data files PyInstaller leaves out unless asked: python-docx's blank document, without which Document()
# fails in the built program though the script runs.
dCollectData = {"docx": "--collect-data docx", "pptx": "--collect-data pptx", "openpyxl": "--collect-data openpyxl"}


def fitBuild(sPath, bConsole, lsModules, sSource=""):
    sText = readText(sPath)
    lsExtra = [sFlag for sModule, sFlag in sorted(dCollectData.items()) if re.search(r"^\s*(?:import|from)\s+%s\b" % sModule, sSource, re.M)]
    if lsExtra:
        sText = re.sub(r'(?m)^set "pyiExtra=[^"]*"', 'set "pyiExtra=%s"' % " ".join(lsExtra), sText, count=1)
        log("BUILD pyiExtra %s" % " ".join(lsExtra))
    sOld = readText(sPath)
    sNew = re.sub(r'(?m)^set "pyiMode=[^"]*"', 'set "pyiMode=%s"' % ("--console" if bConsole else "--windowed"), sText, count=1)
    sNew = re.sub(r'(?m)^set "homerModules=[^"]*"', 'set "homerModules=%s"' % " ".join(lsModules), sNew, count=1)
    if sNew != sOld:
        writeHomer(sPath, sNew)
        log("BUILD pyiMode %s; homerModules %s" % ("--console" if bConsole else "--windowed", " ".join(lsModules) or "none"))
    return True


def fitInstaller(sPath, bConsole):
    sText = readText(sPath).replace("\r\n", "\n")
    sGuid = str(uuid.uuid4()).upper()
    sText = sText.replace("AppId={{00000000-0000-0000-0000-000000000000}", "AppId={{%s}" % sGuid, 1)
    log("INSTALLER AppId {%s}" % sGuid)
    if bConsole:
        # A COMMAND-LINE TOOL HAS NO DESKTOP SHORTCUT, HOTKEY OR LAUNCH BOX: each would run it with no arguments.
        sText = re.sub(r'(?m)^Name: "\{autodesktop\}\\\{#AppName\}";[^\n]*\n', "", sText)
        sText = re.sub(r'(?m)^Name: "\{group\}\\\{#AppName\}"; Filename: "\{app\}\\exec\\\{#AppExeName\}";[^\n]*\n', "", sText)
        sText = re.sub(r'(?ms)^; ---- 4\. Launch, marked -+\n.*?Check: homerFinishRuns\n', "; ---- 4. Launch: none, since this is a command-line tool (homerize).\n", sText)
        sText = sText.replace('Description: "Open the user guide (F1 in {#AppName})"', 'Description: "Open the user guide"')
        log("INSTALLER console program: no desktop shortcut, Start menu program entry or Launch box")
    writeHomer(sPath, sText)
    return True


def dropComponents(sPath, lsScripts):
    """The installer's [Files] lines and finish-page entries for kit components the program does not use: Ollama and
    its models for a program that never names Ollama, the screen reader scripts for a project that has none. A finish
    page offering to install Ollama for a book generator would be marked, and installed, by a person pressing Enter."""
    sText = readText(sPath).replace("\r\n", "\n")
    for sScript in lsScripts:
        sText = re.sub(r'(?m)^Source: "scripts\\%s";[^\n]*\n' % re.escape(sScript), "", sText)
        sText = re.sub(r'(?m)^FileName: "\{app\}\\scripts\\%s";(?:[^\n]*\\\n)*[^\n]*\n\n?' % re.escape(sScript), "", sText)
    if "installScreenReaderSupport.cmd" in lsScripts:
        # No screen reader scripts, so none are shipped, and the installer pattern's screen reader rules do not apply.
        sText = re.sub(r'(?m)^Source: "[^"]*(?:_JAWS\.zip|\.nvda-addon)";[^\n]*\n', "", sText)
        sText = sText.replace("//  The screen readers' four each (labelJaws, isInstallJaws ... labelNvda ...)\n//  come from HomerComponents.iss",
                              "//  The screen readers' functions come from HomerComponents.iss")
    writeHomer(sPath, sText)
    log("INSTALLER no entries for %s" % ", ".join(lsScripts))
    return True


def consoleAcceptance(sRoot, sApp, sSource):
    """accept.inix for a command-line program: it answers --help, and --version when it has one. newHomerApp's checks
    are a launch app's (/help, /source), which a legacy tool does not know."""
    lsChecks = ["[check]", "Name = the program answers --help", "Run = exec\\%s.exe --help" % sApp, "Expect = 0", ""]
    if "--version" in sSource:
        lsChecks += ["[check]", "Name = the program says its version", "Run = exec\\%s.exe --version" % sApp, "Expect = 0", ""]
    writeHomer(os.path.join(sRoot, "accept.inix"),
               "; accept.inix -- what \"done\" means for %s, a command-line program; scripts\\check runs each.\n; Written by the kit's homerize: "
               "add a check for each job the program does, as it is proved.\n\nFileTask = accept\n\n" % sApp + "\n".join(lsChecks))
    return True


def main(lsArgs):
    global oLog, bDry
    bDry = "--dry" in [s.lower() for s in lsArgs]
    lsPlaces = [s for s in lsArgs if not s.startswith("-")]
    sRoot = os.path.abspath(lsPlaces[0] if lsPlaces else os.getcwd()).rstrip("\\/")
    sApp = os.path.basename(sRoot)
    os.makedirs(os.path.join(sKit, "logs"), exist_ok=True)
    sLogPath = os.path.join(sKit, "logs", "HomerDev-homerize-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    oLog = open(sLogPath, "w", encoding="utf-8-sig", newline="\r\n")
    log("homerize.py started; Python %s at %s on %s; cwd %s; command line %s" % (platform.python_version(), sys.executable,
        platform.platform(), os.getcwd(), " ".join(sys.argv)))
    log("settings: project %s; name %s; dry %s; kit %s" % (sRoot, sApp, bDry, sKit))
    if not os.path.isdir(sRoot):
        say("There is no folder %s." % sRoot); return 1

    # 1. What the project is.
    sys.path.insert(0, sHere)
    import kind
    sKind, sWhy = kind.projectKind(sRoot)
    log("KIND %s: %s" % (sKind, sWhy))
    if sKind == "kit": say("This is the HomerDev kit itself, which is already a Homer project."); return 1
    if os.path.isfile(os.path.join(sRoot, "build.cmd")) and glob.glob(os.path.join(sRoot, "*_setup.iss")):
        say("%s already has build.cmd and an installer script, so it is already a Homer app. Run build_release there." % sApp)
        return 0
    lsPrograms = [s for s in (sApp + ".py", sApp + ".cs") if os.path.isfile(os.path.join(sRoot, s))]
    sRemote = git(sRoot, ["config", "--get", "remote.origin.url"]).strip()
    oRepo = re.search(r"github\.com[/:][^/]+/([^/]+?)(?:\.git)?/?$", sRemote, re.I)
    sRepo = oRepo.group(1) if oRepo else ""
    log("PROGRAM %s; repository %s" % (", ".join(lsPrograms) or "none named for the folder", sRemote or "none"))
    if sRepo and sRepo.lower() != sApp.lower():
        say("This folder is named %s, but its repository is %s. Every Homer script takes the project's name from its folder," % (sApp, sRepo))
        say("so rename the folder to %s, then run homerize there. Nothing was changed." % os.path.join(os.path.dirname(sRoot), sRepo))
        return 1
    if not lsPrograms:
        lsOthers = sorted(os.path.basename(s) for s in glob.glob(os.path.join(sRoot, "*.py")) + glob.glob(os.path.join(sRoot, "*.cs")))
        if sKind in ("collection", "page"):
            say("%s is a %s (%s), which build_release already handles with the kit's projectCycle; it needs no conversion." % (sApp, sKind, sWhy))
            return 0
        say("No program named for the folder, %s.py or %s.cs, was found%s. Name the folder for its program, then run homerize again."
            % (sApp, sApp, (" (there is " + ", ".join(lsOthers) + ")") if lsOthers else ""))
        return 1
    sProgram = lsPrograms[0]
    bPython = sProgram.endswith(".py")
    sSource = readText(os.path.join(sRoot, sProgram))
    if bPython:
        bConsole = not reWindowsPython.search(sSource)
        lsModules = sorted({m for m in lsKitModules if re.search(r"^\s*(?:import|from)\s+%s\b" % m, sSource, re.M)})
    else:
        bConsole = "System.Windows.Forms" not in sSource
        lsModules = []
    say("%s: %s, a %s program; homerize is making it a Homer project%s." % (sApp, sProgram, "console" if bConsole else "windowed",
        " (a dry run: nothing will be changed)" if bDry else ""))
    lsTracked = [s for s in git(sRoot, ["ls-files"]).splitlines() if s.strip()]
    log("TRACKED %d files" % len(lsTracked))
    lsBefore = set(os.path.relpath(s, sRoot).replace("\\", "/") for s in glob.glob(os.path.join(sRoot, "**", "*"), recursive=True))

    # 2. Documents into help\.
    iMoved = migrateDocuments(sRoot)
    say("Documents moved into help: %d." % iMoved)

    # 3. newHomerApp writes what is missing, and never overwrites.
    lsCommand = [sys.executable, os.path.join(sKit, "newHomerApp.py"), sApp, sRoot] + (["--python"] if bPython else [])
    if bDry:
        log("DRY would run %s" % " ".join(lsCommand))
    else:
        oRun = subprocess.run(lsCommand, capture_output=True, text=True)
        log("RUN %s: exit %d\n%s%s" % (" ".join(lsCommand), oRun.returncode, oRun.stdout, oRun.stderr))
        if oRun.returncode != 0:
            say("newHomerApp could not write the project's files; the log says why: " + sLogPath)
            return 1
    lsAfter = set(os.path.relpath(s, sRoot).replace("\\", "/") for s in glob.glob(os.path.join(sRoot, "**", "*"), recursive=True))
    lsNew = sorted(lsAfter - lsBefore)
    log("NEW %s" % ", ".join(lsNew))
    if bDry:
        say("A dry run: newHomerApp would write what is missing of build.cmd, %s_setup.iss, RepoFiles.txt, LocalFiles.txt and the help set." % sApp)
        say("The log: " + sLogPath)
        return 0

    # 4. Fitting it to the program.
    if "build.cmd" in lsNew and bPython: fitBuild(os.path.join(sRoot, "build.cmd"), bConsole, lsModules, sSource)
    if (sApp + "_setup.iss") in lsNew:
        sIss = os.path.join(sRoot, sApp + "_setup.iss")
        fitInstaller(sIss, bConsole)
        lsDrop = []
        if "ollama" not in sSource.lower(): lsDrop += ["installOllama.cmd", "installModels.cmd"]
        if not any(os.path.isdir(os.path.join(sRoot, "scripts", s)) for s in ("jaws", "nvda")): lsDrop.append("installScreenReaderSupport.cmd")
        if lsDrop: dropComponents(sIss, lsDrop)
    if "accept.inix" in lsNew and bConsole: consoleAcceptance(sRoot, sApp, sSource)
    if bConsole and not os.path.exists(os.path.join(sRoot, "help", "Hotkeys.md")):
        writeHomer(os.path.join(sRoot, "help", "Hotkeys.md"), "# %s Hotkeys\n\n%s is a command-line program, so it has no hotkeys. "
                   "Run it with --help for its options.\n" % (sApp, sApp))
    for sName in lsNew:
        if re.match(r"help/Tutorial_\d_.*\.inix$", sName):
            os.remove(os.path.join(sRoot, sName))
            log("REMOVED %s: a converted tool gets its walks when it has them" % sName)
    sRepoFiles = os.path.join(sRoot, "RepoFiles.txt")
    lsEntries = readText(sRepoFiles).splitlines()
    lsMissing = []
    for sPath in lsTracked:
        sNow = sPath
        if not os.path.exists(os.path.join(sRoot, sPath)):
            # A document moved into help\ is carried under its new name.
            sStem = os.path.splitext(os.path.basename(sPath))[0].lower()
            if sStem in dHelpNames: continue
        if not coveredBy(sNow, lsEntries + lsMissing): lsMissing.append(sNow)
    for sExtra in ("requirements.txt",):
        if os.path.isfile(os.path.join(sRoot, sExtra)) and not coveredBy(sExtra, lsEntries + lsMissing): lsMissing.append(sExtra)
    iRepo = appendLines(sRepoFiles, "# Carried before the project became a Homer project (homerize, %s), so nothing published is dropped." %
                        datetime.date.today().strftime("%d %B %Y").lstrip("0"), sorted(lsMissing, key=str.lower))
    lsLocal = []
    lsStandard = kind.standardFolders("app")
    for sName in sorted(os.listdir(sRoot)):
        sPath = os.path.join(sRoot, sName)
        if os.path.isdir(sPath) and sName.lower() not in lsStandard and not any(s.split("/")[0] == sName for s in lsTracked):
            lsLocal.append(sName + "/")
    if bPython and "__pycache__/" not in lsLocal: lsLocal.append("__pycache__/")
    sLocalFiles = os.path.join(sRoot, "LocalFiles.txt")
    lsHave = [s.strip().lower() for s in readText(sLocalFiles).splitlines()]
    lsLocal = [s for s in lsLocal if s.lower() not in lsHave]
    iLocal = appendLines(sLocalFiles, "# Made on this computer by the program, never pushed (homerize, %s)." %
                         datetime.date.today().strftime("%d %B %Y").lstrip("0"), lsLocal)
    if "help/History.md" in lsNew:
        writeHomer(os.path.join(sRoot, "help", "History.md"),
                   "# %s History\n\n## %s -- A Homer project\n\n- **%s became a Homer project,** made so by the HomerDev kit's homerize: it builds, "
                   "checks, pushes and releases with build_release, as every Homer app does. Its program is unchanged. Its history before this "
                   "is in the repository's commits.\n" % (sApp, datetime.date.today().strftime("%d %B %Y").lstrip("0"), sApp))
    say("Written: %d new files; %s named in RepoFiles.txt; %s kept local in LocalFiles.txt." % (len(lsNew),
        "%d already-published file%s" % (iRepo, "" if iRepo == 1 else "s"), "%d folder%s" % (iLocal, "" if iLocal == 1 else "s")))
    say("Next: run build_release in %s. When a step stops, its log in logs says why; upload the logs to learn from them." % sRoot)
    say("The log: " + sLogPath)
    return 0


if __name__ == "__main__":
    import traceback
    try:
        iCode = main(sys.argv[1:])
    except Exception:
        log("ERROR " + traceback.format_exc())
        print("homerize stopped on an error; the log in the kit's logs folder says where.")
        iCode = 1
    sys.exit(iCode)
