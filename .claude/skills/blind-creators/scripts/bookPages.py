#!/usr/bin/env python3
"""bookPages.py - read and rewrite BlindBooks.md, and add books and authors to BlindBooks and BlindAuthors.

addEntries imports this for its [author:] and [book:] sections (17 December 2026, Jamal: "BlindAuthors should
highlight up to 3 books per author, but BlindCreations and BlindBooks should include all qualifying books").

BlindBooks is rewritten whole from its entries: every book entry is read, new ones join them, and then the subtitle,
the introduction's counts, the letter list in the table of contents, By the Numbers, the letter sections, the three
appendixes (by category, by year, by author) and the link references are all written again from that one list. So no
count, appendix line or reference can be missed, and the page stays exactly what its entries say. A page that reads
and writes back unchanged is the test that the reader and writer agree (run this file on the page with --roundtrip).

BlindAuthors keeps up to three books per author, newest first. A new author gets an entry, a table of contents line,
and appendix lines for the books shown; a listed author's new book is shown only while fewer than three are, and only
if it is newer than one shown is it swapped in. Its By the Numbers lines are recounted from BlindBooks.

Pages keep UTF-8 with a BOM and CRLF.
"""
import collections, os, re, statistics, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import appStats

iMaxShown = 3
sArticles = r"^(the|a|an) "
lFieldOrder = ["Author", "Available from", "Category", "Format", "Wikipedia", "Year"]


def titleKey(s):
    return re.sub(sArticles, "", re.sub(r"[\[\]]", "", s).strip().lower())


def plural(i, sWord):
    return "%d %s" % (i, sWord if i == 1 else sWord + "s")


def surnameKey(sName):
    return (appStats.surname(re.sub(r"\s*\(d\. \d{4}\)", "", sName)), sName.lower())


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


# ---------------------------------------------------------------- BlindBooks: read

def readBooks(sText):
    """(dPage, lBooks): dPage holds the parts written as they are (front matter and introduction up to the table of
    contents, and the introduction's own reference lines); lBooks, one dict per entry."""
    iToc = sText.index("## Table of Contents {#table-of-contents}")
    iFirst = sText.index("\n## 0-9 {#letter-0-9}") + 1 if "\n## 0-9 {#letter-0-9}" in sText else sText.index("\n## A {#letter-a}") + 1
    iCat = sText.index("## Books by Category {#books-by-category}")
    dRefs = dict(re.findall(r"(?m)^\[([^\]]+)\]: (\S+)$", sText))
    lBooks = []
    for oEntry in re.finditer(r"(?m)^### \[(.+?)\]\[([^\]]+)\] \{#([^}]+)\}\n\n((?:(?!\n\n)[\s\S])*?)\n\n((?:- [^\n]*\n?)+)", sText[iFirst:iCat]):
        dFields = collections.OrderedDict()
        for sLine in oEntry.group(5).strip().split("\n"):
            sKey, _, sValue = sLine[2:].partition(": ")
            dFields[sKey] = sValue
        lBooks.append({"title": oEntry.group(1), "ref": oEntry.group(2), "anchor": oEntry.group(3), "description": oEntry.group(4).strip(),
                       "fields": dFields, "url": dRefs.get(oEntry.group(2), "")})
    dPage = {"head": sText[:iToc], "refs": dRefs}
    return dPage, lBooks


def authorOf(dBook):
    m = re.match(r"\[(.+?)\]\[(au-[^\]]+)\]", dBook["fields"]["Author"])
    return (m.group(1), m.group(2)) if m else (dBook["fields"]["Author"], "")


def categoryOf(dBook):
    m = re.match(r"\[(.+?)\]\(#category-", dBook["fields"]["Category"])
    return m.group(1) if m else dBook["fields"]["Category"]


def yearOf(dBook):
    s = dBook["fields"].get("Year", "")
    return int(s) if s.isdigit() else None


def mainSource(dBook):
    return dBook["fields"]["Available from"].split(", also from")[0].strip()


def formats(dBook):
    return [s.strip() for s in dBook["fields"].get("Format", "").split(",") if s.strip()]


# ---------------------------------------------------------------- BlindBooks: write

def bookEntry(d):
    lLines = ["- %s: %s" % (k, d["fields"][k]) for k in lFieldOrder if d["fields"].get(k)]
    return "### [%s][%s] {#%s}\n\n%s\n\n%s\n" % (d["title"], d["ref"], d["anchor"], d["description"], "\n".join(lLines))


def letterOf(sTitle):
    c = titleKey(sTitle)[:1].upper()
    return c if c.isalpha() else "0-9"


def numbers(lBooks, dAuthors):
    lYears = [yearOf(b) for b in lBooks if yearOf(b)]
    iAuthors = len(dAuthors)
    lCounts = sorted(len(v) for v in dAuthors.values())
    out = ["## By the Numbers {#by-the-numbers}", "",
           "The directory holds %d books by %d authors, an average of %.1f books per author (median %d). Of these, %d authors have one book each; the most prolific are listed below."
           % (len(lBooks), iAuthors, len(lBooks) / iAuthors, int(statistics.median(lCounts)), sum(1 for i in lCounts if i == 1)), "",
           "### When the books appeared {#stats-years}", "",
           "The year of first publication is listed for %d of the %d books." % (len(lYears), len(lBooks)), ""]
    for iDecade in sorted({y // 10 * 10 for y in lYears}):
        out.append("- The %ds: %s." % (iDecade, plural(sum(1 for y in lYears if y // 10 * 10 == iDecade), "book")))
    oYears = collections.Counter(lYears)
    iBusy = max(oYears.items(), key=lambda t: (t[1], t[0]))
    out += ["- Earliest: %d. Newest: %d. Median year: %d." % (min(lYears), max(lYears), int(statistics.median(lYears))),
            "- Busiest year: %d, with %s." % (iBusy[0], plural(iBusy[1], "book")), "",
            "### Books per category {#stats-category}", "", "Most first; each book has one category.", ""]
    oCats = collections.Counter(categoryOf(b) for b in lBooks)
    for sCat, i in sorted(oCats.items(), key=lambda t: (-t[1], t[0].lower())):
        out.append("- [%s](#category-%s): %d" % (sCat, slug(sCat), i))
    lWithFormat = [b for b in lBooks if formats(b)]
    oFormats = collections.Counter(f for b in lWithFormat for f in formats(b))
    out += ["", "### Formats {#stats-formats}", "",
            "Counted from the Format field, which is filled in for %d of the %d books; a book in several formats counts once for each. Most first." % (len(lWithFormat), len(lBooks)), ""]
    for sFormat, i in sorted(oFormats.items(), key=lambda t: (-t[1], t[0].lower())):
        out.append("- %s: %d" % (sFormat, i))
    iAudio = sum(1 for b in lBooks if "Audiobook" in formats(b))
    iTouch = sum(1 for b in lBooks if {"Braille", "Large print"} & set(formats(b)))
    out += ["", "In all, %s an audio edition, and %s a braille or large-print edition." % (
        plural(iAudio, "book") + (" has" if iAudio == 1 else " have"), plural(iTouch, "book") + (" has" if iTouch == 1 else " have")), "",
            "### Where the books are available {#stats-source}", "", "Counted by each book's main link.", ""]
    for sSource, i in sorted(collections.Counter(mainSource(b) for b in lBooks).items(), key=lambda t: (-t[1], t[0].lower())):
        out.append("- %s: %d" % (sSource, i))
    out += ["", "### Most books by one author {#stats-authors}", "", "Authors with three or more books here, most first.", ""]
    for (sName, sRef), lMine in sorted(dAuthors.items(), key=lambda t: (-len(t[1]), surnameKey(t[0][0]))):
        if len(lMine) >= 3: out.append("- [%s](#by-%s): %d" % (sName, sRef, len(lMine)))
    return "\n".join(out) + "\n"


def writeBooks(dPage, lBooks):
    lBooks = sorted(lBooks, key=lambda b: titleKey(b["title"]))
    dAuthors = collections.OrderedDict()
    for b in sorted(lBooks, key=lambda b: titleKey(b["title"])): dAuthors.setdefault(authorOf(b), []).append(b)
    sHead = dPage["head"]
    sHead = re.sub(r'(subtitle: "A Directory of )\d+( Books)', r"\g<1>%d\2" % len(lBooks), sHead, count=1)
    sHead = re.sub(r"This directory lists \d+ books written by \d+ authors", "This directory lists %d books written by %d authors" % (len(lBooks), len(dAuthors)), sHead, count=1)
    lLetters = sorted({letterOf(b["title"]) for b in lBooks}, key=lambda s: (s != "0-9", s))
    out = [sHead.rstrip("\n"), "", "## Table of Contents {#table-of-contents}", "", "- [Introduction](#introduction)", "- [By the Numbers](#by-the-numbers)",
           "- Books by letter: " + ", ".join("[%s](#letter-%s)" % (s, s.lower()) for s in lLetters),
           "- [Books by Category](#books-by-category)", "- [Books by Year](#books-by-year)", "- [Books by Author](#books-by-author)", "",
           numbers(lBooks, dAuthors).rstrip("\n"), ""]
    for sLetter in lLetters:
        out += ["## %s {#letter-%s}" % (sLetter, sLetter.lower()), ""]
        for b in [b for b in lBooks if letterOf(b["title"]) == sLetter]: out.append(bookEntry(b))
    out += ["## Books by Category {#books-by-category}", "", "Categories in alphabetical order, each with its books ordered by title.", ""]
    for sCat in sorted({categoryOf(b) for b in lBooks}, key=str.lower):
        lMine = [b for b in lBooks if categoryOf(b) == sCat]
        out += ["### %s (%s) {#category-%s}" % (sCat, plural(len(lMine), "book"), slug(sCat)), ""]
        out += ["- [%s](#%s), %s" % (b["title"], b["anchor"], authorOf(b)[0]) for b in lMine] + [""]
    out += ["## Books by Year {#books-by-year}", "", "Newest first, each year's books ordered by title; books whose year is not listed come last.", ""]
    for iYear in sorted({yearOf(b) for b in lBooks if yearOf(b)}, reverse=True):
        lMine = [b for b in lBooks if yearOf(b) == iYear]
        out += ["### %d (%s) {#year-%d}" % (iYear, plural(len(lMine), "book"), iYear), ""] + ["- [%s](#%s), %s" % (b["title"], b["anchor"], authorOf(b)[0]) for b in lMine] + [""]
    lNone = [b for b in lBooks if not yearOf(b)]
    if lNone: out += ["### Year not listed (%s) {#year-year-not-listed}" % plural(len(lNone), "book"), ""] + ["- [%s](#%s), %s" % (b["title"], b["anchor"], authorOf(b)[0]) for b in lNone] + [""]
    out += ["## Books by Author {#books-by-author}", "", "Authors in alphabetical order by surname, each with books ordered by title. Each heading links to the author's profile in Blind Authors.", ""]
    for (sName, sRef), lMine in sorted(dAuthors.items(), key=lambda t: surnameKey(t[0][0])):
        out += ["### [%s][%s] (%s) {#by-%s}" % (sName, sRef, plural(len(lMine), "book"), sRef), ""] + ["- [%s](#%s)" % (b["title"], b["anchor"]) for b in lMine] + [""]
    # References: each book's, in page order, any extra reference an entry names, then the authors' and companions'.
    dRefs, lDone, lRefLines = dPage["refs"], set(), []
    def ref(sKey):
        if sKey in dRefs and sKey not in lDone: lRefLines.append("[%s]: %s" % (sKey, dRefs[sKey])); lDone.add(sKey)
    for sLetter in lLetters:
        for b in [b for b in lBooks if letterOf(b["title"]) == sLetter]:
            dRefs.setdefault(b["ref"], b["url"])
            ref(b["ref"])
            for sKey in re.findall(r"\]\[([^\]]+)\]", "\n".join(b["fields"].values())):
                if not sKey.startswith("au-"): ref(sKey)
    for sKey in sorted(k for k in dRefs if k.startswith("au-")): ref(sKey)
    for sKey in sorted(k for k in dRefs if k not in lDone): ref(sKey)
    return "\n".join(out).rstrip("\n") + "\n\n" + "\n".join(lRefLines) + "\n"


def addBook(lBooks, dPage, d):
    """Adds one book (a dict from the spec) to lBooks, unless a book of that title or anchor is there."""
    if any(titleKey(b["title"]) == titleKey(d["title"]) or b["anchor"] == d["anchor"] for b in lBooks):
        return False
    dFields = collections.OrderedDict()
    dFields["Author"] = "[%s][%s]" % (d["author"], d["authorref"])
    dFields["Available from"] = d["available"]
    dFields["Category"] = "[%s](#category-%s)" % (d["category"], slug(d["category"]))
    if d.get("format"): dFields["Format"] = d["format"]
    if d.get("year"): dFields["Year"] = d["year"]
    lBooks.append({"title": d["title"], "ref": d["anchor"], "anchor": d["anchor"], "description": d["summary"], "fields": dFields, "url": d["url"]})
    dPage["refs"][d["anchor"]] = d["url"]
    dPage["refs"].setdefault(d["authorref"], "https://jamalmazrui.github.io/BlindAuthors/#" + d["authorref"])
    return True


# ---------------------------------------------------------------- BlindAuthors

def authorBook(d):
    sYear = " (%s)" % d["year"] if d.get("year") else ""
    return "#### [%s%s](%s) {#%s}\n%s\nFormat: %s.\n\n" % (d["title"], sYear, d["url"], d["anchor"], d["summary"], d.get("authorformat") or d.get("format") or d["available"])


def bookYear(sBlock):
    m = re.search(r"\((\d{4})\)\]\(", sBlock)
    return int(m.group(1)) if m else 0


def addToAuthors(sText, dAuthor, lNewBooks, dCatAnchors):
    """dAuthor: name, anchor (au-...), bio, profiles; lNewBooks: spec dicts. Returns (text, shown books)."""
    sAnchor = dAuthor["anchor"]
    if ("{#%s}" % sAnchor) in sText:
        i = sText.index("{#%s}" % sAnchor)
        j = sText.index("\n### ", i) if "\n### " in sText[i:] else sText.index("\n## ", i)
        sHead, sBody = sText[i:j].split("\n#### ", 1) if "\n#### " in sText[i:j] else (sText[i:j], "")
        lShown = [("#### " + s).rstrip("\n") + "\n\n" for s in sBody.split("\n#### ")] if sBody else []
        lAll = lShown + [authorBook(d) for d in lNewBooks if ("{#%s}" % d["anchor"]) not in sText]
        lAll.sort(key=lambda s: -bookYear(s))
        lKeep = lAll[:iMaxShown]
        lAdded = [d for d in lNewBooks if any(("{#%s}" % d["anchor"]) in s for s in lKeep) and ("{#%s}" % d["anchor"]) not in sText]
        lDropped = [s for s in lShown if s not in lKeep]
        sText = sText[:i] + sHead.rstrip("\n") + "\n\n" + "".join(lKeep).rstrip("\n") + "\n" + sText[j:]
        for s in lDropped:
            sDropAnchor = re.search(r"\{#([^}]+)\}", s).group(1)
            sText = re.sub(r"(?m)^- \[[^\n]*\]\(#%s\) — [^\n]*\n" % re.escape(sDropAnchor), "", sText)
    else:
        lNewBooks = sorted(lNewBooks, key=lambda d: -int(d.get("year") or 0))
        lAdded = lNewBooks[:iMaxShown]
        sProfiles = ", ".join("[%s](%s)" % t for t in sorted([tuple(y.strip() for y in x.split("|", 1)) for x in dAuthor.get("profiles", "").split(";") if x.strip()], key=lambda t: t[0].lower()))
        sEntry = "### %s {#%s}\n%s\n%s\n\n%s" % (dAuthor["name"], sAnchor, dAuthor["bio"], ("Profiles: " + sProfiles) if sProfiles else "", "".join(authorBook(d) for d in lAdded))
        sEntry = sEntry.replace("\n\n\n", "\n\n")
        iList = sText.index("## Authors (Alphabetical by Last Name)")
        iEnd = sText.index("\n## ", iList + 5) + 1
        lHeads = [m for m in re.finditer(r"(?m)^### (.+?) \{#(au-[^}]+)\}", sText) if iList < m.start() < iEnd]
        mNext = next((m for m in lHeads if surnameKey(m.group(1)) > surnameKey(dAuthor["name"])), None)
        iAt = mNext.start() if mNext else iEnd
        if not mNext and not sText[:iAt].endswith("\n\n"): sEntry = "\n" + sEntry
        sText = sText[:iAt] + sEntry + sText[iAt:]
        lToc = list(re.finditer(r"(?m)^- \[(.+?)\]\(#(au-[^)]+)\)$", sText[:sText.index("## By the Numbers")]))
        mAfter = next((m for m in lToc if surnameKey(m.group(1)) > surnameKey(dAuthor["name"])), None)
        iToc = mAfter.start() if mAfter else lToc[-1].end() + 1
        sText = sText[:iToc] + "- [%s](#%s)\n" % (dAuthor["name"], sAnchor) + sText[iToc:]
    for d in lAdded:
        sCatHead = dCatAnchors.get(d["category"])
        if not sCatHead:
            appStats.logLine("BlindAuthors has no Books by Category group for %s; %s is shown but not grouped." % (d["category"], d["title"]), True)
            continue
        sLine = "- [%s%s](#%s) — %s" % (d["title"], " (%s)" % d["year"] if d.get("year") else "", d["anchor"], dAuthor["name"])
        i = sText.index(sCatHead) + len(sCatHead)
        j = sText.find("\n\n", i + 1)
        j = len(sText) if j < 0 else j
        lLines = [s for s in sText[i:j].strip("\n").split("\n") if s.strip()]
        lLines.append(sLine)
        lLines.sort(key=lambda s: titleKey(re.match(r"- \[(.+?)\]\(", s).group(1)))
        sText = sText[:i] + "\n" + "\n".join(lLines) + sText[j:]
    return sText, lAdded


def authorsCategoryHeads(sText):
    """BlindAuthors' Books by Category headings, by category name."""
    i = sText.index("## Books by Category")
    return {m.group(1): m.group(0) for m in re.finditer(r"(?m)^### (.+?) \{#cat-[^}]+\}", sText[i:])}


def authorsCounts(sText, lBooks):
    dAuthors = collections.Counter(authorOf(b) for b in lBooks)
    iAuthors = len(re.findall(r"(?m)^### .+ \{#au-[^}]+\}", sText))
    iShown = len(re.findall(r"(?m)^#### \[", sText))
    lCounts = list(dAuthors.values())
    lYears = [yearOf(b) for b in lBooks if yearOf(b)]
    oFormats = collections.Counter(f for b in lBooks for f in formats(b))
    sText = re.sub(r'(subtitle: "A Directory of )\d+( Creators)', r"\g<1>%d\2" % iAuthors, sText, count=1)
    sText = re.sub(r'A directory of \d+ blind or low-vision authors and \d+ of their', "A directory of %d blind or low-vision authors and %d of their" % (iAuthors, iShown), sText, count=1)
    sText = re.sub(r"This directory lists \d+ authors", "This directory lists %d authors" % iAuthors, sText, count=1)
    sText = re.sub(r"- Between them, the \d+ authors have \d+ books, about [\d.]+ each,",
                   "- Between them, the %d authors have %d books, about %.1f each," % (iAuthors, len(lBooks), len(lBooks) / max(1, iAuthors)), sText, count=1)
    iOne, iFive = sum(1 for i in lCounts if i == 1), sum(1 for i in lCounts if i >= 5)
    sText = re.sub(r"- \d+% of the authors have one book listed; \d+ authors? (has|have) five or more\.",
                   "- %d%% of the authors have one book listed; %d author%s five or more." % (round(100 * iOne / max(1, len(lCounts))), iFive, " has" if iFive == 1 else "s have"), sText, count=1)
    sText = re.sub(r"- The books span \d{4} to \d{4}; the most common form is .+?\.",
                   "- The books span %d to %d; the most common form is %s." % (min(lYears), max(lYears), oFormats.most_common(1)[0][0]), sText, count=1)
    return sText


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--roundtrip":
        sText, bCrlf = appStats.readPage(sys.argv[2])
        dPage, lBooks = readBooks(sText)
        sNew = writeBooks(dPage, lBooks)
        print("books %d; unchanged: %s" % (len(lBooks), sNew == sText))
        if sNew != sText:
            import difflib
            sys.stdout.writelines(list(difflib.unified_diff(sText.splitlines(True), sNew.splitlines(True), "page", "rewritten", n=1))[:200])
