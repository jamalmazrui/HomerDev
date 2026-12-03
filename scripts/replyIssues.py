r"""replyIssues.py -- post the issue replies Jamal approved in notes\IssueReplies.inix, and nothing else.

WHY (3 December 2026). HomerReport lists each Homer project's open and recent GitHub issues and keeps a draft reply to
each in notes\IssueReplies.inix. Jamal reads a draft, edits it if he likes, and sets approved=yes -- and close=yes when
the issue should be closed after the reply. This script posts exactly those, through the GitHub REST API with the gh
command logged in as Jamal, and records each one so it is never posted twice. Before posting, it reads the issue's
comments again: if someone has commented since the draft was written, the draft is marked stale, its approval is taken
back, and nothing is posted, so a reply never answers a conversation that has moved on.

USAGE

    replyIssues          post every approved reply not yet posted, closing an issue where close=yes
    replyIssues --list   say what would be posted, and post nothing

Writes logs\HomerDev-replyIssues-<stamp>.log: the environment, the drafts file read, every gh call with its exit code,
and each result. The console says one line per reply.
"""

import datetime, os, platform, sys, traceback

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sKit = os.path.dirname(sScriptDir)
sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
sLogPath = ""


def logLine(sText):
    if not sLogPath: return
    with open(sLogPath, "a", encoding="utf-8") as fOut: fOut.write(datetime.datetime.now().strftime("%H:%M:%S  ") + sText + "\n")


def say(sText):
    logLine("SAY " + sText)
    print(sText, flush=True)


def main(lsArgs):
    global sLogPath
    os.makedirs(os.path.join(sKit, "logs"), exist_ok=True)
    sLogPath = os.path.join(sKit, "logs", "HomerDev-replyIssues-%s.log" % sStamp)
    logLine("replyIssues %s; Python %s on %s; kit %s; working folder %s; command line %s" % (
        os.path.abspath(__file__), platform.python_version(), platform.platform(), sKit, os.getcwd(), " ".join(sys.argv)))
    bList = any(s.lower().lstrip("-/") == "list" for s in lsArgs)
    logLine("settings: list only %s" % bList)
    sys.path.insert(0, sScriptDir)
    import homerIssues
    homerIssues.fnLog = logLine
    sPath = homerIssues.repliesPath(sKit)
    dAll = homerIssues.readReplies(sPath)
    logLine("drafts file %s: %d issues" % (sPath, len(dAll)))
    lsDue = [s for s, d in sorted(dAll.items()) if d.get("approved", "").lower() == "yes" and not d.get("posted")]
    lsStale = [s for s in lsDue if dAll[s].get("stale", "") == "yes"]
    lsDue = [s for s in lsDue if s not in lsStale]
    for sKey in lsStale: say("%s: approved, but its draft is stale, so it is not posted; read the newer comment, revise, and approve again." % sKey)
    if not lsDue:
        say("No approved reply is waiting to be posted. Approve one in %s by setting approved=yes." % sPath)
        return 0
    if bList:
        for sKey in lsDue: say("%s: would be posted%s." % (sKey, ", and the issue closed" if dAll[sKey].get("close", "").lower() == "yes" else ""))
        return 0
    if not homerIssues.findGh():
        say("The gh command was not found, so nothing was posted. Install GitHub CLI and sign in with gh auth login.")
        return 1
    iPosted, iFailed = 0, 0
    oNow = datetime.datetime.now()
    for sKey in lsDue:
        try:
            sLine = homerIssues.postReply(sKey, dAll[sKey], oNow)
        except Exception:
            logLine("%s: %s" % (sKey, traceback.format_exc()))
            sLine = "%s: could not be posted; the log says why" % sKey
        if dAll[sKey].get("posted"): iPosted += 1
        else: iFailed += 1
        say(sLine + ".")
        homerIssues.writeReplies(sPath, dAll)
    say("%d %s posted, %d not. The log is %s." % (iPosted, "reply" if iPosted == 1 else "replies", iFailed, sLogPath))
    return 0 if iFailed == 0 else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception:
        logLine("ERROR " + traceback.format_exc())
        print("replyIssues stopped on an error; the log has it: " + sLogPath)
        sys.exit(1)
