"""connectAI.py -- tell the AI command-line tools on this computer where the Homer Development Kit is, once.

    connectAI              connect every AI tool found: Claude Code, OpenAI Codex, GitHub Copilot, Gemini CLI and
                           Antigravity, and Grok Build; and fill the shared .agents\\skills folder that many others read
    connectAI --remove     take back out everything connectAI put in
    connectAI --check      say what is connected, and change nothing
    connectAI --screen-reader   also turn on Claude Code's screen reader mode and reduced motion, in the person's own
                           settings; --remove takes back only what this put there

WHY (1.67.0). An AI tool reads the kit's AGENTS.md and skills only when it is started in the kit's own folder. A blind
vibe coder works in their own project, C:\\MyApp, where nothing points to the kit, and should not have to explain
where it is in every session. Each tool reads a personal instruction file in every project, and personal skill
folders. This script puts a short pointer to the kit in each personal instruction file, between two marker lines it
alone writes, and links each of the kit's skills into each personal skills folder -- a Windows junction, so the skill
is always the kit's current one, never a copy that drifts. Only tools whose folder exists in the user profile are
touched. A skill folder of the person's own with the same name is never replaced; the log names it.

WHERE EACH TOOL LOOKS (checked 11 October 2026, Copilot and Grok added 26 November 2026; these move, and the kit's
AGENTS.md is the fallback):
    agents    skills %USERPROFILE%\\.agents\\skills, always -- the shared personal folder of the Agent Skills standard,
              read by Codex, GitHub Copilot, Gemini CLI, Grok Build, Cursor and a growing list of others
    claude    instructions %USERPROFILE%\\.claude\\CLAUDE.md;  skills %USERPROFILE%\\.claude\\skills
    codex     instructions %USERPROFILE%\\.codex\\AGENTS.md;   skills %USERPROFILE%\\.agents\\skills, %USERPROFILE%\\.codex\\skills
    copilot   instructions %USERPROFILE%\\.copilot\\copilot-instructions.md; skills %USERPROFILE%\\.copilot\\skills
    gemini    instructions %USERPROFILE%\\.gemini\\GEMINI.md;  skills %USERPROFILE%\\.gemini\\config\\skills,
              %USERPROFILE%\\.gemini\\antigravity\\skills, %USERPROFILE%\\.agents\\skills (Antigravity and Gemini CLI)
    grok      skills %USERPROFILE%\\.grok\\skills (Grok Build reads AGENTS.md in a project; no personal file is written)

THE SHARED FOLDER ALWAYS (26 November 2026). Jamal asked that the kit's skills be found by more agents. Most agents now
read %USERPROFILE%\\.agents\\skills, so it is filled whether or not any tool's own folder exists: an agent installed
later finds the skills there with no second run.

CLAUDE CODE'S SCREEN READER MODE (1.440.0, from blind developers on the BITS Development list and Anthropic's page
"Use Claude Code with a screen reader", read 10 December 2026). Claude Code prints plain labeled lines, numbered menus
and a bell when it needs you once "axScreenReader" is true in %USERPROFILE%\\.claude\\settings.json; a project's
settings cannot turn it on, so it must be the person's own file. --screen-reader sets it, and "prefersReducedMotion",
only where the file does not set them already, and notes what it added in .claude\\HomerDev-connectAI.json, so
--remove takes out those keys and no other. It is asked for, never done unasked: the mode changes everything Claude
Code prints, which a sighted helper at the same computer may not want.

THE LOG goes to <kit>\\logs when the kit's folder can be written, else %LOCALAPPDATA%\\HomerDev\\logs (the installed
kit in Program Files is read-only to a person), as HomerDev-connectAI-<stamp>.log.
"""

import datetime, json, os, platform, shutil, stat, subprocess, sys

sBegin = "<!-- HomerDev begin: written by the Homer Development Kit's connectAI; connectAI --remove takes it out -->"
sEnd = "<!-- HomerDev end -->"
dTools = {  # tool: (profile folder, instruction file, [skills folders]) -- all relative to the user profile; a profile
    # folder of "" means always, and an instruction file of "" means none is written
    "agents": ("", "", [".agents\\skills"]),
    "claude": (".claude", ".claude\\CLAUDE.md", [".claude\\skills"]),
    "codex": (".codex", ".codex\\AGENTS.md", [".agents\\skills", ".codex\\skills"]),
    "copilot": (".copilot", ".copilot\\copilot-instructions.md", [".copilot\\skills"]),
    "gemini": (".gemini", ".gemini\\GEMINI.md", [".gemini\\config\\skills", ".gemini\\antigravity\\skills", ".agents\\skills"]),
    "grok": (".grok", "", [".grok\\skills"]),
}
dToolNames = {"agents": "the shared agents folder", "claude": "Claude Code", "codex": "Codex", "copilot": "GitHub Copilot",
              "gemini": "Gemini CLI with Antigravity", "grok": "Grok Build"}

lsLog = []
sLogPath = ""


def logLine(sText):
    lsLog.append(datetime.datetime.now().strftime("%H:%M:%S ") + sText)
    if sLogPath:
        bNew = not os.path.exists(sLogPath)
        with open(sLogPath, "ab") as f: f.write((b"\xef\xbb\xbf" if bNew else b"") + (lsLog[-1] + "\r\n").encode("utf-8"))


def say(sText):
    print(sText)
    logLine("SAY " + sText)


def inProfile(sHome, sRelative):
    """A path under the profile, from the Windows-style relative path in dTools."""
    return os.path.join(sHome, *sRelative.split("\\"))


def kitFolder():
    """The kit: the folder above this script's scripts folder."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pointerText(sKit):
    """The block each instruction file gets: where the kit is, and what to read first. Short, since it is always on."""
    return "\r\n".join([
        sBegin,
        "## The Homer Development Kit (HomerDev)",
        "",
        "The Homer Development Kit is installed at %s (the HomerDev environment variable names it too)." % sKit,
        "It builds accessible Windows programs, documents, books, databases, installers and spoken tutorials for",
        "screen reader users. When a task involves a Homer app or project, or the person mentions Homer or HomerDev:",
        "",
        "1. Read %s first: the conventions, the build cycle and where everything is." % os.path.join(sKit, "AGENTS.md"),
        "2. Use the skill that matches the task; the kit's skills are linked into this tool's skills folder, and are",
        "   also in %s." % os.path.join(sKit, ".claude", "skills"),
        "3. Use the kit's code rather than writing your own: shared classes in %s and %s, templates in %s." % (
            os.path.join(sKit, "exec", "CSharp"), os.path.join(sKit, "exec", "Python"), os.path.join(sKit, "templates")),
        "4. The cycle in a project folder is build_release: build, tidy, push and release. Read the logs it writes in",
        "   the project's logs folder before suggesting a fix.",
        sEnd, ""])


def setBlock(sPath, sBlock):
    """Puts sBlock in the file between the marker lines, replacing an earlier block; "" removes it. Returns what it did.

    THE PERSON'S OWN INSTRUCTIONS ARE KEPT BYTE FOR BYTE (14 October 2026, from an audit by another AI). The file was
    decoded with errors="replace", so bytes that were not UTF-8 came back changed; the line breaks around the block
    were trimmed; and the file was written in place, so an interruption could lose instructions that had nothing to do
    with the kit. Now:
      - a file that is not UTF-8 is left exactly as it is, and the reason is given;
      - markers that do not pair -- a begin with no end, an end before its begin, two blocks -- are reported, not
        guessed at, and the file is left alone;
      - only the block between the markers changes, with the one blank line that set it apart, in the file's own
        kind of line break, so connecting and then removing gives back the file as it was, its byte order mark
        included -- except that a last line with no line break is given one, which removing cannot tell from the
        person's own;
      - before the first change a dated copy is kept beside the file, and every write goes to a temporary file that
        is then swapped in, so the file is always either the old one or the new one.
    """
    binOld = open(sPath, "rb").read() if os.path.isfile(sPath) else b""
    bBomOld = binOld.startswith(b"\xef\xbb\xbf")
    try:
        sText = binOld[3 if bBomOld else 0:].decode("utf-8")
    except UnicodeDecodeError as oError:
        return "left alone: it is not UTF-8 text (%s), and changing it could damage what is there" % oError.reason
    # The file's own line break: CRLF unless it uses bare LF throughout. The block is written in it too.
    sBreak = "\n" if ("\n" in sText and "\r\n" not in sText) else "\r\n"
    sBlock = sBlock.replace("\r\n", "\n").replace("\n", sBreak)
    iBegins, iEnds = sText.count(sBegin), sText.count(sEnd)
    iStart, iEnd = sText.find(sBegin), sText.find(sEnd)
    if iBegins > 1 or iEnds > 1 or iBegins != iEnds or (iStart >= 0 and iEnd < iStart):
        return "left alone: its HomerDev markers do not pair (%d begin, %d end); remove the stray one by hand" % (iBegins, iEnds)
    if iStart >= 0:
        # The block runs from its begin marker to the line break after its end marker, and with it goes the one blank
        # line that was put before it, so taking it out leaves the text around it as it was.
        iStop = iEnd + len(sEnd)
        if sText.startswith(sBreak, iStop): iStop += len(sBreak)
        sBefore, sAfter = sText[:iStart], sText[iStop:]
        if sBefore.endswith(sBreak * 2): sBefore = sBefore[:-len(sBreak)]
    else:
        if not sBlock: return "nothing to remove"
        sBefore, sAfter = sText, ""
    if sBlock:
        # Set apart by one blank line, after a line break of the person's own when their text did not end in one.
        sJoin = "" if not sBefore else (sBreak if sBefore.endswith(sBreak) else sBreak * 2)
        sNew = sBefore + sJoin + sBlock + sAfter
    else:
        sNew = sBefore + sAfter
    if sNew == sText: return "already current"
    binNew = (b"\xef\xbb\xbf" if bBomOld else b"") + sNew.encode("utf-8")
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    if binOld and not [s for s in os.listdir(os.path.dirname(sPath)) if s.startswith(os.path.basename(sPath) + ".before-HomerDev-")]:
        sBackup = sPath + ".before-HomerDev-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        with open(sBackup, "wb") as oFile: oFile.write(binOld)
        logLine("kept a copy of %s as it was, as %s" % (sPath, sBackup))
    if not sNew.strip():
        os.remove(sPath)
        return "removed, and the file, which held nothing else, with it"
    sTemp = sPath + ".homerdev-writing"
    with open(sTemp, "wb") as oFile:
        oFile.write(binNew)
        oFile.flush()
        os.fsync(oFile.fileno())
    os.replace(sTemp, sPath)
    return ("updated" if iStart >= 0 else "added") if sBlock else "removed"


def linkTarget(sPath):
    """Where a junction or symbolic link points; "?" for a link whose target cannot be read; "" for an ordinary folder
    or nothing at all.
    ASKED OF WINDOWS ITSELF (13 October 2026). This followed the link to learn whether it was one, and answered "not a
    link" whenever that failed -- so on a reinstall every existing junction looked like nothing, mklink found it there,
    and 76 skills were reported as failing to link when they were linked all along. A reparse point is a link whatever
    it points to, and os.readlink reads a junction's target without following it."""
    try:
        oStat = os.lstat(sPath)
    except OSError:
        return ""
    if not (stat.S_ISLNK(oStat.st_mode) or (getattr(oStat, "st_file_attributes", 0) & 0x400)): return ""
    try:
        sTarget = os.readlink(sPath)
    except OSError:
        return "?"
    if sTarget.startswith("\\\\?\\"): sTarget = sTarget[4:]
    return sTarget


def insideKit(sPath, sKit):
    """Whether a path is the kit's folder or inside it -- by whole folder names, so C:\\HomerDevOld is not the kit.
    (12 October 2026, from an audit: a bare "starts with" let a similarly named folder count as the kit.)"""
    sPathN, sKitN = os.path.normcase(os.path.realpath(sPath)), os.path.normcase(os.path.realpath(sKit))
    return sPathN == sKitN or sPathN.startswith(sKitN.rstrip("\\/") + os.sep)


def makeLink(sLink, sTarget):
    """A Windows junction, which needs no administrator rights; a symbolic link elsewhere."""
    if os.name == "nt":
        oDone = subprocess.run(["cmd", "/c", "mklink", "/J", sLink, sTarget], capture_output=True, text=True)
        logLine("mklink /J %s %s: exit %d %s" % (sLink, sTarget, oDone.returncode, (oDone.stdout + oDone.stderr).strip()))
        return oDone.returncode == 0
    os.symlink(sTarget, sLink, target_is_directory=True)
    return True


def removeLink(sLink):
    if os.name == "nt": os.rmdir(sLink)  # removes a junction, never what it points to
    else: os.unlink(sLink)


dScreenReaderSettings = {"axScreenReader": True, "prefersReducedMotion": True}


def screenReaderSettings(sHome, bRemove, bCheck):
    """Claude Code's screen reader keys in the person's own settings: set where absent (--screen-reader), reported
    (--check), or taken back out where this script added them (--remove). Returns a sentence, or "" for nothing done."""
    sClaude = inProfile(sHome, ".claude")
    if not os.path.isdir(sClaude): return ""
    sSettings, sNote = os.path.join(sClaude, "settings.json"), os.path.join(sClaude, "HomerDev-connectAI.json")
    try:
        dSettings = json.loads(open(sSettings, encoding="utf-8-sig").read()) if os.path.isfile(sSettings) else {}
        dNote = json.loads(open(sNote, encoding="utf-8").read()) if os.path.isfile(sNote) else {}
    except (OSError, ValueError) as oError:
        logLine("Claude Code settings left alone: %s could not be read as JSON: %s" % (sSettings, oError))
        return "Claude Code's settings file could not be read, so its screen reader mode was left as it was; the log says why."
    if not isinstance(dSettings, dict): dSettings = {}
    lsAdded = [s for s in dNote.get("addedSettings", []) if s in dScreenReaderSettings]
    if bCheck:
        return "Claude Code: screen reader mode is %s in %s." % ("on" if dSettings.get("axScreenReader") is True else "not set", sSettings)
    if bRemove:
        lsGone = [s for s in lsAdded if dSettings.get(s) == dScreenReaderSettings[s]]
        if not lsGone and not lsAdded: return ""
        for sKey in lsGone: del dSettings[sKey]
    else:
        lsGone = []
        lsNew = [s for s in sorted(dScreenReaderSettings) if s not in dSettings]
        for sKey in lsNew: dSettings[sKey] = dScreenReaderSettings[sKey]
        lsAdded = sorted(set(lsAdded) | set(lsNew))
        logLine("Claude Code settings: added %s; already set by the person: %s" % (", ".join(lsNew) or "nothing",
                ", ".join("%s=%s" % (s, json.dumps(dSettings[s])) for s in sorted(dScreenReaderSettings) if s not in lsNew) or "nothing"))
        if not lsNew: return "Claude Code's settings already decide its screen reader mode, so they were left as they were."
    with open(sSettings, "w", encoding="utf-8", newline="\n") as oFile: oFile.write(json.dumps(dSettings, indent=2) + "\n")
    if bRemove:
        if os.path.isfile(sNote): os.remove(sNote)
        logLine("Claude Code settings: took out %s" % (", ".join(lsGone) or "nothing, since the person had changed them"))
        return "Took Claude Code's screen reader settings back out." if lsGone else ""
    with open(sNote, "w", encoding="utf-8") as oFile: oFile.write(json.dumps({"addedSettings": lsAdded}, indent=2) + "\n")
    # The path goes to the log, not the console (1.442.0): a full path read aloud is long, and walk 8 hears this line.
    logLine("Claude Code settings written: " + sSettings)
    return "Turned on Claude Code's screen reader mode and reduced motion in your Claude Code settings; start a new Claude Code session to hear it."


def main(lsArgs):
    global sLogPath
    lsArgs = [s.lower() for s in lsArgs]
    bRemove, bCheck, bScreenReader = "--remove" in lsArgs, "--check" in lsArgs, "--screen-reader" in lsArgs
    lsUnknown = [s for s in lsArgs if s not in ("--remove", "--check", "--screen-reader")]
    sKit = kitFolder()
    sLogs = os.path.join(sKit, "logs")
    try:
        os.makedirs(sLogs, exist_ok=True)
        open(os.path.join(sLogs, ".write-test"), "w").close(); os.remove(os.path.join(sLogs, ".write-test"))
    except OSError:
        sLogs = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "HomerDev", "logs")
        os.makedirs(sLogs, exist_ok=True)
    sLogPath = os.path.join(sLogs, "HomerDev-connectAI-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    logLine("connectAI %s; Python %s on %s; kit %s; working folder %s; command line %s" % (
        os.path.abspath(__file__), platform.python_version(), platform.platform(), sKit, os.getcwd(), " ".join(sys.argv)))
    if lsUnknown:
        say("Unknown option %s. The options are --screen-reader, --remove and --check. Nothing was changed." % " ".join(lsUnknown)); return 2
    sHome = os.path.expanduser("~")
    sSkills = os.path.join(sKit, ".claude", "skills")
    lsSkills = sorted(s for s in os.listdir(sSkills) if os.path.isfile(os.path.join(sSkills, s, "SKILL.md"))) if os.path.isdir(sSkills) else []
    iFound = iChanged = 0
    lsConnected = []
    dFailed = {}
    lsDoneFolders = set()
    for sTool in sorted(dTools):
        sProfile, sInstructions, lsSkillDirs = dTools[sTool]
        if sProfile and not os.path.isdir(inProfile(sHome, sProfile)):
            logLine("%s: no %s folder in the profile, so it is not installed or never run; skipped" % (sTool, sProfile)); continue
        if sProfile: iFound += 1
        # A TOOL IS CONNECTED WHEN ITS LINKS ARE (12 October 2026, from an audit): it was listed the moment its profile
        # folder was found, before a single link was tried, so a run whose links all failed still said "connected".
        sToolName = dToolNames.get(sTool, sTool)
        dFailed[sToolName] = 0
        sFile = inProfile(sHome, sInstructions) if sInstructions else ""
        if not sFile:
            pass
        elif bCheck:
            bHas = os.path.isfile(sFile) and sBegin in open(sFile, "rb").read().decode("utf-8-sig", errors="replace")
            say("%s: %s %s the kit's pointer." % (sTool, sFile, "holds" if bHas else "does not hold"))
        else:
            sDid = setBlock(sFile, "" if bRemove else pointerText(sKit))
            logLine("%s: %s %s" % (sTool, sFile, sDid))
            if sDid in ("added", "updated", "removed"): iChanged += 1
        for sDir in lsSkillDirs:
            sFolder = inProfile(sHome, sDir)
            if os.path.normcase(sFolder) in lsDoneFolders: continue
            lsDoneFolders.add(os.path.normcase(sFolder))
            iLinked = iKept = 0
            for sSkill in lsSkills:
                sLink, sTarget = os.path.join(sFolder, sSkill), os.path.join(sSkills, sSkill)
                sNow = linkTarget(sLink)
                bSame = bool(sNow) and sNow != "?" and os.path.normcase(os.path.abspath(sNow)) in (
                    os.path.normcase(os.path.abspath(sTarget)), os.path.normcase(os.path.realpath(sTarget)))
                if bCheck:
                    if bSame: iLinked += 1
                    continue
                if bSame and not bRemove:
                    # Already linked to this kit's skill: counted, and left exactly as it is.
                    iLinked += 1; logLine("already linked %s -> %s" % (sLink, sNow)); continue
                if sNow == "?" or (sNow and not os.path.exists(sNow)):
                    # A link nobody can follow -- unreadable, or pointing where nothing is any more -- is no one's skill;
                    # it is replaced with the kit's.
                    removeLink(sLink); logLine("removed a dead link %s (it pointed to %s)" % (sLink, sNow if sNow != "?" else "a target that could not be read"))
                    if bRemove: iChanged += 1
                    if bRemove: continue
                    os.makedirs(sFolder, exist_ok=True)
                    if makeLink(sLink, sTarget): iLinked += 1
                    else: dFailed[sToolName] += 1
                    continue
                if sNow:
                    # ONLY THE KIT'S OWN LINKS ARE TAKEN AWAY (12 October 2026, from an audit): --remove once removed
                    # any link of the same name, so another tool's skill of that name was disconnected too.
                    if insideKit(sNow, sKit):
                        removeLink(sLink); logLine("removed link %s" % sLink)
                        if bRemove: iChanged += 1
                    else:
                        iKept += 1; logLine("kept %s: a link to %s, not the kit" % (sLink, sNow)); continue
                elif os.path.lexists(sLink):
                    iKept += 1; logLine("kept %s: a folder of the person's own, never replaced" % sLink); continue
                if bRemove: continue
                os.makedirs(sFolder, exist_ok=True)
                if makeLink(sLink, sTarget): iLinked += 1
                else: dFailed[sToolName] += 1
            if bCheck: say("%s: %d of %d skills linked in %s." % (sTool, iLinked, len(lsSkills), sFolder))
            elif not bRemove:
                logLine("%s: %d skills linked in %s%s" % (sTool, iLinked, sFolder, ("; %d kept as they were" % iKept) if iKept else ""))
                iChanged += 1 if iLinked else 0
    if bScreenReader or bRemove or bCheck:
        sSaid = screenReaderSettings(sHome, bRemove, bCheck)
        if sSaid: say(sSaid)
    # ONE LINE FOR THE SETUP PROGRAM (1.72.0): HomerDev's setup connects the AI tools itself and says in its Results
    # box what it found, from this file; the dialog's Connect AI tools button is gone.
    def writeResult(sLine):
        if bCheck or bRemove: return
        try:
            sDir = os.path.join(os.environ.get("LOCALAPPDATA", ""), "HomerDev")
            os.makedirs(sDir, exist_ok=True)
            with open(os.path.join(sDir, "connectAI-result.txt"), "w", encoding="utf-8") as oFile: oFile.write(sLine)
        except Exception as oError: logLine("result line not written: %s" % oError)
    if iFound == 0:
        say("No AI command-line tool was found: none of .claude, .codex, .copilot, .gemini or .grok is in %s. The skills are in %s, which most agents read; run a tool once, then this again." % (sHome, inProfile(sHome, ".agents\\skills")))
        writeResult("AI tools: none found -- no Claude Code, Codex, Copilot, Gemini or Grok in this profile; the skills are in .agents\\skills for any agent. Run one once, then scripts\\connectAI in the kit's folder.")
        return 0
    lsConnected = [s for s in dFailed if dFailed[s] == 0]
    lsPartly = ["%s (%d skill link%s failed)" % (s, dFailed[s], "" if dFailed[s] == 1 else "s") for s in dFailed if dFailed[s]]
    # "A and B" for two, "A, B, and C" for three or more (1.205.0): two names took a comma, "Claude Code, and Gemini CLI".
    def listed(ls): return ls[0] if len(ls) == 1 else (" and ".join(ls) if len(ls) == 2 else ", ".join(ls[:-1]) + ", and " + ls[-1])
    # "Claude Code, and Gemini CLI with Antigravity": a comma before the last name, so a name with its own "with" reads
    # as one item (1.72.1; it read "Claude Code and Gemini CLI and Antigravity").
    sResult = ("AI tools connected to the kit: %s." % listed(lsConnected)) if lsConnected else ""
    if lsPartly: sResult += (" " if sResult else "") + "Not fully connected: %s; the log in the kit's logs folder says why." % listed(lsPartly)
    writeResult(sResult)
    if not bCheck:
        if bRemove: say("Took the kit back out of %d AI tool%s." % (iFound, "" if iFound == 1 else "s"))
        else:
            if lsConnected: say("Connected %s to the Homer Development Kit at %s." % (listed(lsConnected), sKit))
            if lsPartly: say("Not fully connected: %s." % listed(lsPartly))
            say("In any project, ask your AI about Homer or HomerDev, and it knows where to look. The log is " + sLogPath + ".")
    return 3 if lsPartly else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as oError:
        import traceback
        logLine("CRASH " + traceback.format_exc())
        print("connectAI stopped: %s. The log is %s." % (oError, sLogPath))
        sys.exit(1)
