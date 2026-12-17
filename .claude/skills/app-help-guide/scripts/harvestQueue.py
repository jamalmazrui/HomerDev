r"""harvestQueue.py version 13 -- gathers the help guides a collection has asked for, as the first part of its build.

    harvestQueue <collection>       what the kit's projectCycle runs before buildGuide, in a guides collection
    harvestQueue                    the collection in the current folder, by hand
    harvestQueue <collection> --trim [Folder ...]
                                    trims the named harvests' archives now, or every harvest's when none is named;
                                    a collection's scripts\trimHarvest.cmd runs this for the current folder

VERSION 12 (16 December 2026). A GATHERING STOPPED FROM THE KEYBOARD IS NOT FINISHED. A harvester stopped by hand
saved pages and exited 0, so its gathering was marked finished, its guide built from part of the estate, and its folder
deleted. A harvester now exits 130 when stopped from the keyboard (makeHarvester version 14), and 130, like 75, leaves
the gathering unfinished, so the next build resumes it.

VERSION 11 (6 December 2026). A SITE THAT REFUSES TWO BUILDS RUNNING IS LEFT ALONE. gnu.org stopped answering Jamal's
computer on 3 December, after 481 pages of the Emacs manual, and every build since spent minutes asking it again for
nothing. Now, when a gathering's harvester stops because its site stopped answering (exit 75), saves no new page, and
its last run ended the same way, the gathering is marked finished with what it has: request.txt says partial=yes, the
guide is built from the pages already saved, and the build stops asking. To try the site again, give the guide a later
asked= day.

VERSION 10 (4 December 2026). RESUMED GATHERINGS GO LAST. Emacs, resumed from the day before, was first in the queue,
and while gnu.org refused Jamal's computer the three new guides behind it (Eurobraille b.suite, Homer Suite and
LibreOffice Base) were never gathered. A gathering an earlier cycle left unfinished now waits until every new one has
run.

VERSION 9 (3 December 2026). A HARVESTER THAT STOPS BECAUSE ITS SITE STOPPED ANSWERING exits 75 (makeHarvester
version 7). Such a gathering is not finished, though it saved pages: request.txt is left without "finished", so the
next build resumes it, and the closing list says it stopped early. gnu.org did this to the Emacs manual.

WHY (14 November 2026). Gathering a new guide took four steps by hand: ask makeHarvester for the harvester, run it,
find its archive, upload it. build_release now does the first three, as PodcastDirectories' build adds the shows
listed in data\addShows.inix. A guide to gather is a section of data\addGuides.inix:

    [Word]
    harvester=getWordHelp
    asked=2026-11-14

The section is the guide's name (Word.md); harvester names the block in the kit's makeHarvester.py, by its script
name; asked is the day the gathering was asked for. To gather a guide again, give it a later day.

WHAT A RUN DOES, for each section in order:

1. Skips it when its harvest, data\harvests\<Folder>, holds request.txt saying it finished for that day. <Folder> is
   the harvester's name less "get" (getWordHelp gathers into WordHelp).
2. Resumes it when request.txt names that day but not a finish: an earlier cycle was stopped, and the pages it saved
   stay, since a harvester never fetches a page twice.
3. Otherwise starts it fresh. Pages an older gathering left under that name are moved, whole, to
   data\harvests\<Folder>-before-<day>, and logged, so nothing gathered is lost and nothing stale is kept.
4. Writes the harvesters it needs into the collection's scripts folder with the kit's makeHarvester, which tests each
   one it writes, and runs each. A harvester writes its archive, the file to upload, to results\<Folder>.zip, with its
   log inside.

A harvest that ends with an error, or saves no page, is reported and the next one runs: its archive still carries its
log, which says why, and request.txt records its exit code and page count. It counts as gathered; a later asked= day
gathers it again. Only a missing or failing makeHarvester stops the build, since then no harvester can be trusted. Control+C stops
the run at once; the next build resumes where it stopped.

THE ARCHIVE TO UPLOAD IS TRIMMED (version 2, 14 November 2026). Google's help pages are 99 parts in 100 script and
style: Calendar's 296 pages came to 476 MB, and the Docs editors' to over 500 MB, too large to upload. So once a
harvest finishes, its archive in results is written again from data\harvests with each web page's script, style,
drawings and comments taken out (a script holding JSON data stays): Calendar's became 8 MB, the same guide built from
either. The pages in data\harvests are never changed, so the guide built on this computer reads them whole. Every
finished harvest whose archive is not yet trimmed is trimmed on the next build, so archives gathered before this
version shrink too; request.txt records trimmed= when it is done.

TRIMMING ON DEMAND (version 3, 15 November 2026). The Google Docs editors' archive came to over 500 MB, too large to
upload, because the build that trims had not yet run on it. --trim trims an archive at once, whatever request.txt
says: each named folder of data\harvests (GoogleDocsEditorsHelp, or GoogleDocsEditors, or getGoogleDocsEditorsHelp),
or every folder there when none is named. It writes results\<Folder>.zip and says how large it now is. Nothing is
gathered and the pages in data\harvests are not changed.

A READER CHANGED AFTER ITS HARVEST WAS DELETED (version 13, 16 December 2026). buildGuide rebuilds a guide once when its
reader changes after the guide was built (its dReaderChanged), but only from a harvest; when the harvest had already
been deleted as clean and finished, buildGuide could only print that the guide needed asking for again, a step Jamal
would have to take by hand (Dolphin GuideConnect waited from 6 to 16 December). Now such a guide is gathered again in
the same cycle, logged, though its asked= day is unchanged; buildGuide then rebuilds it from the fresh harvest.

MORE THAN ONE QUEUE FILE (version 4, 17 November 2026). A guide asked for in a chat arrived as a whole new
addGuides.inix, which would have replaced the sections already in the collection's copy, the record of every guide
gathered. Now data\addGuides-<anything>.inix files are read too, after addGuides.inix and in name order, so a delivery
adds its own file (addGuides-2026-11-17.inix) and never touches the one you have. When two files name the same guide,
the later asked= day wins, so asking again in a new file gathers again.

THE RECORD OUTLIVES THE PAGES (version 6, 23 November 2026). Jamal asked that the harvests in data\harvests be
deleted once their guides are built, since they take much room. But request.txt inside each harvest was the only
record that a guide had been gathered for its day, so deleting a harvest would have made the next build gather it all
over again. Every finished gathering is now also written to data\harvested.inix, one section per harvest folder with
the same keys as its request.txt, and a run reads that record when the folder is gone. The first run of this version
copies every request.txt it finds into the record, so the build's buildGuide may then delete a harvest whose guides are
all built and clean.

A GUIDE FROM llms.txt (version 7, 29 November 2026). Hugging Face publishes its Hub documentation as Markdown with
an llms.txt index, which the kit's getLlmsGuide reads, gathering and building in one run; no harvester is written. Such
a guide is asked for the same way, with the product's key from getLlmsGuide's list:

    [HuggingFace]
    harvester=getLlmsGuide
    product=huggingface
    asked=2026-11-29

The section's name is the guide's name and its harvest folder is <name>Help, as getLlmsGuide names them. A run gives
the guide, its .htm and the trimmed archive in results, like any other, so the build that follows pushes the guide.

THE LOG is logs\<Collection>-harvestQueue-yyyyMMdd-HHmmss.log, UTF-8 with a byte order mark and Windows line endings:
the environment, each section and what was decided for it and why, every command with its exit code and time.
"""

import datetime, io, os, platform, re, shutil, subprocess, sys, time, zipfile

sQueueName = "addGuides.inix"
dState = {"fLog": None}


def log(sText):
    """One stamped line in this run's log."""
    if dState["fLog"] is None: return False
    dState["fLog"].write(datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3] + " " + sText + "\n")
    dState["fLog"].flush()
    return True


def say(sText):
    """One short line for the console, and the same in the log."""
    print(sText, flush=True)
    return log("SAY " + sText)


def readQueue(sPath):
    """The sections of addGuides.inix, in order: a list of (guide, {key: value})."""
    sText = io.open(sPath, "rb").read().decode("utf-8-sig", "replace")
    lSections, dCurrent = [], None
    for sLine in sText.splitlines():
        sTrim = sLine.strip()
        if not sTrim or sTrim.startswith((";", "#")): continue
        oSection = re.match(r"^\[([^\]]+)\]$", sTrim)
        if oSection:
            dCurrent = {}
            lSections.append((oSection.group(1).strip(), dCurrent))
            continue
        if dCurrent is None or "=" not in sTrim: continue
        sKey, sValue = sTrim.split("=", 1)
        dCurrent[sKey.strip().lower()] = sValue.strip()
    return lSections


def readQueues(sData):
    """Every queue file in data: addGuides.inix first, then addGuides-*.inix in name order. One section per guide;
    where a guide is named twice, the later asked= day wins, and on the same day the later file. A list of (guide, {key: value}), and the files read."""
    lsFiles = [os.path.join(sData, sQueueName)] if os.path.isfile(os.path.join(sData, sQueueName)) else []
    if os.path.isdir(sData):
        lsFiles += [os.path.join(sData, s) for s in sorted(os.listdir(sData), key=str.lower)
                    if re.match(r"(?i)^addGuides-.+\.inix$", s)]
    lSections, dIndex = [], {}
    for sPath in lsFiles:
        for sGuide, dValues in readQueue(sPath):
            sKey = sGuide.lower()
            if sKey not in dIndex:
                dIndex[sKey] = len(lSections)
                lSections.append((sGuide, dValues))
            # THE DAY DECIDES, THEN THE LATER FILE (18 November 2026). The whole asked= text was compared, so
            # "2026-11-17 fourth try" lost to "2026-11-17 third try", since f comes before t, and Wyzant's fourth
            # try was skipped as gathered. Now only the day is compared; on the same day the later file wins.
            elif dValues.get("asked", "")[:10] >= lSections[dIndex[sKey]][1].get("asked", "")[:10]:
                lSections[dIndex[sKey]] = (sGuide, dValues)
    return lSections, lsFiles


def readRequest(sHarvest):
    """What request.txt in a harvest folder says: {"asked": day, "finished": time} or {} when there is none."""
    sPath = os.path.join(sHarvest, "request.txt")
    if not os.path.isfile(sPath): return {}
    dRequest = {}
    for sLine in io.open(sPath, "rb").read().decode("utf-8-sig", "replace").splitlines():
        if "=" in sLine:
            sKey, sValue = sLine.split("=", 1)
            dRequest[sKey.strip().lower()] = sValue.strip()
    return dRequest


def writeRequest(sHarvest, dRequest):
    """Writes request.txt, UTF-8 with a byte order mark and Windows line endings."""
    os.makedirs(sHarvest, exist_ok=True)
    sText = "".join("%s=%s\r\n" % (sKey, dRequest[sKey]) for sKey in sorted(dRequest))
    io.open(os.path.join(sHarvest, "request.txt"), "wb").write(b"\xef\xbb\xbf" + sText.encode("utf-8"))
    return True


sRecordName = "harvested.inix"


def readRecords(sData):
    """data\\harvested.inix: {folder: {key: value}}, the record of every finished gathering (version 6)."""
    dRecords, sCurrent = {}, None
    sPath = os.path.join(sData, sRecordName)
    if not os.path.isfile(sPath): return dRecords
    for sLine in io.open(sPath, "rb").read().decode("utf-8-sig", "replace").splitlines():
        sLine = sLine.strip()
        if not sLine or sLine.startswith(";"): continue
        oSection = re.match(r"^\[(.+)\]$", sLine)
        if oSection:
            sCurrent = oSection.group(1).strip()
            dRecords.setdefault(sCurrent, {})
        elif sCurrent and "=" in sLine:
            sKey, sValue = sLine.split("=", 1)
            dRecords[sCurrent][sKey.strip().lower()] = sValue.strip()
    return dRecords


def writeRecord(sData, sFolder, dRequest):
    """Records one harvest folder's request in data\\harvested.inix, keeping the others, in folder order: UTF-8 with a
    byte order mark and Windows line endings."""
    dRecords = readRecords(sData)
    dRecords[sFolder] = dict(dRequest)
    lsLines = ["; The record of every finished gathering, kept by the kit's harvestQueue (version 6). A harvest in",
               "; data\\harvests may be deleted once its guides are built; this record says it was gathered."]
    for sName in sorted(dRecords, key=str.lower):
        lsLines.append("")
        lsLines.append("[%s]" % sName)
        for sKey in sorted(dRecords[sName]): lsLines.append("%s=%s" % (sKey, dRecords[sName][sKey]))
    os.makedirs(sData, exist_ok=True)
    io.open(os.path.join(sData, sRecordName), "wb").write(b"\xef\xbb\xbf" + ("\r\n".join(lsLines) + "\r\n").encode("utf-8"))
    return True


def requestOrRecord(sData, sHarvest, sFolder):
    """request.txt in the harvest when it is there; otherwise what data\\harvested.inix recorded for the folder."""
    if os.path.isdir(sHarvest): return readRequest(sHarvest)
    return dict(readRecords(sData).get(sFolder, {}))


def recordAll(sRoot):
    """Copies every finished request.txt in data\\harvests into data\\harvested.inix where the record lacks it or differs,
    so any harvest can be deleted safely. Returns how many were recorded."""
    sData = os.path.join(sRoot, "data")
    sHarvests = os.path.join(sData, "harvests")
    if not os.path.isdir(sHarvests): return 0
    dRecords = readRecords(sData)
    iRecorded = 0
    for sFolder in sorted(os.listdir(sHarvests), key=str.lower):
        if "-before-" in sFolder or not os.path.isdir(os.path.join(sHarvests, sFolder)): continue
        dRequest = readRequest(os.path.join(sHarvests, sFolder))
        if dRequest.get("finished") and dRecords.get(sFolder) != dRequest:
            writeRecord(sData, sFolder, dRequest)
            iRecorded += 1
    return iRecorded


def pageCount(sHarvest):
    """How many pages a harvest's manifest names: its lines less the heading line; 0 when it has none."""
    sPath = os.path.join(sHarvest, "manifest.txt")
    if not os.path.isfile(sPath): return 0
    lLines = [s for s in io.open(sPath, "rb").read().decode("utf-8-sig", "replace").splitlines() if s.strip()]
    return max(len(lLines) - 1, 0)


def trimPage(binPage):
    """A web page without its script, style, drawings and comments. A script that holds JSON data (JSON-LD, or a
    page's data island) stays, since a reader may read it; nothing a reader reads is in the rest."""
    sText = binPage.decode("utf-8", "replace")
    sText = re.sub(r"(?is)<script(?![^>]*application/(ld\+)?json)[^>]*>.*?</script>", "", sText)
    sText = re.sub(r"(?is)<(style|svg|noscript)[^>]*>.*?</\1>", "", sText)
    sText = re.sub(r"(?s)<!--.*?-->", "", sText)
    return sText.encode("utf-8")


def writeTrimmedArchive(sRoot, sFolder, sHarvester):
    r"""Writes results\<Folder>.zip again from data\harvests\<Folder>, its web pages trimmed and everything else as
    it is, with the harvester's logs from logs. Returns (pages trimmed, bytes before, bytes after)."""
    sHarvest = os.path.join(sRoot, "data", "harvests", sFolder)
    sResults = os.path.join(sRoot, "results")
    os.makedirs(sResults, exist_ok=True)
    sArchive = os.path.join(sResults, sFolder + ".zip")
    sTemporary = sArchive + ".part"
    iPages = iBefore = iAfter = 0
    # NEVER SILENT (version 8): the file count first, the console every hundred files, the log every fifty, and a line
    # before and after the archive is closed, so a stall names its step.
    lAll = []
    for sDir, lDirs, lFiles in os.walk(sHarvest):
        lDirs.sort()
        for sName in sorted(lFiles): lAll.append((sDir, sName))
    say("%s: writing the trimmed archive of %d files..." % (sFolder, len(lAll)))
    iDone = 0
    with zipfile.ZipFile(sTemporary, "w", zipfile.ZIP_DEFLATED) as oZip:
        for sDir, sName in lAll:
            iDone += 1
            if iDone % 50 == 0: log("trim %s: %d of %d, last %s" % (sFolder, iDone, len(lAll), sName))
            if iDone % 100 == 0: print("  %d of %d files trimmed and packed" % (iDone, len(lAll)), flush=True)
            sPath = os.path.join(sDir, sName)
            sInside = os.path.join(sFolder, os.path.relpath(sPath, sHarvest)).replace("\\", "/")
            binData = io.open(sPath, "rb").read()
            iBefore += len(binData)
            if sName.lower().endswith((".html", ".htm")):
                binData = trimPage(binData)
                iPages += 1
            iAfter += len(binData)
            oZip.writestr(sInside, binData)
        sLogs = os.path.join(sRoot, "logs")
        if os.path.isdir(sLogs):
            for sName in sorted(os.listdir(sLogs)):
                if ("-%s-" % sHarvester).lower() in sName.lower(): oZip.write(os.path.join(sLogs, sName), sName)
        log("trim %s: all %d packed; closing the archive" % (sFolder, iDone))
    log("trim %s: closed" % sFolder)
    os.replace(sTemporary, sArchive)
    return iPages, iBefore, iAfter


def trimFinished(sRoot, lSections):
    """Trims the archive of every finished harvest not yet trimmed, gathered this run or before."""
    for sGuide, dKeys in lSections:
        sHarvester = os.path.splitext(dKeys.get("harvester", ""))[0]
        if not sHarvester: continue
        sFolder = sHarvester[3:] if sHarvester.lower().startswith("get") else sHarvester
        if isLlms(sHarvester): sFolder = sGuide + "Help"
        sHarvest = os.path.join(sRoot, "data", "harvests", sFolder)
        if not os.path.isdir(sHarvest): continue   # deleted once its guides were built (version 6): nothing to trim
        dRequest = readRequest(sHarvest)
        if not dRequest.get("finished") or dRequest.get("trimmed"): continue
        iPages, iBefore, iAfter = writeTrimmedArchive(sRoot, sFolder, sHarvester)
        dRequest["trimmed"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writeRequest(sHarvest, dRequest)
        writeRecord(os.path.join(sRoot, "data"), sFolder, dRequest)
        log("%s: archive trimmed: %d pages, %d bytes to %d" % (sGuide, iPages, iBefore, iAfter))
        say("%s: results\\%s.zip trimmed for upload, %.1f MB of pages to %.1f MB." % (sGuide, sFolder, iBefore / 1e6, iAfter / 1e6))
    return True


def moveAside(sHarvest, sAsked):
    """Moves an older gathering's folder out of the way, whole, and returns where it went."""
    sBase = "%s-before-%s" % (sHarvest, re.sub(r"[^0-9A-Za-z]+", "", sAsked))
    sTo, iNext = sBase, 2
    while os.path.exists(sTo):
        sTo = "%s-%d" % (sBase, iNext)
        iNext += 1
    shutil.move(sHarvest, sTo)
    return sTo


def findKit(sRoot):
    """The kit, as every kit script finds it: the HomerDev variable projectCycle sets, else the folder three above
    this script (the kit's .claude\\skills\\app-help-guide\\scripts)."""
    sHere = os.path.dirname(os.path.abspath(__file__))
    sFromHere = os.path.abspath(os.path.join(sHere, "..", "..", "..", ".."))
    for sKit in (os.environ.get("HomerDev", ""), sFromHere):
        if sKit and os.path.isfile(os.path.join(sKit, ".claude", "skills", "app-help-guide", "scripts", "makeHarvester.py")): return sKit
    return ""


def runCommand(lCommand, sRoot):
    """Runs one command in the collection, its output to the console, and logs it with its exit code and time."""
    log("RUN " + " ".join('"%s"' % s if " " in s else s for s in lCommand))
    nStart = time.time()
    try:
        # HOMER_HARVEST_QUEUE (version 8, 1 December 2026): tells a harvester that this script writes the archive to
        # upload, trimmed, so the harvester need not pack its own first. Echo Show's harvester spent fourteen silent
        # minutes packing 258 MB of untrimmed pages that would have been rewritten trimmed a moment later.
        oRun = subprocess.run(lCommand, cwd=sRoot, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", HOMER_HARVEST_QUEUE="1"))
        iCode = oRun.returncode
    except OSError as oError:
        log("COULD NOT RUN: %s" % oError)
        iCode = 1
    log("EXIT %d after %d seconds" % (iCode, int(time.time() - nStart)))
    return iCode


def plan(sRoot, lSections):
    """Decides, for each section, whether to skip, resume or start it. Returns the list to gather: (guide,
    harvester, folder, day). Moves an older gathering aside when one is in the way."""
    sHarvests = os.path.join(sRoot, "data", "harvests")
    lToGather = []
    lResumed = []   # unfinished gatherings, which go after the new ones (version 10)
    for sGuide, dKeys in lSections:
        sHarvester = os.path.splitext(dKeys.get("harvester", ""))[0]
        sAsked = dKeys.get("asked", "")
        # A SECOND TRY ON THE SAME DAY (17 November 2026): asked= may carry words after the day, "2026-11-17 second
        # try", so a harvester corrected the day it ran gathers again rather than being skipped as done.
        if not sHarvester or not re.match(r"^\d{4}-\d{2}-\d{2}( .+)?$", sAsked):
            say("%s: skipped, since addGuides.inix needs harvester= and asked=yyyy-mm-dd (words may follow the day) for it." % sGuide)
            continue
        sFolder = sHarvester[3:] if sHarvester.lower().startswith("get") else sHarvester
        # A GUIDE FROM llms.txt (version 7) gathers into <guide>Help, as getLlmsGuide names it, and needs its product.
        if isLlms(sHarvester):
            if not dKeys.get("product"):
                say("%s: skipped, since harvester=getLlmsGuide needs product= naming the product in getLlmsGuide's list." % sGuide)
                continue
            sFolder = sGuide + "Help"
        sHarvest = os.path.join(sHarvests, sFolder)
        # A HARVEST DELETED AFTER ITS GUIDE WAS BUILT (version 6) is still known to be gathered, from data\harvested.inix.
        dRequest = requestOrRecord(os.path.join(sRoot, "data"), sHarvest, sFolder)
        if dRequest.get("asked") == sAsked and dRequest.get("finished"):
            sStale = staleGuide(sRoot, sFolder) if not os.path.isdir(sHarvest) else ""
            if sStale:
                log("%s: gathered for %s, but its reader changed after %s was built and its harvest was deleted; gathering again" % (sGuide, sAsked, sStale))
                say("%s: its reader changed after its harvest was deleted, so it is gathered again." % sGuide)
                lToGather.append((sGuide, sHarvester, sFolder, sAsked, dKeys.get("product", "")))
                continue
            log("%s: gathered for %s, finished %s; skipped" % (sGuide, sAsked, dRequest["finished"]))
            continue
        if dRequest.get("asked") == sAsked:
            log("%s: an earlier cycle started it for %s and did not finish; resuming over its saved pages, after the new ones" % (sGuide, sAsked))
            lResumed.append((sGuide, sHarvester, sFolder, sAsked, dKeys.get("product", "")))
            continue
        elif os.path.isdir(sHarvest) and os.listdir(sHarvest):
            sTo = moveAside(sHarvest, sAsked)
            log("%s: an older gathering (%s) was in %s; moved to %s, so this one starts fresh" % (
                sGuide, dRequest.get("asked", "no request.txt"), sHarvest, sTo))
            say("%s: an older gathering was moved to %s." % (sGuide, os.path.relpath(sTo, sRoot)))
        else:
            log("%s: new; gathering for %s" % (sGuide, sAsked))
        lToGather.append((sGuide, sHarvester, sFolder, sAsked, dKeys.get("product", "")))
    return lToGather + lResumed


def staleGuide(sRoot, sFolder):
    """The guide file built from harvest folder sFolder when its reader changed after it was built (buildGuide's
    dReaderChanged), else "". buildGuide's plan names each guide's folder and file; it is read from buildGuide.py's
    text, so nothing of buildGuide runs here. Any trouble reading it gives "", and the guide is skipped as before."""
    try:
        sText = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "buildGuide.py"), encoding="utf-8-sig").read()
        lFiles = re.findall(r'\(\s*"[^"\n]+",\s*"%s",\s*\w+,\s*"([^"\n]+\.md)"' % re.escape(sFolder), sText)
        oChanged = re.search(r"(?s)\ndReaderChanged = \{(.*?)\n\}", sText)
        if not lFiles or not oChanged: return ""
        for sFile in lFiles:
            oWhen = re.search(r'"%s":\s*"(\d{4}-\d{2}-\d{2} \d{2}:\d{2})"' % re.escape(sFile), oChanged.group(1))
            sGuide = os.path.join(sRoot, sFile)
            if oWhen and os.path.isfile(sGuide) and os.path.getmtime(sGuide) < time.mktime(time.strptime(oWhen.group(1), "%Y-%m-%d %H:%M")):
                return sFile
    except Exception as oError:
        log("staleGuide %s: could not read buildGuide's plan: %s" % (sFolder, oError))
    return ""


def isLlms(sHarvester):
    """True for a section gathered by the kit's getLlmsGuide rather than by a written harvester (version 7)."""
    return sHarvester.lower() == "getllmsguide"


def trimNamed(sRoot, lNames):
    """--trim: writes the trimmed archive of each named harvest, or of every harvest when none is named. A name may be
    the folder (GoogleDocsEditorsHelp), the guide (GoogleDocsEditors) or the harvester (getGoogleDocsEditorsHelp).
    Returns 0 when every named harvest was found and trimmed, 1 otherwise."""
    sHarvests = os.path.join(sRoot, "data", "harvests")
    if not os.path.isdir(sHarvests):
        say("There is no data\\harvests folder in %s, so nothing was trimmed." % sRoot)
        return 1
    lFolders = sorted(s for s in os.listdir(sHarvests) if os.path.isdir(os.path.join(sHarvests, s)) and "-before-" not in s)
    if lNames:
        lChosen, iMissing = [], 0
        for sName in lNames:
            sStem = os.path.splitext(os.path.basename(sName.rstrip("\\/")))[0]
            if sStem.lower().startswith("get"): sStem = sStem[3:]
            lMatch = [s for s in lFolders if s.lower() in (sStem.lower(), sStem.lower() + "help")]
            if lMatch: lChosen.append(lMatch[0])
            else:
                say("%s: no harvest by that name in data\\harvests." % sName)
                iMissing += 1
    else:
        lChosen, iMissing = lFolders, 0
    for iNumber, sFolder in enumerate(lChosen, 1):
        say("%d of %d: trimming %s." % (iNumber, len(lChosen), sFolder))
        iPages, iBefore, iAfter = writeTrimmedArchive(sRoot, sFolder, "get" + sFolder)
        sArchive = os.path.join(sRoot, "results", sFolder + ".zip")
        iZip = os.path.getsize(sArchive)
        sHarvest = os.path.join(sHarvests, sFolder)
        dRequest = readRequest(sHarvest)
        if dRequest:
            dRequest["trimmed"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            writeRequest(sHarvest, dRequest)
        log("%s: %d pages, %d bytes to %d; archive %d bytes" % (sFolder, iPages, iBefore, iAfter, iZip))
        say("  results\\%s.zip is %.1f MB (the pages were %.0f MB, now %.0f MB)." % (sFolder, iZip / 1e6, iBefore / 1e6, iAfter / 1e6))
    if not lChosen: say("Nothing to trim.")
    return 1 if iMissing else 0


def main():
    lArgs = sys.argv[1:]
    bTrim = any(s.lower() in ("--trim", "/trim", "-trim") for s in lArgs)
    lArgs = [s for s in lArgs if s.lower() not in ("--trim", "/trim", "-trim")]
    sRoot = os.path.abspath(lArgs[0] if lArgs else os.getcwd())
    lTrimNames = lArgs[1:]
    sCollection = os.path.basename(sRoot.rstrip("\\/")) or "Guides"
    sLogs = os.path.join(sRoot, "logs")
    os.makedirs(sLogs, exist_ok=True)
    sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    sLogPath = os.path.join(sLogs, "%s-harvestQueue-%s.log" % (sCollection, sStamp))
    iSame = 2
    while os.path.exists(sLogPath):
        sLogPath = os.path.join(sLogs, "%s-harvestQueue-%s-%d.log" % (sCollection, sStamp, iSame))
        iSame += 1
    dState["fLog"] = io.open(sLogPath, "w", encoding="utf-8-sig", newline="\r\n")
    iResult = 0
    try:
        log("harvestQueue.py version 13; script %s" % os.path.abspath(__file__))
        log("Python %s at %s on %s" % (platform.python_version(), sys.executable, platform.platform()))
        log("working directory %s; command line %s" % (os.getcwd(), " ".join(sys.argv)))
        if bTrim:
            log("settings: collection %s; trim %s" % (sRoot, ", ".join(lTrimNames) or "every harvest"))
            iResult = trimNamed(sRoot, lTrimNames)
            return iResult
        iRecorded = recordAll(sRoot)
        log("record: %d finished gathering%s copied into data\\%s" % (iRecorded, "" if iRecorded == 1 else "s", sRecordName))
        lSections, lsQueues = readQueues(os.path.join(sRoot, "data"))
        log("settings: collection %s; queue files %s" % (sRoot, "; ".join(lsQueues) or "none"))
        if not lsQueues:
            log("no queue file, so nothing to gather")
            return 0
        log("queue: %d section%s: %s" % (len(lSections), "" if len(lSections) == 1 else "s", ", ".join(s for s, d in lSections)))
        lToGather = plan(sRoot, lSections)
        if not lToGather:
            say("Help guides to gather: none; every guide in data\\%s is gathered." % sQueueName)
            trimFinished(sRoot, lSections)
            return 0
        say("Help guides to gather: %d -- %s." % (len(lToGather), ", ".join(t[0] for t in lToGather)))
        sKit = findKit(sRoot)
        if not sKit:
            say("The kit's makeHarvester.py was not found, so nothing was gathered.")
            iResult = 1
            return iResult
        sScripts = os.path.join(sRoot, "scripts")
        os.makedirs(sScripts, exist_ok=True)
        sMaker = os.path.join(sKit, ".claude", "skills", "app-help-guide", "scripts", "makeHarvester.py")
        log("kit %s; makeHarvester %s" % (sKit, sMaker))
        lsMade = [t[1] for t in lToGather if not isLlms(t[1])]
        iMade = runCommand([sys.executable, sMaker, sScripts] + lsMade, sRoot) if lsMade else 0
        if iMade != 0:
            say("makeHarvester failed its own test, so nothing was gathered; its lines above say which harvester.")
            iResult = 1
            return iResult
        lResults = []
        for iNumber, (sGuide, sHarvester, sFolder, sAsked, sProduct) in enumerate(lToGather, 1):
            if isLlms(sHarvester): sScript = os.path.join(os.path.dirname(sMaker), "getLlmsGuide.py")
            else: sScript = os.path.join(sScripts, sHarvester + ".py")
            if not os.path.isfile(sScript):
                say("%d of %d, %s: makeHarvester has no block named %s, so it was not gathered." % (iNumber, len(lToGather), sGuide, sHarvester))
                lResults.append((sGuide, "no harvester"))
                continue
            sHarvest = os.path.join(sRoot, "data", "harvests", sFolder)
            dRequest = readRequest(sHarvest)
            sExitBefore = dRequest.get("exit", "")
            iPagesBefore = pageCount(sHarvest)
            dRequest["asked"] = sAsked
            dRequest["started"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            dRequest.pop("finished", None)
            dRequest.pop("trimmed", None)
            dRequest.pop("partial", None)
            writeRequest(sHarvest, dRequest)
            say("%d of %d: gathering %s help." % (iNumber, len(lToGather), sGuide))
            iCode = runCommand([sys.executable, sScript] + ([sProduct] if isLlms(sHarvester) else []), sRoot)
            dRequest["exit"] = str(iCode)
            iPages = pageCount(sHarvest)
            dRequest["pages"] = str(iPages)
            # AN ERROR WITH NOTHING SAVED IS NOT FINISHED (17 November 2026). Wyzant's second harvester stopped on its
            # first page with a fault of mine, and request.txt still said finished, so the next build would have skipped
            # it as done. Now only a run that saved pages or ended cleanly is finished; the next build tries again.
            # EXIT 75 IS UNFINISHED (version 9): the site stopped answering, so the rest of the estate waits for the next build.
            # REFUSED TWO BUILDS RUNNING (version 11): finished with what it has, so the build stops asking.
            bGaveUp = iCode == 75 and sExitBefore == "75" and iPages == iPagesBefore and iPages > 0
            if bGaveUp:
                dRequest["finished"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                dRequest["partial"] = "yes"
                log("%s: the site refused this computer on two builds running and gave no new page, so it is marked finished with the %d pages saved (partial=yes); a later asked= day tries again" % (sGuide, iPages))
                say("%s: the site still refuses this computer, so the guide is built from the %d pages already saved." % (sGuide, iPages))
            elif iCode == 75: log("%s: the site stopped answering, so it is not marked finished; the next build resumes it" % sGuide)
            elif iCode in (130, 3221225786, -1073741510): log("%s: stopped from the keyboard, so it is not marked finished; the next build resumes it" % sGuide)
            elif iCode == 0 or iPages > 0: dRequest["finished"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            else: log("%s: ended with an error and saved nothing, so it is not marked finished; the next build tries again" % sGuide)
            writeRequest(sHarvest, dRequest)
            if dRequest.get("finished"): writeRecord(os.path.join(sRoot, "data"), sFolder, dRequest)
            sNote = "; the site refuses this computer, so the guide uses the pages saved before" if bGaveUp else "" if iCode == 0 else ("; the site stopped answering, so the next build resumes it" if iCode == 75 else "; it ended with an error its log names")
            if iPages == 0: sNote += "; no page was saved, and its log says why"
            lResults.append((sGuide, "results\\%s.zip, %d page%s%s" % (sFolder, iPages, "" if iPages == 1 else "s", sNote)))
        say("Gathered %d of %d. Upload from results:" % (len([t for t in lResults if t[1].startswith("results")]), len(lToGather)))
        for sGuide, sWhere in lResults: say("  %s: %s" % (sGuide, sWhere))
        trimFinished(sRoot, lSections)
        return 0
    except KeyboardInterrupt:
        log("STOPPED from the keyboard; the next build resumes")
        say("Stopped. The next build resumes where this one stopped.")
        iResult = 130
        return iResult
    except Exception:
        import traceback
        log("CRASH " + traceback.format_exc())
        say("harvestQueue stopped with an error; its log has the details: " + sLogPath)
        iResult = 2
        return iResult
    finally:
        log("RUN ENDED exit %d" % iResult)
        dState["fLog"].close()


if __name__ == "__main__":
    sys.exit(main())
