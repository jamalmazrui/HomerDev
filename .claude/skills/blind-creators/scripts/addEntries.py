#!/usr/bin/env python3
"""addEntries.py - add verified apps, developers and presenters to the directory pages from one spec file.

A newsletter review (or any batch of verified additions) ends with a short spec file, additions.inix, that says
what to add. This script writes every place each addition belongs, so no table of contents, appendix, link
reference or count is missed:

  BlindApps.md        the app entry under its letter, its platform, category and developer appendix lines (a new
                      developer gets a new appendix section and link reference), its link reference, and then the
                      whole By the Numbers section, recomputed by appStats.
  BlindDevelopers.md  a new developer's entry, table of contents line and Projects by Platform lines, or a further
                      project for a listed developer who shows fewer than three; then the count sentences.
  BlindPresenters.md  a new presenter's entry, table of contents line and Media by Type lines, or a further work;
                      then the counts.

BlindCreators.md is then rebuilt by buildCreators (never edited by hand), and BlindCreations.db by DbDo's
scripts\\buildBlindCreations. Run with --dry to see what would change without writing.

  addEntries.cmd C:\\MyPages\\pages additions.inix
  addEntries.cmd C:\\MyPages\\pages additions.inix --dry

THE SPEC FILE. One section per addition; keys are case-insensitive; lists are separated by semicolons.

  [app: StreamSift]
  ref = streamsift
  url = https://github.com/OnjLouis/StreamSift
  summary = Finds public radio streams and audio files ... (one sentence)
  available = GitHub
  category = Media and listening
  developers = Andre "Onj" Louis | dev-louis
  platforms = Android; macOS; Windows
  tech = C#; .NET 6
  devdescription = (optional) a longer description for the developer's page, when it shows this app

  [developer: Toni Barth]
  anchor = dev-barth
  bio = A blind developer in Halle, Germany, who ...
  profiles = GitHub | https://github.com/Timtam
  apps = RABBIT

  [presenter: Steve Saylor]
  anchor = pres-saylor
  bio = A Toronto game critic ...
  profiles = Twitch | https://twitch.tv/stevesaylor; Wikipedia | https://en.wikipedia.org/wiki/Steve_Saylor
  work1 = Blind Gamer with Steve Saylor (2015) | https://youtube.com/@stevesaylor | work-blind-gamer | Video and online series | His own YouTube and Twitch series ...
  work2 = ...

A developer section's apps are app titles from [app:] sections in the same file (or already in BlindApps); the
developer page shows each with its devdescription, or its summary when there is none. A new developer's apps must
also be added as [app:] sections, since BlindApps lists every app. Up to three works show per person.

Written 7 December 2026 from the edits a three-newsletter review needed. Pages keep UTF-8 with a BOM and CRLF.
"""
import argparse, configparser, datetime, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appStats

iMaxWorks = 3
sArticles = r"^(the|a|an) "
dDevGroups = {"Windows": "Windows desktop applications", "macOS": "macOS desktop applications", "iOS": "iOS apps (iPhone and iPad)", "Android": "Android apps", "Linux": "Linux and cross-platform desktop", "NVDA": "NVDA add-ons", "JAWS": "JAWS scripts and extensions", "Web": "Web services and online tools", "REAPER": "Audio-production extensions (REAPER)"}
lNotes = []


def note(sMsg):
    lNotes.append(sMsg)
    appStats.logLine(sMsg, True)
    return True


def titleKey(s):
    return re.sub(sArticles, "", re.sub(r"[\[\]]", "", s).strip().lower())


def surnameKey(sName):
    return (appStats.surname(sName), sName.lower())


def splitList(s):
    return [x.strip() for x in (s or "").split(";") if x.strip()]


def pairs(s):
    return [tuple(y.strip() for y in x.split("|", 1)) for x in splitList(s)]


def insertSorted(sText, sHead, sLine, fKey, bCount=False):
    """Insert sLine into the bullet list that follows the heading line sHead, keeping fKey order."""
    i = sText.index(sHead) + len(sHead)
    j0 = sText.index("\n- ", i) + 1
    j = sText.find("\n\n", j0)
    if j < 0: j = len(sText)
    lLines = sText[j0:j].split("\n")
    if sLine in lLines: return sText
    lLines.append(sLine)
    lLines.sort(key=fKey)
    return sText[:j0] + "\n".join(lLines) + sText[j:]


def bulletTitle(sLine):
    m = re.match(r"\s*- \[(.+?)\]\(", sLine)
    return titleKey(m.group(1) if m else sLine)


# ---------------------------------------------------------------- BlindApps

def appEntry(d):
    lFields = ["- Available from: " + d["available"], "- Category: [%s](#category-%s)" % (d["category"], appStats.slug(d["category"]))]
    lDevs = ["[%s][%s]" % t for t in d["developers"]]
    lFields.append(("- Developers: " + " and ".join(lDevs)) if len(lDevs) > 1 else ("- Developer: " + lDevs[0]))
    lFields.append("- Platform: " + ", ".join(d["platforms"]))
    if d["tech"]: lFields.append("- Tech: " + ", ".join(d["tech"]))
    return "### [%s][%s] {#%s}\n\n%s\n\n%s\n\n" % (d["title"], d["ref"], d["ref"], d["summary"], "\n".join(lFields))


def addApp(sText, d):
    if re.search(r"(?m)^### \[%s\]\[" % re.escape(d["title"]), sText):
        note("BlindApps already lists " + d["title"] + "; skipped.")
        return sText
    sLetter = d["title"][0].upper()
    sHead = "## %s {#letter-%s}\n" % (sLetter, sLetter.lower()) if sLetter.isalpha() else "## 0-9 {#letter-0-9}\n"
    if sHead not in sText:
        raise SystemExit("BlindApps has no section " + sHead.strip() + "; add the letter heading and its table of contents link first.")
    i = sText.index(sHead)
    j = sText.index("\n## ", i + 1)
    lParts = re.split(r"(?m)^(?=### \[)", sText[i:j + 1])
    lItems = lParts[1:] + [appEntry(d)]
    lItems.sort(key=lambda c: titleKey(re.match(r"### \[(.+?)\]", c).group(1)))
    lItems = [c.rstrip("\n") + "\n\n" for c in lItems]
    sText = sText[:i] + (lParts[0] + "".join(lItems)).rstrip("\n") + "\n" + sText[j:]
    sLine = "- [%s](#%s), %s" % (d["title"], d["ref"], " and ".join(re.sub(r'"[^"]*"\s*', "", n).split()[-1] for n, r in d["developers"]))
    for sPlatform in d["platforms"]:
        m = re.search(r"(?m)^### %s \(\d+ apps?\) \{#platform-%s\}" % (re.escape(sPlatform), appStats.slug(sPlatform)), sText)
        if not m: raise SystemExit("BlindApps has no platform appendix for " + sPlatform + "; add it by hand first.")
        sText = insertSorted(sText, m.group(0), sLine, bulletTitle)
    m = re.search(r"(?m)^### %s \(\d+ apps?\) \{#category-%s\}" % (re.escape(d["category"]), appStats.slug(d["category"])), sText)
    if not m: raise SystemExit("BlindApps has no category appendix for " + d["category"] + "; use an existing category.")
    sText = insertSorted(sText, m.group(0), sLine, bulletTitle)
    for sName, sRef in d["developers"]:
        sDevHead = re.search(r"(?m)^### \[%s\]\[%s\] \(\d+ apps?\) \{#by-%s\}" % (re.escape(sName), sRef, sRef), sText)
        if not sDevHead:
            sText = addAppsDeveloper(sText, sName, sRef)
            sDevHead = re.search(r"(?m)^### \[%s\]\[%s\] \(\d+ apps?\) \{#by-%s\}" % (re.escape(sName), sRef, sRef), sText)
        sText = insertSorted(sText, sDevHead.group(0), "- [%s](#%s)" % (d["title"], d["ref"]), bulletTitle)
    sText = addLinkRef(sText, d["ref"], d["url"])
    note("BlindApps: added " + d["title"] + ".")
    return sText


def addAppsDeveloper(sText, sName, sRef):
    iStart = sText.index("## Apps by Developer {#apps-by-developer}")
    lHeads = list(re.finditer(r"(?m)^### \[(.+?)\]\[(dev-[^\]]+)\] \(\d+ apps?\) \{#by-", sText[iStart:]))
    iAt = None
    for m in lHeads:
        if surnameKey(m.group(1)) > surnameKey(sName):
            iAt = iStart + m.start(); break
    sBlock = "### [%s][%s] (0 apps) {#by-%s}\n\n- [ ](#)\n\n" % (sName, sRef, sRef)
    if iAt is None:
        iAt = sText.index("\n## ", iStart + 5) + 1 if "\n## " in sText[iStart + 5:] else sText.index("\n[", iStart) + 1
    sText = sText[:iAt] + sBlock + sText[iAt:]
    sDevRef = "[%s]: https://jamalmazrui.github.io/BlindDevelopers/#%s" % (sRef, sRef)
    lRefs = list(re.finditer(r"(?m)^\[dev-[^\]]+\]: \S+$", sText))
    iPos = next((r.start() for r in lRefs if r.group(0) > sDevRef), lRefs[-1].end() + 1 if lRefs else len(sText))
    sText = sText[:iPos] + sDevRef + "\n" + sText[iPos:]
    note("BlindApps: new developer section for " + sName + ".")
    return sText


def addLinkRef(sText, sRef, sUrl):
    sLine = "[%s]: %s" % (sRef, sUrl)
    lRefs = [r for r in re.finditer(r"(?m)^\[[a-z0-9-]+\]: \S+$", sText) if not r.group(0).startswith(("[dev-", "[blind-", "[cc-"))]
    iPos = next((r.start() for r in lRefs if r.group(0).split("]")[0][1:] > sRef), lRefs[-1].end() + 1)
    return sText[:iPos] + sLine + "\n" + sText[iPos:]


def tidyAppsCounts(sText):
    # Recount every "(N apps)" appendix heading from its list, and drop the placeholder of a new section.
    sText = sText.replace("- [ ](#)\n", "")
    def recount(m):
        iStart = m.end()
        iEnd = sText.find("\n\n###", iStart)
        sBody = sText[iStart:iEnd if iEnd > 0 else len(sText)]
        i = len(re.findall(r"(?m)^- \[", sBody.split("\n\n## ")[0]))
        return "%s(%s)%s" % (m.group(1), appStats.plural(i, "app"), m.group(2))
    return re.sub(r"(?m)^(### .+? )\(\d+ apps?\)( \{#(?:platform|category|by)-[^}]+\})", recount, sText)


# ---------------------------------------------------------------- BlindDevelopers

def devWork(dApp):
    return "#### [%s](%s) {#%s}\n%s\n\n" % (dApp["title"], dApp["url"], dApp["ref"], dApp.get("devdescription") or dApp["summary"])


def addDeveloper(sText, sName, d, dApps):
    sAnchor = d["anchor"]
    lWorks = [dApps[t] for t in splitList(d.get("apps"))]
    if ("{#%s}" % sAnchor) in sText:
        i = sText.index("{#%s}" % sAnchor)
        j = sText.index("\n### ", i)
        iShown = len(re.findall(r"(?m)^#### ", sText[i:j]))
        lWorks = [w for w in lWorks if ("{#%s}" % w["ref"]) not in sText[i:j]][:max(0, iMaxWorks - iShown)]
        if not lWorks:
            note("BlindDevelopers: " + sName + " already shows " + str(iShown) + " projects; none added (Blind Apps has them all).")
            return sText
        sText = sText[:j + 1] + "".join(devWork(w) for w in lWorks) + sText[j + 1:]
    else:
        sProfiles = ", ".join("[%s](%s)" % t for t in sorted(pairs(d.get("profiles")), key=lambda t: t[0].lower()))
        sEntry = "### %s {#%s}\n\n%s\n%s\n\n%s" % (sName, sAnchor, d["bio"], ("Profiles: " + sProfiles + ".") if sProfiles else "", "".join(devWork(w) for w in lWorks[:iMaxWorks]))
        sEntry = sEntry.replace("\n\n\n", "\n\n")
        lHeads = list(re.finditer(r"(?m)^### (.+?) \{#dev-[^}]+\}", sText))
        mNext = next((m for m in lHeads if surnameKey(m.group(1)) > surnameKey(sName)), None)
        iAt = mNext.start() if mNext else sText.index("## Projects by Platform")
        sText = sText[:iAt] + sEntry + sText[iAt:]
        mToc = [m for m in re.finditer(r"(?m)^  - \[(.+?)\]\(#dev-[^)]+\)$", sText)]
        mAfter = next((m for m in mToc if surnameKey(m.group(1)) > surnameKey(sName)), None)
        sToc = "  - [%s](#%s)\n" % (sName, sAnchor)
        iToc = mAfter.start() if mAfter else mToc[-1].end() + 1
        sText = sText[:iToc] + sToc + sText[iToc:]
        lWorks = lWorks[:iMaxWorks]
    sSurname = re.sub(r'"[^"]*"\s*', "", sName).split()[-1]
    for w in lWorks:
        for sPlatform in w["platforms"]:
            sGroup = dDevGroups.get(sPlatform)
            if not sGroup: note("BlindDevelopers: no Projects by Platform group for " + sPlatform + "; place " + w["title"] + " by hand if it belongs in one."); continue
            sText = insertSorted(sText, "### " + sGroup, "- [%s (%s)](#%s)" % (w["title"], sSurname, w["ref"]), bulletTitle)
    note("BlindDevelopers: " + sName + " with " + ", ".join(w["title"] for w in lWorks) + ".")
    return sText


def devCounts(sText, lApps):
    import collections
    dDevs = collections.Counter(d for a in lApps for d in a["devs"])
    lTop = sorted(dDevs.items(), key=lambda t: -t[1])
    iDevs = len(re.findall(r"(?m)^### .+ \{#dev-[^}]+\}", sText))
    sText = re.sub(r'(subtitle: "A Directory of )\d+( Creators)', r"\g<1>%d\2" % iDevs, sText, count=1)
    sText = re.sub(r"This directory lists \d+ developers", "This directory lists %d developers" % iDevs, sText, count=1)
    sText = re.sub(r"the \d+ developers have \d+ apps", "the %d developers have %d apps" % (iDevs, len(lApps)), sText, count=1)
    sText = re.sub(r"and \d+ have five or more; (.+?) leads with \d+, then (.+?) with \d+\.",
                   "and %d have five or more; %s leads with %d, then %s with %d." % (sum(1 for t in lTop if t[1] >= 5), lTop[0][0][0], lTop[0][1], lTop[1][0][0], lTop[1][1]), sText, count=1)
    iWindows = sum(1 for a in lApps if "Windows" in a["platforms"])
    iJaws = sum(1 for a in lApps if "JAWS" in a["platforms"])
    iNvda = sum(1 for a in lApps if "NVDA" in a["platforms"])
    sText = re.sub(r"- \d+ apps run on Windows, the most common platform; \d+ are JAWS scripts and \d+ live inside NVDA\.",
                   "- %d apps run on Windows, the most common platform; %d are JAWS scripts and %d live inside NVDA." % (iWindows, iJaws, iNvda), sText, count=1)
    return sText


# ---------------------------------------------------------------- BlindPresenters

def presWork(t):
    return "#### [%s](%s) {#%s}\n%s\n\n" % (t[0], t[1], t[2], t[4])


def addPresenter(sText, sName, d):
    sAnchor = d["anchor"]
    lWorks = [tuple(x.strip() for x in d[k].split("|", 4)) for k in sorted(d) if re.match(r"work\d+$", k)]
    if ("{#%s}" % sAnchor) in sText:
        i = sText.index("{#%s}" % sAnchor)
        j = sText.index("\n### ", i)
        iShown = len(re.findall(r"(?m)^#### ", sText[i:j]))
        lWorks = [w for w in lWorks if ("{#%s}" % w[2]) not in sText][:max(0, iMaxWorks - iShown)]
        sText = sText[:j + 1] + "".join(presWork(w) for w in lWorks) + sText[j + 1:]
    else:
        lWorks = lWorks[:iMaxWorks]
        sProfiles = ", ".join("[%s](%s)" % t for t in sorted(pairs(d.get("profiles")), key=lambda t: t[0].lower()))
        sEntry = "### %s {#%s}\n%s\n%s\n\n%s" % (sName, sAnchor, d["bio"], ("Profiles: " + sProfiles) if sProfiles else "", "".join(presWork(w) for w in lWorks))
        lHeads = list(re.finditer(r"(?m)^### (.+?) \{#pres-[^}]+\}", sText))
        mNext = next((m for m in lHeads if surnameKey(m.group(1)) > surnameKey(sName)), None)
        iAt = mNext.start() if mNext else sText.index("## Media by Type")
        sText = sText[:iAt] + sEntry + sText[iAt:]
        mToc = list(re.finditer(r"(?m)^- \[(.+?)\]\(#pres-[^)]+\)$", sText))
        mAfter = next((m for m in mToc if surnameKey(m.group(1)) > surnameKey(sName)), None)
        iToc = mAfter.start() if mAfter else mToc[-1].end() + 1
        sText = sText[:iToc] + "- [%s](#%s)\n" % (sName, sAnchor) + sText[iToc:]
    for w in lWorks:
        m = re.search(r"(?m)^### %s \{#type-[^}]+\}" % re.escape(w[3]), sText)
        if not m: raise SystemExit("BlindPresenters has no Media by Type group named " + w[3] + ".")
        sText = insertSorted(sText, m.group(0), "- [%s](#%s) — %s" % (w[0], w[2], sName), bulletTitle)
    note("BlindPresenters: " + sName + " with " + ", ".join(w[0] for w in lWorks) + ".")
    return sText


def presCounts(sText):
    import collections
    iPeople = len(re.findall(r"(?m)^### .+ \{#pres-[^}]+\}", sText))
    iWorks = len(re.findall(r"(?m)^#### ", sText))
    sText = re.sub(r"A Directory of \d+ Creators", "A Directory of %d Creators" % iPeople, sText, count=1)
    sText = re.sub(r"A directory of \d+ blind", "A directory of %d blind" % iPeople, sText, count=1)
    sText = re.sub(r"This directory lists \d+ people", "This directory lists %d people" % iPeople, sText, count=1)
    sText = re.sub(r"- \d+ presentations by \d+ presenters\.", "- %d presentations by %d presenters." % (iWorks, iPeople), sText, count=1)
    iStart = sText.index("## Media by Type")
    dKinds = collections.Counter()
    for m in re.finditer(r"(?m)^### (.+?) \{#type-[^}]+\}\n+((?:- .*\n?)+)", sText[iStart:]):
        dKinds[m.group(1)] = len(m.group(2).strip().split("\n"))
    if dKinds:
        sTop, iTop = max(dKinds.items(), key=lambda t: t[1])
        sText = re.sub(r"The most common kind is .+?, with \d+ presentations; \d+ kinds in all\.",
                       "The most common kind is %s, with %d presentations; %d kinds in all." % (sTop.lower(), iTop, len(dKinds)), sText, count=1)
    return sText


# ---------------------------------------------------------------- main

def bumpVersion(sText, sDate):
    m = re.search(r'(?m)^version: "v(\d+)\.(\d+)\.(\d+)"', sText)
    if m: sText = sText.replace(m.group(0), 'version: "v%s.%d.0"' % (m.group(1), int(m.group(2)) + 1), 1)
    return re.sub(r'(?m)^date: "[^"]*"', 'date: "%s"' % sDate, sText, count=1)


def main():
    oParser = argparse.ArgumentParser(description="Add verified apps, developers and presenters to the directory pages.")
    oParser.add_argument("pages", help="the pages folder, holding BlindApps\\BlindApps.md and the others")
    oParser.add_argument("spec", help="the additions file")
    oParser.add_argument("--dry", action="store_true", help="report what would change, writing nothing")
    oArgs = oParser.parse_args()
    sLog = appStats.openLog("addEntries")
    oSpec = configparser.ConfigParser(interpolation=None, delimiters=("=",))
    oSpec.read(oArgs.spec, encoding="utf-8-sig")
    appStats.logLine("spec %s: sections %s" % (oArgs.spec, oSpec.sections()))
    sDate = datetime.date.today().strftime("%B %Y")
    dPaths = {p: os.path.join(oArgs.pages, p, p + ".md") for p in ("BlindApps", "BlindDevelopers", "BlindPresenters")}
    dText, dCrlf, dOld = {}, {}, {}
    for p, sPath in dPaths.items():
        dText[p], dCrlf[p] = appStats.readPage(sPath); dOld[p] = dText[p]
    dApps = {}
    for sSection in oSpec.sections():
        sKind, _, sName = sSection.partition(":")
        if sKind.strip().lower() != "app": continue
        d = dict(oSpec[sSection]); d["title"] = sName.strip()
        d["developers"] = pairs(d["developers"]); d["platforms"] = splitList(d["platforms"]); d["tech"] = splitList(d.get("tech"))
        dApps[d["title"]] = d
        dText["BlindApps"] = addApp(dText["BlindApps"], d)
    for a in appStats.loadApps(dText["BlindApps"]):
        dApps.setdefault(a["title"], {"title": a["title"], "ref": a["anchor"], "summary": "", "platforms": a["platforms"], "url": re.search(r"(?m)^\[%s\]: (\S+)" % re.escape(a["ref"]), dText["BlindApps"]).group(1)})
    for sSection in oSpec.sections():
        sKind, _, sName = sSection.partition(":")
        d = dict(oSpec[sSection])
        if sKind.strip().lower() == "developer": dText["BlindDevelopers"] = addDeveloper(dText["BlindDevelopers"], sName.strip(), d, dApps)
        elif sKind.strip().lower() == "presenter": dText["BlindPresenters"] = addPresenter(dText["BlindPresenters"], sName.strip(), d)
        elif sKind.strip().lower() != "app": note("Unknown section kind: " + sSection)
    dText["BlindApps"] = tidyAppsCounts(dText["BlindApps"])
    dText["BlindApps"], iApps, iDevs = appStats.refresh(dText["BlindApps"])
    dText["BlindDevelopers"] = devCounts(dText["BlindDevelopers"], appStats.loadApps(dText["BlindApps"]))
    dText["BlindPresenters"] = presCounts(dText["BlindPresenters"])
    for p in dPaths:
        if dText[p] == dOld[p]: note(p + ": unchanged."); continue
        dText[p] = bumpVersion(dText[p], sDate)
        if oArgs.dry: note(p + ": would change (dry run)."); continue
        appStats.writePage(dPaths[p], dText[p], dCrlf[p])
        note(p + ": written.")
    note("Next: buildCreators.cmd --dir on the pages, then DbDo's scripts\\buildBlindCreations.cmd. Log: " + sLog)
    return 0


if __name__ == "__main__":
    sys.exit(main())
