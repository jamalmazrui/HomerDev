#!/usr/bin/env python3
"""verifyTutorials.py -- prove that the spoken tutorials match their walks, after buildTutorials has run.

    verifyTutorials                 the project this script sits in (its parent folder when it is in scripts)
    verifyTutorials C:\\DbDo         another project

WHY IT EXISTS (kit 1.323.0, 29 November 2026). Before a release announcement, nobody could say from the logs whether
DbDo's walks 0, 7 and 9 had been spoken again after their text changed: the app's build decided by file dates, which an
unzip resets, and said only "Tutorials already built and current". The transcript also turned out to hold fifteen
retired walks. This tool checks what ships, not what a tool said it did, and the build stops when anything is wrong,
because a tutorial that says other words than its transcript is a defect a listener will hear.

WHAT IT CHECKS, walk by walk (help\\Tutorial_<n>_<Name>.inix, spoken as help\\tutorials\\<n>_<Name>.mp3):

  - the recording is there, is not tiny, starts like an mp3, and (when ffprobe is found) plays for more than a few
    seconds;
  - its mark, <n>_<Name>.sha256, names the walk it was spoken from: the walk's SHA-256 must equal the walk on disk,
    and the fingerprint on its first line must equal the one made from that walk and the voices it names, the way
    buildTutorials makes it;
  - every walk was spoken with the same voices;
  - no recording or mark is left from a walk that no longer exists;
  - Tutorials.md holds exactly one generated walkthrough, no section under an old marker, and in it one section per
    walk, in order, with the walk's title and its number of steps;
  - TutorialFeed.xml has one episode per recording, with the recording's size, and Tutorials.m3u names each recording.

The console says what passed and what failed in plain words; the log, logs\\<App>-verifyTutorials-<stamp>.log, has
every walk, hash, size and duration. Exit code 0 means every check passed; 1 means at least one failed.
"""

import datetime, glob, hashlib, os, platform, re, shutil, subprocess, sys

iMinBytes = 10000
nMinSeconds = 5.0
sEndMark = "<!-- walkthrough ends -->"
sLegacyMark = "<!-- walkthrough: written by makeTutorial.py, do not edit between the markers -->"
sStartMark = "<!-- walkthrough: written by makeTutorials.py, do not edit between the markers -->"

lsFailures = []
lsWarnings = []
oLog = None


def note(sText):
    if oLog: oLog.write(datetime.datetime.now().strftime("%H:%M:%S") + " " + sText + "\n"); oLog.flush()
    return True


def say(sText):
    print(sText, flush=True)
    return note("SAY " + sText)


def fail(sText):
    lsFailures.append(sText)
    return note("FAIL " + sText)


def warn(sText):
    lsWarnings.append(sText)
    return note("WARN " + sText)


def plural(iCount, sNoun, sPlural=""):
    return "%d %s" % (iCount, sNoun if iCount == 1 else (sPlural or sNoun + "s"))


def projectOf(lsArgs):
    lsPlaces = [s for s in lsArgs if not s.startswith("-")]
    if lsPlaces: return os.path.abspath(lsPlaces[0])
    sHere = os.path.dirname(os.path.abspath(__file__))
    if os.path.basename(sHere).lower() in ("scripts", "exec", "tools"): return os.path.dirname(sHere)
    return sHere


def startLog(sProject):
    global oLog
    sApp = os.path.basename(sProject.rstrip("\\/")) or "Project"
    sFolder = os.path.join(sProject, "logs")
    os.makedirs(sFolder, exist_ok=True)
    sPath = os.path.join(sFolder, "%s-verifyTutorials-%s.log" % (sApp, datetime.datetime.now().strftime("%Y%m%d-%H%M%S")))
    oLog = open(sPath, "w", encoding="utf-8-sig", newline="\r\n")
    note("verifyTutorials start")
    note("env script=" + os.path.abspath(__file__))
    note("env python=" + platform.python_version())
    note("env platform=" + platform.platform())
    note("env cwd=" + os.getcwd())
    note("env command line=" + " ".join(sys.argv))
    note("setting project=" + sProject)
    note("setting minimum bytes=%d, minimum seconds=%.1f" % (iMinBytes, nMinSeconds))
    return sPath


def readText(sPath):
    with open(sPath, "r", encoding="utf-8-sig", errors="replace") as oFile:
        return oFile.read().replace("\r\n", "\n")


def fileHash(sPath):
    oHash = hashlib.sha256()
    with open(sPath, "rb") as oFile:
        for binChunk in iter(lambda: oFile.read(1 << 20), b""): oHash.update(binChunk)
    return oHash.hexdigest().lower()


def aboutOf(sText):
    """The walk's title and its number of steps, read the way makeTutorials reads them."""
    sSection = ""
    sTitle = ""
    iSteps = 0
    for sLine in sText.split("\n"):
        sTrim = sLine.strip()
        if not sTrim or sTrim.startswith(";"): continue
        oMatch = re.match(r"^\[(.+)\]$", sTrim)
        if oMatch:
            sSection = oMatch.group(1).strip().lower()
            if sSection == "step": iSteps += 1
            continue
        if sSection == "about" and not sTitle and sTrim.lower().startswith("title="): sTitle = sTrim[6:].strip()
    return sTitle, iSteps


def findFfprobe(sProject):
    sFound = shutil.which("ffprobe")
    if sFound: return sFound
    lsRoots = [os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages"), os.path.join(sProject, "exec"), r"C:\HomerDev\exec"]
    for sRoot in lsRoots:
        if sRoot and os.path.isdir(sRoot):
            lsHits = glob.glob(os.path.join(sRoot, "**", "ffprobe.exe"), recursive=True)
            if lsHits: return lsHits[0]
    return ""


def secondsOf(sFfprobe, sPath):
    if not sFfprobe: return None
    try:
        oRun = subprocess.run([sFfprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", sPath], capture_output=True, text=True, timeout=60)
        note("ffprobe %s: exit code %d, output %r" % (os.path.basename(sPath), oRun.returncode, oRun.stdout.strip()))
        if oRun.returncode != 0: return None
        return float(oRun.stdout.strip())
    except Exception as oError:
        note("ffprobe %s: %s" % (os.path.basename(sPath), oError))
        return None


def looksLikeMp3(sPath):
    with open(sPath, "rb") as oFile: binHead = oFile.read(3)
    return binHead == b"ID3" or (len(binHead) >= 2 and binHead[0] == 0xFF and (binHead[1] & 0xE0) == 0xE0)


def checkWalk(sWalk, sAudioDir, sFfprobe, dVoices):
    sStem = os.path.splitext(os.path.basename(sWalk))[0]
    sAudioStem = sStem[len("Tutorial_"):]
    sMp3 = os.path.join(sAudioDir, sAudioStem + ".mp3")
    sMark = os.path.join(sAudioDir, sAudioStem + ".sha256")
    note("walk %s -> %s" % (os.path.basename(sWalk), os.path.basename(sMp3)))
    if not os.path.isfile(sMp3): return fail("%s has no recording: %s is missing" % (sStem, os.path.basename(sMp3)))
    iBytes = os.path.getsize(sMp3)
    note("  bytes=%d" % iBytes)
    if iBytes < iMinBytes: fail("%s is only %d bytes, too small to be a spoken walk" % (os.path.basename(sMp3), iBytes))
    if not looksLikeMp3(sMp3): fail("%s does not start the way an mp3 does" % os.path.basename(sMp3))
    nSeconds = secondsOf(sFfprobe, sMp3)
    if nSeconds is not None:
        note("  seconds=%.1f" % nSeconds)
        if nSeconds < nMinSeconds: fail("%s plays for only %.1f seconds" % (os.path.basename(sMp3), nSeconds))
    if not os.path.isfile(sMark): return fail("%s has no mark saying which walk it was spoken from: %s is missing" % (os.path.basename(sMp3), os.path.basename(sMark)))
    lsLines = [s.strip() for s in readText(sMark).split("\n") if s.strip()]
    sPrint = lsLines[0].lower() if lsLines else ""
    sWalkHash = ""
    sVoices = None
    for sLine in lsLines[1:]:
        if sLine.startswith("walk "): sWalkHash = sLine[5:].strip().lower()
        elif sLine.startswith("voices "): sVoices = sLine[7:]
    sNowHash = fileHash(sWalk)
    note("  mark fingerprint=%s walk=%s voices=%s; walk on disk=%s" % (sPrint, sWalkHash, sVoices, sNowHash))
    if not sWalkHash or sVoices is None:
        return fail("%s was marked by a kit older than 1.323.0, so which walk it came from cannot be proved; buildTutorials adds the proof" % os.path.basename(sMark))
    if sWalkHash != sNowHash:
        return fail("%s was spoken from an earlier version of %s; buildTutorials speaks it again" % (os.path.basename(sMp3), os.path.basename(sWalk)))
    sRemade = hashlib.sha256((sNowHash + "|" + sVoices).encode("utf-8")).hexdigest().lower()
    if sRemade != sPrint:
        return fail("%s has a fingerprint that does not match its walk and voices" % os.path.basename(sMark))
    dVoices.setdefault(sVoices, []).append(sAudioStem)
    note("  PASS spoken from the walk as it stands")
    return True


def checkTranscript(sHelp, lsWalks):
    sPath = os.path.join(sHelp, "Tutorials.md")
    if not os.path.isfile(sPath): return fail("help\\Tutorials.md, the written tutorials, is missing")
    sText = readText(sPath)
    iStarts = sText.count(sStartMark)
    iEnds = sText.count(sEndMark)
    iLegacy = sText.count(sLegacyMark)
    note("transcript: start markers=%d, end markers=%d, old markers=%d" % (iStarts, iEnds, iLegacy))
    if iLegacy: fail("Tutorials.md still holds %s from the old makeTutorial.py; makeTutorials removes it" % plural(iLegacy, "section"))
    if iStarts != 1 or iEnds != 1: return fail("Tutorials.md should hold one generated walkthrough; it has %s and %s" % (plural(iStarts, "start marker"), plural(iEnds, "end marker")))
    sBlock = sText[sText.find(sStartMark) + len(sStartMark):sText.find(sEndMark)]
    lsSections = re.split(r"(?m)^## ", sBlock)[1:]
    lsHeadings = [s.split("\n", 1)[0].strip() for s in lsSections]
    note("transcript sections: " + " | ".join(lsHeadings))
    if len(lsSections) != len(lsWalks):
        return fail("Tutorials.md has %s in its walkthrough, but there are %s" % (plural(len(lsSections), "section"), plural(len(lsWalks), "walk")))
    for sWalk, sSection, sHeading in zip(lsWalks, lsSections, lsHeadings):
        sTitle, iSteps = aboutOf(readText(sWalk))
        iWritten = len(re.findall(r"(?m)^### Step ", sSection))
        note("  %s: title %r, %s; transcript %r, %s" % (os.path.basename(sWalk), sTitle, plural(iSteps, "step"), sHeading, plural(iWritten, "step")))
        if sTitle and not sHeading.endswith(sTitle): fail("Tutorials.md has %r where %s's title, %r, belongs" % (sHeading, os.path.basename(sWalk), sTitle))
        if iWritten != iSteps: fail("Tutorials.md writes %s for %s, which has %s" % (plural(iWritten, "step"), os.path.basename(sWalk), plural(iSteps, "step")))
    return True


def checkFeed(sHelp, sAudioDir, lsMp3s):
    sFeed = os.path.join(sHelp, "TutorialFeed.xml")
    if not os.path.isfile(sFeed): fail("help\\TutorialFeed.xml, the tutorial feed, is missing")
    else:
        sText = readText(sFeed)
        dLengths = {m.group(1): int(m.group(2)) for m in re.finditer(r'<enclosure url="tutorials/([^"]+)" length="(\d+)"', sText)}
        note("feed enclosures: %s" % dLengths)
        for sMp3 in lsMp3s:
            sName = os.path.basename(sMp3)
            if sName not in dLengths: fail("TutorialFeed.xml has no episode for %s" % sName)
            elif dLengths[sName] != os.path.getsize(sMp3): fail("TutorialFeed.xml gives %s as %d bytes; it is %d, so the feed was written before it was spoken" % (sName, dLengths[sName], os.path.getsize(sMp3)))
    sM3u = os.path.join(sAudioDir, "Tutorials.m3u")
    if not os.path.isfile(sM3u): return fail("help\\tutorials\\Tutorials.m3u, the playlist, is missing")
    sList = readText(sM3u)
    for sMp3 in lsMp3s:
        if os.path.basename(sMp3) not in sList: fail("Tutorials.m3u does not name %s" % os.path.basename(sMp3))
    return True


def main(lsArgs):
    sProject = projectOf(lsArgs)
    sLogPath = startLog(sProject)
    sHelp = os.path.join(sProject, "help")
    sAudioDir = os.path.join(sHelp, "tutorials")
    lsWalks = sorted(s for s in glob.glob(os.path.join(sHelp, "Tutorial_*.inix")) if re.match(r"^Tutorial_\d", os.path.basename(s)))
    note("walks found: " + ", ".join(os.path.basename(s) for s in lsWalks))
    if not lsWalks:
        say("0 tutorial walks here, so there is nothing to verify.")
        return 0
    say("Verifying %s and %s ..." % (plural(len(lsWalks), "spoken tutorial"), "their transcript"))
    sFfprobe = findFfprobe(sProject)
    note("ffprobe: " + (sFfprobe or "not found; durations are not measured, sizes and headers still are"))
    dVoices = {}
    for sWalk in lsWalks: checkWalk(sWalk, sAudioDir, sFfprobe, dVoices)
    if len(dVoices) > 1:
        fail("the walks were spoken with %s: %s" % (plural(len(dVoices), "set of voices", "sets of voices"), "; ".join("%s for %s" % (k, ", ".join(v)) for k, v in dVoices.items())))
    lsExpected = set(os.path.basename(s)[len("Tutorial_"):-len(".inix")] for s in lsWalks)
    for sPath in sorted(glob.glob(os.path.join(sAudioDir, "*.mp3")) + glob.glob(os.path.join(sAudioDir, "*.sha256"))):
        if os.path.splitext(os.path.basename(sPath))[0] not in lsExpected: fail("%s is left from a walk that no longer exists" % os.path.basename(sPath))
    checkTranscript(sHelp, lsWalks)
    lsMp3s = [os.path.join(sAudioDir, os.path.basename(s)[len("Tutorial_"):-len(".inix")] + ".mp3") for s in lsWalks]
    checkFeed(sHelp, sAudioDir, [s for s in lsMp3s if os.path.isfile(s)])
    for sText in lsWarnings: say("Note: " + sText)
    if lsFailures:
        say("The tutorials did not pass: %s." % plural(len(lsFailures), "problem"))
        for sText in lsFailures: say("  " + sText)
        say("The log has the detail: " + sLogPath)
        note("verifyTutorials end, failed")
        return 1
    say("The tutorials passed: every recording was spoken from its walk as it stands, and the transcript, feed and playlist match.")
    note("verifyTutorials end, passed")
    return 0


if __name__ == "__main__":
    try:
        iExit = main(sys.argv[1:])
    except Exception as oError:
        import traceback
        note("ERROR " + str(oError) + "\n" + traceback.format_exc())
        print("verifyTutorials could not finish: %s" % oError, flush=True)
        iExit = 1
    sys.exit(iExit)
