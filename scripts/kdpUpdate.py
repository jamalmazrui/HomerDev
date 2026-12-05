r"""kdpUpdate.py -- sends each book's new EPUB, with its AI, DRM and accessibility answers, to its existing title on Kindle
Direct Publishing, applies any metadata its data file proposes, and republishes it.

HOW IT WORKS. Everything that touches KDP is kdpSubmit's and kdpBooks' own proven code, imported as they import each other: the
remembered Edge window and its sign-in, the Bookshelf reader, Save as Draft and Save and Continue with their confirmations, the
upload and its receipt, the AI answers, DRM with its consent box, and Publish with its acknowledgement. What this script adds is
the choice of books, a check before any browser opens, and the answers for each book:

  - the manuscript is results\<book>.epub, which buildBooks made and audited; it is uploaded only when KDP does not hold that
    exact file (a receipt per book in data\receipts\ records what was sent, as kdpSubmit's receipt does for one book);
  - the cover is left as KDP holds it;
  - the AI answers come from configs\books.inix -- aiTextExtent and aiImages in KDP's own words, with aiTools and aiImageTools
    -- but never disclose less than KDP already holds: for text, images and translations the stronger of the catalog's answer
    and KDP's current one is given, and a tool already named on KDP is never removed (version 3, after the 14:27 survey found
    the books' own earlier disclosures stronger than the catalog's in several places); a book with no AI either way is No;
  - DRM is No, with its consent box, so every book can also be bought as a DRM-free EPUB, as kdpBooks does;
  - the accessibility answer is measured from the manuscript: whether all, some or none of its pictures have descriptions;
  - the Details and Pricing tabs change only where the book's data\books file proposes something KDP does not hold, by
    kdpBooks' own test (description, keywords, categories, price, the Adult-only answer).

A book is skipped before the browser opens when its EPUB is missing, older than its manuscript, or not passed by its audit,
or when its data file has no title ID; and after the Bookshelf is read, when KDP shows an update of it in review, which locks
it.

USAGE
  scripts\kdpUpdate.cmd                                 THE EVERYDAY COMMAND: builds any book that changed, then sends to KDP
                                                        only the books that changed since their last submission
  scripts\kdpUpdate.cmd --list                          list every book and whether it is ready; no browser
  scripts\kdpUpdate.cmd --survey                        read each title's Content tab and record what KDP holds; change nothing
  scripts\kdpUpdate.cmd --book Returning_Alive --no-publish   one book, stopping at the saved draft
  scripts\kdpUpdate.cmd --book Returning_Alive          one book, published
  scripts\kdpUpdate.cmd --limit 4                       the next four ready books
  scripts\kdpUpdate.cmd                                 every ready book
--book takes a folder name, an ASIN or the start of a title, and may be given more than once; --except leaves books out the
same way. --ask asks before each Publish.
--reupload sends the EPUB even when the receipt says KDP holds it. Unknown options stop the script before it does anything.
--yes answers the question below for a run nobody is watching.

ASKED FIRST (5 December 2026, version 13). Jamal ran kdpUpdate meaning to run kdpReport, the read-only report, and
22 books were set to be sent and published before anything said so. Publishing cannot be taken back: a submitted update
goes into KDP's review and then live. So before Edge opens, the run now lists the books it will send, with why each
counts as changed -- its manuscript or pictures, its build, or its answers (catalog entry or proposed metadata) -- and
asks for yes at the console. Anything else, or no console to ask at, stops it with nothing sent. --survey, --list and
--record change nothing on KDP and are not asked about.

WHAT COUNTS AS CHANGED (version 11, 9 October 2026). A book is sent only when something in it changed since its last
submission: its sources -- the manuscript, cover, pictures and the other files in its folder, by content, never by name
or time -- or the answers kdpUpdate gives from its catalog entry and data file. The fingerprints are kept in
data\\receipts\\<book>.inix, so an unchanged book's pages on KDP are never opened, and a run with nothing changed does not
open Edge at all. --republish sends a book anyway. --record writes the current fingerprints as what KDP holds, without
opening KDP, for books known to be current there.

Every run writes logs\MyBooks-kdpUpdate-<date>-<time>.log, every step as it happens. Exit codes: 0 every chosen book done;
2 options wrong or no book ready; 3 no sign-in; 4 crash; 5 some book kept as a draft, blocked, locked or of unknown outcome,
listed at the end.
"""

import datetime, hashlib, json, os, platform, re, subprocess, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kdpSubmit as k
import kdpBooks as kb

iProcessingMinutes = 20
lFlags = ["--ask", "--book", "--except", "--limit", "--list", "--no-build", "--no-publish", "--record", "--republish", "--reupload", "--survey", "--yes"]
lValueFlags = ["--book", "--except", "--limit"]
sContentButton = "data-assets-interior-file-upload-browse-button-announce"
sVersion = "2026-12-05 version 13: before any book is sent, the run says which books and why each counts as changed, and asks for yes at the console (--yes answers it); a closed Edge window stops the run and names the books not reached, rather than calling them locked; version 12: a run record in data\\kdpUpdate-run.inix, naming a book a previous run left in progress; version 11: a book is unchanged when its sources' and answers' fingerprints match its last submission, whatever its EPUB's build time; staleness is the audit's sources fingerprint, not file times; --record writes the current fingerprints without opening KDP; version 10: readiness requires the audited EPUB fingerprint, a book unchanged since its last submission is not sent, only a submission counts as one, DRM failure blocks Publish, royalty follows the $2.99-$12.99 band; version 9: an AI answer the author has confirmed (aiConfirmed) is given exactly, even below what KDP holds; version 8: a recent submission is also known from the upload receipt, which survives a replaced data file; version 7: a title that will not open within 72 hours of being submitted is reported as in review, not as a problem; version 6: a book built by its own project, such as Blind Vibe Coding, is read from there, and a title with no ASIN is found on the Bookshelf by its title ID; version 5: when KDP stays on the Content tab without naming a problem, the boxes are checked again and the step tried once more; a live title with an update in review is reported as such; version 4: a title KDP shows as Publishing is locked like one In Review, and is not opened; version 3: AI answers never disclose less than KDP already holds, read live before answering; version 2: a manuscript dated in the future, as an unzipped one can be, no longer counts as newer than its EPUB; version 1 was the first, built on kdpSubmit version 36 and kdpBooks version 14"

sProject = k.sProject


def log(sText): return k.log(sText)
def say(sText): return k.say(sText)


def plural(iCount, sOne, sMany=""):
    """1 book, 2 books."""
    return str(iCount) + " " + (sOne if iCount == 1 else (sMany or sOne + "s"))


def optionValues(sFlag):
    """Every value given after a flag that may repeat, such as --book."""
    return [sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a == sFlag]


def checkOptions():
    """Stops on an unknown option or a value flag with nothing after it, before anything is done."""
    for i, a in enumerate(sys.argv[1:], 1):
        if a.startswith("--") and a not in lFlags: return "Unknown option " + a + ". Allowed: " + " ".join(lFlags) + "."
        if a in lValueFlags and (i + 1 >= len(sys.argv) or sys.argv[i + 1].startswith("--")): return a + " needs a value after it."
    if "--limit" in sys.argv and not optionValues("--limit")[0].isdigit(): return "--limit needs a whole number."
    return ""


def catalog():
    """[(folder name, catalog entry)] for every book in configs\\books.inix, in order by title."""
    dAll = k.readInix(os.path.join(sProject, "configs", "books.inix"))
    lBooks = [(sRoot, d) for sRoot, d in dAll.items() if isinstance(d, dict) and d.get("title")]
    return sorted(lBooks, key=lambda t: re.sub(r"^(a|an|the)\s+", "", t[1]["title"].lower()))


def royaltyFor(sPrice, sCurrent):
    """The royalty plan for a US price: 70% only within KDP's band for it, $2.99 to $12.99, and 35% outside it, either way.
    WHY (8 October 2026, from an audit by another AI): the update paths chose 70% for any price of $2.99 or more, with no
    ceiling, and kept 70% for a price lowered below $2.99, both of which KDP refuses. With no price, the current plan."""
    try: fPrice = float(sPrice)
    except (TypeError, ValueError): return sCurrent
    if fPrice != fPrice or fPrice <= 0: return sCurrent
    return "70%" if 2.99 <= fPrice <= 12.99 else "35%"


def fileSha(sPath):
    """The SHA-256 fingerprint of a file, or "" when it is missing."""
    return hashlib.sha256(open(sPath, "rb").read()).hexdigest() if os.path.exists(sPath) else ""


def auditProblem(sRoot, sEpub):
    """Why the book's audit does not approve the EPUB in results, or "" when it does. One rule for both submitters
    (30 October 2026): it lives in kdpSubmit.auditProblem, where kdpSubmit uses it too."""
    return k.auditProblem(sRoot, sEpub, sProject)


def auditReady(sRoot):
    """Whether the book's audit approves the exact EPUB in results."""
    return not auditProblem(sRoot, os.path.join(sProject, "results", sRoot + ".epub"))


def answersKey(dBook, sData):
    """A fingerprint of everything kdpUpdate answers from: the book's catalog entry and its data file's [proposed]
    section. A change in either means KDP has something new to be told."""
    dProposed = k.readInix(sData).get("proposed", {}) if os.path.exists(sData) else {}
    return hashlib.sha256(json.dumps([dBook, dProposed], sort_keys=True, default=str).encode("utf-8")).hexdigest()


def auditSourcesSha(sRoot):
    """The sources fingerprint the book's audit recorded when its EPUB was built, or "" for an audit from before 9 October."""
    sAudit = os.path.join(sProject, "results", sRoot + "-audit.md")
    if not os.path.exists(sAudit): return ""
    with open(sAudit, encoding="utf-8-sig") as f: oMatch = re.search(r"(?m)^- Sources SHA-256: ([0-9a-f]{64})", f.read())
    return oMatch.group(1) if oMatch else ""


def auditBuildKey(sRoot):
    """The build fingerprint the book's audit recorded -- its sources, catalog entry, data, the templates used, the
    Pandoc version and the build format -- or "" when the audit has none."""
    sAudit = os.path.join(sProject, "results", sRoot + "-audit.md")
    if not os.path.exists(sAudit): return ""
    with open(sAudit, encoding="utf-8-sig") as f: oMatch = re.search(r"(?m)^- Build SHA-256: ([0-9a-f]{64})", f.read())
    return oMatch.group(1) if oMatch else ""


def recordReceipt(dState, sHow):
    """Writes the book's [submission]: when, how, and the fingerprints of what KDP now holds."""
    dReceipt = k.readInix(receiptFile(dState["root"])) if os.path.exists(receiptFile(dState["root"])) else {}
    dReceipt["submission"] = {"at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "how": sHow, "epubSha": dState["sha"],
                              "sourcesSha": dState["sources"], "buildKey": dState.get("buildKey", ""), "answersKey": dState["answersKey"]}
    os.makedirs(os.path.dirname(receiptFile(dState["root"])), exist_ok=True)
    k.writeInix(receiptFile(dState["root"]), dReceipt)
    return True


def receiptFile(sRoot):
    """The book's receipt in data\\receipts: its uploads, and its submissions."""
    return os.path.join(sProject, "data", "receipts", sRoot + ".inix")


def bookState(sRoot, dBook):
    """What the run needs to know about one book before a browser opens, with every reason it cannot go yet."""
    sEpub = os.path.join(sProject, "results", sRoot + ".epub")
    # A book built by a project of its own (externalProject in its catalog entry) keeps its manuscript there.
    sManuscript = os.path.join(dBook["externalProject"], sRoot + ".md") if dBook.get("externalProject") else os.path.join(sProject, "books", sRoot, sRoot + ".md")
    sData = os.path.join(sProject, "data", "books", sRoot + ".inix")
    dKdp = k.readInix(sData).get("kdp", {}) if os.path.exists(sData) else {}
    lProblems = []
    if not os.path.exists(sEpub): lProblems.append("no EPUB in results; run scripts\\buildBooks.cmd")
    # A manuscript dated in the future was unzipped, not edited: a zip stores times without a time zone, so a project zipped
    # on a computer hours ahead arrives dated hours ahead (7 October 2026). Only a manuscript dated in the past, after its
    # EPUB, means the EPUB is stale.
    elif auditSourcesSha(sRoot) and auditSourcesSha(sRoot) != k.bookSourcesSha(os.path.dirname(sManuscript)): lProblems.append("the manuscript, cover or pictures changed since its EPUB was built; run scripts\\buildBooks.cmd")
    elif not auditSourcesSha(sRoot) and os.path.exists(sManuscript) and os.path.getmtime(sEpub) < os.path.getmtime(sManuscript) <= time.time() + 300: lProblems.append("the manuscript is newer than its EPUB; run scripts\\buildBooks.cmd")
    elif auditProblem(sRoot, sEpub): lProblems.append(auditProblem(sRoot, sEpub))
    if not dKdp.get("titleId"): lProblems.append("no KDP title ID in data\\books\\" + sRoot + ".inix; run scripts\\kdpBooks.cmd --export")
    # UNCHANGED SINCE ITS LAST SUBMISSION (8 October 2026, from an audit by another AI): a run used to open, save and
    # republish every unlocked book though nothing in it had changed, each time starting another KDP review.
    # BY CONTENT, NOT BY BUILD (9 October 2026): the EPUB's own fingerprint changed with every build, its time stamp
    # and identifier with it, so a rebuild of all the books made every one look changed and a run visited all of them.
    # A book is now unchanged when its sources -- manuscript, cover, pictures -- and the answers kdpUpdate gives match
    # its last submission. A receipt from before this records only the EPUB, which still counts when it matches.
    sSha, sKey, sSources = fileSha(sEpub), answersKey(dBook, sData), k.bookSourcesSha(os.path.dirname(sManuscript))
    dSubmitted = k.readInix(receiptFile(sRoot)).get("submission", {}) if os.path.exists(receiptFile(sRoot)) else {}
    # BY BUILD, NOT BY SOURCES ALONE (11 October 2026, from an audit): a fix to a template, the navigation or the build
    # changes the EPUB while the manuscript stays the same, and source equality skipped that improved book. The audit's
    # build fingerprint covers sources, templates, catalog entry and Pandoc version without the time stamps that change
    # with every rebuild, so it is compared when the receipt has one; a receipt from before this still compares sources.
    sBuild = auditBuildKey(sRoot)
    bSameSources = bool(sSources) and dSubmitted.get("sourcesSha") == sSources
    bSameBuild = bool(sBuild) and dSubmitted.get("buildKey") == sBuild
    bSameEpub = bool(sSha) and dSubmitted.get("epubSha") == sSha
    bUnchanged = (bSameEpub or (bSameBuild if dSubmitted.get("buildKey") else bSameSources)) and dSubmitted.get("answersKey") == sKey
    # WHY IT COUNTS AS CHANGED, IN WORDS (5 December 2026): a run that chose all 22 books said only that they were ready,
    # so whether a manuscript, the build or an answer had changed could not be told from its log.
    lWhy = []
    if not dSubmitted: lWhy.append("no submission recorded")
    elif not bUnchanged:
        if not bSameEpub and not (bSameBuild if dSubmitted.get("buildKey") else bSameSources):
            if dSubmitted.get("sourcesSha") and dSubmitted.get("sourcesSha") != sSources: lWhy.append("its manuscript, cover or pictures")
            elif dSubmitted.get("buildKey") and dSubmitted.get("buildKey") != sBuild: lWhy.append("its build (template, navigation, catalog entry or Pandoc)")
            else: lWhy.append("its EPUB")
        if dSubmitted.get("answersKey") != sKey: lWhy.append("its answers (catalog entry or proposed metadata)")
    return {"sha": sSha, "answersKey": sKey, "sources": sSources, "buildKey": sBuild, "unchanged": bUnchanged, "root": sRoot, "title": dBook["title"], "epub": sEpub, "manuscript": sManuscript, "data": sData, "titleId": dKdp.get("titleId", ""), "asin": dKdp.get("asin", ""), "problems": lProblems, "why": lWhy, "submittedAt": dSubmitted.get("at", "")}


def chosen(lStates):
    """The books --book names, or all; --limit then keeps the first that many ready ones."""
    lWanted = [s.lower() for s in optionValues("--book")]
    def named(d, lNames): return any(w in (d["root"].lower(), d["asin"].lower()) or d["title"].lower().startswith(w) or d["root"].lower().startswith(w) for w in lNames)
    if lWanted: lStates = [d for d in lStates if named(d, lWanted)]
    # --except leaves books out, the way --book picks them (9 October 2026): "--record --except Blind_Vibe_Coding" records
    # every other book as what KDP holds.
    lExcept = [s.lower() for s in optionValues("--except")]
    if lExcept: lStates = [d for d in lStates if not named(d, lExcept)]
    if "--limit" in sys.argv:
        iLimit, lKept = int(optionValues("--limit")[0]), []
        for d in lStates:
            if d["problems"] or len([x for x in lKept if not x["problems"]]) < iLimit: lKept.append(d)
        lStates = lKept
    return lStates


def aiAnswers(dBook):
    """KDP's AI answers for one book, in the shape kdpSubmit's answerAiContent reads. AI-assisted text alone is not asked for by
    KDP, so a book with no AI-generated text and no AI-generated image is answered No."""
    sText = (dBook.get("aiTextExtent", "") or "None").strip()
    sImages = (dBook.get("aiImages", "") or "None").strip()
    bText, bImages = not sText.lower().startswith("none"), not sImages.lower().startswith("none")
    lTools = []
    if bText and dBook.get("aiTools", "").strip(): lTools.append(dBook["aiTools"].strip())
    if bImages and dBook.get("aiImageTools", "").strip() and dBook["aiImageTools"].strip() not in lTools: lTools.append(dBook["aiImageTools"].strip())
    return {"used": "Yes" if (bText or bImages) else "No", "texts": sText, "images": sImages, "translations": "None", "tools": ", ".join(lTools)}


def extentRank(sAnswer):
    """An AI extent as (amount, editing), so two can be compared: amount 0 none, 1 some sections or one or a few, 2 the entire
    work or many; editing 1 for minimal or no editing, the stronger disclosure, 0 for extensive. Takes the catalog's words or
    KDP's own codes (ENTIRE_AND_MINIMAL); None when no answer is given."""
    s = (sAnswer or "").strip().lower().replace("_", " ")
    if not s: return None
    if s.startswith("none"): return (0, 0)
    iAmount = 2 if re.search(r"\b(entire|many)\b", s) else 1
    return (iAmount, 1 if "minimal" in s else 0)


def extentWords(tRank, sKind):
    """KDP's words for a rank: ('Entire work', 'with minimal or no editing') and so on; images say One or a few, and Many."""
    if not tRank or tRank[0] == 0: return "None"
    sAmount = {("text", 1): "Some sections", ("text", 2): "Entire work", ("images", 1): "One or a few", ("images", 2): "Many", ("translations", 1): "Some sections", ("translations", 2): "Entire work"}[(sKind, tRank[0])]
    return sAmount + ", with " + ("minimal or no editing" if tRank[1] else "extensive editing")


def mergedExtent(sCatalog, sKdp, sKind):
    """The answer to give: never less than KDP already holds. The stronger of the catalog's answer and KDP's current one."""
    lRanks = [r for r in (extentRank(sCatalog), extentRank(sKdp)) if r is not None]
    return extentWords(max(lRanks), sKind) if lRanks else "None"


def toolsMissing(sWanted, lHeld):
    """The tools named in the catalog that no box on KDP names yet, matched loosely: Claude is held by 'Claude.AI'."""
    lHeldLower = [h.strip().lower() for h in lHeld if h.strip()]
    return [t.strip() for t in sWanted.split(",") if t.strip() and not any(t.strip().lower() in h or h in t.strip().lower() for h in lHeldLower)]


def aiWanted(dBook, dNow):
    """The AI answers to give for text, images and translations, from the catalog and what KDP holds now (dNow: KDP's own
    codes, such as MANY_AND_MINIMAL, or "" for no answer). An answer the author has confirmed (aiConfirmed in
    configs\\books.inix: text, images, translations) is given exactly, even below KDP's: on 7 October 2026 the author said
    the only images made with AI are the covers, so books that had declared "Many" AI images now declare one or a few.
    Every other answer never discloses less than KDP holds."""
    dKeys = {"images": "aiImages", "text": "aiTextExtent", "translations": ""}
    setConfirmed = {x.strip().lower() for x in dBook.get("aiConfirmed", "").split(",") if x.strip()}
    dWanted = {}
    for sKind, sKey in dKeys.items():
        sCatalog = dBook.get(sKey, "") if sKey else "None"
        dWanted[sKind] = extentWords(extentRank(sCatalog) or (0, 0), sKind) if sKind in setConfirmed else mergedExtent(sCatalog, dNow.get(sKind, ""), sKind)
    return dWanted


def answerAiMerged(page, dBook):
    """KDP's AI questions: reads the current answers and gives aiWanted's -- an answer the author confirmed exactly, any
    other never less than KDP holds -- adding any catalog tool not yet named and leaving named tools in place. Uses
    kdpSubmit's clickAria and setSelectByWords."""
    dKinds = {"text": ("aiTextExtent", "aiTools", "texts"), "images": ("aiImages", "aiImageTools", "images"), "translations": ("", "", "")}
    def current(sKind):
        oSelect = page.locator("#generative-ai-questionnaire-" + sKind)
        return oSelect.first.input_value() if oSelect.count() else ""
    dNow = {sKind: current(sKind) for sKind in dKinds}
    dWanted = aiWanted(dBook, dNow)
    log("AI answers: KDP holds " + str(dNow) + "; giving " + str(dWanted))
    if all(v == "None" for v in dWanted.values()):
        say("AI-generated content: no.")
        return k.clickAria(page, "AI-generated content used", "radio", "No")
    say("AI-generated content: yes; " + "; ".join(sKind + " " + v for sKind, v in dWanted.items() if v != "None") + ".")
    if not k.clickAria(page, "AI-generated content used", "radio", "Yes"): return False
    time.sleep(2)
    for sKind, sAnswer in dWanted.items():
        oSelect = page.locator("#generative-ai-questionnaire-" + sKind)
        if not oSelect.count():
            k.unresolved("AI " + sKind + " extent", "no menu found for it")
            continue
        if extentRank(current(sKind)) == extentRank(sAnswer):
            log("KEPT AI " + sKind + " extent = " + sAnswer)
            continue
        lWords = ["none"] if sAnswer == "None" else [sAnswer.split(",")[0].lower(), "minimal" if "minimal" in sAnswer else "extensive"]
        k.setSelectByWords(page, "AI " + sKind + " extent", oSelect.first, lWords)
        time.sleep(1)
    for sKind, (sExtentKey, sToolKey, sLabel) in dKinds.items():
        if not sLabel or dWanted[sKind] == "None": continue
        oBoxes = page.get_by_label(re.compile("AI-generated " + sLabel, re.I))
        lVisible = [oBoxes.nth(i) for i in range(oBoxes.count()) if oBoxes.nth(i).is_visible()]
        lHeld = [o.input_value() for o in lVisible]
        lMissing = toolsMissing(dBook.get(sToolKey, ""), lHeld)
        if not lMissing and any(h.strip() for h in lHeld):
            log("KEPT AI tools for " + sLabel + ": " + "; ".join(h for h in lHeld if h.strip()))
            continue
        if not lMissing:
            k.unresolved("AI tool for " + sLabel, "KDP asks which tool made the AI-generated " + sLabel + ", and neither KDP nor configs\\books.inix names one")
            continue
        lEmpty = [o for o in lVisible if not o.input_value().strip()]
        for sTool in lMissing:
            if lEmpty:
                oBox = lEmpty.pop(0)
                oBox.click()
                oBox.fill(sTool)
            elif lVisible:
                oBox = lVisible[0]
                oBox.click()
                oBox.fill(oBox.input_value().strip() + ", " + sTool)
            else:
                k.unresolved("AI tool for " + sLabel, "no box to name " + sTool + " in")
                continue
            oBox.press("Tab")
            time.sleep(1)
            log("ADDED AI tool for " + sLabel + ": " + sTool)
    return True


def pictureDescriptions(sManuscript):
    """KDP's accessibility answer about pictures, measured from the manuscript: the start of the label KDP shows for all, some or
    none of the informative pictures having a description. A book without pictures has nothing undescribed, so it is all."""
    if not os.path.exists(sManuscript): return "i don't know"
    with open(sManuscript, encoding="utf-8-sig") as f: sText = f.read()
    lAlts = re.findall(r"!\[([^\]]*)\]\(", sText)
    iDescribed = sum(1 for s in lAlts if s.strip())
    if not lAlts or iDescribed == len(lAlts): return "all informative images"
    return "some informative images" if iDescribed else "none of the informative images"


def answersFor(dState, dBook, dFile):
    """kdpSubmit's answers dictionary for one existing title, as kdpBooks builds it, with this book's AI answers added."""
    dKdp, dProposed = dFile.get("kdp", {}), dFile.get("proposed", {})
    sPrice = dProposed.get("priceUsd", "").strip()
    return {"title": dKdp.get("title", ""), "subtitle": dKdp.get("subtitle", ""), "author": dKdp.get("author", "") or dBook.get("author", ""), "language": dKdp.get("language", "English"), "editionNumber": dKdp.get("edition", ""),
            "description": dProposed.get("description", "").strip() or dKdp.get("description", ""), "keywords": k.inixList(dProposed.get("keywords", "")) or k.inixList(dKdp.get("keywords", "")),
            "categories": k.inixList(dProposed.get("categories", "")) or k.inixList(dKdp.get("categories", "")),
            "drm": "No", "kdpSelect": dKdp.get("kdpSelect", "No"), "royalty": royaltyFor(sPrice, dKdp.get("royalty", "")), "priceUsd": sPrice or dKdp.get("priceUsd", ""),
            "territories": "All", "aiContent": aiAnswers(dBook), "manuscriptFile": os.path.relpath(dState["epub"], sProject)}


def useReceiptOf(sRoot):
    """Points kdpSubmit's upload receipt at this book's own file, data\\receipts\\<book>.inix."""
    sPath = os.path.join(sProject, "data", "receipts", sRoot + ".inix")
    k.receiptPath = lambda: (os.makedirs(os.path.dirname(sPath), exist_ok=True), sPath)[1]
    return sPath


def openTab(page, sId, sTab):
    """Opens one tab of an existing title and waits for it; False when KDP will not open it (an update in review locks it)."""
    try:
        page.goto(k.sTitleSetup + sId + "/" + sTab, wait_until="domcontentloaded")
    except Exception as oError:
        log("Opening the " + sTab + " tab of " + sId + " was interrupted: " + str(oError).splitlines()[0][:160])
    for iTick in range(30):
        time.sleep(1)
        if sId in page.url and k.tabLooksReady(page, sTab): break
        if "bookshelf" in page.url and sId not in page.url: break
    bOpen = sId in page.url and k.tabLooksReady(page, sTab)
    if not bOpen: log("KDP did not open the " + sTab + " tab of " + sId + "; URL " + page.url)
    time.sleep(2)
    return bOpen


def applyDetails(page, lWanted):
    """The Details tab changes kdpBooks makes, through kdpSubmit's routines, for whatever the data file proposes."""
    d = k.dAnswers
    if "description" in lWanted:
        say("Description.")
        k.fillDescription(page)
    if "keywords" in lWanted:
        say(plural(len(d["keywords"]), "keyword") + ".")
        for iIndex, sKeyword in enumerate((d["keywords"] + [""] * 7)[:7]): k.fillText(page, "Keyword " + str(iIndex + 1), ["#data-keywords-" + str(iIndex)], sKeyword)
    if "Adult-only answer" in lWanted:
        say("Adult-only question: No.")
        k.clickRadio(page, "Adult content: No", ["input[name='data[is_adult_content]-radio'][value=false]"])
        time.sleep(2)
    if "categories" in lWanted or "Adult-only answer" in lWanted:
        say("Categories; this takes about a minute.")
        k.closeNotice(page)
        k.chooseCategories(page)
    k.logMessages(page, "details changed")
    return k.saveDraft(page)


def fillContentFor(page, dState, dBook, sAccessibility):
    """The Content tab of an existing title: DRM No with consent, the EPUB when KDP lacks this exact file, the AI answers,
    the accessibility answer, the confirmation box, then Save as Draft. The cover is left as KDP holds it."""
    if not k.onTab(page, "content"): return k.unresolved("Content tab", "not on the Content page (URL " + page.url + ")")
    k.dumpControls(page, "content, before filling")
    say("DRM: No, with the consent box.")
    if not k.setDrm(page, True): k.unresolved("DRM", "No DRM, with its confirmation box, could not be confirmed; the book stays a draft")
    bManuscript, bCover, sJoined = k.uploadsDone(page)
    sName = os.path.basename(dState["epub"])
    if k.assetNeedsUpload("Manuscript", dState["epub"], bManuscript and sName.lower() in sJoined):
        if not k.uploadFile(page, "Manuscript", dState["epub"], sContentButton, r"manuscript .*uploaded successfully"): return False
    else:
        say("KDP already holds this EPUB; not uploading it again.")
    dtEnd = datetime.datetime.now() + datetime.timedelta(minutes=iProcessingMinutes)
    while datetime.datetime.now() < dtEnd and not k.uploadsDone(page)[0]: time.sleep(10)
    if not k.uploadsDone(page)[0]: k.unresolved("Manuscript", "KDP had not finished processing the EPUB after " + str(iProcessingMinutes) + " minutes")
    answerAiMerged(page, dBook)
    say("Accessibility: " + sAccessibility + " have a description.")
    k.chooseAccessibilityRadio(page, sAccessibility)
    if page.locator("[role=checkbox]").count(): k.clickAria(page, "Confirmation that the answers are accurate", "checkbox", "I confirm that my answers are accurate")
    k.confirmAnswers(page)
    k.dumpControls(page, "content, after filling")
    k.logMessages(page, "content filled")
    return k.saveDraft(page)


def surveyBook(page, dState, dFile):
    """Reads one title's Content tab and records what KDP holds in the data file's [kdpContent] section; changes nothing."""
    if not openTab(page, dState["titleId"], "content"): return "locked"
    k.dumpControls(page, "survey of the content tab")
    lMessages = k.pageMessages(page)
    lChosen = page.evaluate("""() => Array.from(document.querySelectorAll('input:checked, select')).map(o => {
        const l = o.labels && o.labels.length ? o.labels[0].innerText : (o.getAttribute('aria-label') || o.name || o.id || '');
        const v = o.tagName === 'SELECT' ? (o.options[o.selectedIndex] ? o.options[o.selectedIndex].text : '') : (o.value || '');
        return (l || '').replace(/\\s+/g, ' ').trim().slice(0, 100) + ' = ' + (v || '').trim().slice(0, 80); })""")
    sManuscript = next((t for t in lMessages if re.search(r"manuscript", t, re.I)), "")
    dFile["kdpContent"] = {"readOn": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "manuscript": sManuscript[:300], "chosen": "\n".join(lChosen[:40]), "messages": "\n".join(t[:200] for t in lMessages[:20])}
    k.writeInix(dState["data"], dFile)
    say(dState["title"][:60] + ": " + (sManuscript[:120] or "no manuscript message shown") + ".")
    return "surveyed"


def recentlySubmitted(sData, iHours=72):
    """Whether kdpUpdate submitted this book within the last iHours. KDP locks a title for its review at once, but its
    Bookshelf can still show it plain Live for an hour or more, so a title that will not open soon after a submission is
    in review, not in trouble. Two records say so, either will do: the [review] updated line in data\\books\\<book>.inix,
    and the [submission] record in data\\receipts\\<book>.inix. Only a submission counts, never an upload alone (8 October
    2026, from an audit by another AI: an upload followed by a failed save had counted as submitted), and a time in the
    future is no evidence."""
    def within(sStamp, sFormat):
        try: nAge = (datetime.datetime.now() - datetime.datetime.strptime(sStamp, sFormat)).total_seconds()
        except ValueError: return False
        return -300 <= nAge < iHours * 3600
    sLine = k.readInix(sData).get("review", {}).get("updated", "") if os.path.exists(sData) else ""
    oMatch = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}) submitted", sLine)
    if oMatch and within(oMatch.group(1), "%Y-%m-%d %H:%M"): return True
    sReceipt = os.path.join(os.path.dirname(os.path.dirname(sData)), "receipts", os.path.basename(sData))
    sAt = k.readInix(sReceipt).get("submission", {}).get("at", "").strip() if os.path.exists(sReceipt) else ""
    return bool(sAt) and within(sAt[:19], "%Y-%m-%d %H:%M:%S")


def noteLive(lStates, dRows, dRowsById):
    """Records when each submitted update is first seen live: the Bookshelf shows the book plain Live, with no update in
    review or publishing, after the submission its receipt records. WHY (8 October 2026): a run knew when it submitted a
    book but never when the update went live; KDP's email ("now live and available") does not settle it, since it adds
    that a republished book's changes follow later. Mastery in Men's Tennis, submitted at 11:36, was live by 12:57, though
    KDP quotes 24 to 72 hours; the receipts now measure it, book by book. Returns the number newly seen live."""
    iLive = 0
    for d in lStates:
        sReceipt = receiptFile(d["root"])
        if not os.path.exists(sReceipt): continue
        dReceipt = k.readInix(sReceipt)
        dSub = dReceipt.get("submission", {})
        if not dSub.get("at") or dSub.get("liveBy"): continue
        r = dRows.get(d["asin"], {}) if d.get("asin") else dRowsById.get(d.get("titleId", ""), {})
        sStatus = r.get("status", "")
        if r.get("review") or not re.search(r"\blive\b", sStatus, re.I) or re.search(r"review|publishing", sStatus, re.I): continue
        dSub["liveBy"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            nHours = (datetime.datetime.now() - datetime.datetime.strptime(dSub["at"][:19], "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
            dSub["hoursToLive"] = "at most %.1f" % nHours
        except ValueError:
            pass
        k.writeInix(sReceipt, dReceipt)
        log("Live: " + d["root"] + ", submitted " + dSub["at"] + ", seen live " + dSub["liveBy"])
        iLive += 1
    if iLive: say(plural(iLive, "update") + " submitted earlier now live on KDP, recorded in data\\receipts.")
    return iLive


def manuscriptCheck(lMessages):
    """What KDP's own manuscript check said, from the page messages, the latest first: its count of possible spelling
    errors, that it found none, or that it was unavailable; "" when it said nothing. WHY (8 October 2026): KDP reported 14
    possible spelling errors in one book and could not check two others, and a run's outcome list said only "submitted"."""
    for sText in reversed(lMessages):
        oFound = re.search(r"We found (\d+) possible spelling error", sText)
        if oFound: return "KDP found " + oFound.group(1) + " possible spelling error" + ("" if oFound.group(1) == "1" else "s") + "; see its Quality Issues Dashboard"
        if "does not have spelling errors" in sText: return "KDP's manuscript check found no spelling errors"
        if "Manuscript check unavailable" in sText: return "KDP's manuscript check was unavailable"
    return ""


def updateBook(page, dState, dBook):
    """One title, end to end, with kdpSubmit's and kdpBooks' routines. Returns submitted, draft, blocked, locked or unknown."""
    sId = dState["titleId"]
    dFile = k.readInix(dState["data"])
    k.lUnresolved.clear()
    k.lPageMessages.clear()
    k.sBookStatus = "Live"
    useReceiptOf(dState["root"])
    k.dAnswers = answersFor(dState, dBook, dFile)
    lWanted = kb.changesWanted(dFile)
    sAccessibility = pictureDescriptions(dState["manuscript"])
    log("Book " + dState["root"] + ": title ID " + sId + ", EPUB " + dState["epub"] + ", AI " + str(k.dAnswers["aiContent"]) + ", accessibility " + sAccessibility + ", details changes " + (", ".join(lWanted) or "none"))
    if not openTab(page, sId, "details"): return "locked"
    if lWanted:
        say("Details: " + ", ".join(lWanted) + ".")
        if not applyDetails(page, lWanted): return "blocked"
    if not k.saveAndContinue(page, "content"): return "blocked"
    time.sleep(2)
    if not fillContentFor(page, dState, dBook, sAccessibility): return "blocked"
    if not k.saveAndContinue(page, "pricing"):
        # KDP asked for a box, or stayed on the tab without naming any problem (Mastery in Men's Tennis, 18:46, moments before
        # Mastery in Music Genre went through the same way): either way the boxes are checked again and the step tried once more.
        oRefusal = re.compile(r"Consent is required|check the box|confirm your answers|stayed on content", re.I)
        if not any(oRefusal.search(sItem) for sItem in k.lUnresolved): return "blocked"
        say("KDP did not leave the Content tab; checking its boxes again and trying once more.")
        if page.locator("[role=checkbox]").count(): k.clickAria(page, "Confirmation that the answers are accurate", "checkbox", "I confirm that my answers are accurate")
        time.sleep(5)
        k.lUnresolved[:] = [sItem for sItem in k.lUnresolved if not oRefusal.search(sItem)]
        if not k.setDrm(page, True): k.unresolved("DRM", "No DRM, with its confirmation box, could not be confirmed; the book stays a draft")
        k.confirmAnswers(page)
        if not k.saveAndContinue(page, "pricing"): return "blocked"
    sPrice = dFile.get("proposed", {}).get("priceUsd", "").strip()
    if any(s.startswith("price") for s in lWanted) and sPrice:
        say("Price $" + sPrice + " at " + k.dAnswers["royalty"] + ".")
        if k.dAnswers["royalty"] == "70%": k.clickRadio(page, "Royalty 70 percent", ["input[name='data[digital][royalty_rate]-radio'][value='70_PERCENT']"])
        elif k.dAnswers["royalty"] == "35%": k.clickRadio(page, "Royalty 35 percent", ["input[name='data[digital][royalty_rate]-radio'][value='35_PERCENT']"])
        k.fillText(page, "US list price", ["input[name='data[digital][channels][amazon][US][price_vat_inclusive]']"], "%.2f" % float(sPrice))
        time.sleep(2)
    sOutcome = k.finalReview(page)
    if sOutcome == "submitted": recordReceipt(dState, "submitted by kdpUpdate")
    dFile = k.readInix(dState["data"])
    sCheck = manuscriptCheck(k.lPageMessages)
    dState["check"] = sCheck
    if sCheck: dFile.setdefault("review", {})["manuscriptCheck"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M") + " " + sCheck
    dFile.setdefault("review", {})["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M") + " " + sOutcome + " by kdpUpdate" + (("; " + "; ".join(k.lUnresolved)) if k.lUnresolved else "")
    k.writeInix(dState["data"], dFile)
    log("UPDATE OUTCOME for " + dState["root"] + ": " + sOutcome)
    return sOutcome


def buildFirst():
    """THE BUILD COMES AFTER THE OPTIONS ARE CHECKED, AND ONLY FOR WHAT IS SENT (11 October 2026, from an audit).
    kdpUpdate.cmd built the whole catalog before this script read its options, so a mistyped option built every book
    and then did nothing, and --list, --survey and --record, which send nothing, built everything too. Now the build
    runs here, after the options passed: none for --no-build, --list, --survey or --record; only the named books for
    --book; every book otherwise. A failed build is logged and said; a book it left unready is then refused by its own
    readiness check below, so nothing stale is sent. Returns buildBooks' exit code, or 0 when it did not run."""
    lSkip = [s for s in ("--no-build", "--list", "--survey", "--record") if s in sys.argv]
    if lSkip:
        log("Build skipped: " + ", ".join(lSkip) + " given")
        return 0
    sBuild = os.path.join(os.path.dirname(os.path.abspath(__file__)), "buildBooks.py")
    if not os.path.isfile(sBuild):
        say("scripts\\buildBooks.py is missing, so nothing was built; books not already built are refused below.")
        return 0
    lCommand = [sys.executable, sBuild]
    if "--except" not in sys.argv:
        for sName in optionValues("--book"): lCommand += ["--book", sName]
    say("Building " + ("the books named" if len(lCommand) > 2 else "any book that changed since its last build") + " first.")
    log("Build: " + subprocess.list2cmdline(lCommand))
    oDone = subprocess.run(lCommand, cwd=sProject)
    log("Build exit code " + str(oDone.returncode))
    if oDone.returncode != 0:
        say("buildBooks reported a problem (exit code " + str(oDone.returncode) + "); any book it left unready is listed below and not sent. Its log is in logs.")
    return oDone.returncode


# A RUN RECORD THAT SAYS HOW THE RUN ENDED (15 October 2026, from an audit of MyBooks): the run of 14 October stopped
# during Blind Vibe Coding's upload, and its log simply ended -- no summary, nothing to tell the next run that a book was
# left half sent. data\\kdpUpdate-run.inix now records the run's state (running, complete, interrupted, crashed or
# stopped) and each book's stage (planned, in progress, then its outcome), rewritten at every step. It lives in data,
# not logs, because logs are zipped away between sessions. A run that finds the last one still "running" names the book
# left in progress, so its KDP draft can be checked before it is sent again.
sRunName = "kdpUpdate-run.inix"


def runPath():
    return os.path.join(sProject, "data", sRunName)


def writeRun(dRun):
    """The run record, written whole to a temporary file and moved into place, so it is never half written."""
    sPath = runPath()
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    k.writeInix(sPath + ".tmp", dRun)
    os.replace(sPath + ".tmp", sPath)
    return True


def stamp():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def setStage(dRun, sRoot, sStage):
    dRun.setdefault(sRoot, {})["stage"] = sStage
    dRun[sRoot]["at"] = stamp()
    dRun["run"]["updated"] = stamp()
    log("Run record: " + sRoot + " " + sStage)
    return writeRun(dRun)


def endRun(dRun, sState):
    dRun["run"]["state"] = sState
    dRun["run"]["finished"] = stamp()
    log("Run record: run " + sState)
    return writeRun(dRun)


def warnUnfinished():
    """Says what the last run left undone, when its record shows it never ended. Returns the roots left in progress."""
    sPath = runPath()
    if not os.path.isfile(sPath): return []
    try:
        dLast = k.readInix(sPath)
    except Exception as oError:
        log("The last run record could not be read: " + str(oError))
        return []
    dLastRun = dLast.get("run", {})
    if dLastRun.get("state", "") not in ("running", "interrupted", "crashed"): return []
    lLeft = [sRoot for sRoot, d in dLast.items() if sRoot != "run" and d.get("stage") == "in progress"]
    say("The last kdpUpdate run, started " + dLastRun.get("started", "at an unknown time") + ", did not finish (" + dLastRun.get("state", "") + ")"
        + ((": " + ", ".join(dLast[s].get("title", s)[:50] for s in lLeft) + " was left in progress. Check " + ("its" if len(lLeft) == 1 else "their")
            + " KDP draft before it is sent again.") if lLeft else "; no book was in progress."))
    return lLeft


def confirmSend(lReady):
    """True when the books may be sent: --yes was given, or the person typed yes at the console after hearing which
    books and why. No console to ask at is a no. See ASKED FIRST at the top."""
    sVerb = "sent as saved drafts" if "--no-publish" in sys.argv else "sent and published"
    say(plural(len(lReady), "book") + " would be " + sVerb + " on KDP. Publishing cannot be undone:")
    for d in lReady: say("  " + d["title"][:60] + ": changed in " + (", ".join(d.get("why") or []) or "a way not recorded"))
    if "--yes" in sys.argv:
        log("--yes given, so not asked"); return True
    if not (sys.stdin and sys.stdin.isatty()):
        say("There is no console to ask at, so nothing is sent; add --yes to send without asking.")
        return False
    try:
        sAnswer = input("Type yes and press Enter to go ahead; anything else stops with nothing sent: ")
    except EOFError:
        sAnswer = ""
    log("Answer to the question before sending: " + repr(sAnswer))
    return sAnswer.strip().lower() in ("yes", "y")


def browserClosed(oError):
    """True when an error means the Edge window or its page was closed, as by a person, which no retry can mend."""
    return "has been closed" in str(oError) or "Target closed" in str(oError)


def main():
    sProblem = checkOptions()
    if sProblem:
        print(sProblem + " Nothing was done.")
        return 2
    os.makedirs(os.path.join(sProject, "logs"), exist_ok=True)
    k.sLogPath = os.path.join(sProject, "logs", os.path.basename(sProject) + "-kdpUpdate-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".log")
    # THE CURRENT VERSION ONLY (15 October 2026, from an audit of MyBooks): the whole version history went into the first
    # line of every log, a paragraph long, which made logs hard to compare. The history stays here and in help\\History.md.
    log("kdpUpdate.py started; " + sVersion.split("; version ")[0] + "; script " + os.path.abspath(__file__) + "; kdpSubmit " + k.sVersion.split(":")[0] + "; kdpBooks " + kb.sVersion.split(":")[0])
    log("Python " + sys.version.split()[0] + " on " + platform.platform() + "; project " + sProject + "; cwd " + os.getcwd() + "; command line " + " ".join(sys.argv))
    log("inix reader: " + ("the kit's, " + k.kitInix().__file__ if k.kitInix() else "kdpSubmit's own"))
    print("kdpUpdate " + sVersion.split(":")[0])
    warnUnfinished()
    buildFirst()
    dCatalog = dict(catalog())
    lStates = chosen([bookState(sRoot, dBook) for sRoot, dBook in dCatalog.items()])
    lReady = [d for d in lStates if not d["problems"]]
    if "--record" in sys.argv:
        # RECORDING WHAT KDP HOLDS, WITHOUT OPENING IT (9 October 2026): for books the author knows KDP already holds
        # as they are -- after receipts from before the sources fingerprint, say -- so the next run does not visit them.
        lRecorded = [d for d in lReady if recordReceipt(d, "recorded by --record, without opening KDP")]
        for d in lRecorded: log("Recorded as what KDP holds: " + d["root"] + " sources " + d["sources"][:12] + " answers " + d["answersKey"][:12])
        say(plural(len(lRecorded), "book") + " recorded as what KDP holds; KDP was not opened, and the next run sends only what changes after this.")
        for d in lStates:
            if d["problems"]: say("  Not recorded, not ready: " + d["title"][:60] + ": " + "; ".join(d["problems"]))
        return 0
    lUnchanged = [] if "--republish" in sys.argv or "--survey" in sys.argv or "--list" in sys.argv else [d for d in lReady if d["unchanged"]]
    lReady = [d for d in lReady if d not in lUnchanged]
    for d in lUnchanged: log("Unchanged since its last submission, so not sent: " + d["root"])
    if lUnchanged: say(plural(len(lUnchanged), "book") + " unchanged since " + ("its" if len(lUnchanged) == 1 else "their") + " last submission, so not sent again (--republish sends them).")
    for d in lStates: log("Preflight " + d["root"] + ": " + ("ready" if not d["problems"] else "; ".join(d["problems"])))
    if "--list" in sys.argv or not lReady:
        say(plural(len(lReady), "book") + " of " + str(len(lStates)) + " ready to send to KDP:")
        for d in lStates: say("  " + d["title"][:60] + ": " + (("unchanged since its last submission" if d["unchanged"] else "ready, changed since its last submission") if not d["problems"] else "; ".join(d["problems"])))
        if not lReady and "--list" not in sys.argv: say("Nothing to do. Log: " + k.sLogPath)
        return 0 if "--list" in sys.argv or (lUnchanged and not any(d["problems"] for d in lStates)) else 2
    bSurvey = "--survey" in sys.argv
    for d in lReady: log("Changed since its last submission (" + (d.get("submittedAt") or "never") + "): " + d["root"] + " -- " + ("; ".join(d.get("why") or []) or "reason not known"))
    if not bSurvey and not confirmSend(lReady):
        endRun({"run": {"started": stamp(), "updated": stamp(), "finished": "", "state": "", "kind": "update", "command": " ".join(sys.argv), "log": k.sLogPath}}, "stopped before sending: not confirmed")
        say("Nothing was sent to KDP. Log: " + k.sLogPath)
        return 0
    sProfile = os.path.join(os.environ.get("LOCALAPPDATA", k.sFolder), "KdpSubmit", "edgeProfile")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        say("Playwright is missing. Run scripts\\kdpUpdate.cmd, which installs it, rather than the .py file directly.")
        return 2
    k.closeLeftovers(sProfile)
    os.makedirs(sProfile, exist_ok=True)
    lResults, lFailed = [], []
    dRun = {"run": {"started": stamp(), "updated": stamp(), "finished": "", "state": "running", "kind": "survey" if bSurvey else "update",
                    "command": " ".join(sys.argv), "log": k.sLogPath}}
    for d in lReady: dRun[d["root"]] = {"title": d["title"], "stage": "planned", "at": stamp()}
    writeRun(dRun)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch_persistent_context(sProfile, channel="msedge", headless=False, args=["--start-maximized"], viewport=None, ignore_default_args=["--enable-automation"])
            page = browser.pages[0] if browser.pages else browser.new_page()
            page.set_default_timeout(20000)
            k.watchBrowser(page)
            say("Opening the KDP Bookshelf in Edge. " + ("Nothing on KDP is changed by a survey." if bSurvey else plural(len(lReady), "book") + " to update" + (", stopping at each saved draft." if "--no-publish" in sys.argv else ", each published when its tabs are saved.")))
            lRows = kb.bookshelfRows(page)
            if lRows is None:
                say("KDP was not signed in within the time allowed. Nothing was changed.")
                endRun(dRun, "stopped: not signed in")
                return 3
            dRows = {r["asin"]: r for r in lRows if r.get("asin")}
            dRowsById = {r["id"]: r for r in lRows if r.get("id")}
            noteLive(lStates, dRows, dRowsById)
            for iIndex, d in enumerate(lReady):
                r = dRows.get(d["asin"], {}) if d["asin"] else dRowsById.get(d["titleId"], {})
                say(("Surveying " if bSurvey else "Updating ") + str(iIndex + 1) + " of " + str(len(lReady)) + ": " + d["title"][:70] + (" (Bookshelf: " + r.get("status", "") + ")" if r.get("status") else ""))
                if r.get("review") or re.search(r"review|publishing", r.get("status", ""), re.I):
                    # KDP is publishing an update of it, which locks the title; that is a book on its way, not a problem.
                    lResults.append((d["title"], (r.get("status") or "in review").lower() + (", update in review" if r.get("review") else "") + "; KDP locks it until then, so it was skipped"))
                    setStage(dRun, d["root"], "skipped: in review")
                    continue
                if r.get("id") and r["id"] != d["titleId"]: log("The Bookshelf gives title ID " + r["id"] + " where the data file has " + d["titleId"] + "; using the Bookshelf's")
                d["titleId"] = r.get("id") or d["titleId"]
                # A CLOSED EDGE STOPS THE RUN (5 December 2026). Edge was closed during Returning Alive's Save as Draft,
                # and the next four books were each tried, failed to open, and were reported as locked -- which they were
                # not. Before each book the page is asked whether it is still there; when it is not, the run stops and
                # says which books it did not reach.
                bGone = False
                try: bGone = page.is_closed()
                except Exception as oError: bGone = browserClosed(oError)
                if bGone:
                    lLeft = [x["title"] for x in lReady[iIndex:]]
                    log("Edge or its page was closed; books not reached: " + "; ".join(lLeft))
                    for x in lReady[iIndex:]:
                        setStage(dRun, x["root"], "not reached: Edge was closed")
                        lResults.append((x["title"], "not reached: Edge was closed, so nothing of it was changed"))
                    lFailed.append("Edge was closed during the run; " + plural(len(lLeft), "book") + " not reached: " + ", ".join(s[:40] for s in lLeft))
                    break
                setStage(dRun, d["root"], "in progress")
                sOutcome = surveyBook(page, d, k.readInix(d["data"])) if bSurvey else updateBook(page, d, dCatalog[d["root"]])
                setStage(dRun, d["root"], sOutcome)
                if sOutcome == "locked" and recentlySubmitted(d["data"]):
                    lResults.append((d["title"], "submitted recently; KDP still locks it for review, though its Bookshelf may not say so yet"))
                    continue
                lResults.append((d["title"], sOutcome + (("; " + d["check"]) if d.get("check") else "")))
                if sOutcome not in ("submitted", "surveyed") and not (sOutcome == "draft" and "--no-publish" in sys.argv):
                    lFailed.append(d["title"] + ": " + sOutcome + (("; " + "; ".join(k.lUnresolved)) if k.lUnresolved else ""))
            try: browser.close()
            except Exception as oError: log("Edge was already closed: " + str(oError).splitlines()[0][:120])
    except KeyboardInterrupt:
        endRun(dRun, "interrupted")
        say("Stopped by request. data\\" + sRunName + " records which book was in progress, and the next run names it.")
        return 130
    except Exception as oError:
        log("CRASH: " + traceback.format_exc())
        endRun(dRun, "crashed: " + str(oError).splitlines()[0][:120])
        say("The script hit an error: " + str(oError).splitlines()[0][:200] + ". The details are in the log.")
        return 4
    endRun(dRun, "complete")
    say("Outcome by book:")
    for sTitle, sOutcome in lResults: say("  " + sTitle[:60] + ": " + sOutcome)
    lSkipped = [d for d in lStates if d["problems"]]
    if lSkipped: say(plural(len(lSkipped), "book") + " not sent, not ready: " + "; ".join(d["title"][:40] for d in lSkipped) + ".")
    if lFailed:
        say(plural(len(lFailed), "book") + " to look at:")
        for s in lFailed: say("  " + s[:300])
    say("Done. Log: " + k.sLogPath)
    # A book stopped before the browser opened counts too (8 October 2026, from an audit by another AI): a run that left
    # a book out for a problem must not end as if everything were done.
    for d in lStates:
        if d["problems"]: lFailed.append(d["title"] + ": not sent -- " + "; ".join(d["problems"]))
    return 5 if lFailed else 0


if __name__ == "__main__":
    sys.exit(main())
