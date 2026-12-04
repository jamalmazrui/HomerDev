r"""suiteSetup.py -- HomerSuite_setup.exe: one installer for the apps of the Homer Suite, built and published by the kit.

    suiteSetup                build it when anything it is made from changed, and publish it when it was rebuilt
    suiteSetup --fresh        build and publish it whether or not anything changed
    suiteSetup --nopublish    build it, but leave GitHub alone

WHY (3 December 2026). Jamal asked for HomerSuite_setup.exe, with the same installer verbs as every Homer project, its
components being the apps of the Homer Suite, carrying no app code of its own, and always built from the latest
projects. It is the kit's rather than a repository of its own: the kit names every project in data\Projects.inix, where
suite=yes marks the suite's apps; it holds the installer logic every app includes (templates\HomerComponents.iss); and
its build already compiles an installer. scripts\HomerSuite_setup.iss downloads each app's own newest setup program at
install time, so the installer is never behind the apps, and is rebuilt only when it, the suite's list, the shared
installer code or the kit's version changes.

WHAT IT DOES:
    1. reads the suite's apps from data\Projects.inix, in alphabetical order;
    2. writes work\HomerSuite\HomerSuite_apps_define.iss, _run.iss and _code.iss: the names, the finish-page entries
       (Install, Update and Reinstall for each app, in the Homer order) and the code that words them;
    3. compiles scripts\HomerSuite_setup.iss with Inno Setup into work\HomerSuite\HomerSuite_setup.exe;
    4. publishes it on the HomerDev repository's release tagged homersuite -- created once, never the latest release,
       so F11 and the kit's own releases are untouched -- replacing the asset there, and records the address and the
       file's SHA-256 in work\HomerSuite\published.inix, which scripts\suitePage reads to link it from the Homer Suite
       page only once it is really there.

THE LOG is logs\HomerDev-suiteSetup-<stamp>.log. Exit 0 when built and published or unchanged, 1 when it failed.
"""

import datetime, hashlib, io, os, platform, re, shutil, subprocess, sys

sKit = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sWork = os.path.join(sKit, "work", "HomerSuite")
sScript = os.path.join(sKit, "scripts", "HomerSuite_setup.iss")
sSetup = os.path.join(sWork, "HomerSuite_setup.exe")
sRepo = "JamalMazrui/HomerDev"
sTag = "homersuite"
sUrl = "https://github.com/%s/releases/download/%s/HomerSuite_setup.exe" % (sRepo, sTag)
# EACH APP AS ENTER ON EVERY SCREEN (kit 1.377.0, 4 December 2026): /default takes each app's default boxes and shows
# its Results box. /SILENT keeps a progress window, which is what lets the Results box show (homerResultsShown).
# NO UAC FOR EACH APP (kit 1.378.0, 4 December 2026): the entry says runascurrentuser, so each app's setup runs as
# administrator, as the suite does, rather than as the person who started it, which made every app ask UAC again.
# Started elevated, an app's setup would start its app elevated too; so it says /nolaunch, and the suite starts the
# app itself, as the person, once its setup ends (AfterInstall: launchApp, in HomerSuite_setup.iss).
sSetupArgs = "/SILENT /SUPPRESSMSGBOXES /NORESTART /CLOSEAPPLICATIONS /default /nolaunch"
sLogPath = ""


def logLine(sText):
    if not sLogPath: return False
    with io.open(sLogPath, "a", encoding="utf-8") as fLog:
        fLog.write(datetime.datetime.now().strftime("%H:%M:%S") + "  " + sText + "\n")
    return True


def say(sText):
    print(sText, flush=True)
    return logLine("SAY " + sText)


def run(lsArgs, iTimeout=900):
    """(exit code, output) of a command; every one logged."""
    logLine("RUN " + " ".join('"%s"' % s if " " in s else s for s in lsArgs))
    try:
        oDone = subprocess.run(lsArgs, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=iTimeout)
    except Exception as oError:
        logLine("  could not run: %s" % oError)
        return 1, str(oError)
    sOut = ((oDone.stdout or "") + (oDone.stderr or "")).strip()
    for sLine in sOut.splitlines()[-40:]: logLine("  | " + sLine)
    logLine("  exit %d" % oDone.returncode)
    return oDone.returncode, sOut


def writeText(sPath, sText, bBom=True):
    """Writes CRLF text, with a byte order mark unless bBom is False; True when the file changed."""
    binData = (b"\xef\xbb\xbf" if bBom else b"") + sText.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    if os.path.isfile(sPath) and open(sPath, "rb").read() == binData: return False
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    with open(sPath, "wb") as fOut: fOut.write(binData)
    return True


def suiteApps():
    """[{name, repo, use}] for each project data\\Projects.inix marks suite=yes, by name, case ignored."""
    dSections, sSection = {}, ""
    for sLine in io.open(os.path.join(sKit, "data", "Projects.inix"), encoding="utf-8-sig"):
        sLine = sLine.strip()
        if not sLine or sLine.startswith(";"): continue
        oHead = re.match(r"^\[(.+)\]$", sLine)
        if oHead:
            sSection = oHead.group(1); dSections[sSection] = {}; continue
        if "=" in sLine and sSection: dSections[sSection][sLine.split("=", 1)[0].strip().lower()] = sLine.split("=", 1)[1].strip()
    lApps = []
    for sName in sorted(dSections, key=str.lower):
        d = dSections[sName]
        if d.get("suite", "").lower() != "yes": continue
        lApps.append({"name": sName, "repo": d.get("repo", "JamalMazrui/" + sName), "use": d.get("use", "")})
    return lApps


def joinNames(lsNames):
    return lsNames[0] if len(lsNames) == 1 else ", ".join(lsNames[:-1]) + " and " + lsNames[-1]


def pascalId(sName):
    return re.sub(r"[^A-Za-z0-9]", "", sName)


def writeIncludes(lApps):
    """The three generated include files; True when any changed."""
    lsDefine = ["; HomerSuite_apps_define.iss -- written by scripts\\suiteSetup from data\\Projects.inix; do not edit.",
                '#define SuiteAppNames "%s"' % joinNames([d["name"] for d in lApps])]
    lsRun = ["; HomerSuite_apps_run.iss -- written by scripts\\suiteSetup from data\\Projects.inix; do not edit.",
             "; Each app's own newest setup program, downloaded just before its box runs (fetchSetup), with every default",
             "; taken, run as administrator so it asks UAC no more, and the app started by the suite, as the person, after it."]
    for sGroup, sVerb, sFlags in (("1. Install, marked", "Install", ""), ("2. Update, marked", "Update", ""), ("3. Reinstall, unmarked", "Reinstall", " unchecked")):
        lsRun += ["", "; ---- %s" % sGroup]
        for d in lApps:
            sId = pascalId(d["name"])
            lsRun += ['Filename: "{tmp}\\%s_setup.exe"; Parameters: "%s"; Description: "{code:label%s}"; '
                      "BeforeInstall: fetchSetup('%s', '%s'); AfterInstall: launchApp('%s'); Check: homerFinishRuns and is%s%s; "
                      "Flags: postinstall waituntilterminated runascurrentuser%s"
                      % (d["name"], sSetupArgs, sId, d["name"], d["repo"], d["name"], sVerb, sId, sFlags)]
    lsCode = ["// HomerSuite_apps_code.iss -- written by scripts\\suiteSetup from data\\Projects.inix; do not edit.",
              "// One component per suite app in the kit's table (HomerComponents.iss): its newest release from GitHub, its",
              "// installed version from the uninstall key its own installer wrote ('app:<App>').", "var"]
    lsCode += ["  i%s: Integer;" % pascalId(d["name"]) for d in lApps]
    lsCode += ["", "procedure registerApps();", "begin"]
    lsCode += ["  i%s := homerAdd('%s', 'github:%s', '', '', '%s', 'app:%s');" % (pascalId(d["name"]), d["name"], d["repo"], d["use"].replace("'", "''"), d["name"]) for d in lApps]
    lsCode += ["end;", ""]
    for d in lApps:
        sId = pascalId(d["name"])
        lsCode += ["function label%s(sParam: String): String; begin Result := homerLabel(i%s); end;" % (sId, sId),
                   "function isInstall%s(): Boolean; begin Result := homerIs(i%s, 0); end;" % (sId, sId),
                   "function isUpdate%s(): Boolean; begin Result := homerIs(i%s, 1); end;" % (sId, sId),
                   "function isReinstall%s(): Boolean; begin Result := homerIs(i%s, 2); end;" % (sId, sId)]
    lsCode += ["", "procedure reportApps();", "begin"]
    lsCode += ["  addAction(homerOutcomeLine(i%s));" % pascalId(d["name"]) for d in lApps]
    lsCode += ["end;"]
    bChanged = writeText(os.path.join(sWork, "HomerSuite_apps_define.iss"), "\n".join(lsDefine) + "\n")
    bChanged = writeText(os.path.join(sWork, "HomerSuite_apps_run.iss"), "\n".join(lsRun) + "\n") or bChanged
    bChanged = writeText(os.path.join(sWork, "HomerSuite_apps_code.iss"), "\n".join(lsCode) + "\n") or bChanged
    return bChanged


def fingerprint():
    """A hash of everything the setup program is made from."""
    oHash = hashlib.sha256()
    for sPath in (sScript, os.path.join(sKit, "templates", "HomerComponents.iss"), os.path.join(sKit, "data", "Projects.inix"),
                  os.path.join(sKit, "version.txt"), os.path.join(sKit, "HomerDev.ico"), os.path.abspath(__file__),
                  os.path.join(sWork, "HomerSuite_apps_define.iss"), os.path.join(sWork, "HomerSuite_apps_run.iss"),
                  os.path.join(sWork, "HomerSuite_apps_code.iss")):
        oHash.update(sPath.encode("utf-8"))
        if os.path.isfile(sPath): oHash.update(open(sPath, "rb").read())
    return oHash.hexdigest()


def readState():
    dState = {}
    sPath = os.path.join(sWork, "published.inix")
    if os.path.isfile(sPath):
        for sLine in io.open(sPath, encoding="utf-8-sig"):
            if "=" in sLine and not sLine.startswith(";"): dState[sLine.split("=", 1)[0].strip()] = sLine.split("=", 1)[1].strip()
    return dState


def writeState(dState):
    lsLines = ["; published.inix -- written by scripts\\suiteSetup: what HomerSuite_setup.exe was built from, and where it is",
               "; published. scripts\\suitePage links the setup program from the Homer Suite page only when url is here.", "[HomerSuite]"]
    lsLines += ["%s = %s" % (k, dState[k]) for k in sorted(dState)]
    writeText(os.path.join(sWork, "published.inix"), "\n".join(lsLines) + "\n")


def findIscc():
    def look():
        for sBase in (os.environ.get("ProgramFiles(x86)", ""), os.environ.get("ProgramFiles", ""), os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
            sPath = os.path.join(sBase, "Inno Setup 6", "ISCC.exe") if sBase else ""
            if sPath and os.path.isfile(sPath): return sPath
        return shutil.which("iscc") or ""
    sIscc = look()
    if sIscc: return sIscc
    say("Installing Inno Setup, which builds HomerSuite_setup.exe ...")
    run(["winget", "install", "--id", "JRSoftware.InnoSetup", "--exact", "--silent", "--accept-source-agreements", "--accept-package-agreements"])
    return look()


def sha256(sPath):
    return hashlib.sha256(open(sPath, "rb").read()).hexdigest()


def publish(dState):
    """Puts the setup program on the homersuite release. True when it is there."""
    sGh = shutil.which("gh") or ""
    if not sGh:
        say("HomerSuite_setup.exe was built, but the GitHub CLI was not found, so it was not published.")
        return False
    iCode, sOut = run([sGh, "auth", "status"], 60)
    if iCode != 0:
        say("HomerSuite_setup.exe was built, but the GitHub CLI is not signed in, so it was not published; gh auth login signs in.")
        return False
    iCode, sOut = run([sGh, "release", "view", sTag, "--repo", sRepo, "--json", "tagName"], 120)
    sNotes = ("Homer Suite setup %s: installs, updates or reinstalls %s, each from its own newest release. Built by the "
              "HomerDev kit from data/Projects.inix; this release is replaced, never the kit's latest." % (dState["version"], dState["apps"]))
    if iCode != 0:
        iCode, sOut = run([sGh, "release", "create", sTag, sSetup, "--repo", sRepo, "--title", "Homer Suite setup",
                           "--notes", sNotes, "--latest=false"], 600)
    else:
        iCode, sOut = run([sGh, "release", "upload", sTag, sSetup, "--repo", sRepo, "--clobber"], 600)
        if iCode == 0: run([sGh, "release", "edit", sTag, "--repo", sRepo, "--notes", sNotes], 120)
    if iCode != 0:
        say("HomerSuite_setup.exe was built, but GitHub did not take it; the log has GitHub's answer.")
        return False
    return True


def main(lsArgs):
    global sLogPath
    sLogs = os.path.join(sKit, "logs")
    os.makedirs(sLogs, exist_ok=True)
    sLogPath = os.path.join(sLogs, "HomerDev-suiteSetup-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    logLine("suiteSetup %s; Python %s on %s; kit %s; working folder %s; command line %s" % (
        os.path.abspath(__file__), platform.python_version(), platform.platform(), sKit, os.getcwd(), " ".join(sys.argv)))
    lsSwitches = [s.lower().lstrip("-/") for s in lsArgs]
    bFresh, bPublish = "fresh" in lsSwitches, "nopublish" not in lsSwitches
    lApps = suiteApps()
    logLine("suite apps: " + ", ".join("%s (%s, %s)" % (d["name"], d["repo"], d["use"]) for d in lApps))
    if not lApps:
        say("No project in data\\Projects.inix is marked suite=yes, so HomerSuite_setup.exe was not built.")
        return 1
    writeIncludes(lApps)
    sVersion = io.open(os.path.join(sKit, "version.txt"), encoding="utf-8-sig").read().strip()
    dState = readState()
    sPrint = fingerprint()
    bBuilt = False
    if bFresh or dState.get("fingerprint") != sPrint or not os.path.isfile(sSetup):
        if os.name != "nt":
            say("HomerSuite_setup.exe is built on Windows only.")
            return 0
        sIscc = findIscc()
        if not sIscc:
            say("HomerSuite_setup.exe was not built: Inno Setup could not be installed.")
            return 1
        say("Building HomerSuite_setup.exe for %s ..." % joinNames([d["name"] for d in lApps]))
        sBuilding = os.path.join(sWork, "HomerSuite_setup.building.exe")
        if os.path.exists(sBuilding): os.remove(sBuilding)
        iCode, sOut = run([sIscc, "/Q", "/DHomerDev=" + sKit, "/DSuiteWork=" + sWork, "/O" + sWork, "/FHomerSuite_setup.building", sScript])
        if iCode != 0 or not os.path.isfile(sBuilding):
            say("HomerSuite_setup.exe did not compile; the log has Inno Setup's messages.")
            return 1
        os.replace(sBuilding, sSetup)
        dState.update({"fingerprint": sPrint, "version": sVersion, "apps": joinNames([d["name"] for d in lApps]),
                       "built": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "sha256": sha256(sSetup)})
        dState.pop("url", None)
        dState.pop("published", None)
        writeState(dState)
        bBuilt = True
        say("Built HomerSuite_setup.exe %s in work\\HomerSuite." % sVersion)
    else:
        logLine("unchanged since its last build (fingerprint %s)" % sPrint[:12])
    if bPublish and dState.get("url") != sUrl:
        if publish(dState):
            dState.update({"url": sUrl, "published": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")})
            writeState(dState)
            say("Published HomerSuite_setup.exe %s: %s" % (dState.get("version", sVersion), sUrl))
        elif bBuilt:
            return 1
    elif not bBuilt:
        say("HomerSuite_setup.exe is unchanged since its last build; not built again.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as oError:
        import traceback
        logLine("CRASH " + traceback.format_exc())
        print("suiteSetup stopped: %s. The log is %s." % (oError, sLogPath))
        sys.exit(1)
