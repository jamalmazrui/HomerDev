r"""exploreUi.py -- each build, try one family of an app's keys, and keep and scrutinize what each did.

ONE FAMILY OF KEYS A BUILD (kit 1.437.0, 10 December 2026). Jamal: the UI testing "seems redundant with similar things
being tried each run ... I want all apps to include a test of a family of keys, e.g., those with modifiers to the same
letter or function key, or perhaps an arrow keypad family of keys. Each run, a family of keys/commands should be
randomly chosen and tested, perhaps not redoing the same one if it happens to be picked again before others have been
tested. Only do a few tests each run, but scrutinize their results. Priority should go to a new feature."
  * A FAMILY is the commands whose keys share one base key -- J for Control+J, Control+Shift+J and Alt+J; F1 for F1,
    Shift+F1 and Control+F1 -- and the arrow, Home, End, Page Up and Page Down keys make one family, navigation.
    Commands with no key make a family of their own, reached through the Alternate Menu.
  * THE ROTATION never repeats a family until every family with a command that may be pressed has had its turn: the
    families done are kept in the ledger's @exploreUi section, and the round starts again when none is left.
  * NEW FEATURES FIRST: a family holding a command the ledger has never seen -- new in the key file since the last
    exploration -- is chosen ahead of the rotation; the app's feature tests in scripts\tests come first of all, in
    runMacro.
  * A FEW TRIES, SCRUTINIZED: HomerExplore members of the family (3 by default) are tried, and the family is then
    judged as a whole, against the Homer rules for keys: a Shift+letter key says and never acts; a command named Say
    speaks; two keys that differ only by Shift (a forward and a backward search) answer in the same way; and the members
    of a family that answer unlike the rest are named. What fails goes in the report and the ledger as needing a look.

WHY THIS EXISTS (3 December 2026)

An app's live tests, its scripts\tests macros, press the same keys every time, and only after something changed.
They guard what was already known; they teach nothing new. Jamal asked that each build instead try a command or two
not tried before, log what came of it carefully, and leave the result where the next cycle learns from it. This is
that. Tidy calls it after the live tests, through runMacro.liveTests, so every Homer app with a build gets it.

HOW A COMMAND IS CHOSEN. The app's key file (configs\Hotkeys.inix, or DbDo's configs\DbDo.inix) lists every command,
its keys and its description. Commands never tried come first, in an order that changes with each build, so two
builds do not try the same ones. When every safe command has been tried, the ones that need a second look come next
-- silent, or closed the app, or left a window open -- then the one tried longest ago, so the whole set is heard
again over time and a change in what a command says is noticed.

WHAT IS NEVER PRESSED. A command whose name or description says it deletes, moves, renames, pastes, saves, quits,
mails, prints, installs, goes online, runs code, uses AI, plays media, changes files or their attributes, opens
another program or replaces the clipboard is marked skip=yes, with the reason, the first time it is seen; so is one
that the last try showed opened another program or closed the app. FileDir's Delete File Now and Paste Move,
EdSharp's Run File and Elevate Version, are never pressed. A toggle -- a command named or described as one -- is
pressed twice, so the setting ends as it began. Every try ends with Escape, so a dialog the command opened is
cancelled and a Yes or No question is answered No.

WHERE IT RUNS. In the build just made, exec\<App>.exe, started fresh for each command and closed after, so nothing
Jamal has open is touched: it runs only when the app is closed and a screen reader is running. The kit's recordWalk
presses, listens, records and writes down, as for every walk, and hands back each step as JSON (--results).

WHAT IS KEPT. notes\<App>-uiLedger.inix, one section per command, read and written by this script and by hand: its
key, whether to skip it and why, how many tries, the last result (spoke, window, question, reader only, silent,
closed, left the app), what the app said, what was heard, the window and focus after, whether Escape came back,
what changed since the try before, and whether it needs a look. The notes folder is never pushed, so the ledger is
this machine's memory. To keep a command from being pressed, set skip=yes and by=hand in its section; to let one the
rules skipped be tried, set skip=no and by=hand. Each run also writes logs\<App>-exploreUi-<stamp>.md, the report:
what was tried, why, what came of it, and how much of the app has been explored, and logs\<App>-exploreUi-<stamp>.log.
HomerReport shows each app's coverage, and lists the commands that need a look.

SETTINGS. HomerExplore=N tries N commands a build (default 2; 0 tries none). HomerLive=0 leaves out every live test,
this one included.

USAGE

    exploreUi                     the app this is run from: try the next commands, as tidy would
    exploreUi --count 3           try three
    exploreUi --list              say what the ledger holds and what would be tried next; press nothing
"""

import argparse, datetime, glob, json, os, platform, random, re, subprocess, sys, time, traceback

iDefaultCount = 3
iRecheckLimit = 3
iWalkTimeout = 600
sLedgerName = "uiLedger"

sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
sScriptDir = os.path.dirname(os.path.abspath(__file__))
sLogPath = ""
fnOuterLog = None
fnOuterSay = None

# NEVER PRESSED, BY WHAT THE COMMAND SAYS IT DOES (3 December 2026). Whole words or phrases, matched in the command's
# name and description, case ignored. Each entry is a reason a person can read in the ledger. The later entries came
# from reading FileDir's and EdSharp's key files line by line for commands that change something without asking.
lSkipRules = [
    (r"\b(delete|deletes|deleted|erase|purge|wipe|recycle|permanently|without confirmation)\b", "it deletes"),
    (r"\bon disk\b", "it changes files on disk"),
    (r"\b(remove|removes)\b", "it removes something"),
    # MOVING THE CURSOR IS NOT MOVING A FILE (kit 1.460.0, 13 December 2026): DbDo's Cell Up, Column Top, Cursor Grid End
    # and the rest "move" to a cell, and were never pressed. A move of files, folders or items still is not.
    (r"\b(paste|pastes|rename|renames|overwrite)\b|\bmoves?\b[^.;]{0,40}?\b(files?|folders?|items?|selection|directory|directories)\b|\bmove (it|them) to\b", "it moves, renames or pastes"),
    (r"\b(save|saves|write|writes)\b", "it saves or writes"),
    (r"\b(create|creates|add a new|new folder)\b", "it creates something"),
    (r"\b(exit|quit|close|closes|shut|restart|reboot)\b", "it closes or quits"),
    (r"\b(mail|email|e-mail|send|sends|post|publish|upload|download|print|burn)\b", "it sends, prints or downloads"),
    (r"\b(elevate|update|upgrade|install|uninstall)\b", "it installs or updates"),
    (r"\b(run|runs|execute|executes|compile|compiles|launch|shell|command prompt|console|environment)\b", "it runs a program or code"),
    (r"\b(web|browser|url|internet|online)\b", "it goes to the web"),
    (r"\b(chat|ai|ollama|model|translate|transcribe|describe|ask)\b", "it uses AI or a model"),
    # "RECORD" ALONE IS A ROW (kit 1.460.0, 13 December 2026): in DbDo a record is a row of a table, and this rule hid
    # every command that named one -- Edit Record, Next Record, Say Record -- as if it recorded sound.
    (r"\b(play|plays|media|player|audio|video|volume|microphone)\b|\brecord(s|ing)? (sound|audio|voice|video|the screen)\b|\brecorder\b", "it plays or records sound"),
    (r"\b(tutorial|tutorials|documentation|readme|frequently asked|announcement|guide|history of changes)\b", "it opens a document outside the app"),
    (r"\b(reset|revert|default|defaults|configuration|import|export|replace|set)\b", "it changes settings or data for good"),
    (r"\b(rewrite|rewrites|stamp|zip|unzip|unarchive|archive|shortcut|hide|read-only|read only|writable|ordinary files|system files|hidden|make a report)\b", "it changes files or their attributes"),
    (r"\b(convert files|combine|combines|terminate|disconnect|connect)\b", "it changes files or connections"),
    (r"\b(explorer|windows properties|in dbdo|in filedir|in edsharp|text editor|send to)\b|\.com\b", "it opens another program"),
    (r"^(copy|cut)\b|\b(to|into) (the )?clipboard\b|\bempty the clipboard\b", "it replaces what is on the clipboard"),
    # RETIRED COMMANDS (kit 1.460.0, 13 December 2026): DbDo's key file keeps Say Tables, "retired: Shift+F4 and Shift+D say
    # the tables", but its menu item is hidden, so the Alternate Menu found 0 matches and the try was "not played",
    # holding the queue until the next tidy.
    (r"\(retired\b|\bretired:", "it is retired, hidden from the menus"),
]
# A FEW MORE FOR AN APP WHOSE COMMANDS CHANGE ITS USER'S DATA (3 December 2026): DbDo edits the open database, which is
# the person's own, so anything that could change a record is never pressed there.
dAppSkipRules = {
    "dbdo": [(r"\b(add|append|edit|change|changes|fill|attach|merge|tag|tags|pack|compact|sort|mark|marks|unmark|invert|undo|redo)\b", "it changes the open database")],
}
lSkipKeys = ["alt+f4"]
# On a scratch copy, with the app's settings file put back afterwards, a change to settings or data is undone anyway.
setScratchLifted = set(["it changes settings or data for good"])


def logLine(sText):
    sLine = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S ") + sText
    if sLogPath:
        try:
            with open(sLogPath, "a", encoding="utf-8") as fOut: fOut.write(sLine + "\n")
        except OSError: pass
    if fnOuterLog:
        try: fnOuterLog("exploreUi: " + sText)
        except Exception: pass


def sayLine(sText):
    logLine("SAY: " + sText)
    if fnOuterSay:
        try: fnOuterSay(sText); return
        except Exception: pass
    print(sText, flush=True)


def countNoun(iCount, sNoun, sPlural=""):
    return "%d %s" % (iCount, sNoun if iCount == 1 else (sPlural or sNoun + "s"))


# ---- the app's commands ----

def readCommands(sKeyFile):
    """[{name, key, keys, desc}] in the key file's order, from its [Hotkeys] section; key is the first that needs no
    reader key, in the walk's spelling, or "" when the command is reached through the Alternate Menu."""
    import runMacro
    dKeys = runMacro.appCommands(sKeyFile)
    lCommands, sSection, bFence = [], "", False
    with open(sKeyFile, encoding="utf-8-sig", errors="replace") as fIn: lsLines = fIn.read().splitlines()
    for sRaw in lsLines:
        sLine = sRaw.strip()
        if bFence:
            if sLine == "`": bFence = False
            continue
        if not sLine or sLine.startswith(";"): continue
        if sLine.startswith("["): sSection = sLine.lower(); continue
        if sSection != "[hotkeys]" or "=" not in sLine: continue
        if sLine.endswith("=`"): bFence = True; continue
        sName, sRest = [s.strip() for s in sLine.split("=", 1)]
        oMatch = re.match(r"^((?:[^,]|,(?=\s*or\s))*)", sRest)
        sKeys = oMatch.group(1).strip() if oMatch else ""
        sDesc = sRest[len(oMatch.group(1)) if oMatch else 0:].lstrip(", ").strip()
        tKey = dKeys.get(sName.lower(), (sName, ""))
        lCommands.append({"name": sName, "key": tKey[1], "keys": sKeys, "desc": sDesc})
    return lCommands


def ruleSkip(dCommand, sApp, bScratch=False):
    """The reason this command is never pressed, or "" when it may be. On a scratch copy the app's own rules, which
    guard the person's data, do not apply."""
    sText = dCommand["name"] + " " + dCommand["desc"]
    for sPattern, sWhy in lSkipRules + ([] if bScratch else dAppSkipRules.get(sApp.lower(), [])):
        if bScratch and sWhy in setScratchLifted: continue
        if re.search(sPattern, sText, re.I): return sWhy
    if dCommand["key"].lower() in lSkipKeys: return "its key closes the window"
    return ""


def isToggle(dCommand):
    return bool(re.search(r"\btoggle\b|\bon or off\b|\bmark or unmark\b", dCommand["name"] + " " + dCommand["desc"], re.I))


# ---- the ledger ----

def ledgerPath(sProject, sApp):
    return os.path.join(sProject, "notes", sApp + "-" + sLedgerName + ".inix")


def readLedger(sPath):
    """{command name: {field: value}}, in file order."""
    dLedger, sName = {}, ""
    if not os.path.isfile(sPath): return dLedger
    with open(sPath, encoding="utf-8-sig", errors="replace") as fIn:
        for sRaw in fIn.read().splitlines():
            sLine = sRaw.strip()
            if not sLine or sLine.startswith(";"): continue
            if sLine.startswith("[") and sLine.endswith("]"):
                sName = sLine[1:-1].strip(); dLedger.setdefault(sName, {}); continue
            if sName and "=" in sLine:
                sField, sValue = sLine.split("=", 1)
                dLedger[sName][sField.strip().lower()] = sValue.strip()
    return dLedger


sAppSection = "@exploreUi"
iLedgerFormat = 2


def repairLedger(dLedger):
    """A ledger from the first version (no format line) is put right once (3 December 2026). Its first tries ran while
    other apps' walks played keys at the same time, so: a command skipped for bringing "another program" forward is
    let back in, a "not played" try is uncounted, and an Escape that left another program in front is marked not
    judged, its look kept so the command is tried again soon."""
    dApp = dLedger.get(sAppSection, {})
    if dApp.get("format", "") >= str(iLedgerFormat): return
    for sName, dEntry in dLedger.items():
        if sName.startswith("@"): continue
        sWhy = dEntry.get("why", "")
        if dEntry.get("by", "") == "learned" and sWhy.startswith("it brought another program to the front"):
            for sField in ("skip", "by", "why"): dEntry.pop(sField, None)
            dEntry["tries"] = str(max(0, tries(dEntry) - 1))
            dEntry["note"] = "a first-version try, taken back: the program in front was already running"
            for sField in ("result", "window", "look"): dEntry.pop(sField, None)
        if dEntry.get("result", "") == "not played":
            dEntry["tries"] = str(max(0, tries(dEntry) - 1))
            for sField in ("result", "look"): dEntry.pop(sField, None)
            dEntry["note"] = "a first-version try that was not played, uncounted"
        if dEntry.get("escape", "").startswith("Escape left") and dEntry.get("look", "") == "yes":
            dEntry["escape"] = "not judged: tried while other apps' walks ran at the same time"
        if dEntry.get("tries", "") == "0": dEntry.pop("tries", None)


lsFieldOrder = ["key", "skip", "by", "why", "tries", "first", "last", "version", "result", "said", "heard", "window",
                  "focus", "escape", "closing", "changed", "look", "finding", "report", "note"]


def writeLedger(sPath, sApp, dLedger, lCommands):
    """Written in the key file's order, so it reads like the menus; a command no longer in the key file is kept at
    the end, since what was learned about it may still matter."""
    lsLines = ["; " + os.path.basename(sPath) + " -- what exploreUi has learned about each of " + sApp + "'s commands, one try per build.",
               "; skip=yes means never pressed; by=rule, learned or hand says who decided. Set skip and by=hand to overrule.",
               "; result: spoke, window, question, reader only, silent, closed, or left the app. look=yes needs a person's ear.", ""]
    setDone = set()
    setNames = set(d["name"] for d in lCommands)
    lsNames = [s for s in dLedger if s.startswith("@")] + [d["name"] for d in lCommands] + [s for s in dLedger if s not in setNames and not s.startswith("@")]
    for sName in lsNames:
        if sName in setDone or sName not in dLedger: continue
        setDone.add(sName)
        dEntry = dLedger[sName]
        lsLines.append("[" + sName + "]")
        for sField in lsFieldOrder + sorted(s for s in dEntry if s not in lsFieldOrder):
            sValue = dEntry.get(sField, "")
            if sValue != "": lsLines.append("%s=%s" % (sField, str(sValue).replace("\r", " ").replace("\n", " | ")))
        lsLines.append("")
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    with open(sPath, "w", encoding="utf-8-sig", newline="\r\n") as fOut: fOut.write("\n".join(lsLines))


def refreshRules(dLedger, lCommands, sApp, bScratch=False):
    """Every command has a section; the rules' skips are worked out again each run, unless a person or an earlier
    try decided."""
    for dCommand in lCommands:
        dEntry = dLedger.setdefault(dCommand["name"], {})
        dEntry["key"] = dCommand["key"] or ("(Alternate Menu)" if dCommand["keys"] == "" else dCommand["keys"] + " (Alternate Menu)")
        if dEntry.get("by", "") in ("hand", "learned"): continue
        sWhy = ruleSkip(dCommand, sApp, bScratch)
        if sWhy: dEntry.update({"skip": "yes", "by": "rule", "why": sWhy})
        else:
            dEntry["skip"] = "no"
            for sField in ("by", "why"): dEntry.pop(sField, None)


def tries(dEntry):
    try: return int(dEntry.get("tries", "0") or 0)
    except ValueError: return 0


# A FAMILY EACH BUILD (5 December 2026; by key, kit 1.437.0). See the docstring: a family is the commands whose first
# key shares a base key, the navigation keys make one family, and the commands with no key make another.
lsNavigationKeys = ["up", "down", "left", "right", "uparrow", "downarrow", "leftarrow", "rightarrow", "home", "end",
                    "pageup", "pagedown", "page up", "page down", "up arrow", "down arrow", "left arrow", "right arrow"]
sNoKeyFamily = "no key"
sLoneFamily = "lone keys"


def baseKey(sKey):
    """The key without its modifiers, in lower case: "j" for Control+Shift+J, "f1" for Shift+F1."""
    sPlain = re.split(r"\s+or\s+|,", sKey or "")[0].strip()
    if not sPlain: return ""
    lsParts = [s.strip() for s in sPlain.split("+") if s.strip()]
    if not lsParts: return "+" if sPlain.endswith("+") else ""
    return lsParts[-1].lower()


def familyOf(dCommand):
    """A command's family: its first key's base key, the navigation keys together, or "no key"."""
    sBase = baseKey(dCommand.get("key", "") or dCommand.get("keys", ""))
    if not sBase: return sNoKeyFamily
    if sBase in lsNavigationKeys: return "navigation"
    return sBase


def familyMap(lCommands, dLedger):
    """Each command's family, as familyOf gives it, except that a key with only one command that may be pressed joins
    the lone keys. WHY (kit 1.439.0, from DbDo's build of 10 December 2026): the 8 key was chosen, and its one member,
    Shift+8, was the whole of the build's try; a family of one has nothing to be judged against, and spends a build on
    one command. The lone keys are tried together, a few a build, like any other family."""
    lSafe = [d for d in lCommands if dLedger.get(d["name"], {}).get("skip", "no") != "yes"]
    dCount = {}
    for d in lSafe: dCount[familyOf(d)] = dCount.get(familyOf(d), 0) + 1
    dMap = {}
    for d in lCommands:
        sFamily = familyOf(d)
        if sFamily not in ("navigation", sNoKeyFamily) and dCount.get(sFamily, 0) < 2: sFamily = sLoneFamily
        dMap[d["name"]] = sFamily
    return dMap


def sentenceStart(sText):
    """The text to begin a sentence: "the F2 key" becomes "The F2 key", and a bare word gets "The" before it, so no
    sentence says "The the" (kit 1.461.0, 13 December 2026)."""
    if sText.lower().startswith("the "): return "The " + sText[4:]
    return "The " + sText


def familyLabel(sFamily):
    if sFamily in ("navigation", sNoKeyFamily, sLoneFamily): return sFamily
    return "the %s key" % (sFamily.upper() if len(sFamily) <= 3 else sFamily.capitalize())


def chooseFamily(lCommands, dLedger, sSeed, sLastFamily, lsDone=None, lsNew=None):
    """(family, why): a family holding a new command first; otherwise one at random among the families with a command
    that may be pressed and not yet done in this round, never the last one when another is left. lsDone is the round's
    families done so far, and is emptied, in place, when every family has had its turn."""
    lsDone = lsDone if lsDone is not None else []
    lSafe = [d for d in lCommands if dLedger.get(d["name"], {}).get("skip", "no") != "yes"]
    dMap = familyMap(lCommands, dLedger)
    lFamilies = sorted(set(dMap[d["name"]] for d in lSafe))
    if not lFamilies: return "", ""
    for sNew in (lsNew or []):
        for d in lSafe:
            if d["name"] == sNew: return dMap[d["name"]], "it holds a new command, %s" % sNew
    lLeft = [s for s in lFamilies if s not in lsDone]
    if not lLeft:
        del lsDone[:]
        lLeft = list(lFamilies)
    lOthers = [s for s in lLeft if s != sLastFamily] or lLeft
    return random.Random(sSeed).choice(lOthers), "chosen at random among %s not yet tried this round" % countNoun(len(lLeft), "family", "families")


def familyFindings(lTried, sApp):
    """What the family's tries, judged together, say against the Homer rules for keys: a list of sentences, one per
    finding. lTried is [(command, ledger entry)]."""
    lsFound = []
    setSpoke = set(["spoke", "reader only"])
    setActs = set(["window", "question", "opened a menu"])
    for dCommand, dEntry in lTried:
        sKey = dCommand.get("key", "")
        sResult = dEntry.get("result", "")
        if re.match(r"(?i)^shift\+[a-z0-9]$", sKey) and sResult in setActs:
            lsFound.append("%s (%s) %s, but a Shift+letter key says and never acts" % (dCommand["name"], sKey, "opened " + (dEntry.get("window", "") or "a window") if sResult == "window" else sResult))
        if re.match(r"(?i)^say\b", dCommand["name"]) and sResult and sResult not in setSpoke:
            lsFound.append("%s is a Say command, but its result was %s" % (dCommand["name"], sResult))
    # Two keys that differ only by Shift: the same kind of answer.
    dByKey = dict((d.get("key", "").lower(), (d, e)) for d, e in lTried if d.get("key"))
    for sKey, (dCommand, dEntry) in dByKey.items():
        lsParts = sKey.split("+")
        if "shift" in lsParts: continue
        sShifted = "+".join(sorted([s for s in lsParts[:-1]] + ["shift"], key=lambda s: ["alt", "control", "shift", "windows"].index(s) if s in ["alt", "control", "shift", "windows"] else 9) + [lsParts[-1]])
        if sShifted in dByKey:
            dOther, dOtherEntry = dByKey[sShifted]
            if dEntry.get("result", "") and dOtherEntry.get("result", "") and dEntry["result"] != dOtherEntry["result"] \
               and not (dEntry["result"] in setSpoke and dOtherEntry["result"] in setSpoke):
                lsFound.append("%s (%s) %s, but %s (%s) %s; keys that differ only by Shift should answer alike" % (
                    dCommand["name"], dCommand["key"], dEntry["result"], dOther["name"], dOther["key"], dOtherEntry["result"]))
    # A member unlike the rest, when most answered alike.
    lsResults = [e.get("result", "") for _, e in lTried if e.get("result", "")]
    if len(lsResults) >= 3:
        sCommon = max(set(lsResults), key=lsResults.count)
        if lsResults.count(sCommon) >= len(lsResults) - 1 and lsResults.count(sCommon) >= 2:
            for dCommand, dEntry in lTried:
                if dEntry.get("result", "") and dEntry["result"] != sCommon and dEntry["result"] in ("silent", "closed", "left the app"):
                    lsFound.append("%s was %s while the rest of its family %s" % (dCommand["name"], dEntry["result"], sCommon))
    return lsFound


def chooseCommands(lCommands, dLedger, iCount, sSeed):
    """[(command, why chosen)]: never tried first, in an order that changes each build; then those that need a second
    look, fewest tries first; then the one tried longest ago."""
    lSafe = [d for d in lCommands if dLedger.get(d["name"], {}).get("skip", "no") != "yes"]
    lNew = [d for d in lSafe if tries(dLedger.get(d["name"], {})) == 0]
    random.Random(sSeed).shuffle(lNew)
    lChosen = [(d, "never tried") for d in lNew[:iCount]]
    if len(lChosen) < iCount:
        lTried = [d for d in lSafe if tries(dLedger.get(d["name"], {})) > 0]
        lLook = [d for d in lTried if dLedger[d["name"]].get("look", "") == "yes" and tries(dLedger[d["name"]]) < iRecheckLimit]
        lLook.sort(key=lambda d: (tries(dLedger[d["name"]]), dLedger[d["name"]].get("last", "")))
        lChosen += [(d, "tried again: the last try needs a second look") for d in lLook[:iCount - len(lChosen)]]
    if len(lChosen) < iCount:
        setTaken = set(d["name"] for d, _ in lChosen)
        lOld = sorted([d for d in lSafe if d["name"] not in setTaken and tries(dLedger.get(d["name"], {})) > 0],
                      key=lambda d: dLedger[d["name"]].get("last", ""))
        lChosen += [(d, "tried again: the longest since its last try, to hear whether it changed") for d in lOld[:iCount - len(lChosen)]]
    return lChosen


# ---- one try ----

# A SCRATCH COPY, A DIFFERENT ONE EACH BUILD (kit 1.460.0, 13 December 2026). Jamal: "you keep testing the same thing in
# MusicTrail instead of rotating among different key or feature groups." exploreUi opened DbDo on whatever it last had
# open -- possibly the person's own database -- so DbDo's rule kept every command that could change a record unpressed:
# 203 of its 254 commands were never tried, and each round of families was small. An app may now name templates in
# scripts\tests\explore.inix:
#     [explore]
#     Scratch = templates\RadioTrail; templates\JobTrail; templates\BookTrail
# Each build takes the next in turn, copies it to logs\<App>-scratch-explore, opens the copy in every try (a walk's
# [about] Open=), and puts the app's settings file back afterwards. On a copy, the app's own data rules are lifted;
# the kit's rules (deleting, saving, sending, the clipboard and the rest) still hold.
def scratchPlan(sProject, sApp, dApp):
    """(the template folder chosen this build, every one listed) from scripts\\tests\\explore.inix, or ("", [])."""
    sPath = os.path.join(sProject, "scripts", "tests", "explore.inix")
    if not os.path.isfile(sPath): return "", []
    import runMacro
    dExplore = runMacro.readSimpleInix(sPath).get("explore", {})
    lsAll = [s.strip().replace("\\", os.sep).replace("/", os.sep).strip(os.sep) for s in re.split(r"[;\n]", dExplore.get("scratch", "")) if s.strip()]
    lsAll = [s for s in lsAll if s and s.split(os.sep)[0].lower() == "templates"]
    lsThere = [s for s in lsAll if os.path.exists(os.path.join(sProject, s))]
    for s in lsAll:
        if s not in lsThere: logLine("scratch: %s, listed in explore.inix, is not there" % s)
    if not lsThere: return "", []
    sLast = dApp.get("scratchlast", "")
    iNext = (lsThere.index(sLast) + 1) % len(lsThere) if sLast in lsThere else 0
    return lsThere[iNext], lsThere


def makeScratch(sProject, sApp, sTemplate):
    """Copies the template afresh to work\\<App>-scratch-explore; answers the database to open in it, or ""."""
    import shutil
    sFrom = os.path.normpath(os.path.join(sProject, sTemplate))
    # IN WORK, NOT LOGS (kit 1.462.0): logs is what gets uploaded, and the first scratch copy, RadioTrail, was 40 MB.
    sTo = os.path.join(sProject, "work", sApp + "-scratch-explore")
    for sOld in glob.glob(os.path.join(sProject, "logs", sApp + "-scratch-explore")):
        shutil.rmtree(sOld, ignore_errors=True); logLine("scratch: the old copy in logs removed: " + sOld)
    # Only something inside templates is copied, never the project or a folder holding logs.
    if not sTemplate or not sFrom.lower().startswith(os.path.join(os.path.normpath(sProject), "templates").lower() + os.sep):
        logLine("scratch: %r is not inside templates, so it is not copied" % sTemplate); return ""
    if os.path.isdir(sTo): shutil.rmtree(sTo, ignore_errors=True)
    if os.path.isdir(sFrom): shutil.copytree(sFrom, sTo)
    else:
        os.makedirs(sTo, exist_ok=True); shutil.copy2(sFrom, sTo)
    lsDbs = sorted(glob.glob(os.path.join(sTo, "*.db")), key=lambda s: (os.path.splitext(os.path.basename(s))[0].lower() != os.path.basename(os.path.normpath(sFrom)).lower(), s.lower()))
    sOpen = lsDbs[0] if lsDbs else (os.path.join(sTo, os.path.basename(sFrom)) if os.path.isfile(sFrom) else "")
    logLine("scratch: %s copied to %s; each try opens %s" % (sFrom, sTo, sOpen or "nothing"))
    return sOpen


sScratchOpen = ""


def walkFor(dCommand, sApp, sWalkPath):
    """Writes the walk for one command: the command (twice for a toggle), then Escape. Answers (the number of steps
    the command itself takes, the number of steps in all), so its outcome is read from the right step."""
    import runMacro
    dCommands = {dCommand["name"].lower(): (dCommand["name"], dCommand["key"])}
    lSteps = [(1, dCommand["name"])]
    if isToggle(dCommand): lSteps.append((2, dCommand["name"]))
    lSteps.append((3, "Press Escape"))
    lWalk, lsProblems = runMacro.translate(lSteps, dCommands, {}, sApp)
    if lsProblems: raise ValueError("; ".join(lsProblems))
    iCommandSteps = (len(lWalk) - 1) // (2 if isToggle(dCommand) else 1)
    runMacro.writeWalk(sWalkPath, lWalk, "exploreUi: " + dCommand["name"], runMacro.iDefaultListen)
    if sScratchOpen:
        with open(sWalkPath, encoding="utf-8-sig") as fIn: sWalk = fIn.read()
        sWalk = sWalk.replace("\n[step]", "\n[about]\nOpen=" + sScratchOpen + "\n\n[step]", 1)
        with open(sWalkPath, "w", encoding="utf-8-sig", newline="\r\n") as fOut: fOut.write(sWalk)
    return iCommandSteps, len(lWalk)


def appRunning(sApp):
    import runMacro
    return runMacro.appIsOpen(sApp)


def endApp(sApp):
    """THE TRY'S OWN COPY IS ENDED IF IT WILL NOT CLOSE (3 December 2026). recordWalk asks the app to close and forces
    nothing, which is right for a copy a person has open. This copy was started by the try itself, from the build
    just made, with nothing of the person's in it -- the try runs only when the app was closed -- and left open it
    would keep every later live test waiting. So it is ended, and the ledger says so."""
    try:
        oRun = subprocess.run(["taskkill", "/f", "/im", sApp + ".exe"], capture_output=True, text=True, timeout=30)
        logLine("taskkill %s.exe: exit %d %s" % (sApp, oRun.returncode, (oRun.stdout + oRun.stderr).strip()))
    except Exception:
        logLine("taskkill failed: " + traceback.format_exc())


def firstWords(sText, iWords=4):
    """The words a change is judged by: the first few, with every number read as #, so a new version or line number
    is not a change."""
    return " ".join(re.sub(r"\d+", "#", re.sub(r"[^\w\s]", " ", (sText or "").lower())).split()[:iWords])


setCommandNames = set()   # every command's name, lower case, from the key file: filled by the run, read by judge


def judge(dResults, iCommandSteps, iTotalSteps, sApp, dCommand, setBefore=None):
    """{result, said, heard, window, focus, escape, closing, look, learnedSkip} from recordWalk's results.
    setBefore: the lower-case program names running before the try. ANOTHER PROGRAM IN FRONT IS NOT ALWAYS THE
    COMMAND'S DOING (3 December 2026): DbDo's Next Window said "Only this window!" and Edge, open all along, came
    forward -- the person, or another app's walk, had moved the front -- and the first version learned never to
    press Next Window again. A program already running before the key is now an interruption: nothing is learned,
    and the command is tried again later. Only a program the try itself started earns skip=yes."""
    setBefore = setBefore or set()
    if dResults.get("notPlayed"):
        return {"result": "not played", "notPlayed": dResults["notPlayed"], "said": "", "heard": "", "window": "", "focus": "",
                "escape": "", "closing": "", "look": "no", "learnedSkip": ""}
    lSteps = dResults.get("steps", [])
    dStopped = dResults.get("stopped") or {}
    dOut = {"said": "", "heard": "", "window": "", "focus": "", "escape": "", "closing": "", "look": "no", "learnedSkip": ""}
    dStep = lSteps[iCommandSteps - 1] if len(lSteps) >= iCommandSteps else {}
    dOut.update({"said": dStep.get("appSaid", ""), "heard": dStep.get("heard", ""), "focus": dStep.get("focus", "")})
    sMain = dStep.get("mainTitle", "") or (lSteps[0].get("mainTitle", "") if lSteps else "")
    lsClosed = [int(s) for s in dResults.get("closedDuring", [])]
    # NOT IN THE ALTERNATE MENU NOW (5 December 2026). A command with no key is found by filtering the Alternate Menu to
    # its name. DbDo lists only what can run in the moment, so Next Table or View, with one table open, is not there:
    # DbDo says "0 matches", and the walk now stops (StopIf) rather than run whatever is selected, as it ran Test
    # Integrity. That is no fault of the command; it is tried again in a later build, when the state may differ.
    for dEarlier in lSteps:
        if re.match(r"(?i)^0 matches\b", dEarlier.get("appSaid", "")):
            return dict(dOut, result="not played", notPlayed="not in the Alternate Menu just now, so it could not be reached",
                        look="no")
    if dStopped and dStopped.get("step", 99) <= iCommandSteps + 1:
        if not dStopped.get("appRunning", True):
            dOut.update({"result": "closed", "look": "yes", "learnedSkip": sApp + " closed when it was pressed"})
        else:
            sOther = (dStopped.get("exe", "") + ": " + dStopped.get("title", "")).strip(": ")
            # A BROWSER ALREADY OPEN CAN STILL BE THE COMMAND'S DOING (5 December 2026). DbDo's License opened its page
            # in Firefox, which was running already, so the try was called an interruption and License was due to be
            # pressed again -- opening Firefox each build. When the window in front is titled with the command's own
            # name, or the command says it opens a web page, the command brought it forward.
            sAskedName = dCommand.get("name", "").lower()
            bCommandsDoing = bool(sAskedName) and sAskedName in dStopped.get("title", "").lower() \
                or bool(re.search(r"(?i)\b(web ?page|browser|online|web site|website)\b", dCommand.get("desc", "")))
            if dStopped.get("exe", "").lower() in setBefore and not bCommandsDoing:
                dOut.update({"result": "interrupted", "window": sOther})
            elif bCommandsDoing:
                dOut.update({"result": "left the app", "window": sOther, "learnedSkip": "it opens a page in another program (%s)" % sOther})
            else:
                dOut.update({"result": "left the app", "window": sOther, "learnedSkip": "it brought to the front a program it started (%s)" % sOther})
        return dOut
    if any(i <= iCommandSteps for i in lsClosed):
        dOut.update({"result": "closed", "look": "yes", "learnedSkip": sApp + " closed when it was pressed"})
        return dOut
    sTitle = dStep.get("titleAfter", "")
    if re.search(r"name: (Yes|No); kind: button", dOut["focus"]):
        dOut.update({"result": "question", "window": sTitle})
    elif sTitle and sMain and sTitle != sMain and dStep.get("exeAfter", "").lower() == (sApp + ".exe").lower():
        dOut.update({"result": "window", "window": sTitle})
    elif dOut["said"]:
        dOut["result"] = "spoke"
    elif dOut["heard"]:
        dOut["result"] = "reader only"
    else:
        dOut.update({"result": "silent", "look": "yes"})
    # EXPECTED AGAINST ACTUAL (5 December 2026, Jamal: "only if you seem to be learning from this UI testing, comparing
    # expected with actual results, including app behavior and speech behavior"). Until now a try was judged only by
    # whether something happened, so every try passed and nothing was learned. Each command now carries what its name
    # and description promise, and a try that does otherwise needs a look:
    #   a command named Say ... must speak, not open a window or stay silent;
    #   a command whose description begins List, Open, Choose or Pick must open a window or ask (not Show: Distinct
    #   Rows shows rows in the grid itself);
    #   and what the app said must be what the reader said: when the app logged words and fewer than a third of them
    #   were heard, the reader was talked over, or the words never reached it.
    lsExpect = expectedResults(dCommand)
    # A MENU IS AS GOOD AS A WINDOW (5 December 2026). DbDo's Context Menu, "Pick from a menu of the commands that have
    # no key", opened its menu, and the reader said "Edit, submenu"; but a menu is not a window, so the try was judged
    # "expected window or question, got spoke", and DbDo's own "Context Menu" counted as unheard, though it was the
    # menu's own words that took its place. When a command that promises a pick opens a menu, that is what it promised.
    if lsExpect and "window" in lsExpect and re.search(r"(?i)\b(sub)?menu\b", dOut.get("heard", "") or ""):
        dOut["result"] = "opened a menu"
        lsExpect = lsExpect + ["opened a menu"]
        dOut["said"] = ""   # the menu's words stand in for the app's echo, so the heard share is not counted
    if lsExpect and dOut.get("result") not in lsExpect:
        dOut.update({"expected": "expected %s, got %s" % (" or ".join(lsExpect), dOut.get("result", "nothing")), "look": "yes"})
    if dOut.get("said") and dOut.get("heard"):
        nShare = wordShare(dOut["said"], dOut["heard"])
        dOut["heardShare"] = "%d%%" % int(nShare * 100)
        # A SHORT PHRASE IS THE RECOGNIZER'S MISS (kit 1.440.0). DbDo's "Only this window!" was heard as "Windows window"
        # and flagged at 33%; three or four words leave the speech recognizer too little to match, and the app's own log
        # already shows it spoke. Under four words, with something heard, the share is kept but not flagged.
        bShort = len(re.findall(r"\w+", dOut["said"])) < 4
        if nShare < 0.34 and not bShort:
            dOut.update({"look": "yes", "expected": (dOut.get("expected", "") + "; " if dOut.get("expected") else "")
                         + "only %d%% of what %s said was heard" % (int(nShare * 100), sApp)})
    # THE COMMAND THAT RAN IS THE COMMAND ASKED FOR (5 December 2026). A Homer app says a command's name as it runs it.
    # exploreUi asked for Compare Database through the Alternate Menu, and DbDo said "Field Statistics": the menu's
    # filter had not found the asked-for item, and Enter ran whichever was selected. The try was judged "opened Field
    # Statistics" and passed. When the app's first words are another command's name, the try ran the wrong command.
    sFirstSaid = dOut.get("said", "").split("|")[0].strip().lower()
    sAsked = dCommand.get("name", "").lower()
    if sFirstSaid and sFirstSaid in setCommandNames and sFirstSaid != sAsked and not sAsked.endswith(" " + sFirstSaid):
        dOut.update({"look": "yes", "expected": (dOut.get("expected", "") + "; " if dOut.get("expected") else "")
                     + "%s ran %s instead" % (sApp, dOut["said"].split("|")[0].strip())})
    # NOT RESPONDING IS A FINDING (5 December 2026). DbDo's Field Statistics, tried on a 113,000-record table, left
    # Windows calling DbDo "Not Responding" -- the focus after the try said so -- and the try was judged fine because
    # DbDo had spoken first. The window it was computing then opened during the next command's try, Window Toggle, and
    # was counted as that command's doing. A command that freezes the app is worth a look, whatever it said.
    if "(not responding)" in (dOut.get("focus", "") + " " + dStep.get("titleAfter", "")).lower():
        dOut.update({"look": "yes", "expected": (dOut.get("expected", "") + "; " if dOut.get("expected") else "")
                     + "%s was not responding after the key" % sApp})
    # ESCAPE CAME BACK, OR DID NOT: the last step of the walk.
    if len(lSteps) >= iTotalSteps:
        dLast = lSteps[iTotalSteps - 1]
        sExeLast = dLast.get("exeAfter", "").lower()
        if dLast.get("titleAfter", "") == sMain: dOut["escape"] = "back in the main window"
        elif sExeLast and sExeLast != (sApp + ".exe").lower() and sExeLast in setBefore:
            dOut["escape"] = "not judged: %s, already running, came to the front" % (dLast.get("titleAfter", "") or sExeLast)
        else:
            dOut.update({"escape": "Escape left %s in front" % (dLast.get("titleAfter", "") or "an untitled window"), "look": "yes"})
    elif dStopped:
        dOut["escape"] = "not reached: the walk stopped at step %s" % dStopped.get("step", "?")
    return dOut


def expectedResults(dCommand):
    """What a command's name and description promise: a list of acceptable results, or [] when they promise nothing a
    try can check."""
    sName, sDesc = dCommand.get("name", ""), (dCommand.get("desc", "") or "").strip()
    if re.match(r"(?i)^say\b", sName): return ["spoke", "reader only"]
    if re.match(r"(?i)^(list|open|choose|pick)\b", sDesc) and not re.search(r"(?i)\b(in your browser|in the browser|in the default)\b", sDesc):
        return ["window", "question"]
    return []


def wordShare(sSaid, sHeard):
    """The share of the app's words, three letters or longer and not numbers, that the recognizer wrote down."""
    lsSaid = [w for w in re.findall(r"[a-z]{3,}", (sSaid or "").lower())]
    if not lsSaid: return 1.0
    setHeard = set(re.findall(r"[a-z]{3,}", (sHeard or "").lower()))
    return sum(1 for w in lsSaid if w in setHeard) / float(len(lsSaid))


def tryCommand(sProject, sApp, sExe, sRecordWalk, dCommand, iIndex):
    """Plays one command in a fresh copy of the build. Answers (judgement dictionary, results dictionary)."""
    sLogs = os.path.join(sProject, "logs")
    sBase = "%s-exploreUi-%s-%d" % (sApp, sStamp, iIndex)
    sWalk = os.path.join(sLogs, sBase + ".inix")
    sJson = os.path.join(sLogs, sBase + ".json")
    iCommandSteps, iTotalSteps = walkFor(dCommand, sApp, sWalk)
    setBefore = set()
    try:
        import runMacro
        setBefore = set(runMacro.processNames())
    except Exception as oError:
        logLine("the running programs could not be read before the try: %s" % oError)
    lCommand = [sys.executable, sRecordWalk, "--walk", sWalk, "--app", sApp, "--exe", sExe, "--results", sJson, "--sandbox", runMacro.sandboxFor(sProject, sApp)]
    logLine("try %d: %s (key %s, %s, toggle %s); run %s" % (iIndex, dCommand["name"], dCommand["key"] or "Alternate Menu",
            countNoun(iTotalSteps, "step"), isToggle(dCommand), subprocess.list2cmdline(lCommand)))
    try:
        iCode = subprocess.call(lCommand, cwd=sProject, timeout=iWalkTimeout)
    except subprocess.TimeoutExpired:
        logLine("recordWalk still running after %d s; stopped" % iWalkTimeout); iCode = -1
    logLine("recordWalk exit code %d" % iCode)
    dResults = {}
    if os.path.isfile(sJson):
        with open(sJson, encoding="utf-8") as fIn: dResults = json.load(fIn)
    else:
        logLine("no results file at " + sJson)
    dJudged = judge(dResults, iCommandSteps, iTotalSteps, sApp, dCommand, setBefore) if dResults else \
        {"result": "not played", "look": "yes", "said": "", "heard": "", "window": "", "focus": "", "escape": "", "closing": "", "learnedSkip": ""}
    if appRunning(sApp):
        dJudged["closing"] = "would not close at the end; ended"
        endApp(sApp)
    dJudged["report"] = os.path.basename(dResults.get("report", "")) if dResults else ""
    dJudged["identity"] = dResults.get("identity", "") if dResults else ""
    for sField in ("result", "expected", "heardShare", "said", "heard", "window", "focus", "escape", "closing", "look", "learnedSkip"):
        logLine("  %s: %s" % (sField, dJudged.get(sField, "")))
    return dJudged, dResults


# ---- the whole run ----

def explore(sProject, fnLog=None, fnSay=None, iCount=None, bList=False):
    """Tidy's entry: tries the next commands, keeps what came of each, and answers one-line results. Never raises."""
    global fnOuterLog, fnOuterSay, sLogPath
    fnOuterLog, fnOuterSay = fnLog, fnSay
    lsDone = []
    try:
        sApp = os.path.basename(os.path.normpath(sProject))
        os.makedirs(os.path.join(sProject, "logs"), exist_ok=True)
        sLogPath = os.path.join(sProject, "logs", sApp + "-exploreUi-" + sStamp + ".log")
        logLine("exploreUi: %s; Python %s; %s; cwd %s; command line %s" % (os.path.abspath(__file__), sys.version.split()[0], platform.platform(), os.getcwd(), " ".join(sys.argv)))
        if sScriptDir not in sys.path: sys.path.insert(0, sScriptDir)
        import runMacro
        if iCount is None:
            try: iCount = max(0, int(os.environ.get("HomerExplore", "") or iDefaultCount))
            except ValueError: iCount = iDefaultCount
        logLine("settings: project %s; app %s; count %d; list only %s; HomerLive %r" % (sProject, sApp, iCount, bList, os.environ.get("HomerLive", "")))
        sKeyFile = runMacro.keyFileOf(sProject, sApp)
        if not sKeyFile:
            logLine("no key file with a [Hotkeys] section, so there is nothing to explore"); return lsDone
        lCommands = readCommands(sKeyFile)
        setCommandNames.clear()
        setCommandNames.update(d["name"].lower() for d in lCommands if d.get("name"))
        sLedger = ledgerPath(sProject, sApp)
        dLedger = readLedger(sLedger)
        repairLedger(dLedger)
        # A NEW FEATURE: a command the ledger has never seen, when the ledger knew the app before (a first exploration
        # finds every command new, which says nothing).
        lsNewCommands = [d["name"] for d in lCommands if d["name"] not in dLedger] if len(dLedger) > 1 else []
        if lsNewCommands: logLine("new in the key file since the last exploration: " + ", ".join(lsNewCommands))
        dApp = dLedger.setdefault(sAppSection, {})
        sTemplate, lsTemplates = scratchPlan(sProject, sApp, dApp)
        if sTemplate: logLine("scratch this build: %s, next in turn among %s" % (sTemplate, ", ".join(lsTemplates)))
        refreshRules(dLedger, lCommands, sApp, bool(sTemplate))
        dApp["format"] = str(iLedgerFormat)
        # NO WINDOW OF ITS OWN (3 December 2026): HomerView.exe opens none -- it works through Edge -- so no key can be
        # pressed in it, and both of its first tries were "not played". That is kept, and the app is not explored
        # again for 30 days, after which one try checks whether it has a window by then.
        if dApp.get("nowindow", "") == "yes" and not bList:
            try: oSince = datetime.datetime.strptime(dApp.get("since", ""), "%Y-%m-%d")
            except ValueError: oSince = datetime.datetime.min
            if (datetime.datetime.now() - oSince).days < 30:
                logLine("%s has no window of its own (found %s), so its commands are not explored" % (sApp, dApp.get("since", "")))
                writeLedger(sLedger, sApp, dLedger, lCommands)
                return lsDone
        # NOTHING NEW TO FIND WHEN NO CODE CHANGED (5 December 2026, Jamal: "fingerprint the code base, so if no code
        # has changed, there is no need to open the window at all"). The app's code and settings, and the kit's version,
        # are fingerprinted before anything opens; when they match the last exploration, nothing is opened.
        import fingerprint
        oCache = fingerprint.Cache(sProject, fnLog=logLine)
        sCodePrint, iCodeFiles = fingerprint.codeFingerprint(oCache, sProject, os.path.dirname(sScriptDir))
        logLine("code fingerprint %s over %d files; last exploration %s" % (sCodePrint[:16], iCodeFiles, dApp.get("codeprint", "none")[:16]))
        if not bList and dApp.get("codeprint", "") == sCodePrint:
            logLine("no code has changed since the last exploration (%s), so %s is not opened" % (dApp.get("explored", "an earlier build"), sApp))
            sayLine("%s's code is unchanged since its last exploration, so no commands are tried." % sApp)
            writeLedger(sLedger, sApp, dLedger, lCommands)
            return lsDone
        writeLedger(sLedger, sApp, dLedger, lCommands)
        sExe = os.path.join(sProject, "exec", sApp + ".exe")
        sVersion = ""
        try:
            with open(os.path.join(sProject, "version.txt"), encoding="utf-8-sig") as fIn: sVersion = fIn.read().strip()
        except OSError: pass
        sSeed = "%s %s %s" % (sApp, sVersion, datetime.datetime.now().isoformat(timespec="minutes"))
        lsRound = [s for s in dApp.get("familiesdone", "").split(",") if s]
        sFamily, sFamilyWhy = chooseFamily(lCommands, dLedger, sSeed, dApp.get("lastfamily", ""), lsRound, lsNewCommands)
        dFamilies = familyMap(lCommands, dLedger)
        lFamily = [d for d in lCommands if dFamilies.get(d["name"]) == sFamily] if sFamily else []
        logLine("family this build: %s, %s (%s); last build's: %s; done this round: %s" % (sFamily or "none", sFamilyWhy, countNoun(len(lFamily), "command"),
                dApp.get("lastfamily", "") or "none", ", ".join(lsRound) or "none"))
        # ONLY THE FAMILY (kit 1.437.0): a small family is tried whole and alone, so what is heard can be judged together;
        # the rest of the app waits for its own family's turn.
        lChosen = chooseCommands(lFamily, dLedger, iCount, sSeed)
        logLine("%s in the key file; chosen: %s" % (countNoun(len(lCommands), "command"), "; ".join("%s (%s)" % (d["name"], s) for d, s in lChosen) or "none"))
        if bList:
            sayLine(coverage(lCommands, dLedger, sApp))
            for dCommand, sWhy in lChosen: sayLine("Next: %s, %s -- %s." % (dCommand["name"], dCommand["key"] or "through the Alternate Menu", sWhy))
            return lsDone
        if iCount == 0 or not lChosen: return lsDone
        if os.name != "nt":
            logLine("not Windows, so nothing is pressed"); return lsDone
        if os.environ.get("HomerLive", "") == "0":
            logLine("HomerLive=0, so nothing is pressed"); return lsDone
        if not os.path.isfile(sExe):
            logLine("no build at %s, so nothing is pressed" % sExe); return lsDone
        if runMacro.appIsOpen(sApp):
            sayLine("%s is open, so exploring its commands waits for a tidy when it is closed." % sApp); return lsDone
        if not runMacro.readerRunning():
            sayLine("No screen reader is running, so exploring %s's commands waits for a tidy with JAWS or NVDA running." % sApp); return lsDone
        sRecordWalk = runMacro.findRecordWalk(sProject)
        if not sRecordWalk:
            logLine("recordWalk not found, so nothing is pressed"); return lsDone
        sayLine("Exploring %s: %s will open %s, each tried once in a fresh copy. Keep your hands off the keyboard." % (
            countNoun(len(lChosen), "command"), sApp, "once" if len(lChosen) == 1 else ("twice" if len(lChosen) == 2 else "%d times" % len(lChosen))))
        global sScratchOpen
        sScratchOpen, binSettings = "", None
        sSettings = os.path.join(os.environ.get("LOCALAPPDATA", ""), sApp, sApp + ".inix")
        if sTemplate:
            try:
                sScratchOpen = makeScratch(sProject, sApp, sTemplate)
                dApp["scratchlast"] = sTemplate
                if os.path.isfile(sSettings):
                    with open(sSettings, "rb") as fIn: binSettings = fIn.read()
                    logLine("settings file saved before exploring: %s (%d bytes)" % (sSettings, len(binSettings)))
            except Exception:
                logLine("scratch copy failed, so the tries open what the app last had open, with its data rules: " + traceback.format_exc())
                sScratchOpen = ""
                refreshRules(dLedger, lCommands, sApp, False)
                lChosen = [(d, s) for d, s in lChosen if dLedger.get(d["name"], {}).get("skip", "no") != "yes"]
        lsReport = []
        setGood = set(["spoke", "window", "question"])
        for iIndex, (dCommand, sWhy) in enumerate(lChosen, 1):
            sayLine("Trying %s, %s." % (dCommand["name"], dCommand["key"] or "through the Alternate Menu"))
            dEntry = dLedger.setdefault(dCommand["name"], {})
            dBefore = dict(dEntry)
            try:
                dJudged, dResults = tryCommand(sProject, sApp, sExe, sRecordWalk, dCommand, iIndex)
            except Exception:
                logLine("the try stopped on an error: " + traceback.format_exc())
                dJudged = {"result": "not played", "look": "no", "learnedSkip": "", "report": ""}
            sNow = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            # NOT PLAYED OR INTERRUPTED TEACHES NOTHING ABOUT THE COMMAND: no try is counted, the command keeps its place
            # in the queue, and the rest of this run waits for the next tidy.
            if dJudged.get("result") in ("not played", "interrupted"):
                if dJudged.get("notPlayed") == "no window":
                    dApp.update({"nowindow": "yes", "since": datetime.date.today().isoformat(),
                                 "why": "%s.exe showed no window of its own, so no key could be pressed in it" % sApp})
                    sLine = "%s has no window of its own, so its commands are not explored; noted in the ledger" % sApp
                elif dJudged.get("result") == "interrupted":
                    dEntry["note"] = "interrupted %s: %s came to the front" % (sNow, dJudged.get("window", "another program"))
                    sLine = "%s (%s): interrupted, since %s came to the front; it is tried again later" % (dCommand["name"], dCommand["key"] or "Alternate Menu", dJudged.get("window", "another program"))
                else:
                    dEntry["note"] = "not played %s: %s" % (sNow, dJudged.get("notPlayed", "") or "recordWalk gave no results")
                    sLine = "%s (%s): not played; it is tried again later" % (dCommand["name"], dCommand["key"] or "Alternate Menu")
                lsDone.append("explored " + sLine)
                writeLedger(sLedger, sApp, dLedger, lCommands)
                sayLine(sLine[:1].upper() + sLine[1:] + ". The rest waits for the next tidy.")
                break
            oVersion = re.search(r"version (\S+?),", dJudged.get("identity", ""))
            lsChanged = []
            if tries(dBefore) > 0:
                if dBefore.get("result", "") != dJudged.get("result", ""): lsChanged.append("result was %s" % (dBefore.get("result", "") or "none"))
                # WHAT IS SAID DEPENDS ON THE DATABASE (kit 1.465.0, 13 December 2026). Since kit 1.460.0 each build
                # explores a different template, so DbDo's Say Invoke Script said Accommodation-Requests.sql in one and
                # Emergency-Contacts.sql in the next -- the first script of each database -- and was flagged NEEDS A LOOK
                # though nothing in DbDo had changed. Words are compared only between tries on the same database; on
                # another, a different answer is the data speaking, and the log says so.
                sScratchNow = sTemplate if sScratchOpen else ""
                if firstWords(dBefore.get("said", "")) != firstWords(dJudged.get("said", "")):
                    if dBefore.get("scratch", "") == sScratchNow:
                        lsChanged.append("said was \"%s\"" % (dBefore.get("said", "")[:80] or "nothing"))
                    else:
                        logLine("%s: said \"%s\" where it said \"%s\", but that try was on %s and this one on %s, so the words are not compared"
                                % (dCommand["name"], dJudged.get("said", "")[:80], dBefore.get("said", "")[:80],
                                   dBefore.get("scratch", "") or "an earlier database", sScratchNow or "the database the app last had open"))
            dEntry.update({"tries": str(tries(dBefore) + 1), "first": dBefore.get("first", "") or sNow, "last": sNow,
                           "version": oVersion.group(1) if oVersion else sVersion, "result": dJudged.get("result", ""),
                           "said": dJudged.get("said", "")[:300], "heard": dJudged.get("heard", "")[:300], "window": dJudged.get("window", ""),
                           "focus": dJudged.get("focus", "")[:200], "escape": dJudged.get("escape", ""), "closing": dJudged.get("closing", ""),
                           "changed": "; ".join(lsChanged), "look": dJudged.get("look", "no"), "report": dJudged.get("report", ""),
                           "expected": dJudged.get("expected", ""), "heardshare": dJudged.get("heardShare", ""), "family": dFamilies.get(dCommand["name"], familyOf(dCommand)),
                           "scratch": sTemplate if sScratchOpen else ""})
            # A CHANGE FOR THE BETTER IS NOT A WORRY (3 December 2026): silent last time and spoke now is a fix, noted
            # in changed= and not flagged; a command that spoke before and now says something else, or no longer
            # speaks, is flagged for a person's ear.
            bBetter = dBefore.get("result", "") not in setGood and dJudged.get("result", "") in setGood
            if lsChanged and not bBetter: dEntry["look"] = "yes"
            if dJudged.get("learnedSkip"):
                dEntry.update({"skip": "yes", "by": "learned", "why": dJudged["learnedSkip"]})
            dEntry.pop("note", None)
            for sField in ("nowindow", "since", "why"): dApp.pop(sField, None)
            sLine = "%s (%s): %s%s" % (dCommand["name"], dCommand["key"] or "Alternate Menu", describe(dEntry), "; NEEDS A LOOK" if dEntry["look"] == "yes" else "")
            lsDone.append("explored " + sLine)
            lsReport.append((dCommand, sWhy, dict(dEntry)))
            writeLedger(sLedger, sApp, dLedger, lCommands)
            sayLine(sLine + ".")
        if binSettings is not None:
            if appRunning(sApp): endApp(sApp)
            try:
                with open(sSettings, "wb") as fOut: fOut.write(binSettings)
                logLine("settings file put back as it was before exploring: %s" % sSettings)
            except OSError as oError:
                logLine("settings file could not be put back: %s" % oError)
        # THE CODE THIS EXPLORATION HEARD, AND ITS FAMILY, so the next build knows whether anything is new and which
        # family not to repeat. Kept only when something was tried: an interrupted run leaves them as they were.
        if lsReport:
            if sFamily and sFamily not in lsRound: lsRound.append(sFamily)
            dApp.update({"codeprint": sCodePrint, "explored": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "lastfamily": sFamily,
                         "familiesdone": ",".join(lsRound)})
            # THE FAMILY JUDGED TOGETHER (kit 1.437.0): each finding is said, logged, kept in the ledger and reported.
            lsFindings = familyFindings([(d, e) for d, _, e in lsReport], sApp)
            for sFinding in lsFindings:
                logLine("FAMILY FINDING: " + sFinding)
                sayLine("Finding: " + sFinding + ".")
                for d, _, e in lsReport:
                    if sFinding.startswith(d["name"] + " "):
                        dLedger[d["name"]]["look"] = "yes"
                        dLedger[d["name"]]["finding"] = sFinding
            dApp["lastfindings"] = " | ".join(lsFindings) or "none"
            if not lsFindings: sayLine("%s family answered as the Homer rules for keys expect." % sentenceStart(familyLabel(sFamily)))
            writeLedger(sLedger, sApp, dLedger, lCommands)
        sReport = writeReport(sProject, sApp, lsReport, lCommands, dLedger, sLedger, sFamily, sFamilyWhy, dApp.get("lastfindings", ""))
        sayLine("The explore report is %s; what was learned is kept in %s." % (os.path.basename(sReport), os.path.relpath(sLedger, sProject)))
    except Exception:
        logLine("exploreUi stopped on an error: " + traceback.format_exc())
        lsDone.append("exploring the commands stopped on an error; logs\\%s says why" % os.path.basename(sLogPath))
    return lsDone


def describe(dEntry):
    sResult = dEntry.get("result", "")
    if sResult == "spoke": sText = "spoke \"%s\"" % dEntry.get("said", "")[:100]
    elif sResult == "window": sText = "opened %s" % (dEntry.get("window", "") or "a window")
    elif sResult == "question": sText = "asked a question in %s, answered No" % (dEntry.get("window", "") or "a window")
    elif sResult == "reader only": sText = "the app logged nothing; the reader said \"%s\"" % dEntry.get("heard", "")[:100]
    elif sResult == "left the app": sText = "brought another program to the front (%s), so it is never pressed again" % dEntry.get("window", "")
    elif sResult == "closed": sText = "the app closed, so it is never pressed again"
    else: sText = sResult or "no result"
    if dEntry.get("escape", "") and dEntry["escape"] != "back in the main window": sText += "; " + dEntry["escape"]
    if dEntry.get("closing", ""): sText += "; it " + dEntry["closing"]
    if dEntry.get("changed", ""): sText += "; changed since its last try: " + dEntry["changed"]
    if dEntry.get("expected", ""): sText += "; " + dEntry["expected"]
    return sText


def coverage(lCommands, dLedger, sApp):
    iTried = len([d for d in lCommands if tries(dLedger.get(d["name"], {})) > 0])
    iSkipped = len([d for d in lCommands if dLedger.get(d["name"], {}).get("skip", "") == "yes" and tries(dLedger.get(d["name"], {})) == 0])
    iLook = len([d for d in lCommands if dLedger.get(d["name"], {}).get("look", "") == "yes"])
    iLeft = len(lCommands) - iTried - iSkipped
    return "%s: %d of %s tried, %d never pressed as unsafe, %d still to try; %s." % (
        sApp, iTried, countNoun(len(lCommands), "command"), iSkipped, max(0, iLeft), countNoun(iLook, "needs a look", "need a look"))


def ledgerSummary(sProject):
    """For HomerReport (3 December 2026): {tried, unsafe, left, total, look, lookNames, text} from the app's ledger
    alone, or None when it has none -- read, never written, so a report never changes what was learned."""
    sApp = os.path.basename(os.path.normpath(sProject))
    sPath = ledgerPath(sProject, sApp)
    if not os.path.isfile(sPath): return None
    dLedger = readLedger(sPath)
    dApp = dLedger.pop(sAppSection, {})
    if dApp.get("nowindow", "") == "yes":
        return {"tried": 0, "unsafe": 0, "left": 0, "total": len(dLedger), "look": 0, "lookNames": [],
                "text": "not explored: %s" % (dApp.get("why", "") or "it has no window of its own")}
    iTried = len([d for d in dLedger.values() if tries(d) > 0])
    iUnsafe = len([d for d in dLedger.values() if d.get("skip", "") == "yes" and tries(d) == 0])
    lsLook = [s for s, d in dLedger.items() if d.get("look", "") == "yes"]
    iLeft = max(0, len(dLedger) - iTried - iUnsafe)
    sLook = countNoun(len(lsLook), "needs a look", "need a look")
    if lsLook: sLook += " (" + ", ".join(lsLook[:6]) + (" and more" if len(lsLook) > 6 else "") + ")"
    return {"tried": iTried, "unsafe": iUnsafe, "left": iLeft, "total": len(dLedger), "look": len(lsLook), "lookNames": lsLook,
            "text": "%d of %s tried, %d never pressed as unsafe, %d still to try; %s" % (iTried, countNoun(len(dLedger), "command"), iUnsafe, iLeft, sLook)}


def writeReport(sProject, sApp, lTried, lCommands, dLedger, sLedger, sFamily="", sFamilyWhy="", sFindings=""):
    sPath = os.path.join(sProject, "logs", "%s-exploreUi-%s.md" % (sApp, sStamp))
    lsLines = ["# Exploring %s's commands" % sApp, "",
               "Written %s by the kit's exploreUi. Each build tries commands not tried before, in a fresh copy of the build, and keeps what each did in %s, so the next build tries others." % (
                   datetime.datetime.now().strftime("%d %B %Y at %H:%M"), os.path.relpath(sLedger, sProject)), "",
               "**" + coverage(lCommands, dLedger, sApp) + "**", "",
               "## The family this build", "",
               "- **Family:** %s" % (familyLabel(sFamily) if sFamily else "none"),
               "- **Why:** %s" % (sFamilyWhy or "none"),
               "- **Judged together:** %s" % ("; ".join(sFindings.split(" | ")) if sFindings and sFindings != "none" else "every member answered as the Homer rules for keys expect"), "",
               "## Tried this build", ""]
    for dCommand, sWhy, dEntry in lTried:
        lsLines += ["### %s" % dCommand["name"], "",
                    "- **Key:** %s" % (dCommand["key"] or "none; run through the Alternate Menu"),
                    "- **Why now:** %s" % sWhy,
                    "- **Description:** %s" % (dCommand["desc"] or "none"),
                    "- **Pressed:** %s, then Escape" % ("twice, as a toggle," if isToggle(dCommand) else "once"),
                    "- **Result:** %s" % describe(dEntry),
                    "- **%s said:** %s" % (sApp, dEntry.get("said", "") or "nothing in its speech log"),
                    "- **Heard:** %s" % (dEntry.get("heard", "") or "nothing written down"),
                    "- **Focus after:** %s" % (dEntry.get("focus", "") or "not read"),
                    "- **Needs a look:** %s" % ("yes" if dEntry.get("look") == "yes" else "no"),
                    "- **recordWalk's report:** %s" % (dEntry.get("report", "") or "none"), ""]
    lLook = [d for d in lCommands if dLedger.get(d["name"], {}).get("look", "") == "yes"]
    lsLines += ["## Needing a look, from every build so far", ""]
    lsLines += ["- **%s** -- %s" % (d["name"], describe(dLedger[d["name"]])) for d in lLook] or ["- none"]
    lsLines += ["", "## How to read this", "",
                "A result of spoke, window or question is what most commands should do. Silent means neither %s nor the reader said anything, which is worth a listen. A command that closed %s or brought another program forward is never pressed again; its section in the ledger says why. Set skip=no and by=hand there to try it again." % (sApp, sApp), ""]
    with open(sPath, "w", encoding="utf-8-sig", newline="\r\n") as fOut: fOut.write("\n".join(lsLines))
    return sPath


def projectHere():
    sHere = os.getcwd()
    for sDir in (sHere, os.path.dirname(sHere)):
        if os.path.isdir(os.path.join(sDir, "scripts")) and os.path.isdir(os.path.join(sDir, "configs")): return sDir
    return sHere


def main():
    oParser = argparse.ArgumentParser(description="Try an app's commands not tried before, and keep what each did.")
    oParser.add_argument("project", nargs="?", default="")
    oParser.add_argument("--count", type=int, default=None)
    oParser.add_argument("--list", action="store_true")
    oArgs = oParser.parse_args([s.lower() if s.startswith("--") else s for s in sys.argv[1:]])
    sProject = os.path.abspath(oArgs.project) if oArgs.project else projectHere()
    lsDone = explore(sProject, iCount=oArgs.count, bList=oArgs.list)
    for sDone in lsDone: print(sDone[:1].upper() + sDone[1:] + ".")
    if sLogPath: print("The log is " + sLogPath + ".")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, sScriptDir)
    sys.exit(main())
