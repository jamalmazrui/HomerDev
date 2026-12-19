r"""replyIssues.py -- post the issue replies Jamal approved in notes\IssueReplies.inix, and nothing else.

WHY (3 December 2026). HomerReport lists each Homer project's open and recent GitHub issues and keeps a draft reply to
each in notes\IssueReplies.inix. Jamal reads a draft, edits it if he likes, and sets approved=yes -- and close=yes when
the issue should be closed after the reply. This script posts exactly those, through the GitHub REST API with the gh
command logged in as Jamal, and records each one so it is never posted twice. Before posting, it reads the issue's
comments again: if someone has commented since the draft was written, the draft is marked stale, its approval is taken
back, and nothing is posted, so a reply never answers a conversation that has moved on.

REVIEW, ONE ISSUE AT A TIME (1.469.43, 19 December 2026). Jamal: replying on github.com with a screen reader is
"stressful, time consuming, and tedious", so he asked for a dialog that shows each draft in a box he can edit, and lets
him approve it or choose another action. With no argument, replyIssues now does that. Each issue waiting for his reply
opens a dialog of its own, oldest first, titled with its place in the queue ("2 of 7"), holding:

    Discussion   the issue and every comment, fetched fresh, read only
    Reply        the draft, ready to edit; empty when there is none, so he can write his own
    Close        whether to close the issue after the reply is posted

and four buttons. Post posts the reply as it stands, then closes the issue when Close is checked -- reading the
comments again first, so a newer comment stops it, as before. Later keeps any edit and moves on, posting nothing.
Ignore posts nothing and stops asking about the issue until someone comments again. Cancel stops the review; nothing
in the open dialog is kept. Later is the default, so Enter never posts by accident; Alt+P posts. The next dialog
starts with the result of the last one, and the last says how many were posted. Nothing is ever posted without Post.

Drafts Claude writes in a chat arrive as notes\IssueDrafts-<date>.inix and are taken into IssueReplies.inix first
(homerIssues.mergeDraftFiles). Every reply ends with the line saying AI helped draft it and Jamal reviewed it.

USAGE

    replyIssues          review each issue waiting for a reply, in a dialog, and post the ones chosen
    replyIssues --batch  post every reply already approved=yes in the file, with no dialog, as before
    replyIssues --list   say what --batch would post, and post nothing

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
    bBatch = bList or any(s.lower().lstrip("-/") == "batch" for s in lsArgs)
    logLine("settings: list only %s" % bList)
    sys.path.insert(0, sScriptDir)
    import homerIssues
    homerIssues.fnLog = logLine
    sPath = homerIssues.repliesPath(sKit)
    dAll = homerIssues.readReplies(sPath)
    logLine("drafts file %s: %d issues" % (sPath, len(dAll)))
    iTaken = homerIssues.mergeDraftFiles(sKit, dAll)
    if iTaken:
        homerIssues.writeReplies(sPath, dAll)
        say("%d %s from a chat taken into %s." % (iTaken, "draft" if iTaken == 1 else "drafts", os.path.basename(sPath)))
    if homerIssues.findGh() and homerIssues.settleRenamed(dAll): homerIssues.writeReplies(sPath, dAll)
    if not bBatch: return review(homerIssues, sPath, dAll)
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


def waiting(dAll):
    """The issues to review, oldest first: open, waiting for Jamal's reply, not posted, and not ignored since the
    latest comment."""
    lsKeys = []
    for sKey, dEntry in dAll.items():
        if dEntry.get("needsreply", "") != "yes" or dEntry.get("posted"): continue
        if dEntry.get("ignored") and dEntry.get("ignored") == dEntry.get("lastat", ""): continue
        lsKeys.append(sKey)
    return sorted(lsKeys, key=lambda s: dAll[s].get("opened", ""))


def review(homerIssues, sPath, dAll):
    lsKeys = waiting(dAll)
    logLine("review: %d issues waiting: %s" % (len(lsKeys), ", ".join(lsKeys)))
    if not lsKeys:
        say("No issue is waiting for your reply.")
        return 0
    sys.path.insert(0, os.path.join(sKit, "exec", "Python"))
    try:
        import lbcnet
        Homer = lbcnet.load()
    except Exception:
        logLine(traceback.format_exc())
        Homer = None
    if Homer is None:
        say("The review dialog could not start, because Homer.dll or pythonnet did not load; the log says why. Build HomerDev, then try again.")
        return 1
    if not homerIssues.findGh():
        lbcnet.message("The gh command was not found, so no reply can be posted. Install GitHub CLI and sign in with gh auth login.", "Reply to Issues", "ok", "warning")
        return 1
    iPosted, iLater, iIgnored = 0, 0, 0
    sLast = ""
    for iIndex, sKey in enumerate(lsKeys):
        dEntry = dAll[sKey]
        sTitle = "Reply to Issues, %d of %d" % (iIndex + 1, len(lsKeys))
        dlg = Homer.LbcDialog(sTitle, None)
        sIntro = (sLast + " " if sLast else "") + "%s: %s, waiting since %s." % (sKey, dEntry.get("title", ""), dEntry.get("opened", "")[:10])
        dlg.addLabel(sIntro)
        dlg.addBand()
        tbThread = dlg.addMemoBox("&Discussion:", homerIssues.threadText(dEntry), "The issue and its comments, newest last. Read only.")
        tbThread.ReadOnly = True
        dlg.addBand()
        sDraft = homerIssues.withFooter(dEntry.get("draft", "")) if dEntry.get("draft") else ""
        if dEntry.get("stale") == "yes": dlg.addLabel("Someone commented after this draft was written; read the discussion before posting.")
        dlg.addBand()
        tbReply = dlg.addMemoBox("&Reply:", sDraft.replace("\r\n", "\n").replace("\n", "\r\n"),
                                 "The reply, in Markdown, posted as you. Edit freely; the last line says AI helped draft it.")
        dlg.addBand()
        cbClose = dlg.addCheckBox("&Close the issue after posting", dEntry.get("close", "").lower() == "yes",
                                  "Checked, Post also closes the issue, as completed.")
        sButton = str(dlg.runWithButtons(lbcnet.strings(["&Post", "&Later", "&Ignore", "Cancel"]), True, "&Later") or "")
        sChoice = sButton.replace("&", "").lower()
        sText = str(tbReply.Text or "").replace("\r\n", "\n").strip()
        bClose = bool(cbClose.Checked)
        dlg.Dispose()
        logLine("%s: %s (close %s, %d characters)" % (sKey, sChoice or "cancel", bClose, len(sText)))
        if sChoice in ("", "cancel"):
            say("Review stopped at %s." % sKey)
            break
        if sText and sText != (dEntry.get("draft", "") or "").replace("\r\n", "\n").strip():
            dEntry["draft"] = sText
            dEntry["edited"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        dEntry["close"] = "yes" if bClose else "no"
        if sChoice == "post":
            if not sText:
                sLast = "%s: the reply was empty, so nothing was posted." % sKey
            else:
                dEntry["draft"] = homerIssues.withFooter(sText)
                dEntry["approved"] = "yes"
                try: sLast = homerIssues.postReply(sKey, dEntry, datetime.datetime.now()) + "."
                except Exception:
                    logLine("%s: %s" % (sKey, traceback.format_exc()))
                    sLast = "%s could not be posted; the log says why." % sKey
                if dEntry.get("posted"): iPosted += 1
        elif sChoice == "ignore":
            dEntry["ignored"] = dEntry.get("lastat", "") or "yes"
            iIgnored += 1
            sLast = "%s ignored until someone comments again." % sKey
        else:
            iLater += 1
            sLast = "%s kept for later." % sKey
        say(sLast)
        homerIssues.writeReplies(sPath, dAll)
    sDone = "%d %s posted, %d kept for later, %d ignored. The log is %s." % (iPosted, "reply" if iPosted == 1 else "replies", iLater, iIgnored, sLogPath)
    say(sDone)
    lbcnet.message(sDone, "Reply to Issues")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception:
        logLine("ERROR " + traceback.format_exc())
        print("replyIssues stopped on an error; the log has it: " + sLogPath)
        sys.exit(1)
