#!/usr/bin/env python3
"""newsletterCandidates.py - screen a newsletter issue for candidates for the blind creators directories.

Reads one or more issues of a newsletter (saved .html or .htm, or .md or .txt), splits each into items -- a heading
or list line that starts with a link, with the paragraph after it -- and checks every item against what the
directory pages already hold and against the ledger of earlier verdicts. It writes a Markdown report that sorts
the items a person has to look at into groups:

  1. New works by listed creators   a listed person (or a known alias or handle) is named, but no listed work is.
  2. Possible new creators          the item says blind or low vision, or describes a release, book or show, and
                                     names nobody already listed.
  3. Possible Blind Skills lessons  a how-to or lesson that may be a free recording.
  4. Judged before                  the ledger already has a verdict for a name or work in the item.
  5. Already listed                 a listed work is named; usually nothing to do.

Everything else is counted, not listed. The report is a screen, not a verdict: every candidate still has to be
verified by hand, by the rules in references\\inclusion-rules.md, and the verdicts go back into
references\\candidate-ledger.md so next week's screen knows them.

  newsletterCandidates.cmd "Volume 1097.html" --pages C:\\MyPages\\pages
  newsletterCandidates.cmd news\\*.html --pages C:\\MyPages\\pages --out results\\Tidbits-candidates.md

An .html issue is turned into Markdown by the kit's one conversion (exec\\Python\\conversion.py). Sections whose
heading names sponsors, advertising, classified ads, events, surveys or subscriptions are skipped; --skip changes
that pattern. A detailed log goes to the kit's logs folder.

Written 7 December 2026, after reviewing three issues of Top Tech Tidbits (1094 to 1096) by hand.
"""
import argparse, datetime, glob, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appStats

sSkipPattern = r"testimonial|newsletters|home|sponsor|advert|classified|buy, sell|featured event|survey|subscription|supporters|news team|directories|submit a"
sBlindPattern = r"\bblind\b|low[- ]vision|visually impaired|vision loss|partially sighted|\bVI\b|totally blind|legally blind"
sAppPattern = r"\breleas|\bbeta\b|\bversion\b|\bv?\d+\.\d+|\bapp\b|add-?on|\bscripts?\b|\btool\b|github|testflight|app store|open source|\bplugin|extension|\bbuilt\b|\bcreated\b|\bdeveloper"
sBookPattern = r"\bbook\b|\bmemoir|\bnovel\b|\bauthor\b|audiobook|\bebook|\bkindle|\bpublish"
sShowPattern = r"podcast|\bepisode|\bkeynote|webinar|\bseries\b|youtube channel|\bhost(s|ed)?\b|\bshow\b|presentation|\btalk\b"
sSkillPattern = r"how to|\bguide\b|tutorial|\blesson|\btraining|\btips?\b|\blearn"
sMonthsPattern = r"(January|February|March|April|May|June|July|August|September|October|November|December)"
setNameStop = set("The A An And Of For With In On To By From At Is Are New Top Tech Tidbits Apple Google Microsoft Amazon Windows iPhone iPad Android Mac NVDA JAWS VoiceOver Narrator AI Meta Ray Ban Gemini ChatGPT Claude OpenAI Be My Eyes Seeing".split())
oLog = None


def logLine(sMsg, bConsole=False):
    return appStats.logLine(sMsg, bConsole)


def kitPython():
    sKit = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
    return os.path.join(sKit, "exec", "Python")


def readIssue(sPath):
    """Return an issue's text as Markdown, converting a web page through the kit's conversion."""
    if os.path.splitext(sPath)[1].lower() in (".html", ".htm"):
        sys.path.insert(0, kitPython())
        import conversion
        sOut = os.path.join(os.path.dirname(os.path.abspath(sPath)), os.path.splitext(os.path.basename(sPath))[0] + "-issue.md")
        dResult = conversion.convert(sPath, sOut)
        logLine("converted %s by %s" % (sPath, dResult.get("route")))
        sPath = dResult["path"]
    sText = open(sPath, "rb").read().decode("utf-8-sig", "replace").replace("\r\n", "\n")
    # Pandoc's Markdown keeps a web page's attributes and escapes: {target=... style=...} after a link or heading,
    # [text]{style=...} spans, and \| between fields. Drop the attributes and unescape, so items read as plain Markdown.
    sText = re.sub(r"\{[#.]?[^{}\n]*=[^{}\n]*\}|\{#[^{}\s]+\}", "", sText)
    sText = re.sub(r"(?<!\])\[([^\[\]\n]+)\](?!\()", r"\1", sText)
    sText = re.sub(r"(?m)^:::.*$", "", sText)
    sText = re.sub(r"\{\.[^{}\n]*\}|:::", "", sText)
    return sText.replace("\\|", "|").replace("\\\n", "\n")


def cleanUrl(sUrl):
    sUrl = re.sub(r"[?&]utm_[^&#]*", "", sUrl)
    return re.sub(r"\?$|\?&", lambda m: "?" if m.group(0) == "?&" else "", sUrl)


def splitItems(sText, sSkip):
    """An item is a heading or list line whose text starts with a link, plus the prose after it."""
    lItems, sSection, oItem = [], "", None
    for sLine in sText.split("\n"):
        mHead = re.match(r"^(#{1,6})\s+(.*)$", sLine)
        mLink = re.match(r"^(?:#{1,6}\s+|[-*]\s+)\[(.+?)\]\((\S+?)\)(.*)$", sLine)
        if mHead and not mLink:
            sSection = re.sub(r"\[[^\]]*\]\([^)]*\)|[^\w ,'&-]", "", mHead.group(2)).strip()
            oItem = None
            continue
        if mLink:
            if re.search(sSkip, sSection, re.I) or re.search(sSkip, mLink.group(1), re.I): oItem = None; continue
            if re.match(sMonthsPattern + r"\s+\d", mLink.group(1)): oItem = None; continue  # an event listing, dated, not a creation
            sTitle = re.sub(r"^[A-Z0-9]{1,3}\.\)\s*", "", mLink.group(1)).strip()
            lMeta = [x.strip() for x in mLink.group(3).split("|") if x.strip()]
            oItem = {"title": sTitle, "url": cleanUrl(mLink.group(2)), "meta": lMeta, "section": sSection, "text": ""}
            lItems.append(oItem)
            continue
        if oItem is not None and sLine.strip():
            oItem["text"] += (" " if oItem["text"] else "") + re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", sLine.strip())
    return lItems


def readDirectories(sPages):
    """People (with their nicknames as aliases) and works already listed in the directory pages."""
    dPeople, dWorks = {}, {}
    def page(sName):
        sPath = os.path.join(sPages, sName, sName + ".md")
        if not os.path.isfile(sPath): sPath = os.path.join(sPages, sName + ".md")
        return open(sPath, "rb").read().decode("utf-8-sig").replace("\r\n", "\n") if os.path.isfile(sPath) else ""
    sCreators = page("BlindCreators")
    for m in re.finditer(r"(?m)^## (.+?) \{#cr-[^}]+\}", sCreators):
        sName = re.sub(r"\s*\(d\. \d+\)", "", m.group(1)).strip()
        sPlain = re.sub(r'\s*"[^"]*"', "", sName).strip()
        dPeople[sPlain.lower()] = sName
        for sNick in re.findall(r'"([^"]+)"', sName):
            if len(sNick) >= 3: dPeople[sNick.lower()] = sName
    for sName, sRe, sKind in (("BlindApps", r"(?m)^### \[(.+?)\]\[", "app"), ("BlindDevelopers", r"(?m)^#### \[?(.+?)\]?(?:\(|\s*\{)", "app"),
                              ("BlindAuthors", r"(?m)^#### \[?(.+?)\]?(?:\(|\s*\{)", "book"), ("BlindBooks", r"(?m)^### \[?(.+?)\]?(?:\(|\[|\s*\{)", "book"),
                              ("BlindPresenters", r"(?m)^#### \[?(.+?)\]?(?:\(|\s*\{)", "presentation"), ("BlindSkills", r"(?m)^#{3,4} \[?(.+?)\]?(?:\(|\[|\s*\{)", "skill")):
        for m in re.finditer(sRe, page(sName)):
            sTitle = re.sub(r"\s*\((?:19|20)\d\d\)$|\s*\(co-[^)]*\)$", "", m.group(1)).strip(" []")
            if len(sTitle) >= 4: dWorks.setdefault(sTitle.lower(), (sTitle, sKind, sName))
            for sInner in re.findall(r"\(([^)]{8,})\)", sTitle):  # AVM (Accessible Virtual Machine): match the long name too
                dWorks.setdefault(sInner.lower(), (sTitle, sKind, sName))
    logLine("directories: %d people and aliases, %d works" % (len(dPeople), len(dWorks)))
    return dPeople, dWorks


def readLedger(sPath):
    dAliases, lVerdicts = {}, []
    if not os.path.isfile(sPath): return dAliases, lVerdicts
    sText = open(sPath, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    for m in re.finditer(r"(?m)^- (.+?) = (.+)$", sText): dAliases[m.group(1).strip().lower()] = m.group(2).strip()
    for m in re.finditer(r"(?m)^- (\d{4}-\d\d-\d\d) \| (.+?) \| (.*?) \| (\w+) \| (.+)$", sText):
        lVerdicts.append({"date": m.group(1), "name": m.group(2).strip(), "work": m.group(3).strip(), "verdict": m.group(4).lower(), "reason": m.group(5).strip()})
    logLine("ledger %s: %d aliases, %d verdicts" % (sPath, len(dAliases), len(lVerdicts)))
    return dAliases, lVerdicts


def wordIn(sNeedle, sHay):
    return re.search(r"(?<![\w@])" + re.escape(sNeedle) + r"(?!\w)", sHay, re.I) is not None


def classify(dItem, dPeople, dWorks, dAliases, lVerdicts):
    sAll = " ".join([dItem["title"], dItem["text"], " ".join(dItem["meta"])])
    sWithUrl = sAll + " " + dItem["url"]
    dItem["people"] = sorted({v for k, v in dPeople.items() if wordIn(k, sAll)})
    dItem["people"] += sorted({v for k, v in dAliases.items() if (k.startswith("@") and k[1:] in dItem["url"].lower()) or wordIn(k, sWithUrl)} - set(dItem["people"]))
    dItem["works"] = sorted({"%s (%s)" % (v[0], v[2]) for k, v in dWorks.items() if k not in ("nvda", "jaws") and wordIn(k, dItem["title"])})   # an add-on for NVDA is not NVDA
    dItem["judged"] = [v for v in lVerdicts if wordIn(v["name"], sAll) or (v["work"] and wordIn(v["work"], sAll))]
    dItem["blind"] = bool(re.search(sBlindPattern, sAll, re.I))
    lKinds = [s for s, p in (("app", sAppPattern), ("book", sBookPattern), ("show", sShowPattern)) if re.search(p, sAll, re.I)]
    dItem["kinds"] = lKinds
    dItem["skill"] = bool(re.search(sSkillPattern, dItem["title"], re.I)) and bool(re.search(r"youtube|\.mp3|\.m4a|podcast|vimeo|audio|video", sWithUrl, re.I))
    lNames = re.findall(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z'’-]+){1,2})\b", dItem["text"] + " " + " ".join(dItem["meta"]))
    lNames = [re.sub(r"\s+(January|February|March|April|May|June|July|August|September|October|November|December)$", "", s) for s in lNames]
    lNames = [re.sub(r"['’]s\b.*$", "", s) for s in lNames]
    dItem["names"] = sorted({s for s in lNames if " " in s and not (set(s.split()) & setNameStop) and s.lower() not in dPeople})[:6]
    if dItem["judged"]: return "judged"
    if dItem["works"]: return "listed"
    if dItem["people"]: return "creator"
    if dItem["skill"]: return "skill"
    if dItem["blind"] and lKinds: return "new"
    if dItem["blind"] and dItem["names"]: return "new"
    # SOFTWARE, THOUGH NOTHING IS SAID OF ITS MAKER (31 December 2026). In Volume 1100 the blurbs for Cory Kadlik's JAWS
    # scripts, Andrea Dessolis's Telegram program and Jamie Wallace's RSS reader never said the maker is blind, and all
    # three are. Such items are listed apart, so each maker's own page can be checked.
    if re.search(r"https?://(www\.)?(github\.com|git\.)", dItem["url"], re.I): return "software"
    if dItem["meta"] and re.search(r"(?i)\b(add-on|scripts?|app|client|audio game|game|program|screen reader)\b", dItem["title"]) and re.search(r"(?i)\b(windows|iphone|ios|android|mac|nvda|jaws|voiceover|talkback)\b", sAll): return "software"
    return ""


def render(lItems, lsSources):
    dGroups = {"creator": [], "new": [], "software": [], "skill": [], "judged": [], "listed": []}
    for d in lItems:
        if d["group"]: dGroups[d["group"]].append(d)
    lOut = ["# Newsletter candidates for the blind creators directories", "",
            "Screened %s from %s. Each item below still needs verifying by the inclusion rules; record every verdict in the candidate ledger." % (datetime.date.today().isoformat(), ", ".join(os.path.basename(s) for s in lsSources)), "",
            "- Items read: %d" % len(lItems)]
    dTitles = {"creator": "New works by listed creators", "new": "Possible new creators", "software": "Software whose maker is not listed", "skill": "Possible Blind Skills lessons", "judged": "Judged before", "listed": "Already listed"}
    for k in ("creator", "new", "software", "skill", "judged", "listed"): lOut.append("- %s: %d" % (dTitles[k], len(dGroups[k])))
    lOut.append("- Not relevant on a first screen: %d" % sum(1 for d in lItems if not d["group"]))
    for k in ("creator", "new", "software", "skill", "judged", "listed"):
        if not dGroups[k]: continue
        lOut += ["", "## %s (%d)" % (dTitles[k], len(dGroups[k])), ""]
        for d in dGroups[k]:
            lOut.append("### [%s](%s)" % (d["title"].replace("[", "(").replace("]", ")"), d["url"]))
            lOut.append("")
            if d["meta"]: lOut.append("- Source: " + " | ".join(d["meta"]))
            if d["issue"]: lOut.append("- Issue: " + d["issue"])
            if d["people"]: lOut.append("- Listed people named: " + "; ".join(d["people"]))
            if d["works"]: lOut.append("- Listed works named: " + "; ".join(d["works"]))
            if d["names"] and k != "listed": lOut.append("- Other names: " + "; ".join(d["names"]))
            lSigns = (["says blind or low vision"] if d["blind"] else []) + d["kinds"]
            if lSigns: lOut.append("- Signals: " + ", ".join(lSigns))
            for v in d["judged"]: lOut.append("- Ledger, %s: %s, %s -- %s" % (v["date"], v["name"] + (" (" + v["work"] + ")" if v["work"] else ""), v["verdict"], v["reason"]))
            if d["text"] and k != "listed": lOut.append("- Summary: " + d["text"][:600])
            lOut.append("")
    return "\n".join(lOut).rstrip() + "\n"


def main():
    oParser = argparse.ArgumentParser(description="Screen newsletter issues for blind creators directory candidates.")
    oParser.add_argument("issues", nargs="+", help="issue files: .html, .htm, .md or .txt (wildcards allowed)")
    oParser.add_argument("--pages", default=r"C:\MyPages\pages", help="the folder holding the directory pages")
    oParser.add_argument("--ledger", default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "candidate-ledger.md"))
    oParser.add_argument("--out", default="", help="the report to write (default: beside the first issue)")
    oParser.add_argument("--skip", default=sSkipPattern, help="pattern of section headings to skip")
    oArgs = oParser.parse_args()
    sLog = appStats.openLog("newsletterCandidates")
    lsSources = [p for s in oArgs.issues for p in (glob.glob(s) or [s])]
    dPeople, dWorks = readDirectories(oArgs.pages)
    dAliases, lVerdicts = readLedger(oArgs.ledger)
    lItems, setSeen = [], set()
    for sPath in lsSources:
        lFound = splitItems(readIssue(sPath), oArgs.skip)
        logLine("%s: %d items" % (sPath, len(lFound)))
        for d in lFound:
            if d["url"] in setSeen: continue
            setSeen.add(d["url"])
            d["issue"] = os.path.splitext(os.path.basename(sPath))[0]
            d["group"] = classify(d, dPeople, dWorks, dAliases, lVerdicts)
            logLine("item [%s] %s -> %s" % (d["group"] or "-", d["title"], d["url"]))
            lItems.append(d)
    sOut = oArgs.out or os.path.join(os.path.dirname(os.path.abspath(lsSources[0])), "newsletter-candidates.md")
    open(sOut, "w", encoding="utf-8-sig", newline="").write(render(lItems, lsSources).replace("\n", "\r\n"))
    iShown = sum(1 for d in lItems if d["group"] and d["group"] != "listed")
    logLine("%s, %s to look at. Report: %s" % (appStats.plural(len(lItems), "item"), appStats.plural(iShown, "item"), sOut), True)
    logLine("Log: " + sLog, True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
