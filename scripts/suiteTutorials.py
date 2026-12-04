r"""suiteTutorials.py -- the Homer Suite's own ten spoken walks: written in the kit's help folder, spoken with the
kit's tutorial voices, and put beside the Homer Suite page, which links them.

    suiteTutorials                 speak what changed, and copy the walks to the Homer Suite page's folder
    suiteTutorials <folder>        copy them to <folder>\tutorials instead
    suiteTutorials --docs          write the transcript only, speaking nothing

WHY (3 December 2026, Jamal: "ensure that a set of tutorials is created, e.g., taking highlights from the app tutorials
in Homer Suite, but integrating and consolidating them well"). DbDo, EdSharp, FileDir and HomerView each have ten walks.
The suite's ten take their highlights and join them into one course, in the same pattern of ten: 0 Overview, 1 User
Interface (what the four share), 2 Install the Suite (HomerSuite_setup.exe), six task walks that move from one program
to the next, and 9 Conclusion. Their keys come from data\SuiteCatalog.inix and the apps' Hotkeys; their reader lines
from the apps' own walks, or marked for a live run where none holds one.

WHERE THEY LIVE. The scripts are help\SuiteTutorial_<n>_<Name>.inix in the kit, beside the kit's own walks and apart
from them by name, since the suite's installer and page are the kit's too and no new folder was wanted. The tutorial
tools work on a project's help folder, so this script makes one in work\HomerSuite\walks -- help\Tutorial_<n>_<Name>.inix
copied from the kit's suite walks, and scripts\ holding the kit's buildTutorials, makeTutorials and checkTutorial -- and
runs buildTutorials there. The tools find the kit's voices by climbing from there, and speak again only what changed,
since the folder is kept between runs. The audio, the transcript (Tutorials.htm and .md), the playlist and the feed are
then copied to the Homer Suite page's folder, in tutorials\, where MyPages' post publishes them with the page, and
scripts\suitePage lists them under Suite Tutorials.

THE LOG is logs\HomerDev-suiteTutorials-<stamp>.log. Exit 0 when the walks are spoken and copied or unchanged, 1 when
not. The kit's build runs it after suiteSetup; a failure is reported and does not stop the build.
"""

import datetime, glob, io, os, platform, re, shutil, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import libraryPage

sKit = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sStage = os.path.join(sKit, "work", "HomerSuite", "walks")
lsTools = ["buildTutorials.cmd", "buildTutorials.ps1", "checkTutorial.cmd", "checkTutorial.py", "makeTutorials.cmd", "makeTutorials.py"]
lsOutputs = ["Tutorials.htm", "TutorialFeed.xml"]
sStart = """---
title: "Homer Suite Tutorials"
author: "Jamal Mazrui"
---

# Homer Suite Tutorials

## Contents

- [1. Where to Go Next](#1-where-to-go-next)

## 1. Where to Go Next

Each program's own ten walks go further: its Help menu plays them, and the
[Homer Suite page](https://JamalMazrui.github.io/HomerSuite/) links every one. F1 in DbDo, EdSharp or FileDir opens
its guide; Alt+F10 in any of the four lists every command with its key.
"""
sLogPath = ""


def logLine(sText):
    if not sLogPath: return False
    with io.open(sLogPath, "a", encoding="utf-8") as fLog:
        fLog.write(datetime.datetime.now().strftime("%H:%M:%S") + "  " + sText + "\n")
    return True


def say(sText):
    print(sText, flush=True)
    return logLine("SAY " + sText)


def sameBytes(sOne, sTwo):
    return os.path.isfile(sOne) and os.path.isfile(sTwo) and open(sOne, "rb").read() == open(sTwo, "rb").read()


def copyIfChanged(sFrom, sTo):
    """Copies a file when the target differs; True when it was copied."""
    if sameBytes(sFrom, sTo): return False
    os.makedirs(os.path.dirname(sTo), exist_ok=True)
    shutil.copy2(sFrom, sTo)
    logLine("COPIED %s to %s" % (sFrom, sTo))
    return True


def stage():
    """The project-shaped folder the tutorial tools work in: the suite's walks and the kit's tools. Answers the walks'
    names as staged."""
    sHelp, sScripts = os.path.join(sStage, "help"), os.path.join(sStage, "scripts")
    os.makedirs(sHelp, exist_ok=True)
    os.makedirs(sScripts, exist_ok=True)
    lsStaged = []
    for sSource in sorted(glob.glob(os.path.join(sKit, "help", "SuiteTutorial_*.inix"))):
        sName = os.path.basename(sSource)[len("Suite"):]
        copyIfChanged(sSource, os.path.join(sHelp, sName))
        lsStaged.append(sName)
    # A WALK RENAMED OR RETIRED in the kit goes from the stage too, with its audio, so the page never lists it again.
    for sOld in glob.glob(os.path.join(sHelp, "Tutorial_*.inix")):
        if os.path.basename(sOld) not in lsStaged:
            os.remove(sOld)
            sAudio = os.path.join(sHelp, "tutorials", os.path.basename(sOld)[len("Tutorial_"):-len(".inix")] + ".mp3")
            if os.path.isfile(sAudio): os.remove(sAudio)
            logLine("RETIRED %s from the stage" % sOld)
    for sTool in lsTools:
        sFrom = os.path.join(sKit, "scripts", sTool)
        if os.path.isfile(sFrom): copyIfChanged(sFrom, os.path.join(sScripts, sTool))
    sTranscript = os.path.join(sHelp, "Tutorials.md")
    if not os.path.isfile(sTranscript):
        io.open(sTranscript, "wb").write(b"\xef\xbb\xbf" + sStart.replace("\n", "\r\n").encode("utf-8"))
        logLine("WROTE the transcript's starting document, %s" % sTranscript)
    return lsStaged


def speak(bDocs):
    """Runs the kit's buildTutorials in the stage; its exit code."""
    if os.name != "nt":
        lsCommand = [sys.executable, os.path.join(sStage, "scripts", "makeTutorials.py")]
    else:
        lsCommand = ["cmd.exe", "/c", os.path.join(sStage, "scripts", "buildTutorials.cmd")] + (["-docs"] if bDocs else [])
    logLine("RUN " + " ".join(lsCommand))
    # AS IT GOES (1.375.0, 3 December 2026): the first run's log ended at this RUN line, after fifteen silent minutes,
    # because buildTutorials' lines were kept until it finished. Each line now goes to the log at once, and a line that
    # names a walk is said on the console, so the build says which walk it is speaking.
    try:
        oProcess = subprocess.Popen(lsCommand, cwd=sStage, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    except Exception as oError:
        logLine("could not run: %s" % oError)
        return 1
    for sLine in oProcess.stdout:
        sLine = sLine.rstrip()
        if not sLine: continue
        logLine("  | " + sLine)
        if re.search(r"(?i)tutorial_\d|walk|speaking|spoken|wrote|error|fail", sLine): print("  " + sLine[:200], flush=True)
    iCode = oProcess.wait()
    logLine("exit %d" % iCode)
    return iCode


def publish(sOut):
    """Copies the audio, playlist, transcript and feed to <page folder>\\tutorials; answers how many files changed."""
    sHelp = os.path.join(sStage, "help")
    sTarget = os.path.join(sOut, "tutorials")
    iChanged = 0
    lsWanted = []
    for sAudio in sorted(glob.glob(os.path.join(sHelp, "tutorials", "*.mp3"))) + glob.glob(os.path.join(sHelp, "tutorials", "*.m3u")):
        lsWanted.append(os.path.basename(sAudio))
        iChanged += copyIfChanged(sAudio, os.path.join(sTarget, os.path.basename(sAudio)))
    for sName in lsOutputs:
        if os.path.isfile(os.path.join(sHelp, sName)):
            lsWanted.append(sName)
            iChanged += copyIfChanged(os.path.join(sHelp, sName), os.path.join(sTarget, sName))
    if os.path.isdir(sTarget):
        for sName in os.listdir(sTarget):
            if sName not in lsWanted and os.path.isfile(os.path.join(sTarget, sName)):
                os.remove(os.path.join(sTarget, sName))
                logLine("REMOVED %s, no longer a suite walk" % sName)
                iChanged += 1
    return iChanged


def main(lsArgs):
    global sLogPath
    os.makedirs(os.path.join(sKit, "logs"), exist_ok=True)
    sLogPath = os.path.join(sKit, "logs", "HomerDev-suiteTutorials-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    logLine("suiteTutorials %s; Python %s on %s; kit %s; working folder %s; command line %s" % (
        os.path.abspath(__file__), platform.python_version(), platform.platform(), sKit, os.getcwd(), " ".join(sys.argv)))
    bDocs = "--docs" in [s.lower() for s in lsArgs]
    lsFolders = [s for s in lsArgs if not s.startswith("-")]
    sOut = os.path.abspath(lsFolders[0]) if lsFolders else libraryPage.defaultFolder(sKit, "HomerSuite")
    logLine("stage %s; page folder %s; docs only %s" % (sStage, sOut, bDocs))
    lsStaged = stage()
    if not lsStaged:
        say("Suite tutorials: the kit's help folder holds no SuiteTutorial scripts, so there is nothing to speak.")
        return 0
    say("Suite tutorials: speaking %s with the tutorial voices; a walk not changed since it was spoken is kept, and a first run can take a quarter of an hour." % libraryPage.countNoun(len(lsStaged), "walk"))
    iExit = speak(bDocs)
    if iExit != 0:
        say("Suite tutorials: the walks were not all spoken; the log names why: %s" % sLogPath)
        return 1
    iAudio = len(glob.glob(os.path.join(sStage, "help", "tutorials", "*.mp3")))
    iChanged = publish(sOut)
    say("Suite tutorials: %s, %s spoken; %s." % (libraryPage.countNoun(len(lsStaged), "walk"), libraryPage.countNoun(iAudio, "recording"),
        ("%s copied to %s" % (libraryPage.countNoun(iChanged, "file"), os.path.join(sOut, "tutorials"))) if iChanged else "nothing changed"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as oError:
        import traceback
        logLine("CRASH " + traceback.format_exc())
        print("suiteTutorials stopped: %s. The log is %s." % (oError, sLogPath))
        sys.exit(1)
