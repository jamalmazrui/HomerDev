r"""homerReport.py -- HomerReport: one report of recent activity across every Homer project on this computer.

    homerReport             write it when any project changed since the last report, or a day has passed
    homerReport --fresh     write it now

WHY (3 December 2026). Jamal asked that HomerDev's build make HomerReport, named and time-stamped the Homer way, in the
kit's results folder as .md and .htm: a well-structured summary of activity in all Homer projects, made only as often
as is worth its time. It reads only what is on this computer -- each project's version.txt, its newest build_release,
release and evidence logs, its History, its tutorials and git -- so it needs no network and takes seconds.

WHEN. Each project's fingerprint is its version, the names of its newest build_release, release and evidence logs, and
its git commit and count of changed files. The report is written when any fingerprint differs from the last report's,
or the last report is a day old, or --fresh is given; otherwise the build says it is unchanged. The newest 20 reports
are kept and older ones removed.

WHAT IT SAYS, in this order: a summary, the projects that need attention (a last cycle that stopped, a failed check,
work not pushed or not committed), then one heading per project with its facts, then how the report was made.

THE FILES are results\HomerDev-HomerReport-yyyyMMdd-HHmmss.md and .htm (pandoc, when found), and the log
logs\HomerDev-homerReport-yyyyMMdd-HHmmss.log. Projects are found as auditTree finds them: the folders beside the kit
that data\Projects.inix names, kind.py knows by role, or that carry a Homer mark.
"""

import datetime, glob, hashlib, io, os, platform, re, shutil, subprocess, sys

sKit = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sStateFolder = os.path.join(sKit, "work", "HomerReport")
iKeep = 20
iRecentDays = 7
sLogPath = ""


def logLine(sText):
    if not sLogPath: return False
    with io.open(sLogPath, "a", encoding="utf-8") as fLog:
        fLog.write(datetime.datetime.now().strftime("%H:%M:%S") + "  " + sText + "\n")
    return True


def say(sText):
    print(sText, flush=True)
    return logLine("SAY " + sText)


def countNoun(iCount, sNoun, sPlural=""):
    return "%d %s" % (iCount, sNoun if iCount == 1 else (sPlural or sNoun + "s"))


def readText(sPath, iMax=0):
    try:
        with open(sPath, "rb") as f: binData = f.read(iMax) if iMax else f.read()
        return binData.decode("utf-8-sig", "replace").replace("\r\n", "\n")
    except OSError:
        return ""


def git(sRoot, lsArgs):
    """git's answer in the project, stripped; "" when it fails."""
    try:
        oDone = subprocess.run(["git", "-C", sRoot] + lsArgs, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        logLine("git -C %s %s -> %d" % (sRoot, " ".join(lsArgs), oDone.returncode))
        return (oDone.stdout or "").strip() if oDone.returncode == 0 else ""
    except Exception as oError:
        logLine("git -C %s %s could not run: %s" % (sRoot, " ".join(lsArgs), oError))
        return ""


def newest(sRoot, sPattern):
    """The newest file in the project's logs folder matching <Project>-<pattern>-<stamp>, by its stamp; "" when none."""
    sName = os.path.basename(sRoot)
    lsFound = [s for s in glob.glob(os.path.join(sRoot, "logs", "%s-%s-2*" % (sName, sPattern)))
               if re.search(r"-\d{8}-\d{6}(-\d+)?\.\w+$", s)]
    return max(lsFound, key=lambda s: os.path.basename(s)) if lsFound else ""


def stampOf(sPath):
    """The time in a file's name, -yyyyMMdd-HHmmss; None when it has none."""
    oMatch = re.search(r"-(\d{8})-(\d{6})", os.path.basename(sPath))
    if not oMatch: return None
    try: return datetime.datetime.strptime(oMatch.group(1) + oMatch.group(2), "%Y%m%d%H%M%S")
    except ValueError: return None


def whenText(oTime):
    return oTime.strftime("%d %B %Y at %H:%M").lstrip("0") if oTime else "unknown"


def projectFacts(sRoot):
    """What the report says of one project."""
    d = {"name": os.path.basename(sRoot), "root": sRoot}
    d["version"] = readText(os.path.join(sRoot, "version.txt"), 200).strip().splitlines()[0] if os.path.isfile(os.path.join(sRoot, "version.txt")) else ""
    # The last full cycle: build_release's own closing line. A run REFUSED because another held the project's lock did
    # nothing, so it is passed over for the cycle before it.
    d["cycleLog"], d["cycleWhen"], d["cycle"], d["cycleOk"] = "", None, "", None
    sName = os.path.basename(sRoot)
    lsCycles = sorted([s for s in glob.glob(os.path.join(sRoot, "logs", "%s-build_release-2*.log" % sName))], key=lambda s: os.path.basename(s), reverse=True)
    for sCycle in lsCycles:
        sClosing, bOk = "", None
        for sLine in reversed(readText(sCycle).splitlines()):
            oDone = re.match(r"^(Finished|Stopped|Refused)\b[^:]*?(\d{2}:\d{2}:\d{2}\.\d+)?:\s*(.*)$", sLine.strip())
            if oDone:
                sClosing, bOk = oDone.group(3).strip(), oDone.group(1)
                break
        if bOk == "Refused": continue
        d["cycleLog"], d["cycleWhen"] = sCycle, stampOf(sCycle)
        if bOk is None: d["cycle"], d["cycleOk"] = "still running, or ended without its closing line", None
        else: d["cycle"], d["cycleOk"] = sClosing, bOk == "Finished"
        break
    # The last release: an app's "<App> <version> published", or pages' "Done: ...".
    d["releaseLog"] = newest(sRoot, "release")
    d["release"] = ""
    if d["releaseLog"]:
        sText = readText(d["releaseLog"])
        oPublished = re.findall(r"=== (\S+ [\d.]+) published\. ===", sText)
        oDone = re.findall(r"(?m)^.*?SAY Done: (.*)$", sText) or re.findall(r"(?m)^Done: (.*)$", sText)
        if oPublished: d["release"] = oPublished[-1] + " published"
        elif oDone: d["release"] = oDone[-1].strip()
        elif re.search(r"has already been released|already published", sText, re.I): d["release"] = "already released; nothing new"
    d["releaseWhen"] = stampOf(d["releaseLog"]) if d["releaseLog"] else None
    # The last check: an evidence report's failures and what deserves a look.
    d["evidenceLog"] = newest(sRoot, "evidence")
    d["failed"], d["look"] = [], []
    if d["evidenceLog"] and d["evidenceLog"].endswith(".md"):
        sText = readText(d["evidenceLog"])
        for sHead, sKey in (("## What failed", "failed"), ("## What deserves a look", "look")):
            iAt = sText.find(sHead)
            if iAt < 0: continue
            sPart = sText[iAt + len(sHead):]
            sPart = sPart[:sPart.find("\n## ")] if "\n## " in sPart else sPart
            d[sKey] = [re.sub(r"\*\*", "", s[2:]).strip() for s in sPart.splitlines() if s.startswith("- ") and s[2:].strip().lower() != "nothing"]
    # The newest History heading.
    d["history"] = ""
    for sDoc in ("help/History.md", "History.md"):
        oHead = re.search(r"(?m)^## (.+)$", readText(os.path.join(sRoot, sDoc), 20000))
        if oHead:
            d["history"] = oHead.group(1).strip()
            break
    d["tutorials"] = len(glob.glob(os.path.join(sRoot, "help", "Tutorial_*.inix")))
    # Logs of the last week: how busy the project has been.
    oSince = datetime.datetime.now() - datetime.timedelta(days=iRecentDays)
    lsRecent = [s for s in glob.glob(os.path.join(sRoot, "logs", "*-2*.*")) if (stampOf(s) or datetime.datetime.min) >= oSince]
    d["recentLogs"] = len(lsRecent)
    d["recentCycles"] = len([s for s in lsRecent if "-build_release-" in os.path.basename(s)])
    # Git: the branch, the last commit, and work not yet pushed or committed.
    d["git"] = os.path.isdir(os.path.join(sRoot, ".git"))
    d["branch"] = git(sRoot, ["rev-parse", "--abbrev-ref", "HEAD"]) if d["git"] else ""
    d["commit"] = git(sRoot, ["log", "-1", "--format=%h|%cd|%s", "--date=format:%Y-%m-%d %H:%M"]) if d["git"] else ""
    sAhead = git(sRoot, ["rev-list", "--count", "@{u}..HEAD"]) if d["git"] else ""
    d["unpushed"] = int(sAhead) if sAhead.isdigit() else 0
    sStatus = git(sRoot, ["status", "--porcelain"]) if d["git"] else ""
    d["uncommitted"] = len([s for s in sStatus.splitlines() if s.strip()])
    return d


def fingerprintOf(d):
    sKey = "|".join([d["name"], d["version"], os.path.basename(d["cycleLog"]), os.path.basename(d["releaseLog"]),
                     os.path.basename(d["evidenceLog"]), d["commit"].split("|")[0] if d["commit"] else "", str(d["uncommitted"])])
    return hashlib.sha256(sKey.encode("utf-8")).hexdigest()[:16]


def attention(d):
    """Why a project needs a look: [] when it does not."""
    ls = []
    if d["cycleOk"] is False: ls.append("its last cycle did not finish: " + d["cycle"])
    for s in d["failed"]: ls.append("its last check failed: " + s)
    if d["unpushed"]: ls.append(countNoun(d["unpushed"], "commit") + " not pushed")
    if d["uncommitted"]: ls.append(countNoun(d["uncommitted"], "changed file") + " not committed")
    return ls


def reportText(lFacts, oNow):
    lsOut = ["---", 'title: "HomerReport"', 'subtitle: "Activity in every Homer project, %s"' % whenText(oNow),
             'author: "The HomerDev kit, scripts\\homerReport"', "lang: en", "---", "", "# HomerReport", ""]
    lNeed = [(d, attention(d)) for d in lFacts if attention(d)]
    lBuilt = [d for d in lFacts if d["recentCycles"]]
    oNewest = max([d for d in lFacts if d["releaseWhen"]], key=lambda d: d["releaseWhen"], default=None)
    lsOut += ["## Table of Contents {#table-of-contents}", "", "- [Summary](#summary)", "- [Needs Attention](#needs-attention)",
              "- [Projects](#projects)"]
    lsOut += ["    - [%s](#p-%s)" % (d["name"], d["name"].lower()) for d in lFacts]
    lsOut += ["- [How This Report Was Made](#how-made)", "", "## Summary {#summary}", ""]
    lsOut.append("- %s found on this computer; %s had a build and release cycle in the last %d days." % (
        countNoun(len(lFacts), "project"), len(lBuilt), iRecentDays))
    lsOut.append("- Last cycles: %d finished, %d stopped, %d still running or unclear." % (
        len([d for d in lFacts if d["cycleOk"]]), len([d for d in lFacts if d["cycleOk"] is False]),
        len([d for d in lFacts if d["cycleLog"] and d["cycleOk"] is None])))
    if oNewest: lsOut.append("- The newest release: %s, on %s." % (oNewest["release"] or oNewest["name"], whenText(oNewest["releaseWhen"])))
    lsOut.append("- %s." % (countNoun(len(lNeed), "project") + (" needs" if len(lNeed) == 1 else " need") + " attention"))
    lsOut += ["", "## Needs Attention {#needs-attention}", ""]
    if not lNeed: lsOut.append("Nothing: every project's last cycle finished, its check passed, and its work is pushed.")
    for d, ls in lNeed:
        lsOut.append("- **[%s](#p-%s)**: %s." % (d["name"], d["name"].lower(), "; ".join(ls)))
    lsOut += ["", "## Projects {#projects}", "", "In alphabetical order, case ignored."]
    for d in lFacts:
        lsOut += ["", "### %s {#p-%s}" % (d["name"], d["name"].lower()), ""]
        if d["version"]: lsOut.append("- **Version:** %s" % d["version"])
        if d["cycleLog"]:
            lsOut.append("- **Last cycle:** %s -- %s" % (whenText(d["cycleWhen"]), d["cycle"] or "no closing line"))
        else:
            lsOut.append("- **Last cycle:** none in its logs")
        if d["release"]: lsOut.append("- **Last release:** %s -- %s" % (whenText(d["releaseWhen"]), d["release"]))
        if d["evidenceLog"]:
            lsOut.append("- **Last check:** %s -- %s" % (whenText(stampOf(d["evidenceLog"])),
                         ("failed: " + "; ".join(d["failed"])) if d["failed"] else "passed"))
            if d["look"]: lsOut.append("- **Deserves a look:** " + "; ".join(d["look"]))
        if d["commit"]:
            sHash, sDate, sSubject = (d["commit"].split("|", 2) + ["", ""])[:3]
            lsOut.append("- **Last commit:** %s on %s, %s: %s" % (sHash, d["branch"] or "?", sDate, sSubject))
            lsOut.append("- **Not yet pushed:** %s; **not committed:** %s" % (countNoun(d["unpushed"], "commit"), countNoun(d["uncommitted"], "file")))
        elif not d["git"]:
            lsOut.append("- **Git:** not a repository here")
        if d["history"]: lsOut.append("- **Newest history entry:** " + d["history"])
        if d["tutorials"]: lsOut.append("- **Spoken tutorials:** %d" % d["tutorials"])
        lsOut.append("- **Activity, last %d days:** %s, %s" % (iRecentDays, countNoun(d["recentCycles"], "build and release cycle"), countNoun(d["recentLogs"], "log")))
    lsOut += ["", "## How This Report Was Made {#how-made}", "",
              "scripts\\homerReport in the HomerDev kit wrote this from what is on this computer only: each project's version.txt, "
              "the newest build_release, release and evidence files in its logs folder, its History, its tutorials, and git. "
              "Nothing was asked of GitHub. The kit's build writes a new report when any project's version, newest logs or git "
              "state has changed since the last one, or a day has passed."]
    return "\n".join(lsOut) + "\n"


def findPandoc():
    for sPath in (shutil.which("pandoc") or "", os.path.join(os.environ.get("ProgramFiles", ""), "Pandoc", "pandoc.exe"),
                  os.path.join(os.environ.get("LOCALAPPDATA", ""), "Pandoc", "pandoc.exe")):
        if sPath and os.path.isfile(sPath): return sPath
    return ""


def readState():
    dState = {}
    for sLine in readText(os.path.join(sStateFolder, "state.inix")).splitlines():
        if "=" in sLine and not sLine.startswith((";", "[")): dState[sLine.split("=", 1)[0].strip()] = sLine.split("=", 1)[1].strip()
    return dState


def writeState(dState):
    os.makedirs(sStateFolder, exist_ok=True)
    sText = "; state.inix -- written by scripts\\homerReport: when the last report was made, and from what.\n[HomerReport]\n"
    sText += "".join("%s = %s\n" % (k, dState[k]) for k in sorted(dState))
    with open(os.path.join(sStateFolder, "state.inix"), "wb") as f: f.write(b"\xef\xbb\xbf" + sText.replace("\n", "\r\n").encode("utf-8"))


def main(lsArgs):
    global sLogPath
    oNow = datetime.datetime.now()
    sStamp = oNow.strftime("%Y%m%d-%H%M%S")
    os.makedirs(os.path.join(sKit, "logs"), exist_ok=True)
    sLogPath = os.path.join(sKit, "logs", "HomerDev-homerReport-%s.log" % sStamp)
    logLine("homerReport %s; Python %s on %s; kit %s; working folder %s; command line %s" % (
        os.path.abspath(__file__), platform.python_version(), platform.platform(), sKit, os.getcwd(), " ".join(sys.argv)))
    bFresh = any(s.lower().lstrip("-/") == "fresh" for s in lsArgs)
    import auditTree, kind as oKind
    lsRoots = []
    for sRoot in [sKit] + auditTree.findProjects(sKit, oKind):
        if os.path.normcase(os.path.abspath(sRoot)) not in [os.path.normcase(os.path.abspath(s)) for s in lsRoots]: lsRoots.append(sRoot)
    logLine("projects: " + ", ".join(lsRoots))
    lFacts = []
    for sRoot in sorted(lsRoots, key=lambda s: os.path.basename(s).lower()):
        try: lFacts.append(projectFacts(sRoot))
        except Exception as oError: logLine("could not read %s: %s" % (sRoot, oError))
    sPrint = hashlib.sha256("".join(fingerprintOf(d) for d in lFacts).encode("utf-8")).hexdigest()
    dState = readState()
    try: oLast = datetime.datetime.strptime(dState.get("written", ""), "%Y-%m-%d %H:%M:%S")
    except ValueError: oLast = None
    bDue = bFresh or dState.get("fingerprint") != sPrint or oLast is None or (oNow - oLast).total_seconds() >= 86400
    logLine("fingerprint %s, last %s at %s; due %s" % (sPrint[:12], dState.get("fingerprint", "none")[:12], dState.get("written", "never"), bDue))
    if not bDue:
        say("HomerReport: no project changed since the last report, %s; not written again." % dState.get("written", ""))
        return 0
    sResults = os.path.join(sKit, "results")
    os.makedirs(sResults, exist_ok=True)
    sBase = os.path.join(sResults, "HomerDev-HomerReport-%s" % sStamp)
    sText = reportText(lFacts, oNow)
    with open(sBase + ".md", "wb") as f: f.write(b"\xef\xbb\xbf" + sText.replace("\n", "\r\n").encode("utf-8"))
    sPandoc = findPandoc()
    if sPandoc:
        oDone = subprocess.run([sPandoc, sBase + ".md", "-f", "markdown", "-t", "html5", "-s", "-o", sBase + ".htm"],
                               capture_output=True, text=True, timeout=120)
        logLine("pandoc exit %d %s" % (oDone.returncode, (oDone.stderr or "").strip()))
    else:
        logLine("pandoc not found; the .htm was not written")
    # The newest reports are kept; older ones go.
    lsOld = sorted(glob.glob(os.path.join(sResults, "HomerDev-HomerReport-2*.md")))[:-iKeep]
    for sOld in lsOld:
        for sExt in (".md", ".htm"):
            try: os.remove(sOld[:-3] + sExt)
            except OSError: pass
        logLine("removed the older report " + os.path.basename(sOld))
    writeState({"fingerprint": sPrint, "written": oNow.strftime("%Y-%m-%d %H:%M:%S"), "report": os.path.basename(sBase) + ".md"})
    iNeed = len([d for d in lFacts if attention(d)])
    say("HomerReport: %s, %s needing attention, in results\\%s.md%s." % (countNoun(len(lFacts), "project"), iNeed,
        os.path.basename(sBase), " and .htm" if os.path.isfile(sBase + ".htm") else ""))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as oError:
        import traceback
        logLine("CRASH " + traceback.format_exc())
        print("homerReport stopped: %s. The log is %s." % (oError, sLogPath))
        sys.exit(1)
