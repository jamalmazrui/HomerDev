r"""homerIssues.py -- the GitHub issues of the Homer projects, their draft replies, and the posting of approved ones.

WHY THIS EXISTS (3 December 2026)

Jamal asked that HomerReport summarize recent and open issues, propose a professional reply to each that says how the
issue was resolved or is being looked into, and let him approve replies that are then posted through the GitHub API.
HomerView had five open issues, the oldest from July, each fixed by 28 November and none answered. This module is the
shared part: HomerReport reads the issues and keeps the drafts; replyIssues posts what Jamal approved.

THE DRAFTS FILE. notes\IssueReplies.inix in the kit, never pushed: one section per issue, [Repo#Number], with the
issue's facts (written by HomerReport each run), the draft reply between backtick lines, and three lines that are
Jamal's alone: approved=yes to post it, close=yes to close the issue after posting, and nothing else is posted. A
draft written before the issue's latest comment is marked stale=yes, and its approval is taken back, so a reply is
never posted to a conversation that has moved on. A posted reply records posted= and postedUrl= and is never posted
again.

WHO WRITES A DRAFT. Jamal, or Claude in a chat he uploads the file to, or -- when Claude Code is installed -- Claude
Code in print mode, run by HomerReport for each issue that has none, with no tools, one turn and no saved session, so
it can only answer with text. Every draft says it was drafted with AI help and reviewed by Jamal, since he reviews and
approves each one before it is posted. GitHub's Community Code of Conduct asks those who post AI-generated content to
take personal responsibility for it, read and revise it, verify it, and not mislead anyone about whose answer it is;
approval and the closing line do those things. HomerIssueDrafts=N drafts at most N issues a run (default 5; 0, none).

GitHub is read and written through the gh command, logged in as Jamal, by its REST API only.
"""

import datetime, json, os, re, shutil, subprocess, tempfile, textwrap, traceback

iRecentDays = 30
iDefaultDrafts = 5
iGhTimeout = 60
iClaudeTimeout = 240
sFileName = "IssueReplies.inix"
sFooter = "This reply was drafted with help from Claude, an AI assistant, and reviewed by me before posting."
lsOwnFields = ["approved", "close"]

fnLog = None
sDraftProblem = ""   # why the last run drafted nothing it should have, for HomerReport to say (1.427.0)


def logLine(sText):
    if fnLog:
        try: fnLog("homerIssues: " + sText)
        except Exception: pass


# ---- GitHub through gh ----

def findGh():
    sGh = shutil.which("gh") or ""
    for sCandidate in (r"C:\Program Files\GitHub CLI\gh.exe", r"C:\bin\gh.exe", r"C:\bin\gh.cmd"):
        if not sGh and os.path.isfile(sCandidate): sGh = sCandidate
    return sGh


def gh(lsArgs, sInput=None):
    """(exit code, parsed JSON or None, text). Every call and its exit code go to the log."""
    sGh = findGh()
    if not sGh: return 1, None, "gh was not found"
    try:
        oDone = subprocess.run([sGh] + lsArgs, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=iGhTimeout, input=sInput)
    except Exception as oError:
        logLine("gh %s could not run: %s" % (" ".join(lsArgs), oError))
        return 1, None, str(oError)
    logLine("gh %s -> %d" % (" ".join(lsArgs), oDone.returncode))
    sOut = (oDone.stdout or "").strip()
    try: oJson = json.loads(sOut) if sOut else None
    except ValueError: oJson = None
    if oDone.returncode != 0: logLine("  " + ((oDone.stderr or "") + sOut).strip()[:400])
    return oDone.returncode, oJson, sOut or (oDone.stderr or "").strip()


def repoOf(sRoot, fnGit):
    """owner/repo from the project's origin remote on github.com, or ""."""
    sUrl = fnGit(sRoot, ["remote", "get-url", "origin"]) if os.path.isdir(os.path.join(sRoot, ".git")) else ""
    oMatch = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$", sUrl or "")
    return "%s/%s" % (oMatch.group(1), oMatch.group(2)) if oMatch else ""


def fetchIssues(sRepo, oNow):
    """([issue dictionaries], problem or ""): every open issue, and every issue updated in the last iRecentDays,
    each with its comments. Pull requests are left out."""
    sSince = (oNow - datetime.timedelta(days=iRecentDays)).strftime("%Y-%m-%dT%H:%M:%SZ")
    dById = {}
    # NO "&" ON THE COMMAND LINE (5 December 2026). gh on this computer is C:\bin\gh.cmd, a batch file, so Windows'
    # command processor read "issues?state=open&per_page=100" as two commands: "'per_page' is not recognized", gh
    # failed for every repository, and HomerReport said 0 issues open while EdSharp and extCheck each had one. The
    # query now goes as gh's own -f fields on a GET, which hold no character the command processor treats specially.
    for lsQuery in (["state=open", "per_page=100"], ["state=all", "per_page=100", "since=" + sSince]):
        lsFields = []
        for sField in lsQuery: lsFields += ["-f", sField]
        iCode, oJson, sText = gh(["api", "-X", "GET", "repos/%s/issues" % sRepo] + lsFields)
        if iCode != 0 or not isinstance(oJson, list):
            return [], (sText or "gh failed")[:200]
        for dRaw in oJson:
            if "pull_request" not in dRaw: dById[dRaw["number"]] = dRaw
    lIssues = []
    sOwner = sRepo.split("/")[0].lower()
    # A RENAMED REPOSITORY (1.427.0, 9 December 2026). C:\HomerDescribe's remote is still jamalmazrui/HomerDescribe,
    # which GitHub now answers as jamalmazrui/HomerScribe, so HomerReport listed one issue twice and counted 12 for 11.
    # Each issue now carries the repository its own address names, and HomerReport keeps one copy of each address.
    for iNumber in sorted(dById):
        dRaw = dById[iNumber]
        lComments = []
        if dRaw.get("comments", 0):
            iCode, oJson, sText = gh(["api", "-X", "GET", "repos/%s/issues/%d/comments" % (sRepo, iNumber), "-f", "per_page=100"])
            if iCode == 0 and isinstance(oJson, list): lComments = oJson
        sLastBy = lComments[-1]["user"]["login"] if lComments else dRaw["user"]["login"]
        oHome = re.match(r"https://github\.com/([^/]+/[^/]+)/issues/", dRaw.get("html_url", ""))
        sHome = oHome.group(1) if oHome else sRepo
        if sHome.lower() != sRepo.lower(): logLine("%s#%d is answered by %s, its new name" % (sRepo, iNumber, sHome))
        lIssues.append({
            "repo": sHome, "askedAs": sRepo, "number": iNumber, "title": dRaw.get("title", ""), "url": dRaw.get("html_url", ""),
            "state": dRaw.get("state", ""), "by": dRaw["user"]["login"], "opened": dRaw.get("created_at", ""),
            "updated": dRaw.get("updated_at", ""), "closed": dRaw.get("closed_at") or "", "body": dRaw.get("body") or "",
            "comments": [{"by": c["user"]["login"], "at": c.get("created_at", ""), "body": c.get("body") or ""} for c in lComments],
            "lastBy": sLastBy, "lastAt": lComments[-1]["created_at"] if lComments else dRaw.get("created_at", ""),
            "needsReply": dRaw.get("state") == "open" and sLastBy.lower() != sOwner})
    return lIssues, ""


def summaryOf(sText, iChars=260):
    """The first words of an issue's text, without code blocks, tracebacks or markup, ending at a sentence."""
    sText = re.sub(r"(?s)```.*?```", " ", sText or "")
    # A PICTURE IS NAMED, NOT SPELLED OUT (1.427.0): PDF2TXT issue 1's screenshot came out as "!image(https://...png)".
    sText = re.sub(r"!\[[^\]]*\]\([^)]*\)|<img\b[^>]*>", " (a picture) ", sText, flags=re.I)
    sText = "\n".join(s for s in sText.splitlines() if not re.match(r"\s*(File \"|Traceback|\^|    )", s))
    sText = re.sub(r"[#*_>`\[\]]", "", re.sub(r"\s+", " ", sText)).strip()
    if len(sText) <= iChars: return sText
    sCut = sText[:iChars]
    iEnd = max(sCut.rfind(". "), sCut.rfind("? "), sCut.rfind("! "))
    return (sCut[:iEnd + 1] if iEnd > 80 else sCut.rsplit(" ", 1)[0] + " ...").strip()


# ---- the drafts file ----

def repliesPath(sKit):
    return os.path.join(sKit, "notes", sFileName)


def readReplies(sPath):
    """{key: {field: value}}; a value written as field=` ... ` over several lines keeps its lines."""
    dAll, sKey, sFence, lsFence = {}, "", "", []
    if not os.path.isfile(sPath): return dAll
    with open(sPath, encoding="utf-8-sig", errors="replace") as fIn: lsLines = fIn.read().splitlines()
    for sRaw in lsLines:
        if sFence:
            if sRaw.strip() == "`":
                dAll[sKey][sFence] = "\n".join(lsFence).strip("\n"); sFence, lsFence = "", []
            else: lsFence.append(sRaw)
            continue
        sLine = sRaw.strip()
        if not sLine or sLine.startswith(";"): continue
        if sLine.startswith("[") and sLine.endswith("]"):
            sKey = sLine[1:-1].strip(); dAll.setdefault(sKey, {}); continue
        if sKey and "=" in sLine:
            sField, sValue = [s.strip() for s in sLine.split("=", 1)]
            if sValue == "`": sFence = sField.lower(); continue
            dAll[sKey][sField.lower()] = sValue
    return dAll


lsOrder = ["repo", "number", "title", "url", "state", "by", "opened", "updated", "lastby", "lastat", "comments", "needsreply",
             "summary", "drafter", "drafted", "edited", "stale", "approved", "ignored", "close", "posted", "postedurl", "closedbyreply", "draft"]


def writeReplies(sPath, dAll):
    lsLines = ["; IssueReplies.inix -- the Homer projects' GitHub issues and a draft reply to each. HomerReport writes the facts.",
               "; To post a reply: read and edit its draft, then set approved=yes; set close=yes too to close the issue after it.",
               "; Then run scripts\\replyIssues. A draft older than the issue's latest comment is stale and is not posted.", ""]
    for sKey in sorted(dAll, key=lambda s: (s.split("#")[0].lower(), int(s.split("#")[1]) if "#" in s and s.split("#")[1].isdigit() else 0)):
        dEntry = dAll[sKey]
        lsLines.append("[%s]" % sKey)
        for sField in lsOrder + sorted(s for s in dEntry if s not in lsOrder):
            sValue = str(dEntry.get(sField, "") or "")
            if not sValue: continue
            if "\n" in sValue or sField == "draft": lsLines += ["%s=`" % sField] + sValue.splitlines() + ["`"]
            else: lsLines.append("%s=%s" % (sField, sValue))
        lsLines.append("")
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    with open(sPath, "w", encoding="utf-8-sig", newline="\r\n") as fOut: fOut.write("\n".join(lsLines))


def foldRenamed(dAll, sOldKey, sNewKey):
    """ONE ENTRY PER ISSUE AFTER A RENAME (1.469.44, 19 December 2026). IssueReplies.inix still held HomerDescribe#1
    from before the repository became HomerScribe, beside HomerScribe#1, the same issue. replyIssues offered both,
    and posting to the old name failed with GitHub's 307, "Moved Permanently", since gh follows a redirect only for
    a read. The old entry's draft and Jamal's own lines go to the new key where it has none, and the old key goes."""
    if sOldKey == sNewKey or sOldKey not in dAll: return False
    dOld, dNew = dAll.pop(sOldKey), dAll.setdefault(sNewKey, {})
    for sField in ("draft", "drafter", "drafted", "edited", "approved", "ignored", "close", "posted", "postedurl"):
        if dOld.get(sField) and not dNew.get(sField): dNew[sField] = dOld[sField]
    logLine("%s is the same issue as %s, under the repository's new name; folded into it" % (sOldKey, sNewKey))
    return True


dRepoNames = {}


def currentRepo(sRepo):
    """owner/repo as GitHub names it now: a read of a renamed repository is redirected, and its full_name is the new
    name. Asked once per repository a run; the name given when GitHub cannot be reached."""
    if not sRepo: return sRepo
    if sRepo.lower() not in dRepoNames:
        iCode, oJson, sText = gh(["api", "-X", "GET", "repos/%s" % sRepo])
        dRepoNames[sRepo.lower()] = oJson.get("full_name", sRepo) if iCode == 0 and isinstance(oJson, dict) else sRepo
    return dRepoNames[sRepo.lower()]


def settleRenamed(dAll):
    """Folds every entry kept under a repository's old name into its new name. Answers how many were folded."""
    iFolded = 0
    for sKey in list(dAll):
        dEntry = dAll.get(sKey)
        if dEntry is None or dEntry.get("posted"): continue
        sRepo, sNumber = dEntry.get("repo", ""), dEntry.get("number", "")
        if not sRepo or not sNumber.isdigit(): continue
        sNow = currentRepo(sRepo)
        if sNow.lower() == sRepo.lower(): continue
        sNewKey = "%s#%s" % (sNow.split("/")[1], sNumber)
        if sNewKey in dAll:
            foldRenamed(dAll, sKey, sNewKey)
        else:
            dAll[sNewKey] = dAll.pop(sKey)
            logLine("%s is now %s, the repository's new name" % (sKey, sNewKey))
        dAll[sNewKey]["repo"] = sNow
        iFolded += 1
    return iFolded


def mergeIssues(dAll, lIssues):
    """Brings each issue's facts up to date, keeping its draft and Jamal's own lines. A draft written before the
    issue's latest comment becomes stale, and its approval is taken back."""
    for dIssue in lIssues:
        sKey = "%s#%d" % (dIssue["repo"].split("/")[1], dIssue["number"])
        if dIssue.get("askedAs") and dIssue["askedAs"].lower() != dIssue["repo"].lower():
            foldRenamed(dAll, "%s#%d" % (dIssue["askedAs"].split("/")[1], dIssue["number"]), sKey)
        dEntry = dAll.setdefault(sKey, {})
        dEntry.update({"repo": dIssue["repo"], "number": str(dIssue["number"]), "title": dIssue["title"], "url": dIssue["url"],
                       "state": dIssue["state"], "by": dIssue["by"], "opened": dIssue["opened"], "updated": dIssue["updated"],
                       "lastby": dIssue["lastBy"], "lastat": dIssue["lastAt"], "comments": str(len(dIssue["comments"])),
                       "needsreply": "yes" if dIssue["needsReply"] else "no", "summary": summaryOf(dIssue["body"])})
        if dEntry.get("draft") and not dEntry.get("posted") and dEntry.get("drafted", "") and dIssue["lastAt"] > dEntry["drafted"] and dIssue["lastBy"].lower() != dIssue["repo"].split("/")[0].lower():
            if dEntry.get("stale") != "yes": logLine("%s: a comment came after its draft; marked stale" % sKey)
            dEntry["stale"] = "yes"
            if dEntry.get("approved") == "yes": dEntry["approved"] = "no (taken back: a newer comment came after the draft)"
    return dAll


# ---- drafting with Claude Code ----

def findClaude():
    sClaude = shutil.which("claude") or ""
    for sCandidate in (os.path.expandvars(r"%USERPROFILE%\.local\bin\claude.exe"), os.path.expandvars(r"%APPDATA%\npm\claude.cmd")):
        if not sClaude and os.path.isfile(sCandidate): sClaude = sCandidate
    return sClaude


def historyNotes(sRoot, iNumber):
    """The project's History lines that name this issue, with their version headings, newest first."""
    sPath = os.path.join(sRoot, "help", "History.md")
    if not os.path.isfile(sPath): return ""
    with open(sPath, encoding="utf-8-sig", errors="replace") as fIn: lsLines = fIn.read().splitlines()
    lsOut, sHead = [], ""
    for sLine in lsLines:
        if sLine.startswith("## "): sHead = sLine[3:].strip()
        elif re.search(r"\bissues? %d\b|#%d\b" % (iNumber, iNumber), sLine, re.I): lsOut.append("%s: %s" % (sHead, sLine.strip("- ").strip()))
    return "\n".join(lsOut[:6])


def draftPrompt(dIssue, sHistory, sLatest):
    lsThread = ["Issue #%d, \"%s\", opened %s by %s:" % (dIssue["number"], dIssue["title"], dIssue["opened"][:10], dIssue["by"]), dIssue["body"].strip()]
    for dComment in dIssue["comments"]: lsThread += ["", "Comment by %s on %s:" % (dComment["by"], dComment["at"][:10]), dComment["body"].strip()]
    return textwrap.dedent("""\
        You draft a reply that Jamal Mazrui, the maintainer of the GitHub repository %s, will review and post under his
        own name. Write only the reply's text, in Markdown, in Jamal's first person.

        Rules: professional, warm and informative; plain language; at most 160 words. Thank the reporter by their
        GitHub name, and anyone who added a useful diagnosis. Say plainly what was done. If the notes below show the
        issue was fixed, name the release, say what changed in one or two sentences, and ask the reporter to confirm
        with the current version. If they do not show a fix, say the issue is being looked into and ask for exactly the
        detail that would help. Never claim a fix, a test or a cause that the notes below do not support. No emoji, no
        headings, no promises of dates. End with the line "%s" on its own, after a blank line.

        The project's history lines that name this issue:
        %s

        The current release: %s

        The conversation so far:
        %s
        """) % (dIssue["repo"], sFooter, sHistory or "(none)", sLatest or "(unknown)", "\n".join(lsThread))


def draftReply(dIssue, sRoot, sLatest):
    """(draft text, drafter) from Claude Code in print mode, or ("", reason)."""
    sClaude = findClaude()
    if not sClaude: return "", "Claude Code was not found"
    sPrompt = draftPrompt(dIssue, historyNotes(sRoot, dIssue["number"]), sLatest)
    sEmpty = tempfile.mkdtemp(prefix="homerIssueDraft-")
    lsCommand = [sClaude, "-p", "--tools", "", "--max-turns", "1", "--no-session-persistence", "--output-format", "text"]
    try:
        oDone = subprocess.run(lsCommand, input=sPrompt, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               timeout=iClaudeTimeout, cwd=sEmpty)
    except Exception as oError:
        logLine("Claude Code could not draft %s#%d: %s" % (dIssue["repo"], dIssue["number"], oError))
        return "", "Claude Code could not run: %s" % oError
    finally:
        try: os.rmdir(sEmpty)
        except OSError: pass
    logLine("claude -p for %s#%d -> %d" % (dIssue["repo"], dIssue["number"], oDone.returncode))
    sText = (oDone.stdout or "").strip()
    if oDone.returncode != 0 or len(sText) < 40:
        logLine("  " + ((oDone.stderr or "") + sText)[:400])
        # NOT SIGNED IN (1.427.0, 9 December 2026): every draft on this run failed with "Not logged in", one by one,
        # and the report still said each issue had a draft waiting. It is now said once, and drafting stops.
        if re.search(r"not logged in|please run /login", (oDone.stderr or "") + sText, re.I):
            return "", "Claude Code is not signed in on this computer"
        return "", "Claude Code gave no draft (exit %d)" % oDone.returncode
    if sFooter not in sText: sText = sText.rstrip() + "\n\n" + sFooter
    return sText, "Claude Code, automatically; not yet reviewed"


def latestRelease(sRepo):
    iCode, oJson, sText = gh(["api", "repos/%s/releases/latest" % sRepo])
    if iCode == 0 and isinstance(oJson, dict) and oJson.get("tag_name"):
        return "%s, released %s" % (oJson["tag_name"], (oJson.get("published_at") or "")[:10])
    return ""


def draftMissing(dAll, lIssues, dRoots, oNow, iLimit=None):
    """Drafts, with Claude Code, up to iLimit open issues that need a reply and have no draft, or a stale one."""
    if iLimit is None:
        try: iLimit = max(0, int(os.environ.get("HomerIssueDrafts", "") or iDefaultDrafts))
        except ValueError: iLimit = iDefaultDrafts
    global sDraftProblem
    sDraftProblem = ""
    iDone, dLatest = 0, {}
    for dIssue in lIssues:
        if iDone >= iLimit: break
        sKey = "%s#%d" % (dIssue["repo"].split("/")[1], dIssue["number"])
        dEntry = dAll.get(sKey, {})
        if not dIssue["needsReply"] or dEntry.get("posted") or (dEntry.get("draft") and dEntry.get("stale") != "yes"): continue
        if dIssue["repo"] not in dLatest: dLatest[dIssue["repo"]] = latestRelease(dIssue["repo"])
        sDraft, sDrafter = draftReply(dIssue, dRoots.get(dIssue["repo"], ""), dLatest[dIssue["repo"]])
        if not sDraft:
            dEntry["drafter"] = "none yet: " + sDrafter
            sDraftProblem = sDrafter
            if sDrafter.startswith(("Claude Code was not found", "Claude Code is not signed in")): break
            continue
        dEntry.update({"draft": sDraft, "drafter": sDrafter, "drafted": oNow.strftime("%Y-%m-%dT%H:%M:%SZ"), "stale": "", "approved": "no"})
        iDone += 1
    return iDone


# ---- posting ----

def threadText(dEntry):
    """The issue as a person reads it: title, who opened it and when, its text, and every comment, fetched fresh
    through gh; the stored summary when GitHub cannot be reached. For the review dialog (1.469.43)."""
    sRepo, sNumber = dEntry.get("repo", ""), dEntry.get("number", "")
    lsLines = ["%s #%s: %s" % (sRepo.split("/")[-1], sNumber, dEntry.get("title", "")),
               "Opened %s by %s. %s" % (dEntry.get("opened", "")[:10], dEntry.get("by", ""), dEntry.get("url", "")), ""]
    if sRepo and sNumber.isdigit():
        iCode, oIssue, sText = gh(["api", "-X", "GET", "repos/%s/issues/%s" % (sRepo, sNumber)])
        if iCode == 0 and isinstance(oIssue, dict):
            lsLines.append((oIssue.get("body") or "(no text)").strip())
            iCode, oJson, sText = gh(["api", "-X", "GET", "repos/%s/issues/%s/comments" % (sRepo, sNumber), "-f", "per_page=100"])
            # EACH COMMENT NUMBERED: "Comment 2 of 3, by ..." starts each one, so a screen reader's find, or a line
            # at a time, lands on a comment's start and says where it is in the thread.
            lComments = oJson if iCode == 0 and isinstance(oJson, list) else []
            for iComment, dComment in enumerate(lComments):
                lsLines += ["", "Comment %d of %d, by %s on %s:" % (iComment + 1, len(lComments), dComment["user"]["login"],
                                                                   dComment.get("created_at", "")[:10]),
                            (dComment.get("body") or "").strip()]
            return "\r\n".join(s.replace("\r\n", "\n").replace("\n", "\r\n") for s in lsLines)
    lsLines.append(dEntry.get("summary", "") + " (GitHub could not be reached, so this is the saved summary.)")
    return "\r\n".join(lsLines)


def withFooter(sDraft):
    """A draft ends with the line saying AI helped and Jamal reviewed it; added when missing."""
    sDraft = (sDraft or "").rstrip()
    if sFooter in sDraft: return sDraft
    return (sDraft + "\n\n" if sDraft else "") + sFooter


def mergeDraftFiles(sKit, dAll):
    """DRAFTS FROM A CHAT (1.469.43). Claude in a chat cannot write notes\\IssueReplies.inix, which lives only on
    Jamal's computer, so it delivers notes\\IssueDrafts-<date>.inix: the same [Repo#Number] sections with draft= and,
    where wanted, close=. Each draft fills an issue that has none, or replaces a draft not yet approved or posted; a
    draft Jamal has approved, edited or posted is never overwritten. The file is then renamed .merged. Answers how
    many drafts were taken."""
    sNotes = os.path.join(sKit, "notes")
    iTaken = 0
    if not os.path.isdir(sNotes): return 0
    for sName in sorted(os.listdir(sNotes)):
        if not (sName.lower().startswith("issuedrafts") and sName.lower().endswith(".inix")): continue
        sPath = os.path.join(sNotes, sName)
        for sKey, dNew in readReplies(sPath).items():
            dEntry = dAll.get(sKey)
            if dEntry is None:
                logLine("%s: %s names an issue the report has not listed; kept for later" % (sName, sKey)); continue
            if dEntry.get("posted") or dEntry.get("approved", "").lower() == "yes" or dEntry.get("edited"):
                logLine("%s: %s already approved, edited or posted; its draft is kept" % (sName, sKey)); continue
            if not dNew.get("draft"): continue
            dEntry["draft"] = withFooter(dNew["draft"])
            dEntry["drafter"] = dNew.get("drafter", "Claude in a chat")
            dEntry["drafted"] = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
            dEntry.pop("stale", None)
            if dNew.get("close"): dEntry["close"] = dNew["close"]
            iTaken += 1
            logLine("%s: draft for %s taken" % (sName, sKey))
        try: os.replace(sPath, sPath + ".merged")
        except OSError as oError: logLine("%s could not be renamed: %s" % (sName, oError))
    return iTaken


def postReply(sKey, dEntry, oNow):
    """Posts one approved reply, then closes the issue when close=yes. Answers a one-line result."""
    sRepo, sNumber = dEntry.get("repo", ""), dEntry.get("number", "")
    if not sRepo or not sNumber.isdigit(): return "%s: no repository or number, so nothing was posted" % sKey
    iCode, oJson, sText = gh(["api", "-X", "GET", "repos/%s/issues/%s/comments" % (sRepo, sNumber), "-f", "per_page=100"])
    if iCode != 0 or not isinstance(oJson, list): return "%s: its comments could not be read, so nothing was posted: %s" % (sKey, sText[:120])
    if str(len(oJson)) != dEntry.get("comments", "") and oJson and oJson[-1]["user"]["login"].lower() != sRepo.split("/")[0].lower():
        dEntry["stale"] = "yes"
        dEntry["approved"] = "no (taken back: a newer comment came after the draft)"
        return "%s: a newer comment came after the draft, so nothing was posted; read it, revise, and approve again" % sKey
    iCode, oJson, sText = gh(["api", "repos/%s/issues/%s/comments" % (sRepo, sNumber), "--input", "-"],
                             sInput=json.dumps({"body": dEntry.get("draft", "")}))
    if iCode != 0 or not isinstance(oJson, dict): return "%s: GitHub refused the reply: %s" % (sKey, sText[:200])
    dEntry.update({"posted": oNow.strftime("%Y-%m-%d %H:%M"), "postedurl": oJson.get("html_url", ""), "approved": "posted"})
    sLine = "%s: reply posted, %s" % (sKey, oJson.get("html_url", ""))
    if dEntry.get("close", "").lower() == "yes":
        iCode, oJson, sText = gh(["api", "-X", "PATCH", "repos/%s/issues/%s" % (sRepo, sNumber), "--input", "-"],
                                 sInput=json.dumps({"state": "closed", "state_reason": "completed"}))
        if iCode == 0: dEntry["closedbyreply"] = oNow.strftime("%Y-%m-%d %H:%M"); sLine += "; the issue is closed"
        else: sLine += "; the issue could not be closed: " + sText[:120]
    return sLine
