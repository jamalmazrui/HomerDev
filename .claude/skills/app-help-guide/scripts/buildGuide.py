r"""buildGuide.py version 2

Turns a folder of harvested pages into one help guide: a Markdown file and its
HTML pair.

HOW TO USE IT. A collection's own build runs it (version 2, 11 November 2026):

    build                          C:\AppHelpGuides\build.cmd, the first step of build_release
    buildGuide --build <collection>      what that build.cmd runs

and by hand:

    buildGuide [harvests] [guides] [products...] [--changed]

With --build, the collection's harvests are its data\harvests folder and its guides
are at its top. The build first settles the old layout into the Homer one, then
builds every guide whose harvest is newer than the guide, then has the kit's
fixPages build the .htm of every guide that changed. Each run writes its own log,
logs\<Collection>-buildGuide-<stamp>.log, in UTF-8
with a byte order mark and Windows line endings. A gate failure fails the run, so
build_release stops before anything is pushed.

Naming products builds only those, by product name or guide file name, and always
rebuilds them, so "build GoodMaps" brings a guide up to date after its reader changes.

Each product has a reader function here that knows the shape of that
publisher's pages — where the article's body is, where its title is, and how
its categories are named. To add a product, write a reader and add one line to
the build list. The readers already here cover most shapes you will meet:
Zendesk listings, Intercom, Google help centres, Microsoft support, Sphinx
manuals, VitePress and plain documentation sites.

THE GUIDE FORMAT, THE CATEGORY RULES AND THE GATES are in
references/guide-format.md.
"""

import datetime, html, html.parser, io, json, logging, os, platform, re, shutil, subprocess, sys, tempfile, time, unicodedata, urllib.parse

iMinCategory = 2
sBom = "\ufeff"
sEncoding = "utf-8-sig"
sMiscellaneous = "Miscellaneous"
sNewLine = "\r\n"

lLitterExact = ["print", "home", "sign in", "back to home", "all collections", "table of contents",
                  "skip to main content", "powered by", "powered by intercom", "we run on fin",
                  "return to top", "related articles", "was this helpful", "submit a request"]
lFeedback = ["was this article helpful", "was this page helpful", "was this helpful",
               "was this information helpful", "did this answer your question",
               "did you find it helpful", "how can we improve it",
               "how satisfied are you with this reply", "provide feedback about this article",
               "out of found this helpful", "of people found this helpful"]
lFeedbackAnswers = ["yes", "no", "yes no", "disappointed", "neutral", "smiley", "share"]
lLitterPrefix = ["did this answer your question", "was this article helpful", "still need help",
                   "have more questions", "use of this site constitutes acceptance", "all rights reserved"]


reBareDomain = re.compile(r"^(?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:ai|app|au|ca|co|com|de|dev|edu|fr|gov|info|io|me|net|org|tv|uk|us)(?:[/?#]|$)", re.I)


def normalizeHref(sUrl, sBaseUrl=""):
    """THE ADDRESS A LINK SHOULD CARRY, OR "" FOR NONE (12 October 2026, from an audit). A guide is read offline or
    from GitHub Pages, where an address relative to the publisher's article resolves against the wrong site: 30,523
    such links led nowhere across the collection. With the article's own address, a relative link is resolved exactly;
    without it, the link is dropped and its words kept. A bare domain ("bbc.com/subscribe") gains https://, and an
    address that carries Markdown inside it ("[angi.com](https://...)", even percent-encoded) yields the address inside.
    Mail and phone links are kept as they are."""
    sUrl = (sUrl or "").strip()
    if not sUrl: return ""
    sDecoded = urllib.parse.unquote(sUrl)
    oInside = re.search(r"\]\((https?://[^)\s]+)\)", sDecoded)
    if oInside: return oInside.group(1)
    if re.match(r"(?i)(https?:|mailto:|tel:)", sUrl): return sUrl
    if sUrl.startswith("//"): return "https:" + sUrl
    if sUrl.startswith("#"): return ""
    if sBaseUrl and re.match(r"(?i)https?://", sBaseUrl): return urllib.parse.urljoin(sBaseUrl, sUrl)
    if reBareDomain.match(sUrl) and not re.match(r"(?i)[^/]+\.(php|aspx?|html?|jsp)(?:[?#]|$)", sUrl): return "https://" + sUrl
    return ""


# A code line's mark while toMarkdown works: a control character no page holds, removed before the lines leave it.
sCodeMark = "\x07"


class markdownParser(html.parser.HTMLParser):
    """Turns a fragment of help markup into Markdown lines."""

    def __init__(self, iBaseLevel, sBaseUrl=""):
        super().__init__(convert_charrefs=True)
        self.sBaseUrl = sBaseUrl
        self.iBaseLevel = iBaseLevel
        self.iHeading = 0
        self.iPre = 0
        self.lLines = []
        self.lLinkStack = []
        self.lListStack = []
        self.lSkip = []
        self.sBuffer = ""

    def emit(self, sText):
        self.lLines.append(sText)
        return True

    def flush(self):
        # Collapse EVERY kind of whitespace, not only spaces and tabs. A heading
        # whose text carries a newline (Amazon wraps long titles in its markup)
        # produced a line the renumberer could not match, and the guide kept a
        # level-one heading in the middle of an article.
        sText = re.sub(r"\s+", " ", self.sBuffer).strip()
        # A dollar sign opens mathematics in Pandoc, but only a PAIR of them does
        # any harm, and a lone price ("$5 a month") is safe. mpv's manual writes
        # properties as ${playlist-count}, which Pandoc read as a broken formula.
        # So dollars are escaped only where they could actually pair up.
        if sText.count("$") > 1 or "${" in sText: sText = sText.replace("$", "\\$")
        self.sBuffer = ""
        if not sText: return False
        if self.iHeading:
            iLevel = min(6, self.iHeading + self.iBaseLevel)
            return self.emit("") and self.emit("#" * iLevel + " " + sText) and self.emit("")
        # A publisher writing ABOUT Markdown puts Markdown in its prose. Reddit's
        # help shows "# This is a heading" and fenced blocks as examples; left
        # alone they become real headings and unbalanced fences in the guide.
        sText = sText.replace("```", "\\`\\`\\`")
        sText = re.sub(r"^(#{1,6})(\s)", r"\\\1\2", sText)
        if self.lListStack:
            sLead = "    " * (len(self.lListStack) - 1)
            return self.emit(sLead + "- " + sText)
        return self.emit(sText) and self.emit("")

    def handle_starttag(self, sTag, lAttributes):
        dAttributes = dict(lAttributes)
        if sTag in ("script", "style", "svg", "noscript", "nav", "footer", "aside", "form", "button", "template", "head", "select"):
            self.lSkip.append(sTag)
            return True
        if self.lSkip: return True
        if sTag == "pre":
            self.flush()
            self.iPre += 1
            return self.emit("")
        if self.iPre:
            if sTag == "br": self.sBuffer += "\n"
            return True
        if sTag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.flush()
            self.iHeading = int(sTag[1])
            return True
        if sTag in ("ul", "ol"):
            self.flush()
            self.lListStack.append(sTag)
            return True
        if sTag in ("li", "p", "div", "section", "article", "tr", "br", "blockquote", "dt", "dd", "table", "th", "td"):
            self.flush()
            return True
        if sTag == "a":
            self.lLinkStack.append((len(self.sBuffer), dAttributes.get("href", "")))
            return True
        if sTag == "code":
            self.sBuffer += "`"
            return True
        return True

    def handle_endtag(self, sTag):
        if self.lSkip:
            if self.lSkip[-1] == sTag: self.lSkip.pop()
            return True
        if sTag == "pre" and self.iPre:
            self.iPre -= 1
            sCode = self.sBuffer.strip("\n").rstrip()
            self.sBuffer = ""
            if not sCode.strip(): return True
            if re.fullmatch(r"[\d\s]+", sCode): return True
            # An INDENTED code block rather than a fenced one. A publisher writing
            # about Markdown puts fences inside its own examples, and no fence
            # length is safe against that; indentation cannot be broken from
            # inside, and a screen reader reads it the same either way.
            # INSIDE A LIST, ONE INDENT DEEPER (1 December 2026). schema.org writes its examples as a pre inside a list
            # item; four spaces there only continue the item's text, so Pandoc read the example as prose and its
            # "<div itemscope ...>" as a real, unclosed div. A code block under a list item needs the item's own
            # indent plus four. Each code line also carries sCodeMark until toMarkdown is done, so labelAddresses
            # leaves the addresses in code as typed rather than turning them into links.
            sLead = "    " * (len(self.lListStack) + 1)
            self.emit("")
            for sCodeLine in sCode.split("\n"): self.emit(sCodeMark + sLead + sCodeLine.rstrip())
            return self.emit("")
        if self.iPre:
            if sTag == "div" and not self.sBuffer.endswith("\n"): self.sBuffer += "\n"
            return True
        if sTag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.flush()
            self.iHeading = 0
            return True
        if sTag in ("ul", "ol"):
            self.flush()
            if self.lListStack: self.lListStack.pop()
            # A BLANK LINE AFTER A LIST (17 November 2026). Kickstarter's paragraph after a list landed on the line
            # below the last item, so Markdown made it part of that item. Every guide built from now on gets the gap.
            if not self.lListStack and self.lLines and self.lLines[-1] != "": self.emit("")
            return True
        if sTag in ("li", "p", "div", "section", "article", "tr", "blockquote", "dt", "dd", "table"):
            self.flush()
            return True
        if sTag == "code":
            self.sBuffer += "`"
            return True
        if sTag == "a":
            if not self.lLinkStack: return True
            iStart, sUrl = self.lLinkStack.pop()
            if iStart > len(self.sBuffer): return True
            sVisible = self.sBuffer[iStart:]
            sTrimmed = sVisible.strip()
            if not sUrl or not sTrimmed: return True
            sUrl = normalizeHref(sUrl, self.sBaseUrl)
            if not sUrl: return True
            if sTrimmed.lower().startswith(("http://", "https://", "www.")): return True
            if "[" in sVisible or "]" in sVisible: return True
            iLead = len(sVisible) - len(sVisible.lstrip())
            iTrail = len(sVisible) - len(sVisible.rstrip())
            self.sBuffer = (self.sBuffer[:iStart] + sVisible[:iLead] + "[" + sTrimmed + "](" + sUrl + ")"
                            + (sVisible[len(sVisible) - iTrail:] if iTrail else ""))
            return True
        return True

    def handle_data(self, sText):
        if self.lSkip: return True
        # TEXT THAT NAMES A TAG STAYS TEXT (12 October 2026, from an audit). The parser decodes &lt;h1&gt; into "<h1>",
        # and Markdown passes that on as markup: a publisher's sentence about heading tags gave Calibre five level-one
        # headings and Org Mode a stray one. Outside a code block, a "<" that begins a tag is written as &lt;, which
        # every reader shows as "<". Inside a code block it stays as it is, since there an entity would show literally.
        if not self.iPre: sText = re.sub(r"<(?=[A-Za-z/!?])", "&lt;", sText)
        self.sBuffer += sText
        return True


def readText(sPath):
    """Reads a saved page as text, tolerating a byte order mark."""
    fHandle = io.open(sPath, "r", encoding="utf-8", errors="replace")
    sText = fHandle.read()
    fHandle.close()
    return sText.lstrip(sBom)


def findBalanced(sMarkup, sPattern, sTag):
    """Returns the markup of the first element matching sPattern, brackets balanced."""
    oMatch = re.search(sPattern, sMarkup, re.I)
    if not oMatch: return ""
    iStart = oMatch.start()
    iDepth = 0
    for oToken in re.finditer(r"<(/?)" + sTag + r"(\s[^>]*)?>", sMarkup[iStart:], re.I):
        iDepth = iDepth - 1 if oToken.group(1) else iDepth + 1
        if iDepth == 0: return sMarkup[iStart: iStart + oToken.end()]
    return sMarkup[iStart:]


def toMarkdown(sMarkup, iBaseLevel, sBaseUrl=""):
    """Turns one article body into Markdown lines, furniture removed. sBaseUrl, the article's own address where the
    reader knows it, resolves the publisher's relative links."""
    oParser = markdownParser(iBaseLevel, sBaseUrl)
    oParser.feed(sMarkup)
    oParser.flush()
    return [sLine[len(sCodeMark):] if sLine.startswith(sCodeMark) else sLine for sLine in labelAddresses(dropLitter(fenceCodeAfterLists(oParser.lLines)))]


def fenceCodeAfterLists(lLines):
    """A top-level code block that follows a list is fenced rather than indented.

    WHY (10 December 2026, TestRail's gate). TestRail's GitHub Actions example came right after a bulleted list. Its
    four-space indent, after the blank line, only continued the list's last item, so Markdown read the workflow as the
    item's prose and the gate found "TESTRAIL_HOST: https://yourcompany.testrail.io" as a bare address. The block keeps
    its lines exactly, without the indent, between fences longer than any run of backticks inside it, so no example
    can close the fence early; the fence starts at the margin, which ends the list."""
    lOut, i = [], 0
    bAfterList = False
    while i < len(lLines):
        sLine = lLines[i]
        if sLine.startswith(sCodeMark + "    ") and not sLine.startswith(sCodeMark + "        ") and bAfterList:
            lBlock = []
            while i < len(lLines) and lLines[i].startswith(sCodeMark):
                lBlock.append(lLines[i][len(sCodeMark):]); i += 1
            while lBlock and not lBlock[-1].strip(): lBlock.pop()
            iRun = max([len(s) for sCode in lBlock for s in re.findall(r"`+", sCode)] or [0])
            sFence = "`" * max(3, iRun + 1)
            lOut.append(sCodeMark + sFence)
            lOut.extend(sCodeMark + (sCode[4:] if sCode.startswith("    ") else sCode.lstrip()) for sCode in lBlock)
            lOut.append(sCodeMark + sFence)
            bAfterList = False
            continue
        if sLine.strip() and not sLine.startswith(sCodeMark):
            if re.match(r"\s*([-*+]|\d+[.)])\s", sLine): bAfterList = True
            elif not sLine.startswith(" "): bAfterList = False
        lOut.append(sLine); i += 1
    return lOut


def dropLitter(lLines):
    """Removes the publisher's furniture by naming the furniture, never by condemning words."""
    lOut = []
    iFeedbackAt = [-1]
    for sLine in lLines:
        # A conditional comment leaves its closing marker behind as ordinary text,
        # and how much of it survives depends on the Python version doing the reading.
        sLine = re.sub(r"(<!--|-->|<!\[endif\]|<!\[if [^\]]*\])", "", sLine)
        if sLine.strip() in ("", "-->", "<!--") and not sLine.strip(): 
            if not lOut or lOut[-1].strip() == "": continue
        # A line that is nothing but a link back to the top of the page is furniture
        # wherever the link happens to point.
        oOnlyLink = re.fullmatch(r"\s*\[([^\]]+)\]\([^\)]*\)\s*", sLine)
        if oOnlyLink and re.sub(r"[^a-z ]", "", oOnlyLink.group(1).lower()).strip() in lLitterExact: continue
        # Collapse the spaces left where digits were removed: "3 out of 7 found
        # this helpful" becomes "out of  found this helpful" with a double space,
        # and no phrase on any list would ever match that.
        sTest = re.sub(r"\s+", " ", re.sub(r"[^a-z ]", "", sLine.strip().lower().lstrip("-# "))).strip()
        bHeading = sLine.strip().startswith("#")
        # A litter list must name the furniture, never condemn a word. A short word
        # is refused only when it is the WHOLE line; a distinctive phrase may open one.
        # AN ARTICLE'S OWN TITLE IS NEVER FURNITURE, whatever it happens to say.
        # Freedom Scientific publishes a page called "Table of Contents", and the
        # litter list ate its heading while the contents list still named it.
        # NO HEADING IS EVER FURNITURE — not an article's title and not a heading
        # inside one. Dropping an inner heading orphans everything beneath it:
        # Udemy's labs article carries its own "Table of Contents" heading, and
        # removing it left the questions under it two levels below their parent.
        # A FEEDBACK WIDGET IS FURNITURE EVEN AS A HEADING. The rule above that
        # no heading is ever furniture was written to protect an article's own
        # title, and it wrongly protected Meta's "Was this article helpful?",
        # which Meta publishes as a level-five heading. This exception is narrow
        # and named: only the phrases on the feedback list, and the Yes and No
        # that follow one within three lines.
        # A count line reads "3 out of 7 found this helpful"; stripping its digits
        # leaves "out of found this helpful", which is why that phrase is on the
        # list in that odd-looking form.
        if sTest and any(sTest.startswith(sPhrase) for sPhrase in lFeedback):
            iFeedbackAt[0] = len(lOut)
            continue
        if sTest in lFeedbackAnswers and iFeedbackAt[0] >= 0 and len(lOut) - iFeedbackAt[0] <= 3: continue
        if sTest and not bHeading and sTest in lLitterExact: continue
        if sTest and not bHeading and any(sTest.startswith(sItem) for sItem in lLitterPrefix): continue
        if sLine.strip() == "" and lOut and lOut[-1].strip() == "": continue
        lOut.append(sLine.rstrip())
    while lOut and lOut[0].strip() == "": lOut.pop(0)
    while lOut and lOut[-1].strip() == "": lOut.pop()
    return lOut


def labelOneAddress(oMatch):
    """Builds the replacement for one address left bare in prose."""
    sUrl = oMatch.group(1).rstrip(".,;:")
    sTail = oMatch.group(1)[len(sUrl):]
    sHost = re.sub(r"^https?://(www\.)?", "", sUrl).split("/")[0]
    return "[" + sHost + "](" + sUrl + ")" + sTail


def labelAddresses(lLines):
    """Replaces a bare address with a link labelled by its host, outside code fences."""
    lOut = []
    bInCode = False
    for sLine in lLines:
        if sLine.strip().startswith("```"):
            bInCode = not bInCode
            lOut.append(sLine)
            continue
        if bInCode or "http" not in sLine or sLine.startswith(sCodeMark):
            lOut.append(sLine)
            continue
        # An address inside backticks is code the reader must type exactly; it is
        # left alone, and only the prose between the backticks is labelled.
        lParts = sLine.split("`")
        for iPart in range(0, len(lParts), 2):
            lParts[iPart] = re.sub(r"(?<![\(\[])(https?://[A-Za-z0-9-]+\.[A-Za-z]{2,}[^\s\)\]<>\"'`]*)",
                                   labelOneAddress, lParts[iPart])
        lOut.append("`".join(lParts))
    return lOut


def balanceFences(lLines):
    """Closes a code fence an article leaves open.

    An article whose fences do not balance poisons everything after it: the
    renumberer believes it is inside code and stops renumbering, and the gates
    disagree with it about where the article's headings are."""
    iFence = 0
    for sLine in lLines:
        oFence = re.match(r"\s*(`{3,})", sLine)
        if not oFence: continue
        iRun = len(oFence.group(1))
        if not iFence: iFence = iRun
        elif iRun >= iFence: iFence = 0
    if not iFence: return lLines
    logging.warning("an article left a code fence open; closing it")
    return list(lLines) + ["`" * iFence, ""]


def renumberHeadings(lLines):
    """Renumbers an article's own headings BY NESTING DEPTH, so no level is ever
    skipped however the publisher numbered them. Fenced code is never read."""
    lOut = []
    lStack = []
    iFence = 0
    for sLine in lLines:
        # As in the gates: a fence closes only on a run at least as long as the
        # one that opened it. Reading an inner three-backtick example as a close
        # left the rest of the article unrenumbered.
        oFence = re.match(r"\s*(`{3,})", sLine)
        if oFence:
            iRun = len(oFence.group(1))
            if not iFence: iFence = iRun
            elif iRun >= iFence: iFence = 0
            lOut.append(sLine)
            continue
        oHeading = None if iFence else re.match(r"^(#{1,6}) (.+)$", sLine)
        if not oHeading:
            lOut.append(sLine)
            continue
        iSource = len(oHeading.group(1))
        while lStack and lStack[-1] >= iSource: lStack.pop()
        iLevel = min(6, 4 + len(lStack))
        lStack.append(iSource)
        lOut.append("#" * iLevel + " " + oHeading.group(2))
    return lOut


def sortKeyTitle(sTitle):
    """Case-insensitive title order, ignoring a leading A, An or The."""
    sKey = re.sub(r"\s+", " ", sTitle.strip().lower())
    for sArticle in ("a ", "an ", "the "):
        if sKey.startswith(sArticle): return sKey[len(sArticle):]
    return sKey


def sortKeyCategory(sCategory):
    """Alphabetical, except that Miscellaneous always comes last."""
    return "zzzz" if sCategory == sMiscellaneous else sortKeyTitle(sCategory)


def makeAnchor(sTitle):
    """Builds the anchor Pandoc gives a heading.

    PANDOC'S OWN RULE (version 2, 11 November 2026): letters, digits, _ - and . are kept, spaces become hyphens, and
    everything before the first letter goes. Version 1 kept a leading digit and dropped every period, so the contents
    entries for "2D Map View" (GoodMaps) and "Setting up llama.cpp" (AI Content Describer) linked to anchors Pandoc
    never made. The gates compared the contents with this same function, so they could not see it; fixPages counted
    such links as "in-page links to nothing" in the finished page."""
    sAnchor = re.sub(r"[^\w\s.-]", "", sTitle.lower(), flags=re.U)
    sAnchor = re.sub(r"\s+", "-", sAnchor.strip())
    iFirst = next((i for i, sCharacter in enumerate(sAnchor) if sCharacter.isalpha()), len(sAnchor))
    return sAnchor[iFirst:] or "section"


def readManifest(sFolder):
    """Returns file name to address, from the manifest rather than from the file name."""
    dManifest = {}
    sPath = os.path.join(sFolder, "manifest.txt")
    if not os.path.isfile(sPath): return dManifest
    for sLine in readText(sPath).replace("\r", "").split("\n")[1:]:
        lParts = sLine.split("\t")
        if len(lParts) >= 2: dManifest[lParts[1].strip()] = lParts[0].strip()
    return dManifest


def readZendesk(sFolder):
    """Reads a Zendesk estate from its own listings, so nothing depends on a rendered page."""
    dSections, dCategories, lArticles = {}, {}, []
    for sName in os.listdir(sFolder):
        if not sName.endswith(".json"): continue
        dPayload = json.loads(readText(os.path.join(sFolder, sName)))
        for dCategory in dPayload.get("categories", []): dCategories[dCategory["id"]] = dCategory["name"]
        for dSection in dPayload.get("sections", []): dSections[dSection["id"]] = (dSection["name"], dSection.get("category_id"))
    for sName in os.listdir(sFolder):
        if not sName.endswith(".json"): continue
        dPayload = json.loads(readText(os.path.join(sFolder, sName)))
        for dArticle in dPayload.get("articles", []):
            tSection = dSections.get(dArticle.get("section_id"), ("", None))
            sCategory = tSection[0] or dCategories.get(tSection[1], sMiscellaneous) or sMiscellaneous
            # A publisher may leave a section's name as a stray character —
            # iHeartRadio has one called "/". That is not a category name.
            if not re.search(r"\w", sCategory): sCategory = sMiscellaneous
            lArticles.append((sCategory, dArticle["title"], toMarkdown(dArticle.get("body") or "", 0, dArticle.get("html_url") or "")))
    return lArticles


def stripTags(sMarkup):
    """Returns the visible text of a fragment, on one line."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", sMarkup))).strip()


def readSnopes(sFolder):
    """Snopes writes its whole FAQ as one page: the questions are marked as
    collapsible headings, and the section titles above them are the categories."""
    sPath = os.path.join(sFolder, "www.snopes.com_faqs.html")
    if not os.path.isfile(sPath): return []
    sMarkup = readText(sPath)
    lArticles = []
    sCategory = sMiscellaneous
    lTokens = sorted([(oMatch.start(), "category", stripTags(oMatch.group(1)))
                      for oMatch in re.finditer(r'(?is)<span class="section_title[^"]*">(.*?)</span>', sMarkup)] +
                     [(oMatch.start(), "question", stripTags(oMatch.group(1)))
                      for oMatch in re.finditer(r'(?is)<strong id="faqs_question-\d+"[^>]*>(.*?)</strong>', sMarkup)])
    for iIndex, (iStart, sKind, sText) in enumerate(lTokens):
        if sKind == "category":
            # Snopes prints both "Membership" and "Memberships"; they are one category.
            sCategory = "Membership" if sText.strip().lower() in ("membership", "memberships") else sText
            continue
        iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sMarkup)
        sAnswer = findBalanced(sMarkup[iStart:iEnd], r'<div[^>]*class="[^"]*faqs_answer_wrap', "div")
        if not sAnswer: sAnswer = sMarkup[iStart:iEnd]
        lArticles.append((sCategory, sText, toMarkdown(sAnswer, 0)))
    return lArticles


def readNewScientist(sFolder):
    """New Scientist writes one page: an h2 opens a category, and each question is
    a bold line just after a named anchor. The list of links at the top is a
    contents list rather than the answers, so a chunk without a bold line is
    ignored instead of being guessed at."""
    sPath = os.path.join(sFolder, "www.newscientist.com_help.html")
    if not os.path.isfile(sPath): return []
    sMarkup = readText(sPath)
    lTokens = sorted([(oMatch.start(), "category", stripTags(oMatch.group(1)))
                      for oMatch in re.finditer(r"(?is)<h2[^>]*>(.*?)</h2>", sMarkup)] +
                     [(oMatch.start(), "question", "")
                      for oMatch in re.finditer(r'(?is)<a[^>]*class="faq-internal-link"[^>]*>(?:</a>)?', sMarkup)])
    lArticles = []
    sCategory = sMiscellaneous
    for iIndex, (iStart, sKind, sText) in enumerate(lTokens):
        if sKind == "category":
            if sText: sCategory = sText
            continue
        iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sMarkup)
        sChunk = sMarkup[iStart:iEnd]
        oQuestion = re.search(r"(?is)<b>(.*?)</b>", sChunk[:1200])
        if not oQuestion: continue
        sTitle = stripTags(oQuestion.group(1))
        if not sTitle: continue
        lArticles.append((sCategory, sTitle, toMarkdown(sChunk[oQuestion.end():], 0)))
    return lArticles


def readSciAm(sFolder):
    """Scientific American writes one page: an h1 opens a part and an h3 is a topic."""
    sPath = os.path.join(sFolder, "www.scientificamerican.com_contact-us.html")
    if not os.path.isfile(sPath): return []
    sMarkup = readText(sPath)
    lTokens = [(oMatch.start(), oMatch.group(1), stripTags(oMatch.group(2)))
               for oMatch in re.finditer(r"(?is)<h([13])[^>]*>(.*?)</h\1>", sMarkup)]
    lArticles = []
    sCategory = sMiscellaneous
    for iIndex, (iStart, sLevel, sText) in enumerate(lTokens):
        iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sMarkup)
        if sLevel == "1":
            sCategory = sText or sCategory
            if sText.lower() in ("contact us",): continue
        sChunk = sMarkup[iStart:iEnd]
        sTitle = sText
        if not sTitle: continue
        lArticles.append((sCategory if sLevel == "3" else "General contact information", sTitle, toMarkdown(sChunk, 0)))
    return lArticles


def readNation(sFolder):
    """The Nation writes two pages: reader help, where each question is an h2, and
    a donation FAQ, where each question is an h3."""
    lArticles = []
    for sName, sCategory, sPattern in [("www.thenation.com_help.html", "Reading and subscriptions", "2"),
                                       ("www.thenation.com_donation_faq.html", "Donations", "3")]:
        sPath = os.path.join(sFolder, sName)
        if not os.path.isfile(sPath): continue
        sMarkup = readText(sPath)
        lTokens = [(oMatch.start(), stripTags(oMatch.group(1)))
                   for oMatch in re.finditer(r"(?is)<h" + sPattern + r"[^>]*>(.*?)</h" + sPattern + ">", sMarkup)]
        for iIndex, (iStart, sTitle) in enumerate(lTokens):
            iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sMarkup)
            if not sTitle or sTitle.lower() in ("sections", "the nation", "current issue", "faq", "faqs"): continue
            lArticles.append((sCategory, sTitle, toMarkdown(sMarkup[iStart:iEnd], 0)))
    return lArticles


def readNature(sFolder):
    """Nature's help runs on Freshdesk. The article's own title is an h1 marked as
    the article title, its body is the article element, and its category comes from
    the breadcrumb the publisher prints above it: the LAST crumb before the article
    is the folder, and the one before that is the section."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_solutions_articles_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r'(?is)<h1[^>]*class="[^"]*article__title[^"]*"[^>]*>(.*?)</h1>', sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        # Read the breadcrumb TRAIL ITSELF, not every link on the page that happens
        # to mention solutions: the language selector does too, and it was filing
        # every article under "English".
        oTrail = re.search(r'(?is)<(ol|ul)[^>]*breadcrumb[^>]*>(.*?)</\1>', sMarkup)
        sTrail = oTrail.group(2) if oTrail else ""
        lCrumbs = [stripTags(sText) for sUrl, sText in
                   re.findall(r'(?is)<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', sTrail)
                   if "/solutions" in sUrl]
        lCrumbs = [s for s in lCrumbs if s and s.lower() not in ("solution home", "nature support")]
        sCategory = lCrumbs[-1] if lCrumbs else sMiscellaneous
        sBody = findBalanced(sMarkup, r'<article[^>]*class="[^"]*article[^"]*"', "article")
        if not sBody: continue
        if not sTitle: continue
        lArticles.append((sCategory, sTitle, toMarkdown(sBody, 0)))
    return lArticles


def readJumpListFaq(sFolder, sFileName, sCategoryDefault=None):
    """Reads the fulfilment host's definition-list FAQ, whichever magazine it is.

    The group a question belongs to CANNOT be read from what precedes it, because
    every group heading sits in a jump list above every answer. The jump list is
    the map: an h4 names a group and the links under it name its questions by
    anchor."""
    sPath = os.path.join(sFolder, sFileName)
    if not os.path.isfile(sPath): return []
    sMarkup = readText(sPath)
    dManifest = readManifest(sFolder)
    sMarkup = absolutize(sMarkup, dManifest.get(sFileName, "https://w1.buysub.com/"))
    dGroups = {}
    lHeadings = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
                 for oMatch in re.finditer(r"(?is)<h4[^>]*>(.*?)</h4>", sMarkup)]
    for iIndex, (iStart, iAfter, sGroup) in enumerate(lHeadings):
        iEnd = lHeadings[iIndex + 1][0] if iIndex + 1 < len(lHeadings) else len(sMarkup)
        for oLink in re.finditer(r'(?is)<a[^>]*href="[^"#]*#([^"]+)"', sMarkup[iAfter:iEnd]):
            dGroups.setdefault(oLink.group(1), sGroup.title())
    lTerms = [(oMatch.start(), oMatch.end(), oMatch.group(1)) for oMatch in re.finditer(r"(?is)<dt[^>]*>(.*?)</dt>", sMarkup)]
    lArticles = []
    for iIndex, (iStart, iAfter, sTerm) in enumerate(lTerms):
        iEnd = lTerms[iIndex + 1][0] if iIndex + 1 < len(lTerms) else len(sMarkup)
        sTitle = stripTags(sTerm)
        oAnchor = re.search(r'(?is)name="([^"]+)"', sTerm)
        sCategory = dGroups.get(oAnchor.group(1), sCategoryDefault or sMiscellaneous) if oAnchor else (sCategoryDefault or sMiscellaneous)
        oAnswer = re.search(r"(?is)<dd[^>]*>(.*)", sMarkup[iAfter:iEnd])
        if not oAnswer or not sTitle: continue
        lArticles.append((sCategory, sTitle, toMarkdown(oAnswer.group(1), 0)))
    return lArticles


def readGoodHousekeeping(sFolder):
    """Good Housekeeping's answers sit on the fulfilment host in the same shape as
    Cosmopolitan's."""
    return readJumpListFaq(sFolder, "w1.buysub.com_pubs_HR_GHK_GHK_FAQ.jsp_cds_mag_code-GHK.html")


def readPublicationFaqs(sFolder):
    """Six publications, four page shapes, one folder.

    The New Yorker and Wired print each question in bold inside ordinary prose;
    Esquire and the two Conde Nast pages on the fulfilment host use the
    definition-list shape already known from Cosmopolitan; USA Today publishes a
    short help centre in headings; Macworld and PC World publish one long page
    with almost no structure, which is kept whole."""
    dNames = {"www.newyorker.com_about_faq.html": "The New Yorker",
              "www.wired.com_about_faq.html": "WIRED",
              "www.macworld.com_faq.html": "Macworld",
              "www.pcworld.com_faq.html": "PC World",
              "help.usatoday.com.html": "USA Today"}
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oPageTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        if oPageTitle and stripTags(oPageTitle.group(1)).lower().startswith("error"): continue
        if "buysub.com" in sName:
            sPublication = ("Esquire" if "/ESQ/" in sName or "_ESQ_" in sName
                            else "WIRED" if "_WIR_" in sName else "The New Yorker")
            lParts = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
                      for oMatch in re.finditer(r"(?is)<h4[^>]*>(.*?)</h4>", sMarkup)]
            for iIndex, (iStart, iAfter, sTitle) in enumerate(lParts):
                iEnd = lParts[iIndex + 1][0] if iIndex + 1 < len(lParts) else len(sMarkup)
                if not sTitle or sTitle.isupper(): continue
                lBody = toMarkdown(sMarkup[iAfter:iEnd], 0)
                if len(" ".join(lBody).split()) < 12: continue
                lArticles.append((sPublication + " subscriptions", sTitle, lBody))
            if not [t for t in lArticles if t[0].startswith(sPublication)]:
                # Esquire's page is Cosmopolitan's shape, and its group names are
                # generic — "Manage Your Account" says nothing about whose account
                # in a guide covering six publications, so each carries its
                # publication.
                for sCategory, sTitle, lBody in readJumpListFaq(sFolder, sName, sPublication):
                    lArticles.append((sPublication + ": " + sCategory if sCategory != sMiscellaneous else sPublication,
                                      sTitle, lBody))
            continue
        sPublication = dNames.get(sName)
        if not sPublication: continue
        lMarks = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(2)))
                  for oMatch in re.finditer(r"(?is)<(strong|b)>(.*?)</\1>", sMarkup)]
        lMarks = [tMark for tMark in lMarks if 10 < len(tMark[2]) < 130]
        if len(lMarks) >= 3:
            for iIndex, (iStart, iAfter, sTitle) in enumerate(lMarks):
                iEnd = lMarks[iIndex + 1][0] if iIndex + 1 < len(lMarks) else len(sMarkup)
                lBody = toMarkdown(sMarkup[iAfter:iEnd], 0)
                if len(" ".join(lBody).split()) < 12: continue
                lArticles.append((sPublication, sTitle, lBody))
            continue
        lHeadings = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(2)))
                     for oMatch in re.finditer(r"(?is)<h([25])[^>]*>(.*?)</h\1>", sMarkup)]
        lHeadings = [tHeading for tHeading in lHeadings if tHeading[2]]
        if len(lHeadings) >= 2:
            for iIndex, (iStart, iAfter, sTitle) in enumerate(lHeadings):
                iEnd = lHeadings[iIndex + 1][0] if iIndex + 1 < len(lHeadings) else len(sMarkup)
                lBody = toMarkdown(sMarkup[iAfter:iEnd], 0)
                if len(" ".join(lBody).split()) < 12: continue
                lArticles.append((sPublication, sTitle, lBody))
            continue
        sBody = findBalanced(sMarkup, r"<main[^>]*>", "main") or findBalanced(sMarkup, r"<body[^>]*>", "body")
        lBody = toMarkdown(sBody, 0) if sBody else []
        if len(" ".join(lBody).split()) >= 60:
            lArticles.append((sPublication, sPublication + " subscriber questions", lBody))
    return lArticles


def readCosmopolitan(sFolder):
    """Cosmopolitan's answers are published by its subscription service as a
    definition list: the term is the question, the description is the answer.

    The group each question belongs to CANNOT be read from what precedes it,
    because every group heading sits in a jump list above every answer. The
    jump list itself is the map: an h4 names a group and the links under it
    name that group's questions by anchor."""
    sPath = os.path.join(sFolder, "w1.buysub.com_pubs_HR_COS_COS_FAQ.jsp_cds_mag_code-COS.html")
    if not os.path.isfile(sPath): return []
    sMarkup = readText(sPath)
    dGroups = {}
    lHeadings = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
                 for oMatch in re.finditer(r"(?is)<h4[^>]*>(.*?)</h4>", sMarkup)]
    for iIndex, (iStart, iAfter, sGroup) in enumerate(lHeadings):
        iEnd = lHeadings[iIndex + 1][0] if iIndex + 1 < len(lHeadings) else len(sMarkup)
        for oLink in re.finditer(r'(?is)<a[^>]*href="#([^"]+)"', sMarkup[iAfter:iEnd]):
            dGroups.setdefault(oLink.group(1), sGroup.title())
    lTerms = [(oMatch.start(), oMatch.end(), oMatch.group(1)) for oMatch in re.finditer(r"(?is)<dt[^>]*>(.*?)</dt>", sMarkup)]
    lArticles = []
    for iIndex, (iStart, iAfter, sTerm) in enumerate(lTerms):
        iEnd = lTerms[iIndex + 1][0] if iIndex + 1 < len(lTerms) else len(sMarkup)
        sTitle = stripTags(sTerm)
        oAnchor = re.search(r'(?is)name="([^"]+)"', sTerm)
        sCategory = dGroups.get(oAnchor.group(1), sMiscellaneous) if oAnchor else sMiscellaneous
        oAnswer = re.search(r"(?is)<dd[^>]*>(.*)", sMarkup[iAfter:iEnd])
        if not oAnswer or not sTitle: continue
        lArticles.append((sCategory, sTitle, toMarkdown(oAnswer.group(1), 0)))
    return lArticles


def readMensHealth(sFolder):
    """Men's Health publishes its answers on the same host as Cosmopolitan, but
    in a third shape again: an h3 names a topic and the bold lines under it are
    the questions within that topic."""
    sPath = os.path.join(sFolder, "w1.buysub.com_pubs_HR_MHL_MHL_FAQ.jsp_cds_mag_code-MHL.html")
    if not os.path.isfile(sPath): return []
    sMarkup = readText(sPath)
    dManifest = readManifest(sFolder)
    sMarkup = absolutize(sMarkup, dManifest.get(os.path.basename(sPath), "https://w1.buysub.com/pubs/HR/MHL/"))
    lArticles = []
    lTopics = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
               for oMatch in re.finditer(r"(?is)<h3[^>]*>(.*?)</h3>", sMarkup)]
    for iIndex, (iStart, iAfter, sTopic) in enumerate(lTopics):
        iEnd = lTopics[iIndex + 1][0] if iIndex + 1 < len(lTopics) else len(sMarkup)
        sChunk = sMarkup[iAfter:iEnd]
        lQuestions = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
                      for oMatch in re.finditer(r"(?is)<strong>(.*?)</strong>", sChunk)]
        if not sTopic: continue
        if not lQuestions:
            lArticles.append(("Subscriber service", sTopic.title(), toMarkdown(sChunk, 0)))
            continue
        sIntro = sChunk[:lQuestions[0][0]]
        if len(stripTags(sIntro).split()) >= 15:
            lArticles.append(("Subscriber service", sTopic.title(), toMarkdown(sIntro, 0)))
        for iQuestion, (iQStart, iQAfter, sQuestion) in enumerate(lQuestions):
            iQEnd = lQuestions[iQuestion + 1][0] if iQuestion + 1 < len(lQuestions) else len(sChunk)
            if not sQuestion: continue
            lArticles.append((sTopic.title(), sQuestion, toMarkdown(sChunk[iQAfter:iQEnd], 0)))
    return lArticles


def readPoe(sFolder):
    """Poe publishes only five help articles, but each is a whole FAQ: eighty-six
    questions between them. Splitting each FAQ at its own question headings turns
    five unnavigable walls into a volume a reader can jump around in, with each
    FAQ's title becoming the category.

    The level to split at is the one the article uses MOST, since Poe's tax
    article groups its questions under headings of a higher level and its
    questions sit a level below."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".json"): continue
        dPayload = json.loads(readText(os.path.join(sFolder, sName)))
        for dArticle in dPayload.get("articles", []):
            sBody = dArticle.get("body") or ""
            sTitle = stripTags(dArticle.get("title") or "")
            lHeadings = re.findall(r"(?is)<h([1-6])[^>]*>", sBody)
            if not lHeadings:
                lArticles.append(("Miscellaneous", sTitle, toMarkdown(sBody, 0)))
                continue
            sLevel = max(set(lHeadings), key=lHeadings.count)
            lParts = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
                      for oMatch in re.finditer(r"(?is)<h" + sLevel + r"[^>]*>(.*?)</h" + sLevel + ">", sBody)]
            sIntro = sBody[:lParts[0][0]]
            if len(stripTags(sIntro).split()) >= 25:
                lArticles.append((sTitle, sTitle + " — introduction", toMarkdown(sIntro, 0)))
            for iIndex, (iStart, iAfter, sQuestion) in enumerate(lParts):
                iEnd = lParts[iIndex + 1][0] if iIndex + 1 < len(lParts) else len(sBody)
                if not sQuestion: continue
                lArticles.append((sTitle, sQuestion, toMarkdown(sBody[iAfter:iEnd], 0)))
    return lArticles


def readAmazonHelp(sFolder, sProduct, sKeepPattern, sLeaveOutPattern=""):
    """Amazon's help pages: the article is the cs-help-content block, its title is
    the page's h1, and its category is THE LAST CRUMB of the trail Amazon prints
    above it — "Fire TV Remotes", "Accessibility for Alexa" and so on.

    ONE READER FOR AMAZON'S ONE HELP TREE (1 December 2026). Fire TV had this reader
    to itself; Echo Show is the second guide cut from the same tree, so the reading
    lives here once and each guide says only what keeps a page and what leaves it
    out. A page whose title and trail never match sKeepPattern was saved by the
    crawl (a page is always saved, only its links are gated) but does not belong in
    this guide, so it is set aside rather than filed under something invented. A
    page whose title matches sLeaveOutPattern is left out and counted."""
    lArticles = []
    iSetAside = 0
    iLicences = 0
    iLeftOut = 0
    iAndroid = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        # THE TRAIL IS ITS OWN DIV (1 December 2026). Taking the first 3,000 characters after the trail's opening tag
        # took the article's first links too, so on Echo Show's pages the "last crumb" was a sentence from the body and
        # a page about an Echo Dot passed as Echo Show. The trail is now the balanced breadcrumb div alone.
        sTrail = findBalanced(sMarkup, r'<div[^>]*class="[^"]*cs-help-breadcrumb[^"]*"', "div")
        # THE ARTICLE ELEMENT, NOT ITS FRAME (1 December 2026). The cs-help-content block also holds the help search
        # box and the trail, so every Echo Show article opened with "Find more solutions" and three trail links, then
        # its own title again as a heading. Amazon's article is the help-content article inside it; its h1 is the
        # title, already the article's heading here, so it is dropped from the body. Older pages without the article
        # element keep the block.
        sBody = (findBalanced(sMarkup, r'<article[^>]*class="[^"]*\bhelp-content\b[^"]*"', "article")
                 or findBalanced(sMarkup, r'<div[^>]*class="[^"]*cs-help-content[^"]*"', "div"))
        if not oTitle or not sBody: continue
        sTitle = stripTags(oTitle.group(1))
        sBody = re.sub(r"(?is)<h1[^>]*>.*?</h1>", "", sBody, count=1)
        lCrumbs = [stripTags(sCrumb) for sCrumb in re.findall(r"(?is)<a[^>]*>(.*?)</a>", sTrail)] if sTrail else []
        lCrumbs = [sCrumb for sCrumb in lCrumbs if sCrumb]
        sCategory = lCrumbs[-1] if lCrumbs else sMiscellaneous
        sWhole = " ".join(lCrumbs) + " " + sTitle
        if not re.search(sKeepPattern, sWhole, re.I):
            iSetAside += 1
            continue
        # THE KINDLE LESSON AGAIN: Amazon publishes the open-source licences for
        # its software AS HELP ARTICLES. "Legal Notices for Fire TV Recast" alone
        # runs to 147,707 words of package names and licence text — half the Fire TV
        # guide. Safety and compliance pages are KEPT; they are real device
        # documentation. Only the licence dumps go.
        if re.match(r"(?i)^legal notices\b", sTitle):
            iLicences += 1
            continue
        # The leave-out pattern reads the category as well as the title (1 December 2026): a page filed under
        # "Support for Echo Show 15" is for that model even when its own title names none.
        if sLeaveOutPattern and re.search(sLeaveOutPattern, sCategory + " :: " + sTitle, re.I):
            iLeftOut += 1
            continue
        # The collection's surfaces are Windows, the web, iPhone and iPad and Alexa: Android-only articles go.
        if re.search(r"(?i)\b(android|fire tablet)\b", sTitle) and not re.search(r"(?i)(iphone|ipad|\bios\b)", sTitle):
            iAndroid += 1
            continue
        # A SIGN-IN LINK CARRYING ANOTHER ADDRESS (1 December 2026): Amazon's "Create an Amazon Account" link puts a
        # whole return address, unencoded, in its query, and the address labeller made a link inside the link. The
        # sign-up page needs none of that query to open.
        sBody = re.sub(r'(?i)href="https://www\.amazon\.com/ap/register\?[^"]*"', 'href="https://www.amazon.com/ap/register"', sBody)
        # "Back to top" ends each part of Amazon's longer articles: furniture, named, removed only as a whole line.
        lBody = [sLine for sLine in toMarkdown(sBody, 0) if sLine.strip().lower() != "back to top"]
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("%s: %d pages set aside because neither their title nor their trail matches %s", sProduct, iSetAside, sKeepPattern)
    logging.info("%s: %d open-source licence pages left out", sProduct, iLicences)
    logging.info("%s: %d pages left out by title (%s)", sProduct, iLeftOut, sLeaveOutPattern or "no pattern")
    logging.info("%s: %d Android-only pages left out", sProduct, iAndroid)
    return lArticles


def readFireTv(sFolder):
    """Amazon's help tree, held to Fire TV."""
    return readAmazonHelp(sFolder, "Fire TV", r"(fire tv|fire stick|firestick|recast)")


def readEchoShow(sFolder):
    """ECHO SHOW (1 December 2026). Amazon's help tree, held to the Echo Show and to
    the accessibility pages for Echo devices with a screen, VoiceView first among
    them. Jamal has an Echo Show 11 (2025 release), so a page whose title names
    another Echo Show model, an Echo Spot, an Echo Hub or a Fire device and does not
    also name the Echo Show 11 is left out: VoiceView's gestures and the buttons
    differ between models, and an article for the wrong one misleads. A page that
    names no model — most of them, written for every Echo device with a screen — is
    kept."""
    sKeep = r"(echo show|voiceview|devices? with a screen|accessibility for alexa|screen magnifier|show and tell)"
    sOtherModel = (r"^(?!.*echo show 11)(?=.*(echo show (5|8|10|15|21)\b|echo show \((1st|2nd|3rd)|echo spot|echo hub"
                   r"|fire tv|fire tablet|kindle|echo auto|echo buds|echo frames|echo (dot|loop|link|plus|flex|input|sub|studio|pop)\b))")
    # Amazon's hub pages are lists of links to the articles, which are here in full: "Support for Echo Show" (four
    # copies, one per way in) and "Accessibility for Alexa".
    sHubs = r":: (support for echo show\b.*|accessibility for alexa)$"
    return readAmazonHelp(sFolder, "Echo Show", sKeep, "(" + sOtherModel + ")|(" + sHubs + ")")


def schemaOrgTable(oMatch):
    """One schema.org definition table as headings and a list: each "Properties from X" row becomes a heading, and each
    property row a list item, "name (expected types): description", so a property is read as one line with its type
    and meaning together rather than as three loose lines."""
    sTable = oMatch.group(0)
    lOut = []
    bOpen = False
    for oRow in re.finditer(r"(?is)<tr[^>]*>(.*?)</tr>", sTable):
        sRow = oRow.group(1)
        oSuper = re.search(r'(?is)<th[^>]*class="supertype-name"[^>]*>(.*?)</th>', sRow)
        if oSuper:
            if bOpen: lOut.append("</ul>")
            lOut.append("<h2>" + stripTags(oSuper.group(1)) + "</h2><ul>")
            bOpen = True
            continue
        oName = re.search(r'(?is)<th[^>]*class="prop-nam"[^>]*>(.*?)</th>', sRow)
        oTypes = re.search(r'(?is)<td[^>]*class="prop-ect"[^>]*>(.*?)</td>', sRow)
        oDesc = re.search(r'(?is)<td[^>]*class="prop-desc"[^>]*>(.*?)</td>', sRow)
        if not oName: continue
        if not bOpen:
            lOut.append("<ul>")
            bOpen = True
        sTypes = re.sub(r"\s+", " ", stripTags(oTypes.group(1)).replace("\u00a0", " ")).strip() if oTypes else ""
        lOut.append("<li><strong>" + stripTags(oName.group(1)) + "</strong>" + (" (" + sTypes + ")" if sTypes else "") + ": " +
                    (oDesc.group(1) if oDesc else "") + "</li>")
    if bOpen: lOut.append("</ul>")
    return "".join(lOut)


def readSchemaOrg(sFolder):
    """SCHEMA.ORG (1 December 2026). The project's own pages: its documentation under /docs/ and the type pages the
    harvester names. Each page's text is the mainContent div; its title is the page title less " - schema.org" or
    " - Schema.org Type". Documentation goes under Documentation and type pages under Types, schema.org itself
    offering no other grouping. A type page's property table is turned into headings and a list (schemaOrgTable).
    The "old_" documentation pages describe retired extensions and are left out, as the collection keeps only what is
    current."""
    lArticles = []
    iOld = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        # schema_org_rdfa is a sixty-word page pointing at the vocabulary as an RDFa download: developer material.
        if "_docs_old_" in sName or "_docs_schema_org_rdfa" in sName:
            iOld += 1
            continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        # mainContent is a div on most pages and an article on some (the data model, the style guide, Schemas, and
        # Health and medical types), which the first build missed.
        sBody = (findBalanced(sMarkup, r'<div[^>]*id="mainContent"', "div")
                 or findBalanced(sMarkup, r'<article[^>]*id="mainContent"', "article"))
        if not oTitle or not sBody: continue
        sTitle = re.sub(r"(?i)\s*-\s*schema\.org(\s+type)?\s*$", "", stripTags(oTitle.group(1))).strip()
        bType = "_docs_" not in sName
        sBody = re.sub(r"(?is)<h1[^>]*>.*?</h1>", "", sBody, count=1)
        sBody = re.sub(r'(?is)<table[^>]*class="definition-table"[^>]*>.*?</table>', schemaOrgTable, sBody)
        sUrl = "https://schema.org/" + sName[len("schema.org_"):-len(".html")].replace("_", "/") + (".html" if not bType else "")
        lArticles.append(("Types" if bType else "Documentation", sTitle, toMarkdown(sBody, 0, sUrl)))
    logging.info("SchemaOrg: %d articles read; %d retired-extension pages left out", len(lArticles), iOld)
    return lArticles


def readRollingStone(sFolder):
    """Rolling Stone's FAQ pages carry the publisher's news headlines in a sidebar
    at the same heading level as their own questions, so the questions are taken
    from the numbered ones — "1. How do I access content" — and the page's own h1
    names the group."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sCategory = stripTags(oTitle.group(1))
        lTokens = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
                   for oMatch in re.finditer(r"(?is)<h3[^>]*>(.*?)</h3>", sMarkup)]
        lQuestions = [tToken for tToken in lTokens if re.match(r"^\d+\.", tToken[2].strip())]
        if lQuestions:
            for iIndex, (iStart, iAfter, sTitle) in enumerate(lQuestions):
                iEnd = lTokens[[t[0] for t in lTokens].index(iStart) + 1][0] if [t[0] for t in lTokens].index(iStart) + 1 < len(lTokens) else len(sMarkup)
                sTitle = re.sub(r"^\d+\.\s*", "", sTitle).strip()
                if not sTitle: continue
                lArticles.append((sCategory, sTitle, toMarkdown(sMarkup[iAfter:iEnd], 0)))
            continue
        sBody = findBalanced(sMarkup, r'<article[^>]*>', "article") or findBalanced(sMarkup, r"<body[^>]*>", "body")
        if sBody: lArticles.append(("Customer service", sCategory, toMarkdown(sBody, 0)))
    return lArticles


def readAirbnb(sFolder):
    """Airbnb's help articles: the title is the h1 and the body is everything
    after it in the page. Its category is the audience line printed above the
    heading — "Home host", "Guest", "Experience host" — which is the only
    grouping Airbnb offers a reader."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_help_article_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        sBefore = sMarkup[:oTitle.start()]
        sCategory = sMiscellaneous
        oAudience = re.search(r"(?is)•\s*([A-Za-z][A-Za-z ]{2,30})</div>", sBefore[-4000:])
        if oAudience: sCategory = oAudience.group(1).strip().title()
        sBody = sMarkup[oTitle.end():]
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 25: continue
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


oVerizonDevice = re.compile(r"(apple|samsung|google|motorola|pixel|iphone|ipad|galaxy|watch|tablet|kyocera|nokia|orbic|tcl|razr|blackberry|sonim|schok|jitterbug|hotspot|inseego|moto|nighthawk|verizon jetpack)", re.I)


def readVerizonDevices(sFolder):
    """The per-handset half of Verizon's knowledge base."""
    return [tArticle for tArticle in readVerizon(sFolder) if oVerizonDevice.search(tArticle[0])]


def readVerizonService(sFolder):
    """Everything in Verizon's knowledge base that is NOT about one handset:
    plans, billing, accounts, home internet, the network, international use and
    accessibility."""
    return [tArticle for tArticle in readVerizon(sFolder) if not oVerizonDevice.search(tArticle[0])]


def readVerizon(sFolder):
    """Verizon's knowledge base: the article is the topic block, its title is the
    h1 inside it (which Verizon assembles from two spans, so the whitespace
    matters), and the category is the last crumb of its trail."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="BodyContentSection"', "div")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not sBody or not sTitle: continue
        sCategory = sMiscellaneous
        oTrail = re.search(r'(?is)<(nav|ol|ul)[^>]*breadcrumb[^>]*>(.*?)</\1>', sMarkup)
        if oTrail:
            lCrumbs = [stripTags(sCrumb) for sCrumb in re.findall(r"(?is)<a[^>]*>(.*?)</a>", oTrail.group(2))]
            lCrumbs = [sCrumb for sCrumb in lCrumbs if sCrumb and sCrumb.lower() not in ("home", "support", "verizon")]
            if lCrumbs: sCategory = lCrumbs[-1]
        lArticles.append((sCategory, sTitle, toMarkdown(sBody, 0)))
    return lArticles


def readGoogleMeet(sFolder):
    """Google's help centre: the article is the article element, its title is the
    h1 inside it, and its category is the FIRST crumb of the trail — the topic the
    article sits under, "Host controls" rather than the article's own name.

    Google publishes the same article once per platform and the address says which
    in its co= field, so the platform is added to the title: a reader searching for
    the Android instructions finds them by name rather than opening three copies."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_answer_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = findBalanced(sMarkup, r'<article[^>]*class="[^"]*article[^"]*"', "article")
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not sBody or not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        lCrumbs = [stripTags(sCrumb) for sCrumb in re.findall(r'(?is)<li[^>]*breadcrumb[^>]*>(.*?)</li>', sMarkup)]
        lCrumbs = [sCrumb for sCrumb in lCrumbs if sCrumb and sCrumb.lower() != sTitle.lower()]
        sCategory = lCrumbs[0] if lCrumbs else sMiscellaneous
        # Google leaves 53 of these articles with no topic crumb at all, which
        # buries Lookout, Live Transcribe, braille and the display settings in
        # Miscellaneous. Where the trail says nothing, the article's own title
        # does: it names its subject in its first words.
        if sCategory == sMiscellaneous:
            for sWords, sLabel in [
                    (r"lookout", "Lookout: Explore your surroundings"),
                    (r"braille|brailleback", "Braille"),
                    (r"live transcribe|sound notification|live caption|caption", "Live Transcribe and captions"),
                    (r"hearing aid|hearing device|audio|mono|volume", "Hearing"),
                    (r"magnif|colou?r|contrast|text & display|display size|font", "Seeing the screen"),
                    (r"talkback", "TalkBack: Hear your screen read out loud"),
                    (r"label|clickable|touch target|contrast ratio|view |element", "Making an app accessible"),
                    (r"voice access", "Voice Access: Control a device with your voice"),
                    (r"switch|autoclick|dwell|action", "Switches and timing")]:
                if re.search(sWords, sTitle, re.I):
                    sCategory = sLabel
                    break
        oPlatform = re.search(r"(?i)Platform_?3D([A-Za-z]+)", sName)
        if oPlatform:
            sPlatform = {"desktop": "Computer", "android": "Android", "ios": "iPhone and iPad",
                         "iphone": "iPhone and iPad"}.get(oPlatform.group(1).lower(), oPlatform.group(1))
            sTitle = sTitle + " (" + sPlatform + ")"
        lArticles.append((sCategory, sTitle, toMarkdown(sBody, 0)))
    return lArticles


def readZendeskTree(sFolder):
    """A Zendesk estate's articles with where each sits: (category, top section, section, title, body markup, url).
    The top section is the outermost section above the article, followed through parent_section_id, so Box's
    "Getting Started with Box Drive" is found under "Box Drive". Each article once, by its id."""
    dSections, dCategories, dArticles = {}, {}, {}
    lPayloads = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".json"): continue
        dPayload = json.loads(readText(os.path.join(sFolder, sName)))
        lPayloads.append(dPayload)
        for dCategory in dPayload.get("categories", []): dCategories[dCategory["id"]] = dCategory["name"]
        for dSection in dPayload.get("sections", []):
            dSections[dSection["id"]] = (dSection["name"], dSection.get("category_id"), dSection.get("parent_section_id"))
    for dPayload in lPayloads:
        for dArticle in dPayload.get("articles", []):
            if dArticle.get("draft") or dArticle["id"] in dArticles: continue
            iSection = dArticle.get("section_id")
            iTop, setVisited = iSection, set()
            while iTop in dSections and dSections[iTop][2] in dSections and iTop not in setVisited:
                setVisited.add(iTop)
                iTop = dSections[iTop][2]
            tTop = dSections.get(iTop, ("", None, None))
            dArticles[dArticle["id"]] = (dCategories.get(tTop[1], ""), tTop[0], dSections.get(iSection, ("",))[0],
                                         dArticle["title"], dArticle.get("body") or "", dArticle.get("html_url") or "")
    return list(dArticles.values())


def buildFromTree(sFolder, sProduct, fPlace):
    """Turns a Zendesk tree into articles. fPlace(category, top section, section, title) returns the guide's
    category for an article, or "" to leave it out; what is left out is counted by its reason in the log."""
    lArticles, dLeftOut = [], {}
    for sCategory, sTop, sSection, sTitle, sBody, sUrl in readZendeskTree(sFolder):
        sPlace = fPlace(sCategory, sTop, sSection, sTitle)
        sReason = "%s / %s" % (sCategory, sTop)
        # The collection's surfaces are Windows, the web, iPhone and iPad and Alexa: Android-only articles go.
        if sPlace and re.search(r"(?i)\bandroid\b", sSection + " " + sTitle) and not re.search(r"(?i)(iphone|ipad|\bios\b)", sTitle):
            sPlace, sReason = "", "Android only"
        if not sPlace:
            dLeftOut[sReason] = dLeftOut.get(sReason, 0) + 1
            continue
        lArticles.append((sPlace, sTitle, toMarkdown(sBody, 0, sUrl)))
    logging.info("%s: %d articles kept; %d left out: %s", sProduct, len(lArticles), sum(dLeftOut.values()),
                 "; ".join("%s %d" % (s, dLeftOut[s]) for s in sorted(dLeftOut)))
    return lArticles


# BOX (15 November 2026): 2,883 articles, of which a person who keeps, shares and signs files in Box needs about a
# third. Left out, as Bitwarden's administrator half and RIM's change log were: release notes and announcements (1,729
# articles of version history); the administrator's console and the products only an administrator runs (Admin Tools,
# Shield, Governance, Compliance, Archive, Shuttle for migrations, the developer Platform and the MCP server); the
# integrations with business systems (Salesforce, NetSuite, ServiceNow, Workday) and the partner programs; Box's
# training and certification pages; and the AI agent templates. Categories are Box's own products, its guides and its
# troubleshooting for each kept together, and every integration a person uses (Office, Teams, Slack, Google, Outlook,
# Zoom, Adobe, Copilot) is under one heading.
lBoxLeftOutTops = ["announcements", "release notes", "box admin tools", "box shield", "box governance", "box compliance",
                   "box archive", "box shuttle", "box platform", "box mcp server", "box for salesforce",
                   "box for oracle netsuite", "box for servicenow", "box for workday", "box partner programs",
                   "box security integrations", "virtual environments", "getting started for admins",
                   "ai agent templates", "how it works", "box certified professional", "box education",
                   "box guidance services", "box local", "intelligent content certification"]


def placeBox(sCategory, sTop, sSection, sTitle):
    sTopLower = sTop.lower()
    if sTopLower in lBoxLeftOutTops: return ""
    if sCategory == "Integrations": return "Box with other apps"
    if sCategory in ("Account and Billing", "Working with Box Support"): return "Your account, billing and support"
    if sCategory == "Getting started": return "Getting started"
    if sCategory == "Learning": return "Learning guides"
    if sTopLower == "box fundamentals": return "Using Box: files, folders and sharing"
    if sTopLower == "accessibility": return "Getting started"
    return sTop


def readBox(sFolder):
    return buildFromTree(sFolder, "Box", placeBox)


# EGNYTE (15 November 2026): 1,511 articles in 32 categories, written mostly for the company's administrators. Kept: the
# web app, the desktop app, the mobile app, the pages for everyday users, the Microsoft and Google integrations, the AI
# assistant, Document Room, Document Portal, DocuSign, the other integrations a person uses, billing and support. Left
# out: the announcements (579 release notes, the known issues and the support lifecycle); the administrators' half
# (Admin Users, Secure and Govern, Reporting, the Migration App, Smart Cache, Storage Sync, External Replication, Data
# Fabric, FTP server setup, the API, compliance and incident pages); and the industry editions for architects and life
# sciences. The web app's few administrator topics (encryption keys) go with the administrators.
lEgnyteKept = {"WebUI": "The web app", "Desktop App": "The desktop app", "Mobile": "The mobile app",
               "Non-Admin Users": "For everyday users", "Microsoft Integrations": "Egnyte with Microsoft 365",
               "Google Apps": "Egnyte with Google", "Egnyte's AI Assistant": "The AI assistant",
               "Document Room": "Document Room and Document Portal", "Document Portal": "Document Room and Document Portal",
               "DocuSign": "Other integrations", "Integrations": "Other integrations",
               "Billing": "Billing and support", "Egnyte": "Billing and support"}


def placeEgnyte(sCategory, sTop, sSection, sTitle):
    sPlace = lEgnyteKept.get(sCategory, "")
    if not sPlace: return ""
    if sTop in ("Enterprise Key Management (EKM)", "Security & Administration", "Single Sign-On", "Public Cloud"): return ""
    return sPlace


def readEgnyte(sFolder):
    return buildFromTree(sFolder, "Egnyte", placeEgnyte)


# CLUBHOUSE (17 November 2026): 116 articles in Clubhouse's own categories. Left out, under the collection's rule
# against legal language: the Legal category, the law enforcement and government requests, the policies, the copyright
# notices, the country notices (Germany's Impressum) and the UK and EEA cancellation form. The categories are
# Clubhouse's own, without the emoji some carry; a section filed in no category goes under its own name.
lClubhouseLeftOut = ["legal", "law enforcement", "policies", "copyright violation", "country-specific information"]


def placeClubhouse(sCategory, sTop, sSection, sTitle):
    # The community guidelines are the rules of the rooms, in plain words, so they stay beside the policies' other help.
    if re.search(r"(?i)guidelines", sTitle): return re.sub(r"[^\w&,'\-?: ]", "", sCategory or sTop or "").strip() or sMiscellaneous
    for sName in (sCategory, sTop, sSection):
        sPlain = re.sub(r"[^\w&,'\- ]", "", sName or "").strip().lower()
        if any(sPlain.startswith(s) for s in lClubhouseLeftOut): return ""
    if re.search(r"(?i)cancellation form|impressum", sTitle): return ""
    sPlace = re.sub(r"[^\w&,'\-?: ]", "", sCategory or sTop or "").strip()
    return sPlace.replace("Acitivty", "Activity") or sMiscellaneous


def readClubhouse(sFolder):
    return buildFromTree(sFolder, "Clubhouse", placeClubhouse)


# ONE PLACER FOR A PLAIN ZENDESK CENTRE (17 November 2026): Patreon, GoFundMe, Fiverr, Ko-fi and Wyzant. The category
# is the publisher's own, without emoji; the collection's standing rule leaves out legal language and developer pages,
# found by the words in the category, section or title. A community's guidelines are its rules in plain words, so
# they stay.
sLegalPattern = (r"(?i)(\blegal\b|terms of (use|service)|terms and conditions|privacy (policy|notice)|cookie|"
                 r"law enforcement|government (agency )?requests|impressum|\bdmca\b|copyright|"
                 r"\bapi\b|developers?\b)")


def plainCategory(sName):
    return re.sub(r"\s+", " ", re.sub(r"[^\w&,'\-?: ]", "", sName or "")).strip()


def placeZendeskPlain(sCategory, sTop, sSection, sTitle):
    if not re.search(r"(?i)guidelines", sTitle):
        for sName in (sCategory, sTop, sSection, sTitle):
            if re.search(sLegalPattern, sName or ""): return ""
    return plainCategory(sCategory) or plainCategory(sTop) or sMiscellaneous


def readZendeskPlain(sFolder):
    return buildFromTree(sFolder, os.path.basename(sFolder.rstrip("\\/")), placeZendeskPlain)


def readZendeskPages(sFolder):
    """A Zendesk centre with its listings turned off (Wyzant, 17 November 2026), read from its drawn pages: the title is
    the article's h1, the body its article-body region, and the trail of links above the title names the category and
    the section, as Zendesk's own themes draw them. The same placer as the listings route leaves out legal pages."""
    lArticles, iLeft = [], 0
    for sName in sorted(os.listdir(sFolder)):
        if "_articles_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r'(?is)<h1[^>]*class="[^"]*article-title[^"]*"[^>]*>(.*?)</h1>', sMarkup) or re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*\barticle-body\b', "div")
                 or findBalanced(sMarkup, r'<section[^>]*class="[^"]*\barticle-info\b', "section")
                 or findBalanced(sMarkup, r"<article[^>]*>", "article")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not sTitle or not sBody: continue
        sTrail = (findBalanced(sMarkup, r'<ol[^>]*class="[^"]*breadcrumbs', "ol")
                  or findBalanced(sMarkup, r'<nav[^>]*(aria-label="[^"]*[Bb]readcrumb|class="[^"]*breadcrumb)', "nav") or "")
        lsTrail = [stripTags(s) for s in re.findall(r"(?is)<li[^>]*>(.*?)</li>", sTrail)]
        lsTrail = [s for s in lsTrail if s and s != sTitle]
        sCategory = lsTrail[1] if len(lsTrail) > 1 else ""
        sSection = lsTrail[-1] if len(lsTrail) > 2 else ""
        sPlace = placeZendeskPlain(sCategory, sSection, sSection, sTitle)
        if not sPlace:
            iLeft += 1
            continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 20: continue
        lArticles.append((sPlace, sTitle, lBody))
    logging.info("%s: %d articles read from drawn pages; %d legal pages left out", os.path.basename(sFolder), len(lArticles), iLeft)
    return lArticles


# BY SECTION WHEN THE CATEGORIES ARE AUDIENCES (17 November 2026). Patreon files 422 articles under three categories
# (creators, members, general) and Fiverr 299 under three (clients, freelancers, Pro clients): three headings over
# hundreds of articles is no help to someone moving by heading. Their sections are the subjects, so the heading is the
# audience and the section, "Creators: Going Live". Ko-fi files everything under "All Help Articles", so its sections
# alone are the headings. Each section's own name is kept, with the stray spaces and tabs some carry removed.
dAudience = {"creator topics": "Creators", "member topics": "Members", "general topics": "General",
             "for clients": "Clients", "for freelancers": "Freelancers", "for pro clients": "Pro clients",
             # Mercury (19 November 2026): Business and Personal accounts, each with its own Getting Started and Send Money.
             "business": "Business", "personal": "Personal", "mercury business": "Business", "mercury personal": "Personal"}
dSameSection = {"advanced": "Advanced features", "get started with": "Getting started"}


def placeZendeskSection(sCategory, sTop, sSection, sTitle):
    if not placeZendeskPlain(sCategory, sTop, sSection, sTitle): return ""
    sSub = plainCategory(sTop or sSection)
    sSub = dSameSection.get(sSub.lower(), sSub)
    if not sSub: return plainCategory(sCategory) or sMiscellaneous
    sAudience = dAudience.get(plainCategory(sCategory).lower(), "")
    return (sAudience + ": " + sSub if sAudience else sSub)


def readZendeskSection(sFolder):
    return buildFromTree(sFolder, os.path.basename(sFolder.rstrip("\\/")), placeZendeskSection)


# TESTRAIL (10 December 2026): a Zendesk centre in six categories. The User Guide, Integrations and Test Automation are
# help for people who write and run tests; the API Manual is for programmers, the Server Guide for whoever installs and
# runs TestRail Server, and the Release Notes are history, so those three are left out, as the preamble says.
sTestRailLeftOut = r"(?i)^(api manual|server guide|release notes)$"


def placeTestRail(sCategory, sTop, sSection, sTitle):
    if re.search(sTestRailLeftOut, plainCategory(sCategory)): return ""
    return placeZendeskSection(sCategory, sTop, sSection, sTitle)


def readTestRail(sFolder):
    return buildFromTree(sFolder, "TestRail", placeTestRail)


# ALPHA ANYWHERE (10 December 2026). Alpha Software's documentation site, the successor to Alpha Five's. The harvest
# followed the site's own search addresses, which answer with a real page whose canonical link says where it lives, so
# one page can arrive under two addresses. Kept, once each by its canonical address: the User's Guide, How To,
# Troubleshooting and Getting Started. Left out: the programming reference (Xbasic, the client and server interfaces and
# Action Javascript, 512 pages reached through search), the server pages, the obsolete pages, and pages with no
# canonical address. The category is the first two steps of the trail above each page, the publisher's own.
lAlphaKeptSections = {"Guides": "", "HowTo": "How to", "Troubleshooting": "Troubleshooting", "GettingStarted": "Getting started"}


def readAlphaAnywhere(sFolder):
    lArticles, setSeen, dLeftOut = [], set(), {}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oCanonical = re.search(r'rel="canonical" href="([^"]+)"', sMarkup)
        sCanonical = oCanonical.group(1) if oCanonical else ""
        oSection = re.match(r"https://documentation\.alphasoftware\.com/documentation/pages/([^/]+)/", sCanonical)
        sSection = oSection.group(1) if oSection else "(no canonical address)"
        if sSection not in lAlphaKeptSections:
            dLeftOut[sSection] = dLeftOut.get(sSection, 0) + 1
            continue
        if sCanonical in setSeen:
            dLeftOut["a second address for a page already kept"] = dLeftOut.get("a second address for a page already kept", 0) + 1
            continue
        sDoc = findBalanced(sMarkup, r'<div id="doc"', "div")
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sDoc)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        if not sTitle: continue
        sBody = sDoc[oTitle.end():]
        sBody = re.sub(r'(?is)<div id="(announcement|report-issue)".*?</div>', "", sBody)
        lBody = toMarkdown(sBody, 0, sCanonical)
        if len(" ".join(lBody).split()) < 20: continue
        oTrail = re.search(r'(?s)id="bread-crumbs".*?id="page-nav', sMarkup)
        lsTrail = [stripTags(s) for s in re.findall(r"(?s)>([^<>]+)</a>", oTrail.group(0))] if oTrail else []
        lsTrail = [s for s in lsTrail if s and s.lower() not in ("parent", "documentation")]
        sLead = lAlphaKeptSections[sSection]
        sTopic = lsTrail[1] if len(lsTrail) > 1 else ""
        # The trail sometimes shows a folder's own name: "Application_Server", "GettingStartedTutorials".
        sTopic = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", sTopic.replace("_", " ")).strip()
        if sLead and sTopic.lower().startswith(sLead.lower()): sTopic = sTopic[len(sLead):].strip().capitalize()
        sCategory = (sLead + ": " + sTopic if sLead and sTopic else sLead or sTopic or "User's Guide").rstrip(".")
        setSeen.add(sCanonical)
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("Alpha Anywhere: %d articles kept; %d left out: %s", len(lArticles), sum(dLeftOut.values()),
                 "; ".join("%s %d" % (s, dLeftOut[s]) for s in sorted(dLeftOut)))
    return lArticles


# GUSTO (10 December 2026). Gusto's help centre draws its hub pages with script, so the saved hubs are empty and give
# no trail; each article page carries its title and body in the markup. The category is chosen from the title's words,
# the first match winning, so the narrower topics come first; the audience the publisher names in parentheses, such as
# "(for admins)", stays in the title. A section the page folds away ("expand-collapse") keeps its label as a heading.
lGustoTopics = [
    (r"(?i)(integrat|\bsync\b|app directory|connect .* with gusto|powered by)", "Apps and integrations"),
    (r"(?i)(401\(k\)|\bira\b|retirement|plan sponsor|adp test|8955|rollover|vesting)", "Retirement plans"),
    (r"(?i)(insurance|benefit|\bfsa\b|\bhsa\b|health|dental|vision|cobra|commuter|broker|enrol|\beoi\b|prescription|medical)", "Benefits and insurance"),
    (r"(?i)(accountant|partner|\bfirm\b|gusto pro)", "Accountants and partners"),
    (r"(?i)(contractor|1099)", "Contractors"),
    (r"(?i)(\btax|w-2|w-4|\bform\b|forms|filing|\bsui\b|registration|unemployment|compliance)", "Taxes, forms and compliance"),
    (r"(?i)(time off|\bpto\b|sick|hours|time track|attendance|schedul|holiday|leave)", "Time and attendance"),
    (r"(?i)(payroll|\bpay\b|paycheck|paid|deduction|garnish|reimburse|off-cycle|direct deposit|wage|salary|bonus|advance)", "Payroll and getting paid"),
    (r"(?i)(hire|hiring|onboard|offer letter|terminat|dismiss|performance|review|org chart|employee|manager|people)", "People, hiring and performance"),
    (r"(?i)(account|plan\b|sign in|password|admin|company|bank|billing|invoice|subscription)", "Your company account"),
]


def readGusto(sFolder):
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_article_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        if not sTitle: continue
        oCanonical = re.search(r'rel="canonical" href="([^"]+)"', sMarkup)
        sBody = sMarkup[oTitle.end():].split("</body>")[0]
        sBody = re.sub(r'(?is)<div class="expand-collapse"[^>]*>\s*<a[^>]*>.*?<span>(.*?)</span>\s*</a>', r"<h4>\1</h4><div>", sBody)
        sBody = re.sub(r'(?is)<div class="embed-responsive[^"]*">.*?</div>', "", sBody)
        lBody = toMarkdown(sBody, 0, oCanonical.group(1) if oCanonical else "")
        if len(" ".join(lBody).split()) < 25: continue
        sCategory = next((sTopic for sPattern, sTopic in lGustoTopics if re.search(sPattern, sTitle)), "Other topics")
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


# MICROSOFT 365 (15 November 2026): Excel, OneDrive, Outlook, PowerPoint, SharePoint and Word, each gathered from
# support.microsoft.com's own site map with its accessibility articles. One reader serves all six.

# THE COLLECTION'S SURFACES (15 November 2026): Windows, the web, iPhone and iPad (iOS) and Alexa; never Mac or
# Android, never legal language, never a developer's programming interface.
# Products an article can apply to that are outside those surfaces or not the latest version. An article is kept when
# at least one product it applies to is none of these, or when it names no product at all: "latest versions only".
sMicrosoftOlder = (r"(?i)(\bmac\b|macos|android|windows phone|\b20(0\d|1\d|2[0-4])\b|"
                   r"\bserver\b|subscription edition|starter|\bmac\)|for mac|online \(classic\)|sharepoint foundation)")
# Titles that are legal language or a developer's reference rather than help. Narrow on purpose: "Show the developer
# tab", "Save a presentation that contains VBA macros" and Word's legal blackline comparison are help for a person
# using the app, and stay.
sMicrosoftNotHelp = (r"(?i)(privacy (supplement|statement|notice)|terms of (use|service)|license terms|licensing terms|"
                     r"transparency (note|documentation)|ai transparency|visual basic for applications|vba macro to|"
                     r"visual basic project|javascript (api|library)|\bapi\b|\bsdk\b)")

# Topics by words in an article's title, for the articles Microsoft files in no folder of their own. The first match
# wins, so the narrower topics come first. Each product adds its own topics before these.
lMicrosoftTopicsCommon = [
    (r"(?i)\bcopilot\b", "Copilot"),
    (r"(?i)(accessib|screen reader|narrator|jaws|nvda|alt text|dictat|read aloud|immersive reader|high contrast|"
     r"keyboard shortcut|keyboard to|braille)", "Accessibility and keyboard"),
    (r"(?i)(\bshare\b|sharing|co-?author|collaborat|comment|track changes|@mention|permission|invite)", "Sharing and working together"),
    (r"(?i)(\bprint|\bsave\b|saving|\bpdf\b|file format|open a file|recover|autosave|version history|export|import|convert)",
     "Files, saving and printing"),
    (r"(?i)(spelling|grammar|proof|language|translat|editor\b|thesaurus|word count)", "Proofing and language"),
    (r"(?i)(picture|image|photo|shape|icon|smartart|chart|graphic|video|audio|3d model|drawing|\bink\b|wordart|text box)",
     "Pictures, charts and media"),
    (r"(?i)(table\b|tables\b)", "Tables"),
    (r"(?i)(\bfont|format|style|bullet|numbered list|indent|spacing|theme|color|colour|highlight|border|align)",
     "Formatting"),
    (r"(?i)(error|fix|troubleshoot|problem|not working|can.t|cannot|won.t|issue|repair|crash)", "Troubleshooting"),
    (r"(?i)(setting|option|customi|default|ribbon|toolbar|add-in|template|macro|account|sign in|license|subscri|install|"
     r"update|what.s new|new in|get started|basics|quick start|learn)", "Getting started and settings"),
]

dMicrosoftTopics = {
    # ACCESS (3 December 2026): the database app, asked for beside DbDo in the Homer Suite comparison.
    "Access": [
        (r"(?i)(quer|sql|criteria|parameter|expression|aggregate|crosstab|union|join)", "Queries and expressions"),
        (r"(?i)(form\b|forms\b|control|subform|navigation form|split form|combo box|list box)", "Forms and controls"),
        (r"(?i)(report|label|group|sort)", "Reports"),
        (r"(?i)(table|field|data type|primary key|relationship|lookup|index|validation|attachment|calculated)", "Tables, fields and relationships"),
        (r"(?i)(macro|vba|visual basic|module|event|procedure)", "Macros and VBA"),
        (r"(?i)(import|export|link|external|sharepoint|excel|odbc|sql server|dataverse|text file|xml)", "Importing, exporting and linking"),
        (r"(?i)(compact|repair|split|front-end|back-end|multiuser|encrypt|password|trust)", "Managing a database"),
    ],
    "Word": [
        (r"(?i)field code", "Field codes"),
        (r"(?i)(track|revision|compare|combine|protect|restrict|signature|password|similarity|readability)",
         "Reviewing and protecting"),
        (r"(?i)(mail merge|envelope|label)", "Mail merge, envelopes and labels"),
        (r"(?i)(citation|bibliograph|footnote|endnote|caption|table of contents|index|cross-reference|equation|"
         r"\btoc\b|reference)", "References, contents and citations"),
        (r"(?i)(page|margin|section|header|footer|column|orientation|break|layout|watermark|line number|booklet|"
         r"brochure|business card|calendar|fax|hyphenat|tab stop)", "Pages and layout"),
        (r"(?i)(find|replace|bookmark|hyperlink|\blink|copy|paste|clipboard|autocorrect|autotext|text|content control|"
         r"heading|outline|snippet|annotation|emoji|checkbox|checked box|case of)", "Editing text"),
    ],
    "Excel": [
        (r"(?i)(pivot)", "PivotTables"),
        (r"(?i)(chart|graph|sparkline)", "Charts"),
        (r"(?i)(formula|function|calculat|#\w+|reference|\bsum\b|average|lookup|array|lambda|name manager|"
         r"defined name|operator)", "Formulas"),
        (r"(?i)(filter|sort|data validation|conditional format|power query|get & transform|import data|"
         r"data model|what-if|forecast|analy[sz]e|table\b|tables\b|duplicate|flash fill)", "Data and analysis"),
        (r"(?i)(cell|row|column|worksheet|workbook|sheet|freeze|merge|wrap|number format|date|time)",
         "Cells, sheets and workbooks"),
        (r"(?i)(3d maps)", "3D Maps"),
        (r"(?i)(python|office script|script|vba|visual basic|macro|activex|form control|userform|javascript)",
         "Python, scripts and macros"),
        (r"(?i)(connection|external|query|xml|refresh|data type|stock|exchange rate|olap|power bi|access|csv|"
         r"analysis toolpak|regression|scenario|monte carlo|histogram|drop-down)", "Data and analysis"),
        (r"(?i)(number|round|multiply|subtract|divide|digit|decimal|percent|square|negative|thousands|fraction|"
         r"currency|combine|names|text)", "Numbers and text"),
    ],
    "Outlook": [
        (r"(?i)(calendar|meeting|appointment|event|schedul|time zone|availability|room)", "Calendar and meetings"),
        (r"(?i)(contact|people|address book|contact group|distribution list)", "Contacts and people"),
        (r"(?i)(task|to do|to-do)", "Tasks"),
        (r"(?i)(group|delegate|shared mailbox)", "Groups and delegates"),
        (r"(?i)(new outlook|classic outlook|outlook on the web|web app|\bowa\b|compare outlook|outlook for windows)",
         "New and classic Outlook"),
        (r"(?i)(account|pst|ost|imap|pop|exchange|gmail|outlook\.com|sign in|password|profile|data file|"
         r"mailbox|storage|quota|archive)", "Accounts, mailboxes and data files"),
        (r"(?i)(rule|junk|spam|phishing|block|sweep|focused inbox|categor|folder|flag|search|clean up)",
         "Organizing mail"),
        (r"(?i)(email|e-mail|message|mail|attach|signature|reply|forward|send|recall|read receipt|automatic repl|"
         r"out of office|inbox)", "Email"),
    ],
    "PowerPoint": [
        (r"(?i)(animat|transition|motion path|morph)", "Animations and transitions"),
        (r"(?i)(present|slide show|presenter|rehears|record|speaker|live caption|subtitle|broadcast|kiosk|"
         r"laser|teleprompter)", "Presenting and recording"),
        (r"(?i)(slide|layout|master|design|section|background|theme|size|orientation|outline|notes)",
         "Slides and layout"),
    ],
    "OneDrive": [
        (r"(?i)(sync|files on-demand|known folder|back up|backup|sync app|status|icon)", "Syncing and backup"),
        (r"(?i)(storage|plan|space|quota|subscription|account|sign in|personal vault)", "Accounts, storage and plans"),
        (r"(?i)(photo|album|memories|camera upload|video)", "Photos"),
        (r"(?i)(restore|recycle|delete|version|ransomware|recover)", "Deleting and restoring"),
        (r"(?i)(upload|download|file|folder|move|copy|rename|search|find|preview)", "Files and folders"),
    ],
    "SharePoint": [
        (r"(?i)(list|column|view|field|lookup|formula|calculated|validation)", "Lists"),
        (r"(?i)(librar|document|check out|check in|version|metadata|file|folder|upload|download)",
         "Libraries and documents"),
        (r"(?i)(page|site|news|web part|hub|navigation|theme|branding|template)", "Sites and pages"),
        (r"(?i)(workflow|power automate|flow|approval|alert|notification|rule)", "Workflows and alerts"),
    ],
}

# Folders under an app's address that name a topic outright.
dMicrosoftFolders = {"training": "Training", "copilot": "Copilot", "functions": "Excel functions",
                     "get-started": "Getting started and settings", "getstarted": "Getting started and settings",
                     "mail": "Email", "calendar": "Calendar and meetings", "accessibility": "Accessibility and keyboard",
                     "sites-pages": "Sites and pages", "libraries": "Libraries and documents",
                     "functions-data": "Lists", "lists": "Lists", "sharepoint": "Working with SharePoint",
                     "windows": "Syncing and backup", "contacts": "Contacts and people", "people": "Contacts and people",
                     "tasks": "Tasks", "troubleshoot": "Troubleshooting"}


def microsoftLatestTabs(sBody):
    """An article written for several platforms shows them as tabs (Windows, macOS, iOS, Android, Web), each a
    section of its own. The tab list goes, and so does each panel for a Mac or Android; a panel kept for Windows, the
    web or iPhone and iPad starts with its platform's name as a heading, so a reader knows which one it is."""
    sBody = re.sub(r'(?is)<ul[^>]*role="tablist"[^>]*>.*?</ul>', "", sBody)
    sOut, iAt = "", 0
    for oMatch in re.finditer(r'(?is)<section[^>]*role="tabpanel"[^>]*data-tab="([^"]*)"[^>]*>', sBody):
        if oMatch.start() < iAt: continue
        sPanel = findBalanced(sBody[oMatch.start():], r'<section[^>]*>', "section")
        if not sPanel: continue
        sOut += sBody[iAt:oMatch.start()]
        sTab = oMatch.group(1).lower()
        if not re.search(r"(mac|android)", sTab):
            sLabel = {"windows": "Windows", "web": "Web", "new-outlook": "New Outlook", "classic-outlook": "Classic Outlook",
                      "newoutlook": "New Outlook", "classicoutlook": "Classic Outlook", "ios": "iPhone and iPad",
                      "iphone": "iPhone", "ipad": "iPad", "mobile": "iPhone and iPad"}.get(sTab, sTab.replace("-", " ").capitalize())
            sOut += "<h1>" + html.escape(sLabel) + "</h1>" + sPanel
        iAt = oMatch.start() + len(sPanel)
    return sOut + sBody[iAt:]


def readMicrosoftSupport(sFolder, sProduct):
    """One Microsoft 365 app's guide from its support.microsoft.com harvest.

    WHAT IS KEPT. The latest versions only: an article whose Applies To list names only Mac, mobile or older versions
    (2024 and before), or a server edition, is left out, as is one Microsoft writes for the administrator (an
    address with an admin folder). Each article is read once, though Microsoft serves some under two spellings of
    the same address (/en-us/Excel/ and /en-us/excel/).

    WHERE IT GOES. An article Microsoft files in a folder of its own (functions, training, copilot, mail, calendar,
    the accessibility articles) takes that folder's topic. The rest, filed under the app alone, are placed by the
    words in their titles, the app's own topics first and then those every app shares. The Applies To line is kept
    as the article's first line, so a reader knows which versions it describes."""
    lArticles, setSeen, setTexts = [], set(), set()
    iOlder = iAdmin = iCopies = iNotHelp = 0
    lTopics = dMicrosoftTopics.get(sProduct, []) + lMicrosoftTopicsCommon
    sArea = sProduct.lower()
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html") or "_sitemaps_" in sName: continue
        oPath = re.match(r"(?i)support\.microsoft\.com_en-us_(accessibility_)?" + re.escape(sArea) + r"(?:_(.+))?\.html$", sName)
        if not oPath or not oPath.group(2): continue
        lParts = oPath.group(2).lower().split("_")
        sKey = (oPath.group(1) or "").lower() + "/".join(lParts)
        if sKey in setSeen:
            iCopies += 1
            continue
        setSeen.add(sKey)
        if "admin" in lParts[:-1] or lParts[0] == "category":
            iAdmin += lParts[0] != "category"
            continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sBody = findBalanced(sMarkup, r'<div[^>]*class="[^"]*learnArticleContent', "div") or \
                findBalanced(sMarkup, r'<main[^>]*>', "main")
        if not oTitle or not sBody: continue
        sTitle = stripTags(oTitle.group(1))
        lApplies = [stripTags(s) for s in re.findall(r'(?is)<span[^>]*class="appliesToItem"[^>]*>(.*?)</span>', sMarkup)]
        if lApplies and all(re.search(sMicrosoftOlder, s) for s in lApplies):
            iOlder += 1
            continue
        if re.search(r"(?i)(\bmac\b|android|outlook lite|\b20(0\d|1\d)\b)", sTitle) and \
           not re.search(r"(?i)(windows|\bweb\b|\bpc\b|\bios\b|iphone|ipad)", sTitle):
            iOlder += 1
            continue
        if re.search(sMicrosoftNotHelp, sTitle):
            iNotHelp += 1
            continue
        sBody = re.sub(r'(?is)<section[^>]*supAppliesToSection.*?</section>', "", sBody)
        sBody = microsoftLatestTabs(sBody)
        lBody = toMarkdown(sBody, 0, "https://support.microsoft.com/en-us/" + sArea + "/")
        sText = " ".join(lBody)
        if len(sText.split()) < 40 or sText in setTexts:
            iCopies += sText in setTexts
            continue
        setTexts.add(sText)
        if lApplies: lBody = ["Applies to: " + ", ".join(s for s in lApplies if not re.search(sMicrosoftOlder, s)) + ".", ""] + lBody
        sCategory = ""
        if oPath.group(1): sCategory = "Accessibility and keyboard"
        elif len(lParts) > 1: sCategory = dMicrosoftFolders.get(lParts[0], "")
        # FUNCTIONS ARE THE APP'S OWN (5 December 2026). Microsoft keeps every app's function articles in a functions
        # folder, and the map named them "Excel functions" in whatever guide they fell in: Access's guide had 147 of its
        # own expression functions -- Abs, DateSerial, IIf -- under "Excel functions".
        if sCategory == "Excel functions" and sProduct != "Excel": sCategory = sProduct + " functions"
        if not sCategory and sProduct == "Excel" and re.search(r"(?i)\bfunctions?$", sTitle): sCategory = "Excel functions"
        if not sCategory:
            for sPattern, sLabel in lTopics:
                if re.search(sPattern, sTitle):
                    sCategory = sLabel
                    break
        lArticles.append((sCategory or sMiscellaneous, sTitle, lBody))
    # A topic with one or two articles is not worth a heading of its own: they join Miscellaneous.
    dCounts = {}
    for sCategory, sTitle, lBody in lArticles: dCounts[sCategory] = dCounts.get(sCategory, 0) + 1
    lArticles = [(sCategory if dCounts[sCategory] >= 3 else sMiscellaneous, sTitle, lBody) for sCategory, sTitle, lBody in lArticles]
    logging.info("%s: %d articles; left out %d for older versions, Mac or Android only, %d for administrators, %d legal or "
                 "developer pages, %d copies", sProduct, len(lArticles), iOlder, iAdmin, iNotHelp, iCopies)
    return lArticles


def readMicrosoftExcel(sFolder): return readMicrosoftSupport(sFolder, "Excel")
def readMicrosoftOneDrive(sFolder): return readMicrosoftSupport(sFolder, "OneDrive")
def readMicrosoftOutlook(sFolder): return readMicrosoftSupport(sFolder, "Outlook")
def readMicrosoftPowerPoint(sFolder): return readMicrosoftSupport(sFolder, "PowerPoint")
def readMicrosoftSharePoint(sFolder): return readMicrosoftSupport(sFolder, "SharePoint")
def readMicrosoftWord(sFolder): return readMicrosoftSupport(sFolder, "Word")
def readMicrosoftAccess(sFolder): return readMicrosoftSupport(sFolder, "Access")


def googleTopicNames(sFolder):
    """Google's topic names by topic number, read from the centre's own pages (14 November 2026). Google no longer
    puts a trail above an article, so the category is found the way a reader finds it: the front page lists its
    topics as headings with their articles under them, every link to an article carries the topic it was listed
    under (ref_topic=), and a topic page's own heading names its topic. Returns {topic number: name}."""
    dNames = {}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html") or "_answer_" in sName: continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTopic = re.search(r"_topic_(\d+)", sName)
        if oTopic:
            oHeading = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
            if oHeading: dNames.setdefault(oTopic.group(1), stripTags(oHeading.group(1)))
        sHeading = ""
        for oMatch in re.finditer(r'(?is)<h3[^>]*>(.*?)</h3>|<a[^>]*href="[^"]*/answer/\d+[^"]*ref_topic=(\d+)[^"]*"', sMarkup):
            if oMatch.group(1) is not None:
                sHeading = stripTags(oMatch.group(1))
            elif sHeading and not oTopic:
                dNames.setdefault(oMatch.group(2), sHeading)
    return dNames


def readGoogleTopics(sFolder, fPlace=None):
    """A Google help centre whose articles carry no trail (Calendar, Chat, Keep, Sites, Tasks and the Docs editors,
    gathered November 2026). The article, title and platform are read as readGoogleMeet reads them; the category is
    the topic most links to the article name, by googleTopicNames. An article no topic lists goes to Miscellaneous.
    fPlace(answer number, title, category), when given, returns the category to file the article under, or "" to
    leave it out: one harvest can then make several guides, as the Docs editors' does (15 November 2026).
    Returns (category, title, body) like every reader."""
    dNames = googleTopicNames(sFolder)
    dVotes = {}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        for oMatch in re.finditer(r'href="[^"]*/answer/(\d+)[^"]*ref_topic=(\d+)', sMarkup):
            if oMatch.group(2) in dNames:
                dCount = dVotes.setdefault(oMatch.group(1), {})
                dCount[dNames[oMatch.group(2)]] = dCount.get(dNames[oMatch.group(2)], 0) + 1
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_answer_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = findBalanced(sMarkup, r'<article[^>]*class="[^"]*article[^"]*"', "article")
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not sBody or not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        # Legal language is not help: Google's policy and notice pages are left out, as Microsoft's are.
        if re.search(r"(?i)(cookies notification|exceptions for educational|terms of service|privacy (policy|notice)|"
                     r"program policies|transparency (note|report))", sTitle): continue
        sBody = re.sub(r"(?is)<h1[^>]*>.*?</h1>", "", sBody, count=1)
        oId = re.search(r"_answer_(\d+)", sName)
        dCount = dVotes.get(oId.group(1), {}) if oId else {}
        sCategory = max(sorted(dCount), key=lambda s: dCount[s]) if dCount else sMiscellaneous
        if fPlace:
            sCategory = fPlace(oId.group(1) if oId else "", sTitle, sCategory)
            if not sCategory: continue
        oPlatform = re.search(r"(?i)Platform_?3D([A-Za-z]+)", sName)
        if oPlatform:
            # The collection's surfaces are Windows, the web, iPhone and iPad and Alexa: Google's Android edition of
            # an article is left out, its Computer and iPhone and iPad editions kept.
            if oPlatform.group(1).lower() == "android": continue
            sPlatform = {"desktop": "Computer", "ios": "iPhone and iPad",
                         "iphone": "iPhone and iPad"}.get(oPlatform.group(1).lower(), oPlatform.group(1))
            sTitle = sTitle + " (" + sPlatform + ")"
        elif re.search(r"(?i)\bandroid\b", sTitle) and not re.search(r"(?i)(iphone|ipad|\bios\b|computer|web)", sTitle):
            continue
        # THE PLATFORM SWITCHER IS NOT TEXT (15 November 2026): Google heads each platform's part with a row of links
        # to every edition, Android's included -- "[Computer](...) [Android phone & tablet](...)[iPhone & iPad](...)"
        # -- which a screen reader read as a line of links three times an article. The rows are dropped.
        lBody = [sLine for sLine in toMarkdown(sBody, 0)
                 if not re.match(r"^\s*(\[(Computer|Android phone & tablet|Android|iPhone & iPad)\]\([^)]*\)\s*)+$", sLine)]
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


# THE DOCS EDITORS (15 November 2026): Google keeps the help for Docs, Sheets, Slides, Forms and Vids in one centre,
# support.google.com/docs, and one harvest of it makes a guide for each. Each article goes to the product whose topic
# lists it most: a topic's product is found by following the ref_topic each topic page gives its subtopics up to
# Docs, Sheets, Slides, Forms or Vids. Google's older topics hang from none of these, so they are named here from what
# they hold (the function lists are Sheets', the page-setup topics Docs', the presenting topics Slides'). Topics that
# serve every editor -- sharing, Drive, offline work, accessibility, Gemini, getting help -- are placed by the product
# the article's title names, and an article that names none goes into the Docs, Sheets and Slides guides alike, under
# its own topic, since a reader of any one of them needs it. Google Pics, eight articles about an image maker, is left
# out as too thin for a guide; so is Drawings, which has no topic of its own.
dDocsEditorsRoots = {"9046002": "Docs", "9054603": "Sheets", "9052835": "Slides", "9055404": "Forms", "14950067": "Vids",
                     "17164909": "Pics"}
dDocsEditorsOlderTopics = {
    "1240289": "Sheets", "1361467": "Sheets", "1361471": "Sheets", "1361472": "Sheets", "1361474": "Sheets",
    "15158": "Sheets", "3046366": "Sheets",
    "1361461": "Docs", "1361462": "Docs", "1361463": "Docs", "1361464": "Docs", "9045752": "Docs", "9045753": "Docs",
    "9045929": "Docs", "9045930": "Docs", "9045931": "Docs",
    "1694827": "Slides", "1694924": "Slides", "1694925": "Slides", "1694926": "Slides", "19431": "Slides",
    "6063584": "Forms", "6063592": "Forms", "6063593": "Forms"}
lDocsEditorsTitleWords = [
    ("Docs", r"(?i)\b(google docs|in docs|docs with|a document|documents?\b)"),
    ("Sheets", r"(?i)\b(google sheets|in sheets|sheets with|spreadsheets?|pivot|formula|function|chart|cells?\b)"),
    ("Slides", r"(?i)\b(google slides|in slides|slides with|presentations?|presenter|speaker notes|slideshow)"),
    ("Forms", r"(?i)\b(google forms?|in forms|quiz|form responses|responders?)"),
    ("Vids", r"(?i)\b(google vids|in vids|vids with|voiceovers?)")]


def docsEditorsPlacer(sFolder, sProduct):
    """fPlace for readGoogleTopics: the category an article of the Docs editors' harvest takes in sProduct's guide."""
    dNames = googleTopicNames(sFolder)
    dParent, dVotes, dLinks = {}, {}, {}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        for sChild, sParent in re.findall(r'/docs/topic/(\d+)[^"]*?ref_topic=(\d+)', sMarkup):
            if sChild != sParent: dParent.setdefault(sChild, sParent)
        for sAnswer, sTopic in re.findall(r'/docs/answer/(\d+)[^"]*?ref_topic=(\d+)', sMarkup):
            dCount = dVotes.setdefault(sAnswer, {})
            dCount[sTopic] = dCount.get(sTopic, 0) + 1
        oFrom = re.search(r"_answer_(\d+)", sName)
        if oFrom:
            for sTo in set(re.findall(r'/docs/answer/(\d+)', sMarkup)):
                if sTo != oFrom.group(1): dLinks.setdefault(sTo, []).append(oFrom.group(1))

    def productOf(sTopic):
        setSeen = set()
        while sTopic not in dDocsEditorsRoots and sTopic not in dDocsEditorsOlderTopics and sTopic in dParent and sTopic not in setSeen:
            setSeen.add(sTopic)
            sTopic = dParent[sTopic]
        return dDocsEditorsRoots.get(sTopic) or dDocsEditorsOlderTopics.get(sTopic) or ""

    def votedHome(sAnswer):
        dProducts = {}
        for sTopic, iCount in dVotes.get(sAnswer, {}).items():
            sOne = productOf(sTopic)
            if sOne: dProducts[sOne] = dProducts.get(sOne, 0) + iCount
        return max(sorted(dProducts), key=lambda s: dProducts[s]) if dProducts else ""

    def ownTopic(sAnswer, sHome):
        dOwn = dict((sTopic, iCount) for sTopic, iCount in dVotes.get(sAnswer, {}).items() if productOf(sTopic) == sHome and sTopic in dNames)
        return dNames[max(sorted(dOwn), key=lambda s: dOwn[s])] if dOwn else ""

    # AN ARTICLE NO TOPIC LISTS AT ALL goes where the articles that link to it went, with their heading: Sheets'
    # statistics functions (F.DIST.RT, T.INV.2T) are listed by no topic but linked from their siblings. Three rounds
    # let a chain of such articles settle. An article listed only by shared topics is not moved this way.
    dHome = {}
    for sAnswer in dVotes:
        sHome = votedHome(sAnswer)
        if sHome: dHome[sAnswer] = (sHome, ownTopic(sAnswer, sHome))
    for iRound in range(3):
        for sAnswer, lsFrom in dLinks.items():
            if sAnswer in dHome or sAnswer in dVotes: continue
            dLinked = {}
            for sFrom in lsFrom:
                if sFrom in dHome: dLinked[dHome[sFrom]] = dLinked.get(dHome[sFrom], 0) + 1
            if dLinked: dHome[sAnswer] = max(sorted(dLinked), key=lambda t: dLinked[t])

    def place(sAnswer, sTitle, sCategory):
        # A topic's word first, then a title that names one product ("Collaborate with Gemini in Google Slides"),
        # then the articles that link to it, and last every one of Docs, Sheets and Slides.
        sHome, sTopic = dHome.get(sAnswer, ("", "")) if sAnswer in dVotes else ("", "")
        if not sHome:
            lsNamed = [sName for sName, sPattern in lDocsEditorsTitleWords if re.search(sPattern, sTitle)]
            if len(lsNamed) == 1:
                sHome = lsNamed[0]
                sLinkedHome, sLinkedTopic = dHome.get(sAnswer, ("", ""))
                if sLinkedHome == sHome: sTopic = sLinkedTopic
        if not sHome: sHome, sTopic = dHome.get(sAnswer, ("all", ""))
        if sHome == "all": return sCategory if sProduct in ("Docs", "Sheets", "Slides") else ""
        if sHome != sProduct: return ""
        # The heading is the product's own topic that lists the article most, so a Docs article listed also under
        # a Slides topic is filed under the Docs topic.
        return sTopic or sCategory
    return place


def readGoogleDocs(sFolder): return readGoogleTopics(sFolder, docsEditorsPlacer(sFolder, "Docs"))
def readGoogleSheets(sFolder): return readGoogleTopics(sFolder, docsEditorsPlacer(sFolder, "Sheets"))
def readGoogleSlides(sFolder): return readGoogleTopics(sFolder, docsEditorsPlacer(sFolder, "Slides"))
def readGoogleVids(sFolder): return readGoogleTopics(sFolder, docsEditorsPlacer(sFolder, "Vids"))
def readGoogleFormsEditors(sFolder): return readGoogleTopics(sFolder, docsEditorsPlacer(sFolder, "Forms"))


lMpvProgrammer = ["lua scripting", "javascript", "json ipc", "c plugins",
                    "embedding into other programs (libmpv)", "changelog",
                    "using mpv from other programs or scripts", "hooks",
                    "commands specified as arrays", "asynchronous command details",
                    "encoding", "list of events", "synchronous vs. asynchronous",
                    "named arguments", "inconsistencies between options and properties"]


def isMpvProgrammer(sCategory, sTitle):
    """True for the parts of mpv's manual that assume the reader writes code.

    The collection is for END USERS. A command-line option or a keybinding in a
    configuration file is fair game, however technical; a Lua API, a C plugin
    header or a JSON protocol for controlling mpv from another program is not.
    """
    sWhole = (sCategory + " " + sTitle).lower()
    if any(sName in sWhole for sName in lMpvProgrammer): return True
    return bool(re.search(r"(\bapi\b|libmpv|\bipc\b|scripting|\bplugin\b|mpv_[a-z_]+\(|\bcallback\b)", sWhole))


def readMpv(sFolder):
    """mpv publishes its whole documentation as one reference manual. Its h1
    headings are the manual's own parts — SYNOPSIS, INTERACTIVE CONTROL, USAGE,
    OPTIONS — and its h2 headings are the sections within them, so the parts
    become categories and the sections become articles. A part with no sections
    of its own becomes a single article under its own name."""
    lArticles = []
    iProgrammer = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        if "manual" not in sName:
            oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
            sBody = findBalanced(sMarkup, r"<main[^>]*>", "main") or findBalanced(sMarkup, r"<body[^>]*>", "body")
            if oTitle and sBody:
                lBody = toMarkdown(sBody, 0)
                if len(" ".join(lBody).split()) >= 40:
                    lArticles.append(("Installing mpv", stripTags(oTitle.group(1)) or "Installation", lBody))
            continue
        lTokens = sorted([(oMatch.start(), oMatch.end(), 1, stripTags(oMatch.group(1)))
                          for oMatch in re.finditer(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)] +
                         [(oMatch.start(), oMatch.end(), 2, stripTags(oMatch.group(1)))
                          for oMatch in re.finditer(r"(?is)<h2[^>]*>(.*?)</h2>", sMarkup)])
        sCategory = sMiscellaneous
        for iIndex, (iStart, iAfter, iLevel, sTitle) in enumerate(lTokens):
            iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sMarkup)
            if not sTitle: continue
            sTitle = sTitle.strip()
            lBody = toMarkdown(sMarkup[iAfter:iEnd], 0)
            if iLevel == 1:
                sCategory = sTitle.title() if sTitle.isupper() else sTitle
                if isMpvProgrammer(sCategory, ""):
                    iProgrammer += 1
                    continue
                if len(" ".join(lBody).split()) >= 40:
                    lArticles.append((sCategory, sCategory, lBody))
                continue
            if len(" ".join(lBody).split()) < 20: continue
            if isMpvProgrammer(sCategory, sTitle):
                iProgrammer += 1
                continue
            lArticles.append((sCategory, sTitle, lBody))
    logging.info("mpv: %d sections left out as programmer documentation", iProgrammer)
    return lArticles


def readEndNote(sFolder):
    """EndNote's online help is a page-per-topic system from the days of frames.
    It has no headings at all: the topic's name sits in a table cell marked
    heading_title, and the body is everything after the navigation banner. The
    category comes from the file name's own prefix, which is how this help
    system groups its pages — hsr for searching, hsrt for reference types, and
    so on."""
    dPrefixes = {"hsrt": "Reference types and their fields",
                 "hsr": "Searching and finding references",
                 "hsc": "Collecting references",
                 "hso": "Organising your library",
                 "hsf": "Formatting and citing",
                 "hsm": "Your account and settings",
                 "hsg": "Getting started",
                 "h": "General"}
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith((".html", ".htm")): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r'(?is)<td[^>]*class="heading_title"[^>]*>(.*?)</td>', sMarkup)
        if not oTitle: continue
        sTitle = stripTags(re.sub(r"(?is)<!--.*?-->", " ", oTitle.group(1)))
        if not sTitle: continue
        sBody = sMarkup[oTitle.end():]
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 20: continue
        # The prefix is the whole token before the first underscore, not its first
        # letter: hsrt, hsr, hsc. A non-greedy match took "h" from every name and
        # filed 127 of 129 articles under General.
        oPrefix = re.search(r"ENW_([a-z]+)[_.]", sName)
        sCategory = sMiscellaneous
        if oPrefix:
            for sKey in sorted(dPrefixes, key=len, reverse=True):
                if oPrefix.group(1).startswith(sKey):
                    sCategory = dPrefixes[sKey]
                    break
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readMendeley(sFolder):
    """Elsevier answers Mendeley questions one page at a time: the question is the
    h1 and the answer is what follows it."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        lBody = toMarkdown(sMarkup[oTitle.end():], 0)
        if len(" ".join(lBody).split()) < 25: continue
        # Elsevier prints no topic on an answer page — its trail is only Support,
        # Mendeley, and the question itself — so the category is taken from what
        # the question is ABOUT, using the words Mendeley's own product names use.
        sCategory = "Using Mendeley"
        sWhole = sTitle.lower()
        for sWords, sName2 in [("institutional|mie|alumni|admin", "Institutional Edition"),
                               ("web importer|importer|browser", "Web Importer"),
                               ("cite|citation|word|plugin|bibliograph|style", "Citing and the Word plugin"),
                               ("sync|storage|space|library size", "Storage and syncing"),
                               ("account|password|sign in|login|email|profile", "Accounts and signing in"),
                               ("data|privacy|delete|gdpr", "Your data and privacy"),
                               ("install|update|version|system requirement", "Installing and updating"),
                               ("group|share|collaborat", "Groups and sharing"),
                               ("careers|funding|premium|subscription", "Subscriptions and services")]:
            if re.search(sWords, sWhole):
                sCategory = sName2
                break
        if "_answer_" not in sName: sCategory = "Topics and guides"
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readSphinxManual(sFolder, sProductName, sSkipPattern=""):
    """Reads a manual published with Sphinx — Calibre's is one. The body is the
    document region, the title is its h1, and the category is the manual's own
    part, taken from the first path segment of the address."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        if sSkipPattern and re.search(sSkipPattern, sName): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*body[^"]*"[^>]*role="main"', "div")
                 or findBalanced(sMarkup, r'<div[^>]*class="[^"]*documentwrapper', "div")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not oTitle or not sBody: continue
        sTitle = stripTags(oTitle.group(1)).rstrip("¶#").strip()
        if not sTitle: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        lArticles.append((sProductName, sTitle, lBody))
    return lArticles


def readStack(sFolder):
    """Stack Overflow's help centre. Its badge pages are not help — there are 445
    of them, one per badge, each a sentence saying what earns it — so they are
    left out and counted. The privileges pages ARE help: they say what a reader
    may do at each level of reputation."""
    lArticles = []
    iBadges = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        if "_help_badges_" in sName:
            iBadges += 1
            continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*js-help-content', "div")
                 or findBalanced(sMarkup, r'<div[^>]*id="content"', "div")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 25: continue
        sCategory = "Using the site"
        if "_privileges_" in sName: sCategory = "Privileges and reputation"
        elif re.search(r"_(licensing|dmca|legal|policy|gdpr|acceptable)", sName): sCategory = "Rules and legal"
        elif re.search(r"_(moderat|flag|close|delete|review)", sName): sCategory = "Moderation and review"
        elif re.search(r"_(account|password|email|profile|sign)", sName): sCategory = "Your account"
        elif re.search(r"_(asking|answer|question|format|edit|tag|vote|comment|bounty)", sName): sCategory = "Asking and answering"
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("Stack Overflow: %d badge pages left out; a badge description is not help", iBadges)
    return lArticles


def readSimplePages(sFolder, sProduct, sTitlePattern=r"(?is)<h1[^>]*>(.*?)</h1>"):
    """A plain documentation site: the title is the page's h1 (or, where a page has
    none, its title element) and the body is the page's main region."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith((".html", ".htm")): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(sTitlePattern, sMarkup)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        if not sTitle:
            oPageTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
            sTitle = re.sub(r"\s*[-|].*$", "", stripTags(oPageTitle.group(1))).strip() if oPageTitle else ""
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*(inner-page|theme-default-content|content)', "div")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main")
                 or findBalanced(sMarkup, r"<article[^>]*>", "article")
                 or findBalanced(sMarkup, r"<body[^>]*>", "body"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        lArticles.append((sProduct, sTitle.rstrip("#¶").strip(), lBody))
    return lArticles


def readOrgMode(sFolder):
    """Org mode publishes its manual one section per page, each numbered — the
    heading reads "11.3.3 Matching tags and properties" — so the number gives the
    chapter and the chapter gives the category. The chapters are collected in a
    first pass, because the pages arrive in alphabetical order and a section can
    be read before the chapter it belongs to.

    Appendix A is left out: it is the manual's hacking chapter, and every section
    of it — hooks, the property and mapping interfaces, adding export backends,
    translator functions — assumes the reader writes Emacs Lisp."""
    lPages = []
    dChapters = {}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h[1-4][^>]*>(.*?)</h[1-4]>", sMarkup)
        if not oTitle: continue
        sHeading = stripTags(oTitle.group(1)).rstrip("¶").strip()
        if not sHeading: continue
        oNumber = re.match(r"^([0-9]+|[A-Z])((?:\.[0-9]+)*)\s+(.*)$", sHeading)
        sChapter = oNumber.group(1) if oNumber else ""
        sRest = oNumber.group(2) if oNumber else ""
        sTitle = oNumber.group(3).strip() if oNumber else sHeading
        if oNumber and not sRest and sChapter.isdigit(): dChapters[sChapter] = sTitle
        lPages.append((sName, sMarkup, sChapter, sTitle, sHeading))
    lArticles = []
    iHacking = 0
    for sName, sMarkup, sChapter, sTitle, sHeading in lPages:
        if sChapter == "A":
            iHacking += 1
            continue
        sBody = findBalanced(sMarkup, r"<body[^>]*>", "body") or sMarkup
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        if "_guide_" in sName: sCategory = "The compact guide"
        else: sCategory = dChapters.get(sChapter, "The manual")
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("Org mode: %d sections of the hacking appendix left out; they assume the reader writes Emacs Lisp", iHacking)
    return lArticles


def readTexinfo(sFolder, sProduct, reSkip):
    """A manual made by Texinfo, one node a page (4 December 2026, for GNU Emacs and Emacspeak; Org mode keeps its own
    reader). Each page's heading carries its number -- "12.3 Fixing Typos", "Appendix A GNU General Public License" --
    so the number gives the chapter and the chapter the category, collected in a first pass as readOrgMode does, since
    pages arrive in alphabetical order. Texinfo's navigation lines (Next, Previous, Up, Contents, Index), in either
    makeinfo's newer nav-panel or its older header, and the pilcrow link after each heading are taken out. Index pages
    (lists of links to other pages) and whatever reSkip names -- licenses printed in the manual, notes for its
    authors -- are left out, and so is a page with fewer than thirty words, which is only a menu."""
    lPages, dChapters = [], {}
    iSkipped = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h[1-4][^>]*>(.*?)</h[1-4]>", sMarkup)
        if not oTitle: continue
        sHeading = re.sub(r"\s+", " ", stripTags(oTitle.group(1)).replace("\u00b6", "")).strip()
        if not sHeading: continue
        oNumber = re.match(r"^(?:Appendix\s+)?([0-9]+|[A-Z])((?:\.[0-9]+)*)\.?\s+(.*)$", sHeading)
        sChapter = oNumber.group(1) if oNumber else ""
        sTitle = (oNumber.group(3).strip() if oNumber else sHeading).rstrip(".").strip()
        if oNumber and not oNumber.group(2): dChapters[sChapter] = sTitle
        lPages.append((sName, sMarkup, sChapter, sTitle))
    lArticles = []
    for sName, sMarkup, sChapter, sTitle in lPages:
        sChapterTitle = dChapters.get(sChapter, "")
        if re.search(r"\bIndex\b", sTitle) or (reSkip and (reSkip.search(sTitle) or (sChapterTitle and reSkip.search(sChapterTitle)))):
            iSkipped += 1
            continue
        sBody = findBalanced(sMarkup, r"<body[^>]*>", "body") or sMarkup
        sBody = re.sub(r'(?is)<div class="(nav-panel|header)">.*?</div>', "", sBody)
        sBody = re.sub(r'(?is)<a class="copiable-link"[^>]*>.*?</a>', "", sBody)
        sBody = re.sub(r"(?is)<hr\s*/?>", "", sBody)
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        lArticles.append((sChapterTitle or "The manual", sTitle, lBody))
    logging.info("%s: %d pages read as articles, %d left out (indexes, licenses and pages for the manual's authors)", sProduct, len(lArticles), iSkipped)
    return lArticles


def readEmacs(sFolder):
    """The GNU Emacs manual: its indexes, the licenses it prints and the GNU Manifesto are left out."""
    return readTexinfo(sFolder, "GNU Emacs", re.compile(r"(?i)(general public license|free documentation license|gnu manifesto)"))


def readEmacspeak(sFolder):
    """The Emacspeak user manual: its copyright page, the chapter announcing the manual as an open-source project, which
    tells people how to write for the manual rather than how to use Emacspeak, and Emacspeak At Twenty, its author's
    look back over twenty years (20 pages of history, not help), are left out, with its indexes."""
    return readTexinfo(sFolder, "Emacspeak", re.compile(r"(?i)^(copyright|announcing emacspeak manual|how to contribute|authoring guidelines|credits|emacspeak at twenty)"))

# THE HOMER SUITE COMPARISON, CONTINUED (4 December 2026): the three guides whose harvests waited on a reader.
def readDolphinGuideConnect(sFolder):
    """Dolphin's knowledge base is Freshdesk. GuideConnect's category page lists its folders and each folder page its
    articles; an article is kept only when a GuideConnect folder lists it, since the crawl also reached articles on
    SuperNova and EasyReader, Dolphin's other products, which have no guide here. The folder is the category. The title
    is the page's fw-page-title heading and the body its single-article region. Dolphin's own questions page is a run
    of h3 questions under h2 groups, each question an article under its group's name."""
    dFolders = {}
    for sName in sorted(os.listdir(sFolder)):
        if "_solutions_folders_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        sFolderName = html.unescape(stripTags(oTitle.group(1))).split(":")[0].strip() if oTitle else ""
        if not sFolderName: continue
        for sId in re.findall(r"/solutions/articles/(\d+)", sMarkup): dFolders.setdefault(sId, sFolderName)
    lArticles, iOther = [], 0
    for sName in sorted(os.listdir(sFolder)):
        if "_solutions_articles_" not in sName or not sName.endswith(".html"): continue
        oId = re.search(r"_articles_(\d+)", sName)
        sCategory = dFolders.get(oId.group(1) if oId else "")
        if not sCategory:
            iOther += 1; continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r'(?is)<h1[^>]*class="[^"]*fw-page-title[^"]*"[^>]*>(.*?)</h1>', sMarkup) or re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*fw-content--single-article', "div")
                 or findBalanced(sMarkup, r'<[a-z]+[^>]*id="article-body"', "div"))
        if not sTitle or not sBody: continue
        sBody = re.sub(r'(?is)<h1[^>]*class="[^"]*fw-page-title.*?</h1>', "", sBody)
        lArticles.append((sCategory, sTitle, toMarkdown(sBody, 0)))
    for sName in sorted(os.listdir(sFolder)):
        if not sName.startswith("yourdolphin.com_guideconnect-faqs"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        iStart = sMarkup.find("GuideConnect FAQs</h1>")
        if iStart < 0: continue
        sMarkup = sMarkup[iStart:]
        oEnd = re.search(r"(?i)<h3[^>]*>\s*Dolphin Social", sMarkup)
        if oEnd: sMarkup = sMarkup[:oEnd.start()]
        sGroup = "Questions and answers"
        lMarks = list(re.finditer(r"(?is)<(h[23])[^>]*>(.*?)</\1>", sMarkup))
        for i, oMark in enumerate(lMarks):
            sHeading = stripTags(oMark.group(2))
            if oMark.group(1).lower() == "h2":
                sGroup = re.sub(r"(?i)\s*FAQs?$", "", sHeading).strip() + " questions"; continue
            iEnd = lMarks[i + 1].start() if i + 1 < len(lMarks) else len(sMarkup)
            lBody = toMarkdown(sMarkup[oMark.end():iEnd], 0, "https://yourdolphin.com/")
            if sHeading and " ".join(lBody).strip(): lArticles.append((sGroup, sHeading, lBody))
    # THE USER MANUAL (5 December 2026). The knowledge base and the questions page say almost nothing of the address
    # book, the calendar and the other everyday parts; the GuideConnect User Manual does, a chapter each. The harvester
    # now brings the manual's PDF from Dolphin's manuals page. It is read with its layout, as b.suite's manual is, each
    # chapter a category headed "Manual:", so the address book has its own place in the guide. Only one manual is kept:
    # the newest by its version number, US English before UK English of the same version.
    lsManuals = [s for s in os.listdir(sFolder) if s.lower().endswith(".pdf")]
    def manualRank(sName):
        oVersion = re.search(r"(?i)v(?:er(?:sion)?)?[ _.-]?(\d+(?:[._]\d+)*)", sName)
        lnVersion = [int(x) for x in re.split(r"[._]", oVersion.group(1))] if oVersion else [0]
        return (lnVersion, "us" in re.split(r"[^a-z]+", sName.lower()), "uk" in sName.lower())
    for sName in sorted(lsManuals, key=manualRank, reverse=True)[:1]:
        sPath = os.path.join(sFolder, sName)
        lLines = pdfLayoutLines(sPath) or pdfMarkdownLines(sPath)
        # A QUICK REFERENCE CARD IS ONE ARTICLE (6 December 2026, fourth run). What Dolphin's manuals page offers for
        # GuideConnect is a four-page card of keys -- keyboard, remote control and touch screen -- not a manual with
        # chapters, so it has no address book chapter. Cut into parts it became one article named "Part 1"; it is now
        # one article named for what it is.
        if re.search(r"(?i)qrg|quick.?ref", sName):
            lFound = [("Quick reference guide", "Keys for the keyboard, remote control and touch screen", lLines)] if lLines else []
        else: lFound = pdfChapterArticles(lLines, "Manual: ", "Manual", "Dolphin GuideConnect") if lLines else []
        lArticles += lFound
        logging.info("Dolphin GuideConnect: the manual %s gave %d articles%s", sName, len(lFound),
                     "; %d other manuals left out" % (len(lsManuals) - 1) if len(lsManuals) > 1 else "")
    if not lsManuals: logging.warning("Dolphin GuideConnect: no manual PDF was gathered, so the guide has no address book chapter")
    logging.info("Dolphin GuideConnect: %d articles; %d articles on Dolphin's other products left out", len(lArticles), iOther)
    return lArticles


dArrowNames = {">": "Move the selected field", ">>": "Move all fields", "<": "Move the selected field back", "<<": "Move all fields back",
               "^": "Move up", "v": "Move down", "+": "Add", "-": "Remove", "\u2212": "Remove"}


def libreOfficeSwitches(sMarkup):
    """LibreOffice's help writes a passage once for each system or program in a switch, every variant hidden, and its
    script shows the one that fits: "Command" for a Mac and "Ctrl" otherwise, so the text alone read "CommandCtrl+F6"
    (5 December 2026). Each switch keeps its Windows variant, or else its default, and drops the rest (Mac, UNIX, and
    variants for Writer or another program than Base), shown as the script would show them on Jamal's computer."""
    sOut = sMarkup
    for iGuard in range(500):
        oSwitch = re.search(r'(?is)<span[^>]*class="switch(?:inline)?"[^>]*>', sOut)
        if not oSwitch: break
        sWhole = findBalanced(sOut[oSwitch.start():], r'<span[^>]*class="switch', "span")
        sInner = re.sub(r"(?is)^<span[^>]*>|</span>$", "", sWhole)
        dVariants = {}
        iAt = 0
        while True:
            oVariant = re.search(r'(?is)<span[^>]*\bid="(MAC|UNIX|WIN|default|[A-Z]+)[a-z]', sInner[iAt:])
            if not oVariant: break
            sVariant = findBalanced(sInner[iAt + oVariant.start():], r"<span", "span")
            dVariants.setdefault(oVariant.group(1), re.sub(r"(?is)^<span[^>]*>|</span>$", "", sVariant))
            iAt += oVariant.start() + max(len(sVariant), 1)
        sKeep = dVariants.get("WIN", dVariants.get("default", "")) if dVariants else sInner
        sOut = sOut[:oSwitch.start()] + sKeep + sOut[oSwitch.start() + len(sWhole):]
    return sOut


def libreOfficeTables(sMarkup):
    """A table as a list a screen reader moves through item by item (5 December 2026): each row an item, its first cell
    in bold, then the others. A table of terms and their meanings, such as shortcut keys and what they do, reads
    "F6: Jump between the query design areas."; a column of terms with more columns names each, "IS EMPTY: SQL
    command: IS NULL; Meaning: is null". A table whose first cells are sentences, such as Report Builder beside Report
    Wizard, names every cell by its column."""
    def asList(oTable):
        lRows = []
        for sRow in re.findall(r"(?is)<tr\b.*?</tr>", oTable.group(0)):
            lsCells = [re.sub(r"\s+", " ", stripTags(s)).strip() for s in re.findall(r"(?is)<t[dh]\b.*?</t[dh]>", sRow)]
            # A cell's closing period would sit before the semicolon that joins it to the next; the item ends with one.
            lsCells = [s[:-1] if s.endswith(".") and not s.endswith("..") else s for s in lsCells]
            lRows.append((bool(re.search(r'(?i)<th\b|class="tablehead', sRow)), lsCells))
        lsHead = lRows[0][1] if lRows and lRows[0][0] else []
        lBody = [l for bHead, l in lRows[1 if lsHead else 0:] if any(l)]
        if not lBody: return ""
        bTerms = sum(len(l[0]) for l in lBody) / len(lBody) <= 40
        lsItems = []
        for lsCells in lBody:
            if bTerms or not lsHead:
                lsRest = [(lsHead[i] + ": " if lsHead and len(lsCells) > 2 and i < len(lsHead) else "") + s for i, s in enumerate(lsCells) if i and s]
                lsItems.append("<li><strong>%s</strong>%s.</li>" % (html.escape(lsCells[0]), (": " + html.escape("; ".join(lsRest))) if lsRest else ""))
            else:
                lsItems.append("<li>%s.</li>" % html.escape("; ".join("%s: %s" % (lsHead[i] if i < len(lsHead) else "", s) for i, s in enumerate(lsCells) if s)))
        return "<ul>" + "".join(lsItems) + "</ul>"
    return re.sub(r"(?is)<table\b.*?</table>", asList, sMarkup)


def readLibreOfficeBase(sFolder):
    """LibreOffice's help at help.libreoffice.org: the title is the page's h1, and the body is the page's DisplayArea
    from that h1 on, without the search box above it or the donation and license notes below. The categories follow
    the help's own layout: the how-to guides under shared/guide, Base's own windows and dialogs under sdatabase and
    shared/explorer/database, and the shortcut keys; a wizard's pages are gathered under Wizards."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        # SCRIPT AND STYLE OUT FIRST (4 December 2026). The pages as gathered carry scripts whose text holds "<div" and
        # "</div>", which threw the count of DisplayArea's divisions: 69 pages on Jamal's computer gave 4 articles,
        # while the same pages with their scripts trimmed, as uploaded, gave 65.
        sMarkup = re.sub(r"(?is)<(script|style|noscript|template|svg)\b.*?</\1\s*>|<!--.*?-->", "", sMarkup)
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        if not sTitle: continue
        sArea = findBalanced(sMarkup, r'<div[^>]*id="DisplayArea"', "div") or ""
        # Should the area still not balance, the page from its h1 on serves; the cut below ends it at the donation frame.
        if "<h1" not in sArea.lower(): sArea = sMarkup
        iH1 = sArea.lower().find("<h1")
        if iH1 < 0: continue
        sBody = sArea[iH1:]
        sBody = re.sub(r"(?is)^<h1[^>]*>.*?</h1>", "", sBody)
        sBody = re.split(r'(?i)<div[^>]*id="(?:DonationFrame|DEBUG)"|<footer|Please support us!', sBody)[0]
        # A YouTube video asks to be accepted before it plays; the request, its privacy link and its button say nothing
        # a reader of this guide can use.
        sBody = re.sub(r'(?is)<div[^>]*class="youtube_placeholder".*?</button>\s*</div>', "", sBody)
        # THE ARROW BUTTONS BY NAME (4 December 2026). A wizard's page heads each of its arrow buttons with the arrow
        # alone, so a guide heard "v" or "^" as a heading; the help's own sentence under each says what it does. Each is
        # named for that, with the arrow after it, as the button shows it.
        def namedArrow(oMatch):
            sArrow = html.unescape(oMatch.group(2)).strip()
            sName = dArrowNames.get(sArrow)
            return oMatch.group(0) if not sName else "%s%s (%s)%s" % (oMatch.group(1), sName, oMatch.group(2).strip(), oMatch.group(3))
        sBody = re.sub(r"(?is)(<h[2-6][^>]*>)\s*([^<]{1,8}?)\s*(</h[2-6]>)", namedArrow, sBody)
        sBody = libreOfficeTables(libreOfficeSwitches(sBody))
        lBody = toMarkdown(sBody, 0, "https://help.libreoffice.org/latest/")
        if len(" ".join(lBody).split()) < 20: continue
        if "_shared_04_" in sName: sCategory = "Shortcut keys"
        elif re.search(r"(?i)wizard", sTitle) or re.search(r"(?i)(dabawiz|wizard)", sName): sCategory = "Wizards"
        elif "_shared_guide_" in sName: sCategory = "How to work with databases"
        else: sCategory = "Base windows, menus and dialogs"
        lArticles.append((sCategory, sTitle, lBody))
    # TWO PAGES, ONE TITLE (5 December 2026): the Relations window and the Relations dialog are both "Relations". A title
    # already used in its category gets the page's first sentence after it, so a reader can tell the two apart.
    dSeen = {}
    for iAt, (sCategory, sTitle, lBody) in enumerate(lArticles):
        if (sCategory, sTitle) in dSeen:
            sFirst = next((s for s in lBody if s and not s.startswith(("#", "-", "To access"))), "")
            sFirst = re.split(r"(?<=[.!?])\s", sFirst)[0].rstrip(".")
            if sFirst: lArticles[iAt] = (sCategory, "%s -- %s" % (sTitle, sFirst[:80]), lBody)
        dSeen[(sCategory, sTitle)] = True
    return lArticles


def pdfMarkdownLines(sPath):
    """A PDF as Markdown lines, by the kit's own conversion (exec/Python/conversion.py, whose pdf2md route reads type
    sizes for headings), or [] with the reason logged when that cannot run here."""
    sKitPython = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "exec", "Python"))
    try:
        if sKitPython not in sys.path: sys.path.insert(0, sKitPython)
        import conversion
        sDir = tempfile.mkdtemp(prefix="buildGuide-pdf-")
        sSource = os.path.join(sDir, "source.pdf")
        shutil.copyfile(sPath, sSource)
        dResult = conversion.convert(sSource, os.path.join(sDir, "source.md"))
        sText = io.open(dResult["path"], encoding="utf-8-sig").read()
        shutil.rmtree(sDir, ignore_errors=True)
        logging.info("pdf: %s read by %s, %d words", os.path.basename(sPath), dResult.get("route"), len(sText.split()))
        sText = re.sub(r"(?s)^\s*---\n.*?\n---\n", "", sText.replace("\r\n", "\n"))   # the conversion's front matter
        return [s.rstrip() for s in sText.split("\n")]
    except Exception as oError:
        logging.warning("pdf: %s could not be read: %s", os.path.basename(sPath), oError)
        return []


def pdfLayoutLines(sPath):
    """A PDF read line by line with its layout, for manuals whose tables and lists matter (b.suite's braille tables,
    4 December 2026). pdfminer gives each line its place and type size. Lines on one baseline are one row: a row of
    several cells is a table row, written as a list item, "D half note: 135". Larger type is a heading, the largest
    level 1. A line that runs to the right margin is joined to the next, since it wrapped; any other line ends its
    paragraph, so short entries such as "a - 1" stay apart. A line indented past the text's left edge is a list item.
    Returns Markdown lines, or [] with the reason logged when pdfminer is not here."""
    try:
        from pdfminer.high_level import extract_pages
        from pdfminer.layout import LTTextContainer, LTTextLine, LTChar
        logging.getLogger("pdfminer").setLevel(logging.ERROR)
    except Exception as oError:
        logging.warning("pdf: pdfminer is not available (%s), so %s is read without its layout", oError, os.path.basename(sPath))
        return []
    llPages = []
    for oPage in extract_pages(sPath):
        lLines = []
        for oBox in oPage:
            if not isinstance(oBox, LTTextContainer): continue
            for oLine in oBox:
                if not isinstance(oLine, LTTextLine): continue
                sText = re.sub(r"\s+", " ", oLine.get_text()).strip()
                lnSizes = [round(o.size, 1) for o in oLine if isinstance(o, LTChar)]
                if sText and lnSizes: lLines.append((oLine.y0, oLine.x0, oLine.x1, max(set(lnSizes), key=lnSizes.count), sText))
        llPages.append(lLines)
    dWeight = {}
    for lLines in llPages:
        for _, _, _, nSize, sText in lLines: dWeight[nSize] = dWeight.get(nSize, 0) + len(sText)
    if not dWeight: return []
    nBody = max(dWeight, key=dWeight.get)
    lnHeadings = sorted([n for n in dWeight if n > nBody + 0.5], reverse=True)[:3]
    lnBodyX0 = sorted(x0 for lLines in llPages for _, x0, _, nSize, _ in lLines if nSize == nBody)
    nLeft = lnBodyX0[len(lnBodyX0) // 10] if lnBodyX0 else 0
    lnBodyX1 = sorted(x1 for lLines in llPages for _, _, x1, nSize, _ in lLines if nSize == nBody)
    nRight = lnBodyX1[int(len(lnBodyX1) * 0.95)] if lnBodyX1 else 0
    lsOut, sOpen, bWraps, setHeaders = [], "", False, set()
    def close():
        nonlocal sOpen
        if sOpen: lsOut.extend([sOpen, ""]); sOpen = ""
    for lLines in llPages:
        dRows = {}
        for oLine in lLines:
            iKey = next((k for k in dRows if abs(k - oLine[0]) <= 3), round(oLine[0]))
            dRows.setdefault(iKey, []).append(oLine)
        for iKey in sorted(dRows, reverse=True):
            lCells = sorted(dRows[iKey], key=lambda o: o[1])
            nSize = max(o[3] for o in lCells)
            sRow = " ".join(o[4] for o in lCells)
            if nSize in lnHeadings and len(lCells) == 1 and len(sRow) < 160 and re.search(r"[A-Za-z]{2}", sRow):
                close(); bWraps = False; setHeaders.clear()
                lsOut.extend(["#" * (lnHeadings.index(nSize) + 1) + " " + sRow, ""]); continue
            if len(lCells) > 1:
                close(); bWraps = False
                sItem = "- " + lCells[0][4] + ": " + ", ".join(o[4] for o in lCells[1:])
                # A table's header row is printed again on each page it runs over; it is said once per section.
                if not re.search(r"\d", sItem):
                    if sItem in setHeaders: continue
                    setHeaders.add(sItem)
                lsOut.extend([sItem, ""]); continue
            oLine = lCells[0]
            # A body line that starts like Markdown is text: the braille tables list "# - 3456" and "- - 36".
            if re.match(r"^(#|>|[-*+]\s|\d+\.\s)", sRow): sRow = "\\" + sRow
            if sOpen and bWraps: sOpen += " " + sRow
            else:
                close()
                sOpen = ("- " if oLine[1] > nLeft + 12 else "") + sRow
            bWraps = oLine[2] > nRight - 40
        close()
    # Consecutive list items are one list: the blank lines between them go.
    lsTight = []
    for i, s in enumerate(lsOut):
        if not s and lsTight and lsTight[-1].startswith("- ") and i + 1 < len(lsOut) and lsOut[i + 1].startswith("- "): continue
        lsTight.append(s)
    return lsTight



def pdfChapterArticles(lLines, sPrefix, sFallback, sProduct):
    """A manual's Markdown lines as articles (shared by b.suite and GuideConnect, 5 December 2026): each top-level
    chapter a category, named with sPrefix before it; each section beneath it an article; a chapter's own opening text
    an article named for the chapter. With fewer than three articles found -- no usable headings -- the text is cut
    about every 500 words at a paragraph, each part titled with its first words and filed under sFallback."""
    lArticles = []
    lsLevels = [m for m in ("#", "##", "###") if any(s.startswith(m + " ") for s in lLines)]
    if len(lsLevels) < 2: lsLevels = (lsLevels + ["##"])[:2]
    lLead, lChapters = splitMarkdown(lLines, lsLevels[0])
    for sChapter, lChapter in lChapters:
        sChapter = re.sub(r"^\d+(\.\d+)*\.?\s+", "", sChapter).strip()
        if re.match(r"(?i)^(table of )?contents$", sChapter): continue
        sCategory = sPrefix + sChapter
        lOpening, lSections = splitMarkdown(lChapter, lsLevels[1])
        if len(" ".join(lOpening).split()) >= 30: lArticles.append((sCategory, sChapter, lOpening))
        for sTitle, lBody in lSections:
            if len(" ".join(lBody).split()) < 15: continue
            lBody = [re.sub(r"^#{1,6} ", "#### ", s) if re.match(r"^#{1,6} ", s) else s for s in lBody]
            lArticles.append((sCategory, re.sub(r"^\d+(\.\d+)*\.?\s+", "", sTitle).strip() or sTitle, lBody))
    if len(lArticles) < 3:
        lArticles, lPart = [], []
        for s in lLines + [""]:
            lPart.append(re.sub(r"^#{1,6} ", "", s))
            if not s.strip() and len(" ".join(lPart).split()) >= 500:
                lArticles.append((sFallback, "Part %d: %s" % (len(lArticles) + 1, " ".join(" ".join(lPart).split()[:8])), lPart)); lPart = []
        if len(" ".join(lPart).split()) >= 30:
            lArticles.append((sFallback, "Part %d: %s" % (len(lArticles) + 1, " ".join(" ".join(lPart).split()[:8])), lPart))
        logging.warning("%s: a manual had no usable headings, so it is cut into parts", sProduct)
    return lArticles


def readEurobrailleBSuite(sFolder):
    """b.suite's documentation is two PDF files, the manual and the music guide, each offered by a download page
    (makeHarvester version 9 saves them as .pdf). Each is read with its layout (pdfLayoutLines), so its braille tables
    stay one row an item and its menus one entry an item; failing that, by the kit's PDF conversion. Each top-level
    chapter is a category, its sections the articles, and its own opening text an article named for the chapter.
    The music guide's chapters are marked Music, since both documents have chapters on creating and editing files."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.lower().endswith(".pdf"): continue
        sPath = os.path.join(sFolder, sName)
        lLines = pdfLayoutLines(sPath) or pdfMarkdownLines(sPath)
        if not lLines: continue
        bMusic = "music" in sName.lower()
        lFound = pdfChapterArticles(lLines, "Music: " if bMusic else "", "Music guide" if bMusic else "Manual", "Eurobraille b.suite")
        lArticles += lFound
        logging.info("Eurobraille b.suite: %s, %d articles", sName, len(lFound))
    return lArticles


# BRAILLE DEVICES (16 December 2026, Jamal: "app help guides for braille devices including Monarch, Dotpad, the BT line,
# the Humanware line, the Orbit line, and the NBP B2G line"). Their makers publish user guides as documents, mostly Word
# files (makeHarvester version 15 keeps them as .docx), rather than as help centres. A maker's site often keeps older
# editions beside the current one, so each model's newest document is chosen, by the year and month in its address
# and then by the numbers in its name. The kit's own conversion, which runs Pandoc, turns a document into Markdown.

def documentMarkdownLines(sPath):
    """A Word or PDF document as Markdown lines by the kit's own conversion, with pictures left out (their alt text
    is usually repeated as a caption) and the conversion's front matter removed; [] with the reason logged on failure."""
    sExtension = os.path.splitext(sPath)[1].lower()
    if sExtension == ".pdf": return pdfLayoutLines(sPath) or pdfMarkdownLines(sPath)
    sKitPython = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "exec", "Python"))
    try:
        if sKitPython not in sys.path: sys.path.insert(0, sKitPython)
        import conversion
        sDir = tempfile.mkdtemp(prefix="buildGuide-doc-")
        sSource = os.path.join(sDir, "source" + sExtension)
        shutil.copyfile(sPath, sSource)
        dResult = conversion.convert(sSource, os.path.join(sDir, "source.md"))
        sText = io.open(dResult["path"], encoding="utf-8-sig").read()
        shutil.rmtree(sDir, ignore_errors=True)
        logging.info("document: %s read by %s, %d words", os.path.basename(sPath), dResult.get("route"), len(sText.split()))
    except Exception as oError:
        logging.warning("document: %s could not be read: %s", os.path.basename(sPath), oError)
        return []
    sText = re.sub(r"(?s)^\s*---\n.*?\n---\n", "", sText.replace("\r\n", "\n"))
    sText = re.sub(r"!\[[^\]]*\]\([^)]*\)(\{[^}]*\})?", "", sText)   # pictures
    sText = re.sub(r"\[\]\{[^}]*\}", "", sText)                       # empty bookmarks
    # A link to a bookmark inside the document becomes its text, since the document's headings are renamed and split
    # into articles (Orbit's "the-editor" was a broken internal link), and an address in angle brackets becomes a link
    # named by its host, as labelAddresses names a bare one (16 December 2026, the braille guides' first build).
    sText = re.sub(r"\[([^\]]+)\]\(#[^)]*\)", r"\1", sText)
    # A heading's Pandoc attributes, such as {#applications .unnumbered}, are not part of its title.
    sText = re.sub(r"(?m)^(#{1,6} .*?)\s*\{[#.][^}\n]*\}\s*$", r"\1", sText)
    sText = re.sub(r"<(https?://([^/>\s]+)[^>\s]*)>", lambda o: "[%s](%s)" % (re.sub(r"^www\.", "", o.group(2)), o.group(1)), sText)
    return labelAddresses([parenAddress(s.rstrip()) for s in sText.split("\n")])


def newestDocuments(sFolder, lModels, sSkipPattern=""):
    """Each model's newest document in a harvest: a list of (label, path) in the order of lModels. lModels holds
    (pattern, label) pairs, tried in order against the document's address (decoded twice, since some sites encode
    their file names twice) and then, when no address matches, against the start of its text. A label of None takes
    the pattern's first group, hyphens made spaces."""
    dManifest = readManifest(sFolder)
    dBest = {}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.lower().endswith((".docx", ".pdf")): continue
        sPath = os.path.join(sFolder, sName)
        sAddress = urllib.parse.unquote(urllib.parse.unquote(dManifest.get(sName, sName)))
        if sSkipPattern and re.search(sSkipPattern, sAddress): continue
        sLabel = ""
        for sText in (sAddress, None):
            if sText is None: sText = "\n".join(documentMarkdownLines(sPath)[:80])
            for sPattern, sModel in lModels:
                oMatch = re.search(sPattern, sText)
                if oMatch:
                    sLabel = sModel or oMatch.group(1).replace("-", " ").strip()
                    break
            if sLabel: break
        if not sLabel:
            logging.info("document %s (%s) names no model this guide keeps; left out", sName, sAddress)
            continue
        oDate = re.search(r"/(\d{4})/(\d{2})/", sAddress)
        tRank = ((int(oDate.group(1)), int(oDate.group(2))) if oDate else (0, 0),
                 tuple(int(s) for s in re.findall(r"\d+", sAddress.rsplit("/", 1)[-1].split("?")[0])),
                 sName.lower().endswith(".docx"))
        if sLabel not in dBest or tRank > dBest[sLabel][0]: dBest[sLabel] = (tRank, sPath, sAddress)
    lOrder = [sModel for sPattern, sModel in lModels if sModel]
    lLabels = sorted(dBest, key=lambda s: (lOrder.index(s) if s in lOrder else len(lOrder), s.lower()))
    for sLabel in lLabels: logging.info("%s: newest document %s", sLabel, dBest[sLabel][2])
    return [(sLabel, dBest[sLabel][1]) for sLabel in lLabels]


def documentArticles(lLines, sCategory, sProduct):
    """One document as articles under one category: its sections at the shallowest heading level used three times or
    more, each an article, deeper headings kept inside it. The cover, copyright and contents before the first section,
    and a section named contents, are left out. A document without such headings is cut about every 500 words."""
    lsLevels = [m for m in ("#", "##", "###") if sum(1 for s in lLines if s.startswith(m + " ")) >= 3]
    if not lsLevels: return pdfChapterArticles(lLines, "", sCategory, sProduct)
    # THE LEVEL THAT MAKES READABLE ARTICLES (16 December 2026): the Dot Pad X manual's top headings are its five parts,
    # so its articles held 1,259 words at the median. The shallowest level whose sections hold 1,000 words or fewer at
    # the median is used, or the deepest level found.
    sLevel = lsLevels[-1]
    for sTry in lsLevels:
        lCounts = sorted(len(" ".join(l).split()) for t, l in splitMarkdown(lLines, sTry)[1])
        if lCounts and lCounts[len(lCounts) // 2] <= 1000:
            sLevel = sTry
            break
    lArticles = []
    lLead, lSections = splitMarkdown(lLines, sLevel)
    for sTitle, lBody in lSections:
        sTitle = re.sub(r"^\d+(\.\d+)*\.?\s+", "", sTitle).strip() or sTitle
        if re.match(r"(?i)^(table of )?contents$", sTitle): continue
        if len(" ".join(lBody).split()) < 15: continue
        lBody = [re.sub(r"^#{1,6} ", "#### ", s) if re.match(r"^#{1,6} ", s) else s for s in lBody]
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readDeviceManuals(sFolder, sProduct, lModels, sSkipPattern=""):
    """A maker's newest user guide for each model. With one model, the guide's chapters are the categories and its
    sections the articles; with several, each model is a category and its document's sections the articles."""
    lDocuments = newestDocuments(sFolder, lModels, sSkipPattern)
    lArticles = []
    for sLabel, sPath in lDocuments:
        lLines = documentMarkdownLines(sPath)
        if not lLines: continue
        lFound = pdfChapterArticles(lLines, "", sLabel, sProduct) if len(lDocuments) == 1 else documentArticles(lLines, sLabel, sProduct)
        logging.info("%s: %s, %d articles", sProduct, sLabel, len(lFound))
        lArticles += lFound
    if not lDocuments: logging.warning("%s: no user guide was found in the harvest", sProduct)
    return lArticles


def readMonarch(sFolder):
    """THE MONARCH: the multiline braille and tactile graphics tablet from APH and HumanWare. HumanWare's support page
    keeps the current user guide and older editions, all Word files named EN-UG-Monarch; the newest is read."""
    return readDeviceManuals(sFolder, "Monarch", [(r"EN-UG-Monarch", "Monarch")])


def readHumanWareBraille(sFolder):
    """HUMANWARE'S BRAILLE LINE: the BrailleNote evolve and BrailleNote Touch Plus notetakers, the Brailliant BI 20X
    and 40X displays (one user guide for both) and the Mantis Q40, each from its newest English user guide, with the
    questions HumanWare answers for the evolve and the Mantis. The Monarch is a guide of its own."""
    return readDeviceManuals(sFolder, "HumanWare braille devices", [
        (r"EN-UG-BNE", "BrailleNote evolve"),
        (r"(?i)BrailleNote-Evolve-FAQ", "BrailleNote evolve questions"),
        (r"EN-UG-BNTouch", "BrailleNote Touch Plus"),
        (r"Brailliant-EN-UG", "Brailliant BI 20X and 40X"),
        (r"Mantis-Q40-EN-UG", "Mantis Q40"),
        (r"(?i)Mantis-FAQs-EN", "Mantis Q40 questions")])


def readDotPad(sFolder):
    """DOT PAD: Dot Inc.'s tactile graphics displays. The Dot Pad X manual is an integrated one, holding the guides
    for Dot Canvas, NVDA, JAWS and VoiceOver too; the Dot Pad 320 (also called Dot Pad A) has its own."""
    return readDeviceManuals(sFolder, "Dot Pad", [(r"DPA320X", "Dot Pad X"), (r"DPA320A", "Dot Pad 320")])


def readBlazie(sFolder):
    """BLAZIE TECHNOLOGIES: the BT Speak and BT Braille notetakers, each from its user's manual, a Word file on the
    site's manuals page. The site names its files by number, so the model comes from the name in the download address
    or, failing that, from the manual's own title."""
    return readDeviceManuals(sFolder, "BT Speak and BT Braille", [
        (r"(?i)BT.{0,6}Braille.{0,12}User", "BT Braille"), (r"(?i)BT.{0,6}Speak.{0,12}User", "BT Speak")])


def readOrbitBraille(sFolder):
    """ORBIT RESEARCH'S BRAILLE LINE: each braille device's newest English user guide, a Word file on its download
    page. Models are named from the file, so a new one needs no change here."""
    return readDeviceManuals(sFolder, "Orbit Research braille devices", [
        (r"(?i)Orbit-Reader-Q20-Q40", "Orbit Reader Q20 and Q40"),
        (r"(?i)Orbit-Reader-20-Plus", "Orbit Reader 20 Plus"),
        (r"(?i)Orbit-Reader-20", "Orbit Reader 20"),
        (r"(?i)Orbit-Reader-40", "Orbit Reader 40"),
        (r"(?i)Orbit-Flow-40", "Orbit Flow 40"),
        (r"(?i)Orbit-Writer", "Orbit Writer"),
        (r"(?i)Orbit-Speak", "Orbit Speak"),
        (r"(?i)Orbit-Chat", "Orbit Chat"),
        (r"(?i)Orbit-Teacher-Remote", "Orbit Teacher Remote"),
        (r"(?i)Orbit-Teacher", "Orbit Teacher"),
        (r"(?i)/((?:Orbit-)?[A-Za-z0-9-]+?)-User-?Guide", None)],
        r"(?i)(arabic|chinese|czech|danish|dutch|finnish|french|german|greek|hebrew|hindi|italian|japanese|korean|norwegian|polish|portuguese|russian|spanish|swedish|turkish)")


def readB2G(sFolder):
    """NBP B2G: National Braille Press's B2G (Braille to Go) notetaker, made with Deane Blazie's help. Its documents are
    web pages kept in BRLTTY's archive of the B2G, whose maintainer wrote its user interface: each document a category,
    its sections the articles. The archive's own listing is not an article."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        sTitle = stripTags(oTitle.group(1)).strip() if oTitle else ""
        if not sTitle or re.match(r"(?i)^index of", sTitle): continue
        sBody = findBalanced(sMarkup, r"<body[^>]*>", "body")
        if not sBody: continue
        lLines = toMarkdown(sBody, 0)
        if lLines and re.match(r"^#{1,6} ", lLines[0]) and stripTags(lLines[0].lstrip("# ")).strip().lower() == sTitle.lower(): lLines = lLines[1:]
        lFound = documentArticles(lLines, sTitle, "B2G")
        if not lFound and len(" ".join(lLines).split()) >= 30: lFound = [(sTitle, sTitle, lLines)]
        logging.info("B2G: %s, %d articles", sTitle, len(lFound))
        lArticles += lFound
    return lArticles


def readSkydive(sFolder):
    """SKYDIVE (16 December 2026): OpenAI's help article, Using Skydive on your Mac, its sections the articles under
    Using Skydive, and OpenAI's announcement, Meet Skydive, under About Skydive. Each page's body is its article or
    main element, its own title heading left out."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        bHelp = "help.openai.com" in sName
        sBody = (findBalanced(sMarkup, r"<article[^>]*>", "article") or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not sBody: continue
        lLines = toMarkdown(sBody, 0)
        while lLines and (not lLines[0].strip() or re.match(r"^# ", lLines[0])): lLines = lLines[1:]
        sCategory = "Using Skydive" if bHelp else "About Skydive"
        lFound = documentArticles(lLines, sCategory, "Skydive")
        if not lFound and len(" ".join(lLines).split()) >= 30:
            lFound = [(sCategory, "Using Skydive on Mac and Windows" if bHelp else "Meet Skydive", lLines)]
        logging.info("Skydive: %s, %d articles", sName, len(lFound))
        lArticles += lFound
    if not lArticles:
        for sName in sorted(n for n in os.listdir(sFolder) if n.endswith(".html")):
            sMarkup = readText(os.path.join(sFolder, sName))
            logging.info("Skydive sample %s: %d bytes; article %s; main %s; headings %s", sName, len(sMarkup),
                         "<article" in sMarkup, "<main" in sMarkup, re.findall(r"(?i)<h[1-3]", sMarkup)[:10])
    return lArticles


def readOneCourt(sFolder):
    """ONECOURT (16 December 2026): no help centre, so its own pages and two NBA teams' pages. Each page is a category
    named for what it is, its sections the articles (a page without three sections is one article); the team pages
    are under At NBA arenas, each titled with its team."""
    dPages = [(r"onecourt\.io_preorder-terms", "Preorder terms", "Preorder terms and conditions"),
              (r"onecourt\.io_preorder", "The at-home device", "OneCourt at home"),
              (r"onecourt\.io_experience", "Trying OneCourt live", "Where to try OneCourt"),
              (r"onecourt\.io(\.html)?$", "About OneCourt", "OneCourt"),
              (r"nba\.com_pistons", "At NBA arenas", "Detroit Pistons, Little Caesars Arena"),
              (r"nba\.com_nets", "At NBA arenas", "Brooklyn Nets, Barclays Center")]
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sCategory = sTitle = ""
        for sPattern, sThisCategory, sThisTitle in dPages:
            if re.search(sPattern, sName.replace("www.", "")):
                sCategory, sTitle = sThisCategory, sThisTitle
                break
        if not sCategory: continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = (findBalanced(sMarkup, r"<main[^>]*>", "main") or findBalanced(sMarkup, r"<article[^>]*>", "article")
                 or findBalanced(sMarkup, r"<body[^>]*>", "body"))
        if not sBody: continue
        lLines = toMarkdown(sBody, 0)
        lFound = [] if sCategory == "At NBA arenas" else documentArticles(lLines, sCategory, "OneCourt")
        if not lFound and len(" ".join(lLines).split()) >= 30:
            lFound = [(sCategory, sTitle, [re.sub(r"^#{1,6} ", "#### ", x) if re.match(r"^#{1,6} ", x) else x for x in lLines])]
        logging.info("OneCourt: %s, %d articles", sName, len(lFound))
        lArticles += lFound
    return lArticles


def readInsideSupra(sFolder):
    """INSIDESUPRA (17 December 2026): Insidevision's braille notetaker, from the newest English user guide in each of
    its two editions, the standard one and the one with Home, Insidevision's simplified suite; each edition is a
    category and each section of its guide an article."""
    return readDeviceManuals(sFolder, "insideSUPRA", [
        (r"(?i)insideSUPRA_manual_EN_HOME", "insideSUPRA with Home"), (r"(?i)insideSUPRA_manual_EN_V", "insideSUPRA")])


def readMushroomFm(sFolder):
    """MUSHROOM FM (17 December 2026): no help centre, so its own pages, each named for what it is. A page is read from
    its main heading up to the site's list of recent blog posts, which every page carries; its sections are articles
    when it has three or more, otherwise the page is one article."""
    dPages = [(r"_listen", "Listening", "Ways to listen"),
              (r"_node_30\b", "Listening", "The listener's tests"),
              (r"_node_2469\b", "Listening", "Changes to how you listen"),
              (r"_node_2884\b", "Listening", "Mushroom FM's own Alexa skill and Google action"),
              (r"_node_3006\b", "Listening", "Updating a stand-alone player"),
              (r"_escape", "Mushroom Escape", "Mushroom Escape, the old-time radio channel"),
              (r"_schedule", "About Mushroom FM", "The schedule"),
              (r"_funguys", "About Mushroom FM", "The team"),
              (r"_join", "About Mushroom FM", "Joining the team"),
              (r"_announce", "Keeping up", "The announcements email list"),
              (r"_hash", "Keeping up", "The Mastodon hashtag"),
              (r"_home", "About Mushroom FM", "Welcome to Mushroom FM")]
    lArticles = []
    # ONE COPY OF EACH PAGE (17 December 2026): the first harvest followed links to www.mushroomfm.com as well, so
    # the home and Escape pages were read twice. The bare address is kept; a www copy is read only when it is alone.
    setNames = set(os.listdir(sFolder))
    for sName in sorted(setNames):
        if not sName.endswith(".html"): continue
        if sName.startswith("www.") and sName[4:] in setNames: continue
        sCategory = sTitle = ""
        for sPattern, sThisCategory, sThisTitle in dPages:
            if re.search(sPattern, sName):
                sCategory, sTitle = sThisCategory, sThisTitle
                break
        if not sCategory: continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oStart = re.search(r"(?is)<h1[^>]*>", sMarkup)
        if not oStart: continue
        oEnd = re.search(r"(?is)<h[1-6][^>]*>\s*(<[^>]+>\s*)*Recent blog posts", sMarkup[oStart.end():])
        sBody = sMarkup[oStart.start():oStart.end() + (oEnd.start() if oEnd else len(sMarkup) - oStart.end())]
        lLines = toMarkdown(sBody, 0)
        if lLines and re.match(r"^#{1,6} ", lLines[0]): lLines = lLines[1:]   # the page's own title
        iHeadings = sum(1 for x in lLines if re.match(r"^#{1,6} ", x))
        lFound = documentArticles(lLines, sCategory, "Mushroom FM") if iHeadings >= 3 else []
        if not lFound and len(" ".join(lLines).split()) >= 30:
            lFound = [(sCategory, sTitle, [re.sub(r"^#{1,6} ", "#### ", x) if re.match(r"^#{1,6} ", x) else x for x in lLines])]
        logging.info("Mushroom FM: %s, %d articles", sName, len(lFound))
        lArticles += lFound
    return lArticles


def substackBody(sMarkup):
    """A Substack page's own text: the body markup of a post or the About page, without the site's menus, the
    subscribe forms and the comments. Falls back to the main heading up to the Subscribe or People heading."""
    oStart = re.search(r'(?is)<div[^>]*class="[^"]*\bbody markup\b[^"]*"[^>]*>', sMarkup)
    if oStart:
        iDepth, iAt = 1, oStart.end()
        for oTag in re.finditer(r"(?i)<(/?)div\b[^>]*>", sMarkup[iAt:]):
            iDepth += -1 if oTag.group(1) else 1
            if iDepth == 0: return sMarkup[oStart.start():iAt + oTag.end()]
        return sMarkup[oStart.start():]
    oStart = re.search(r"(?is)<h1[^>]*>", sMarkup)
    if not oStart: return ""
    oEnd = re.search(r"(?is)<h[1-6][^>]*>\s*(<[^>]+>\s*)*(Subscribe to |People\s*<|Discussion about this)", sMarkup[oStart.end():])
    return sMarkup[oStart.start():oStart.end() + (oEnd.start() if oEnd else len(sMarkup) - oStart.end())]


def readSubstackPages(sFolder, sProduct, lPages):
    """A Substack publication's own pages (17 December 2026, The Ink and Persuasion): no help centre, so each page,
    named for what it is, is an article, or its sections are when it has three or more. lPages holds (name pattern,
    category, title)."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sCategory = sTitle = ""
        for sPattern, sThisCategory, sThisTitle in lPages:
            if re.search(sPattern, sName):
                sCategory, sTitle = sThisCategory, sThisTitle
                break
        if not sCategory: continue
        sBody = substackBody(readText(os.path.join(sFolder, sName)))
        lLines = toMarkdown(sBody, 0)
        if lLines and re.match(r"^#{1,6} ", lLines[0]): lLines = lLines[1:]   # the page's own title
        iHeadings = sum(1 for x in lLines if re.match(r"^#{1,6} ", x))
        lFound = documentArticles(lLines, sCategory, sProduct) if iHeadings >= 3 else []
        if not lFound and len(" ".join(lLines).split()) >= 15:
            lFound = [(sCategory, sTitle, [re.sub(r"^#{1,6} ", "#### ", x) if re.match(r"^#{1,6} ", x) else x for x in lLines])]
        logging.info("%s: %s, %d articles", sProduct, sName, len(lFound))
        lArticles += lFound
    return lArticles


def splitAtHeadings(lLines, sCategory, sFirstTitle):
    """Split one page's Markdown into articles at its headings (17 December 2026, The Ink): the text before the first
    heading is an article named sFirstTitle, and each heading starts an article of its own. An article under 15 words
    is dropped."""
    lArticles, sTitle, lBody = [], sFirstTitle, []
    for sLine in lLines + ["# end"]:
        oHead = re.match(r"^#{1,6} (.+)$", sLine)
        if not oHead:
            lBody.append(sLine)
            continue
        while lBody and not lBody[0].strip(): lBody.pop(0)
        while lBody and not lBody[-1].strip(): lBody.pop()
        if len(" ".join(lBody).split()) >= 15: lArticles.append((sCategory, sTitle, lBody))
        sTitle, lBody = oHead.group(1).strip(), []
    return lArticles


def readTheInk(sFolder):
    """THE INK (17 December 2026): its About page has only two headings, too few for documentArticles, and as one
    article the guide failed the three-article gate. So the page splits at those headings: the welcome, what
    subscribers get, and the writer."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html") or "_about" not in sName: continue
        lLines = toMarkdown(substackBody(readText(os.path.join(sFolder, sName))), 0)
        if lLines and re.match(r"^#{1,6} ", lLines[0]): lLines = lLines[1:]   # the page's own title
        lFound = splitAtHeadings(lLines, "About The Ink", "Welcome to The Ink")
        logging.info("The Ink: %s, %d articles", sName, len(lFound))
        lArticles += lFound
    return lArticles


def readPersuasion(sFolder):
    return readSubstackPages(sFolder, "Persuasion", [
        (r"_about\.html$", "About Persuasion", "About Persuasion"),
        (r"the-purpose-of-persuasion", "What Persuasion Stands For", "The founding manifesto"),
        (r"about-persuasion-redefining-liberalism", "What Persuasion Stands For", "Our convictions"),
        (r"our-events", "Events and Support", "Events and media"),
        (r"37285ed0", "Events and Support", "Live events and book clubs"),
        (r"_donate", "Events and Support", "Donating")])


def bingeShelves(sMarkup):
    """The shelves of an Apple Podcasts channel page, from the JSON Apple serves inside it, or [] when it is absent."""
    oData = re.search(r'(?s)<script[^>]*id="serialized-server-data"[^>]*>(.*?)</script>', sMarkup)
    if not oData: return []
    try:
        dPage = json.loads(oData.group(1))
        return dPage["data"][0]["data"]["shelves"]
    except Exception as e:
        logging.warning("The Binge: the page's JSON could not be read (%s)", e)
        return []


def readTheBinge(sFolder):
    """THE BINGE (17 December 2026, rewritten the same day): its Apple Podcasts channel page. The page's text pairs
    each show's description with only its genre, never its name, so the guide reads the JSON Apple serves inside the
    page instead: the channel's description and price make the About articles, and each show on The Binge+ shelf,
    with its name, genre and description, is an article of its own. As one article the guide failed the three-article
    gate. When the JSON is missing, the page's main region is read as one article, as before."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html") or "the-binge" not in sName: continue
        sMarkup = readText(os.path.join(sFolder, sName))
        lShelves = bingeShelves(sMarkup)
        if lShelves:
            dUrls = {}
            for dShelf in lShelves:
                for dItem in dShelf.get("items") or []:
                    dOffer = ((dItem.get("contextAction") or {}).get("podcastOffer") or {}) if isinstance(dItem.get("contextAction"), dict) else {}
                    if dOffer.get("storeUrl"): dUrls[str(dOffer.get("adamId") or dItem.get("id"))] = dOffer["storeUrl"]
            dHeader = next((d for x in lShelves if x.get("contentType") == "channelHeader" for d in x.get("items") or []), {})
            dUpsell = next((d for x in lShelves if x.get("contentType") == "upsellBanner" for d in x.get("items") or []), {})
            dFaq = next((d for x in lShelves if x.get("contentType") == "subscriptionLink" for d in x.get("items") or []), {})
            lAbout = []
            if dHeader.get("tagline"): lAbout += ["*%s*" % dHeader["tagline"].strip(), ""]
            for sPara in re.split(r"\n\s*\n", (dHeader.get("description") or "").strip()):
                if sPara.strip(): lAbout += [" ".join(sPara.split()), ""]
            if dHeader.get("subtitle"): lAbout += ["The channel holds %s." % dHeader["subtitle"].strip().lower(), ""]
            if len(" ".join(lAbout).split()) >= 15: lArticles.append(("About The Binge", "What The Binge is", lAbout))
            lSub = []
            dPageData = ((dUpsell.get("action") or {}).get("pageData") or {}) if isinstance(dUpsell.get("action"), dict) else {}
            if dPageData.get("subtitle"): lSub += [" ".join(str(dPageData["subtitle"]).split()), ""]
            sPrice = dHeader.get("offerDescription") or dUpsell.get("subtitle") or ""
            if sPrice: lSub += ["The Binge+ costs %s through Apple Podcasts." % sPrice.strip(), ""]
            if dUpsell.get("shortTitle"): lSub += [dUpsell["shortTitle"].strip(), ""]
            sFaq = ((dFaq.get("segue") or {}).get("url") or "") if isinstance(dFaq.get("segue"), dict) else ""
            if sFaq: lSub += ["Apple answers questions about subscriptions in its [subscription FAQs](%s)." % sFaq, ""]
            if len(" ".join(lSub).split()) >= 15: lArticles.append(("About The Binge", "Subscribing to The Binge+", lSub))
            iShows = 0
            for dShelf in lShelves:
                if dShelf.get("contentType") != "showHero": continue
                for dShow in dShelf.get("items") or []:
                    sTitle = (dShow.get("title") or "").strip()
                    sDescription = " ".join((dShow.get("description") or "").split())
                    if not sTitle or len(sDescription.split()) < 15: continue
                    lBody = [sDescription, ""]
                    lFacts = []
                    if dShow.get("genreName"): lFacts.append("Genre: %s" % dShow["genreName"])
                    sUrl = dUrls.get(str(dShow.get("adamId") or dShow.get("id")))
                    if sUrl: lFacts.append("Listen: [%s on Apple Podcasts](%s)" % (sTitle, sUrl))
                    lBody += ["- %s" % x for x in lFacts]
                    lArticles.append(("Shows on The Binge+", sTitle, lBody))
                    iShows += 1
            logging.info("The Binge: %s, read from the page's JSON: %d articles, %d of them shows", sName, len(lArticles), iShows)
            continue
        oMain = re.search(r"(?is)<main\b[^>]*>(.*)</main>", sMarkup)
        sBody = oMain.group(1) if oMain else (re.search(r"(?is)<body\b[^>]*>(.*)</body>", sMarkup) or re.search(r"(?s)(.*)", sMarkup)).group(1)
        sBody = re.sub(r"(?is)<(script|style|svg|noscript)\b.*?</\1>", "", sBody)
        lLines = toMarkdown(sBody, 0)
        lLines = [re.sub(r"^#{1,6} ", "#### ", x) if re.match(r"^#{1,6} ", x) else x for x in lLines]
        if len(" ".join(lLines).split()) >= 15: lArticles.append(("About The Binge", "The Binge and its shows", lLines))
        logging.info("The Binge: %s, no JSON, %d words as one article", sName, len(" ".join(lLines).split()))
    return lArticles


def readAngi(sFolder):
    """Angi answers its questions on one page, and publishes that page twice: once
    as prose and once as schema.org FAQPage data. The data is the better source,
    since it pairs each question with its own answer and needs no guessing about
    where one ends. Its section headings supply the categories.

    Angi's article library — how much a plumber costs, and eleven thousand more —
    is NOT help; the fence should have refused it and now does."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_articles_" in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        for oBlock in re.finditer(r'(?is)<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', sMarkup):
            try:
                dPayload = json.loads(oBlock.group(1))
            except Exception:
                continue
            if not isinstance(dPayload, dict) or dPayload.get("@type") != "FAQPage": continue
            for dQuestion in dPayload.get("mainEntity", []):
                sTitle = stripTags(str(dQuestion.get("name", "")))
                dAnswer = dQuestion.get("acceptedAnswer") or {}
                lBody = toMarkdown(str(dAnswer.get("text", "")), 0)
                if not sTitle or len(" ".join(lBody).split()) < 12: continue
                lArticles.append(("Questions Angi answers", sTitle, lBody))
    return lArticles


def readCraigslist(sFolder):
    """Craigslist's help pages: the body is the simple page section, the title is
    its first heading, and the category comes from the address — /help/posting/,
    /help/billing/, /help/accounts/ and so on, which is how Craigslist itself
    groups them."""
    dNames = {"posting": "Posting", "billing": "Paying for a posting", "accounts": "Accounts",
              "searching": "Searching", "flags": "Flags and community moderation",
              "images": "Images", "email": "Email and replies", "legal": "Legal and policy",
              "scams": "Scams and safety", "safety": "Scams and safety", "prohibited": "What may not be posted"}
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h[12][^>]*>(.*?)</h[12]>", sMarkup)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        if not sTitle:
            oPageTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
            sTitle = stripTags(oPageTitle.group(1)).split("|")[-1].strip() if oPageTitle else ""
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r'<section[^>]*class="[^"]*simple-page-content', "section")
                 or findBalanced(sMarkup, r"<body[^>]*>", "body"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 20: continue
        sCategory = "General help"
        for sKey, sLabel in dNames.items():
            if re.search(r"_(about_)?(help_)?" + sKey, sName, re.I):
                sCategory = sLabel
                break
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readBitwarden(sFolder):
    """Bitwarden's help centre. The article is the article element and its title
    the h1 inside it.

    Two things are skipped. The site serves a MARKDOWN SOURCE of every page at
    the same address with .md added — 334 of them in this harvest, each a twin of
    a page already read. And the administrator's material that slipped past the
    fence is set aside here as well: single sign-on connectors, server
    deployment, the command-line tool and the like. Bitwarden documents the
    person keeping passwords and the person running a company's server in one
    place, and only the first belongs in this collection."""
    oAdministrator = re.compile(r"(?i)(saml|scim|sso|ldap|directory-connector|self-host|deploy|kubernetes"
                                r"|_cli|-cli|unified|smtp|reverse-proxy|certificate|licensing-on-premise"
                                r"|business-unit|provider-portal|secrets-manager-(cli|api)|public-api|api\.)")
    lArticles = []
    iSource = iAdmin = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        if ".md." in sName:
            iSource += 1
            continue
        if oAdministrator.search(sName):
            iAdmin += 1
            continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = findBalanced(sMarkup, r"<article[^>]*>", "article") or findBalanced(sMarkup, r"<main[^>]*>", "main")
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not sBody or not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        sCategory = "Using Bitwarden"
        for sWords, sLabel in [
                (r"(?i)(password-manager|vault|item|folder|favorit|attachment|card|identity)", "Your vault and its items"),
                (r"(?i)(generator|passphrase|username)", "Generating passwords and usernames"),
                (r"(?i)(two-step|2fa|authenticator|passkey|fido|yubikey|duo)", "Two-step login and passkeys"),
                (r"(?i)(browser|extension|chrome|firefox|safari|edge)", "The browser extension"),
                (r"(?i)(mobile|android|ios|watch)", "The mobile apps"),
                (r"(?i)(desktop|windows|macos|linux-desktop)", "The desktop app"),
                (r"(?i)(import|export|migrat|condition)", "Moving your data in and out"),
                (r"(?i)(share|send|collection|organization|member|family)", "Sharing and organisations"),
                (r"(?i)(account|email|master-password|delete|recovery|billing|subscription|premium)", "Your account and subscription"),
                (r"(?i)(secrets-manager|machine-account|project)", "Secrets Manager"),
                (r"(?i)(passwordless|log-in-with-device|device-approval)", "Logging in without a password")]:
            if re.search(sWords, sName):
                sCategory = sLabel
                break
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("Bitwarden: %d markdown twins and %d administrator pages left out", iSource, iAdmin)
    return lArticles


def readUdio(sFolder):
    """Udio's help site is Intercom underneath, and it publishes its own trail as
    schema.org BreadcrumbList data in the page head. That data is the better
    source for the category than the drawn trail, because it names the collection
    plainly and needs no guessing about which link is which."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_articles_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        sCategory = sMiscellaneous
        for oBlock in re.finditer(r'(?is)<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', sMarkup):
            try:
                dPayload = json.loads(oBlock.group(1))
            except Exception:
                continue
            if not isinstance(dPayload, dict) or dPayload.get("@type") != "BreadcrumbList": continue
            lNames = [str(dItem.get("name", "")) for dItem in dPayload.get("itemListElement", [])]
            lNames = [sName2 for sName2 in lNames
                      if sName2 and sName2.lower() not in ("all collections",) and sName2 != sTitle]
            if lNames: sCategory = lNames[-1]
        # THE ARTICLE'S OWN BODY FIRST (17 November 2026). Kickstarter's Intercom pages hold the text in an article_body
        # region; the wider article section also holds the title, the date and the related articles, so each Kickstarter
        # article began with its own title again as a heading and a date line.
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*\barticle_body\b', "div")
                 or findBalanced(sMarkup, r'<section[^>]*class="[^"]*section__article', "section")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not sBody: continue
        sBody = re.sub(r'(?is)<section[^>]*class="[^"]*related_articles.*$', "", sBody)
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 25: continue
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles

# CLAUDE, ONE HARVEST AND SIX GUIDES (19 November 2026). Anthropic's help centre is Intercom, as Kickstarter's is, but
# its collections nest: Claude Mobile apps holds Claude for iOS and Claude for Android, Claude Desktop holds Desktop
# extensions. So the whole trail is read, not only its last name, and each guide takes the articles whose first
# collection is its own. The trail comes from the page's schema.org BreadcrumbList, keeping only the steps that are
# collections, and from the drawn trail above the heading when that data is missing. The harvest is read once per build
# and kept, since six guides read it.
g_dClaudeCache = {}
sClaudeAdmin = (r"(?i)\b(admins?|administrators?|owners?|scim|sso|single sign-on|provision(ing|ed)?|domain (capture|verification)"
                r"|audit logs?|mdm|group polic(y|ies)|deploy(ing|ment)?|compliance api|retention controls|allowlist(ing)?"
                r"|enterprise configuration|centralized management|for your (organization|school or district)|organization's)\b")
# THE OWNERS' SUBCOLLECTIONS (19 November 2026): the first build kept 33 articles under Team and Enterprise plans: Admin
# management, and more under Analytics and usage, Billing, and Security and compliance -- all written for the people who
# run an organization's plan. Those four are left out by their trail; Capabilities, Get started and Plan overviews stay.
sClaudeOwners = r"(?i)team and enterprise plans / (admin management|analytics and usage|billing|security and compliance)"
sClaudeLeftOut = r"(?i)(api and console|amazon bedrock|bedrock|identity management|privacy and legal)"


def readClaudeTrails(sFolder):
    """Every Claude article in the harvest as (lTrail, sTitle, lBody). A trail is the list of collection names, outermost
    first; an article in no collection has an empty one."""
    if sFolder in g_dClaudeCache: return g_dClaudeCache[sFolder]
    lArticles = []
    # ONE ARTICLE, ONE ID (19 November 2026): Anthropic renames an article's address and keeps its number, and the old
    # addresses answer with the same page, so the first gathering saved Get started with Cowork three times, as
    # 13345190-get-started-with-cowork, -getting-started-with-cowork and -get-started-with-claude-cowork. 634 files held
    # 433 articles. The number decides: the first file of each is read and the others are logged.
    setIds = set()
    for sName in sorted(os.listdir(sFolder)):
        if "_articles_" not in sName or not sName.endswith(".html"): continue
        oId = re.search(r"_articles_(\d+)", sName)
        if oId and oId.group(1) in setIds:
            logging.info("Claude harvest: %s is another address of article %s, so it is not read again", sName, oId.group(1))
            continue
        if oId: setIds.add(oId.group(1))
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        lTrail = []
        for oBlock in re.finditer(r'(?is)<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', sMarkup):
            try:
                vPayload = json.loads(oBlock.group(1))
            except Exception:
                continue
            for dPayload in (vPayload if isinstance(vPayload, list) else [vPayload]):
                if not isinstance(dPayload, dict) or dPayload.get("@type") != "BreadcrumbList": continue
                for dItem in dPayload.get("itemListElement", []):
                    if not isinstance(dItem, dict): continue
                    vItem = dItem.get("item", "")
                    sUrl = vItem.get("@id", "") if isinstance(vItem, dict) else str(vItem)
                    sStep = stripTags(str(dItem.get("name", "") or (vItem.get("name", "") if isinstance(vItem, dict) else "")))
                    if not sStep or sStep == sTitle or sStep.lower() == "all collections": continue
                    if sUrl and "/collections/" not in sUrl: continue
                    if not sUrl and re.search(r"(?i)help cent(er|re)", sStep): continue
                    lTrail.append(sStep)
            if lTrail: break
        if not lTrail:
            sBefore = sMarkup[:oTitle.start()]
            for oLink in re.finditer(r'(?is)<a[^>]*href="[^"]*/collections/[^"]*"[^>]*>(.*?)</a>', sBefore[-6000:]):
                sStep = stripTags(oLink.group(1))
                if sStep and sStep.lower() != "all collections" and sStep not in lTrail: lTrail.append(sStep)
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*\barticle_body\b', "div")
                 or findBalanced(sMarkup, r'<section[^>]*class="[^"]*section__article', "section")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not sBody: continue
        sBody = re.sub(r'(?is)<section[^>]*class="[^"]*related_articles.*$', "", sBody)
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 25: continue
        lArticles.append((lTrail, sTitle, lBody))
    logging.info("Claude harvest: %d articles read from %s", len(lArticles), sFolder)
    g_dClaudeCache[sFolder] = lArticles
    return lArticles


def claudeSurface(lTrail, sTitle):
    """Which Claude guide an article belongs in: web, desktop, ios, cowork, code, duet, or "" for none."""
    sTrail = " / ".join(lTrail)
    sFirst = lTrail[0].lower() if lTrail else ""
    if re.search(sClaudeLeftOut, sTrail): return ""
    # Android and the Mac are outside this collection's surfaces. An article that names one of them in its title or
    # trail, and not Windows, the iPhone or the iPad as well, is left out.
    if re.search(r"(?i)\bandroid\b", sTrail + " " + sTitle) and not re.search(r"(?i)\b(ios|iphone|ipad)\b", sTitle): return ""
    if re.search(r"(?i)\b(mac|macos|macbook)\b", sTrail + " " + sTitle) and not re.search(r"(?i)\bwindows\b", sTitle): return ""
    if re.search(r"(?i)\bduet\b", sTrail + " " + sTitle): return "duet"
    if re.search(r"(?i)^claude cowork", sFirst): return "cowork"
    if re.search(r"(?i)^claude code", sFirst): return "code"
    if re.search(r"(?i)^claude desktop", sFirst): return "desktop"
    if re.search(r"(?i)mobile", sFirst): return "ios"
    return "web"


def readClaudeFor(sFolder, sSurface):
    """The articles of one Claude guide, each placed under its trail below the guide's own collection."""
    lArticles = []
    for lTrail, sTitle, lBody in readClaudeTrails(sFolder):
        if claudeSurface(lTrail, sTitle) != sSurface: continue
        # Pages written for an organization's administrators are left out of every Claude guide, as the preambles say.
        if re.search(sClaudeAdmin, sTitle) or re.search(sClaudeOwners, " / ".join(lTrail)):
            logging.info("Claude %s: left out as administrator material: %s", sSurface, sTitle)
            continue
        if sSurface == "web":
            lSteps = lTrail[1:] if lTrail and lTrail[0].lower() == "claude" and len(lTrail) > 1 else lTrail
        else:
            lSteps = lTrail[1:] if len(lTrail) > 1 else lTrail
        sCategory = ": ".join(lSteps) if lSteps else sMiscellaneous
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("Claude %s: %d articles", sSurface, len(lArticles))
    return lArticles


def readClaudeWeb(sFolder): return readClaudeFor(sFolder, "web")
def readClaudeDesktop(sFolder): return readClaudeFor(sFolder, "desktop")
def readClaudeIos(sFolder): return readClaudeFor(sFolder, "ios")
def readClaudeCowork(sFolder): return readClaudeFor(sFolder, "cowork")
def readClaudeCode(sFolder): return readClaudeFor(sFolder, "code")
def readClaudeDuet(sFolder): return readClaudeFor(sFolder, "duet")

def readTwitch(sFolder):
    """TWITCH (19 November 2026). help.twitch.tv is a Salesforce help centre, drawn by Edge. Each article's own
    component holds the title as h1.articleTitle and the text in an article-body region, with an "On this page" list of
    its own headings in a category_list block, which is left out since the headings follow. The category is the
    Breadcrumbs navigation above it, a topic and sometimes a subtopic (Getting Started: Beginner Broadcasting)."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_s_article_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = findBalanced(sMarkup, r'<div[^>]*class="article-body"', "div")
        if not sBody: continue
        oTitle = re.search(r'(?is)<h1[^>]*class="articleTitle"[^>]*>(.*?)</h1>', sBody) or re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        if not sTitle: continue
        sBody = re.sub(r'(?is)<h1[^>]*class="articleTitle".*?</h1>', "", sBody, count=1)
        sList = findBalanced(sBody, r'<div[^>]*class="category_list"', "div")
        if sList: sBody = sBody.replace(sList, "", 1)
        sCategory = sMiscellaneous
        oTrail = re.search(r'(?is)<nav[^>]*aria-label="Breadcrumbs".*?</nav>', sMarkup)
        if oTrail:
            lsSteps = [html.unescape(s).strip() for s in re.findall(r'<a[^>]*title="([^"]*)"', oTrail.group(0))]
            lsSteps = [s for s in lsSteps if s and s.lower() != "home"]
            if lsSteps: sCategory = ": ".join(lsSteps)
        lBody = toMarkdown(sBody, 0, "https://help.twitch.tv/s/article/" + sName.split("_s_article_", 1)[1][:-5])
        if len(" ".join(lBody).split()) < 25: continue
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("Twitch: %d articles read", len(lArticles))
    return lArticles


# QGIS (28 November 2026). The categories are the manuals' own chapters and modules, in the publisher's own words,
# each prefixed with its manual, so the User Guide, the Training Manual and A Gentle Introduction to GIS stay apart.
dQgisChapters = {
    "user_manual": ("User Guide", {
        "introduction/getting_started": "Getting Started", "introduction/project_files": "Working with Project Files",
        "introduction/qgis_gui": "QGIS GUI", "introduction/browser": "The Browser panel",
        "introduction/qgis_configuration": "QGIS Configuration", "introduction/general_tools": "General Tools",
        "introduction": "Getting Started", "working_with_projections": "Working with Projections",
        "map_views": "Visualizing Maps", "expressions": "Level up with Expressions", "style_library": "The Style Library",
        "managing_data_source": "Managing Data Source", "working_with_vector": "Working with Vector Data",
        "working_with_raster": "Working with Raster Data", "working_with_mesh": "Working with Mesh Data",
        "working_with_vector_tiles": "Working with Vector Tiles", "working_with_point_clouds": "Working with Point Clouds",
        "working_with_3d_tiles": "Working with 3D Tiles", "print_layout": "Laying out the maps",
        "working_with_ogc": "Working with OGC / ISO protocols", "working_with_gps": "Working with GPS Data",
        "auth_system": "Authentication System", "grass_integration": "GRASS GIS Integration",
        "processing": "QGIS processing framework", "processing_algs": "Processing providers and algorithms",
        "plugins": "Plugins", "appendices": "Appendices", "literature_web": "Literature and Web References"}),
    "training_manual": ("Training Manual", {
        "foreword": "Course Introduction", "basic_map": "Creating and Exploring a Basic Map",
        "vector_classification": "Classifying Vector Data", "map_composer": "Laying out the Maps",
        "create_vector_data": "Creating Vector Data", "vector_analysis": "Vector Analysis", "rasters": "Rasters",
        "complete_analysis": "Completing the Analysis", "qgis_plugins": "Plugins", "online_resources": "Online Resources",
        "grass": "GRASS", "assessment": "Assessment", "forestry": "Forestry Application",
        "database_concepts": "Database Concepts with PostgreSQL",
        "spatial_databases": "Spatial Database Concepts with PostGIS / PostgreSQL",
        "databases": "Using Spatial Databases in QGIS", "processing": "The QGIS processing guide",
        "appendix": "Preparing Exercise Data"}),
}


def qgisCategory(sUrl):
    """The category of one QGIS page, from its address: the manual, then its chapter or module. A chapter not in the
    table keeps its folder's name, and the log says so, so a chapter QGIS adds later is seen rather than misfiled."""
    oMatch = re.search(r"/docs/(user_manual|training_manual|gentle_gis_introduction)/(.*)$", sUrl)
    if not oMatch: return ""
    if oMatch.group(1) == "gentle_gis_introduction": return "A Gentle Introduction to GIS"
    sManual, dChapters = dQgisChapters[oMatch.group(1)]
    lParts = oMatch.group(2).split("/")
    # A manual's own front page is its list of chapters; readQgis sets it aside as an index page (version 2).
    if len(lParts) == 1: return sManual + ": Contents"
    sKey = "/".join(lParts[:2]).rsplit(".", 1)[0]
    sChapter = dChapters.get(sKey) or dChapters.get(lParts[0])
    if not sChapter:
        sChapter = lParts[0].replace("_", " ").capitalize()
        logging.info("QGIS: chapter folder %s is not in the table; filed under %s", lParts[0], sChapter)
    return sManual + ": " + sChapter


def readQgis(sFolder):
    """QGIS's three manuals, published with Sphinx's Read the Docs theme. The body is the region marked articleBody and
    the title is its h1, with the chapter number ("23.8.") and the anchor mark taken off so titles sort by their words.
    A chapter's index page is only a list of its sections, so that list is removed first and a page with nothing else
    left is set aside and counted. The heading marks and the page's own local contents list go too: they link only
    within a page the guide does not keep whole."""
    dManifest = readManifest(sFolder)
    lArticles = []
    iIndexes = iRefused = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sUrl = dManifest.get(sName, "")
        # LEGAL TEXT IS NOT HELP (version 2, 28 November 2026): A Gentle Introduction to GIS ends with the whole GNU
        # Free Documentation License, 3,685 words, which the first build kept as an article.
        if re.search(r"(_sources|genindex|search\.html|qgis_server|appendix_contribute|gnu_free_documentation_license)", sUrl or sName):
            iRefused += 1
            continue
        sCategory = qgisCategory(sUrl)
        if not sCategory:
            iRefused += 1
            logging.info("QGIS: %s is outside the three manuals; left out", sUrl or sName)
            continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = (findBalanced(sMarkup, r'<div[^>]*itemprop="articleBody"', "div")
                 or findBalanced(sMarkup, r'<div[^>]*role="main"', "div")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sBody or "")
        if not sBody or not oTitle:
            iRefused += 1
            logging.info("QGIS: %s has no article region or no title; left out", sName)
            continue
        sTitle = re.sub(r"(?is)<a[^>]*class=[\"']headerlink[\"'][^>]*>.*?</a>", "", oTitle.group(1))
        sTitle = re.sub(r"^\d+(\.\d+)*\.?\s+", "", stripTags(sTitle).rstrip("#\u00b6").strip()).strip()
        if not sTitle: continue
        # The h1 goes from the body: the guide's own heading carries the title, and the publisher's numbered copy
        # ("23.8. Using processing from the command line") would sit under it as a second heading saying the same.
        sBody = sBody.replace(oTitle.group(0), "", 1)
        sBody = re.sub(r"(?is)<a[^>]*class=[\"']headerlink[\"'][^>]*>.*?</a>", "", sBody)
        for sPattern, sTag in ((r'<div[^>]*class="[^"]*toctree-wrapper', "div"), (r'<nav[^>]*class="[^"]*contents', "nav"),
                               (r'<div[^>]*class="[^"]*contents[^"]*topic', "div"), (r'<div[^>]*class="[^"]*rst-footer-buttons', "div")):
            while True:
                sBlock = findBalanced(sBody, sPattern, sTag)
                if not sBlock: break
                sBody = sBody.replace(sBlock, "", 1)
        lBody = toMarkdown(sBody, 0, sUrl)
        if len(" ".join(lBody).split()) - len(sTitle.split()) < 30:
            iIndexes += 1
            continue
        lArticles.append((sCategory, sTitle, lBody))
    # ONE-PAGE CHAPTERS STAY WITH THEIR MANUAL (version 2, 28 November 2026). QGIS writes many chapters as one long
    # page (Getting Started, Working with Mesh Data, Working with Projections and eleven more in the User Guide), and a
    # category needs two articles, so the first build folded sixteen of them into Miscellaneous beside each other
    # manual's strays. They now go under "<manual>: Other chapters", each still titled with its chapter's own name.
    dCounts = {}
    for sCategory, sTitle, lBody in lArticles: dCounts[sCategory] = dCounts.get(sCategory, 0) + 1
    lOut = []
    for sCategory, sTitle, lBody in lArticles:
        if dCounts[sCategory] == 1 and ": " in sCategory: sCategory = sCategory.split(": ", 1)[0] + ": Other chapters"
        lOut.append((sCategory, sTitle, lBody))
    logging.info("QGIS: %d articles read; %d chapter index pages holding only a list of sections set aside; %d pages "
                 "outside the manuals or legal text left out; %d one-page chapters filed under Other chapters",
                 len(lOut), iIndexes, iRefused, sum(1 for t in lOut if t[0].endswith(": Other chapters")))
    return lOut


# RESEARCH REPOSITORIES (29 November 2026): Zenodo, OpenAIRE, OSF and Figshare, gathered by the blocks of that day.

def readZammadArticle(sMarkup):
    """One article of a Zammad knowledge base, the help desk Zenodo's FAQ and OpenAIRE's helpdesk both use. An article
    page is a main region marked main--article holding the h1 and a div marked article-content; its breadcrumbs name
    the knowledge base, then each category down to the article. Returns (categories, title, body markup), or
    ([], "", "") for a page that is not an article, such as a category's list of articles."""
    sMain = findBalanced(sMarkup, r'<main[^>]*class="[^"]*main--article', "main")
    if not sMain: return [], "", ""
    oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMain)
    sBody = findBalanced(sMain, r'<div[^>]*class="[^"]*article-content', "div")
    if not oTitle or not sBody: return [], "", ""
    sTrail = findBalanced(sMarkup, r'<nav[^>]*class="[^"]*breadcrumbs', "nav")
    lCrumbs = [stripTags(s).strip() for s in re.findall(r"(?is)<span[^>]*>(.*?)</span>", sTrail)]
    lCrumbs = [s for s in lCrumbs if s]
    return lCrumbs[1:-1], stripTags(oTitle.group(1)).strip(), sBody


def readZenodo(sFolder):
    """Zenodo's help in two places. help.zenodo.org has Docs and Guides, each page a div marked docs-blocks with its h1
    and a breadcrumb trail; the trail's middle names the section (Deposit, Communities, EU Open Research Repository).
    The FAQ's answers live in a Zammad knowledge base at support.zenodo.org, filed under its own categories, which are
    prefixed FAQ so they stay apart from the Docs sections on the same subjects. Section front pages and category
    pages only list their articles, and are set aside."""
    dManifest = readManifest(sFolder)
    lArticles = []
    iLists = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sUrl = dManifest.get(sName, "")
        sMarkup = readText(os.path.join(sFolder, sName))
        if "support.zenodo.org" in (sUrl or sName):
            lCategories, sTitle, sBody = readZammadArticle(sMarkup)
            if not sTitle:
                iLists += 1
                continue
            sCategory = "FAQ: " + (": ".join(lCategories) if lCategories else "General")
        else:
            sBody = findBalanced(sMarkup, r'<div[^>]*class="[^"]*docs-blocks', "div")
            oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sBody or "")
            if not sBody or not oTitle:
                iLists += 1
                continue
            sTitle = stripTags(oTitle.group(1)).strip()
            sBody = sBody.replace(oTitle.group(0), "", 1)
            sTrail = findBalanced(sMarkup, r'<ol[^>]*class="[^"]*breadcrumb', "ol")
            lCrumbs = [stripTags(s).strip() for s in re.findall(r"(?is)<li[^>]*>(.*?)</li>", sTrail)]
            lCrumbs = [s for s in lCrumbs if s]
            sSection = lCrumbs[1] if len(lCrumbs) > 2 else ""
            # A guide's trail names only Docs, so its section is the heading of its own sidebar panel, the guide's
            # name (EU Open Research Repository, NIH).
            oPanel = re.search(r'(?is)<div[^>]*class="panel-heading"[^>]*>(.*?)</div>', sMarkup)
            if "/guides/" in sUrl and oPanel: sSection = stripTags(oPanel.group(1)).strip()
            if not sSection:
                iLists += 1
                continue
            sCategory = ("Guides: " if "/guides/" in sUrl else "") + sSection
        lBody = toMarkdown(sBody, 0, sUrl)
        if len(" ".join(lBody).split()) < 8:
            iLists += 1
            continue
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("Zenodo: %d articles read; %d list pages set aside", len(lArticles), iLists)
    return lArticles


# OpenAIRE's own guides on www.openaire.eu, by the Guides page's own headings (29 November 2026). A guide not listed
# here goes under Guides, and the log names it, so a guide OpenAIRE adds later is seen rather than misfiled.
dOpenAireGuides = {
    "Guides for OpenAIRE services": ["amnesia-guide", "argos-guide", "claim-publication", "content-enrichment-guide",
                                     "episciences-guide", "guides-usage-counts", "openapc-guide", "opencitations-guide",
                                     "openaire-explore-integration-with-the-orcid-search-and-link-wizard",
                                     "reporting-to-the-ec", "research-community-gateway-guide", "scholexplorer-guide",
                                     "validator-registration-guide", "zenodo-guide"],
    "Guides for content providers": ["making-your-repository-open", "register-ojs-journal"],
    "Guides for researchers: Horizon Europe": ["how-to-comply-with-horizon-europe-mandate-for-publications",
                                               "how-to-comply-with-horizon-europe-mandate-for-rdm",
                                               "open-science-in-horizon-europe-proposal", "rdm-in-horizon-europe-proposals"],
    "Guides for researchers: Data rights and responsibilities": ["can-i-reuse-someone-else-research-data", "data-reuse-use-cases",
                                                                 "how-do-i-know-if-my-research-data-is-protected",
                                                                 "how-do-i-license-my-research-data",
                                                                 "what-changes-when-my-research-involves-sensitive-data"],
}


def readOpenAire(sFolder):
    """OpenAIRE's help in two places. Its helpdesk is a Zammad knowledge base, one category per service (Argos,
    OpenAIRE Provide, OpenAPC and the rest), and those categories are this guide's. Its guides are pages of
    www.openaire.eu, each a main region marked tm-main and titled by its title element; they are filed by the Guides
    page's own headings. The Guides page, the FAQ page and the helpdesk's category pages only list what is elsewhere,
    and are set aside."""
    dManifest = readManifest(sFolder)
    dGuideCategory = {}
    for sCategory, lsSlugs in dOpenAireGuides.items():
        for sSlug in lsSlugs: dGuideCategory[sSlug] = sCategory
    lArticles = []
    iLegal = iLists = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sUrl = dManifest.get(sName, "")
        sMarkup = readText(os.path.join(sFolder, sName))
        if "helpdesk.openaire.eu" in (sUrl or sName):
            lCategories, sTitle, sBody = readZammadArticle(sMarkup)
            if not sTitle:
                iLists += 1
                continue
            sCategory = ": ".join(lCategories) if lCategories else sMiscellaneous
            # LEGAL TEXT IS NOT HELP: the helpdesk files its terms, licences and privacy answers in categories of their
            # own, and this collection leaves legal language out.
            if re.search(r"(Legal and Privacy|Licensing|policy terms|Data Governance)$", sCategory):
                iLegal += 1
                continue
        else:
            sSlug = urllib.parse.urlsplit(sUrl).path.strip("/") if sUrl else ""
            if sSlug in ("guides", "faq") or not sSlug:
                iLists += 1
                continue
            sBody = findBalanced(sMarkup, r'<main[^>]*id="tm-main"', "main")
            oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
            if not sBody or not oTitle:
                iLists += 1
                continue
            sTitle = re.sub(r"\s*[-|]\s*OpenAIRE\s*$", "", stripTags(oTitle.group(1))).strip()
            # The page repeats its title as its first heading, which the guide's own heading already carries.
            for oHeading in re.finditer(r"(?is)<h([1-4])[^>]*>(.*?)</h\1>", sBody):
                if re.sub(r"\s+", " ", stripTags(oHeading.group(2))).strip() == sTitle:
                    sBody = sBody.replace(oHeading.group(0), "", 1)
                    break
            # The way back to the Guides page is the site's furniture, not the guide's.
            sBody = re.sub(r"(?is)<li[^>]*>\s*<a[^>]*>(\s|<span[^>]*>\s*</span>)*BACK TO GUIDES\s*</a>\s*</li>", "", sBody)
            sCategory = dGuideCategory.get(sSlug, "")
            if not sCategory:
                sCategory = "Guides for researchers: Research data management"
                if sSlug not in ("what-really-counts-as-research-data",): logging.info("OpenAIRE: guide %s filed under %s", sSlug, sCategory)
        lBody = toMarkdown(sBody, 0, sUrl)
        if len(" ".join(lBody).split()) < 8:
            iLists += 1
            continue
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("OpenAIRE: %d articles read; %d list pages set aside; %d legal answers left out", len(lArticles), iLists, iLegal)
    return lArticles


def readOsf(sFolder):
    """The Open Science Framework's help, Help Scout Docs at help.osf.io. Each article is an article element marked
    fullArticle with its h1; the collection it belongs to is the active item of the page's top menu, and that is its
    category. Each collection's own page is a long article too (Help Scout serves a collection's home page that way),
    so it is kept under its own collection. Left out: the Translated Help Guides collection, whose articles are the
    same guides in other languages; Member Resources, written for the institutions that are members of the Center for
    Open Science; and articles about the programming interface, written for programmers."""
    dManifest = readManifest(sFolder)
    lArticles = []
    dLeftOut = {}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sUrl = dManifest.get(sName, "")
        if not re.search(r"/(article|collection)/", sUrl or sName.replace("_", "/")): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = findBalanced(sMarkup, r'<article[^>]*id="fullArticle"', "article")
        oTitle = re.search(r'(?is)<h1[^>]*class="title"[^>]*>(.*?)</h1>', sBody or "")
        if not sBody or not oTitle: continue
        sTitle = stripTags(oTitle.group(1)).strip()
        oCollection = re.search(r'(?is)<li\s+class="active"\s+id="[^"]*"><a href="/collection/[^"]*">(.*?)<', sMarkup)
        sCategory = re.sub(r"\s+", " ", stripTags(oCollection.group(1))).strip() if oCollection else sMiscellaneous
        sReason = ""
        if sCategory == "Translated Help Guides": sReason = "the same guides in other languages"
        elif sCategory == "Member Resources": sReason = "pages for member institutions"
        elif re.search(r"\bAPI\b", sTitle) and not re.search(r"Add-ons", sTitle): sReason = "pages about the programming interface"
        if sReason:
            dLeftOut[sReason] = dLeftOut.get(sReason, 0) + 1
            continue
        sBody = sBody.replace(oTitle.group(0), "", 1)
        sBody = re.sub(r'(?is)<a[^>]*class="printArticle"[^>]*>.*?</a>', "", sBody)
        sRatings = findBalanced(sBody, r'<section[^>]*class="[^"]*articleRatings', "section") or findBalanced(sBody, r'<div[^>]*class="[^"]*articleRatings', "div")
        if sRatings: sBody = sBody.replace(sRatings, "", 1)
        lBody = toMarkdown(sBody, 0, sUrl)
        if len(" ".join(lBody).split()) < 20: continue
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("OSF: %d articles read; left out: %s", len(lArticles),
                 "; ".join("%s %d" % (s, i) for s, i in sorted(dLeftOut.items())) or "none")
    return lArticles


def readFigshare(sFolder):
    """Figshare's user guides, BetterDocs pages on info.figshare.com. The body is the div marked betterdocs-content,
    the title is the h1 marked betterdocs-entry-title, and the category is the one the page's own sidebar marks
    active, in Figshare's words. The guide listing and the category pages only list the guides, and are set aside."""
    dManifest = readManifest(sFolder)
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sUrl = dManifest.get(sName, "")
        if "/user-guide/" not in (sUrl or sName.replace("_", "/")): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r'(?is)<h1[^>]*class="betterdocs-entry-title"[^>]*>(.*?)</h1>', sMarkup)
        sBody = findBalanced(sMarkup, r'<div[^>]*class="betterdocs-content"', "div")
        if not oTitle or not sBody: continue
        oCategory = re.search(r'(?is)category-grid active default.*?betterdocs-category-title[^>]*>(.*?)</', sMarkup)
        sCategory = stripTags(oCategory.group(1)).strip() if oCategory else sMiscellaneous
        lBody = toMarkdown(sBody, 0, sUrl)
        if len(" ".join(lBody).split()) < 20: continue
        lArticles.append((sCategory, stripTags(oTitle.group(1)).strip(), lBody))
    logging.info("Figshare: %d articles read", len(lArticles))
    return lArticles


def readPiccyBot(sFolder):
    """PICCYBOT (23 November 2026). piccybot.com is one page drawn by script, gathered through Edge, and it holds the
    help there is: how the app works, its features, setting it up on WhatsApp and on Meta's Ray-Ban glasses, and a list
    of questions. The publisher's level-two headings are the categories and each level-three heading is an article,
    its level-four headings kept inside it; words before a section's first level-three heading make an article named
    for the section. Left out, by heading, as not help: the welcome (vision, mission and values, printed twice), what
    users say, the video showcase, honors, donations, the technology partner and the closing call to download. The
    questions are left out too: the page draws each answer only when its question is opened, so the harvest holds the
    questions without their answers, and a question with no answer helps nobody. The preamble says so. A heading's line break is read as a space ("Visual Accessibility Made
    Simple", which the page draws on two lines)."""
    lArticles = []
    sFile = os.path.join(sFolder, "www.piccybot.com.html")
    if not os.path.isfile(sFile): return lArticles
    sMarkup = readText(sFile)
    sMarkup = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", "", sMarkup)
    sMarkup = re.sub(r"(?i)<br\s*/?>", " ", sMarkup)
    def headingText(sInner):
        return re.sub(r"\s+", " ", stripTags(re.sub(r"(?i)</(span|div)>", " </\\1>", sInner))).strip()
    lH2 = list(re.finditer(r"(?is)<h2[^>]*>(.*?)</h2>", sMarkup))
    sSkip = (r"(?i)^(welcome to piccybot|what piccybot users say|watch piccybot in action|frequently asked questions"
             r"|honors and recognitions|donation options|technology partner|start experiencing the visual world today)$")
    for iSection, oH2 in enumerate(lH2):
        sCategory = headingText(oH2.group(1))
        if not sCategory or re.match(sSkip, sCategory): continue
        iEnd = lH2[iSection + 1].start() if iSection + 1 < len(lH2) else len(sMarkup)
        sSection = sMarkup[oH2.end():iEnd]
        oFooter = re.search(r"(?is)<footer\b", sSection)
        if oFooter: sSection = sSection[:oFooter.start()]
        lH3 = list(re.finditer(r"(?is)<h3[^>]*>(.*?)</h3>", sSection))
        # A SECTION OF SHORT ITEMS IS ONE ARTICLE. How PiccyBot Works gives each of its four steps a sentence, and
        # its features list gives each feature one: as articles of their own they held 10 to 19 words each, and the
        # build's gate failed the guide for a median article of 19 words. Such a section is read whole, its items
        # kept as headings inside one article named for the section, which is how the publisher presents them.
        lItemWords = []
        for iItem, oItem in enumerate(lH3):
            iItemEnd = lH3[iItem + 1].start() if iItem + 1 < len(lH3) else len(sSection)
            lItemWords.append(len(" ".join(toMarkdown(sSection[oItem.end():iItemEnd], 1)).split()))
        if lH3 and max(lItemWords) < 25:
            lWhole = toMarkdown(sSection, 1, "https://www.piccybot.com/")
            if len(" ".join(lWhole).split()) >= 25: lArticles.append((sCategory, sCategory, lWhole))
            continue
        sLead = sSection[:lH3[0].start()] if lH3 else sSection
        lLead = toMarkdown(sLead, 1, "https://www.piccybot.com/")
        if len(" ".join(lLead).split()) >= 25: lArticles.append((sCategory, sCategory, lLead))
        for iArticle, oH3 in enumerate(lH3):
            sTitle = headingText(oH3.group(1))
            if not sTitle: continue
            iStop = lH3[iArticle + 1].start() if iArticle + 1 < len(lH3) else len(sSection)
            lBody = toMarkdown(sSection[oH3.end():iStop], 1, "https://www.piccybot.com/")
            if len(" ".join(lBody).split()) < 8: continue
            lArticles.append((sCategory, sTitle, lBody))
    logging.info("PiccyBot: %d articles read from its one page", len(lArticles))
    return lArticles


# STRIPE AND LINK (24 November 2026). Both support sites are Stripe's own: an article at /questions/<slug>, its title the
# page-title heading, its text the cms-support-content main region, and, on Stripe, its topics in the page-topic-list
# above it, broadest first. A topic page at /topics/<slug> lists its articles as links to /questions/, and is how an
# article without a topic list of its own -- every Link article, and about one Stripe article in seven -- finds its
# category. A page whose address no longer answers is Stripe's "Page not found", with no article region, and is
# skipped. Stripe serves some articles under two addresses; the build's dedupe keeps one copy.
# LEFT OUT, by the collection's standing rule (no developer programming interfaces, no legal language, no Android):
# the API, Webhooks and Legal topics, the shutdown of the legacy Sources API (a migration for programmers), any article
# whose title names an API, any article for Android alone, notices of new terms and the services agreement, and the
# few articles written in another language for one country. Each is counted in the log.
lStripeLeftOutTopics = ["api", "webhooks", "legal", "shutdown of the legacy sources api for non-card payment methods"]
dStripeSameTopic = {"connect (platform)": "Connect"}


def readStripeSupport(sFolder, sHost):
    """Reads a Stripe-run support site (support.stripe.com or support.link.com), as the comment above says."""
    dManifest = readManifest(sFolder)
    sPrefix = sHost + "_"
    def plain(sInner): return re.sub(r"\s+", " ", html.unescape(stripTags(sInner))).strip()
    dTopicOf = {}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.startswith(sPrefix + "topics_") or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        # The topic's name is its own heading; Link's page title is only "Link: Help & Support".
        oHeading = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        oTitle = re.search(r"(?is)<title>(.*?)</title>", sMarkup)
        sTopic = plain(oHeading.group(1)) if oHeading else ""
        if not sTopic and oTitle: sTopic = plain(oTitle.group(1)).split(" : ")[0].strip()
        if not sTopic or re.search(r"(?i)help (&|and) support", sTopic): continue
        # Link marks its list items as topic_list_item; Stripe lists them plainly, pinned under the topic's text.
        for oLink in re.finditer(r'(?is)<a\b[^>]*href="(?:https://' + re.escape(sHost) + r')?/questions/([^"?#]+)"', sMarkup):
            dTopicOf.setdefault(oLink.group(1).strip("/"), sTopic)
    lArticles = []
    dLeftOut = {"no article (page not found)": 0, "API, webhooks or legal topic": 0, "title names an API": 0, "Android only": 0,
                "terms or agreement": 0, "not in English": 0}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.startswith(sPrefix + "questions_") or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oMain = re.search(r'(?is)<main[^>]*data-testid="cms-support-content"[^>]*>(.*?)</main>', sMarkup)
        oTitle = re.search(r'(?is)<h1[^>]*data-testid="page-title"[^>]*>(.*?)</h1>', sMarkup)
        if not oMain or not oTitle:
            dLeftOut["no article (page not found)"] += 1
            continue
        sTitle = plain(oTitle.group(1))
        sSlug = sName[len(sPrefix + "questions_"):-5]
        oTopics = re.search(r'(?is)<ul[^>]*data-testid="page-topic-list"[^>]*>(.*?)</ul>', sMarkup)
        lsTopics = [plain(s) for s in re.findall(r"(?is)<li[^>]*>(.*?)</li>", oTopics.group(1))] if oTopics else []
        sCategory = lsTopics[0] if lsTopics else dTopicOf.get(sSlug, "Miscellaneous")
        sCategory = dStripeSameTopic.get(sCategory.lower(), sCategory)
        if sCategory.lower() in lStripeLeftOutTopics or any(s.lower() in lStripeLeftOutTopics for s in lsTopics[1:]):
            dLeftOut["API, webhooks or legal topic"] += 1
            continue
        if re.search(r"\bAPIs?\b", sTitle):
            dLeftOut["title names an API"] += 1
            continue
        if re.search(r"(?i)\bandroid\b", sTitle) and not re.search(r"(?i)(iphone|ipad|\bios\b)", sTitle):
            dLeftOut["Android only"] += 1
            continue
        # Legal language that carries no topic: Stripe's notices of new user terms and its services agreement.
        if re.search(r"(?i)(terms update|services agreement|^cookies$)", sTitle):
            dLeftOut["terms or agreement"] += 1
            continue
        # A few articles are written for one country in its own language, such as Brazil's in Portuguese.
        lsWords = stripTags(oMain.group(1)).lower().split()
        if len(lsWords) > 30 and sum(s in ("de", "que", "para", "não", "com", "los", "las", "el", "por", "uma", "um", "é", "se")
                                     for s in lsWords) / len(lsWords) > 0.08:
            dLeftOut["not in English"] += 1
            continue
        sBody = oMain.group(1)
        # Each article opens with its summary as a level-three heading and a rule under it; it is the first paragraph.
        sBody = re.sub(r"(?is)^\s*<h3[^>]*>(.*?)</h3>\s*<hr\s*/?>", r"<p>\1</p>", sBody)
        sAddress = dManifest.get(sName, "https://" + sHost + "/questions/" + sSlug)
        lBody = toMarkdown(sBody, 1, sAddress)
        if len(" ".join(lBody).split()) < 8: continue
        lArticles.append((sCategory, sTitle, lBody))
    # AN ARTICLE NO TOPIC CLAIMS goes to the topic its title names, longest name first, so "2024 updates to Canada
    # verification requirements" joins Verification and "Taxes on Stripe fees for Brazil" joins Taxes on Stripe fees.
    # Stripe tags about one article in seven with no topic, and its topic pages list only a few pinned articles each.
    lsNames = sorted({t[0] for t in lArticles if t[0] != "Miscellaneous"}, key=len, reverse=True)
    dWords = {"pricing": "Pricing", "price": "Pricing", "fee": "Pricing", "tax": "Taxes", "verif": "Verification",
              "payout": "Payouts", "refund": "Refunds", "dispute": "Disputes", "invoice": "Invoice", "subscription": "Billing",
              "connected account": "Connect", "platform": "Connect", "card": "Payments", "payment": "Payments",
              "bank": "Payouts", "account": "Account", "terminal": "Terminal", "reader": "Terminal"}
    iPlaced = 0
    for iArticle, (sCategory, sTitle, lBody) in enumerate(lArticles):
        if sCategory != "Miscellaneous": continue
        sFound = next((s for s in lsNames if re.search(r"(?i)\b" + re.escape(s) + r"\b", sTitle)), "")
        if not sFound:
            sFound = next((sName for sWord, sName in dWords.items() if sName in lsNames and re.search(r"(?i)\b" + re.escape(sWord), sTitle)), "")
        if sFound:
            lArticles[iArticle] = (sFound, sTitle, lBody)
            iPlaced += 1
    logging.info("%s: %d articles without a topic placed by the topic their title names", sHost, iPlaced)
    # ONE COPY OF AN ARTICLE SERVED AT TWO ADDRESSES, the one with a topic kept: Link serves two verification articles
    # under a second slug that no topic lists, and the copy under Verifying your identity is the one a reader looks for.
    lKept, setSeen = [], set()
    for tArticle in sorted(lArticles, key=lambda t: t[0] == "Miscellaneous"):
        sKey = (tArticle[1].lower(), " ".join(" ".join(tArticle[2]).split()))
        if sKey in setSeen: continue
        setSeen.add(sKey)
        lKept.append(tArticle)
    if len(lKept) < len(lArticles): logging.info("%s: %d copies of an article under a second address left out", sHost, len(lArticles) - len(lKept))
    lArticles = lKept
    logging.info("%s: %d articles read; left out: %s", sHost, len(lArticles), "; ".join("%s %d" % t for t in dLeftOut.items()))
    return lArticles


def readStripe(sFolder): return readStripeSupport(sFolder, "support.stripe.com")
def readLink(sFolder): return readStripeSupport(sFolder, "support.link.com")


def readWyzant(sFolder):
    """WYZANT, THIRD VERSION (19 November 2026). Wyzant's help is now a WordPress site in three levels: an audience
    section (students-parents), its topics (student-billing), and their articles (why-was-i-charged-1-00), so a page's
    level is the number of parts in its address. The category is the section's heading and the topic's, read from their
    own saved pages. A topic page with no article saved beneath it is read as an article itself, as some contact pages
    are. The title is the page's h1; the text is WordPress's entry-content region, else the article element, else main."""
    dHeadings, dPages = {}, {}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.startswith("support.wyzant.com_") or not sName.endswith(".html"): continue
        lsParts = sName[len("support.wyzant.com_"):-5].split("_")
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        dHeadings["/".join(lsParts)] = stripTags(oTitle.group(1)) if oTitle else lsParts[-1].replace("-", " ").title()
        dPages["/".join(lsParts)] = sMarkup
    lArticles = []
    for sPath, sMarkup in sorted(dPages.items()):
        lsParts = sPath.split("/")
        if len(lsParts) < 2: continue
        if len(lsParts) == 2 and any(s.startswith(sPath + "/") for s in dPages): continue
        sTitle = dHeadings[sPath]
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*\bentry-content\b', "div")
                 or findBalanced(sMarkup, r"<article[^>]*>", "article")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not sBody: continue
        sBody = re.sub(r"(?is)<h1[^>]*>.*?</h1>", "", sBody, count=1)
        lBody = [s for s in toMarkdown(sBody, 0, "https://support.wyzant.com/" + sPath + "/") if not re.match(r"(?i)\s*time to read\b", s)]
        if len(" ".join(lBody).split()) < 25: continue
        sCategory = ": ".join(dHeadings.get("/".join(lsParts[:i]), lsParts[i - 1]) for i in range(1, len(lsParts)))
        lArticles.append((sCategory or sMiscellaneous, sTitle, lBody))
    logging.info("Wyzant: %d articles read from %d pages", len(lArticles), len(dPages))
    return lArticles

# WHEN EACH READER LAST CHANGED, by guide file, in local time. Add a line when a reader changes in a way that should
# reach guides already built; the build then rebuilds each listed guide that is older, without being asked.
dReaderChanged = {
    # 21 December 2026 (1.470.13, Jamal: "I did not find Paper Secretary as a help guide even though I ran build_release
    # from C:\AppHelpGuides"). 1.470.12 taught Blind Apps to read an app's own pages but never listed the change here,
    # so the guide, newer than its harvest, was left as it was: the very lapse the line below warns of. Listed now, it is
    # rebuilt once, and Paper Secretary joins it as soon as its pages are gathered.
    "BlindApps.md": "2026-12-21 15:30",   # 15:30: a later page, such as a privacy policy, is one article
    # 17 December 2026, late afternoon: The Ink's reader splits its About page at its headings, and The Binge's reads
    # the JSON inside its Apple Podcasts page, so both guides pass the three-article gate; both were left as they were
    # at 13:36 and 13:45, being newer than their harvests. A READER FIX IS NOT DONE UNTIL ITS GUIDE IS LISTED HERE.
    "TheInk.md": "2026-12-17 13:55", "TheBinge.md": "2026-12-17 13:55",
    # 16 December 2026, afternoon: the braille device guides' reader now names a Word manual's addresses and drops its
    # internal links and heading attributes, and cuts a manual at the level that makes readable articles, so the
    # Monarch, HumanWare, Dot Pad and Orbit guides pass their gates.
    "Monarch.md": "2026-12-16 15:00", "HumanWareBraille.md": "2026-12-16 15:00", "DotPad.md": "2026-12-16 15:00",
    "OrbitResearch.md": "2026-12-16 15:00",
    # 16 December 2026: JAWS Inspect's reader links its PDFs' written addresses, so the guide passes its gates; its guide
    # was built at 09:52 and was otherwise left as it was, being newer than its harvest.
    "JawsInspect.md": "2026-12-16 10:00",
    "ClaudeWeb.md": "2026-11-20 00:00", "ClaudeDesktop.md": "2026-11-20 00:00", "ClaudeIos.md": "2026-11-20 00:00",
    "ClaudeCowork.md": "2026-11-20 00:00", "ClaudeCode.md": "2026-11-20 00:00", "ClaudeDuet.md": "2026-11-20 00:00",
    # 5 December 2026: readmeLines now labels a readme's bare addresses, so Blind Apps passes its gate (Blind Apps'
    # own entry is now the later one above).
    "2htm.md": "2026-12-05 12:00", "extCheck.md": "2026-12-05 12:00",
    "urlCheck.md": "2026-12-05 12:00",
    # 6 December 2026: GuideConnect's quick reference card is one article named for what it is, not "Part 1".
    "GuideConnect.md": "2026-12-06 12:00",
}


def readerChangedTime(sFile):
    """The time a guide's reader last changed, as seconds since the epoch, or 0 when it is not listed."""
    sWhen = dReaderChanged.get(sFile, "")
    return time.mktime(time.strptime(sWhen, "%Y-%m-%d %H:%M")) if sWhen else 0

# A RECORD, NOT A FILE TIME (1.469.32, 17 December 2026): The Ink and The Binge were listed above at 13:55, but each
# guide had been written again after 13:55 by the cycle that was running when the fix was made, so the 13:58 and 14:12
# builds still found each guide newer than its reader change and left it with its single article. A guide's file time
# says when anything last wrote it, not which reader made it. readerRebuilt.txt, beside the harvests, now records for
# each guide the reader change it was rebuilt for; a listed change that the record does not hold rebuilds the guide
# once, whatever its file time. Changes listed before this record existed keep the file-time test, so the guides they
# already brought up to date are not all rebuilt again.
sRecordSince = "2026-12-17 00:00"
sRebuiltRecord = "readerRebuilt.txt"

def readRebuiltRecord(sParent):
    """The reader change each guide was last rebuilt for, by lowercase guide file, from readerRebuilt.txt."""
    dRecord, sPath = {}, os.path.join(sParent, sRebuiltRecord)
    if os.path.isfile(sPath):
        for sLine in io.open(sPath, encoding="utf-8-sig", errors="replace").read().splitlines():
            lsParts = sLine.split("\t")
            if len(lsParts) == 2: dRecord[lsParts[0].strip().lower()] = lsParts[1].strip()
    return dRecord

def writeRebuiltRecord(sParent, dRecord):
    """Writes readerRebuilt.txt: one line per guide, its file name, a tab, and the reader change it was rebuilt for."""
    sText = "".join("%s\t%s\r\n" % (sFile, dRecord[sFile]) for sFile in sorted(dRecord))
    with io.open(os.path.join(sParent, sRebuiltRecord), "w", encoding="utf-8-sig", newline="") as oFile: oFile.write(sText)
    return True

def readerNeedsRebuild(sFile, sGuide, dRecord):
    """True when the guide's listed reader change has not yet reached it: by the record for changes listed from
    sRecordSince on, and by the guide's file time for older ones."""
    sWhen = dReaderChanged.get(sFile, "")
    if not sWhen or not os.path.isfile(sGuide): return False
    if sWhen >= sRecordSince: return dRecord.get(sFile.lower(), "") != sWhen
    return os.path.getmtime(sGuide) < readerChangedTime(sFile)

def readShopFor(sFolder, bPay):
    """SHOP AND SHOP PAY (20 November 2026). Shopify's help centre at help.shop.app holds both: sections at
    /en/shop/<section>, articles at /en/shop/<section>/<article>. Each page's text is its article element, whose
    h1.article-title is the title. A section's own page opens with an overview worth reading, so it comes first in its
    category, named by its own heading. The Shop Pay guide takes the sections whose names start with shop-pay (Shop
    Pay, its settings, Installments and their settings); the Shop guide takes the rest."""
    dHeadings, dPages = {}, {}
    for sName in sorted(os.listdir(sFolder)):
        if not sName.startswith("help.shop.app_en_shop_") or not sName.endswith(".html"): continue
        lsParts = sName[len("help.shop.app_en_shop_"):-5].split("_")
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r'(?is)<h1[^>]*class="article-title"[^>]*>(.*?)</h1>', sMarkup)
        if oTitle: dHeadings["/".join(lsParts)] = stripTags(oTitle.group(1))
        dPages["/".join(lsParts)] = sMarkup
    lArticles = []
    for sPath, sMarkup in sorted(dPages.items(), key=lambda t: (t[0].split("/")[0], len(t[0].split("/")), t[0])):
        lsParts = sPath.split("/")
        if lsParts[0].startswith("shop-pay") != bPay or sPath not in dHeadings: continue
        sBody = findBalanced(sMarkup, r'<article[^>]*class="article"', "article")
        if not sBody: continue
        sBody = re.sub(r'(?is)<h1[^>]*class="article-title".*?</h1>', "", sBody, count=1)
        lBody = toMarkdown(sBody, 0, "https://help.shop.app/en/shop/" + sPath)
        if len(" ".join(lBody).split()) < 25: continue
        sCategory = dHeadings.get(lsParts[0], lsParts[0].replace("-", " ").capitalize())
        sTitle = dHeadings[sPath] if len(lsParts) > 1 else "Overview: " + dHeadings[sPath]
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("%s: %d articles read from %d pages", "Shop Pay" if bPay else "Shop", len(lArticles), len(dPages))
    return lArticles


def readShop(sFolder): return readShopFor(sFolder, False)
def readShopPay(sFolder): return readShopFor(sFolder, True)

# HUBSPOT, ONE HARVEST AND FOUR GUIDES (20 November 2026). HubSpot's knowledge base held 1,919 articles and about 1.9
# million words, too much for one guide a reader can move around in, so it is split by the first step of each
# article's trail, HubSpot's own top categories, into four of about half a million words each. A top category not named
# here goes to the account guide and is logged, so a new one is noticed.
dHubSpotGuides = {"account & setup": "account", "get started": "account", "ai": "account", "partners": "account",
                  "crm": "crm", "sales": "crm", "service": "crm", "revenue": "crm",
                  "automation": "data", "data": "data", "reporting & data": "data",
                  "marketing": "marketing", "content": "marketing"}
g_dHubSpotCache = {}


def readHubSpotAll(sFolder):
    """Every HubSpot article as (lTrail, sTitle, lBody), read once a build. An article is a two-part address
    (/workflows/<slug>); its text is the post body HubSpot's page template marks hs_cos_wrapper_post_body, and its
    trail the cl-breadcrumbs list, less Knowledge Base and the article itself. The /page/<n> listing pages, 1,906 of
    them in the first harvest, are not articles and are passed over."""
    if sFolder in g_dHubSpotCache: return g_dHubSpotCache[sFolder]
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.startswith("knowledge.hubspot.com_") or not sName.endswith(".html"): continue
        lsParts = sName[len("knowledge.hubspot.com_"):-5].split("_")
        if len(lsParts) != 2 or lsParts[0] == "page": continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sBody = findBalanced(sMarkup, r'<span[^>]*id="hs_cos_wrapper_post_body"', "span")
        if not oTitle or not sBody: continue
        sTitle = stripTags(oTitle.group(1))
        oTrail = re.search(r'(?is)<ul class="cl-breadcrumbs[^"]*">(.*?)</ul>', sMarkup)
        lTrail = [stripTags(s) for s in re.findall(r'(?is)<a class="cl-breadcrumbs-link-text"[^>]*>(.*?)</a>', oTrail.group(1))] if oTrail else []
        lTrail = [s for s in lTrail if s and s.lower() != "knowledge base"]
        lBody = toMarkdown(sBody, 0, "https://knowledge.hubspot.com/" + "/".join(lsParts))
        if len(" ".join(lBody).split()) < 25: continue
        lArticles.append((lTrail, sTitle, lBody))
    logging.info("HubSpot harvest: %d articles read", len(lArticles))
    g_dHubSpotCache[sFolder] = lArticles
    return lArticles


def readHubSpotFor(sFolder, sGuide):
    lArticles = []
    for lTrail, sTitle, lBody in readHubSpotAll(sFolder):
        sTop = lTrail[0].lower() if lTrail else ""
        if sTop not in dHubSpotGuides and sGuide == "account": logging.info("HubSpot: top category %r not named, so in the account guide: %s", sTop, sTitle)
        if dHubSpotGuides.get(sTop, "account") != sGuide: continue
        # Android and Mac are outside this collection's surfaces; an article for one alone is left out.
        if re.search(r"(?i)\bandroid\b", sTitle) and not re.search(r"(?i)\b(ios|iphone|ipad)\b", sTitle): continue
        lArticles.append((": ".join(lTrail) if lTrail else sMiscellaneous, sTitle, lBody))
    logging.info("HubSpot %s: %d articles", sGuide, len(lArticles))
    return lArticles


def readHubSpotAccount(sFolder): return readHubSpotFor(sFolder, "account")
def readHubSpotCrm(sFolder): return readHubSpotFor(sFolder, "crm")
def readHubSpotData(sFolder): return readHubSpotFor(sFolder, "data")
def readHubSpotMarketing(sFolder): return readHubSpotFor(sFolder, "marketing")


def readSuno(sFolder):
    """Suno's help site: the title is the h1, the body is the page-content region,
    and the category is the LAST link of the trail printed above the heading —
    the collection the article sits in."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_articles_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        sCategory = sMiscellaneous
        # The trail's own div holds nested divs for its separator icons, so a
        # match that stops at the first closing div ends before the collection
        # name and leaves every article in Miscellaneous. It is read from the
        # trail's opening to the heading instead.
        oTrail = re.search(r'(?is)<div[^>]*class="kb-breadcrumb"[^>]*>(.*?)<h1', sMarkup)
        if oTrail:
            lCrumbs = [stripTags(sCrumb) for sCrumb in re.findall(r"(?is)<a[^>]*>(.*?)</a>", oTrail.group(1))]
            lCrumbs = [sCrumb for sCrumb in lCrumbs if sCrumb and sCrumb.lower() != "home"]
            if lCrumbs: sCategory = lCrumbs[-1]
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="page-content"', "div")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 25: continue
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readAndroidAccessibility(sFolder):
    """Google's Android accessibility help centre. The article is the article
    element, the title is its h1, and the category is the FIRST crumb of the
    trail — the topic the article sits under.

    Lookout has no help centre of its own: it is documented here, beside
    TalkBack, Voice Access, Switch Access and the braille support, so the volume
    is the centre and Lookout is one of its subjects."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_answer_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = findBalanced(sMarkup, r'<article[^>]*class="[^"]*article[^"]*"', "article")
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not sBody or not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        lCrumbs = [stripTags(sCrumb) for sCrumb in re.findall(r'(?is)<li[^>]*breadcrumb[^>]*>(.*?)</li>', sMarkup)]
        lCrumbs = [sCrumb for sCrumb in lCrumbs if sCrumb and sCrumb.lower() != sTitle.lower()]
        sCategory = lCrumbs[0] if lCrumbs else sMiscellaneous
        # Google leaves 53 of these articles with no topic crumb at all, which
        # buries Lookout, Live Transcribe, braille and the display settings in
        # Miscellaneous. Where the trail says nothing, the article's own title
        # does: it names its subject in its first words.
        if sCategory == sMiscellaneous:
            for sWords, sLabel in [
                    (r"lookout", "Lookout: Explore your surroundings"),
                    (r"braille|brailleback", "Braille"),
                    (r"live transcribe|sound notification|live caption|caption", "Live Transcribe and captions"),
                    (r"hearing aid|hearing device|audio|mono|volume", "Hearing"),
                    (r"magnif|colou?r|contrast|text & display|display size|font", "Seeing the screen"),
                    (r"talkback", "TalkBack: Hear your screen read out loud"),
                    (r"label|clickable|touch target|contrast ratio|view |element", "Making an app accessible"),
                    (r"voice access", "Voice Access: Control a device with your voice"),
                    (r"switch|autoclick|dwell|action", "Switches and timing")]:
                if re.search(sWords, sTitle, re.I):
                    sCategory = sLabel
                    break
        oPlatform = re.search(r"(?i)Platform_?3D([A-Za-z]+)", sName)
        if oPlatform:
            sPlatform = {"android": "Android", "desktop": "Computer",
                         "ios": "iPhone and iPad"}.get(oPlatform.group(1).lower(), oPlatform.group(1))
            sTitle = sTitle + " (" + sPlatform + ")"
        lArticles.append((sCategory, sTitle, toMarkdown(sBody, 0)))
    return lArticles


def readPlainLanguage(sFolder):
    """The federal plain-language guide, at its new home on digital.gov. Its
    chapters are the four sections of the guide, and each page's own first
    section heading is the article's title — the h1 names the chapter rather
    than the page, so a reader given the h1 alone would meet "Principles of
    plain language" five times over.

    The topic index pages are the site's own listing of everything tagged plain
    language. They are kept as one article each, because they name material that
    lives elsewhere on digital.gov and a reader may want the pointers."""
    dChapters = {"principles": "Principles of plain language",
                 "writing": "Writing in plain language",
                 "design": "Designing for plain language",
                 "test": "Testing plain language"}
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = findBalanced(sMarkup, r"<article[^>]*>", "article") or findBalanced(sMarkup, r"<main[^>]*>", "main")
        if not sBody: continue
        oHeading = re.search(r"(?is)<h[12][^>]*>(.*?)</h[12]>", sBody)
        oFirst = re.search(r"(?is)<h2[^>]*>(.*?)</h2>", sBody)
        sTitle = stripTags((oFirst or oHeading).group(1)) if (oFirst or oHeading) else ""
        if not sTitle: continue
        sCategory = "The guide"
        for sKey, sLabel in dChapters.items():
            if re.search(r"_plain-language_" + sKey, sName): sCategory = sLabel
        if "_topics_" in sName:
            sCategory = "More plain-language material on digital.gov"
            oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sBody)
            sTitle = stripTags(oTitle.group(1)) if oTitle else "Plain language"
            oPage = re.search(r"_page_(\d+)", sName)
            if oPage: sTitle = sTitle + ", page " + oPage.group(1)
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readDocsSite(sFolder, sCategoryRule=None, sSkipPattern=""):
    """A documentation site: the title is the h1 and the body is the main
    region. Used for Quarto, reveal.js and others built the same way."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        if sSkipPattern and re.search(sSkipPattern, sName): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)).rstrip("#¶").strip() if oTitle else ""
        if not sTitle:
            oPageTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
            sTitle = re.sub(r"\s*[–|-]\s*(Quarto|reveal\.js|MediaWiki).*$", "",
                            stripTags(oPageTitle.group(1))).strip() if oPageTitle else ""
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r'<main[^>]*id="quarto-document-content"', "main")
                 or findBalanced(sMarkup, r'<div[^>]*id="mw-content-text"', "div")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main")
                 or findBalanced(sMarkup, r'<div[^>]*class="[^"]*(content|prose)', "div"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 40: continue
        sCategory = sCategoryRule(sName, sTitle) if sCategoryRule else sMiscellaneous
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readQuarto(sFolder):
    """Quarto's documentation groups itself by the first folder of its address —
    guide, computations, authoring, output-formats, dashboards and the rest."""
    def category(sName, sTitle):
        oSection = re.search(r"quarto\.org_docs_([a-z0-9-]+)", sName)
        if not oSection: return sMiscellaneous
        sWord = oSection.group(1).replace("-", " ")
        return {"get started": "Getting started", "output formats": "Output formats",
                "authoring": "Authoring", "computations": "Computations",
                "dashboards": "Dashboards", "websites": "Websites",
                "books": "Books", "presentations": "Presentations",
                "publishing": "Publishing", "projects": "Projects",
                "extensions": "Extensions", "reference": "Reference",
                "prerelease": "Prerelease features", "download": "Downloading Quarto",
                "cli": "The command line", "faq": "Frequently asked questions",
                "tools": "Tools and editors", "manuscripts": "Manuscripts",
                "interactive": "Interactive documents", "blog": "Blog"}.get(sWord, sWord.capitalize())
    return readDocsSite(sFolder, category)


def readReveal(sFolder):
    """reveal.js publishes one page per feature under /docs/."""
    def category(sName, sTitle):
        if re.search(r"revealjs\.com_(installation|markup|presentation-size|themes|config)", sName):
            return "Setting up a presentation"
        if re.search(r"revealjs\.com_(fragments|auto-animate|transitions|backgrounds|media|math|code|slide-visibility)", sName):
            return "What a slide can do"
        if re.search(r"revealjs\.com_(api|events|plugins|internal-links|keyboard|speaker-view|pdf-export)", sName):
            return "Controlling a presentation"
        return sMiscellaneous
    return readDocsSite(sFolder, category)


def readMediaWiki(sFolder):
    """MediaWiki's Help: pages.

    The page title always begins "Help :", which is the namespace rather than
    the article's name, so it comes off. The categories are read from the title
    that remains, because MediaWiki gives these pages no trail of their own.

    The pages about RUNNING a wiki — extensions, the interface, sysadmin
    matters — are left out under the rule that this collection documents using
    software rather than administering it."""
    oAdministrator = re.compile(r"(?i)(extension|sysadmin|maintenance|api|configur|install|"
                                r"manage blocks|patroll|oauth|bots|import|lint error|magic word|"
                                r"cite|map data|merge history|abuse|block|protect)")
    lArticles = []
    iAdmin = 0
    for sCategory, sTitle, lBody in readDocsSite(sFolder, None, r"(?i)(action=|oldid=|printable=)"):
        sName = re.sub(r"(?i)^help\s*:\s*", "", sTitle).strip()
        if oAdministrator.search(sName):
            iAdmin += 1
            continue
        sCategory = sMiscellaneous
        for sPattern, sLabel in [
                (r"(?i)(edit|format|wikitext|link|image|table|template|list|section|preview|revert|undo|move|redirect)",
                 "Writing and editing pages"),
                (r"(?i)(talk|discussion|notification|watchlist|email|user page|signature|ping|echo)",
                 "Talking to other people"),
                (r"(?i)(search|navigat|categor|special page|contents|all pages|namespace|go button|history|diff|recent)",
                 "Finding your way around"),
                (r"(?i)(preference|skin|mobile|accessib|language|keyboard|display)",
                 "Settings and appearance"),
                (r"(?i)(file|upload|media|image page|download|export|print)",
                 "Files and media"),
                (r"(?i)(log in|account|password|create account|email confirm)",
                 "Your account")]:
            if re.search(sPattern, sName):
                sCategory = sLabel
                break
        lArticles.append((sCategory, sName, lBody))
    logging.info("MediaWiki: %d pages about running a wiki left out", iAdmin)
    return lArticles


def readMuse(sFolder):
    """Meta's help pages for Muse, gathered through Edge because Meta refuses a
    plain request. The title is the h1 and the body is the article region.

    The categories are read from what each article is ABOUT, because Meta prints
    no trail above these pages and gives them numbers rather than paths. The two
    pages that are Meta talking about its product rather than helping a user of
    it — the product page and the Meta AI chat page — are kept apart from the
    help itself."""
    dCategory = [
        (r"(?i)(get started|try muse|download)", "Getting started"),
        (r"(?i)(privacy|safety|security|your muse data|don.t use muse)", "Privacy, safety and your data"),
        # Payments had one article of its own, which the two-article rule would
        # fold into Miscellaneous — a poor home for the page about Muse spending
        # money. It sits with the rest of what Muse does instead.
        (r"(?i)(connector|payment|purchase|billing)", "What Muse can do for you"),
        (r"(?i)(connector|files and apps|browses the web|skills|artifact|reminder|scheduled task|personality|memories|guidance|approval)", "What Muse can do for you"),
    ]
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        if not sTitle:
            oPageTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
            sTitle = stripTags(oPageTitle.group(1)).split("|")[0].strip() if oPageTitle else ""
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r"<article[^>]*>", "article")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main")
                 or findBalanced(sMarkup, r"<body[^>]*>", "body"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 40: continue
        # The product page, the Meta AI chat page and the help centre's own index
        # are Meta talking ABOUT Muse rather than helping a user of it.
        sCategory = "What Meta says about Muse"
        if re.search(r"(?i)(help center|features & capabilities|start a chat)", sTitle):
            lArticles.append((sCategory, sTitle, lBody))
            continue
        if re.search(r"(?i)muse", sTitle) or "help_artificial" in sName:
            sCategory = "Using Muse"
            for sPattern, sLabel in dCategory:
                if re.search(sPattern, sTitle):
                    sCategory = sLabel
                    break
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readHumanWare(sFolder):
    """HumanWare's support pages and the Victor Reader Stream user guide.

    THE GUIDE IS PUBLISHED IN EIGHT LANGUAGES AS EIGHT NEARLY IDENTICAL FILES,
    and the language is in the FILE NAME rather than the address — AR-UG, DA-UG,
    NL-UG, a Swedish "del 1 av 1", a French "Guide d'utilisation", and a German
    edition filed under the English name. So the language is decided by READING
    the page: a guide is kept only when its own contents heading is in English.

    The manual is one long page, split here at its numbered chapters."""
    lArticles = []
    iTranslated = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        lHeadings = [stripTags(sHeading) for sHeading in re.findall(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)][:3]
        sJoined = " ".join(lHeadings)
        if "_uploads_" in sName:
            if not re.search(r"(?i)(table of contents|overview of)", sJoined):
                iTranslated += 1
                continue
            lMarks = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
                      for oMatch in re.finditer(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)]
            for iIndex, (iStart, iAfter, sTitle) in enumerate(lMarks):
                iEnd = lMarks[iIndex + 1][0] if iIndex + 1 < len(lMarks) else len(sMarkup)
                sTitle = re.sub(r"^\d+[.\s]+", "", sTitle).strip()
                if not sTitle: continue
                lBody = toMarkdown(sMarkup[iAfter:iEnd], 0)
                if len(" ".join(lBody).split()) < 30: continue
                lArticles.append(("The Victor Reader Stream user guide", sTitle, lBody))
            continue
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        sBody = findBalanced(sMarkup, r"<main[^>]*>", "main") or findBalanced(sMarkup, r"<body[^>]*>", "body")
        if not sBody or not sTitle: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        lArticles.append(("HumanWare product support", sTitle, lBody))
    logging.info("HumanWare: %d translated editions of the same guide left out", iTranslated)
    return lArticles


def readRim(sFolder):
    """RIM's manual publishes one page per topic under each platform, and every
    page carries the same h1 — the product's name. The PAGE'S OWN h2 is its
    title, and the h3 headings beneath it are its sections, so the platform and
    the page together make the category and the sections make the articles."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        # The change log is a version-by-version list of fixes — 99 entries on
        # macOS alone, more than every other page together. It is history rather
        # than help, and it would swamp the guide.
        if not sName.endswith(".html") or "pneumasolutions" in sName or "changelog" in sName: continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sPlatform = ("Windows" if "_windows_" in sName else
                     "macOS" if "_macos_" in sName else "About RIM")
        oPage = re.search(r"(?is)<h2[^>]*>(.*?)</h2>", sMarkup)
        sPage = stripTags(oPage.group(1)) if oPage else ""
        if not sPage:
            oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
            sPage = stripTags(oTitle.group(1)) if oTitle else sName
        sCategory = sPlatform if sPlatform == "About RIM" else sPlatform + ": " + sPage
        sScope = findBalanced(sMarkup, r"<main[^>]*>", "main") or sMarkup
        lMarks = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
                  for oMatch in re.finditer(r"(?is)<h3[^>]*>(.*?)</h3>", sScope)]
        if not lMarks:
            lBody = toMarkdown(sScope, 0)
            if len(" ".join(lBody).split()) >= 30:
                lArticles.append((sCategory, sPage, lBody))
            continue
        for iIndex, (iStart, iAfter, sTitle) in enumerate(lMarks):
            iEnd = lMarks[iIndex + 1][0] if iIndex + 1 < len(lMarks) else len(sScope)
            if not sTitle: continue
            lBody = toMarkdown(sScope[iAfter:iEnd], 0)
            if len(" ".join(lBody).split()) < 20: continue
            lArticles.append((sCategory, sTitle + " (" + sPlatform + ")", lBody))
    return lArticles


def readFormsPages(sFolder, sProductName, sReader):
    """Neither Google nor Microsoft gives Forms a help centre of its own, so the
    harvest carries neighbours reached from the Forms pages. An article is kept
    only when its OWN TITLE is about forms, quizzes, surveys or responses."""
    oSubject = re.compile(r"(?i)(\bforms?\b|\bquiz|\bsurvey|\bresponses?\b)")
    lKept, iOther = [], 0
    for tArticle in sReader(sFolder):
        if oSubject.search(tArticle[1]):
            lKept.append(tArticle)
        else:
            iOther += 1
    logging.info("%s: %d articles left out as neighbours rather than Forms", sProductName, iOther)
    return lKept


def readGoogleForms(sFolder):
    return readFormsPages(sFolder, "Google Forms", readGoogleMeet)


def readMicrosoftForms(sFolder):
    return readFormsPages(sFolder, "Microsoft Forms", readNarratorLike)


def readNarratorLike(sFolder):
    """Microsoft's support articles: body is the main region, title its h1."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sBody = (findBalanced(sMarkup, r'<main[^>]*id="supMainContent"', "main")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not oTitle or not sBody: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 25: continue
        sCategory = "Using Microsoft Forms"
        if re.search(r"(?i)quiz", sTitle): sCategory = "Quizzes"
        elif re.search(r"(?i)(response|result|analy)", sTitle): sCategory = "Responses and results"
        elif re.search(r"(?i)(share|collaborat|co-author)", sTitle): sCategory = "Sharing and collaborating"
        elif re.search(r"(?i)(setting|theme|brand|design)", sTitle): sCategory = "Settings and appearance"
        elif re.search(r"(?i)(admin|tenant|policy|security|data)", sTitle): sCategory = "Administration and data"
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readNarrator(sFolder):
    """Microsoft's complete guide to Narrator: numbered chapters and lettered
    appendices, each its own page. The chapter number gives the order, and the
    body is the support article region."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html") or "narrator" not in sName.lower(): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r'<main[^>]*id="supMainContent"', "main")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main")
                 or findBalanced(sMarkup, r"<body[^>]*>", "body"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 25: continue
        sCategory = "The guide"
        if re.search(r"_chapter-", sName): sCategory = "The chapters"
        elif re.search(r"_appendix-", sName): sCategory = "The appendices"
        elif re.search(r"(what-s-new|whats-new|new-in)", sName): sCategory = "What is new"
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readNvdaScripting(sFolder):
    """Two documents from two publishers, in one volume.

    NV Access's developer guide is a plain page whose headings nest five deep.
    The add-on team's guide is a GitHub wiki page, so its body is the wiki
    content region and the page furniture around it has to go.

    The old community page at addons.nvda-project.org is kept because it says in
    its own words that it has moved, which is worth a reader knowing."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        if re.search(r"[0-9a-f]{40}|_history", sName): continue
        sBook = ("The NVDA developer guide" if "developerGuide" in sName
                 else "The add-on development guide" if "Development-Guide" in sName
                 else "The add-on team's wiki" if "DevGuide_wiki" in sName
                 else "The old community page")
        sMarkup = readText(os.path.join(sFolder, sName))
        sScope = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*markdown-body', "div")
                  or findBalanced(sMarkup, r"<body[^>]*>", "body") or sMarkup)
        lTokens = sorted([(oMatch.start(), oMatch.end(), 2, stripTags(oMatch.group(1)))
                          for oMatch in re.finditer(r"(?is)<h2[^>]*>(.*?)</h2>", sScope)] +
                         [(oMatch.start(), oMatch.end(), 3, stripTags(oMatch.group(1)))
                          for oMatch in re.finditer(r"(?is)<h3[^>]*>(.*?)</h3>", sScope)])
        sCategory = sBook
        if not lTokens:
            lBody = toMarkdown(sScope, 0)
            oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sScope)
            if len(" ".join(lBody).split()) >= 40:
                lArticles.append((sBook, stripTags(oTitle.group(1)) if oTitle else sBook, lBody))
            continue
        for iIndex, (iStart, iAfter, iLevel, sTitle) in enumerate(lTokens):
            iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sScope)
            sTitle = re.sub(r"^\d+(\.\d+)*\.?\s+", "", sTitle).strip().rstrip("¶#")
            if not sTitle or sTitle.lower() in ("pages", "clone this wiki locally", "footer"): continue
            lBody = toMarkdown(sScope[iAfter:iEnd], 0)
            if iLevel == 2:
                sCategory = sBook + ": " + sTitle
                if len(" ".join(lBody).split()) >= 40:
                    lArticles.append((sCategory, sTitle, lBody))
                continue
            if len(" ".join(lBody).split()) < 25: continue
            lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readNvdaGuide(sFolder):
    """NV Access publishes the user guide as one long page and the key commands as
    another. Both are split at their own headings: a level-two heading becomes a
    category and a level-three heading becomes an article, with everything below
    left where it is.

    The changes file is gathered but not built into this guide. It is 89,433
    words of release notes — more than the user guide itself — and a reader
    looking for how to use NVDA should not have to walk past every fix since 2006
    to reach it."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html") or "changes" in sName: continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBook = "The user guide" if "userGuide" in sName else "Key commands"
        lTokens = sorted([(oMatch.start(), oMatch.end(), 2, stripTags(oMatch.group(1)))
                          for oMatch in re.finditer(r"(?is)<h2[^>]*>(.*?)</h2>", sMarkup)] +
                         [(oMatch.start(), oMatch.end(), 3, stripTags(oMatch.group(1)))
                          for oMatch in re.finditer(r"(?is)<h3[^>]*>(.*?)</h3>", sMarkup)])
        sCategory = sBook
        for iIndex, (iStart, iAfter, iLevel, sTitle) in enumerate(lTokens):
            iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sMarkup)
            sTitle = re.sub(r"^\d+(\.\d+)*\.?\s+", "", sTitle).strip()
            if not sTitle: continue
            lBody = toMarkdown(sMarkup[iAfter:iEnd], 0)
            if iLevel == 2:
                sCategory = sBook + ": " + sTitle if sBook == "Key commands" else sTitle
                if len(" ".join(lBody).split()) >= 40:
                    lArticles.append((sCategory, sTitle, lBody))
                continue
            if len(" ".join(lBody).split()) < 25: continue
            lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readMermaid(sFolder):
    """Mermaid's documentation, published with VitePress: the body is the main
    region and the title is its h1, which carries an invisible anchor character
    that has to come off. The categories are its own sections — the syntax pages
    are the bulk and the point."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1)).replace("\u200b", "").rstrip("#¶ ").strip()
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r"<main[^>]*>", "main")
                 or findBalanced(sMarkup, r'<div[^>]*class="[^"]*(vp-doc|content)', "div")
                 or findBalanced(sMarkup, r"<body[^>]*>", "body"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        sCategory = "About Mermaid"
        if "_syntax_" in sName: sCategory = "Diagram syntax"
        elif "_intro" in sName: sCategory = "Getting started"
        elif "_ecosystem_" in sName: sCategory = "Tools that use Mermaid"
        elif "_news" in sName: sCategory = "About Mermaid"
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readTypora(sFolder):
    """Typora's support site, one page per topic."""
    return readSimplePages(sFolder, "Using Typora")


def readZettlr(sFolder):
    """Zettlr's documentation, one page per topic."""
    return readSimplePages(sFolder, "Using Zettlr")


def readTexLive(sFolder):
    """TeX Live's own pages. Several have no heading at all, so the title element
    carries the name."""
    return readSimplePages(sFolder, "Installing and running TeX Live")


def readSimplePages(sFolder, sProductName, sCategoryRule=None):
    """A plain documentation site: the title is the h1 (or the page's own title
    element where there is none) and the body is the main region."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith((".html", ".htm")): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)).rstrip("#¶").strip() if oTitle else ""
        if not sTitle:
            oPageTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
            sTitle = stripTags(oPageTitle.group(1)) if oPageTitle else ""
            sTitle = re.sub(r"\s*[|-]\s*(TeX Live|Typora|Zettlr).*$", "", sTitle).strip()
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r'<main[^>]*>', "main")
                 or findBalanced(sMarkup, r'<div[^>]*class="[^"]*(inner-page|theme-default-content|content)', "div")
                 or findBalanced(sMarkup, r"<body[^>]*>", "body"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        sCategory = sCategoryRule(sName) if sCategoryRule else sProductName
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readSitePages(sFolder, sProduct, lGroups, sDefault, sSkip=""):
    """A page an article, for a GitHub wiki or a MkDocs-style documentation site (6 December 2026: Letos, formerly
    SQLiteStudio; DB Browser for SQLite; DBeaver). The body is the wiki's markdown-body, else the page's article, else
    its main region; the title is the wiki's page title or the page's h1, without the site's name. A page whose file
    name matches sSkip -- the developers' pages, a page's history, the wiki's sidebar -- is left out, and so is a page
    under 40 words. Each page goes in the first category of lGroups, (pattern, category) pairs, whose pattern its file
    name or title matches, else sDefault. A page of more than 4,000 words with at least four second-level headings is
    cut at them, each part an article in the page's own category, so a long manual page reads as its sections."""
    lArticles, setSeen, iSkipped = [], set(), 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith((".html", ".htm")): continue
        if re.search(r"(?i)(_history|_compare|_pages|_new|_edit)", sName) or (sSkip and re.search(sSkip, sName)):
            iSkipped += 1
            continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oWikiTitle = re.search(r'(?is)<h1[^>]*class="[^"]*gh-header-title[^"]*"[^>]*>(.*?)</h1>', sMarkup)
        oTitle = oWikiTitle or re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)).rstrip("#¶").strip() if oTitle else ""
        if not sTitle:
            oPageTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
            sTitle = stripTags(oPageTitle.group(1)).strip() if oPageTitle else ""
        sTitle = re.sub(r"\s*[·|-]\s*(pawelsalawa|sqlitebrowser|DBeaver Documentation|DBeaver).*$", "", sTitle).strip()
        sTitle = sTitle.replace("_", " ").strip()
        if not sTitle or sTitle.lower() in setSeen: continue
        # A HEADING'S PERMALINK IS NOT TEXT (6 December 2026): DBeaver's MkDocs pages end each heading with a link
        # showing a pilcrow, which came through as "###### macOS\u00b6".
        sMarkup = re.sub(r'(?is)<a[^>]*class="[^"]*headerlink[^"]*"[^>]*>.*?</a>', "", sMarkup)
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*markdown-body', "div")
                 or findBalanced(sMarkup, r'<article[^>]*class="[^"]*md-content__inner', "article")
                 or findBalanced(sMarkup, r"<article[^>]*>", "article")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not sBody: continue
        sCategory = next((sGroup for sRule, sGroup in lGroups if re.search(sRule, sName + " " + sTitle)), sDefault)
        lTokens = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)).rstrip("#¶").strip())
                   for oMatch in re.finditer(r"(?is)<h2[^>]*>(.*?)</h2>", sBody)]
        lWhole = toMarkdown(sBody, 0)
        if len(" ".join(lWhole).split()) > 4000 and len(lTokens) >= 4:
            lOpening = toMarkdown(sBody[:lTokens[0][0]], 0)
            if len(" ".join(lOpening).split()) >= 40: lArticles.append((sCategory, sTitle, lOpening))
            for iIndex, (iStart, iAfter, sPart) in enumerate(lTokens):
                iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sBody)
                lBody = toMarkdown(sBody[iAfter:iEnd], 0)
                if sPart and len(" ".join(lBody).split()) >= 25: lArticles.append((sCategory, sTitle + ": " + sPart, lBody))
        elif len(" ".join(lWhole).split()) >= 40:
            lArticles.append((sCategory, sTitle, lWhole))
        setSeen.add(sTitle.lower())
    logging.info("%s: %d articles; %d pages left out by name", sProduct, len(lArticles), iSkipped)
    return lArticles


# THE QUILL FAMILY, A GUIDE EACH (10 December 2026, Jamal: "ensure there are app help guides for all Quill apps").
# One gathering of quillforall.org holds the help of six apps from one publisher, Community Access. Each app's pages
# are named for it -- docs/radio-userguide.html, docs/quillscan-keyboard-reference.html, weather/ -- so each guide
# takes its own pages by name and leaves the others to their guides; QUILL itself, the writing studio, takes every
# page no other app claims, with the questions page and the tutorials. Each app stands alone, so each is a volume of
# its own, and every preamble names its siblings. September's guide held QUILL and Quill Radio together; Quill Radio
# now has its own.
# ELEVEN, NOT SIX (10 December 2026, second gathering read). The gathering showed five more apps with guides of their
# own -- QUILL Cast, a podcast player; QUILL Transcribe, dictation into any program; QUILL Studio, audio production;
# the QUILL Media Player; and Quill Inkwell, abbreviation expansion -- and QUILL Lite's chapters named lite-guide,
# which had fallen to QUILL. QUILL's own guide had 1.16 million words. Left out of every guide now: the archived beta
# release notes, the appendix listing every emoji, the design notes for developers, the code of conduct, and the
# QUILL Cast audio course's 55 episode transcripts -- an audio show, which belongs with the podcasts, not the help.
# The GitHub and WordPress workbench guides are QUILL's own features and stay in QUILL; Lite's GitHub chapters go to
# QUILL Lite.
# THIRTEEN, AND THE PROJECT'S OWN PAGES OUT (11 December 2026, the second gathering read page by page). Two more apps
# have guides of their own: Quill GitHub, the GitHub Workbench as an app, and QuillPress, the WordPress Workbench as an
# app. Each takes its full manual -- the GitHub guide's chapters and the GitHub Workbench reference, the WordPress and
# forms guide's chapters -- which had sat in QUILL's guide; QUILL's preamble names them, and its own tutorials on GitHub
# stay with it. The product pages without a trailing slash, scan.html and weather.html, now go to their apps, not
# QUILL. Left out as well: the maintainers' and code-of-conduct pages, the dictation benchmark and evidence pages, a
# live-test log, the accessibility testing and progress notes, and the 0.x release notes.
# PERSPECTIVE MEETINGS IS NOT QUILL (30 December 2026): its pages now sit on quillforall.org too, and QUILL takes every page
# no other app claims. Its guide is made from its GitHub user guide, by blindApps.tsv, so its pages here are left out.
sQuillLeftOut = r"(quillforall\.org_(perspective-)?meetings|_docs_(perspective-)?meetings[-_]|news_[^/]*perspective-meetings|quillin-wizard|-prd|contributing|governance|code_of_conduct|code-of-conduct|maintainers|archived_|every-emoji|design-notes-for-developers|_podcast_|feed\.xml|picks_|benchmark|dictation-evidence|live-test|accessibility-testing|accessibility-progress|_release0\.)"
# WHAT THE 31 DECEMBER GATHERING SHOWED (31 December 2026). QUILL Tasks, a new app in preview, had its user guide, its
# three lessons and its release notes in QUILL's guide; it has a guide of its own. Product pages (cast.html, inkwell.html,
# player.html), Quill Radio's and QUILL Player's what's-new pages, and news about one app now go to their app. Tutorials
# 9, 10 and 11 teach Quill Radio, QUILL Cast and Quill GitHub, so each goes to its app; the rest teach QUILL. The site
# stopped linking the QuillPress manual, the GitHub Workbench reference and QUILL's dictation and voice references, though
# the project keeps them current in its repository, so QuillPress fell from 52,000 words to 2,800; they are gathered there.
dQuillPages = {
    "tasks": r"(?i)(quilltasks|_docs_guide_tasks-guide)",
    "lite": r"(?i)(quilllite|lite-guide|lite-github-guide)",
    "cast": r"(?i)(_docs_cast-|quillforall\.org_cast\.html|_tutorials_10-podcasts)",
    "transcribe": r"(?i)_docs_transcribe-",
    "studio": r"(?i)_docs_studio-",
    "player": r"(?i)(_docs_player-|quillforall\.org_player\.html|_whats-new-player)",
    "inkwell": r"(?i)(_docs_inkwell-|quillforall\.org_inkwell(_|\.html))",
    "radio": r"(?i)(quillforall\.org_radio\.html|_docs_radio-|_whats-new-radio|_tutorials_09-internet-radio)",
    "weather": r"(?i)(quillforall\.org_weather(_|\.html)|_docs_weather-|_news_[0-9-]+weather)",
    "scan": r"(?i)(quillforall\.org_scan(_|\.html)|quillscan|_news_[0-9-]+quill-scan)",
    "github": r"(?i)(quillgithub|_docs_github-guide_github-guide|_docs_github-guide\.html|workbench-reference|_tutorials_11-practise-github)",
    "press": r"(?i)(quillpress|wordpress-and-forms)",
    "converter": r"(?i)converter",
    # QUILLVILLE (30 December 2026), the app that finds, installs and updates the family.
    "ville": r"(?i)(quillforall\.org_quillville(_|\.html)|_docs_quillville-|_news_[0-9-]+(welcome-to-)?quillville|quill-family-startup)",
}
lQuillGroups = [
    (r"(?i)(tutorial|lesson|step-by-step|podcast|walkthrough|_docs_guide_tasks-guide)", "Tutorials and lessons"),
    (r"(?i)(keyboard|shortcut|key-card|key card)", "Keyboard reference"),
    # A BOOK'S CHAPTERS ARE ITS USER GUIDE (11 December 2026): the QUILL guide, the GitHub guide and the WordPress and
    # forms guide come as numbered chapters whose names say "chapter" or the book, not "user guide", and fell to
    # Overview, or to Questions when a chapter's title said security.
    (r"(?i)(chapter|quill-guide|lite-guide|github-guide|wordpress-forms)", "User guide"),
    (r"(?i)(ai-guide|responsible-ai|dictation)", "AI help and dictation"),
    (r"(?i)(release|changelog|announcement|what.s new)", "Release notes and changes"),
    (r"(?i)(faq|privacy|security|compare)", "Questions, privacy and security"),
    (r"(?i)(userguide|user guide|guide)", "User guide"),
]

def readQuillApp(sFolder, sKey, sProduct):
    """One Quill app's pages from the family's gathering: its own by name, or, for QUILL itself, every page no other
    app claims."""
    if sKey == "quill":
        sSkip = "|".join(dQuillPages.values())
    else:
        sSkip = r"^(?!.*" + dQuillPages[sKey].replace("(?i)", "") + ")"
    lArticles = readSitePages(sFolder, sProduct, [(r, g) for r, g in lQuillGroups], "Overview",
                              r"(?i)(" + sSkip.replace("(?i)", "") + r")|" + sQuillLeftOut)
    # The same words under two titles, such as the privacy statement at two addresses, are kept once.
    lOnce, setBodies = [], set()
    for sCategory, sTitle, lBody in lArticles:
        sBody = " ".join(" ".join(lBody).split())
        if sBody in setBodies: continue
        setBodies.add(sBody)
        lOnce.append((sCategory, sTitle, lBody))
    if len(lOnce) < len(lArticles): logging.info("%s: %d articles repeated another word for word and were left out", sProduct, len(lArticles) - len(lOnce))
    return lOnce

def readQuill(sFolder): return readQuillApp(sFolder, "quill", "QUILL")
def readQuillLite(sFolder): return readQuillApp(sFolder, "lite", "QUILL Lite")
def readQuillRadio(sFolder): return readQuillApp(sFolder, "radio", "Quill Radio")
def readQuillWeather(sFolder): return readQuillApp(sFolder, "weather", "Quill Weather")
def readQuillScan(sFolder): return readQuillApp(sFolder, "scan", "QUILL Scan")
def readQuillConverter(sFolder): return readQuillApp(sFolder, "converter", "Quill Converter")
def readQuillCast(sFolder): return readQuillApp(sFolder, "cast", "QUILL Cast")
def readQuillTranscribe(sFolder): return readQuillApp(sFolder, "transcribe", "QUILL Transcribe")
def readQuillStudio(sFolder): return readQuillApp(sFolder, "studio", "QUILL Studio")
def readQuillPlayer(sFolder): return readQuillApp(sFolder, "player", "QUILL Media Player")
def readQuillInkwell(sFolder): return readQuillApp(sFolder, "inkwell", "Quill Inkwell")
def readQuillGitHub(sFolder): return readQuillApp(sFolder, "github", "Quill GitHub")
def readQuillPress(sFolder): return readQuillApp(sFolder, "press", "QuillPress")
def readQuillTasks(sFolder): return readQuillApp(sFolder, "tasks", "QUILL Tasks")
def readQuillVille(sFolder): return readQuillApp(sFolder, "ville", "QuillVille")


def readLetos(sFolder):
    """Letos, formerly SQLiteStudio: its GitHub wiki, without the pages on building, translating and contributing."""
    return readSitePages(sFolder, "Letos", [
        (r"(?i)(user.?manual|getting.?started|first|install|portable|faq|configuration)", "Getting started"),
        (r"(?i)(sql|function|collation|snippet|editor|query|ddl|formatter)", "SQL and its editor"),
        (r"(?i)(populat|import|export|data|grid|form)", "Data: browsing, editing, importing and exporting"),
        (r"(?i)(erd|diagram|table|index|trigger|view|schema)", "Tables, views and diagrams"),
        (r"(?i)(plugin|extension|script|tcl|python|command.?line|cli)", "Plugins, scripts and the command line"),
        ], "Other pages", r"(?i)(compil|contribut|translat|donat|developer|coding|build|release|changelog|_sidebar|_footer)")


def readDbBrowser(sFolder):
    """DB Browser for SQLite: its GitHub wiki, the users' pages; the pages on building it, releasing it, translating
    it and its nightly builds are its developers', and are left out."""
    return readSitePages(sFolder, "DB Browser for SQLite", [
        (r"(?i)(home|getting.?started|faq|install|portable|settings|preferences)", "Getting started"),
        (r"(?i)(keyboard|shortcut)", "Keyboard shortcuts"),
        (r"(?i)(browse|data|filter|edit|import|export|csv|plot)", "Browsing and editing data"),
        (r"(?i)(sql|query|execute|pragma)", "SQL and settings of the database"),
        (r"(?i)(encrypt|sqlcipher|extension|project)", "Encryption, extensions and project files"),
        ], "Other pages", r"(?i)(build|nightly|release|merging|translat|source.?code|github.?action|win64|macos|setting.?up|_sidebar|_footer)")


def readDbeaver(sFolder):
    """DBeaver Community's documentation, the current release only. Pages about DBeaver's paid editions, its cloud
    service and its team server are left out, since the guide is for the free desktop edition."""
    return readSitePages(sFolder, "DBeaver", [
        (r"(?i)(accessib|shortcut|keyboard|hotkey)", "Accessibility and keyboard"),
        (r"(?i)(install|getting.?started|basic|first|ui|interface|workspace|preferences|settings|theme|update|license|faq)", "Getting started and settings"),
        (r"(?i)(connect|driver|jdbc|ssh|ssl|proxy|network|authenticat|odbc|sqlite|postgres|mysql|oracle|sql.?server|mongo|redis)", "Connections and drivers"),
        (r"(?i)(sql.?editor|sql.?script|sql.?template|autocomplet|execut|query|explain|parameter|variable|console|format)", "The SQL editor"),
        (r"(?i)(data.?editor|result|grid|record|filter|value|panel|view.?data|edit.?data|spreadsheet)", "Viewing and editing data"),
        (r"(?i)(navigator|object|table|column|view|index|constraint|trigger|schema|ddl|compare|metadata)", "Database objects"),
        (r"(?i)(er.?diagram|diagram|erd)", "Diagrams"),
        (r"(?i)(transfer|import|export|migrat|backup|restore|dump|csv|xlsx|json)", "Moving data: import, export and backup"),
        (r"(?i)(task|schedul|project|bookmark|git|version)", "Tasks and projects"),
        (r"(?i)(\bai\b|ai.?assistant|ai-|chat|copilot|openai|smart)", "AI features"),
        ], "Other pages", r"(?i)(enterprise|ultimate|team.?edition|cloudbeaver|cloud.?explorer|pricing|purchase|subscription|release.?notes|_sidebar)")


def readNotepadPlusPlus(sFolder):
    """THE NOTEPAD++ USER MANUAL, at npp-user-manual.org, a page a section (5 December 2026). The guide of 30 July lost
    its inline code -- "Find Next (`F3`)" read "Find Next (0)" -- so it is built again here, through toMarkdown, which
    keeps code. The manual's text is the page's article, else its main region; the site's menu is left behind. Pages
    are grouped by what they are for, from their addresses."""
    dGroups = [
        (r"getting-started|upgrading|user-interface|views|session|files|history|license|certs", "Getting started and working with files"),
        (r"editing|searching|encoding|binary-translation|ghost-typing", "Editing and searching"),
        (r"preferences|config-files|themes|shell-extension", "Settings and customising"),
        (r"programing-languages|function-list|auto-completion|user-defined-language|udl", "Programming languages"),
        (r"macros|run-menu|plugins|plugin-communication|command-prompt", "Macros, plugins and the command line"),
    ]
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith((".html", ".htm")): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)).rstrip("#¶").strip() if oTitle else ""
        if not sTitle:
            oPageTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
            sTitle = re.sub(r"\s*[|:-]\s*Notepad\+\+.*$", "", stripTags(oPageTitle.group(1))).strip() if oPageTitle else ""
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r"<article[^>]*>", "article")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main")
                 or findBalanced(sMarkup, r'<div[^>]*(id|class)="[^"]*(body-inner|content|markdown)', "div"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        sCategory = next((sGroup for sRule, sGroup in dGroups if re.search(sRule, sName)), "Other pages")
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readTypora(sFolder):
    """Typora's support site groups its pages by the first path segment."""
    def category(sName):
        if "Markdown-Reference" in sName: return "The Markdown reference"
        if re.search(r"(?i)(export|print|pdf)", sName): return "Exporting and printing"
        if re.search(r"(?i)(theme|style|css|appearance)", sName): return "Themes and appearance"
        if re.search(r"(?i)(image|diagram|math|table)", sName): return "Images, diagrams and tables"
        if re.search(r"(?i)(licen|purchase|activat|account)", sName): return "Licence and activation"
        return "Using Typora"
    return readSimplePages(sFolder, "Typora", category)


def readZettlr(sFolder):
    """Zettlr's documentation groups itself by the section in its address."""
    def category(sName):
        oSection = re.search(r"docs\.zettlr\.com_en_([a-z-]+)_", sName)
        if not oSection: return "Zettlr"
        return oSection.group(1).replace("-", " ").capitalize()
    return readSimplePages(sFolder, "Zettlr", category)


def readTexLive(sFolder):
    """TeX Live's pages are plain HTML with no headings at all, so the title
    comes from the page's own title element."""
    return readSimplePages(sFolder, "TeX Live")


def readJupyter(sFolder):
    """Jupyter's documentation, minus the parts about the Jupyter project itself,
    which the fence now refuses: what is left is installing, running and using
    notebooks. Published with Sphinx, so the body is the article region and the
    title is its h1 with the anchor mark stripped."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sBody = (findBalanced(sMarkup, r'<article[^>]*class="[^"]*bd-article', "article")
                 or findBalanced(sMarkup, r"<article[^>]*>", "article")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not oTitle or not sBody: continue
        sTitle = stripTags(oTitle.group(1)).rstrip("#¶").strip()
        if not sTitle: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 30: continue
        sCategory = "Using Jupyter"
        if "_install" in sName: sCategory = "Installing Jupyter"
        elif "_start" in sName: sCategory = "Getting started"
        elif "_running" in sName: sCategory = "Running a notebook server"
        elif "_reference" in sName: sCategory = "Reference"
        elif "_glossary" in sName: sCategory = "Reference"
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readCalibre(sFolder):
    """Calibre's manual, minus its source-code listings and its translated
    editions, which the fence now refuses but this harvest still contains."""
    lArticles = readSphinxManual(sFolder, "The calibre manual",
                                 r"(_modules|/(zh|et|pt|de|fr|es|it|ja|ru)_|calibre-ebook\.com_(zh|et|pt|de|fr|es|it|ja|ru)_)")
    return lArticles


def readMiktex(sFolder):
    """MiKTeX publishes short answers under two headings — its FAQ and its
    how-to pages — and a manual on a second host. The address says which."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r"<main[^>]*>", "main")
                 or findBalanced(sMarkup, r'<div[^>]*class="[^"]*content', "div")
                 or sMarkup[oTitle.end():])
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 20: continue
        sCategory = "About MiKTeX"
        if "_faq_" in sName: sCategory = "Frequently asked questions"
        elif "_howto_" in sName: sCategory = "How to"
        elif "docs.miktex.org" in sName: sCategory = "The MiKTeX manual"
        elif "_kb_" in sName: sCategory = "Knowledge base"
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readTodoist(sFolder):
    """Todoist's help articles: the title is the h1, the body is what follows it,
    and the category is the LAST crumb of the trail printed above the heading —
    "Reminders & Notifications" rather than the broad "Features"."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_help_articles_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        sCategory = sMiscellaneous
        oTrail = re.search(r'(?is)<nav[^>]*aria-label="Breadcrumb"[^>]*>(.*?)</nav>', sMarkup)
        if oTrail:
            lCrumbs = [stripTags(sCrumb) for sCrumb in re.findall(r"(?is)<a[^>]*>(.*?)</a>", oTrail.group(1))]
            lCrumbs = [sCrumb for sCrumb in lCrumbs if sCrumb]
            if lCrumbs: sCategory = lCrumbs[-1]
        lBody = toMarkdown(sMarkup[oTitle.end():], 0)
        if len(" ".join(lBody).split()) < 25: continue
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readMicrosoftToDo(sFolder):
    """Microsoft's support articles: the body is the main region and the title is
    its h1. Microsoft prints no trail, so the category is taken from the left-hand
    navigation heading the page belongs to, and where that is absent the article
    goes under the product's own name."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sBody = findBalanced(sMarkup, r'<main[^>]*id="supMainContent"', "main") or findBalanced(sMarkup, r"<main[^>]*>", "main")
        if not oTitle or not sBody: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 25: continue
        lArticles.append(("Microsoft To Do", sTitle, lBody))
    return lArticles


def readInternetArchive(sFolder):
    """The Internet Archive's help site is WordPress: an article is a page under
    /help/, its title is the h1 in the hero band, and its body is the section
    beneath. Two kinds of file in the harvest are NOT articles and are skipped
    here — the site's own programming interface (wp-json) and the comment feeds,
    which the fence should have refused before they were ever fetched."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        if "wp-json" in sName or sName.endswith("_feed.html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        if not sTitle: continue
        sBody = findBalanced(sMarkup, r'<section[^>]*class="section"', "section") or findBalanced(sMarkup, r"<body[^>]*>", "body")
        if not sBody: continue
        # The page prints its own trail, and the LAST category crumb is the useful
        # one: "Reporting problems or errors" rather than the broad "Archive.org".
        # Reading the category from the FILE NAME instead put 124 of 159 articles
        # in one bucket.
        sCategory = sMiscellaneous
        oTrail = re.search(r'(?is)<nav[^>]*class="breadcrumb[^"]*"[^>]*>(.*?)</nav>', sMarkup)
        if oTrail:
            lCrumbs = [stripTags(sCrumb) for sUrl, sCrumb in
                       re.findall(r'(?is)<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', oTrail.group(1))
                       if "/help/category/" in sUrl]
            if lCrumbs: sCategory = lCrumbs[-1]
        elif re.search(r"_help_category_", sName):
            sCategory = re.search(r"_help_category_([a-z0-9-]+)", sName).group(1).replace("-", " ").title()
        lArticles.append((sCategory, sTitle, toMarkdown(sBody, 0)))
    return lArticles


def readTMobile(sFolder):
    """T-Mobile puts the article's title and its trail inside the ATTRIBUTES of a
    custom element rather than in the page's text: heading-label carries the
    title and accent-label carries the breadcrumb as escaped markup. So the
    title is read from there rather than from an h1, of which these pages have
    none at all."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        # The attribute values hold escaped markup, ">" included, so the element
        # cannot be matched by stopping at the first ">": it is matched to its
        # own closing tag instead.
        oStack = re.search(r"(?is)<title-stack\b(.*?)</title-stack>", sMarkup)
        if not oStack: continue
        sAttributes = html.unescape(oStack.group(1))
        oHeading = re.search(r'(?is)heading-label="([^"]*)"', sAttributes)
        sTitle = stripTags(oHeading.group(1)) if oHeading else ""
        # The crumbs are inside SINGLE-quoted attributes within a double-quoted
        # one, so stripTags leaves the tail of the enclosing tag behind: a
        # category arrived as "Account'> Account". Only the visible text is kept.
        lCrumbs = [stripTags(sCrumb).split(">")[-1].strip()
                   for sCrumb in re.findall(r"(?is)<a[^>]*>(.*?)</a>", sAttributes)]
        lCrumbs = [sCrumb for sCrumb in lCrumbs if sCrumb and sCrumb.lower() != "support"]
        sCategory = lCrumbs[-1] if lCrumbs else sMiscellaneous
        sBody = findBalanced(sMarkup, r'<div[^>]*class="[^"]*page_content', "div") or findBalanced(sMarkup, r"<main[^>]*>", "main")
        if not sBody or not sTitle: continue
        lArticles.append((sCategory, sTitle, toMarkdown(sBody, 0)))
    return lArticles


def readAtt(sFolder):
    """AT&T's support articles: the body is the main article container, the title
    is its h1, and the category is the last crumb of the trail AT&T prints above
    it — Wireless, Internet, TV and so on, which are the publisher's own."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*SupportArticleContainer_mainArticle', "div")
                 or findBalanced(sMarkup, r'<div[^>]*class="[^"]*SupportArticleContainer_articleContainer', "div"))
        if not sBody or not sTitle: continue
        oTrail = re.search(r'(?is)<ol[^>]*aria-label="Breadcrumb"[^>]*>(.*?)</ol>', sMarkup)
        lCrumbs = [stripTags(sCrumb) for sCrumb in re.findall(r"(?is)<a[^>]*>(.*?)</a>", oTrail.group(1))] if oTrail else []
        lCrumbs = [sCrumb for sCrumb in lCrumbs if sCrumb and sCrumb.lower() not in ("home", "support")]
        sCategory = lCrumbs[-1] if lCrumbs else sMiscellaneous
        lArticles.append((sCategory, sTitle, toMarkdown(sBody, 0)))
    return lArticles


def readFreedomScientific(sFolder):
    """Freedom Scientific publishes in four shapes on two hosts, and each needs
    its own container: Surf's Up and the teachers' lessons are plain old pages
    whose body is a content div; the support and product pages are a modern
    template whose body is the site-content region.

    The category is taken from the address, because that is where this publisher
    puts the subject: /SurfsUp/ is the web-navigation course, /teachers/lessons/
    is the teaching course, /Services/ and /training/ are the training and
    certification pages, and so on."""
    dNames = {"surfsup": "Surf's Up — browsing the web with JAWS",
              "teachers": "Lessons for teachers",
              "services": "Training and certification",
              "training": "Training resources",
              "accessibilitytraining": "Accessibility training",
              "webinars": "Webinars",
              "products": "Products",
              "about": "About Freedom Scientific",
              "support": "Support",
              "forms": "Forms and requests",
              "visionloss": "Living with vision loss"}
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith((".html", ".htm")): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        # MANY OF THE LESSON PAGES ARE TRANSCRIPTS WITH NO HEADING AT ALL: their
        # title is in the title element and their body is the whole page. Reading
        # only h1 threw away 139 of the 143 teaching pages.
        if not sTitle:
            oPageTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
            sTitle = stripTags(oPageTitle.group(1)) if oPageTitle else ""
            sTitle = re.sub(r"\s*[|-]\s*Freedom Scientific.*$", "", sTitle).strip()
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r'<div[^>]*id="content"', "div")
                 or findBalanced(sMarkup, r'<div[^>]*class="[^"]*site-content', "div")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main")
                 or findBalanced(sMarkup, r"<body[^>]*>", "body"))
        if not sBody: continue
        sCategory = sMiscellaneous
        for sKey, sLabel in dNames.items():
            if re.search(r"[_/.]" + sKey, sName, re.I): 
                sCategory = sLabel
                break
        lArticles.append((sCategory, sTitle, toMarkdown(sBody, 0)))
    return lArticles


def readFreshdeskDesk(sFolder, lSiteNames):
    """A Freshdesk help desk (Sword and Scale, TripIt), the same shape as Slate's and
    Nature's: the first heading on the page may be the site's name rather than the
    article's, so lSiteNames (lowercase) are passed over, and the folder the article
    sits in is its category. A folder of many pages (/page/2) lists its articles on
    each, under the same folder name."""
    dFolders = {}
    for sName in sorted(os.listdir(sFolder)):
        if "_solutions_folders_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        if not oTitle: continue
        sFolderName = html.unescape(oTitle.group(1)).split(":")[0].strip()
        for oLink in re.finditer(r'href="([^"]*/solutions/articles/(\d+)[^"]*)"', sMarkup):
            dFolders[oLink.group(2)] = sFolderName
    lArticles = []
    setSeen = set()
    for sName in sorted(os.listdir(sFolder)):
        if "_solutions_articles_" not in sName or not sName.endswith(".html") or "_thumbs_" in sName: continue
        sMarkup = readText(os.path.join(sFolder, sName))
        lTitles = [stripTags(s) for s in re.findall(r"(?is)<h[12][^>]*>(.*?)</h[12]>", sMarkup)]
        lTitles = [re.sub(r"\s*Print\s*$", "", s).strip() for s in lTitles]
        lTitles = [s for s in lTitles if s and s.lower() not in ["support"] + list(lSiteNames)]
        # FRESHWORKS' NEWER THEME (TripIt, 18 December 2026): search-widget headings (Recent Searches, Popular Articles)
        # come before the article's own, which is an h1 of class fw-page-title, and the body is the fw-content
        # single-article division rather than article-body. The marked title wins when there is one.
        oPageTitle = re.search(r'(?is)<h1[^>]*class="[^"]*fw-page-title[^"]*"[^>]*>(.*?)</h1>', sMarkup)
        if oPageTitle: lTitles = [stripTags(oPageTitle.group(1)).strip()] + lTitles
        if not lTitles: continue
        oId = re.search(r"_articles_(\d+)", sName)
        # ONE ARTICLE, ONE SECTION: the same article is saved under more than one address (with and without its name,
        # with a locale field), so each article id is read once.
        if oId and oId.group(1) in setSeen: continue
        if oId: setSeen.add(oId.group(1))
        sCategory = dFolders.get(oId.group(1) if oId else "", sMiscellaneous)
        sBody = findBalanced(sMarkup, r'<[a-z]+[^>]*id="article-body"', "div") or findBalanced(sMarkup, r"<article[^>]*>", "article") \
            or findBalanced(sMarkup, r'<div[^>]*class="[^"]*fw-content--single-article[^"]*"', "div")
        if not sBody: continue
        lArticles.append((sCategory, lTitles[0], toMarkdown(sBody, 0)))
    return lArticles



def readSwordAndScale(sFolder):
    """Sword and Scale's Freshdesk help desk; see readFreshdeskDesk."""
    return readFreshdeskDesk(sFolder, ["sword and scale"])


def readTripIt(sFolder):
    """TRIPIT (18 December 2026, Jamal's request): its Freshdesk help centre, help.tripit.com, each article under the
    folder that lists it -- Travel Itinerary, TripIt Pro, TripIt Apps, Inbox Sync and the rest."""
    return readFreshdeskDesk(sFolder, ["tripit", "tripit help center", "tripit support"])

def readRiskShow(sFolder):
    """RISK! publishes no help centre. What it does publish for a listener is a
    contact page saying how to pitch a story and where to find the community, and
    a support page saying how to donate. Those are the two pages read here; the
    page titled "Help!" is an episode catalogue marked under construction and is
    left out, as is the About page, which is about the show rather than for the
    listener."""
    lArticles = []
    for sName, sCategory, sPattern in [("www.risk-show.com_contactus.html", "Taking part and getting in touch", "5"),
                                       ("www.risk-show.com_support.html", "Supporting the show", "2")]:
        sPath = os.path.join(sFolder, sName)
        if not os.path.isfile(sPath): continue
        sMarkup = readText(sPath)
        dManifest = readManifest(sFolder)
        sMarkup = absolutize(sMarkup, dManifest.get(sName, "https://www.risk-show.com/"))
        lTokens = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
                   for oMatch in re.finditer(r"(?is)<h" + sPattern + r"[^>]*>(.*?)</h" + sPattern + ">", sMarkup)]
        for iIndex, (iStart, iAfter, sTitle) in enumerate(lTokens):
            iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sMarkup)
            if not sTitle: continue
            if re.match(r"(?i)^(the risk! newsletter|post navigation)$", sTitle): continue
            lBody = toMarkdown(sMarkup[iAfter:iEnd], 0)
            if len(" ".join(lBody).split()) < 15: continue
            lArticles.append((sCategory, sTitle.rstrip("…").strip(), lBody))
    return lArticles


def readAtlassian(sFolder):
    """Atlassian's documentation: the article is the topic container marked as the
    main content, its title is the page's h1, and its category is the last crumb
    of the breadcrumb trail — "Create and edit content", "Manage space roles" and
    so on, which are the publisher's own groupings."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if "_docs_" not in sName or not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sBody = findBalanced(sMarkup, r'<article[^>]*id="maincontent"', "article")
        if not oTitle or not sBody: continue
        oTrail = re.search(r'(?is)<nav aria-label="Breadcrumbs".*?</nav>', sMarkup)
        lCrumbs = [stripTags(sCrumb) for sCrumb in re.findall(r"(?is)<li[^>]*>(.*?)</li>", oTrail.group(0))] if oTrail else []
        lCrumbs = [sCrumb for sCrumb in lCrumbs if sCrumb]
        sCategory = lCrumbs[-1] if lCrumbs else sMiscellaneous
        sTitle = stripTags(oTitle.group(1))
        # A few pages never close their heading, so the "title" swallows the whole
        # article. A title that long is not a title: fall back to the page's own
        # title element, and say so in the log rather than shipping a heading
        # hundreds of words long.
        if len(sTitle) > 200:
            oPageTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
            sPageTitle = stripTags(oPageTitle.group(1)).split("|")[0].strip() if oPageTitle else ""
            logging.warning("heading ran to %d characters in %s; using the page title '%s' instead",
                            len(sTitle), sName[:60], sPageTitle[:60])
            sTitle = sPageTitle
        if not sTitle: continue
        lArticles.append((sCategory, sTitle, toMarkdown(sBody, 0)))
    return lArticles


def readMoth(sFolder):
    """The Moth publishes its answers as an accordion: an h2 names a group, and
    each question is the button that opens its own panel. The panel that follows
    the button is the answer."""
    sPath = os.path.join(sFolder, "www.themoth.org_about_faq.html")
    if not os.path.isfile(sPath): return []
    sMarkup = readText(sPath)
    lTokens = sorted([(oMatch.start(), "category", stripTags(oMatch.group(1)))
                      for oMatch in re.finditer(r"(?is)<h2[^>]*>(.*?)</h2>", sMarkup)] +
                     [(oMatch.start(), "question", stripTags(oMatch.group(2)))
                      for oMatch in re.finditer(r'(?is)<button[^>]*id="accordion-heading-(\d+)"[^>]*>(.*?)</button>', sMarkup)])
    lArticles = []
    sCategory = sMiscellaneous
    for iIndex, (iStart, sKind, sText) in enumerate(lTokens):
        if sKind == "category":
            if sText and sText.lower() not in ("about", "your queue", "extras"): sCategory = sText
            continue
        iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sMarkup)
        sPanel = findBalanced(sMarkup[iStart:iEnd], r'<div[^>]*id="accordion-panel-\d+"', "div")
        if not sPanel or not sText: continue
        lArticles.append((sCategory, sText, toMarkdown(sPanel, 0)))
    return lArticles


def readCrimeCon(sFolder):
    """CrimeCon publishes its FAQ twice over: as an accordion a reader clicks,
    and as structured FAQ data for search engines. The structured data is the
    better source — every question with its own answer, nothing to guess — and
    the four blocks of it match the four headings the page prints above them."""
    lNames = ["General questions", "Badge questions", "Programming questions", "Participating questions"]
    sPath = os.path.join(sFolder, "www.crimecon.com_faq.html")
    if not os.path.isfile(sPath): return []
    sMarkup = readText(sPath).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n").replace("\\/", "/")
    lArticles = []
    iBlock = 0
    for oMatch in re.finditer(r'(?is)<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', sMarkup):
        try:
            dPayload = json.loads(oMatch.group(1))
        except Exception as oError:
            logging.warning("a structured data block was not readable: %s", oError)
            continue
        if not isinstance(dPayload, dict) or dPayload.get("@type") != "FAQPage": continue
        sCategory = lNames[iBlock] if iBlock < len(lNames) else sMiscellaneous
        iBlock += 1
        for dQuestion in dPayload.get("mainEntity", []):
            sTitle = stripTags(str(dQuestion.get("name") or ""))
            sAnswer = (dQuestion.get("acceptedAnswer") or {}).get("text") or ""
            if not sTitle or not sAnswer.strip(): continue
            lArticles.append((sCategory, sTitle, toMarkdown(sAnswer, 0)))
    return lArticles


def readVogueService(sFolder):
    """Vogue's answers are published by its subscription service, in two shapes:
    an accordion whose h4 is the question and whose panel body is the answer, and
    an older page whose topics are bold lines. Error pages are skipped by title,
    since the host answers 200 even when it has nothing to give."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        sPageTitle = stripTags(oTitle.group(1)) if oTitle else ""
        if sPageTitle.lower().startswith("error"):
            logging.info("skipped an error page: %s", sName)
            continue
        sCategory = ("Vogue Digital subscriptions" if "/VO3/" in sName or "_VO3_" in sName
                     else "Vogue print subscriptions")
        lPanels = [(oMatch.start(), oMatch.end(), stripTags(oMatch.group(1)))
                   for oMatch in re.finditer(r'(?is)<h4[^>]*class="panel-title"[^>]*>(.*?)</h4>', sMarkup)]
        if lPanels:
            for iIndex, (iStart, iAfter, sQ) in enumerate(lPanels):
                iEnd = lPanels[iIndex + 1][0] if iIndex + 1 < len(lPanels) else len(sMarkup)
                if sQ: lArticles.append((sCategory, sQ, toMarkdown(sMarkup[iAfter:iEnd], 0)))
            continue
        lTokens = [(oMatch.start(), stripTags(oMatch.group(1)))
                   for oMatch in re.finditer(r"(?is)<b>(.*?)</b>", sMarkup)]
        for iIndex, (iStart, sQ) in enumerate(lTokens):
            iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sMarkup)
            if not sQ or len(sQ) > 90: continue
            if sQ.isupper(): continue
            if re.match(r"(?i)^(toll[- ]free|phone|e-?mail|fax|mail)\b", sQ): continue
            lArticles.append(("Managing your Vogue account", sQ, toMarkdown(sMarkup[iStart:iEnd], 0)))
    return lArticles


def absolutize(sMarkup, sBase):
    """Makes every link in a fragment absolute against the page it came from, and
    drops a one-time session field from it. A relative link is useless in a guide,
    and a session field changes on every visit, which would make the same guide
    look different every time it was built."""
    def rewrite(oMatch):
        sUrl = urllib.parse.urljoin(sBase, html.unescape(oMatch.group(1)))
        oParts = urllib.parse.urlsplit(sUrl)
        lKeep = [(sField, sValue) for sField, sValue in urllib.parse.parse_qsl(oParts.query)
                 if sField.lower() not in ("nonce", "lsid", "vid", "sid", "cslogin")]
        sUrl = urllib.parse.urlunsplit((oParts.scheme, oParts.netloc, oParts.path,
                                        urllib.parse.urlencode(lKeep), oParts.fragment))
        return 'href="' + sUrl + '"'
    return re.sub(r'(?i)href="([^"]+)"', rewrite, sMarkup)


def readSmithsonian(sFolder):
    """Smithsonian's subscriber service is run by a contractor: each answer sits in
    a block of its own with a bold underlined title."""
    lArticles = []
    dManifest = readManifest(sFolder)
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sMarkup = absolutize(sMarkup, dManifest.get(sName, "https://ssl.drgnetwork.com/SMT/cs/gidSMALL/"))
        if re.search(r'(?i)type="password"', sMarkup):
            logging.info("skipped a sign-in page: %s", sName)
            continue
        for oMatch in re.finditer(r'(?is)<div[^>]*id="([a-z0-9_-]+)"[^>]*>', sMarkup):
            sBlock = findBalanced(sMarkup[oMatch.start():], r"<div", "div")
            oTitle = re.search(r"(?is)<u>(.*?)</u>", sBlock[:600])
            if not oTitle: continue
            sTitle = stripTags(oTitle.group(1))
            if not sTitle: continue
            lArticles.append(("Subscriber service", sTitle, toMarkdown(sBlock, 0)))
    return lArticles


# NAMES A READER LOOKS FOR (31 December 2026). QUILL Transcribe and QUILL Player each have one page of tutorials and one
# key card, and folding put them under Miscellaneous, where nobody would look for them. These categories stay however few
# articles they hold.
sKeepCategories = r"(?i)^(tutorials?|tutorials and lessons|lessons|keyboard reference|keyboard shortcuts|user guide)$"

def foldSmallCategories(lArticles):
    """A category holding fewer than two articles is not a category, unless its name is one readers look for."""
    dCounts = {}
    for sCategory, sTitle, lBody in lArticles: dCounts[sCategory] = dCounts.get(sCategory, 0) + 1
    return [((sCategory if dCounts[sCategory] >= iMinCategory or re.search(sKeepCategories, sCategory) else sMiscellaneous), sTitle, lBody)
            for sCategory, sTitle, lBody in lArticles]


def dedupe(lArticles):
    """Keeps the fullest copy when the same title arrives twice."""
    dBest = {}
    for sCategory, sTitle, lBody in lArticles:
        sKey = (sCategory, sortKeyTitle(sTitle))
        if sKey not in dBest or len(" ".join(lBody)) > len(" ".join(dBest[sKey][2])): dBest[sKey] = (sCategory, sTitle, lBody)
    return list(dBest.values())


def disambiguate(lArticles):
    """A publisher may file one article under two categories, and both copies are
    kept so a reader browsing either category finds it. The repeated title then
    carries its category, so that no two headings — and no two anchors — are the
    same."""
    dCounts = {}
    for sCategory, sTitle, lBody in lArticles:
        sKey = sortKeyTitle(sTitle)
        dCounts.setdefault(sKey, set()).add(sCategory)
    lOut = []
    lTaken = set()
    for sCategory, sTitle, lBody in lArticles:
        if len(dCounts[sortKeyTitle(sTitle)]) > 1: sTitle = sTitle.rstrip() + " (" + sCategory + ")"
        # Last resort, so that no two headings can ever share an anchor: if the
        # category did not tell them apart, the first words of the answer do.
        if makeAnchor(sTitle) in lTaken:
            sFirst = " ".join(" ".join(lBody).split()[:6])
            sTitle = sTitle.rstrip() + " (" + sFirst + ")" if sFirst else sTitle
        lTaken.add(makeAnchor(sTitle))
        lOut.append((sCategory, sTitle, lBody))
    return lOut


# Categories that document BUILDING SOFTWARE ON a product rather than USING it.
# The line, in his words: a technically minded reader is welcome — command-line
# options, configuration files, even a code-shaped feature met in the product's
# own interface — but nothing that assumes the reader writes code against an
# interface meant for programmers. Named one by one so the decision is auditable.
dDeveloperCategories = {
    "Handshake.md": ["API"],
    "Reddit.md": ["Developer Platform & Data API Usage"],
    "Todoist.md": ["Developers"],
}


def dropDeveloperMaterial(lArticles, sOutputPath):
    """Removes the developer categories named for this guide, and says how many."""
    lNames = dDeveloperCategories.get(os.path.basename(sOutputPath), [])
    if not lNames: return lArticles
    lKept = [tArticle for tArticle in lArticles if tArticle[0].strip() not in lNames]
    logging.info("%s: %d articles left out as developer material (%s)",
                 os.path.basename(sOutputPath), len(lArticles) - len(lKept), ", ".join(lNames))
    return lKept


def uniqueSubheadings(lLines, sArticleAnchor, setArticleAnchors):
    """Gives an article's own heading an identifier of its own when Pandoc would otherwise give it an article's.

    A CONTENTS ENTRY MUST LAND ON ITS ARTICLE (version 2, 11 November 2026). GoodMaps' "Building & Destination
    Information Cards" has a heading "Favorites" of its own, and comes before the article "Favorites", so Pandoc gave
    the first one the identifier "favorites" and the contents entry jumped to the wrong place. A heading inside an
    article whose identifier an article would have is now written with an explicit one, the article's identifier
    first ("building-destination-information-cards-favorites"), which Pandoc keeps as it is."""
    lOut, iFence = [], 0
    for sLine in lLines:
        oFence = re.match(r"\s*(`{3,})", sLine)
        if oFence:
            iRun = len(oFence.group(1))
            if not iFence: iFence = iRun
            elif iRun >= iFence: iFence = 0
        oHeading = None if iFence else re.match(r"^(#{4,6}) (.+?)\s*$", sLine)
        if oHeading and makeAnchor(oHeading.group(2)) in setArticleAnchors and not oHeading.group(2).endswith("}"):
            sLine = "%s %s {#%s-%s}" % (oHeading.group(1), oHeading.group(2), sArticleAnchor, makeAnchor(oHeading.group(2)))
        lOut.append(sLine)
    return lOut


# SECRETS ARE NEVER PUBLISHED, EVEN AN EXAMPLE (1.287.1, 24 November 2026). Stripe's help shows sample keys such as
# sk_test_ followed by twenty-four letters and digits, and GitHub's push protection refused the whole push of
# Stripe.htm as holding a "Stripe Test API Secret Key", five times. A help guide needs the shape of a key, never its
# letters, so every string shaped like a secret key, token or access key is cut to its prefix with "(key left out)".
# The patterns are the well-known ones GitHub scans for: Stripe secret and restricted keys, GitHub tokens, AWS access
# keys, Slack tokens and Google API keys. A publishable Stripe key (pk_) is meant to be public and stays.
lSecretPatterns = [
    (r"\b((?:sk|rk)_(?:test|live)_)[A-Za-z0-9]{8,}", "Stripe key"),
    (r"\b(whsec_)[A-Za-z0-9]{16,}", "Stripe webhook secret"),
    (r"\b(gh[pousr]_)[A-Za-z0-9]{30,}", "GitHub token"),
    (r"\b(github_pat_)[A-Za-z0-9_]{30,}", "GitHub token"),
    (r"\b(AKIA)[0-9A-Z]{16}\b", "AWS access key"),
    (r"\b(xox[abposr]-)[A-Za-z0-9-]{10,}", "Slack token"),
    (r"\b(AIza)[0-9A-Za-z_-]{35}", "Google API key"),
]


def maskSecrets(sText):
    """Returns the text with every secret-shaped string cut to its prefix, and how many were cut."""
    iCut = 0
    for sPattern, sKind in lSecretPatterns:
        sText, iCount = re.subn(sPattern, lambda oMatch: oMatch.group(1) + "(key left out)", sText)
        iCut += iCount
    return sText, iCut


def maskSecretsInGuides(sOutput):
    """Masks secret-shaped strings in every guide already in the collection, so a guide whose harvest is gone is
    mended too; a guide changed here is newer than its page, so fixPages --changed makes its page again. Returns the
    guides changed."""
    lChanged = []
    for sName in sorted(os.listdir(sOutput)):
        if not sName.lower().endswith(".md"): continue
        sPath = os.path.join(sOutput, sName)
        try: sText = io.open(sPath, "r", encoding=sEncoding, newline="").read()
        except Exception as oError:
            logging.error("secrets: could not read %s: %s", sName, oError)
            continue
        sMasked, iCut = maskSecrets(sText)
        if not iCut: continue
        io.open(sPath, "w", encoding=sEncoding, newline="").write(sMasked)
        logging.info("secrets: %s: %d secret-shaped string%s cut to the prefix", sName, iCut, "" if iCut == 1 else "s")
        lChanged.append(sName)
    return lChanged


def noteShrinkage(sProduct, sWas, sNow):
    """Says so when a guide built again lost over a fifth of its words: the line for the console, or "" when it did not.
    WHY (31 December 2026): QuillPress went from 52,000 words to 2,800 because its site stopped linking the manual, and
    the build called it all clean. A publisher may have cut its help, so this warns and never fails a build; the log
    names each article lost, so the cause can be found."""
    iWas, iNow = len(sWas.split()), len(sNow.split())
    if iWas < 500 or iNow >= iWas * 0.8: return ""
    lsNow = set(re.findall(r"(?m)^### (.+?)\s*$", sNow))
    lsLost = [s for s in re.findall(r"(?m)^### (.+?)\s*$", sWas) if s not in lsNow]
    logging.warning("%s: smaller than the guide it replaces, %d words where there were %d; articles no longer there: %d", sProduct, iNow, iWas, len(lsLost))
    for s in lsLost: logging.info("    lost: %s", s)
    return "%s is %d%% smaller than before; the log names the articles it lost." % (sProduct, round(100 - 100.0 * iNow / iWas))


def buildGuide(sProduct, sTitle, sPreamble, lArticles, sOutputPath):
    """Writes one guide and returns its text."""
    # Disambiguate BEFORE folding small categories, not after: folding moves
    # articles into Miscellaneous, and two articles that were distinguished by
    # their categories then arrive in the same one carrying the same title.
    lArticles = foldSmallCategories(disambiguate(dedupe(dropDeveloperMaterial(
        [tArticle for tArticle in lArticles if tArticle[2]], sOutputPath))))
    dCategories = {}
    for sCategory, sArticleTitle, lBody in lArticles: dCategories.setdefault(sCategory, []).append((sArticleTitle, lBody))
    # LICENSE (HomerDev 1.48.0): the help text is the publisher's, gathered
    # unchanged; only the guide's own arrangement and wording are CC BY-SA 4.0.
    sLicense = ("The help text belongs to its publisher and is gathered here unchanged for accessible reading. "
                "This guide's own arrangement and wording are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).")
    lLines = ["---", 'title: "' + sTitle + '"', "lang: en", 'license: "CC BY-SA 4.0"',
              'license_url: "https://creativecommons.org/licenses/by-sa/4.0/"', "---", "", "# " + sTitle, "", sPreamble, "", sLicense, "",
              "## Contents", ""]
    for sCategory in sorted(dCategories, key=sortKeyCategory):
        lLines.append("- " + sCategory)
        for sArticleTitle, lBody in sorted(dCategories[sCategory], key=lambda tItem: sortKeyTitle(tItem[0])):
            lLines.append("    - [" + sArticleTitle + "](#" + makeAnchor(sArticleTitle) + ")")
    lLines.append("")
    setArticleAnchors = {makeAnchor(sArticleTitle) for sCategory in dCategories for sArticleTitle, lBody in dCategories[sCategory]}
    for sCategory in sorted(dCategories, key=sortKeyCategory):
        lLines.append("## " + sCategory)
        lLines.append("")
        for sArticleTitle, lBody in sorted(dCategories[sCategory], key=lambda tItem: sortKeyTitle(tItem[0])):
            lLines.append("### " + sArticleTitle)
            lLines.append("")
            # Some publishers repeat the title as the first line of the answer;
            # under a heading that says the same thing, it is noise to a reader
            # moving by heading.
            lClean = list(renumberHeadings(balanceFences(lBody)))
            while lClean and not lClean[0].strip(): lClean.pop(0)
            if lClean and lClean[0].strip().lower() == sArticleTitle.strip().lower(): lClean.pop(0)
            lLines.extend(uniqueSubheadings(lClean, makeAnchor(sArticleTitle), setArticleAnchors))
            lLines.append("")
    lFlat = []
    for sLine in dropLitter(lLines): lFlat.extend(sLine.replace("\r\n", "\n").split("\n"))
    sText = sNewLine.join(lFlat) + sNewLine
    sText, iSecrets = maskSecrets(sText)
    if iSecrets: logging.info("%s: %d secret-shaped string%s cut to the prefix, so no key is published", sProduct, iSecrets, "" if iSecrets == 1 else "s")
    fHandle = io.open(sOutputPath, "w", encoding=sEncoding, newline="")
    fHandle.write(sText)
    fHandle.close()
    iWords = len(sText.split())
    logging.info("%s: %d articles in %d categories, %d words, %d bytes",
                 sProduct, len(lArticles), len(dCategories), iWords, len(sText.encode("utf-8")))
    for sCategory in sorted(dCategories, key=sortKeyCategory):
        logging.info("    %s: %d", sCategory, len(dCategories[sCategory]))
    return sText


# ===== TIDY: repairs to guides already built (1 December 2026) =====
# Jamal asked that the broken links and other defects in the published guides be tidied. An audit of all 336 pages
# found no broken in-page link (fixPages already settles those; the clean-up step's "broken internal link" lines were
# the gates misjudging older guides), but it found defects a screen reader user hears, each repaired here by a named
# rule. A guide's harvest is usually gone, so the repairs work on the Markdown itself, and each is narrow enough to be
# safe without seeing the page it came from:
#   1. symbols read as structure: a line holding only #, ##, ... or only +, - or * is a publisher's symbol (Gmail's
#      Delete key is "#", Word's "plus sign" is "+"), which Markdown made an empty heading or an empty bullet. It is
#      escaped, so the symbol is read.
#   2. subheadings hidden in text: a line starting "#### " to "###### " right after a line of text, with no blank line
#      between, is printed as "#### Title" inside the paragraph. A blank line is put before it. Levels 1 to 3 are left:
#      in these guides they are usually comments inside code that lost its fence ("# Set the font path"), and a
#      category or article heading is never added by a repair, since the contents list must match.
#   3. heading levels that skip: inside an article, a subheading more than one level below the one before it is
#      raised to one level below it, as renumberHeadings does for every guide built since.
#   4. paragraphs printed twice: a paragraph of more than 60 characters identical to the one just before it goes.
#   5. feedback widgets: cleanFeedback's own rules, unchanged (TripIt still carried 816 lines of Freshdesk's widget).
#   6. garbled characters: UTF-8 read as Windows-1252 ("unitâ€™s", "90Â°", "ModÃ¨le") is turned back, and only those
#      byte patterns are touched, so "GÂR" in a pronunciation guide and Portuguese "ÇÃO" stay. A replacement character
#      between two letters ("character�s") was an apostrophe and becomes one; one between spaces ("worlds � ZoomText")
#      was a dash and becomes an en dash. Others are left: what they stood for is lost.
# Fenced and indented code is never changed, nor the front matter. Before a guide is changed its original is copied to
# notes\tidy\<version>\, and if the changed guide fails a gate it did not fail before, the original is put back and the
# log says why. A guide is tidied once per iTidyVersion (data\tidied.inix records it), and again whenever it changes.
# VERSION 2 (1 December 2026, after the first run's pages were audited on GitHub):
#   7. bold that never closes: "**dshow-config ** :" (VLC's 832 option names) has a space before its closing marks,
#      and "****Change your email****" (Pandora's headings) doubled marks, so the asterisks were read aloud. Only a
#      short run with no full stop is mended, so a footnote's "**Depends on the device." stays as it is.
#   8. the character repairs reach preformatted text too, where PDF-born manuals (HumanWare, Hartgen, the TI-84) keep
#      most of their text; quotes lost in pairs become curly quotes; a run of lost characters (a contents line's
#      leader) becomes one space; and a closing quote that lost its last byte is mended when an opening quote comes
#      before it on the line.
# VERSION 3 (1 December 2026): VLC's 832 option names were untouched by rule 7, so its Markdown must carry the marks
#   escaped (\*\*dshow-fps \*\*), which Pandoc prints as asterisks; rule 7 now mends that form too. Whatever rule 7
#   still leaves, and every empty or clipped level-six heading (Word's field-code switches), is quoted in the log as
#   it stands in the Markdown, a few lines per guide, so the next repair is written from the source, not a guess.
iTidyVersion = 4
oMojibake = re.compile("(?:â€[\u0080-¿–-›ˆ˜ŒœŠšŸŽž™ƒ]"
                       "|[ÂÃ][\u0080-¿–-›ˆ˜ŒœŠšŸŽž™ƒ€])+")


def unMojibake(oMatch):
    """One run of UTF-8 read as Windows-1252, turned back; the run unchanged when it does not turn back cleanly."""
    # Five bytes have no Windows-1252 character (0x81, 0x8D, 0x8F, 0x90, 0x9D) and arrive as themselves; the closing
    # quote's last byte is one of them, so they are put back as bytes.
    try: return b"".join(bytes([ord(c)]) if ord(c) in (0x81, 0x8D, 0x8F, 0x90, 0x9D) else c.encode("cp1252") for c in oMatch.group(0)).decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError): return oMatch.group(0)


def mendCharacters(sLine, dCounts):
    """Rules 6 and 8, the character repairs: safe in prose and in preformatted text alike."""
    if "\u00e2\u20ac" in sLine or "\u00c2" in sLine or "\u00c3" in sLine:
        sNew = oMojibake.sub(unMojibake, sLine)
        if "\u201c" in sNew: sNew = re.sub("(\u201c[^\u201d\u00e2]*?)\u00e2\u20ac\u009d?(?=[\\s\\]\\[.,;:!?)]|$)", "\\1\u201d", sNew)
        if sNew != sLine:
            dCounts["garbled characters mended"] = dCounts.get("garbled characters mended", 0) + 1
            sLine = sNew
    if "\ufffd" in sLine:
        sNew = re.sub("\ufffd{2,}", " ", sLine)
        sNew = re.sub("(?<=[A-Za-z])\ufffd(?=[A-Za-z])", "\u2019", sNew)
        sNew = re.sub("\ufffd(\\S[^\ufffd\\n]{0,118}?\\S|\\S)\ufffd", "\u201c\\1\u201d", sNew)
        sNew = re.sub("(?<= )\ufffd(?= )", "\u2013", sNew)
        if sNew != sLine:
            dCounts["lost characters guessed"] = dCounts.get("lost characters guessed", 0) + 1
            sLine = sNew
    return sLine


def mendBold(sLine, dCounts):
    """Rule 7: bold whose closing marks are spaced off, or doubled."""
    sNew = re.sub(r"\*{4}([^*\n]{1,120}?)\*{4}", r"**\1**", sLine)
    sNew = re.sub(r"\*\*([^*\s.][^*.]{0,58}?)\s+\*\*(?=[\s:;,)]|$)", r"**\1**", sNew)
    sNew = re.sub(r"(?<!\\)\\\*\\\*([^*\s.\\][^*.\\]{0,58}?)\s*\\\*\\\*(?=[\s:;,)]|$)", r"**\1**", sNew)
    if sNew != sLine: dCounts["bold mended"] = dCounts.get("bold mended", 0) + 1
    return sNew


def tidyLines(lLines, dCounts):
    """Applies the tidy rules to a guide's lines and returns the new lines; dCounts gathers how many of each."""
    lOut = []
    iFence = 0
    bFront = bool(lLines) and lLines[0].strip().lstrip("﻿") == "---"
    iFrontEnd = next((i for i in range(1, len(lLines)) if lLines[i].strip() == "---"), 0) if bFront else -1
    iLast = 3
    sLastPara = ""
    for iIndex, sLine in enumerate(lLines):
        if iIndex <= iFrontEnd:
            lOut.append(sLine)
            continue
        oFence = re.match(r"\s*(`{3,})", sLine)
        if oFence:
            iRun = len(oFence.group(1))
            if not iFence: iFence = iRun
            elif iRun >= iFence: iFence = 0
            lOut.append(sLine)
            continue
        sPrev = lOut[-1] if lOut else ""
        if iFence or (sLine.startswith("    ") and (not sPrev.strip() or sPrev.startswith("    "))):
            lOut.append(mendCharacters(sLine, dCounts))
            continue
        if re.fullmatch(r"#{1,6}|[+*-]", sLine.strip()) and sLine == sLine.lstrip():
            sLine = "".join("\\" + sCharacter for sCharacter in sLine.strip())
            dCounts["symbols escaped"] = dCounts.get("symbols escaped", 0) + 1
        # A HEADING'S PILCROW GOES (tidy version +1, 6 December 2026): MkDocs sites such as DBeaver's end each heading
        # with a permalink shown as a pilcrow, and the guide kept it ("###### macOS\u00b6"). The reader now drops the
        # link; this mends guides built before, whose harvests are deleted.
        if re.match(r"^#{1,6} ", sLine) and sLine.rstrip().endswith("\u00b6"):
            sLine = sLine.rstrip().rstrip("\u00b6").rstrip()
            dCounts["heading pilcrows removed"] = dCounts.get("heading pilcrows removed", 0) + 1
        oHeading = re.match(r"^(#{1,6}) \S", sLine)
        if oHeading:
            iLevel = len(oHeading.group(1))
            if iLevel <= 3:
                iLast = iLevel
            else:
                if sPrev.strip() and not sPrev.startswith("#"):
                    lOut.append("")
                    dCounts["hidden subheadings shown"] = dCounts.get("hidden subheadings shown", 0) + 1
                if iLevel > iLast + 1:
                    sLine = "#" * (iLast + 1) + sLine[iLevel:]
                    dCounts["heading levels mended"] = dCounts.get("heading levels mended", 0) + 1
                    iLevel = iLast + 1
                iLast = iLevel
            sLastPara = ""
            lOut.append(sLine)
            continue
        sLine = mendCharacters(sLine, dCounts)
        if "*" in sLine: sLine = mendBold(sLine, dCounts)
        if sLine.strip():
            if len(sLine.strip()) > 60 and sLine.strip() == sLastPara and not sPrev.strip():
                while lOut and not lOut[-1].strip(): lOut.pop()
                dCounts["repeated paragraphs removed"] = dCounts.get("repeated paragraphs removed", 0) + 1
                continue
            if not sPrev.strip(): sLastPara = sLine.strip()
            else: sLastPara = ""
        lOut.append(sLine)
    return lOut


def gateKinds(lFailures):
    """A gate failure reduced to its kind, so counts that change do not look like a new failure."""
    return {re.sub(r"\d+", "N", re.sub(r":.*", "", s)) for s in lFailures}


def tidyCollection(sOutput):
    """Tidies every guide at the top of the collection that this tidy version has not seen in its present state.
    Returns (guides changed, guides put back)."""
    import importlib.util
    sRecord = os.path.join(sOutput, "data", "tidied.inix")
    dDone = {}
    if os.path.isfile(sRecord):
        sSection = ""
        for sLine in readText(sRecord).splitlines():
            oSection = re.match(r"^\[(.+)\]\s*$", sLine)
            if oSection: sSection = oSection.group(1); continue
            if "=" in sLine and sSection: dDone.setdefault(sSection, {})[sLine.split("=", 1)[0].strip()] = sLine.split("=", 1)[1].strip()
    try:
        oSpec = importlib.util.spec_from_file_location("cleanFeedback", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cleanFeedback.py"))
        oFeedback = importlib.util.module_from_spec(oSpec)
        oSpec.loader.exec_module(oFeedback)
    except Exception as oError:
        logging.error("tidy: cleanFeedback could not be loaded, so feedback widgets are not swept: %s", oError)
        oFeedback = None
    lGuides = [s for s in sorted(os.listdir(sOutput), key=str.lower) if s.lower().endswith(".md") and os.path.isfile(os.path.join(sOutput, s))]
    iChanged = iRestored = iSeen = 0
    dTotals = {}
    lToDo = []
    for sName in lGuides:
        sPath = os.path.join(sOutput, sName)
        sStamp = "%d %d" % (os.path.getsize(sPath), int(os.path.getmtime(sPath)))
        dOld = dDone.get(sName, {})
        if dOld.get("version") == str(iTidyVersion) and dOld.get("stamp") == sStamp: continue
        lToDo.append(sName)
    if lToDo: print("Tidying %d guide%s..." % (len(lToDo), "" if len(lToDo) == 1 else "s"), flush=True)
    for iNumber, sName in enumerate(lToDo, 1):
        sPath = os.path.join(sOutput, sName)
        if iNumber % 25 == 0: print("  %d of %d guides tidied" % (iNumber, len(lToDo)), flush=True)
        binOld = io.open(sPath, "rb").read()
        nOldTime = os.path.getmtime(sPath)
        sOld = binOld.decode("utf-8-sig", "replace")
        if "\n## Contents" not in sOld:
            dDone[sName] = {"version": str(iTidyVersion), "stamp": "%d %d" % (os.path.getsize(sPath), int(os.path.getmtime(sPath))), "note": "not a guide"}
            continue
        iSeen += 1
        dCounts = {}
        lLines = tidyLines(sOld.split(sNewLine) if sNewLine in sOld else sOld.split("\n"), dCounts)
        if oFeedback:
            lLines, lRemoved = oFeedback.cleanLines(lLines, sName)
            if lRemoved:
                dCounts["feedback widget lines removed"] = len(lRemoved)
                for sPlatform, sLine in lRemoved[:20]: logging.info("tidy %s: feedback (%s) removed: %s", sName, sPlatform, sLine.strip()[:100])
        # SAMPLES FOR THE NEXT REPAIR (version 3): a few lines per guide, quoted exactly, that still look wrong.
        lSamples = []
        for iLine, sLine in enumerate(lLines):
            if len(lSamples) >= 4: break
            if (re.search(r"\\?\*\\?\*\S[^*]{0,58}\s\\?\*\\?\*(?=[\s:;,)]|$)", sLine)
                    or re.fullmatch(r"#{4,6}\s*|#{4,6} (?!i[A-Z])[a-z].*", sLine)):
                lSamples.append("%d: %s | next: %s" % (iLine + 1, ascii(sLine[:140]), ascii(lLines[iLine + 1][:100]) if iLine + 1 < len(lLines) else ""))
        for sSample in lSamples: logging.info("tidy %s: still to look at, line %s", sName, sSample)
        sNew = sNewLine.join(lLines)
        if sNew == sOld:
            dDone[sName] = {"version": str(iTidyVersion), "stamp": "%d %d" % (len(binOld), int(os.path.getmtime(sPath)))}
            continue
        sProduct = os.path.splitext(sName)[0]
        setBefore = gateKinds(runGates(sProduct, sPath, sOld, True))
        sBackup = os.path.join(sOutput, "notes", "tidy", str(iTidyVersion))
        os.makedirs(sBackup, exist_ok=True)
        if not os.path.isfile(os.path.join(sBackup, sName)): io.open(os.path.join(sBackup, sName), "wb").write(binOld)
        io.open(sPath, "w", encoding=sEncoding, newline="").write(sNew)
        setAfter = gateKinds(runGates(sProduct, sPath, sNew, True))
        setNew = setAfter - setBefore
        if setNew:
            io.open(sPath, "wb").write(binOld)
            os.utime(sPath, (nOldTime, nOldTime))
            iRestored += 1
            logging.warning("tidy %s: put back as it was, since the tidied guide failed a gate it had passed: %s", sName, "; ".join(sorted(setNew)))
        else:
            iChanged += 1
            logging.info("tidy %s: %s", sName, "; ".join("%s %d" % (k, v) for k, v in sorted(dCounts.items())))
            for k, v in dCounts.items(): dTotals[k] = dTotals.get(k, 0) + v
        dDone[sName] = {"version": str(iTidyVersion), "stamp": "%d %d" % (os.path.getsize(sPath), int(os.path.getmtime(sPath)))}
    lRecord = ["; tidied.inix -- written by buildGuide's tidy step: the tidy version each guide has been through, and its",
               "; size and time afterwards, so a guide is tidied again only when it or the rules change."]
    for sName in sorted(dDone, key=str.lower):
        lRecord += ["", "[%s]" % sName] + ["%s=%s" % (k, v) for k, v in dDone[sName].items()]
    os.makedirs(os.path.dirname(sRecord), exist_ok=True)
    io.open(sRecord, "w", encoding=sEncoding, newline="").write(sNewLine.join(lRecord) + sNewLine)
    if lToDo:
        logging.info("tidy: %d guides read, %d changed, %d put back; totals: %s", iSeen, iChanged, iRestored,
                     "; ".join("%s %d" % (k, v) for k, v in sorted(dTotals.items())) or "nothing to mend")
        print("Tidied %d guide%s%s." % (iChanged, "" if iChanged == 1 else "s",
              (", %d put back as they were since a repair failed a gate; the log says which" % iRestored) if iRestored else ""), flush=True)
        for k, v in sorted(dTotals.items()): print("  %s: %d" % (k, v), flush=True)
    return iChanged, iRestored


def runGates(sProduct, sPath, sText, bQuiet=False):
    """Checks one finished guide and logs every result."""
    lFailures = []
    binHead = io.open(sPath, "rb").read(3)
    if binHead != b"\xef\xbb\xbf": lFailures.append("no byte order mark")
    if b"\r\n" not in io.open(sPath, "rb").read(): lFailures.append("no Windows line endings")
    # A publisher's own examples live inside fenced blocks and may look exactly
    # like headings, contents entries or links. Every structural check below
    # reads the guide WITH THE FENCED BLOCKS REMOVED.
    # A fence CLOSES only on a run of backticks at least as long as the one that
    # opened it. A four-backtick fence exists precisely because the publisher's
    # own example contains three, and treating that inner three as a close puts
    # the rest of the article outside the block.
    lOutside, iFence = [], 0
    for sLine in sText.split(sNewLine):
        oFence = re.match(r"\s*(`{3,})", sLine)
        if oFence:
            iRun = len(oFence.group(1))
            if not iFence: iFence = iRun
            elif iRun >= iFence: iFence = 0
            continue
        if not iFence: lOutside.append(sLine)
    sBare = sNewLine.join(lOutside)
    iArticles = len(re.findall(r"^### ", sBare, re.M))
    sContents = sBare.split("## Contents", 1)[-1].split(sNewLine + "## ", 1)[0]
    iContents = len(re.findall(r"^    - \[", sContents, re.M))
    if iArticles != iContents: lFailures.append("contents lists %d entries against %d articles" % (iContents, iArticles))
    if iArticles < 3: lFailures.append("fewer than three articles")
    lBodies = [s for s in re.split(r"(?m)^### .+$", sBare)[1:]]
    lWordCounts = sorted(len(s.split()) for s in lBodies)
    iMedian = lWordCounts[len(lWordCounts) // 2] if lWordCounts else 0
    if iMedian < 25: lFailures.append("the median article holds only %d words" % iMedian)
    bInCode = False
    lBare = []
    # THE FRONT MATTER IS NOT PROSE (12 October 2026): the guide's own license_url, written by this builder since
    # 2 October, failed this gate in every guide built here. Lines before the closing "---" are left out.
    lLines = sText.split(sNewLine)
    if lLines and lLines[0].strip().lstrip("\ufeff") == "---":
        iEnd = next((i for i in range(1, len(lLines)) if lLines[i].strip() == "---"), 0)
        lLines = lLines[iEnd + 1:]
    # INDENTED CODE IS CODE TOO (1 December 2026). An address a publisher shows in an example is typed as is, and
    # toMarkdown now leaves it so; the gate reads past such lines as it reads past fenced blocks. A line is indented
    # code when it follows a blank line or another code line and is indented four spaces past where its text would
    # sit: four at the top, or eight past the dash of the list item it belongs to.
    iList, bCodeLine, bAfterBlank = -1, False, True
    for sLine in lLines:
        if sLine.strip().startswith("```"):
            bInCode = not bInCode
            continue
        if bInCode: continue
        iIndent = len(sLine) - len(sLine.lstrip(" "))
        if not sLine.strip():
            bAfterBlank = True
            continue
        bCodeLine = (bAfterBlank or bCodeLine) and iIndent >= (iList + 8 if iList >= 0 else 4)
        bAfterBlank = False
        if bCodeLine: continue
        if re.match(r"\s*([-*+]|\d+[.)])\s", sLine): iList = iIndent
        elif iIndent == 0: iList = -1
        sProse = "".join(sLine.split("`")[0::2])
        # A SETTING, NOT PROSE (kit 1.448.0, 10 December 2026): TestRail's guide failed here on one line,
        # "TESTRAIL_HOST: https://yourcompany.testrail.io" -- an environment setting from the publisher's example, typed
        # as is, whose address is a placeholder no link should open. A line that only names an upper-case setting and
        # gives it an address is configuration, read past like code.
        if re.match(r"\s*(?:[-*+]\s+)?`?[A-Z][A-Z0-9_]{2,}`?\s*[:=]\s*`?https?://\S+`?\s*$", sProse): continue
        if re.search(r"(?<![\(\[])\bhttps?://[A-Za-z0-9-]+\.[A-Za-z]{2,}", sProse) and not re.search(r"\]\(https?://", sProse): lBare.append(sProse)
    if lBare:
        lFailures.append("%d lines carry a bare address" % len(lBare))
        # THE LINE ITSELF (kit 1.444.0, 10 December 2026): TestRail's guide failed this gate on one line, and the log
        # gave only the count, so the line could not be found without the guide's Markdown. The first five are logged,
        # as getLlmsGuide already does.
        for sLine in lBare[:5]: logging.info("bare address: %s", sLine.strip()[:200])
    # AN ID A HEADING NAMES ITSELF (19 December 2026): the guides of July give each heading its own id, "### Title
    # {#title}", and link their categories, "## Topic {#cat-topic}", from the contents list. Indeed's guide, made for job
    # seekers from its July edition and now in the build's list, failed 33 links here because only article titles
    # were turned into anchors. A heading's own id counts, and so does a category's.
    lAnchors = set()
    for sHeading in re.findall(r"^#{2,3} (.+)$", sBare, re.M):
        oId = re.search(r"\s*\{#([^}\s]+)[^}]*\}\s*$", sHeading)
        lAnchors.add(oId.group(1) if oId else makeAnchor(sHeading))
    # ONLY the contents list is checked. The builder writes internal links there
    # and nowhere else, and a publisher writing about Markdown puts example
    # links in its prose — Reddit's wiki guide does exactly that.
    for oMatch in re.finditer(r"\]\(#([^\)]+)\)", sContents):
        if oMatch.group(1) not in lAnchors: lFailures.append("broken internal link: " + oMatch.group(1))
    if iFence: lFailures.append("a code fence is left open at the end of the guide")
    lTitles = re.findall(r"^### (.+)$", sBare, re.M)
    lSeenAnchors = set()
    for sHeading in lTitles:
        sAnchor = makeAnchor(sHeading)
        if sAnchor in lSeenAnchors: lFailures.append("two articles share the anchor " + sAnchor)
        lSeenAnchors.add(sAnchor)
    iLevel = 1
    for oMatch in re.finditer(r"(?m)^(#{1,6}) ", sBare):
        iThis = len(oMatch.group(1))
        if iThis > iLevel + 1: lFailures.append("heading level jumps from %d to %d" % (iLevel, iThis))
        iLevel = iThis
    # QUIET (1 December 2026): the tidy step runs the gates before and after a repair only to compare them, so its
    # results are not the guide's verdict and are not logged as errors.
    if bQuiet: return lFailures
    for sFailure in lFailures[:10]: logging.error("GATE FAILED for %s: %s", sProduct, sFailure)
    logging.info("%s gates: %d articles, median %d words, %d failures", sProduct, iArticles, iMedian, len(lFailures))
    return lFailures


# DOUG LEE'S SCRIPTED APPS (2 November 2026). Two readers for the estates makeHarvester gathered that are not
# Zendesk listings; Discord and TeamSpeak go through readZendesk.

def afterFirstHeading(sMarkup):
    """The markup after its first heading, so an article does not open with its own title a second time."""
    oHeading = re.search(r"(?is)<h[1-3][^>]*>.*?</h[1-3]>", sMarkup)
    return sMarkup[oHeading.end():] if oHeading else sMarkup


def readWireshark(sFolder):
    """The Wireshark User's Guide, chunked: one page per section. The category is the chapter or appendix, named
    from the guide's own contents page; each page's title is its section number and name."""
    dChapters = {"Preface": "Preface"}
    for sName in os.listdir(sFolder):
        if not sName.endswith("index.html"): continue
        for sHref, sText in re.findall(r'(?is)<a[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', readText(os.path.join(sFolder, sName))):
            sText = stripTags(sText).replace("\xa0", " ").strip()
            # A chapter or appendix is a contents entry with one number or letter; the preface's own numbered
            # entries come first in the list and are not chapters. The category is the name alone, so the
            # categories sort by name, as the collection's guides do, rather than 11 before 2.
            oMatch = re.match(r"^([0-9]+|[A-Z])\.\s+(.+)$", sText)
            if oMatch and not sHref.startswith("Pre"): dChapters[oMatch.group(1)] = oMatch.group(2)
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html") or sName.endswith("index.html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        sTitle = stripTags(oTitle.group(1)).replace("\xa0", " ").strip() if oTitle else ""
        if not sTitle: continue
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="(section|chapter|appendix|preface)"', "div") or "")
        if not sBody: continue
        sBody = re.sub(r'(?is)<div[^>]*class="nav(header|footer)".*?</div>', "", afterFirstHeading(sBody))
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 25: continue
        oNumber = re.match(r"^(?:Chapter\s+|Appendix\s+)?([0-9]+|[A-Z])\.", sTitle)
        sKey = oNumber.group(1) if oNumber and "_chunked_Pre" not in sName else "Preface"  # the preface numbers its sections 1 to 7 too
        lArticles.append((dChapters.get(sKey, sMiscellaneous), sTitle, lBody))
    return lArticles


def readVirtualAudioCable(sFolder):
    """The Virtual Audio Cable user manual: the article is the ContentFrame and its first h1 the title. The category
    is the manual's own contents: each page sits under the top-level entry of the contents list that links to it.
    The driver and filter API page is developer material and is left out, as the collection's rule asks."""
    # The manual's contents list is flat, one entry per page, so it offers no categories; the pages are grouped by
    # subject here, and the preamble says so.
    dGroups = {"main": "Getting started", "principles": "Getting started", "features": "Getting started",
               "sysreq": "Getting started", "install": "Getting started", "upgrade": "Getting started",
               "uninstall": "Getting started", "simple": "Using cables", "advanced": "Using cables",
               "examples": "Using cables", "howto": "Using cables", "ctlpan": "Using cables", "repeater": "Using cables",
               "configure": "Using cables", "defdev": "Using cables", "troubles": "Problems and answers",
               "faq": "Problems and answers", "dsound": "Problems and answers", "layers": "Problems and answers",
               "winbugs": "Problems and answers", "compat": "Problems and answers", "glossary": "About the product",
               "history": "About the product", "distrib": "About the product", "support": "About the product"}
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = findBalanced(sMarkup, r'<div[^>]*class="ContentFrame"', "div")
        if not sBody: continue
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sBody)
        sTitle = stripTags(oTitle.group(1)).strip() if oTitle else ""
        if not sTitle or re.search(r"\bAPI\b", sTitle): continue
        sTitle = re.sub(r"^fdu(?=[A-Z])", "", sTitle)  # a stray "fdu" before "Advanced cable usage" in the publisher's heading
        lBody = toMarkdown(afterFirstHeading(sBody), 0)
        if len(" ".join(lBody).split()) < 25: continue
        sPage = re.sub(r"^vac\.muzychenko\.net_en_manual_?", "", sName)[:-5].replace(".htm", "") or "main"
        lArticles.append((dGroups.get(sPage, sMiscellaneous), sTitle, lBody))
    return lArticles


def readThreeCx(sFolder):
    """The 3CX user manual: one page per app or feature, the article in the page's googledoc block. 3CX gives no
    groups above its pages, so they are grouped by subject, and the preamble says so."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", readText(os.path.join(sFolder, sName)))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)).strip() if oTitle else ""
        sBody = findBalanced(sMarkup, r'<div[^>]*class="[^"]*\bgoogledoc\b', "div")
        if not sTitle or not sBody: continue
        if sTitle.isupper(): sTitle = sTitle.capitalize().replace("3cx", "3CX")
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 40: continue
        sLower = sTitle.lower()
        sCategory = ("Apps and phones" if re.search(r"app|client|deskphone", sLower)
                     else "Meetings and conferencing" if re.search(r"conferenc|meet", sLower) else sMiscellaneous)
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readMicroSip(sFolder):
    """MicroSIP's two pages: the documentation, one article per section, and the questions page as one article."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", readText(os.path.join(sFolder, sName)))
        sMarkup = re.sub(r"(?is)<h1[^>]*>\s*Please allow ads.*?</h1>(\s*<p>.*?</p>)?", "", sMarkup)
        sMain = findBalanced(sMarkup, r"<main[^>]*>", "main") or ""
        if not sMain: continue
        if "faq" in sName:
            lBody = toMarkdown(afterFirstHeading(sMain), 0)
            if len(" ".join(lBody).split()) >= 40: lArticles.append((sMiscellaneous, "Frequently asked questions", lBody))
            continue
        lParts = re.split(r"(?is)(<h2[^>]*>.*?</h2>)", afterFirstHeading(sMain))
        for iIndex in range(1, len(lParts) - 1, 2):
            sTitle = stripTags(lParts[iIndex]).strip()
            lBody = toMarkdown(lParts[iIndex + 1], 0)
            if sTitle and len(" ".join(lBody).split()) >= 10: lArticles.append(("Documentation", sTitle, lBody))
    return lArticles


def readMuseScore(sFolder):
    """The MuseScore Studio 4 handbook: the article is the page's article element, and the category is the chapter
    named in the page's own breadcrumb trail."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", readText(os.path.join(sFolder, sName)))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)).strip() if oTitle else ""
        sBody = findBalanced(sMarkup, r"<article[^>]*>", "article")
        if sBody:
            sCrumbs = findBalanced(sMarkup, r'<div[^>]*block-system-breadcrumb-block', "div") or ""
            lCrumbs = [stripTags(x).strip() for x in re.findall(r"(?is)<li[^>]*>(.*?)</li>", sCrumbs)]
            lCrumbs = [x for x in lCrumbs if x and x.lower() != "home"]
            sCategory = lCrumbs[1] if len(lCrumbs) > 1 else "About the handbook"
        else:
            # THE NEW HANDBOOK (2 November 2026). Most handbook addresses now redirect to MuseScore's new handbook,
            # built with GitBook: the article is the contents block, and the chapter is the first name in the trail
            # printed above the title, after the language picker.
            sBody = findBalanced(sMarkup, r'<div[^>]*class="contents"[^>]*data-content-ref-root', "div")
            iTitle = sMarkup.find("<h1")
            sHeader = sMarkup[sMarkup.rfind("<header", 0, iTitle):iTitle] if iTitle > 0 else ""
            lCrumbs = [x.strip() for x in stripTags(re.sub(r"<[^>]+>", "|", sHeader)).split("|") if x.strip()]
            iAfter = lCrumbs.index("English (US)") + 1 if "English (US)" in lCrumbs else len(lCrumbs)
            sCategory = lCrumbs[iAfter] if iAfter < len(lCrumbs) else "About the handbook"
        if not sTitle or not sBody: continue
        sBody = re.sub(r'(?is)<(nav|ul)[^>]*class="[^"]*(book-navigation|book-traversal|links inline)[^"]*".*?</\1>', "", sBody)
        lBody = toMarkdown(afterFirstHeading(sBody), 0)
        if len(" ".join(lBody).split()) < 40: continue
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readTeamTalk(sFolder):
    """The TeamTalk 5 client manual, a Doxygen-built help: the title follows "TeamTalk Help:" in the page title and
    the article is the contents block. The index pages that only list other pages are left out."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html") or re.search(r"(doxygen_crawl|_pages)\.html$", sName): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        sTitle = re.sub(r"^TeamTalk Help:\s*", "", stripTags(oTitle.group(1)).strip()) if oTitle else ""
        sBody = findBalanced(sMarkup, r'<div[^>]*class="contents"', "div")
        if not sTitle or not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 40: continue
        lArticles.append(("TeamTalk 5 client", sTitle, lBody))
    return lArticles


def readTeamViewer(sFolder):
    """TeamViewer's knowledge base: the title is the heading marked data-kb-title and the article the block marked
    data-kb-main-content. The category is the product and the first part of the article's address, which is how
    TeamViewer files its articles; listing pages, which have no article block, are left out."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        oPath = re.search(r"knowledge-base_teamviewer-(classic|remote)_([a-z0-9-]+)_", sName)
        if not oPath: continue
        sMarkup = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", "", readText(os.path.join(sFolder, sName)))
        oTitle = re.search(r"(?is)<h[1-3][^>]*data-kb-title[^>]*>(.*?)</h[1-3]>", sMarkup)
        sBody = findBalanced(sMarkup, r"<div[^>]*data-kb-main-content", "div")
        if not oTitle or not sBody: continue
        lBody = toMarkdown(sBody, 0)
        if len(" ".join(lBody).split()) < 25: continue
        sProduct = "TeamViewer Classic" if oPath.group(1) == "classic" else "TeamViewer Remote"
        sTopic = oPath.group(2).replace("-", " ")
        sTopic = re.sub(r"\bteamviewer ai\b", "TeamViewer AI", sTopic)
        lArticles.append((sProduct + ": " + sTopic[:1].upper() + sTopic[1:], stripTags(oTitle.group(1)).strip(), lBody))
    return lArticles


# Winlink's site mixes help with news, history and stories from the field. Only help is kept: these titles are the
# news, history, stories and Spanish-language pages, set aside and counted in the log.
sWinlinkNotHelp = (r"presentation|wildfires|healthcare|alachua|\bSK\b|shakeout|kuwait|\bMARS\b|muddle|carpe|jungle|"
                   r"seven seas shack|early history|feature article|workshop update|articles and application stories|"
                   r"sistema|tutorial para|communications at sea|staying connected|21st century")


def readWinlink(sFolder):
    """Winlink Express and the Winlink help pages on winlink.org, grouped by subject, since the site files its pages
    by date rather than by topic; the preamble says so."""
    lArticles = []
    iSetAside = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = re.sub(r"(?is)<(script|style)\b.*?</\1>", "", readText(os.path.join(sFolder, sName)))
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        sTitle = re.sub(r"\s*\|\s*Winlink Global Radio Email\s*$", "", stripTags(oTitle.group(1))).strip() if oTitle else ""
        if not sTitle: continue
        if re.search(sWinlinkNotHelp, sTitle, re.I):
            iSetAside += 1
            continue
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*\bfield-name-body\b', "div")
                 or findBalanced(sMarkup, r'<div[^>]*class="region region-content"', "div"))
        if not sBody: continue
        lBody = toMarkdown(afterFirstHeading(sBody), 0)
        if len(" ".join(lBody).split()) < 30: continue
        sLower = sTitle.lower()
        if re.search(r"account|callsign|acceptlist|password|message|precedence|tactical|mail|e-mail", sLower): sCategory = "Accounts and messages"
        elif re.search(r"ft-991|icom|ardop|signalink|sound|packet|vara|rms|brick|airmail|pactor|gateway|hybrid|mesh|radio", sLower): sCategory = "Radios, modems and networks"
        elif re.search(r"express|form|template|propagation|picture|linux|scale|call sign folder", sLower): sCategory = "Winlink Express"
        else: sCategory = "Getting started and reference"
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("Winlink: %d pages of news, history, stories or Spanish-language material set aside", iSetAside)
    return lArticles



# GOODMAPS AND AI CONTENT DESCRIBER (11 November 2026).

def allBalanced(sMarkup, sPattern, sTag):
    """Every element matching sPattern, in order, brackets balanced."""
    lOut, iAt, oPattern = [], 0, re.compile(sPattern, re.I)
    while True:
        oMatch = oPattern.search(sMarkup, iAt)
        if not oMatch: return lOut
        sBlock = findBalanced(sMarkup[oMatch.start():], sPattern, sTag)
        lOut.append(sBlock)
        iAt = oMatch.start() + max(len(sBlock), 1)


def sourceOf(sFolder, sName, sMarkup, dManifest):
    """A saved page's own address: from the manifest, else from a source comment at its top."""
    if sName in dManifest: return dManifest[sName]
    oSource = re.match(r"\s*<!-- source: (\S+) -->", sMarkup)
    return oSource.group(1) if oSource else ""


def readGoodMaps(sFolder):
    """GoodMaps' HubSpot knowledge base. The article is the page's article-wrapper: its h1 is the title, its first
    h2 a one-line summary kept as an italic lead, and its rich-text fields the body. The trail above the article
    (ol.hs-kb-breadcrumbs) names the product and the section; the section is the category.

    HubSpot draws some section headings as large bold text in a div of its own ("Highlights & Specifications");
    those become real headings. Kept: the navigation app's own articles and "What is GoodMaps?". Set aside, and
    counted in the log: GoodMaps Studio, the mapping service, the lidar scanner, the client FAQ addressed to venue
    customers, and the sales page for venues -- all written for the buildings that host GoodMaps, not its users."""
    dManifest = readManifest(sFolder)
    lArticles, lSetAside = [], []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.lower().endswith((".html", ".htm")): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sWrapper = findBalanced(sMarkup, r'<div[^>]*class="[^"]*\barticle-wrapper\b', "div")
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sWrapper)
        if not oTitle: continue
        sTitle = stripTags(oTitle.group(1))
        sCrumbs = findBalanced(sMarkup, r'<ol[^>]*class="[^"]*hs-kb-breadcrumbs', "ol")
        lCrumbs = [stripTags(sCrumb) for sCrumb in re.findall(r"(?is)<li[^>]*>(.*?)</li>", sCrumbs)][1:]
        bApp = lCrumbs[:1] == ["GoodMaps Navigation App"] and "client faq" not in sTitle.lower()
        bIntro = lCrumbs[:1] == ["Products and Services"] and sTitle.lower() == "what is goodmaps?"
        if not (bApp or bIntro):
            lSetAside.append(" > ".join(lCrumbs) + ": " + sTitle)
            continue
        sCategory = lCrumbs[1] if bApp and len(lCrumbs) > 1 else "About GoodMaps"
        oLead = re.search(r"(?is)<h2[^>]*inline_text_field[^>]*>(.*?)</h2>", sWrapper)
        sLead = stripTags(oLead.group(1)) if oLead else ""
        sBody = "".join(allBalanced(sWrapper, r'<div[^>]*class="[^"]*hs_cos_wrapper_type_(?:inline_richtext_field|rich_text)\b', "div"))
        # The bold text stands alone in a div or a paragraph, sometimes after a no-break space.
        sBody = re.sub(r'(?is)<(div|p)[^>]*>(?:\s|&nbsp;)*<span[^>]*style="[^"]*(?:font-size[^"]*font-weight:\s*bold|font-weight:\s*bold[^"]*font-size)[^"]*"[^>]*>(.*?)</span>(?:\s|&nbsp;)*</\1>',
                       r"<h3>\2</h3>", sBody)
        lBody = toMarkdown(sBody, 0, sourceOf(sFolder, sName, sMarkup, dManifest))
        if len(" ".join(lBody).split()) < 20: continue
        if sLead: lBody = ["*" + sLead + ("" if sLead[-1:] in ".!?" else ".") + "*", ""] + lBody
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("GoodMaps: %d articles kept, %d set aside as written for venues", len(lArticles), len(lSetAside))
    for sSetAside in lSetAside: logging.info("    set aside: %s", sSetAside)
    return lArticles


def splitMarkdown(lLines, sMarker):
    """Splits Markdown lines at headings of one level, outside fenced code: (lead lines, [(title, lines)])."""
    lLead, lSections, iFence = [], [], 0
    for sLine in lLines:
        oFence = re.match(r"\s*(`{3,})", sLine)
        if oFence:
            iRun = len(oFence.group(1))
            if not iFence: iFence = iRun
            elif iRun >= iFence: iFence = 0
        oHeading = None if iFence else re.match(r"^" + re.escape(sMarker) + r" (.+?)\s*$", sLine)
        if oHeading: lSections.append((oHeading.group(1).strip(), []))
        elif lSections: lSections[-1][1].append(sLine)
        else: lLead.append(sLine)
    return lLead, lSections


def readHomerApp(sFolder, sApp):
    """One program of the Homer Suite, from its user guide and its questions, gathered from its public repository
    (3 December 2026). The guide's level-two parts are the categories and its level-three sections the articles; a part
    with no sections of its own is one article in the category named for the user guide. Deeper headings stay inside
    their article. The guide's contents list is left out, since the guide's own contents replace it, and so are a part
    on the license or on developing the program. Each question in the questions file is an article under Questions and
    answers, or under the question file's own part where it has parts."""
    lFiles = [s for s in sorted(os.listdir(sFolder)) if re.search(r"_jamalmazrui_" + re.escape(sApp) + r"_[a-z]+_help_", s)]
    lArticles = []
    sGuideCategory = sApp + " user guide"
    for sName in lFiles:
        bFaq = re.search(r"_help_FAQ\.md", sName) is not None
        sText = readText(os.path.join(sFolder, sName)).replace("\r\n", "\n").lstrip("\ufeff")
        sText = re.sub(r"^\s*<!-- source:.*?-->\s*\n", "", sText)
        sText = re.sub(r"(?s)^---\n.*?\n---\n", "", sText)   # front matter
        # A link written [words](<address>) is a link to Pandoc, but the gates look for ](address): the angle brackets go.
        sText = re.sub(r"\]\(<([^<>\s]+)>\)", r"](\1)", sText)
        lLines = [sLine.rstrip() for sLine in sText.split("\n")]
        while lLines and not lLines[0].strip(): lLines.pop(0)
        if lLines and lLines[0].startswith("# "): lLines.pop(0)
        lIntro, lParts = splitMarkdown(lLines, "##")
        lParts = [(t, l) for t, l in lParts if not re.match(r"(?i)^(contents|table of contents|license|licen[cs]e and|developer)", t)]
        if bFaq:
            lLoose = []
            for sPart, lBody in lParts:
                lLead, lQuestions = splitMarkdown(lBody, "###")
                if lQuestions:
                    for sQuestion, lAnswer in lQuestions: lArticles.append((sPart, sQuestion, lAnswer))
                else: lLoose.append((sPart, lBody))
            for sQuestion, lAnswer in lLoose: lArticles.append(("Questions and answers", sQuestion, lAnswer))
            continue
        if len(" ".join(lIntro).split()) >= 30: lArticles.append((sGuideCategory, "About " + sApp, lIntro))
        for sPart, lBody in lParts:
            lLead, lSections = splitMarkdown(lBody, "###")
            sPartTitle = re.sub(r"^Part \d+\s*[-\u2014:]+\s*", "", sPart).strip()
            if not lSections:
                # FileDir ends with Development Notes, a part for developers with no sections; it is left out.
                if not re.match(r"(?i)^development", sPartTitle): lArticles.append((sGuideCategory, sPartTitle, lBody))
                continue
            # A PART CALLED DEVELOPMENT (DbDo's Part 7) opens with notes for developers -- build, architecture, coding
            # style, layout, file layout -- and goes on with much a user needs: sharing a database, the templates, the
            # Help menu. The developers' sections are left out and the rest kept, under More about <app>.
            if re.match(r"(?i)^development\b", sPartTitle):
                sPartTitle = "More about " + sApp
                lSections = [(t, l) for t, l in lSections if not re.match(r"(?i)^(build|architecture|coding style|layout by code|file layout)\b", t)]
            if len(" ".join(lLead).split()) >= 30: lArticles.append((sPartTitle, sPartTitle, lLead))
            for sTitle, lSection in lSections: lArticles.append((sPartTitle, sTitle, lSection))
    logging.info("%s: %d articles from %s", sApp, len(lArticles), ", ".join(lFiles) or "no file")
    # A bare address in a Homer guide is labelled as a readme's is (5 December 2026: 2htm, extCheck and urlCheck each
    # failed their gate on one).
    return [(sCategory, sTitle, labelReadmeAddresses(lBody)) for sCategory, sTitle, lBody in lArticles]


def readDbDo(sFolder): return readHomerApp(sFolder, "DbDo")
def readEdSharp(sFolder): return readHomerApp(sFolder, "EdSharp")
def readFileDir(sFolder): return readHomerApp(sFolder, "FileDir")
def readHomerView(sFolder): return readHomerApp(sFolder, "HomerView")
# THE HOMER TOOLS (5 December 2026): seven more programs, each its own guide, read as the Homer Suite's are.
def read2htm(sFolder): return readHomerApp(sFolder, "2htm")
def readBatCon(sFolder): return readHomerApp(sFolder, "BatCon")
def readBookFido(sFolder): return readHomerApp(sFolder, "bookFido")
def readExtCheck(sFolder): return readHomerApp(sFolder, "extCheck")
def readHomerScribe(sFolder): return readHomerApp(sFolder, "HomerScribe")
def readUrlCheck(sFolder): return readHomerApp(sFolder, "urlCheck")
def readUrlFido(sFolder): return readHomerApp(sFolder, "urlFido")


# ===== BLIND APPS AND DOUG LEE'S PAGES (5 December 2026) =====
# Jamal: "please check that all blind apps have app help guides, if possible." Of the 204 apps in BlindCreations,
# about seventy small ones had no guide; each keeps its help in its GitHub readme, gathered by getBlindAppsHelp from
# the rows of blindApps.tsv, which this reader reads too (Homer DRY). Doug Lee's own pages had a guide, Ttcom.md, built
# in September by a reader no longer in the kit; it stopped short of his ham radio scripts, his NVDA add-ons and a few
# script sets, so it is gathered again with those pages as seeds and read here by readDougLee.

def readArke(sFolder):
    """ARKE (16 December 2026): Koimsurai's file manager for Windows, from the Markdown in its public repository. The
    readme's level-two parts are articles under About Arke, less those for developers and donors; each page under docs
    is a category named by its own title, its level-two parts the articles, or one article under More about Arke when
    it has no parts. A readme's title block of HTML (the logo, the name, the badges) goes; its words, if any, stay."""
    sBlob, sRaw = "https://github.com/Koimsurai/Arke/blob/main/", "https://raw.githubusercontent.com/Koimsurai/Arke/main/"
    sLeaveOut = r"(?i)^(building from source|code signing|star history|license|supporting arke|acknowledg|contribut)"
    lArticles = []
    for sName, sUrl in sorted(readManifest(sFolder).items(), key=lambda t: t[1]):
        oDoc = re.match(r"^https://raw\.githubusercontent\.com/Koimsurai/Arke/main/(README|docs/([a-z0-9-]+))\.md$", sUrl)
        sPath = os.path.join(sFolder, sName)
        if not oDoc or not os.path.isfile(sPath): continue
        sText = readText(sPath).replace("\r\n", "\n").lstrip("\ufeff")
        sText = re.sub(r"(?is)<h1\b[^>]*>.*?</h1>", "", sText)
        oTitle = re.search(r"(?m)^# (.+?)\s*$", re.sub(r"(?s)```.*?```", "", sText))
        sDocTitle = oTitle.group(1).strip() if oTitle else (oDoc.group(2) or "Arke").replace("-", " ").capitalize()
        bReadme = not oDoc.group(2)
        sFolderUrl = sBlob + ("" if bReadme else "docs/")
        lBody = readmeLines(sText, sFolderUrl, sRaw + ("" if bReadme else "docs/"))
        # Lines that were all HTML around words (a centred tagline) keep their words.
        lBody = [re.sub(r"<[^>]+>", "", s).strip() if re.match(r"^\s*<(p|div|h[2-6])\b", s, re.I) else s for s in lBody]
        lLead, lParts = splitMarkdown(lBody, "####")
        lParts = [(t, l) for t, l in lParts if not re.match(sLeaveOut, t)]
        if bReadme:
            if len(" ".join(lLead).split()) >= 8: lArticles.append(("About Arke", "What Arke is", lLead))
            for sPart, lPart in lParts: lArticles.append(("About Arke", sPart, lPart))
        elif not lParts:
            lArticles.append(("More about Arke", sDocTitle, lBody))
        else:
            if len(" ".join(lLead).split()) >= 30: lArticles.append((sDocTitle, "About " + sDocTitle[0].lower() + sDocTitle[1:], lLead))
            for sPart, lPart in lParts: lArticles.append((sDocTitle, sPart, lPart))
    return lArticles


def readBlindAppsList():
    """The rows of blindApps.tsv beside this script: (app, maker, home, source)."""
    sPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blindApps.tsv")
    lRows = []
    for sLine in readText(sPath).lstrip("﻿").replace("\r", "").split("\n")[1:]:
        lParts = sLine.split("\t")
        if len(lParts) == 4 and lParts[3].startswith("https://"): lRows.append(tuple(lParts))
    return lRows


def demoteMarkdown(lLines, iBy):
    """Every heading outside fenced code moved down iBy levels, never past six."""
    lOut, iFence = [], 0
    for sLine in lLines:
        oFence = re.match(r"\s*(`{3,}|~{3,})", sLine)
        if oFence:
            iRun = len(oFence.group(1))
            if not iFence: iFence = iRun
            elif iRun >= iFence: iFence = 0
        oHeading = None if iFence else re.match(r"^(#{1,6}) (.+?)\s*#*\s*$", sLine)
        if oHeading: sLine = "#" * min(6, len(oHeading.group(1)) + iBy) + " " + oHeading.group(2)
        lOut.append(sLine)
    return lOut


def readmeLines(sText, sBlobBase, sRawBase):
    """A GitHub readme made ready to sit inside a guide as one article. Its front matter, its own title and its
    pictures go (a badge or a screenshot says nothing to a listener); a link to a file beside it in the repository
    becomes a link to that file on GitHub, so it still works from the guide; its headings move down to sit under the
    article's level-three heading; and a heading written as underlined text becomes a real heading first."""
    sText = sText.replace("\r\n", "\n").lstrip("﻿")
    sText = re.sub(r"^\s*<!-- source:.*?-->\s*\n", "", sText)
    sText = re.sub(r"(?s)^---\n.*?\n---\n", "", sText)
    sText = re.sub(r"(?m)^(\S[^\n]*)\n=+\s*$", r"# \1", sText)
    sText = re.sub(r"(?m)^(\S[^\n]*)\n-{3,}\s*$", r"## \1", sText)
    # Pictures: a linked picture (a badge), then a bare one, then HTML picture tags.
    sText = re.sub(r"\[!\[[^\]]*\]\([^)]*\)\]\([^)]*\)", "", sText)
    sText = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", sText)
    sText = re.sub(r"!\[[^\]]*\]\[[^\]]*\]", "", sText)
    sText = re.sub(r"(?is)</?(img|picture|source)\b[^>]*>", "", sText)
    def absolute(sTarget):
        if re.match(r"(?i)^([a-z][a-z0-9+.-]*:|#|/)", sTarget): return sTarget
        sTarget = re.sub(r"^\./", "", sTarget)
        return sBlobBase + sTarget
    sText = re.sub(r"\]\((<)?([^)\s>]+)(>)?(\s+\"[^\"]*\")?\)", lambda o: "](" + absolute(o.group(2)) + ")", sText)
    # REFERENCE LINKS BECOME INLINE LINKS (5 December 2026). Many readmes write [changelogs][1] with "[1]: address" at
    # the end. In the guide the definitions sat far from their links -- seventeen lines of bare addresses that failed the
    # Blind Apps gate -- and a listener reached "[1]" with no way back. Each reference now carries its address inline,
    # as [changelogs](address), and the definitions go. A reference whose label is not defined is left as written.
    dRefs = {}
    def keepRef(o):
        dRefs[" ".join(o.group(1).lower().split())] = absolute(o.group(2))
        return ""
    sText = re.sub(r"(?m)^ {0,3}\[([^\]\n]+)\]:[ \t]*<?([^\s>]+)>?(?:[ \t]+(?:\"[^\"\n]*\"|'[^'\n]*'|\([^)\n]*\)))?[ \t]*\n?", keepRef, sText)
    def useRef(o):
        sLabel = " ".join((o.group(2) or o.group(1)).lower().split())
        return "[" + o.group(1) + "](" + dRefs[sLabel] + ")" if sLabel in dRefs else o.group(0)
    if dRefs:
        sText = re.sub(r"(?<!\\)\[([^\[\]\n]+)\]\[([^\[\]\n]*)\]", useRef, sText)
        def useShortcut(o):
            sLabel = " ".join(o.group(1).lower().split())
            return "[" + o.group(1) + "](" + dRefs[sLabel] + ")" if sLabel in dRefs else o.group(0)
        sText = re.sub(r"(?<![\]!\\])\[([^\[\]\n]+)\](?![\[(:])", useShortcut, sText)
    sText = re.sub(r'(?i)(href)="(?!https?:|#|mailto:)([^"]+)"', lambda o: '%s="%s"' % (o.group(1), absolute(o.group(2))), sText)
    lLines = [sLine.rstrip() for sLine in sText.split("\n")]
    while lLines and not lLines[0].strip(): lLines.pop(0)
    if lLines and re.match(r"^# ", lLines[0]): lLines.pop(0)
    # A centred block of HTML at the very top is usually the title and badges again; a line left empty of all but
    # tags says nothing.
    lLines = [s for s in lLines if not re.match(r"(?i)^\s*(<[^>]+>\s*)+$", s) or re.search(r"(?i)<(table|tr|td|th|pre|code|kbd)\b", s)]
    lLines = demoteMarkdown(lLines, 2)
    # Blank lines in a row collapse to one.
    lOut = []
    for sLine in lLines:
        if not sLine.strip() and (not lOut or not lOut[-1].strip()): continue
        lOut.append(sLine)
    return labelReadmeAddresses(lOut)


def labelReadmeAddresses(lLines):
    """A readme's bare addresses become links labelled by their host, as every other reader's are.

    WHY (5 December 2026). The first Blind Apps guide failed its gate: 66 lines carried a bare address. A readme often
    writes an address as text, or as GitHub's <https://...> autolink, which a screen reader reads letter by letter and
    Pandoc leaves as text. labelAddresses already labels them for the HTML readers; readmeLines had not called it.
    An address in indented code is left as typed, as the gate leaves it, and a reference definition
    ([name]: https://...) is a link target, not text, so it is left too. An autolink loses its angle brackets first."""
    lOut, bCode, bAfterBlank, bFence = [], False, True, False
    for sLine in lLines:
        if sLine.strip().startswith("```") or sLine.strip().startswith("~~~"): bFence = not bFence
        if bFence or sLine.strip().startswith("```") or sLine.strip().startswith("~~~"):
            lOut.append(sLine)
            continue
        if not sLine.strip():
            bAfterBlank = True
            lOut.append(sLine)
            continue
        bCode = (bAfterBlank or bCode) and (sLine.startswith("    ") or sLine.startswith("\t"))
        bAfterBlank = False
        if bCode or re.match(r"^\s*\[[^\]]+\]:\s", sLine):
            lOut.append(sLine)
            continue
        lOut.extend(labelAddresses([re.sub(r"<(https?://[^>\s]+)>", r"\1", sLine)]))
    return lOut


def readBlindApps(sFolder):
    """BLIND APPS: one article for each app, from its GitHub readme, under its maker's name. A maker with one app here
    shares the category Other makers, since a category needs two articles; each article opens by naming its maker
    and linking to its home page, so the maker is said either way. A readme under 80 words is left out and logged."""
    dByUrl = {t[3]: t for t in readBlindAppsList()}
    # The harvest records an address as fetched, %27 read as an apostrophe (Time Zone Teller, 15 December 2026).
    dByUrl.update(dict((urllib.parse.unquote(t[3]), t) for t in list(dByUrl.values())))
    dCount = {}
    # A maker counts once for each app, not each page: Paper Secretary's three pages are one app (21 December 2026).
    for t in set((t[0], t[1]) for t in dByUrl.values()): dCount[t[1]] = dCount.get(t[1], 0) + 1
    lArticles, lThin, setSeen = [], [], set()
    # The rows' own order, so an app's pages keep the order they were listed in, its main page first.
    # Each app's pages sort together, under its first address, in the order its rows list them; an app of one row sorts
    # by its address, as every app did before.
    lList = readBlindAppsList()
    dFirst = {}
    for t in lList: dFirst[t[0]] = min(dFirst.get(t[0], t[3]), t[3])
    dOrder = dict((t[3], (dFirst[t[0]], i)) for i, t in enumerate(lList))
    dOrder.update(dict((urllib.parse.unquote(k), v) for k, v in list(dOrder.items())))
    for sName, sUrl in sorted(readManifest(sFolder).items(), key=lambda t: dOrder.get(t[1], (t[1], 0))):
        tRow = dByUrl.get(sUrl)
        sPath = os.path.join(sFolder, sName)
        if not tRow or not os.path.isfile(sPath): continue
        sApp, sMaker, sHome, sSource = tRow
        sCategory = sMaker if dCount.get(sMaker, 0) > 1 else "Other makers"
        # AN APP WITH NO REPOSITORY (21 December 2026, Jamal: "Do a help guide for this app", Paper Secretary). An app
        # sold in the App Store keeps its help on its maker's own pages, not in a readme, and may need several of them:
        # the product page, a demo's transcript, the privacy policy. A row whose source is not raw.githubusercontent.com
        # is read as a page (pageParts) or, for a .txt, a transcript (transcriptLines), as TPGi's are; an app may have
        # several such rows. Its first page's article carries the app's name and the line naming its maker; each part
        # after that is "App: part". A page with no main region is read from its body.
        if not sSource.startswith("https://raw.githubusercontent.com/"):
            sKind, oRead = tpgiPage(sFolder, sName, sUrl, sApp)
            if sKind == "text": lParts = [("Demo video transcript" if re.search(r"(?i)video|demo", sUrl) else "Transcript", oRead)]
            elif sKind == "page":
                # ONE ARTICLE FOR A LATER PAGE (21 December 2026, 1.470.14). Paper Secretary's privacy policy was cut at
                # its eleven headings, so "Paper Secretary: Children" ran to 47 words, and the policy's sections for
                # its maker's other apps came out titled "Paper Secretary: Makeup" and "Paper Secretary: Shootaround:
                # Basketball". Only an app's first page, its own page, is cut at its headings; each later page, a
                # policy or a notice, is one article under its own title, its headings kept inside it.
                iSplit = 600 if sApp not in setSeen else 10 ** 9
                sMarkup = readText(sPath)
                oPage = pageParts(sMarkup, sUrl, sApp, iSplit) if iSplit != 600 else oRead
                lParts = oPage[1] or pageParts("<main>%s</main>" % findBalanced(sMarkup, r"<body[^>]*>", "body"), sUrl, sApp, iSplit)[1]
            else: lParts = []
            for sPart, lBody in lParts:
                if re.match(r"(?i)^(keep reading|related|share this|subscribe|contact us)", sPart): continue
                if sApp not in setSeen:
                    setSeen.add(sApp)
                    lLead = ["Made by %s. [Its home page](%s) has its downloads and the latest version." % (sMaker, sHome), ""]
                    lArticles.append((sCategory, sApp, lLead + lBody))
                else:
                    lArticles.append((sCategory, sPart if sPart.startswith(sApp) else "%s: %s" % (sApp, sPart), lBody))
            if not lParts: logging.info("Blind Apps: %s, %s: no words found on the page", sApp, sUrl)
            continue
        if sApp in setSeen: continue
        setSeen.add(sApp)
        oRaw = re.match(r"^https://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.*?)[^/]*$", sSource)
        sBlobBase = "https://github.com/%s/%s/blob/%s/%s" % oRaw.groups() if oRaw else sHome.rstrip("/") + "/"
        sRawBase = sSource.rsplit("/", 1)[0] + "/"
        lBody = readmeLines(readText(sPath), sBlobBase, sRawBase)
        if len(" ".join(lBody).split()) < 80:
            lThin.append(sApp)
            continue
        lLead = ["Made by %s. [Its home page](%s) has its downloads and the latest version." % (sMaker, sHome), ""]
        lArticles.append((sCategory, sApp, lLead + lBody))
    lMissing = sorted(set(t[0] for t in dByUrl.values() if t[0] not in setSeen))
    logging.info("Blind Apps: %d articles; under 80 words, left out: %s; not in the harvest: %s",
                 len(lArticles), ", ".join(lThin) or "none", ", ".join(lMissing) or "none")
    return lArticles


# ONE GUIDE FOR EACH BLIND APP (21 December 2026, HomerDev 1.470.15). Jamal: "Did you combine multiple help guides
# into BlindApps.md/htm? That is not the practice." Every other program in the collection has a guide of its own, and
# the 5 December decision to put about seventy readmes into one volume, BlindApps.md, broke that practice. Each app in
# blindApps.tsv now gets its own guide, named for the app (Paper Secretary is PaperSecretary.md), from the same harvest,
# BlindAppsHelp, so nothing is gathered twice. A readme is cut at its level-two headings into articles, or at its
# level-two and level-three headings when that gives too few; an app's own web page is cut at its headings and each
# later page (a policy, a transcript) is one article, as readBlindApps did. An app whose help cannot make the three
# articles every guide needs is not given a guide; it is logged and said on the console, and is not a failure, since
# the shortness is the publisher's. BlindApps.md is retired to notes\retired once every app's guide is built or found
# too small (Claude.md gave way to six guides the same way on 19 November).

# A MAKER'S SMALL APPS SHARE A GUIDE (21 December 2026, later). Jamal: "I am OK with multiple help guides being combined
# if they are from essentially the same author and each guide is relatively small. Otherwise, separate guides." An app
# is small when its help holds fewer than iSmallAppWords words. A maker (the maker column, exactly as written) with two
# or more small apps in the harvest gets one guide for them, named for the maker (Kelly Ford's is KellyFordApps.md),
# each app a category whose articles are "App: part"; an app too short for a guide of its own still joins it there. A
# larger app, or a maker's only small app, keeps a guide of its own. The grouping is worked out once from the harvest
# (blindGrouping), so a maker's guide and its apps' own entries agree.
iSmallAppWords = 3000
setThinBlindApps = set()
setGroupedBlindApps = set()
dBlindGroupCache = {}
sBlindLeaveOut = r"(?i)^(table of contents|contents|license|licence|contribut|acknowledg|credits|donat|support (me|the project|development)|sponsor|star history|building from source|build from source|source code|development|for developers)\b"


def blindAppFile(sApp):
    """The guide file for one blind app, spelled as its maker spells it: a part in parentheses goes (SIC! (Simple Image
    Converter) is SIC.md), an apostrophe joins its word (Tony's), and the words run together, each after the first
    capitalized where its maker wrote it lowercase (Add-on Updater is AddOnUpdater.md, podHarvest stays podHarvest.md)."""
    sName = re.sub(r"\s*\([^)]*\)", "", sApp).replace("'", "").replace("\u2019", "")
    lWords = re.findall(r"[A-Za-z0-9]+", sName) or ["BlindApp"]
    return lWords[0] + "".join(s[:1].upper() + s[1:] for s in lWords[1:]) + ".md"


def splitReadmeParts(lBody):
    """A readme's lead and parts: at level two (#### once demoted), or at levels two and three when that gives too few."""
    lLead, lParts = splitMarkdown(lBody, "####")
    if len(lParts) + 1 >= 3: return lLead, lParts
    lLead2, lParts2 = [], []
    iFence = 0
    for sLine in lBody:
        oFence = re.match(r"\s*(`{3,})", sLine)
        if oFence:
            iRun = len(oFence.group(1))
            if not iFence: iFence = iRun
            elif iRun >= iFence: iFence = 0
        oHeading = None if iFence else re.match(r"^#{4,5} (.+?)\s*$", sLine)
        if oHeading: lParts2.append((oHeading.group(1).strip(), []))
        elif lParts2: lParts2[-1][1].append(sLine)
        else: lLead2.append(sLine)
    return (lLead2, lParts2) if len(lParts2) > len(lParts) else (lLead, lParts)


def readBlindAppRaw(sFolder, sApp):
    """ONE BLIND APP's articles from the BlindAppsHelp harvest, and how many of its pages were found there."""
    lRows = [t for t in readBlindAppsList() if t[0] == sApp]
    dByUrl = {}
    for t in lRows:
        dByUrl[t[3]] = t
        dByUrl[urllib.parse.unquote(t[3])] = t
    dOrder = {}
    for i, t in enumerate(lRows):
        dOrder[t[3]] = i
        dOrder[urllib.parse.unquote(t[3])] = i
    lArticles, bFirst, iFound = [], True, 0
    sCategory = sApp
    for sName, sUrl in sorted(readManifest(sFolder).items(), key=lambda t: dOrder.get(t[1], 10 ** 6)):
        tRow = dByUrl.get(sUrl)
        sPath = os.path.join(sFolder, sName)
        if not tRow or not os.path.isfile(sPath): continue
        iFound += 1
        sHome, sSource = tRow[2], tRow[3]
        lMadeBy = ["Made by %s. [Its home page](%s) has its downloads and the latest version." % (tRow[1], sHome), ""]
        # A GUIDE KEPT IN A REPOSITORY AS A WEB PAGE (31 December 2026, Google Workspace for JAWS) is read as a page.
        if not sSource.startswith("https://raw.githubusercontent.com/") or sSource.lower().endswith((".html", ".htm")):
            sKind, oRead = tpgiPage(sFolder, sName, sUrl, sApp)
            if sKind == "text": lParts = [("Demo video transcript" if re.search(r"(?i)video|demo", sUrl) else "Transcript", oRead)]
            elif sKind == "page":
                sMarkup = readText(sPath)
                oPage = oRead if bFirst else pageParts(sMarkup, sUrl, sApp, 10 ** 9)
                lParts = oPage[1] or pageParts("<main>%s</main>" % findBalanced(sMarkup, r"<body[^>]*>", "body"), sUrl, sApp, 600 if bFirst else 10 ** 9)[1]
            else: lParts = []
            for sPart, lBody in lParts:
                if re.match(r"(?i)^(keep reading|related|share this|subscribe|contact us)", sPart): continue
                sTitle = sPart if sPart != sApp else "About " + sApp
                if bFirst:
                    lBody = lMadeBy + lBody
                    bFirst = False
                lArticles.append((sCategory, sTitle, lBody))
            if not lParts: logging.info("%s: %s: no words found on the page", sApp, sUrl)
            continue
        oRaw = re.match(r"^https://raw\.githubusercontent\.com/([^/]+)/([^/]+)/([^/]+)/(.*?)[^/]*$", sSource)
        sBlobBase = "https://github.com/%s/%s/blob/%s/%s" % oRaw.groups() if oRaw else sHome.rstrip("/") + "/"
        sRawBase = sSource.rsplit("/", 1)[0] + "/"
        lBody = readmeLines(readText(sPath), sBlobBase, sRawBase)
        lLead, lParts = splitReadmeParts(lBody)
        lParts = [(t, l) for t, l in lParts if not re.match(sBlindLeaveOut, t) and len(" ".join(l).split()) >= 5]
        # A PART UNDER 25 WORDS JOINS THE ONE BEFORE IT (Minuter's first test build: eight parts, a median of 24 words,
        # under the gate's 25). It keeps its heading inside that article, a level down, so nothing is lost.
        lJoined = []
        for sPart, lPart in lParts:
            if lJoined and len(" ".join(lPart).split()) < 25:
                lJoined[-1] = (lJoined[-1][0], lJoined[-1][1] + ["", "##### " + sPart, ""] + demoteMarkdown(lPart, 1))
            else: lJoined.append((sPart, lPart))
        # Joining never costs a guide: when the joined parts would make fewer than three articles, they stay apart.
        if len(lJoined) + (1 if len(" ".join(lLead).split()) >= 8 else 0) >= 3: lParts = lJoined
        if bFirst:
            if len(" ".join(lLead).split()) >= 8: lArticles.append((sCategory, "About %s" % sApp, lMadeBy + lLead))
            elif lParts: lParts[0] = (lParts[0][0], lMadeBy + lLead + lParts[0][1])
            else: lArticles.append((sCategory, "About %s" % sApp, lMadeBy + lLead))
            bFirst = False
        # A heading that is a link gives its words, not its address, to the article title.
        for sPart, lPart in lParts: lArticles.append((sCategory, re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", sPart), lPart))
    return lArticles, iFound


def makerKey(sMaker):
    """A maker's name with any nickname in quotation marks left out: Andre "Onj" Louis is Andre Louis."""
    return " ".join(re.sub(r'\s*["\u201c][^"\u201d]*["\u201d]\s*', " ", sMaker).split())


def makerFile(sMaker):
    """The guide file for a maker's small apps: the maker's name run together, then Apps.md (KellyFordApps.md)."""
    # Plain letters in the file name: André Polykanine's guide is AndrePolykanineApps.md.
    sName = unicodedata.normalize("NFKD", makerKey(sMaker)).encode("ascii", "ignore").decode("ascii").replace("'", "")
    lWords = re.findall(r"[A-Za-z0-9]+", sName) or ["Blind"]
    return "".join(s[:1].upper() + s[1:] for s in lWords) + "Apps.md"


def blindGrouping(sFolder):
    """(each app's articles, each app's maker guide or None), worked out once a harvest folder."""
    if sFolder in dBlindGroupCache: return dBlindGroupCache[sFolder]
    dRead, dSmall = {}, {}
    for sApp, sMaker, sHome, sSource in readBlindAppsList():
        if sApp in dRead: continue
        dRead[sApp] = readBlindAppRaw(sFolder, sApp)
        lArticles, iFound = dRead[sApp]
        iWords = sum(len(" ".join(t[2]).split()) for t in lArticles)
        if iFound and lArticles and iWords < iSmallAppWords: dSmall.setdefault(sMaker, []).append(sApp)
    dGroup = {}
    for sMaker, lApps in dSmall.items():
        if len(lApps) < 2: continue
        for sApp in lApps: dGroup[sApp] = sMaker
        logging.info("Blind apps: %s's %d small apps share %s: %s", sMaker, len(lApps), makerFile(sMaker), ", ".join(lApps))
    dBlindGroupCache[sFolder] = (dRead, dGroup)
    return dBlindGroupCache[sFolder]


def readBlindApp(sFolder, sApp):
    """ONE BLIND APP: its own guide, unless it is one of its maker's small apps, which share the maker's guide."""
    dRead, dGroup = blindGrouping(sFolder)
    lArticles, iFound = dRead.get(sApp, ([], 0))
    if sApp in dGroup:
        setGroupedBlindApps.add(sApp)
        logging.info("%s: one of %s's small apps, so it is in %s", sApp, dGroup[sApp], makerFile(dGroup[sApp]))
        return []
    iWords = sum(len(" ".join(t[2]).split()) for t in lArticles)
    # NOT GATHERED IS NOT TOO SHORT: an app none of whose pages is in the harvest waits for a gathering, so its harvest
    # is kept and BlindApps.md is not retired yet.
    if not iFound:
        logging.info("%s: none of its pages is in the harvest, so it waits for a gathering", sApp)
        setUngatheredApps.add(sApp)
        return []
    if len(lArticles) < 3 or iWords < 80:
        setThinBlindApps.add(sApp)
        logging.info("%s: its help makes %d article%s and %d words, too few for a guide of its own, so none is written",
                     sApp, len(lArticles), "" if len(lArticles) == 1 else "s", iWords)
        return []
    return lArticles


def readBlindMaker(sFolder, sMaker):
    """A MAKER'S SMALL APPS: each app a category, its first article About App, the rest App: part."""
    dRead, dGroup = blindGrouping(sFolder)
    lArticles = []
    for sApp in [s for s, sOwner in dGroup.items() if sOwner == sMaker]:
        for i, (sCategory, sTitle, lBody) in enumerate(dRead[sApp][0]):
            sTitle = sTitle if (i == 0 or sTitle.startswith(sApp)) else "%s: %s" % (sApp, sTitle)
            lArticles.append((sApp, sTitle, lBody))
    # A maker with fewer than two small apps in the harvest needs no shared guide: its entry is settled, not missing.
    if not lArticles: setGroupedBlindApps.add("Apps by %s" % makerKey(sMaker))
    return lArticles


def blindAppPlan():
    """The plan entries for the blind apps: one for each app, then one for each maker of two or more apps, whose guide
    holds that maker's small apps when the harvest shows two or more."""
    lEntries, setDone, dMakers = [], set(), {}
    for sApp, sMaker, sHome, sSource in readBlindAppsList():
        if sApp in setDone: continue
        setDone.add(sApp)
        bRepo = sSource.startswith("https://raw.githubusercontent.com/")
        sFrom = "its readme in its public repository on GitHub" if bRepo else "its maker's own pages about it"
        sPreamble = ("This guide holds the help for %s, made by %s, gathered in December 2026 from %s. "
                     "[Its home page](%s) has its downloads and the latest version.\r\n\r\n"
                     "%s is listed in the Blind Apps directory of programs by blind makers. Pictures in its pages, "
                     "such as badges and screenshots, are left out, and so are parts written only for people who "
                     "build or support the program." % (sApp, sMaker, sFrom, sHome, sApp))
        lEntries.append((sApp, "BlindAppsHelp", (lambda sFolder, sName=sApp: readBlindApp(sFolder, sName)),
                         blindAppFile(sApp), "%s help" % sApp, sPreamble))
        dMakers.setdefault(sMaker, []).append(sApp)
    for sMaker, lApps in dMakers.items():
        if len(lApps) < 2: continue
        sName = makerKey(sMaker)
        sPreamble = ("This guide holds the help for the smaller programs made by %s, gathered in December 2026 from each "
                     "program's readme in its public repository on GitHub, or its maker's own pages about it. Each "
                     "program is a category of its own, and its first article, About it, links to its home page, where "
                     "its downloads and latest version are.\r\n\r\n"
                     "These programs are listed in the Blind Apps directory of programs by blind makers. A larger "
                     "program by the same maker has a guide of its own in this collection. Pictures in the pages, such "
                     "as badges and screenshots, are left out, and so are parts written only for people who build or "
                     "support the programs." % sMaker)
        lEntries.append(("Apps by %s" % sName, "BlindAppsHelp", (lambda sFolder, sWho=sMaker: readBlindMaker(sFolder, sWho)),
                         makerFile(sMaker), "Apps by %s" % sName, sPreamble))
    return lEntries


# FEDERAL MOBILE APPS (15 December 2026): each agency's own page or two about its free app, named in federalApps.tsv,
# which makeHarvester reads too (Homer DRY), as Blind Apps reads blindApps.tsv.
def pageParts(sMarkup, sSource, sFallbackTitle, iSplitWords=1500, sSkip=r"(?i)^(table of contents|on this page|related)$"):
    """A web page as (title, [(part title, Markdown lines)]), or (None, []) when it has no main region (shared since
    16 December 2026 by Federal Mobile Apps, JAWS Inspect and ARC; written for Federal Mobile Apps on 15 December).
    The body is the page's main region, less share buttons and breadcrumbs. A page of more than iSplitWords words with
    three or more second-level headings is cut at them, its opening an article under the page's title; a part whose
    title matches sSkip is left out. A shorter page is one part under its own title."""
    sBody = (findBalanced(sMarkup, r"<main[^>]*>", "main") or findBalanced(sMarkup, r'<[a-z]+[^>]*role="main"', "div")
             or findBalanced(sMarkup, r"<article[^>]*>", "article"))
    if not sBody: return None, []
    # Share buttons, breadcrumbs and the site's own tools are not the page's words.
    sBody = re.sub(r'(?is)<(nav|ul|div)[^>]*(share|breadcrumb|social)[^>]*>.*?</\1>', "", sBody)
    oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sBody) or re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
    sTitle = re.sub(r"\s*[|]\s*.*$", "", stripTags(oTitle.group(1)).strip()) if oTitle else sFallbackTitle
    if sTitle.lower() in ("home", ""): sTitle = sFallbackTitle
    lParts = []
    lTokens = [(o.start(), o.end(), stripTags(o.group(1)).strip()) for o in re.finditer(r"(?is)<h2[^>]*>(.*?)</h2>", sBody)]
    lWhole = toMarkdown(afterFirstHeading(sBody) if re.search(r"(?is)<h1", sBody) else sBody, 0, sSource)
    rxSkip = re.compile(sSkip)
    if len(" ".join(lWhole).split()) > iSplitWords and len(lTokens) >= 3:
        # The opening without the page's own title, which heads the article already (16 December 2026).
        lOpening = toMarkdown(afterFirstHeading(sBody[:lTokens[0][0]]) if re.search(r"(?is)<h1", sBody[:lTokens[0][0]]) else sBody[:lTokens[0][0]], 0, sSource)
        if len(" ".join(lOpening).split()) >= 40: lParts.append((sTitle, lOpening))
        for iIndex, (iStart, iAfter, sPart) in enumerate(lTokens):
            if not sPart or rxSkip.search(sPart): continue
            iEnd = lTokens[iIndex + 1][0] if iIndex + 1 < len(lTokens) else len(sBody)
            lBody = toMarkdown(sBody[iAfter:iEnd], 0, sSource)
            if len(" ".join(lBody).split()) >= 25: lParts.append((sPart, lBody))
    else:
        lBody = [sLine for sLine in lWhole if not re.match(r"(?i)^#+\s*(jump to page content|on this page)\s*$", sLine.strip())]
        if len(" ".join(lBody).split()) >= 40: lParts.append((sTitle, lBody))
    return sTitle, lParts


def transcriptLines(sText):
    """A plain-text transcript as Markdown paragraphs: lines within a paragraph joined, a blank line or a line opening
    with a speaker's label starting a new one, and the label ("Speaker 1:", "- [Mike]") in bold, so a listener hears
    who speaks."""
    rxSpeaker = re.compile(r"^-?\s*(?:\[([^\]\n]{1,30})\]:?|([A-Z][A-Za-z0-9 .]{0,30}?):)\s+")
    lParas, lCurrent = [], []
    for sLine in sText.replace("\r\n", "\n").lstrip("\ufeff").split("\n"):
        sLine = sLine.strip()
        if not sLine or rxSpeaker.match(sLine):
            if lCurrent: lParas.append(" ".join(lCurrent))
            lCurrent = []
        if sLine: lCurrent.append(rxSpeaker.sub(lambda o: "**%s:** " % (o.group(1) or o.group(2)).strip(), sLine, count=1))
    if lCurrent: lParas.append(" ".join(lCurrent))
    lOut = []
    for sPara in lParas: lOut += [" ".join(sPara.split()), ""]
    return lOut


def tpgiPage(sFolder, sName, sUrl, sFallback):
    """One fetched file of TPGi's or Vispero's: a PDF as Markdown, a plain-text transcript as paragraphs, else a page."""
    sPath = os.path.join(sFolder, sName)
    if sName.lower().endswith(".pdf") or sUrl.lower().endswith(".pdf"): return "pdf", pdfMarkdownLines(sPath)
    sText = readText(sPath)
    if sUrl.lower().endswith(".txt") or not re.search(r"(?is)<(html|body|main|div)\b", sText[:5000]): return "text", transcriptLines(sText)
    return "page", pageParts(sText, sUrl, sFallback, 600)


# JAWS INSPECT (16 December 2026, Jamal: "Do app help guides for ARC Center by TPGI ... and JAWS Inspect by Vispero").
# Its help is public on TPGi's download page: the release notes from June 2023 on, the installation settings, a Quick
# Start Guide and a license server guide as PDFs, and six video tutorials, each with a transcript. Those are the seeds;
# TPGi's article on testing for JAWS compatibility with it joins them. The onboarding slides (a .pptx) stay out.
lJawsInspectTutorials = [
    ("JI-Full-Page-Report", "Tutorial 1: Full Page Report"),
    ("ElementUnderMouseReport", "Tutorial 2: Element Under Mouse Report"),
    ("SayAllReport", "Tutorial 3: Say All Report"),
    ("ElementPropertiesReport", "Tutorial 4: Element Properties Report"),
    ("ARIALiveReport", "Tutorial 5: ARIA Live Report"),
    ("SpeechViewerReport", "Tutorial 6: Speech Viewer Report"),
]


def readJawsInspect(sFolder):
    """JAWS INSPECT: the download page's parts under Download and setup, its release notes under What's new; each PDF
    by its chapters (pdfChapterArticles), under the guide's name; the six tutorial transcripts under Tutorials, titled
    as TPGi numbers them; any other page under Testing with JAWS Inspect."""
    lArticles = []
    for sName, sUrl in sorted(readManifest(sFolder).items(), key=lambda t: t[1]):
        if not os.path.isfile(os.path.join(sFolder, sName)): continue
        sKind, oRead = tpgiPage(sFolder, sName, sUrl, "JAWS Inspect")
        if sKind == "pdf":
            sGuide = "License server" if re.search(r"(?i)license-server", sUrl) else "Quick Start Guide"
            # One category for each guide, its chapters the articles (16 December 2026: the PDFs' own top heading,
            # "JAWS Inspect", had been made part of the category's name).
            lArticles += [(sGuide, t, l) for c, t, l in pdfChapterArticles(oRead, "", sGuide, "JAWS Inspect")]
        elif sKind == "text":
            sTitle = next((t for k, t in lJawsInspectTutorials if k.lower() in sUrl.lower()), "")
            if sTitle: lArticles.append(("Tutorials", sTitle, oRead))
        else:
            sTitle, lParts = oRead
            bDownload = re.search(r"(?i)jaws-inspect-download", sUrl) is not None
            for sPart, lBody in lParts:
                if bDownload and re.match(r"(?i)^tutorial \d", sPart): continue   # the transcripts are the tutorials
                if re.match(r"(?i)^(keep reading|related (posts|articles)|share this)", sPart): continue
                sCategory = ("What's new" if re.search(r"(?i)what.s new|update|release", sPart) else "Download and setup") if bDownload else "Testing with JAWS Inspect"
                lArticles.append((sCategory, sPart, lBody))
    logging.info("JAWS Inspect: %d articles", len(lArticles))
    # BARE ADDRESSES LABELLED (16 December 2026): the license server guide writes addresses as text, and six lines failed
    # the gate.
    return [(c, t, labelAddresses([parenAddress(x) for x in l])) for c, t, l in lArticles]


def parenAddress(sLine):
    """An address written in parentheses as text, "(https://host/path)", made a link named by its host, as labelAddresses
    names a bare one; an address already inside a link is left alone (16 December 2026, JAWS Inspect's guides)."""
    return re.sub(r"(?<!\])\((https?://([^/)\s]+)[^)\s]*)\)", lambda o: "([%s](%s))" % (re.sub(r"^www\.", "", o.group(2)), o.group(1)), sLine)


# ARC (16 December 2026, the same request). TPGi's ARC Platform keeps its user guide inside the platform, for account
# holders only, so this guide holds what is public: the ARC Platform's pages on tpgi.com (its overview, domain
# monitoring, user flows, dashboard, knowledge base, tutor, integrations and support, some now moved to vispero.com),
# Vispero's ARC page and its questions, the free ARC Toolkit's page and its questions, and TPGi's HelpDesk quick guide
# transcript. A page found twice, at its old and new address, is read once.
def readArc(sFolder):
    """ARC: the free ARC Toolkit's page under ARC Toolkit, JAWS Connect's under JAWS Connect, the rest under ARC
    Platform, each page one article or, when long, its parts; a transcript is an article named for it.

    ONE PAGE, ONE READING (16 December 2026). Ten of tpgi.com's ARC addresses now lead to the same Vispero page, which
    the first build read ten times. A page is now read once, by its canonical address; a page whose canonical address is
    JAWS Inspect's (a guide of its own) or Vispero's general resources page is left out, and so is a closing call to
    action of under 30 words."""
    lArticles, setCanonical = [], set()
    for sName, sUrl in sorted(readManifest(sFolder).items(), key=lambda t: t[1]):
        sPath = os.path.join(sFolder, sName)
        if not os.path.isfile(sPath): continue
        sKind, oRead = tpgiPage(sFolder, sName, sUrl, "ARC")
        if sKind == "page":
            oCanonical = re.search(r'(?i)<link[^>]*rel="canonical"[^>]*href="([^"]+)"', readText(sPath))
            sCanonical = (oCanonical.group(1) if oCanonical else sUrl).rstrip("/")
            if sCanonical in setCanonical or re.search(r"(?i)jaws-inspect|/resources$", sCanonical): continue
            setCanonical.add(sCanonical)
        else:
            sCanonical = sUrl
        sCategory = "ARC Toolkit" if re.search(r"(?i)toolkit", sCanonical) else "JAWS Connect" if re.search(r"(?i)jaws-connect", sCanonical) else "ARC Platform"
        if sKind == "text":
            sTitle = "HelpDesk quick guide" if re.search(r"(?i)helpdesk", sUrl) else re.sub(r"[-_]+", " ", os.path.splitext(sUrl.rsplit("/", 1)[-1])[0])
            lParts = [(sTitle, oRead)]
        elif sKind == "pdf":
            lArticles += pdfChapterArticles(oRead, "", sCategory, "ARC")
            continue
        else:
            sTitle, lParts = oRead
        for sPart, lBody in lParts:
            sKey = " ".join(" ".join(lBody).split()[:40])
            if len(" ".join(lBody).split()) < 30 or sKey in setCanonical: continue   # a part two pages share is read once
            setCanonical.add(sKey)
            lArticles.append((sCategory, sPart, lBody))
    logging.info("ARC: %d articles from %d pages", len(lArticles), len(setCanonical))
    return [(c, t, labelAddresses(l)) for c, t, l in lArticles]


def categoriesFromHubs(sFolder, fIsHub, sArticlePattern):
    """Which hub page lists each article (16 December 2026, for Mozilla Thunderbird and Canva): {article address: hub
    title}. A hub is a page fIsHub(address, markup, links) accepts; its links matching sArticlePattern are its articles.
    An article listed by several hubs goes to the one listing the fewest, the most particular topic. Also returns the
    pages read, {address: markup}, so a reader reads each file once."""
    dPages = {}
    for sName, sUrl in readManifest(sFolder).items():
        sPath = os.path.join(sFolder, sName)
        if os.path.isfile(sPath): dPages[sUrl.rstrip("/")] = readText(sPath)
    dBest = {}
    for sUrl, sMarkup in dPages.items():
        lLinks = sorted(set(urllib.parse.urljoin(sUrl + "/", h).split("#")[0].split("?")[0].rstrip("/")
                            for h in re.findall(r'(?i)href="([^"]+)"', sMarkup)))
        lArticles = [u for u in lLinks if re.search(sArticlePattern, u) and u != sUrl]
        if not fIsHub(sUrl, sMarkup, lArticles): continue
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup) or re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        sTitle = re.sub(r"\s*[|]\s*.*$", "", stripTags(oTitle.group(1)).strip()) if oTitle else ""
        if not sTitle: continue
        for sArticle in lArticles:
            if sArticle not in dBest or len(lArticles) < dBest[sArticle][0]: dBest[sArticle] = (len(lArticles), sTitle)
    return dict((k, v[1]) for k, v in dBest.items()), dPages


def breadcrumbCategory(sMarkup, sProduct):
    """The topic a help page sits under, from its breadcrumb trail (16 December 2026): schema.org BreadcrumbList data
    first, else an HTML element whose class or label names a breadcrumb. The parent of the page is the topic; a trail
    of only the home page, the help centre and the product gives none."""
    lNames = []
    for sJson in re.findall(r'(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>', sMarkup):
        try: oData = json.loads(sJson.strip())
        except ValueError: continue
        for oItem in (oData if isinstance(oData, list) else oData.get("@graph", [oData]) if isinstance(oData, dict) else []):
            if isinstance(oItem, dict) and oItem.get("@type") == "BreadcrumbList":
                lElements = sorted(oItem.get("itemListElement") or [], key=lambda d: d.get("position", 0) if isinstance(d, dict) else 0)
                for d in lElements:
                    if not isinstance(d, dict): continue
                    oNamed = d.get("item") if isinstance(d.get("item"), dict) else {}
                    lNames.append(stripTags(str(d.get("name") or oNamed.get("name") or "")).strip())
        if lNames: break
    if not lNames:
        oTrail = re.search(r'(?is)<(nav|ol|ul|div)[^>]*(?:class|aria-label)="[^"]*breadcrumb[^"]*"[^>]*>(.*?)</\1>', sMarkup)
        if oTrail: lNames = [stripTags(s).strip() for s in re.findall(r"(?is)<(?:a|span|li)[^>]*>(.*?)</(?:a|span|li)>", oTrail.group(2))]
    lNames = [s for s in lNames if s and not re.match(r"(?i)^(home|help( cent(er|re))?|support|%s( help)?)$" % re.escape(sProduct), s)]
    return lNames[-2] if len(lNames) >= 2 else ""


def readHubSite(sFolder, sProduct, fIsHub, sArticlePattern, sOther, sSkip=r"(?i)^(table of contents|on this page|related|related articles|was this (article|page) helpful\??|share this article)$"):
    """A help site of topic pages and articles: each article under the topic page that lists it (categoriesFromHubs);
    an article no topic lists goes under sOther, or is left out when sOther is empty. Each article is its page's main
    region (pageParts), cut at its sections only past 2,500 words. The categories found are logged, so the next build
    can be judged from the log."""
    dCategory, dPages = categoriesFromHubs(sFolder, fIsHub, sArticlePattern)
    lArticles, iLeftOut, setSeen = [], 0, set()
    for sUrl in sorted(dPages):
        if not re.search(sArticlePattern, sUrl) or sUrl in setSeen: continue
        setSeen.add(sUrl)
        # A BREADCRUMB FIRST (16 December 2026): Canva's first build found no topic pages, so all 382 articles fell into
        # Other articles; a page's own breadcrumb trail names its topic where the site gives one.
        sCategory = breadcrumbCategory(dPages[sUrl], sProduct) or dCategory.get(sUrl, sOther)
        if not sCategory:
            iLeftOut += 1
            continue
        sTitle, lParts = pageParts(dPages[sUrl], sUrl, sProduct, 2500, sSkip)
        if sTitle is None: continue
        for sPart, lBody in lParts: lArticles.append((sCategory, sPart, lBody))
    dCounts = {}
    for sCategory, sTitle, lBody in lArticles: dCounts[sCategory] = dCounts.get(sCategory, 0) + 1
    logging.info("%s: %d articles in %d categories (%s); %d articles no topic lists were left out", sProduct, len(lArticles),
                 len(dCounts), "; ".join("%s %d" % t for t in sorted(dCounts.items())), iLeftOut)
    # WHAT THE NEXT BUILD NEEDS TO KNOW: when nearly everything fell into one catch-all, three pages are described in the
    # log -- their title, breadcrumb, structured data types and links -- so the reader can be taught their topics.
    if sOther and dCounts.get(sOther, 0) > 0.8 * max(1, len(lArticles)):
        for sUrl in sorted(u for u in dPages if re.search(sArticlePattern, u))[:3]:
            sMarkup = dPages[sUrl]
            logging.info("%s sample %s: title %s; ld+json types %s; breadcrumb-like %s; nav labels %s; help links %d", sProduct, sUrl,
                         " ".join(stripTags((re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup) or re.search(r"(?is)<title>(.*?)</title>", sMarkup) or re.match("()", "")).group(1)).split())[:80],
                         re.findall(r'"@type"\s*:\s*"([A-Za-z]+)"', sMarkup)[:12],
                         [" ".join(stripTags(m).split())[:120] for m in re.findall(r'(?is)<[a-z]+[^>]*(?:breadcrumb|crumb)[^>]*>.*?</[a-z]+>', sMarkup)[:3]],
                         re.findall(r'(?i)<nav[^>]*aria-label="([^"]+)"', sMarkup)[:6],
                         len(re.findall(r'href="(?:https://www\.canva\.com)?/help/', sMarkup)))
    return lArticles


def readThunderbird(sFolder):
    """MOZILLA THUNDERBIRD (16 December 2026): the articles of Mozilla's support site, each under the Thunderbird topic
    page that lists it (the ten topic pages are the harvest's seeds); an article no Thunderbird topic lists, such as a
    Firefox article a Thunderbird one links, is left out."""
    return readHubSite(sFolder, "Mozilla Thunderbird",
                       lambda u, m, l: re.search(r"/products/thunderbird/[a-z0-9-]+$", u) is not None and len(l) >= 1,
                       r"^https://support\.mozilla\.org/en-US/kb/[A-Za-z0-9_%.-]+$", "")


def readNotion(sFolder):
    """NOTION (16 December 2026): the help centre's reference docs and guides, each under the topic page that lists it
    (/help/category/<name>/all for docs, /help/guides/category/<name> for guides), or the topic its breadcrumb names; an
    article no topic lists is under Other articles. The help centre's front pages are not articles."""
    return readHubSite(sFolder, "Notion",
                       lambda u, m, l: re.search(r"/help/(guides/)?category/[a-z0-9-]+(/all)?$", u) is not None and len(l) >= 1,
                       r"^https://www\.notion\.com/help/(guides/)?(?!(category|reference|guides)$)[a-z0-9-]+$", "Other articles")


def readPlaud(sFolder):
    """PLAUD (16 December 2026): Plaud's Zendesk centre by its listings, through buildFromTree, each article under its
    device and section -- "Plaud NotePin: FAQ" -- since every device has sections of the same three names, which alone
    would run five devices' answers together."""
    return buildFromTree(sFolder, "Plaud", lambda sCategory, sTop, sSection, sTitle:
                         ": ".join(s for s in (sCategory, sTop) if s and re.search(r"\w", s)) or sMiscellaneous)


# THE ALEXA+ SERVICES (18 December 2026): thirteen guides from Jamal's AlexaSkills directory. Most are read by the
# shared readers -- Amazon's help tree, the Zendesk listings, and readHubSite for a site of topic pages and articles --
# and each says only what keeps a page and where it goes. The first run (18 December) gave ten guides; Expedia, FlixBus
# and Virgin Atlantic drew no articles through Edge and were dropped, as History records.
def readAmazonFresh(sFolder):
    """AMAZON FRESH AND WHOLE FOODS MARKET: Amazon's help tree, as for the Echo Show and Fire TV, keeping the pages
    whose title or trail names Amazon Fresh, Whole Foods Market or groceries."""
    return readAmazonHelp(sFolder, "Amazon Fresh and Whole Foods Market", r"(amazon fresh|whole foods|grocer)")


def readAppleMusic(sFolder):
    """APPLE MUSIC: Apple's user guide for Apple Music on the web, one page to a task, all under one heading, since
    the guide's own contents page is a single list."""
    return readHubSite(sFolder, "Apple Music", lambda sUrl, sMarkup, lLinks: False,
                       r"^https://support\.apple\.com/(?:en-us/)?guide/music-web/[a-z0-9-]+/web$", "Apple Music on the web")


def readHomePod(sFolder):
    """HOMEPOD: Apple's HomePod User Guide, one page to a task, all under one heading, as for Apple Music; the contents
    page itself is not an article."""
    return readHubSite(sFolder, "HomePod", lambda sUrl, sMarkup, lLinks: False,
                       r"^https://support\.apple\.com/(?:en-us/)?guide/homepod/[a-z0-9-]+/homepod$", "HomePod and HomePod mini")


def readAppleHomeView(sFolder):
    """APPLE HOMEVIEW: Apple's HomeView User Guide, read as the HomePod guide is."""
    return readHubSite(sFolder, "Apple HomeView", lambda sUrl, sMarkup, lLinks: False,
                       r"^https://support\.apple\.com/(?:en-us/)?guide/apple-homeview/[a-z0-9-]+/homeview$", "Apple HomeView")


def sectionName(sSegment, dNames):
    """A documentation section's name from its address segment: dNames where the site's segment is not a word, else
    the segment with its hyphens as spaces and a capital first letter."""
    return dNames.get(sSegment) or sSegment.replace("-", " ").capitalize()


def readGitHubCopilot(sFolder):
    """GITHUB COPILOT (19 December 2026): GitHub's documentation for Copilot, each page under the section its address
    names (get started, concepts, how-tos, tutorials, reference and the rest), and GitHub's accessibility guides under
    a section of their own. Copilot's front page is under Copilot."""
    dNames = {"how-tos": "How-tos", "get-started": "Get started", "responsible-use": "Responsible use",
              "managing-copilot": "Managing Copilot", "using-github-copilot": "Using GitHub Copilot"}
    def category(sName):
        if sName.startswith("accessibility.github.com"): return "GitHub accessibility guides"
        oSection = re.match(r"docs\.github\.com_en_copilot_([a-z0-9-]+)", sName)
        return sectionName(oSection.group(1), dNames) if oSection else "Copilot"
    return readSimplePages(sFolder, "GitHub Copilot", category)


def readCodeRoad(sFolder):
    """CODEROAD (20 December 2026): CodeRoad's documentation, each page under the sidebar section that lists it on
    coderoad.github.io: Intro, Build, Development and More. A page the sidebar did not list on 20 December is under
    More."""
    dSections = {"overview": "Intro", "setup": "Intro", "how-coderoad-works": "Intro",
                 "build-tutorial": "Build", "create-a-practice-tutorial": "Build", "config-docs": "Build",
                 "hooks-actions": "Build", "test-runner": "Build", "init-commit": "Build", "test-examples": "Build",
                 "edit-tutorial": "Build", "examples": "Build", "starters": "Build",
                 "development": "Development", "env-vars": "Development", "inspiration": "More"}
    def category(sName):
        oPage = re.search(r"_docs_([a-z0-9-]+)", sName)
        return dSections.get(oPage.group(1), "More") if oPage else "More"
    return readSimplePages(sFolder, "CodeRoad", category)


def readIndeed(sFolder):
    """INDEED, FOR JOB SEEKERS (19 December 2026): the articles of Indeed's Job Seeker Help Center, each under the topic
    its breadcrumb names, else under the section page that lists it, else General. Zendesk answers an article's address
    with or without its name on the end, so a second copy of an article, the same title and text, is left out."""
    lArticles, setSeen = [], set()
    for tArticle in readHubSite(sFolder, "Indeed", lambda sUrl, sMarkup, lLinks: "/sections/" in sUrl or "/categories/" in sUrl,
                                r"^https://support\.indeed\.com/hc/en-us/articles/\d+(?:-[A-Za-z0-9-]+)?$", "General"):
        sKey = tArticle[1] + "\n" + "\n".join(tArticle[2])
        if sKey in setSeen: continue
        setSeen.add(sKey)
        lArticles.append(tArticle)
    logging.info("Indeed: %d articles once each", len(lArticles))
    return lArticles


def readFaqPage(sFolder, sProduct, sBaseUrl, sCategory, sFirstTitle):
    """One FAQ page (Arby's, Belarc Advisor), split at its headings, as The Ink's About page was, so each question
    or topic is an article of its own; the text before the first question is an article named sFirstTitle."""
    lArticles = []
    # BY THE MANIFEST (18 December 2026): the first build looked for a page named .html and found none, since the
    # harvester names its pages its own way; the manifest says which file holds which address.
    for sName in sorted(readManifest(sFolder)):
        if not os.path.isfile(os.path.join(sFolder, sName)): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sBody = findBalanced(sMarkup, r"<main[^>]*>", "main") or findBalanced(sMarkup, r"<article[^>]*>", "article") or sMarkup
        # QUESTIONS ON BUTTONS (18 December 2026, second build): the page has one heading, its title, and each question
        # is the button that opens its answer, so splitting at headings found 0 articles. A question on a button, a
        # summary, a dt, or anything marked aria-expanded becomes a level-3 heading before the page is read, so each
        # answer is an article under its question. The counts are logged, so the next build shows what the page held.
        reTrigger = re.compile(r'(?is)<(button|summary|dt)\b([^>]*)>(.*?)</\1>|<(\w+)\b([^>]*\baria-expanded=[^>]*)>(.*?)</\4>')
        iTriggers = [0]
        def toHeading(oMatch):
            sInner = oMatch.group(3) if oMatch.group(1) else oMatch.group(6)
            sText = re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", sInner or "")).strip()
            if len(sText) < 8 or len(sText) > 200 or re.match(r"(?i)^(close|open|menu|search|sign in|sign up|submit|order now|back)$", sText):
                return oMatch.group(0)
            iTriggers[0] += 1
            return "<h3>" + html.escape(html.unescape(sText)) + "</h3>"
        sBody = reTrigger.sub(toHeading, sBody)
        lLines = toMarkdown(sBody, 0, sBaseUrl)
        if lLines and re.match(r"^#{1,6} ", lLines[0]): lLines = lLines[1:]   # the page's own title
        lFound = splitAtHeadings(lLines, sCategory, sFirstTitle)
        logging.info("%s: %s, %d questions on buttons made headings, %d headings in all, %d articles", sProduct, sName, iTriggers[0],
                     sum(1 for s in lLines if re.match(r"^#{1,6} ", s)), len(lFound))
        # A PAGE WHOSE TEXT IS IN ITS DATA: when the markup gives nothing, the questions may be in the page's structured
        # data (schema.org FAQPage, name and acceptedAnswer) or in a script's JSON; each pair found is an article. What the
        # page held is logged either way: its size, the words in its main region, and which kinds of data it carries.
        if not lFound:
            for sQuestion, sAnswer in re.findall(r'(?s)"@type"\s*:\s*"Question"\s*,\s*"name"\s*:\s*"((?:[^"\\]|\\.)*)".*?"text"\s*:\s*"((?:[^"\\]|\\.)*)"', sMarkup):
                try: sQuestion, sAnswer = json.loads('"' + sQuestion + '"'), json.loads('"' + sAnswer + '"')
                except ValueError: continue
                lBody = toMarkdown(sAnswer, 0, sBaseUrl)
                if len(" ".join(lBody).split()) >= 5: lFound.append((sCategory, html.unescape(sQuestion), lBody))
            logging.info("%s: %s holds %d bytes; its main region %d words; structured FAQ %s; __NEXT_DATA__ %s; %d articles from the data",
                         sProduct, sName, len(sMarkup), len(re.sub(r"(?s)<[^>]+>", " ", sBody).split()), '"Question"' in sMarkup,
                         "__NEXT_DATA__" in sMarkup, len(lFound))
        lArticles += lFound
    return lArticles



def readArbys(sFolder):
    """ARBY'S: its one Contact Us and FAQ page; see readFaqPage."""
    return readFaqPage(sFolder, "Arby's", "https://arbys.com/faq/", "Arby's app, ordering and rewards", "Contact Arby's")


def readBelarcAdvisor(sFolder):
    """BELARC ADVISOR (18 December 2026, Jamal's request, beside FileDir's Computer Report): Belarc publishes no help
    centre for its free Advisor; its product page carries the description and the Frequently Asked Questions, split here
    at each question."""
    return readFaqPage(sFolder, "Belarc Advisor", "https://www.belarc.com/products/belarc-advisor", "Belarc Advisor questions",
                       "About Belarc Advisor")

def readCengage(sFolder):
    """CENGAGE: each article (a page named .html) under the topic or platform page that lists it."""
    return readHubSite(sFolder, "Cengage", lambda sUrl, sMarkup, lLinks: not sUrl.endswith(".html") and len(lLinks) >= 2,
                       r"^https://help\.cengage\.com/.+\.html$", "Other articles")


def readSalesforceHelp(sFolder, sProduct, sHost):
    """A Salesforce help site drawn by Edge (Fandango): articles at /s/article/, each under the topic page at
    /s/topic/ that lists it, or its breadcrumb."""
    sBase = re.escape(sHost)
    return readHubSite(sFolder, sProduct, lambda sUrl, sMarkup, lLinks: "/s/topic/" in sUrl and len(lLinks) >= 2,
                       r"^https://%s/.*s/article/[^?#]+$" % sBase, "Other articles")


def readFandango(sFolder): return readSalesforceHelp(sFolder, "Fandango", "support.fandango.com")


def readHeadspace(sFolder):
    return buildFromTree(sFolder, "Headspace", placeZendeskPlain)


def placeTicketmaster(sCategory, sTop, sSection, sTitle):
    """Ticketmaster keeps an article of ticket help for many tours beside its general help; those go under one heading
    of their own, so the general help is not lost among them."""
    if re.search(r"(?i)(\btour\b|ticket help|\blive at\b|\bworld tour\b)", sTitle): return "Tour and show ticket help"
    return placeZendeskPlain(sCategory, sTop, sSection, sTitle)


def readTicketmaster(sFolder):
    return buildFromTree(sFolder, "Ticketmaster", placeTicketmaster)


def readVagaro(sFolder):
    return buildFromTree(sFolder, "Vagaro", placeZendeskPlain)


def readYahooSports(sFolder):
    """YAHOO SPORTS: each article under the Sports or Fantasy topic page that lists it."""
    return readHubSite(sFolder, "Yahoo Sports",
                       lambda sUrl, sMarkup, lLinks: re.search(r"/kb/(sports|fantasy-[a-z-]+)$", sUrl) is not None,
                       r"-sln\d+\.html$", "Other articles")


def readYelp(sFolder):
    """YELP: each article under its breadcrumb, Yelp's own topic, where the page prints one."""
    return readHubSite(sFolder, "Yelp", lambda sUrl, sMarkup, lLinks: "/article/" not in sUrl,
                       r"/article/[^?#]+", "Yelp help")


def readMuseCharm(sFolder):
    """MUSE CHARM (16 December 2026): Meta's help articles for Muse Charm, drawn by Edge. Meta prints no trail above
    them, so each goes under what its title is about: getting started, using it, or troubleshooting. Meta's topics
    page, a list of links, is not an article."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        if not sTitle or re.search(r"(?i)help topics", sTitle): continue
        sBody = findBalanced(sMarkup, r"<article[^>]*>", "article") or findBalanced(sMarkup, r"<main[^>]*>", "main")
        if not sBody: continue
        lBody = toMarkdown(afterFirstHeading(sBody) if re.search(r"(?is)<h1", sBody) else sBody, 0)
        lBody = [s for s in lBody if not re.match(r"(?i)^(updated:.*|share|was this article helpful\??|yes|no)$", s.strip())]
        if len(" ".join(lBody).split()) < 40: continue
        sCategory = ("Troubleshooting" if re.search(r"(?i)troubleshoot|fix|isn.t working|can.t", sTitle)
                     else "Getting started" if re.search(r"(?i)set up|unbox|controls|hardware|charg|pair", sTitle)
                     else "Using Muse Charm")
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("Muse Charm: %d articles", len(lArticles))
    return lArticles


def readBee(sFolder):
    """BEE (16 December 2026): Bee's help centre, a public Notion site drawn by Edge. Each topic page is a category
    named by its title, its headings the articles; a topic page without headings is one article under Bee help. The
    help centre's front page, a list of topics, is not an article. Since a Notion page may show a question's answer
    only when it is opened, the log describes the first page's structure when few words come through."""
    lArticles = []
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        sTitle = re.sub(r"\s*[|]\s*.*$", "", stripTags(oTitle.group(1))).strip() if oTitle else ""
        if not sTitle or re.search(r"(?i)^help ?cent(er|re)$", sTitle): continue
        sBody = (findBalanced(sMarkup, r'<div[^>]*class="[^"]*notion-page-content[^"]*"', "div")
                 or findBalanced(sMarkup, r"<main[^>]*>", "main"))
        if not sBody: continue
        lBody = toMarkdown(sBody, 0)
        lLead, lParts = splitMarkdown(lBody, "##")
        if not lParts:
            if len(" ".join(lBody).split()) >= 40: lArticles.append(("Bee help", sTitle, lBody))
            continue
        if len(" ".join(lLead).split()) >= 30: lArticles.append((sTitle, "About " + sTitle, lLead))
        for sPart, lPart in lParts:
            if len(" ".join(lPart).split()) >= 15: lArticles.append((sTitle, sPart, lPart))
    logging.info("Bee: %d articles", len(lArticles))
    if len(lArticles) < 5:
        for sName in sorted(n for n in os.listdir(sFolder) if n.endswith(".html"))[:2]:
            sMarkup = readText(os.path.join(sFolder, sName))
            logging.info("Bee sample %s: %d bytes; notion-page-content %s; main %s; details %d; toggle %d; headings %s",
                         sName, len(sMarkup), "notion-page-content" in sMarkup, "<main" in sMarkup,
                         sMarkup.count("<details"), sMarkup.count("notion-toggle"), re.findall(r"(?i)<h[1-4]", sMarkup)[:10])
    return lArticles


def readCanva(sFolder):
    """CANVA (16 December 2026): the help centre's articles, each under the topic page that lists it. Canva writes a
    topic and an article at the same kind of address, /help/<name>/, so a topic page is told by its links: one listing
    eight or more other help pages, with fewer than 40 words of its own for each, is a topic. Articles no topic lists
    are under Other articles. The home page of the help centre is not a topic, since it lists everything."""
    def bIsHub(sUrl, sMarkup, lLinks):
        if re.search(r"/help$", sUrl): return False
        iWords = len(" ".join(stripTags(sMarkup).split()).split())
        return len(lLinks) >= 8 and iWords < 40 * len(lLinks)
    return readHubSite(sFolder, "Canva", bIsHub, r"^https://www\.canva\.com/help/(article/)?[a-z0-9-]+$", "Other articles")


def readFederalAppsList():
    """The rows of federalApps.tsv beside this script: (app, agency, home, source)."""
    sPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "federalApps.tsv")
    lRows = []
    for sLine in readText(sPath).lstrip("\ufeff").replace("\r", "").split("\n")[1:]:
        lParts = sLine.split("\t")
        if len(lParts) == 4 and lParts[3].startswith("https://"): lRows.append(tuple(lParts))
    return lRows


def readFederalApps(sFolder, sOnly=None, iSplit=1500):
    """FEDERAL MOBILE APPS: each app's pages under the app's name. A page's body is its main region. A page of more than
    1,500 words is cut at its second-level headings, each part an article -- BARD Mobile's whole user guide is one page of
    25,000 words, cut at its eight sections -- and a shorter page, such as a page of questions and answers, is one article
    under its own heading. Parts that are only the page's own contents list ("Table of Contents", "On this page", "Jump to
    page content") are left out, and so is a part only for Android, by the collection's rule. Each app's first article
    opens by naming its agency and linking to the app's page. An app with a single article goes under Other apps, since
    a category needs two."""
    lRows = [t for t in readFederalAppsList() if sOnly is None or t[0] == sOnly]
    dByUrl = dict((t[3], t) for t in lRows)
    dManifest = readManifest(sFolder)
    dPerApp, lOrder, lMissing = {}, [], []
    for tRow in lRows:
        sApp, sAgency, sHome, sSource = tRow
        sName = next((n for n, u in dManifest.items() if u == sSource), "")
        sPath = os.path.join(sFolder, sName) if sName else ""
        if not sPath or not os.path.isfile(sPath):
            lMissing.append(sSource)
            continue
        sTitle, lParts = pageParts(readText(sPath), sSource, sApp, iSplit,
                                   r"(?i)^(table of contents|on this page|jump to page content|related|provide app feedback)$|\bandroid\b(?!.*\b(ios|iphone)\b)")
        if sTitle is None: continue
        if sApp not in dPerApp:
            dPerApp[sApp] = []
            lOrder.append(sApp)
        if lParts and not dPerApp[sApp]:
            sLead = "From the %s. [The app's own page](%s) has its download links." % (sAgency, sHome)
            lParts[0] = (lParts[0][0], [sLead, ""] + lParts[0][1])
        dPerApp[sApp].extend(lParts)
    lArticles = []
    for sApp in lOrder:
        lParts = dPerApp[sApp]
        sCategory = sApp if len(lParts) >= 2 or sOnly else "Other apps"
        for sPartTitle, lBody in lParts:
            sShown = sPartTitle if len(lParts) >= 2 or sApp.lower() in sPartTitle.lower() else "%s: %s" % (sApp, sPartTitle)
            lArticles.append((sCategory, sShown, lBody))
    logging.info("Federal Mobile Apps%s: %d articles from %d apps; pages not in the harvest: %s", " (%s)" % sOnly if sOnly else "",
                 len(lArticles), len(lOrder), ", ".join(lMissing) or "none")
    return lArticles


# EACH FEDERAL APP ITS OWN GUIDE (21 December 2026). By Jamal's rule of that day -- one guide for each app unless the
# apps share essentially one author and each is small -- the six apps of six agencies in FederalMobileApps.md are
# separate guides now, from the same harvest. An app whose pages make fewer than three articles gets no guide, said on
# the console and not a failure; FederalMobileApps.md is retired once each app has its guide or is found too short.
setThinFederalApps = set()
setUngatheredApps = set()


def readFederalApp(sFolder, sApp):
    """ONE FEDERAL APP: its own guide, from the FederalMobileAppsHelp harvest's pages for that app alone.

    CUT AT HEADINGS WHEN NEEDED (21 December 2026, 1.470.16). The build of 16:19 left FEMA, Mobile Passport Control,
    the NPS App and VA: Health and Benefits without guides, though their pages hold 491 to 1,449 words, because a page
    under 1,500 words was one article. A page is now cut at its headings when its app would otherwise have fewer than
    three articles: first at 300 words, then at 150. Tested on that build's harvest: FEMA 3, Mobile Passport Control 6,
    the NPS App 5, VA: Health and Benefits 3."""
    for iSplit in (1500, 300, 150):
        lArticles = readFederalApps(sFolder, sApp, iSplit)
        if len(lArticles) >= 3: break
    iWords = sum(len(" ".join(t[2]).split()) for t in lArticles)
    if not lArticles:
        logging.info("%s: none of its pages is in the harvest, so it waits for a gathering", sApp)
        setUngatheredApps.add(sApp)
        return []
    if len(lArticles) < 3 or iWords < 80:
        setThinFederalApps.add(sApp)
        logging.info("%s: its pages make %d article%s and %d words, too few for a guide of its own, so none is written",
                     sApp, len(lArticles), "" if len(lArticles) == 1 else "s", iWords)
        return []
    return lArticles


def federalAppPlan():
    """The plan entries for the federal apps, one guide each, in federalApps.tsv's order."""
    lEntries, setDone = [], set()
    for sApp, sAgency, sHome, sSource in readFederalAppsList():
        if sApp in setDone: continue
        setDone.add(sApp)
        sPreamble = ("This guide holds what the %s publishes about %s, its free mobile app, gathered from the agency's own "
                     "pages in December 2026. [The app's own page](%s) has its download links.\r\n\r\n"
                     "A section only for Android is not here, by this collection's rule." % (sAgency, sApp, sHome))
        lEntries.append((sApp, "FederalMobileAppsHelp", (lambda sFolder, sName=sApp: readFederalApp(sFolder, sName)),
                         blindAppFile(sApp), "%s help" % sApp, sPreamble))
    return lEntries


def readDougLee(sFolder):
    """DOUG LEE'S PAGES at dlee.org, for Ttcom.md. Each page is one article. Its title is the page's title element
    (else its first heading), with the byline and revision date that follow it on his pages taken off; the body is the
    page after its first heading, with those byline lines dropped. The category comes from the address and the title:
    TTCom for his TeamTalk client's pages, Ham radio scripts for those under /ham/, NVDA add-ons for those under an
    NVDA folder, The JAWS scripts for any page titled as scripts, and Miscellaneous for the rest. A download (a zip,
    an installer, a recording) is not a page and is skipped, and a page found twice, as at www.dlee.org and dlee.org,
    is read once."""
    dManifest = readManifest(sFolder)
    lArticles, setSeen = [], set()
    iSkipped = 0
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        sMarkup = readText(os.path.join(sFolder, sName))
        if not re.search(r"(?i)<(html|body|h1)\b", sMarkup):
            iSkipped += 1
            continue
        sUrl = dManifest.get(sName, "")
        sPath = urllib.parse.urlsplit(sUrl).path.lower() if sUrl else "/" + sName.lower().replace("_", "/")
        oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sMarkup)
        sTitle = stripTags(oTitle.group(1)) if oTitle else ""
        if not sTitle:
            oHeading = re.search(r"(?is)<h1[^>]*>(.*?)</h1>", sMarkup)
            sTitle = stripTags(oHeading.group(1)) if oHeading else ""
        sTitle = re.sub(r"(?i)\s*(\bby\s+)?Doug Lee\b.*$|\s*Last Revised\b.*$", "", " ".join(sTitle.split())).strip(" -:|")
        if not sTitle: continue
        sBody = findBalanced(sMarkup, r"<body[^>]*>", "body") or sMarkup
        # His h2 sections sit under the article's level-three heading, so they become level four; his relative links
        # are resolved against the page's own address.
        lBody = toMarkdown(afterFirstHeading(sBody), 2, sUrl)
        while lBody and (not lBody[0].strip() or re.match(r"(?i)^\W*(by\s+)?(Doug Lee|Last Revised|Revised|Copyright)\b", lBody[0].strip())):
            lBody.pop(0)
        if len(" ".join(lBody).split()) < 40: continue
        sKey = sTitle.lower() + "|" + " ".join(" ".join(lBody).split())[:300]
        if sKey in setSeen: continue
        setSeen.add(sKey)
        # TEAMTALK PAGES TOGETHER (5 December 2026). The first build put the TTCom User's Guide under Miscellaneous: the
        # guide is published twice, at /ttcom/ and /teamtalk/ttcom/beta/, and the copy read first, by file name, was the
        # one under /teamtalk/. Everything under /teamtalk/ -- TTCom, its history, the server box utility, TTConv, Taff,
        # the migration guide, the Qt scripts -- now shares one category with /ttcom/.
        if sPath.startswith("/ttcom") or sPath.startswith("/teamtalk/"): sCategory = "TeamTalk and TTCom"
        elif sPath.startswith("/ham/"): sCategory = "Ham radio scripts"
        elif "/nvda/" in sPath + "/": sCategory = "NVDA add-ons"
        elif re.search(r"(?i)\bscripts?\b", sTitle): sCategory = "The JAWS scripts"
        else: sCategory = sMiscellaneous
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("Doug Lee: %d articles; %d saved files were downloads rather than pages", len(lArticles), iSkipped)
    return lArticles


def readAiContentDescriber(sFolder):
    """AI Content Describer's manual is its GitHub readme, one Markdown file. Its level-two sections are articles, and
    so are the level-three ones under Getting started and Usage, one for each AI service and each way of working.
    Set aside, as written for people changing the add-on's code: Building the add-on, How to translate? and
    Contributions."""
    lFiles = [s for s in sorted(os.listdir(sFolder)) if "readme" in s.lower()]
    if not lFiles: return []
    sText = readText(os.path.join(sFolder, lFiles[0])).replace("\r\n", "\n")
    sText = re.sub(r"^\s*<!-- source:.*?-->\s*\n", "", sText)
    # A link whose words are its own address takes the words before the colon instead; a sample address in
    # quotation marks is an example to type, so it reads as code.
    sText = re.sub(r"(\w[\w -]{0,60}): \[(https?://[^\]]+)\]\(\2\)", r"[\1](\2)", sText)
    sText = re.sub(r'"(https?://localhost[^"]*)"', r"`\1`", sText)
    lLines = [sLine.rstrip() for sLine in sText.split("\n")]
    while lLines and not lLines[0].strip(): lLines.pop(0)
    if lLines and lLines[0].startswith("# "): lLines.pop(0)
    lIntro, lSections = splitMarkdown(lLines, "##")
    dSections = dict(lSections)
    lSetAside = [s for s in ("Building the add-on", "How to translate?", "Contributions") if s in dSections]
    lArticles = [("About the add-on", "What it does", lIntro)]
    for sName in ("Features", "Use case", "Models"):
        if sName in dSections: lArticles.append(("About the add-on", sName, dSections[sName]))
    for sParent, sCategory in (("Getting started", "Setting up a model"), ("Usage", "Using the add-on")):
        if sParent not in dSections: continue
        lLead, lSubsections = splitMarkdown(dSections[sParent], "###")
        lArticles.append((sCategory, sParent, lLead))
        for sTitle, lBody in lSubsections: lArticles.append((sCategory, sTitle.rstrip(":"), lBody))
    if "Dependencies" in dSections: lArticles.append(("Using the add-on", "Dependencies", dSections["Dependencies"]))
    logging.info("AI Content Describer: %d articles from %s; set aside as developer material: %s",
                 len(lArticles), lFiles[0], ", ".join(lSetAside) or "none")
    return lArticles



# THE NOVEMBER 2026 LIST (14 November 2026): Guide, Learning Ally and LibriVox, gathered by build_release's harvestQueue.

def pageText(sMarkup):
    """A page's words, for telling copies apart: its main region without markup, spacing made even."""
    sMain = findBalanced(sMarkup, r"<main[^>]*>", "main") or sMarkup
    return re.sub(r"\s+", " ", stripTags(re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", sMain))).strip()


def readGuide(sFolder):
    """Guide (guideinteraction.com) is a small site of plain pages. Each page's first heading names it, since every
    page's title is the same tagline. Its support pages are the help; the front page holds the questions people ask;
    the blog announces each release, which is where Guide says what a version added, so the posts are kept in a
    category of their own, as Hartgen's announcements were. The blog's index, a list of the posts, is left out."""
    lArticles, setSeen = [], set()
    for sName in sorted(os.listdir(sFolder)):
        if not sName.endswith(".html"): continue
        oPath = re.match(r"www\.guideinteraction\.com(?:_(support|blog|about|organizations)(?:_(.+))?)?\.html$", sName)
        if not oPath: continue
        sArea, sSlug = oPath.group(1) or "", oPath.group(2) or ""
        if sArea == "blog" and not sSlug: continue
        sMarkup = readText(os.path.join(sFolder, sName))
        sMain = findBalanced(sMarkup, r"<main[^>]*>", "main")
        if not sMain: continue
        sText = pageText(sMarkup)
        if sText in setSeen: continue
        setSeen.add(sText)
        lHeadings = [stripTags(s) for s in re.findall(r"(?is)<h[12][^>]*>(.*?)</h[12]>", sMain)]
        if not sArea:
            # THE FRONT PAGE'S QUESTIONS ARE A MANTINE ACCORDION: each question is the label inside a button, and its
            # answer the content of the panel after it. Each pair is an article; the page above them is the overview.
            iFaq = sMain.find("mantine-Accordion-root")
            sFaq = sMain[iFaq:] if iFaq >= 0 else ""
            for oMatch in re.finditer(r'(?is)<span[^>]*mantine-Accordion-label[^>]*>(.*?)</span>', sFaq):
                sAnswer = findBalanced(sFaq[oMatch.end():], r'<div[^>]*mantine-Accordion-content', "div")
                if sAnswer: lArticles.append(("Questions people ask", stripTags(oMatch.group(1)), toMarkdown(sAnswer, 0, "https://www.guideinteraction.com/")))
            if iFaq >= 0: sMain = sMain[:sMain.rfind("<h1", 0, iFaq) if sMain.rfind("<h1", 0, iFaq) >= 0 else iFaq]
            sCategory, sTitle = "About Guide", "What Guide is"
        elif sArea in ("about", "organizations"):
            sCategory, sTitle = "About Guide", {"about": "About the company", "organizations": "Guide for organizations"}[sArea]
        elif sArea == "support" and not sSlug:
            sCategory, sTitle = "Using Guide", "Support"
        else:
            sCategory = "Using Guide" if sArea == "support" else "Releases and news"
            sTitle = lHeadings[0] if lHeadings else sSlug.replace("-", " ").capitalize()
        lBody = toMarkdown(sMain, 0, "https://www.guideinteraction.com/")
        if len(" ".join(lBody).split()) < 40: continue
        lArticles.append((sCategory, sTitle, lBody))
    return lArticles


def readLearningAlly(sFolder):
    """Learning Ally's help centre is one page of questions, each a details element whose summary is the question,
    under group headings (School Resources, Tech Support and others); learningally.org/help and /help/techsupport
    serve that same page, so it is read once. The integration pages for schools (Clever, ClassLink, Google sign-on,
    rostering) are articles of their own. The membership page that says "You're all set" confirms a purchase and is
    not help."""
    lArticles, setQuestions = [], set()
    lPages = sorted(s for s in os.listdir(sFolder) if s.endswith(".html"))
    for sName in lPages:
        sMarkup = readText(os.path.join(sFolder, sName))
        sMain = findBalanced(sMarkup, r"<main[^>]*>", "main")
        if not sMain: continue
        if '<details class="la-faq__item"' in sMain:
            sGroup = "Frequently asked questions"
            for oMatch in re.finditer(r'(?is)<h3[^>]*la-faqhub__group[^>]*>(.*?)</h3>|<details class="la-faq__item">\s*<summary>(.*?)</summary>', sMain):
                if oMatch.group(1) is not None:
                    sGroup = stripTags(oMatch.group(1))
                    continue
                sQuestion = stripTags(oMatch.group(2))
                if sQuestion.lower() in setQuestions: continue
                setQuestions.add(sQuestion.lower())
                sAnswer = findBalanced(sMain[oMatch.end():], r'<div[^>]*class="la-faq__answer"', "div")
                if not sAnswer: continue
                lArticles.append((sGroup, sQuestion, toMarkdown(sAnswer, 0, "https://learningally.org/help/")))
            continue
        lHeadings = [stripTags(s) for s in re.findall(r"(?is)<h[12][^>]*>(.*?)</h[12]>", sMain)]
        sTitle = lHeadings[0] if lHeadings else ""
        if not sTitle or re.search(r"(?i)you.re all set", sTitle): continue
        lBody = toMarkdown(sMain, 0, "https://learningally.org/help/")
        if len(" ".join(lBody).split()) < 40: continue
        lArticles.append(("Schools and integrations", sTitle, lBody))
    return lArticles


# LibriVox's wiki: what is kept and where. Every page is read through readDocsSite (the article is mw-content-text).
lLibriVoxLeftOut = [r"^staff picks", r"^great books of the western world", r"^recordings of books on the ambleside",
                    r"^boy scout", r"^penguin.s great ideas", r"^52 books", r"^exercises in knitting", r"^spotlight on",
                    r"^featured weekly", r"^archives$", r"^donat", r"^librivox in the news", r"^initial database design",
                    r"^how to update the mw", r"^torrent todo", r"^review of iriver", r"^anniversary podcast",
                    r"^any soldier", r"^prison donations", r"^librivox and ebay", r"^main page$", r"^audacity 4$",
                    r"^audacity$", r"^guides from a sound engineer", r"^how to find a reader", r"^thank you$",
                    r"^catalog project", r"^cleanup crew", r"^banners and buttons", r"^book resources",
                    r"^example 1 minute test responses", r"^peegee.s script", r"^kmerline"]
lLibriVoxCategories = [
    (r"(?i)(how to listen|how to get librivox|podcast|cd player|digital audio player|bittorrent|torrent|m4b|id3|"
     r"choosing a|what is id3)", "Listening to LibriVox"),
    (r"(?i)(proof.?listen|checker)", "Proof-listening"),
    (r"(?i)(dramatic|play coordinator|voice character)", "Dramatic readings"),
    (r"(?i)(coordinator|\bbc\b|\bmc\b|catalog|word count|solo project|shepherd|thanking a reader|cd covers|covers)",
     "Coordinating a recording"),
    (r"(?i)(audacity|noise|editing|edit |de-essing|amplif|levell|replaygain|peaks|hum|silence|compression|"
     r"splitting|split with|merging|slowing|cutting audio|audio processing|garageband|editing method|measuring volume)",
     "Editing audio"),
    (r"(?i)(record|1-minute test|microphone|vocal booth|equipment|tech specs|pronunciation|accents|software we use|"
     r"newbie|what if i suck|computer performance|send your recording|volunteer)", "Recording for LibriVox"),
    (r"(?i)(policy|policies|copyright|public domain|disclaimer|artificial intelligence|forum|language policy|rules|"
     r"glossary|questions and answers|misc q|faq|librivox|how librivox works|promotional|instructional videos)",
     "About LibriVox and its rules"),
]


def isEnglishText(sText):
    """True when a page reads as English. LibriVox's wiki carries its guides in nine languages under their own titles
    (Anleitung zum Aufnehmen, Guide pour les débutants, 新手录音指南), which no address can tell apart. A page is
    taken as another language when Chinese, Japanese or Korean characters are a fifth of its letters, or when the
    commonest words of another language outnumber those of English; a share of English words alone was too strict
    for pages that are mostly tables or lists, such as Software We Use."""
    iCjk = len(re.findall(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", sText))
    iLetters = len(re.findall(r"[^\W\d_]", sText))
    if iLetters and iCjk / float(iLetters) > 0.2: return False
    lWords = re.findall(r"[^\W\d_']+", sText.lower())
    setEnglish = {"the", "and", "to", "of", "you", "is", "in", "that", "it", "for", "your", "this", "with", "are", "be"}
    setOther = {"der", "die", "und", "das", "ist", "nicht", "mit", "le", "la", "les", "et", "des", "est", "une", "pour",
                "el", "los", "las", "que", "y", "por", "una", "para", "o", "os", "um", "uma", "não", "il", "di", "che",
                "è", "per", "ang", "mga", "sa", "na", "ng", "de", "het", "een", "en", "van", "je"}
    iEnglish = sum(1 for s in lWords if s in setEnglish)
    iOther = sum(1 for s in lWords if s in setOther)
    return iEnglish >= iOther


def readLibriVox(sFolder):
    """LibriVox's help is its wiki. Pages saved twice, under /index.php/Title and ?title=Title, are read once; pages in
    other languages, lists of recommended books, archived announcements and the wiki's own housekeeping are left out
    and counted. Categories come from what each page is about, since the wiki gives these pages no trail."""
    lArticles, setSeen = [], set()
    iCopies = iLanguages = iLists = 0
    for sCategory, sTitle, lBody in readDocsSite(sFolder, None, r"(?i)(action=|oldid=|printable=)"):
        sTitle = re.sub(r"\s*-\s*Librivox wiki$", "", sTitle).strip()
        if sTitle.lower() in setSeen:
            iCopies += 1
            continue
        setSeen.add(sTitle.lower())
        sText = " ".join(lBody)
        if any(re.search(s, sTitle.lower()) for s in lLibriVoxLeftOut):
            iLists += 1
            continue
        if not isEnglishText(sText) or not isEnglishText(sTitle):
            iLanguages += 1
            continue
        sCategory = sMiscellaneous
        for sPattern, sLabel in lLibriVoxCategories:
            if re.search(sPattern, sTitle):
                sCategory = sLabel
                break
        lArticles.append((sCategory, sTitle, lBody))
    logging.info("LibriVox: %d articles; left out %d copies, %d pages in other languages, %d book lists, archives and housekeeping pages",
                 len(lArticles), iCopies, iLanguages, iLists)
    return lArticles


# NVDA COACH (12 November 2026): an NVDA add-on, not a web estate. Its course is six chapters of lesson files inside the
# add-on (globalPlugins\nvdaCoach\lessons\en\*.json), and its own user guide and resources page sit in doc\en.

dNvdaKeyNames = {"downarrow": "Down Arrow", "leftarrow": "Left Arrow", "numpadenter": "Numpad Enter", "pagedown": "Page Down",
                 "pageup": "Page Up", "return": "Enter", "rightarrow": "Right Arrow", "uparrow": "Up Arrow"}
lsCoachGuideSkipped = ["lessons included", "what's new", "acknowledgments", "contact the developer"]


def coachKeys(sGesture):
    """kb:control+downArrow -> Control+Down Arrow."""
    sKeys = re.sub(r"^kb(\([^)]*\))?:", "", sGesture)
    return "+".join(dNvdaKeyNames.get(s.lower(), s.upper() if len(s) == 1 else s[:1].upper() + s[1:]) for s in sKeys.split("+"))


def coachStep(dStep, iNumber):
    """One lesson step as Markdown lines: what to do, the keys, what happens, the hints, any practice text."""
    lLines = ["#### Step %d" % iNumber, ""]
    for sPara in re.split(r"\n\s*\n", (dStep.get("instruction") or "").strip()): lLines += [sPara.strip(), ""]
    lsKeys = []
    for sGesture in dStep.get("expectedGestures") or []:
        sKey = coachKeys(sGesture)
        if sKey not in lsKeys: lsKeys.append(sKey)
    if lsKeys: lLines += ["Keys: " + " or ".join(lsKeys) + ".", ""]
    if dStep.get("successMessage"): lLines += ["When it works: " + dStep["successMessage"].strip(), ""]
    lsHints = [h.strip() for h in (dStep.get("hints") or []) if h and h.strip()]
    # The Coach's F2 cycles the list of hints; a single older "hint" field is used only when a step has no list.
    if not lsHints and dStep.get("hint") and dStep["hint"].strip(): lsHints = [dStep["hint"].strip()]
    if lsHints: lLines += ["Hints:", ""] + ["- " + h for h in lsHints] + [""]
    if dStep.get("practiceText"):
        # One quoted paragraph a line: Markdown would otherwise run the practice lines together.
        lsPractice = [s.strip() for s in dStep["practiceText"].strip().split("\n") if s.strip()]
        lLines += ["Practice text:", ""] + [s for sLine in lsPractice for s in ("> " + sLine, ">")][:-1] + [""]
    return lLines


def readNVDACoach(sFolder):
    """NVDA Coach's course from the newest .nvda-addon in its harvest folder: an About category from the add-on's user
    guide and resources page (less the lesson list, the old release notes and the thanks, which the course itself and
    the repository cover), then one category per chapter in course order, one article per lesson numbered so the
    builder's alphabetical order keeps the course's order (Lesson 1.01, 1.02 ...)."""
    import zipfile
    lsAddons = sorted((s for s in os.listdir(sFolder) if s.lower().endswith(".nvda-addon")),
                      key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s.lower())])
    if not lsAddons: return []
    sAddon = os.path.join(sFolder, lsAddons[-1])
    oZip = zipfile.ZipFile(sAddon)
    sManifest = oZip.read("manifest.ini").decode("utf-8-sig", "replace")
    dManifest = dict((m.group(1).strip(), m.group(2).strip().strip('"')) for m in re.finditer(r"(?m)^(\w+)\s*=\s*(.*)$", sManifest))
    lArticles = []
    lArticles.append(("About NVDA Coach", "About this guide", [
        "Built from NVDA Coach %s, the add-on file %s. It needs NVDA %s or later, and was tested through NVDA %s." % (
            dManifest.get("version", "?"), lsAddons[-1], dManifest.get("minimumNVDAVersion", "?"), dManifest.get("lastTestedNVDAVersion", "?")), "",
        "Each lesson below is laid out as the Coach presents it: one step at a time, with the keys the step expects, what the Coach says when it works, and the hints F2 gives. In the Coach itself, F1 repeats a step and F3 skips it."]))
    for sDoc in ("doc/en/readme.html", "doc/en/resources.html"):
        if sDoc not in oZip.namelist(): continue
        sHtml = oZip.read(sDoc).decode("utf-8-sig", "replace")
        sBody = re.sub(r"(?is)^.*?<body[^>]*>|</body>.*$", "", sHtml)
        for oSection in re.finditer(r"(?is)<h2[^>]*>(.*?)</h2>(.*?)(?=<h2|$)", sBody):
            sTitle = stripTags(oSection.group(1))
            if sTitle.lower() in lsCoachGuideSkipped: continue
            lBody = toMarkdown(oSection.group(2), 0, dManifest.get("url", ""))
            if len(" ".join(lBody).split()) >= 5: lArticles.append(("About NVDA Coach", sTitle, lBody))
    lsChapters = sorted((s for s in oZip.namelist() if re.match(r"globalPlugins/nvdaCoach/lessons/en/[^/]+\.json$", s)))
    lChapters = [json.loads(oZip.read(s).decode("utf-8-sig")) for s in lsChapters]
    iSteps = 0
    for dChapter in sorted(lChapters, key=lambda d: d.get("order", 99)):
        iChapter = dChapter.get("order", 0)
        sCategory = "Chapter %d: %s" % (iChapter, dChapter.get("title", ""))
        for iLesson, dLesson in enumerate(sorted(dChapter.get("lessons", []), key=lambda d: d.get("order", 99)), 1):
            lBody = []
            if iLesson == 1 and dChapter.get("description"): lBody += ["*" + dChapter["description"].strip() + "*", ""]
            for iStep, dStep in enumerate(dLesson.get("steps", []), 1):
                lBody += coachStep(dStep, iStep)
                iSteps += 1
            lArticles.append((sCategory, "Lesson %d.%02d: %s" % (iChapter, iLesson, dLesson.get("title", "")), lBody))
    logging.info("NVDA Coach %s from %s: %d chapters, %d lessons, %d steps, %d About articles", dManifest.get("version"),
                 lsAddons[-1], len(lChapters), sum(len(d.get("lessons", [])) for d in lChapters), iSteps,
                 sum(1 for t in lArticles if t[0] == "About NVDA Coach"))
    return lArticles


# THE HOMER LAYOUT FOR A COLLECTION OF GUIDES (version 2, 11 November 2026).
#
# Before, every harvester wrote its pages, its archive and a fixed-name log beside itself, so a collection's top
# filled with get*Help scripts, harvest folders, archives and logs, and copies of kit scripts. The build settles that
# once, logging every move and never overwriting: harvesters go to scripts; harvest folders to data\harvests, which
# the builder reads and a harvester resumes over; harvest archives to results, an output; logs to logs; and copies
# of the kit's own scripts, which only drift, to notes\retired. Guides, the ReadMe, the License and the project's own
# files are left where they are.

lsHomerFolders = ["configs", "data", "help", "logs", "notes", "results", "scripts", "templates"]
lsKitScripts = ["buildguide", "buildmagazines", "buildnewguides", "checkguides", "cleanfeedback", "fixpages",
                "getllmsguide", "makeharvester"]
lsLocalLines = ["*.md", "data/", "LocalFiles.txt", "RepoFiles.txt", "results/", "scripts/"]
lsRepoLines = []   # what the repository holds is the .htm pages; scripts are local (1.208.0)


def moveInto(sSource, sFolder, lMoves):
    """Moves one file or folder into sFolder without overwriting: a name already there gains -2, -3 and so on."""
    os.makedirs(sFolder, exist_ok=True)
    sName = os.path.basename(sSource)
    sTarget = os.path.join(sFolder, sName)
    iNext = 2
    while os.path.exists(sTarget):
        sStem, sExtension = os.path.splitext(sName)
        sTarget = os.path.join(sFolder, "%s-%d%s" % (sStem, iNext, sExtension))
        iNext += 1
    shutil.move(sSource, sTarget)
    lMoves.append((sSource, sTarget))
    logging.info("MOVED %s -> %s", sSource, sTarget)
    return sTarget


def ensureLines(sPath, lsWanted, lsUnwanted, sHeader):
    """Adds each wanted line a list file lacks, and removes each unwanted one. Creates the file only when sHeader is
    given. Returns a short account for the log, or "" when nothing changed."""
    if not os.path.isfile(sPath):
        if not sHeader: return ""
        sText = ""
    else:
        sText = io.open(sPath, "rb").read().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    lLines = sText.split("\n") if sText else []
    lsHave = [sLine.strip().replace("\\", "/").lower() for sLine in lLines]
    lAdded = [sWanted for sWanted in lsWanted if sWanted.lower() not in lsHave]
    lKept = [sLine for sLine in lLines if sLine.strip().replace("\\", "/").lower() not in [s.lower() for s in lsUnwanted]]
    lRemoved = len(lLines) - len(lKept)
    if not lAdded and not lRemoved: return ""
    if not lLines and sHeader: lKept = sHeader.split("\n")
    while lKept and not lKept[-1].strip(): lKept.pop()
    sOut = "\n".join(lKept + lAdded) + "\n"
    io.open(sPath, "wb").write(b"\xef\xbb\xbf" + sOut.replace("\n", "\r\n").encode("utf-8"))
    return "%s: added %s; removed %d line%s" % (os.path.basename(sPath), ", ".join(lAdded) or "nothing", lRemoved, "" if lRemoved == 1 else "s")


# dGuideRenames: guides whose file name is renamed once by the build, old name to new.
# Juto (5 December 2026): the Jutoh ebook editor's guide was saved as Juto.md, a letter short of its product's name.
dGuideRenames = {"Drive": "GoogleDrive", "Juto": "Jutoh"}


def settleLayout(sRoot):
    """Moves an older collection's loose files into the Homer folders. Returns the list of (source, target)."""
    lMoves, lsRetired = [], []
    for sName in sorted(os.listdir(sRoot)):
        sPath = os.path.join(sRoot, sName)
        sLower = sName.lower()
        sStem, sExtension = os.path.splitext(sLower)
        if os.path.isdir(sPath):
            if sName.startswith(".") or sLower in lsHomerFolders: continue
            if os.path.isfile(os.path.join(sPath, "manifest.txt")) or re.match(r"^.+(help|faqs|guide)\d*$", sLower):
                sHarvests = os.path.join(sRoot, "data", "harvests")
                sTarget = os.path.join(sHarvests, sName)
                if not os.path.exists(sTarget):
                    moveInto(sPath, sHarvests, lMoves)
                    continue
                # A later harvest of the same estate already lives in data\harvests: its pages win, and any page only
                # the older folder holds joins them.
                for sFile in sorted(os.listdir(sPath)):
                    if not os.path.exists(os.path.join(sTarget, sFile)): moveInto(os.path.join(sPath, sFile), sTarget, lMoves)
                if not os.listdir(sPath): os.rmdir(sPath)
                else: moveInto(sPath, os.path.join(sRoot, "notes", "retired"), lMoves)
            continue
        if sExtension in (".py", ".cmd") and sStem in lsKitScripts:
            moveInto(sPath, os.path.join(sRoot, "notes", "retired"), lMoves)
            lsRetired.append(sName)
        elif sExtension in (".py", ".cmd") and sLower.startswith("get"):
            sScripts = os.path.join(sRoot, "scripts")
            if os.path.exists(os.path.join(sScripts, sName)):
                moveInto(sPath, os.path.join(sRoot, "notes", "retired"), lMoves)
                lsRetired.append(sName)
            else:
                moveInto(sPath, sScripts, lMoves)
                lsRetired.append(sName)
        elif sExtension == ".log":
            moveInto(sPath, os.path.join(sRoot, "logs"), lMoves)
        elif sExtension == ".zip" and re.match(r"^.+(help|faqs)\d*(_part\d+)?\.zip$", sLower) and not sLower.endswith("_guide.zip"):
            moveInto(sPath, os.path.join(sRoot, "results"), lMoves)
    # THE scripts FOLDER HOLDS THE COLLECTION'S OWN SCRIPTS (1.208.0): its harvesters and the kit tools the build
    # refreshes there. A copy of an app-help-guide skill script (cleanFeedback.py, buildGuide, makeHarvester,
    # getLlmsGuide.py), which runs from the kit, and removeStrays.cmd, a one-off whose three deletions were done, go to
    # notes\\retired; Python's __pycache__ is deleted. The scripts\\getLlmsGuide.cmd wrapper stays: it runs the kit's.
    sScripts = os.path.join(sRoot, "scripts")
    if os.path.isdir(sScripts):
        for sName in sorted(os.listdir(sScripts)):
            sPath = os.path.join(sScripts, sName)
            sStem, sExtension = os.path.splitext(sName.lower())
            if sName == "__pycache__" and os.path.isdir(sPath):
                shutil.rmtree(sPath, ignore_errors=True)
                logging.info("DELETED %s: Python's cache, remade when needed", sPath)
            elif (sStem in ("buildguide", "buildmagazines", "cleanfeedback", "makeharvester") and sExtension in (".py", ".cmd")) \
                    or sName.lower() in ("getllmsguide.py", "removestrays.cmd"):
                moveInto(sPath, os.path.join(sRoot, "notes", "retired"), lMoves)
    # A GUIDE'S NAME SPELLS OUT ITS PRODUCT (30 November 2026, Jamal's rule of 27 November: Google.md became
    # GoogleApp.md). The Google Drive guide, gathered in August, was still Drive.md and Drive.htm, a name that does not
    # say whose drive. Each pair here is renamed once, with any link to the old page in the ReadMe pointed at the new.
    for sOld, sNew in dGuideRenames.items():
        for sExtension in (".md", ".htm"):
            sFrom, sTo = os.path.join(sRoot, sOld + sExtension), os.path.join(sRoot, sNew + sExtension)
            if os.path.isfile(sFrom) and not os.path.exists(sTo):
                os.rename(sFrom, sTo)
                lMoves.append((sFrom, sTo))
                logging.info("RENAMED %s to %s: a guide's name spells out its product", sFrom, sTo)
        sReadme = os.path.join(sRoot, "README.md")
        if os.path.isfile(sReadme):
            sText = io.open(sReadme, "rb").read().decode("utf-8-sig", errors="replace")
            sFixed = re.sub(r"(?<![\w/])" + re.escape(sOld) + r"\.(htm|md)\b", sNew + r".\1", sText)
            if sFixed != sText:
                io.open(sReadme, "wb").write(b"\xef\xbb\xbf" + sFixed.encode("utf-8"))
                logging.info("POINTED README.md's links from %s to %s", sOld, sNew)
    # AN ANNOUNCEMENT IS A DRAFT, NOT A GUIDE (1.208.0): Announce.md and its .htm, written to post about the collection,
    # would have been published with the guides by *.htm.
    for sName in sorted(os.listdir(sRoot)):
        if re.match(r"(?i)^announce.*\.(md|htm)$", sName): moveInto(os.path.join(sRoot, sName), os.path.join(sRoot, "notes", "drafts"), lMoves)
    # A HEADING TAG NAMED IN PROSE STAYS TEXT (1.208.0). The builder has escaped such tags since 12 October, but six
    # guides built before then (Calibre, Craigslist, HumanWare, KindleDirectPublishing, OrgMode, Shopify) still had a
    # bare <h1> in a sentence about headings, which Pandoc made a real heading: up to five level-one headings a page,
    # so check refused the push. Outside code, such a tag is written &lt;h1>, which every reader shows as <h1>; the
    # source becomes newer than its page, so fixPages rebuilds the page in this same build.
    for sName in sorted(os.listdir(sRoot)):
        if not sName.lower().endswith(".md"): continue
        sPath = os.path.join(sRoot, sName)
        sText = io.open(sPath, "rb").read().decode("utf-8-sig", errors="replace")
        lLines, iFence, iFixed = sText.split("\n"), 0, 0
        for iLine, sLine in enumerate(lLines):
            oFence = re.match(r"\s*(`{3,})", sLine)
            if oFence:
                iRun = len(oFence.group(1))
                if not iFence: iFence = iRun
                elif iRun >= iFence: iFence = 0
                continue
            # An indented line is a code block in Markdown, where an entity would show literally (RevealJs' examples).
            if iFence or re.match(r"( {4}|\t)", sLine) or ("<h" not in sLine.lower() and "</h" not in sLine.lower()): continue
            lParts = re.split(r"(`[^`]*`)", sLine)
            for iPart in range(0, len(lParts), 2):
                lParts[iPart], iCount = re.subn(r"(?i)<(?=/?h[1-6](\s[^>]*)?>)", "&lt;", lParts[iPart])
                iFixed += iCount
            lLines[iLine] = "".join(lParts)
        if iFixed:
            io.open(sPath, "wb").write(b"\xef\xbb\xbf" + "\n".join(lLines).encode("utf-8"))
            logging.info("ESCAPED %d heading tag%s named in the prose of %s", iFixed, "" if iFixed == 1 else "s", sName)
    # SPONSOR BANNERS AND INVISIBLE SPACES LEAVE EVERY GUIDE (5 December 2026). The Joplin guide, made before these
    # readers, opened 141 of its articles with a row of linked pictures -- "Donate using PayPal", "Sponsor on GitHub",
    # "Become a patron" -- and carried 950 zero-width spaces, which Docusaurus puts after each heading and a screen
    # reader may say as "blank" or stop on. Any guide is cleaned here: a line made only of linked pictures that asks
    # for money goes, and a zero-width space outside code goes. The source becomes newer than its page, so fixPages
    # rebuilds the page in this same build.
    for sName in sorted(os.listdir(sRoot)):
        if not sName.lower().endswith(".md"): continue
        sPath = os.path.join(sRoot, sName)
        sText = io.open(sPath, "rb").read().decode("utf-8-sig", errors="replace")
        if "\u200b" not in sText and "(image:" not in sText: continue
        lLines, iFence, iBanners, iSpaces, lOut = sText.split("\n"), 0, 0, 0, []
        for sLine in lLines:
            oFence = re.match(r"\s*(`{3,})", sLine)
            if oFence:
                iRun = len(oFence.group(1))
                if not iFence: iFence = iRun
                elif iRun >= iFence: iFence = 0
                lOut.append(sLine)
                continue
            if not iFence:
                sBare = re.sub(r"\[\(image:[^\]]*\)\]\([^)]*\)", "", sLine).strip()
                if not sBare and re.search(r"(?i)\(image:[^)]*(donat|sponsor|patron|paypal|buy me a coffee|ko-fi)", sLine):
                    iBanners += 1
                    continue
                if "\u200b" in sLine:
                    iSpaces += sLine.count("\u200b")
                    sLine = sLine.replace("\u200b", "")
            lOut.append(sLine)
        if iBanners or iSpaces:
            io.open(sPath, "wb").write(b"\xef\xbb\xbf" + "\n".join(lOut).encode("utf-8"))
            logging.info("CLEANED %s: %d sponsor banner%s and %d zero-width space%s", sName, iBanners, "" if iBanners == 1 else "s", iSpaces, "" if iSpaces == 1 else "s")
    sLocal = ensureLines(os.path.join(sRoot, "LocalFiles.txt"), lsLocalLines, [],
                         "# LocalFiles.txt -- what belongs to this collection on this disk, but never in the repository.\n"
                         "# Harvested pages are kept in data\\harvests for the next build; harvest archives are outputs.")
    if sLocal: logging.info("SETTLED %s", sLocal)
    sRepo = ensureLines(os.path.join(sRoot, "RepoFiles.txt"), lsRepoLines, lsRetired + ["LocalFiles.txt", "RepoFiles.txt", "scripts/", "*.md"], "")
    if sRepo: logging.info("SETTLED %s", sRepo)
    return lMoves


def startLog(sRoot, sCollection, sTask):
    """Opens this run's log, logs\\<Collection>-<task>-<stamp>.log, in UTF-8 with a byte order mark and Windows line
    endings, and returns its path."""
    sLogs = os.path.join(sRoot, "logs")
    os.makedirs(sLogs, exist_ok=True)
    sStamp = time.strftime("%Y%m%d-%H%M%S")
    sLogPath = os.path.join(sLogs, "%s-%s-%s.log" % (sCollection, sTask, sStamp))
    iSame = 2
    while os.path.exists(sLogPath):
        sLogPath = os.path.join(sLogs, "%s-%s-%s-%d.log" % (sCollection, sTask, sStamp, iSame))
        iSame += 1
    oHandler = logging.StreamHandler(io.open(sLogPath, "w", encoding="utf-8-sig", newline="\r\n", errors="backslashreplace"))
    oHandler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logging.getLogger().addHandler(oHandler)
    logging.getLogger().setLevel(logging.INFO)
    return sLogPath


def newestTime(sFolder):
    """When a harvest was gathered. THE GATHERING, NOT THE FILES (15 November 2026): harvestQueue's --trim rewrites
    request.txt to note the trimming, so every trimmed harvest looked newer than its guide, and the build of 12:12 that
    day set about rebuilding all six Microsoft guides in silence until it was stopped. request.txt's finished= time is
    when the pages were gathered, and trimming leaves it alone; manifest.txt's date serves a harvest without one, and
    only a harvest with neither is walked file by file, which across the collection took 24 seconds."""
    dRequest = {}
    sRequest = os.path.join(sFolder, "request.txt")
    if os.path.isfile(sRequest):
        for sLine in readText(sRequest).splitlines():
            if "=" in sLine: dRequest[sLine.split("=", 1)[0].strip().lower()] = sLine.split("=", 1)[1].strip()
    if dRequest.get("finished"):
        try: return time.mktime(datetime.datetime.strptime(dRequest["finished"][:19], "%Y-%m-%d %H:%M:%S").timetuple())
        except ValueError: pass
    sManifest = os.path.join(sFolder, "manifest.txt")
    if os.path.isfile(sManifest): return os.path.getmtime(sManifest)
    nNewest = 0.0
    for sDir, lDirs, lFiles in os.walk(sFolder):
        for sFile in lFiles: nNewest = max(nNewest, os.path.getmtime(os.path.join(sDir, sFile)))
    return nNewest


def kitFolder():
    """The kit this script belongs to: scripts -> app-help-guide -> skills -> .claude -> the kit."""
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))


def pruneHarvests(sParent, sOutput, lPlan, lResults):
    """HARVESTS GO ONCE THEIR GUIDES ARE BUILT (23 November 2026, Jamal's request). data\\harvests held every page
    every harvester saved, and it takes much room. After a build, a harvest folder is deleted when every guide in the
    plan read from it is built and passes its gates: built clean in this run, or already current and passing its gates
    when checked now. Its gathering is first recorded in data\\harvested.inix by the kit's harvestQueue (version 6), so
    the next build does not gather it again. Every older gathering set aside as <Folder>-before-<day> is deleted too.
    A harvest still being gathered (request.txt without finished) is kept. A guide whose reader changes later is
    gathered again by asking for it with a later asked= day; the build says so. Each deletion is logged with its size."""
    if os.path.basename(os.path.normpath(sParent)).lower() != "harvests" or not os.path.isdir(sParent): return 0
    sData = os.path.dirname(os.path.normpath(sParent))
    try:
        import importlib.util
        oSpec = importlib.util.spec_from_file_location("harvestQueue", os.path.join(os.path.dirname(os.path.abspath(__file__)), "harvestQueue.py"))
        oQueue = importlib.util.module_from_spec(oSpec)
        oSpec.loader.exec_module(oQueue)
    except Exception as oError:
        logging.error("prune: harvestQueue could not be loaded, so no harvest was deleted: %s", oError)
        return 0
    def folderSize(sDir):
        iSize = 0
        for sRoot, lsDirs, lsFiles in os.walk(sDir):
            for sName in lsFiles:
                try: iSize += os.path.getsize(os.path.join(sRoot, sName))
                except OSError: pass
        return iSize
    dBuilt = {t[0]: t[3] for t in lResults}
    dFolderOk = {}
    for sProduct, sFolder, functionRead, sFile, sTitle, sPreamble in lPlan:
        sGuide = os.path.join(sOutput, sFile)
        # ONLY GUIDES WITH A HARVEST HERE (1 December 2026): the question is whether a harvest may be deleted, so a
        # guide whose harvest is already gone has nothing to decide. Checking those 140 guides wrote 287 GATE FAILED
        # lines into every build's log, and the release check reported buildGuide as FAILED for guides it never built.
        if not os.path.isdir(os.path.join(sParent, sFolder)): continue
        if sFolder == "BlindAppsHelp" and (sProduct in setThinBlindApps or sProduct in setGroupedBlindApps): bOk = True
        elif sFolder == "FederalMobileAppsHelp" and sProduct in setThinFederalApps: bOk = True
        elif sProduct in dBuilt: bOk = dBuilt[sProduct] == 0
        elif os.path.isfile(sGuide):
            try:
                # AS WRITTEN, LINE ENDINGS AND ALL (1.287.2): the gates split a guide at its Windows line endings, as
                # buildGuide writes it. This check turned them into bare line feeds first, so every guide read as one
                # line, its contents ran to the end of the file, and 346 guides failed a gate here that they had
                # passed when built -- in every build's log, and keeping their harvests from being deleted.
                sText = io.open(sGuide, "rb").read().decode("utf-8-sig", "replace")
                bOk = not runGates(sProduct, sGuide, sText)
            except Exception: bOk = False
        else: bOk = False
        dFolderOk[sFolder] = dFolderOk.get(sFolder, True) and bOk
    lDeleted, iFreed = [], 0
    for sFolder in sorted(os.listdir(sParent), key=str.lower):
        sHarvest = os.path.join(sParent, sFolder)
        if not os.path.isdir(sHarvest): continue
        if "-before-" in sFolder: sWhy = "an older gathering set aside"
        elif dFolderOk.get(sFolder):
            dRequest = oQueue.readRequest(sHarvest)
            if dRequest and not dRequest.get("finished"):
                logging.info("prune: %s kept, since its gathering has not finished", sFolder)
                continue
            if dRequest: oQueue.writeRecord(sData, sFolder, dRequest)
            sWhy = "its guides are built and clean"
        else: continue
        iSize = folderSize(sHarvest)
        try:
            shutil.rmtree(sHarvest)
        except Exception as oError:
            logging.error("prune: %s could not be deleted: %s", sFolder, oError)
            continue
        lDeleted.append(sFolder)
        iFreed += iSize
        logging.info("prune: deleted %s, %.1f MB, since %s", sFolder, iSize / 1e6, sWhy)
    if lDeleted:
        print("Deleted %d harvest%s whose guides are built, freeing %.0f MB; data\\harvested.inix keeps the record." % (
            len(lDeleted), "" if len(lDeleted) == 1 else "s", iFreed / 1e6), flush=True)
    logging.info("prune: %d deleted, %.1f MB freed", len(lDeleted), iFreed / 1e6)
    return len(lDeleted)


def main():
    """Builds the guides whose harvests are here, gates each one, and reports what passed."""
    lArgs = sys.argv[1:]
    bBuild = "--build" in lArgs
    bChanged = bBuild or "--changed" in lArgs
    lPlain = [s for s in lArgs if not s.startswith("--")]
    if bBuild:
        sOutput = os.path.abspath(lPlain[0] if lPlain else os.getcwd())
        sParent = os.path.join(sOutput, "data", "harvests")
        lOnly = lPlain[1:]
    else:
        sOutput = os.path.abspath(lPlain[1] if len(lPlain) > 1 else ".")
        sHarvests = os.path.join(sOutput, "data", "harvests")
        sParent = os.path.abspath(lPlain[0]) if lPlain else (sHarvests if os.path.isdir(sHarvests) else os.path.abspath("."))
        lOnly = lPlain[2:]
    sCollection = os.path.basename(sOutput.rstrip("\\/")) or "Guides"
    sLogPath = startLog(sOutput, sCollection, "buildGuide")
    logging.info("buildGuide.py version 2; script %s", os.path.abspath(__file__))
    logging.info("Python %s at %s on %s; working directory %s; command line %s", platform.python_version(), sys.executable,
                 platform.platform(), os.getcwd(), " ".join(sys.argv))
    logging.info("settings: build %s; changed only %s; harvests %s; guides %s; products %s", bBuild, bChanged, sParent,
                 sOutput, ", ".join(lOnly) or "all")
    if bBuild:
        lMoves = settleLayout(sOutput)
        if lMoves: print("Settled the Homer layout: %d item%s moved; the log names each." % (len(lMoves), "" if len(lMoves) == 1 else "s"))
    lPlan = [
        ("The Atlantic", "AtlanticHelp", readZendesk, "Atlantic.md", "The Atlantic help",
         "This guide holds The Atlantic's own reader help, gathered from the publisher's own listing on 18 August 2026, so every article arrived with its title, its section and its body. It covers subscriptions, accounts, apps, newsletters and the archive rather than The Atlantic's journalism."),
        ("New Scientist", "NewScientistHelp", readNewScientist, "NewScientist.md", "New Scientist help",
         "New Scientist publishes its reader help as one long page of questions and answers rather than as separate articles. This guide holds that page, one question per heading, gathered on 18 August 2026. The categories are New Scientist's own."),
        ("Snopes", "SnopesHelp", readSnopes, "Snopes.md", "Snopes help",
         "Snopes publishes its reader help as one page of collapsible questions. This guide holds that page, one question per heading, gathered on 18 August 2026. The categories are the section titles Snopes prints above each group."),
        ("Scientific American", "SciAmHelp", readSciAm, "ScientificAmerican.md", "Scientific American reader help",
         "Scientific American publishes its reader help as a single contact page covering subscriptions, permissions and reprints. This guide holds that page, gathered on 18 August 2026, and it is short because the source is short."),
        ("The Nation", "NationHelp", readNation, "TheNation.md", "The Nation reader help",
         "The Nation publishes its reader help across two pages: a set of frequently asked questions about reading and subscribing, and a second set about donations. This guide holds both, gathered on 18 August 2026."),
        ("Nature", "NatureHelp", readNature, "Nature.md", "Nature help",
         "This guide holds the help that Springer Nature publishes for readers, authors, reviewers and librarians of Nature and its sister journals, gathered on 18 August 2026. The categories are the publisher's own, taken from the trail printed above each article. Material written for librarians and institutions is kept under its own headings rather than left out, so a reader can skip it but does not lose it."),
        ("Fire TV", "FireTvHelp", readFireTv, "FireTv.md", "Fire TV help",
         "This guide holds the help Amazon publishes for Fire TV, gathered on 18 August 2026. Amazon publishes one help estate covering everything it sells, so the gathering was held to Fire TV by reading each page's own heading before following its links, and the build sets aside any page whose title and trail never mention Fire TV. The categories are Amazon's own, taken from the trail printed above each article.\r\n\r\nThe guide covers the streaming sticks and boxes, Fire TV built into televisions and soundbars, the remotes, profiles, settings, app and playback problems, and the Recast recorder. It does not cover Amazon's other devices or its shopping account, which are documented elsewhere in the same estate.\r\n\r\nFour pages are deliberately left out. Amazon publishes the open-source software licences for its devices as help articles, and the one for the Fire TV Recast alone runs to nearly 150,000 words of package names and licence text — half again as long as everything else here put together. Safety and compliance pages are kept, because those are real device documentation; only the licence lists are gone."),
        # ECHO SHOW (1 December 2026): Jamal's new Echo Show 11, from Amazon's one help tree, as Fire TV was.
        ("Echo Show", "EchoShowHelp", readEchoShow, "EchoShow.md", "Echo Show 11 help",
         "This guide holds the help Amazon publishes for the Echo Show 11 (2025 release) and for the features it shares with other Echo devices with a screen, gathered from amazon.com in December 2026. It covers setting up, using and fixing the Echo Show, and its accessibility features, with Amazon's full guide to VoiceView, the screen reader built into the Echo Show. VoiceView is under Accessibility for Alexa. The categories are Amazon's own, taken from the trail printed above each article.\r\n\r\nAmazon publishes one help estate covering everything it sells, so the gathering was held to the Echo Show and its accessibility pages, and the build sets aside any page that never mentions them. Left out on purpose: pages written only for another Echo Show model, the Echo Spot or the Echo Hub, since their buttons and VoiceView gestures differ from the Echo Show 11; pages for Fire TV and Fire tablets, Android-only pages, and the open-source licence lists Amazon publishes as help articles. Pages that name no model, written for every Echo device with a screen, are kept.\r\n\r\nAlexa itself, Fire TV and Amazon Music have guides of their own in this collection. Amazon now offers two versions of Alexa on the Echo Show 11, the original Alexa and Alexa+, and some steps differ between them; where they do, Amazon's article says which is which."),
        # SCHEMA.ORG (1 December 2026): asked for on 30 November; its first gathering kept 14 of 31 pages.
        ("SchemaOrg", "SchemaOrgHelp", readSchemaOrg, "SchemaOrg.md", "Schema.org help",
         "This guide holds the schema.org project's own documentation and a selection of its type definitions, gathered from schema.org in December 2026. Schema.org is a shared vocabulary that web pages use to describe things such as a job posting, a book, a recipe or an event in a form programs can read; DbDo's templates read it to fill in records from a page. Documentation holds the getting-started guide, the FAQ, how schema.org works, its data model, its style guide, the full list of types, and schema.org's notes on particular subjects: cars, banks, datasets, health and medicine, hotels and COVID hospital data. Types holds the twenty types this collection's readers care about, from Article and Book to JobPosting, MusicAlbum, RadioStation and Recipe. Each type lists its properties, grouped by the more general type each comes from, with the kind of value it expects and what it means.\r\n\r\nLeft out on purpose: the other eight hundred or so type pages, which make a reference to look things up in rather than a guide to read; the pages for developers and the vocabulary downloads; the release history; the terms of use; the usage statistics; the feedback form; and the pages about retired extensions. The categories are this guide's own, since schema.org offers no grouping beyond documentation and types."),
        ("Rolling Stone", "RollingStoneHelp", readRollingStone, "RollingStone.md", "Rolling Stone subscriber help",
         "Rolling Stone publishes its reader help as a handful of separate pages rather than a help centre, and this guide holds them, gathered on 18 August 2026: the customer service page, the digital subscription questions, the app questions and the charts questions. Its addresses took three attempts to find, because the obvious ones do not exist."),
        ("Airbnb", "AirbnbHelp", readAirbnb, "Airbnb.md", "Airbnb help",
         "This guide holds Airbnb's own help articles, gathered on 18 August 2026. Airbnb writes for guests and for hosts in one estate, and both are here under their own headings, so a reader who only stays in places can skip what is written for people who let them.\r\n\r\nThe run stopped at its ceiling of 1,500 pages with 489 addresses still queued, so this is most of the estate rather than all of it. A second run would resume where this one stopped."),
        ("Verizon devices", "VerizonHelp", readVerizonDevices, "VerizonDevices.md", "Verizon device guides",
         "This guide holds the part of Verizon's knowledge base that is written about individual devices: phones, tablets, watches, hotspots and home internet equipment, each with its own set of articles. It was gathered on 18 August 2026 and separated from the rest because the two halves answer different questions — this one tells you how to do something on a particular handset, and its companion, Verizon.md, covers plans, billing, accounts and the network.\r\n\r\nThe categories are Verizon's own device names. Verizon publishes a fresh set for every device it sells, so this guide is a large slice of that material rather than all of it, and a device released after the gathering date will not be here."),
        ("Verizon", "VerizonHelp", readVerizonService, "Verizon.md", "Verizon support",
         "This guide holds Verizon's own support articles, gathered on 18 August 2026, including its accessibility page: the accessible formats it offers, the equipment it supports and how to reach its disability support team.\r\n\r\nArticles written about individual handsets are not here; they are in the companion guide, VerizonDevices.md, because the two halves answer different questions and together they run to nearly three million words. Everything else Verizon publishes for a customer is in this one: plans, billing, accounts, home internet, the network, international use and accessibility."),
        ("Internet Archive", "ArchiveHelp", readInternetArchive, "InternetArchive.md", "Internet Archive help",
         "This guide holds the Internet Archive's own help, gathered on 18 August 2026: the Wayback Machine, uploading and managing items, borrowing books from Open Library, searching, accounts and the problems people most often meet. It was found by accident while probing for old-time radio archives, which is worth saying because the collection had no volume for a service this widely used."),
        ("T-Mobile", "TMobileHelp", readTMobile, "TMobile.md", "T-Mobile support",
         "This guide holds T-Mobile's own support articles, gathered on 18 August 2026. The categories are T-Mobile's own, taken from the trail it prints above each article, so a reader can go straight to devices, plans, billing or account questions.\r\n\r\nOne page is missing and should be named: T-Mobile's accessibility support page answered a probe a few hours before this run and then returned 404 to the run itself, so what it says about accessible bill formats and its dedicated accessibility team is not here. Everything else the support tree links to is."),
        ("AT&T", "AttHelp", readAtt, "Att.md", "AT&T support",
         "This guide holds AT&T's own support articles, gathered on 18 August 2026. The categories are AT&T's own, taken from the trail printed above each article, so a reader can go straight to wireless, internet or television.\r\n\r\nThis is one slice of a very large estate rather than the whole of it: the run followed the support tree from its front page and stopped when the queue ran dry, so anything AT&T publishes only behind a search box is not here."),
        ("Freedom Scientific", "FreedomScientificHelp", readFreedomScientific, "FreedomScientific.md", "Freedom Scientific help and training",
         "This guide holds what Freedom Scientific publishes for the people who use JAWS, ZoomText and Fusion, gathered on 18 August 2026 from its support and training pages.\r\n\r\nTwo of its parts are whole courses rather than help articles: Surf's Up teaches web navigation with JAWS lesson by lesson, and the teachers' lessons train the people who teach it. Both are kept in full and named as courses, because they are the most substantial free training this publisher offers.\r\n\r\nOne thing is not here and is worth knowing: the JAWS, ZoomText and Fusion user guides live in a separate documentation centre that draws its pages in the browser, so a plain request cannot read them. That remains the single most useful thing this collection does not have."),
        ("Sword and Scale", "SwordAndScaleHelp", readSwordAndScale, "SwordAndScale.md", "Sword and Scale help",
         "This guide holds the help that Sword and Scale publishes for its listeners and members, gathered on 18 August 2026. It covers the ad-free feeds, the Plus membership, apps and podcast players, billing and account questions. The categories are the publisher's own folders.\r\n\r\nOne thing to know before reading: Sword and Scale is a true crime podcast, and a few answers mention the nature of its content in passing. Nothing here describes a case."),
        ("Jira", "JiraHelp", readAtlassian, "Jira.md", "Jira help",
         "This guide holds Atlassian's own documentation for Jira, gathered on 18 August 2026. The categories are Atlassian's own, taken from the trail printed above each article.\r\n\r\nJira is used by whole teams, so its documentation covers the person working through a board and the person administering the project in the same estate. Administration material is kept under its own headings rather than left out, so a reader can skip it without losing it."),
        ("Confluence", "ConfluenceHelp", readAtlassian, "Confluence.md", "Confluence help",
         "This guide holds Atlassian's own documentation for Confluence Cloud, gathered on 18 August 2026. The categories are Atlassian's own, taken from the trail printed above each article.\r\n\r\nConfluence is used by whole teams, so its documentation covers the person writing a page and the person administering the site in the same estate. Administration material is kept under its own headings rather than left out, so a reader can skip it without losing it."),
        ("The Moth", "MothHelp", readMoth, "TheMoth.md", "The Moth help",
         "The Moth publishes its answers for listeners, members and storytellers as one page of collapsible questions, and this guide holds them, gathered on 18 August 2026. The categories are The Moth's own headings on that page."),
        ("Furnished Finder", "FurnishedFinderHelp", readZendesk, "FurnishedFinder.md", "Furnished Finder and KeyCheck help",
         "This guide holds Furnished Finder's own help, gathered on 18 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It serves landlords and travellers alike, and both sides are here: listings and tenant screening as much as searching and booking.\r\n\r\nKeyCheck is Furnished Finder's sister company, and its help is published inside the same help centre rather than separately, so it is in this guide too — six articles name it in their titles and about forty mention it. Two limits worth knowing: tenant screening and credit reports are run by TransUnion, and several answers hand the reader off to them for disputes and identity checks; and rent payments have been moving from KeyCheck and Stripe to Baselane, so anything about paying or collecting rent should be checked against the live help centre before it is relied on."),
        ("Poe", "PoeHelp", readPoe, "Poe.md", "Poe help",
         "Poe publishes its help as five long frequently-asked-questions pages rather than as separate articles. This guide takes each of those pages apart at its own questions, so that every question is a heading a reader can jump to, and each page's title becomes the category. Gathered on 18 August 2026 from the publisher's own listing."),
        ("Substack", "SubstackHelp", readZendesk, "Substack.md", "Substack help",
         "This guide holds Substack's own help for readers and for writers, gathered on 18 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. A reader looking only for how to manage subscriptions can skip the sections written for publishers, which are named as such."),
        ("mpv", "MpvHelp", readMpv, "Mpv.md", "mpv help",
         "mpv publishes its whole documentation as a single reference manual, and this guide takes that manual apart so it can be read a section at a time: the manual's own parts are the categories and its sections are the articles. Gathered on 20 August 2026 from the stable manual, together with the installation page.\r\n\r\nmpv is driven from the command line and a configuration file, so this guide is technical in places: it describes the options you can pass it, the keys it responds to, and how to write those choices into a configuration file. No programming is assumed anywhere in it.\r\n\r\nThe parts of the manual that do assume programming are deliberately left out — the Lua and JavaScript scripting interfaces, the C plugin headers, the JSON protocol for driving mpv from another program, and the library for embedding it. Those are written for people building software with mpv rather than for people using it. The unreleased master manual is not here either."),
        ("Gmail", "GmailHelp", readGoogleMeet, "Gmail.md", "Gmail help",
         "This guide holds Google's own help for Gmail, gathered on 9 September 2026. The categories are Google's own topics, taken from the trail above each article.\r\n\r\nGoogle writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. A reader on a phone can go straight to the version that matches."),
        ("Google Meet", "GoogleMeetHelp", readGoogleMeet, "GoogleMeet.md", "Google Meet help",
         "This guide holds Google's own help for Meet, gathered on 20 August 2026. The categories are Google's own topics, taken from the trail above each article.\r\n\r\nGoogle writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. A reader on a phone can go straight to the version that matches."),
        ("Zapier", "ZapierHelp", readZendesk, "Zapier.md", "Zapier help",
         "This guide holds Zapier's own help, gathered on 20 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body.\r\n\r\nMuch of it is about the services Zapier connects rather than about Zapier itself, and those articles are kept under their own headings rather than left out: a reader wanting to connect one particular application will find it named. The rest covers building and fixing Zaps, tables, interfaces, agents, accounts and billing."),
        ("Stack Overflow", "StackHelp", readStack, "StackOverflow.md", "Stack Overflow help",
         "This guide holds Stack Overflow's own help centre, gathered on 24 August 2026: asking and answering, reputation and privileges, editing and reviewing, moderation, accounts, and the rules of the site.\r\n\r\nEvery site in the Stack Exchange network — Super User, Ask Ubuntu and the rest — serves this same help centre with its own name substituted in, so this one guide covers them all. Its badge pages are not here: there are 445 of them, each a single sentence saying what earns that badge, and they are a list rather than help."),
        ("Org mode", "OrgModeHelp", readOrgMode, "OrgMode.md", "Org mode help",
         "This guide holds Org mode's own manual and its compact guide, gathered on 24 August 2026 — outlines and headings, to-do lists, tags and properties, agendas, dates and times, tables, exporting and publishing.\r\n\r\nOrg mode runs inside Emacs, so some of what it describes assumes that editor. The manual itself is written for people organising notes and writing documents rather than for people extending Emacs, which is why it is here."),
        ("TaskRabbit", "TaskRabbitHelp", readZendesk, "TaskRabbit.md", "TaskRabbit help",
         "This guide holds TaskRabbit's own help, gathered on 30 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It covers booking a Tasker, prices and payment, cancellations and the Happiness Pledge, and the Tasker side of the service is kept under its own headings."),
        ("Angi", "AngiHelp", readAngi, "Angi.md", "Angi help",
         "This guide holds the questions Angi answers about its own service, gathered on 30 August 2026 — memberships, pricing and payments, pro badges and reviews, screening and certification, project support, accounts and security.\r\n\r\nAngi was Angie's List until 2021 and has since absorbed HomeAdvisor, so a reader looking for either name will find the answers here. Angi's library of home-improvement articles is not in this guide: it is editorial writing about home projects rather than help with using Angi."),
        ("Craigslist", "CraigslistHelp", readCraigslist, "Craigslist.md", "Craigslist help",
         "This guide holds Craigslist's own help, gathered on 30 August 2026 — posting and renewing, paying for a posting where a fee applies, accounts, searching, flags and community moderation, what may not be posted, and its scams and personal safety pages.\r\n\r\nCraigslist runs hundreds of city sites and each serves this same help under its own name, so this one guide covers them all."),
        ("Bitwarden", "BitwardenHelp", readBitwarden, "Bitwarden.md", "Bitwarden help",
         "This guide holds Bitwarden's own help for people keeping their passwords, gathered on 9 September 2026: the vault and its items, generating passwords, two-step login and passkeys, the browser extension, the mobile and desktop apps, importing and exporting, sharing, and accounts and subscriptions.\r\n\r\nBitwarden documents two different readers in one place — the person keeping passwords and the person running a company's server. The second half is not here: single sign-on connectors, self-hosting, deployment and the command-line tools are for administrators, and this collection is for users."),
        ("ElevenLabs", "ElevenLabsHelp", readZendesk, "ElevenLabs.md", "ElevenLabs help",
         "This guide holds ElevenLabs's own help, gathered on 9 September 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It covers speech synthesis and voices, pronunciation, the Studio for long-form audio, the mobile apps, subscriptions and billing, and what ElevenLabs says about voice cloning and consent.\r\n\r\nIts developer documentation is not here. That is written for people calling its interface from code; this guide is for people using the product."),
        ("Udio", "UdioHelp", readUdio, "Udio.md", "Udio help",
         "This guide holds Udio's own help, gathered on 9 September 2026 — making and extending songs, accounts and subscriptions, downloads and stems, and what Udio says about ownership and commercial use.\r\n\r\nSuno, the service Udio is most often compared with, has a guide of its own in this collection."),
        ("Envision", "EnvisionHelp", readZendesk, "Envision.md", "Envision help",
         "This guide holds Envision's own help, gathered on 9 September 2026 from the publisher's own listing, so every article arrived with its title, its section and its body.\r\n\r\nIt covers four products in one estate: the Envision App, the Envision Glasses, Envision Ally and the Envision Companion. Each has its own headings, so a reader who has only the app can skip the rest."),
        ("Suno", "SunoHelp", readSuno, "Suno.md", "Suno help",
         "This guide holds Suno's own help, gathered on 9 September 2026: making music, credits and subscriptions, the Studio workstation, publishing and sharing, and what Suno says about ownership and licensing of the songs it makes.\r\n\r\nThose rights questions are unsettled outside this guide, and nothing here is legal advice: it is what the publisher tells its users, gathered on the date above."),
        ("Android accessibility", "LookoutHelp", readAndroidAccessibility, "AndroidAccessibility.md", "Android accessibility help, including Lookout",
         "This guide holds Google's own help for the accessibility features of Android, gathered on 9 September 2026: TalkBack, Lookout, Voice Access, Switch Access and Camera Switches, Sound Notifications, Live Transcribe, braille support, and the display and hearing settings.\r\n\r\nLookout is here rather than in a guide of its own because Google does not give it one: it is documented inside this centre alongside everything else. Its pages are gathered in full and sit under their own headings.\r\n\r\nJAWS, NVDA and Narrator have guides of their own in this collection, so the four screen readers can be read side by side — TalkBack being Android's."),
        ("Plain language", "PlainLanguageHelp", readPlainLanguage, "PlainLanguage.md", "The federal plain language guidelines",
         "This guide holds the United States government's plain-language guidance, gathered on 6 September 2026. The site that used to publish it, plainlanguage.gov, now redirects to digital.gov, and this is that guidance at its new home.\r\n\r\nIt covers the principles — writing for your reader, organising, keeping sentences short and simple, avoiding jargon — then writing style and special cases, then design: headings, lists, links, tables and visuals. It ends with how to test whether writing is actually understood, by usability testing, paraphrase testing and comparative studies.\r\n\r\nThis is the standard behind the Plain Writing Act of 2010, and it is the one volume in this collection about how to write the others."),
        ("Quarto", "QuartoHelp", readQuarto, "Quarto.md", "Quarto help",
         "This guide holds Quarto's own documentation, gathered on 25 September 2026: authoring documents, computations in several languages, the output formats it can produce, websites, books, presentations, dashboards and publishing.\r\n\r\nQuarto is built on Pandoc, so this guide sits beside the Pandoc manual in your own work."),
        ("reveal.js", "RevealHelp", readReveal, "RevealJs.md", "reveal.js help",
         "This guide holds reveal.js's own documentation, gathered on 25 September 2026 — setting up a presentation, what a slide can do, and how to control a presentation while giving it.\r\n\r\nPandoc can write reveal.js slides directly, which is why it is here."),
        ("MediaWiki", "MediaWikiHelp", readMediaWiki, "MediaWiki.md", "MediaWiki help",
         "This guide holds MediaWiki's own help pages, gathered on 25 September 2026 — writing and editing pages, talking to other people, finding your way around a wiki, and the settings a reader can change.\r\n\r\nThe developer manual is not here: it documents running and extending a wiki rather than using one. Wikipedia, which runs on MediaWiki, has a guide of its own in this collection."),
        ("Muse", "MuseHelp", readMuse, "Muse.md", "Muse help",
         "This guide holds Meta's own help for Muse, its personal AI agent, gathered on 17 September 2026 — nine days after Muse was released, so expect it to age quickly.\r\n\r\nIt covers what Muse does with your guidance and approval, how connectors work, how it handles privacy, safety and security, and how to manage the data it keeps. Muse can send mail and make purchases on your behalf, so read the approval and connector pages before you connect anything; nothing here is advice, and anything about money should be checked against Meta's own pages on the day.\r\n\r\nMeta refuses ordinary requests for these pages, so they were gathered with a web browser instead. That is why this guide is short: only the pages a browser could reach by following links are here."),
        ("HumanWare", "HumanWareHelp", readHumanWare, "HumanWare.md", "HumanWare help",
         "This guide holds HumanWare's own documentation for the Victor Reader Stream, gathered on 17 September 2026, together with its product support pages.\r\n\r\nHumanWare publishes the same user guide in eight languages as eight separate files. Only the English edition is here; the others are the same book in Arabic, Danish, Dutch, French, German and Swedish."),
        ("Remote Incident Manager", "RimHelp", readRim, "RemoteIncidentManager.md", "Remote Incident Manager help",
         "This guide holds the manual for Remote Incident Manager, the accessible remote desktop tool from Pneuma Solutions, gathered on 17 September 2026. It covers both the Windows and the macOS editions: installing, getting connected as a controller or a target, working with sessions, the dashboard, key commands, plans and troubleshooting.\r\n\r\nRIM's mobile edition, which lets a phone control a computer, is announced but is not yet in the manual. When Pneuma Solutions publishes those pages this guide can be gathered again."),
        ("Google Forms", "GoogleFormsHelp", readGoogleForms, "GoogleForms.md", "Google Forms help",
         "This guide holds Google's own help for Forms, gathered on 17 September 2026. Google documents Forms inside its editors help centre, beside Docs, Sheets and Slides, so only the articles about forms, quizzes, surveys and responses are here."),
        ("Microsoft Forms", "MicrosoftFormsHelp", readMicrosoftForms, "MicrosoftForms.md", "Microsoft Forms help",
         "This guide holds Microsoft's own help for Forms, gathered on 17 September 2026. Microsoft documents Forms inside its Office support pages, so only the articles about forms, quizzes, surveys and responses are here."),
        ("Narrator", "NarratorHelp", readNarrator, "Narrator.md", "The complete guide to Narrator",
         "This guide holds Microsoft's complete guide to Narrator, the screen reader built into Windows, gathered on 31 August 2026 from addresses that carry no version number and are revised in place, so this is the guide as it stood on that date.\r\n\r\nIts chapters run from introducing Narrator through scan mode, reading and navigating, braille, natural voices and customising, and its appendices hold every keyboard command and touch gesture, the supported languages and voices, the supported braille displays, Narrator's sounds, and its update history.\r\n\r\nJAWS, NVDA and their scripting references are in this collection too, so the three Windows screen readers can be read side by side."),
        ("NVDA scripting", "NvdaDevHelp", readNvdaScripting, "NVDAScripting.md", "Writing add-ons and plugins for NVDA",
         "This guide holds two documents from two publishers, gathered on 31 August 2026: NV Access's own NVDA Developer Guide, and the NVDA Add-on Development Guide written by the community add-on team.\r\n\r\nThe developer guide covers app modules, global plugins, the add-on API and its policy, translation, and the internals a plugin may use. The add-on team's guide covers what it takes to build, package and publish an add-on, and is the longer of the two. Read together they answer both halves of the question: what NVDA lets a plugin do, and how to ship one.\r\n\r\nThis guide is an exception to the rule this collection otherwise keeps, and the same exception as JAWSScripting: everything else here is written for someone using a program, and this is written for someone extending one. It is included because scripting a screen reader is how a blind user makes an inaccessible program usable, which is closer to self-defence than to software engineering."),
        ("NVDA", "NvdaHelp", readNvdaGuide, "NVDA.md", "NVDA user guide",
         "This guide holds NV Access's own user guide for NVDA, together with its quick reference of every key command, gathered on 31 August 2026 from the addresses that always point at the current release — version 2026.1.1 at the time of gathering.\r\n\r\nNVDA's changes file was gathered too and is deliberately not here: it is 89,433 words of release notes, more than the user guide itself, and a reader looking for how to use NVDA should not have to walk past every fix since 2006 to reach it. Say the word and it becomes a volume of its own.\r\n\r\nThe JAWS courses and the JAWS scripting reference are in this collection too, so the two screen readers can be read side by side."),
        ("Mermaid", "MermaidHelp", readMermaid, "Mermaid.md", "Mermaid help",
         "This guide holds Mermaid's own documentation, gathered on 30 August 2026. Mermaid turns text into diagrams — flowcharts, sequence diagrams, Gantt charts, mind maps and more — so the diagram's source stays readable, which is why it is worth having.\r\n\r\nThe syntax pages are the bulk of it and the reason to read it: one page for each kind of diagram, describing the words that make it. Mermaid's configuration reference is not here, because it is generated from the source code and written for people extending Mermaid rather than using it."),
        ("Typora", "TyporaHelp", readTypora, "Typora.md", "Typora help",
         "This guide holds Typora's own support pages, gathered on 24 August 2026: writing and formatting in Markdown, exporting to other formats, themes, images, and the diagram and mathematics extensions Typora supports."),
        ("Zettlr", "ZettlrHelp", readZettlr, "Zettlr.md", "Zettlr help",
         "This guide holds Zettlr's own documentation, gathered on 24 August 2026: writing in Markdown, projects and files, citations, exporting through Pandoc, and the editor's own settings."),
        ("TeX Live", "TexLiveHelp2", readTexLive, "TexLive.md", "TeX Live help",
         "This guide holds the TeX Live project's own pages, gathered on 24 August 2026: what TeX Live is, how to install it on Windows and elsewhere, how to keep it up to date, and what its licences and mirrors are.\r\n\r\nA first attempt gathered ten times as much and none of it useful, because the project's site links straight into a mirror of the whole TeX archive. This guide is the documentation itself and nothing below it."),
        ("Org mode", "OrgModeHelp", readOrgMode, "OrgMode.md", "Org mode help",
         "This guide holds Org mode's own manual and its compact guide, gathered on 24 August 2026 — outlines and headings, to-do lists, tags and properties, agendas, dates and times, tables, exporting and publishing.\r\n\r\nOrg mode runs inside Emacs, so some of what it describes assumes that editor. The manual itself is written for people organising notes and writing documents rather than for people extending Emacs, which is why it is here."),
        ("TaskRabbit", "TaskRabbitHelp", readZendesk, "TaskRabbit.md", "TaskRabbit help",
         "This guide holds TaskRabbit's own help, gathered on 30 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It covers booking a Tasker, prices and payment, cancellations and the Happiness Pledge, and the Tasker side of the service is kept under its own headings."),
        ("Angi", "AngiHelp", readAngi, "Angi.md", "Angi help",
         "This guide holds the questions Angi answers about its own service, gathered on 30 August 2026 — memberships, pricing and payments, pro badges and reviews, screening and certification, project support, accounts and security.\r\n\r\nAngi was Angie's List until 2021 and has since absorbed HomeAdvisor, so a reader looking for either name will find the answers here. Angi's library of home-improvement articles is not in this guide: it is editorial writing about home projects rather than help with using Angi."),
        ("Craigslist", "CraigslistHelp", readCraigslist, "Craigslist.md", "Craigslist help",
         "This guide holds Craigslist's own help, gathered on 30 August 2026 — posting and renewing, paying for a posting where a fee applies, accounts, searching, flags and community moderation, what may not be posted, and its scams and personal safety pages.\r\n\r\nCraigslist runs hundreds of city sites and each serves this same help under its own name, so this one guide covers them all."),
        ("Bitwarden", "BitwardenHelp", readBitwarden, "Bitwarden.md", "Bitwarden help",
         "This guide holds Bitwarden's own help for people keeping their passwords, gathered on 9 September 2026: the vault and its items, generating passwords, two-step login and passkeys, the browser extension, the mobile and desktop apps, importing and exporting, sharing, and accounts and subscriptions.\r\n\r\nBitwarden documents two different readers in one place — the person keeping passwords and the person running a company's server. The second half is not here: single sign-on connectors, self-hosting, deployment and the command-line tools are for administrators, and this collection is for users."),
        ("ElevenLabs", "ElevenLabsHelp", readZendesk, "ElevenLabs.md", "ElevenLabs help",
         "This guide holds ElevenLabs's own help, gathered on 9 September 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It covers speech synthesis and voices, pronunciation, the Studio for long-form audio, the mobile apps, subscriptions and billing, and what ElevenLabs says about voice cloning and consent.\r\n\r\nIts developer documentation is not here. That is written for people calling its interface from code; this guide is for people using the product."),
        ("Udio", "UdioHelp", readUdio, "Udio.md", "Udio help",
         "This guide holds Udio's own help, gathered on 9 September 2026 — making and extending songs, accounts and subscriptions, downloads and stems, and what Udio says about ownership and commercial use.\r\n\r\nSuno, the service Udio is most often compared with, has a guide of its own in this collection."),
        ("Envision", "EnvisionHelp", readZendesk, "Envision.md", "Envision help",
         "This guide holds Envision's own help, gathered on 9 September 2026 from the publisher's own listing, so every article arrived with its title, its section and its body.\r\n\r\nIt covers four products in one estate: the Envision App, the Envision Glasses, Envision Ally and the Envision Companion. Each has its own headings, so a reader who has only the app can skip the rest."),
        ("Suno", "SunoHelp", readSuno, "Suno.md", "Suno help",
         "This guide holds Suno's own help, gathered on 9 September 2026: making music, credits and subscriptions, the Studio workstation, publishing and sharing, and what Suno says about ownership and licensing of the songs it makes.\r\n\r\nThose rights questions are unsettled outside this guide, and nothing here is legal advice: it is what the publisher tells its users, gathered on the date above."),
        ("Android accessibility", "LookoutHelp", readAndroidAccessibility, "AndroidAccessibility.md", "Android accessibility help, including Lookout",
         "This guide holds Google's own help for the accessibility features of Android, gathered on 9 September 2026: TalkBack, Lookout, Voice Access, Switch Access and Camera Switches, Sound Notifications, Live Transcribe, braille support, and the display and hearing settings.\r\n\r\nLookout is here rather than in a guide of its own because Google does not give it one: it is documented inside this centre alongside everything else. Its pages are gathered in full and sit under their own headings.\r\n\r\nJAWS, NVDA and Narrator have guides of their own in this collection, so the four screen readers can be read side by side — TalkBack being Android's."),
        ("Plain language", "PlainLanguageHelp", readPlainLanguage, "PlainLanguage.md", "The federal plain language guidelines",
         "This guide holds the United States government's plain-language guidance, gathered on 6 September 2026. The site that used to publish it, plainlanguage.gov, now redirects to digital.gov, and this is that guidance at its new home.\r\n\r\nIt covers the principles — writing for your reader, organising, keeping sentences short and simple, avoiding jargon — then writing style and special cases, then design: headings, lists, links, tables and visuals. It ends with how to test whether writing is actually understood, by usability testing, paraphrase testing and comparative studies.\r\n\r\nThis is the standard behind the Plain Writing Act of 2010, and it is the one volume in this collection about how to write the others."),
        ("Quarto", "QuartoHelp", readQuarto, "Quarto.md", "Quarto help",
         "This guide holds Quarto's own documentation, gathered on 25 September 2026: authoring documents, computations in several languages, the output formats it can produce, websites, books, presentations, dashboards and publishing.\r\n\r\nQuarto is built on Pandoc, so this guide sits beside the Pandoc manual in your own work."),
        ("reveal.js", "RevealHelp", readReveal, "RevealJs.md", "reveal.js help",
         "This guide holds reveal.js's own documentation, gathered on 25 September 2026 — setting up a presentation, what a slide can do, and how to control a presentation while giving it.\r\n\r\nPandoc can write reveal.js slides directly, which is why it is here."),
        ("MediaWiki", "MediaWikiHelp", readMediaWiki, "MediaWiki.md", "MediaWiki help",
         "This guide holds MediaWiki's own help pages, gathered on 25 September 2026 — writing and editing pages, talking to other people, finding your way around a wiki, and the settings a reader can change.\r\n\r\nThe developer manual is not here: it documents running and extending a wiki rather than using one. Wikipedia, which runs on MediaWiki, has a guide of its own in this collection."),
        ("Muse", "MuseHelp", readMuse, "Muse.md", "Muse help",
         "This guide holds Meta's own help for Muse, its personal AI agent, gathered on 17 September 2026 — nine days after Muse was released, so expect it to age quickly.\r\n\r\nIt covers what Muse does with your guidance and approval, how connectors work, how it handles privacy, safety and security, and how to manage the data it keeps. Muse can send mail and make purchases on your behalf, so read the approval and connector pages before you connect anything; nothing here is advice, and anything about money should be checked against Meta's own pages on the day.\r\n\r\nMeta refuses ordinary requests for these pages, so they were gathered with a web browser instead. That is why this guide is short: only the pages a browser could reach by following links are here."),
        ("HumanWare", "HumanWareHelp", readHumanWare, "HumanWare.md", "HumanWare help",
         "This guide holds HumanWare's own documentation for the Victor Reader Stream, gathered on 17 September 2026, together with its product support pages.\r\n\r\nHumanWare publishes the same user guide in eight languages as eight separate files. Only the English edition is here; the others are the same book in Arabic, Danish, Dutch, French, German and Swedish."),
        ("Remote Incident Manager", "RimHelp", readRim, "RemoteIncidentManager.md", "Remote Incident Manager help",
         "This guide holds the manual for Remote Incident Manager, the accessible remote desktop tool from Pneuma Solutions, gathered on 17 September 2026. It covers both the Windows and the macOS editions: installing, getting connected as a controller or a target, working with sessions, the dashboard, key commands, plans and troubleshooting.\r\n\r\nRIM's mobile edition, which lets a phone control a computer, is announced but is not yet in the manual. When Pneuma Solutions publishes those pages this guide can be gathered again."),
        ("Google Forms", "GoogleFormsHelp", readGoogleForms, "GoogleForms.md", "Google Forms help",
         "This guide holds Google's own help for Forms, gathered on 17 September 2026. Google documents Forms inside its editors help centre, beside Docs, Sheets and Slides, so only the articles about forms, quizzes, surveys and responses are here."),
        ("Microsoft Forms", "MicrosoftFormsHelp", readMicrosoftForms, "MicrosoftForms.md", "Microsoft Forms help",
         "This guide holds Microsoft's own help for Forms, gathered on 17 September 2026. Microsoft documents Forms inside its Office support pages, so only the articles about forms, quizzes, surveys and responses are here."),
        ("Narrator", "NarratorHelp", readNarrator, "Narrator.md", "The complete guide to Narrator",
         "This guide holds Microsoft's complete guide to Narrator, the screen reader built into Windows, gathered on 31 August 2026 from addresses that carry no version number and are revised in place, so this is the guide as it stood on that date.\r\n\r\nIts chapters run from introducing Narrator through scan mode, reading and navigating, braille, natural voices and customising, and its appendices hold every keyboard command and touch gesture, the supported languages and voices, the supported braille displays, Narrator's sounds, and its update history.\r\n\r\nJAWS, NVDA and their scripting references are in this collection too, so the three Windows screen readers can be read side by side."),
        ("NVDA scripting", "NvdaDevHelp", readNvdaScripting, "NVDAScripting.md", "Writing add-ons and plugins for NVDA",
         "This guide holds two documents from two publishers, gathered on 31 August 2026: NV Access's own NVDA Developer Guide, and the NVDA Add-on Development Guide written by the community add-on team.\r\n\r\nThe developer guide covers app modules, global plugins, the add-on API and its policy, translation, and the internals a plugin may use. The add-on team's guide covers what it takes to build, package and publish an add-on, and is the longer of the two. Read together they answer both halves of the question: what NVDA lets a plugin do, and how to ship one.\r\n\r\nThis guide is an exception to the rule this collection otherwise keeps, and the same exception as JAWSScripting: everything else here is written for someone using a program, and this is written for someone extending one. It is included because scripting a screen reader is how a blind user makes an inaccessible program usable, which is closer to self-defence than to software engineering."),
        ("NVDA", "NvdaHelp", readNvdaGuide, "NVDA.md", "NVDA user guide",
         "This guide holds NV Access's own user guide for NVDA, together with its quick reference of every key command, gathered on 31 August 2026 from the addresses that always point at the current release — version 2026.1.1 at the time of gathering.\r\n\r\nNVDA's changes file was gathered too and is deliberately not here: it is 89,433 words of release notes, more than the user guide itself, and a reader looking for how to use NVDA should not have to walk past every fix since 2006 to reach it. Say the word and it becomes a volume of its own.\r\n\r\nThe JAWS courses and the JAWS scripting reference are in this collection too, so the two screen readers can be read side by side."),
        ("Mermaid", "MermaidHelp", readMermaid, "Mermaid.md", "Mermaid help",
         "This guide holds Mermaid's own documentation, gathered on 30 August 2026. Mermaid turns text into diagrams — flowcharts, sequence diagrams, Gantt charts, mind maps and more — so the diagram's source stays readable, which is why it is worth having.\r\n\r\nThe syntax pages are the bulk of it and the reason to read it: one page for each kind of diagram, describing the words that make it. Mermaid's configuration reference is not here, because it is generated from the source code and written for people extending Mermaid rather than using it."),
        ("Letos (formerly SQLiteStudio)", "LetosHelp", readLetos, "Letos.md", "Letos (formerly SQLiteStudio) help",
         "This guide holds the documentation of Letos, the free, open-source SQLite database manager known until 2026 as SQLiteStudio, gathered from its GitHub wiki in December 2026: its user manual, a page a topic -- the SQL editor, custom functions and collations, code snippets, extensions, populating tables, DDL history, the diagram editor -- and its questions page. Pages on building and translating it are left out."),
        ("DB Browser for SQLite", "DbBrowserHelp", readDbBrowser, "DbBrowser.md", "DB Browser for SQLite help",
         "This guide holds the documentation of DB Browser for SQLite (DB4S), the free, open-source tool with a spreadsheet-like view of SQLite databases, gathered from its GitHub wiki in December 2026: browsing and editing data, executing SQL, keyboard shortcuts, encrypted databases and the rest of the pages for its users. Pages on building and releasing it are left out."),
        ("DBeaver", "DbeaverHelp", readDbeaver, "DBeaver.md", "DBeaver help",
         "This guide holds the documentation of DBeaver Community, the free, open-source database tool for many kinds of databases, gathered from dbeaver.com in December 2026, current release only: its Accessibility Guide and keyboard shortcuts first, then connections and drivers, the SQL editor, viewing and editing data, database objects, diagrams, moving data, tasks and its other features. Pages about its paid editions and its cloud service are left out."),
        ("Notepad++", "NotepadPlusPlusHelp", readNotepadPlusPlus, "NotepadPlusPlus.md", "Notepad++ help",
         "This guide holds the Notepad++ User Manual, the free Windows text and source-code editor's own documentation, gathered from npp-user-manual.org, a page for each section of the manual: files, editing, searching, sessions, macros, the Run menu, plugins, settings and programming languages. It replaces a July guide that had lost its keyboard shortcuts."),
        ("Typora", "TyporaHelp", readTypora, "Typora.md", "Typora help",
         "This guide holds Typora's own support pages, gathered on 24 August 2026 — writing and editing in Markdown, images and diagrams, themes, exporting, and the licence."),
        ("Zettlr", "ZettlrHelp", readZettlr, "Zettlr.md", "Zettlr help",
         "This guide holds Zettlr's own documentation, gathered on 24 August 2026 — its editor, its sidebar and file management, citations, exporting through Pandoc, and its settings."),
        ("TeX Live", "TexLiveHelp2", readTexLive, "TexLive.md", "TeX Live help",
         "This guide holds TeX Live's own documentation pages, gathered on 24 August 2026: what it is, how to install it on Windows and elsewhere, how to keep it up to date, and how it is built.\r\n\r\nMiKTeX, the other LaTeX distribution most Windows users meet, has a guide of its own in this collection."),
        ("Jupyter", "JupyterHelp", readJupyter, "Jupyter.md", "Jupyter help",
         "This guide holds the part of Jupyter's documentation written for people using it, gathered on 23 August 2026: installing it, starting it, running a notebook server, and working with notebooks.\r\n\r\nMost of what the Jupyter project publishes is about the project itself — its governance, its meetings, how to contribute code — and none of that is here, because this collection is for people using software rather than building it. Pandoc reads and writes Jupyter notebooks, which is why the volume exists at all."),
        ("MiKTeX", "MiktexHelp", readMiktex, "Miktex.md", "MiKTeX help",
         "This guide holds MiKTeX's own help, gathered on 23 August 2026: its frequently asked questions, its how-to pages and its manual. MiKTeX is the LaTeX distribution most Windows users install, and it is what Pandoc calls on to make a PDF unless another engine is chosen."),
        ("Calibre", "CalibreHelp", readCalibre, "Calibre.md", "The calibre manual",
         "This guide holds calibre's own manual, gathered on 23 August 2026 — managing an ebook library, converting between formats, the ebook viewer and editor, the content server, and fetching news.\r\n\r\nTwo parts of the manual are deliberately not here: its translated editions, which repeat the English in other languages, and its source-code listings, which document calibre's internals for people writing code rather than reading books."),
        ("EndNote", "EndNoteHelp", readEndNote, "EndNote.md", "EndNote online help",
         "This guide holds EndNote's own online help, gathered on 23 August 2026. It documents EndNote online — collecting references, organising a library, citing them in a document, and the fields of every reference type EndNote knows.\r\n\r\nClarivate's separate knowledge base is not here and could not be: every page of it is drawn in the browser after loading, so a plain request sees nothing. This older help system is the part that answers. Zotero and Mendeley, the two products people most often compare EndNote with, have guides of their own in this collection."),
        ("Mendeley", "MendeleyHelp", readMendeley, "Mendeley.md", "Mendeley help",
         "This guide holds the help Elsevier publishes for Mendeley, gathered on 23 August 2026 — the reference manager, the web library, the Word plugin and the browser importer.\r\n\r\nEndNote and Zotero, the two products people most often compare Mendeley with, have guides of their own in this collection."),
        ("IFTTT", "IftttHelp", readZendesk, "Ifttt.md", "IFTTT help",
         "This guide holds IFTTT's own help, gathered on 20 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It covers making and troubleshooting applets, connecting services, the paid plans and the developer platform."),
        ("Todoist", "TodoistHelp", readTodoist, "Todoist.md", "Todoist help",
         "This guide holds Todoist's own help articles, gathered on 20 August 2026. The categories are Todoist's own, taken from the trail above each article."),
        ("Microsoft To Do", "MicrosoftToDoHelp", readMicrosoftToDo, "MicrosoftToDo.md", "Microsoft To Do help",
         "This guide holds Microsoft's own help for To Do, gathered on 20 August 2026. Microsoft publishes everything it sells in one support tree, so the gathering was held to To Do by reading each page's own heading before following its links.\r\n\r\nIt is a small volume, and that is the product rather than the gathering: Microsoft documents To Do briefly."),
        ("Handshake", "HandshakeHelp", readZendesk, "Handshake.md", "Handshake help",
         "This guide holds Handshake's own help, gathered on 19 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body.\r\n\r\nHandshake writes for three audiences in one estate: students and graduates looking for work, employers recruiting them, and the university careers staff who run it. All three are here under their own headings, so a student can skip the recruiter material without it being lost. The community forum is not here, since those posts are other users answering each other rather than the publisher's own words."),
        ("CNBC", "CnbcHelp", readZendesk, "Cnbc.md", "CNBC help",
         "This guide holds CNBC's own help for its readers and subscribers, gathered on 19 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It covers accounts and subscriptions, the apps, live television and streaming, newsletters, and CNBC Pro."),
        ("CQ Roll Call", "CqRollCallHelp", readZendesk, "CqRollCall.md", "CQ Roll Call help",
         "This guide holds the help CQ Roll Call publishes for people using its legislative tracking and news services, gathered on 19 August 2026 from the publisher's own listing. CQ Federal is the largest part of it."),
        ("Khan Academy", "KhanAcademyHelp", readZendesk, "KhanAcademy.md", "Khan Academy help",
         "This guide holds Khan Academy's own help, gathered on 18 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It is written for learners, teachers, parents and school administrators in one estate, and all of it is kept under its own headings — the teacher and parent material is likely to be the most useful part to anyone helping a student.\r\n\r\nThe community forum is not here. Those posts are other users answering each other rather than the publisher's own words, and this collection has held that line throughout."),
        ("Udemy", "UdemyHelp", readZendesk, "Udemy.md", "Udemy help",
         "This guide holds Udemy's own help, gathered on 18 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It is written for learners and for instructors in one estate: the instructor material is kept under its own headings, so a reader who only takes courses can skip it.\r\n\r\nOne thing worth knowing: as of May 2026 Udemy and Coursera are the same company, though they remain separate platforms with separate help. Udemy's own help says so, and this guide covers Udemy alone."),
        ("iHeartRadio", "IHeartHelp", readZendesk, "IHeartRadio.md", "iHeartRadio help",
         "This guide holds iHeartRadio's own help for listeners, gathered on 18 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It covers accounts and subscriptions, live radio and podcasts, playlists, the apps, cars and smart speakers, and what to do when something will not play."),
        ("Medium", "MediumHelp", readZendesk, "Medium.md", "Medium help",
         "This guide holds Medium's own help for readers and writers, gathered on 18 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It covers accounts and membership, reading and following, writing and publishing, publications, partner earnings and the apps."),
        ("Reddit", "RedditHelp", readZendesk, "Reddit.md", "Reddit help",
         "This guide holds Reddit's own help for the people who use it, gathered on 18 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. Reddit refuses an ordinary request for its help pages; the listing answered."),
        ("Good Housekeeping", "GoodHousekeepingHelp", readGoodHousekeeping, "GoodHousekeeping.md", "Good Housekeeping subscriber help",
         "Good Housekeeping does not publish reader help on goodhousekeeping.com; its answers are published by the company that runs its subscription service, and this guide holds them, gathered on 18 August 2026. Anything behind a sign-in could not be gathered and is not here."),
        ("Halo", "HaloHelp", readZendesk, "Halo.md", "Halo help",
         "This guide holds the help that 343 Industries and Halo Studios publish for players of the Halo games, gathered on 18 August 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. It covers accounts, installation, multiplayer, purchases and troubleshooting across the games rather than how to play them."),
        ("CrimeCon", "CrimeConHelp", readCrimeCon, "CrimeCon.md", "CrimeCon help",
         "CrimeCon publishes its answers for attendees on one page, and this guide holds them, gathered on 18 August 2026. The categories are CrimeCon's own four headings. It covers badges, the programme, the venue and taking part, including its accessibility arrangements."),
        ("Men's Health", "MensHealthHelp", readMensHealth, "MensHealth.md", "Men's Health subscriber help",
         "Men's Health does not publish reader help on menshealth.com; its answers are published by the company that runs its subscription service, and this guide holds them, gathered on 18 August 2026. Anything behind a sign-in could not be gathered and is not here."),
        ("Publication FAQs", "PublicationFaqs", readPublicationFaqs, "PublicationFaqs.md", "Subscriber questions for six publications",
         "Six publications answer their readers on a single page each rather than in a help centre, and this guide gathers all six, on 19 August 2026: The New Yorker, WIRED, Esquire, USA Today, Macworld and PC World. Each has its own heading, so a reader interested in one can ignore the others.\r\n\r\nThree of them are answered by the company that runs their subscriptions rather than by the magazine itself, which is why some answers speak of the publisher in the third person."),
        ("Cosmopolitan", "MagazineServiceHelp", readCosmopolitan, "Cosmopolitan.md", "Cosmopolitan subscriber help",
         "Cosmopolitan does not publish reader help on cosmopolitan.com; its answers are published by the company that runs its subscription service, and this guide holds them, gathered on 18 August 2026. Anything behind a sign-in could not be gathered and is not here."),
        ("Vogue", "MagazineServiceHelp", readVogueService, "Vogue.md", "Vogue subscriber help",
         "Vogue does not publish reader help on vogue.com; its answers are published by the company that runs its subscription service, and this guide holds them, gathered on 18 August 2026. It covers the print magazine and Vogue Digital separately, because the two are sold and served separately. Anything behind a sign-in could not be gathered and is not here."),
        ("Smithsonian", "SmithsonianHelp", readSmithsonian, "Smithsonian.md", "Smithsonian magazine subscriber service",
         "Smithsonian's subscriber service is run for the magazine by an outside company, and its help pages live on that company's site. This guide holds them, gathered on 18 August 2026. Anything that needed a sign-in could not be gathered and is not here."),
        # DOUG LEE'S SCRIPTED APPS (2 November 2026)
        ("Discord", "DiscordHelp", readZendesk, "Discord.md", "Discord help",
         "This guide holds Discord's own help centre, gathered on 2 November 2026 from the publisher's own listing, so every article arrived with its title, its section and its body. The categories are Discord's own sections. The developer help centre is a separate site and is not here. Doug Lee publishes JAWS scripts for the Discord desktop app; his documentation is in Ttcom.htm."),
        ("TeamSpeak", "TeamSpeakHelp", readZendesk, "TeamSpeak.md", "TeamSpeak help",
         "This guide holds TeamSpeak's own help centre, gathered on 2 November 2026 from the publisher's own listing. The categories are TeamSpeak's own sections, covering TeamSpeak 6 and the older TeamSpeak 3, whose articles TeamSpeak keeps for people still using it. Doug Lee publishes JAWS scripts and an NVDA add-on for TeamSpeak; his documentation is in Ttcom.htm."),
        ("Wireshark", "WiresharkHelp", readWireshark, "Wireshark.md", "Wireshark user's guide",
         "This guide holds the Wireshark User's Guide, the Wireshark project's own manual, gathered on 2 November 2026 from its edition published one section per page. The categories are the guide's own chapters and appendices, and each article keeps its section number, so the order of the original can be followed. Doug Lee publishes JAWS scripts for Wireshark; his documentation is in Ttcom.htm."),
        ("Virtual Audio Cable", "VirtualAudioCableHelp", readVirtualAudioCable, "VirtualAudioCable.md", "Virtual Audio Cable user manual",
         "This guide holds the Virtual Audio Cable user manual, published by its author, Eugene Muzychenko, gathered on 2 November 2026. The manual lists its pages in one flat run with no groups, so they are grouped here by subject: getting started, using cables, problems and answers, and about the product. The page describing the driver's programming interface is left out, as written for programmers. Doug Lee publishes JAWS scripts and an NVDA add-on for Virtual Audio Cable's applications; his documentation is in Ttcom.htm."),
        ("3CX", "ThreeCxHelp", readThreeCx, "ThreeCx.md", "3CX user manual",
         "This guide holds the 3CX user manual, the publisher's own pages for the people who make and take calls with 3CX, gathered on 2 November 2026: the web client, the Windows, Android and iOS apps, desk phones, voicemail and video meetings. 3CX gives its user pages no groups, so they are grouped here by subject. The administrator's manual is a separate set and is not here. Doug Lee publishes JAWS scripts for the 3CX apps; his documentation is in Ttcom.htm."),
        ("MicroSIP", "MicroSIPHelp", readMicroSip, "MicroSIP.md", "MicroSIP documentation",
         "This guide holds MicroSIP's own documentation and its questions page, gathered on 2 November 2026. The documentation is one long page, so each of its sections is an article here, under the page's own section names. Doug Lee publishes JAWS scripts for MicroSIP; his documentation is in Ttcom.htm."),
        ("MuseScore", "MuseScoreHelp", readMuseScore, "MuseScore.md", "MuseScore Studio 4 handbook",
         "This guide holds the MuseScore Studio 4 handbook, written by the MuseScore community on musescore.org, gathered on 2 November 2026. The categories are the handbook's own chapters, taken from the trail above each page. Most of the handbook's addresses now lead to MuseScore's new handbook, so most pages here come from it, with the chapters it prints above each page. It holds the pages the gathering reached, not the whole handbook. The handbook's own Accessibility page is among them. Doug Lee worked on the MuseScore 3 JAWS scripts, now distributed by MuseScore."),
        ("TeamTalk", "TeamTalkHelp", readTeamTalk, "TeamTalk.md", "TeamTalk 5 client manual",
         "This guide holds the TeamTalk 5 client manual published by BearWare.dk, gathered on 2 November 2026: the user interface, preferences, the server, .tt files, how-to answers and advanced settings. The developer kit's documentation is a separate set and is not here. Doug Lee publishes JAWS scripts for the TeamTalk Qt client and his own text client, TTCom; his documentation for both is in Ttcom.htm."),
        ("TeamViewer", "TeamViewerHelp", readTeamViewer, "TeamViewer.md", "TeamViewer knowledge base",
         "This guide holds TeamViewer's own knowledge base for TeamViewer Remote and TeamViewer Classic, gathered on 2 November 2026. The categories are TeamViewer's own, named by product and by the topic in each article's address. The enterprise products, Tensor and Frontline, are not here. Doug Lee publishes JAWS scripts for TeamViewer; his documentation is in Ttcom.htm."),
        ("Winlink Express", "WinlinkExpressHelp", readWinlink, "WinlinkExpress.md", "Winlink Express and Winlink help",
         "This guide holds the help pages on winlink.org for Winlink Express and the Winlink system it connects to, gathered on 2 November 2026. The site files its pages by date rather than by topic, so they are grouped here by subject. The site also carries news, history, stories from the field and two Spanish-language pages; those are set aside, and the build's log counts them. Doug Lee publishes JAWS scripts for Winlink Express; his documentation is in Ttcom.htm."),
        # INTERNET RADIO (3 November 2026)
        ("Shoutcast", "ShoutcastHelp", readZendesk, "Shoutcast.md", "Shoutcast help",
         "This guide holds Shoutcast's own help centre, gathered from the publisher's own listing: the Shoutcast directory, the Radio Manager where a station is listed and earns, and the Shoutcast server software. The categories are Shoutcast's own sections. RadioTrail, DbDo's radio template, draws its stations from Radio Browser and SomaFM; Shoutcast's directory needs a developer key to read."),
        ("NVDA Coach", "NVDACoachHelp", readNVDACoach, "NVDACoach.md", "NVDA Coach help",
         "This guide holds the whole course of NVDA Coach, Tony Gebhard's free add-on that teaches the NVDA screen reader from inside NVDA, in 45 guided lessons across six chapters, with the add-on's own user guide and resources page. It is read from the add-on itself, so every step, key, hint and message is the author's own wording; the add-on and its lessons are licensed under the GNU General Public License, version 2. Get the add-on from NVDA's Add-on Store, or from the releases of its GitHub repository."),
        # ASSISTIVE APPS FROM NO SIGHT REQUIRED (11 November 2026)
        ("GoodMaps", "GoodMapsHelp", readGoodMaps, "GoodMaps.md", "GoodMaps help",
         "This guide holds the official help for GoodMaps, the free indoor navigation app for iPhone and Android, gathered from the GoodMaps knowledge base on 11 November 2026. The categories are the knowledge base's own sections.\r\n\r\nMost parts of the app have two articles: a short how-to under Getting Started, and a fuller description under Features, often comparing the current app with version 1.0 and ending with a few questions and answers. GoodMaps finds where you are in a building through your phone's camera, so several articles explain how to hold the phone and why the app needs camera access. The help is written for every user, sighted and blind, and in places describes the visual map.\r\n\r\nLeft out on purpose: the pages written for the buildings that host GoodMaps rather than for people using the app. These cover GoodMaps Studio, the tool venues use to manage their maps; the mapping service and the safety of its lidar scanner; a sales page addressed to venues; and a 2023 notice to venue customers about the move to the new app. The screenshots are left out too, because their only descriptions are labels such as \"Check In 1.\" For questions the help does not answer, GoodMaps takes email at support@goodmaps.com."),
        ("AI Content Describer", "AiContentDescriberHelp", readAiContentDescriber, "AiContentDescriber.md", "AI Content Describer help",
         "This guide holds the documentation for AI Content Describer, a free add-on for the NVDA screen reader that asks an AI model to describe whatever is in focus, the navigator object, the whole screen, an image on the clipboard or a picture from your camera, and lets you ask follow-up questions. It was gathered from the add-on's GitHub repository on 11 November 2026.\r\n\r\nThe add-on's whole manual is one long readme, so this guide divides it at the readme's own headings. Setting up a model holds one article for each AI service the add-on supports, from those that need a key you get from the company to models that run on your own computer.\r\n\r\nLeft out on purpose: the parts written for people who change the add-on's code rather than use it -- the readme's sections on building, translating and contributing, and a separate developer document on adding a new AI service. The readme's translations into ten other languages were not gathered."),
        ("Guide", "GuideHelp", readGuide, "Guide.md", "Guide help",
         "This guide holds what the makers of Guide publish about it, gathered from guideinteraction.com on 14 November 2026. Guide is a Windows program for people who are blind or have low vision: you tell it, by voice or keyboard, what you want done on the screen, and it describes what is there and clicks, types or plays for you. It is meant to work beside a screen reader such as JAWS or NVDA, not to replace one. It is a paid subscription with a free trial.\r\n\r\nThe site is small, so this guide is too. The support pages are the help itself: settings, voices, keyboard shortcuts, the two assist modes and what to do when Guide cannot act in a program. The questions on Guide's front page are articles of their own. The release posts are kept in their own category, because they are where Guide says what each version added.\r\n\r\nThis is a different product from the recruiting service also called Guide."),
        ("Learning Ally", "LearningAllyHelp", readLearningAlly, "LearningAlly.md", "Learning Ally help",
         "This guide holds Learning Ally's own help, gathered from its public help pages on 14 November 2026. Learning Ally is a nonprofit library of human-read audiobooks for students with dyslexia, blindness and other reading barriers, used at home and in schools. Each question on its help page is an article here, under Learning Ally's own headings, and the pages for schools that sign in through Clever, ClassLink or Google have a category of their own.\r\n\r\nThe app guides Learning Ally offers as PDF files were not gathered. Bookshare, another accessible library, has its own guide in this collection."),
        ("LibriVox", "LibriVoxHelp", readLibriVox, "LibriVox.md", "LibriVox help",
         "This guide holds LibriVox's own help, gathered from the LibriVox wiki on 14 November 2026. LibriVox is a volunteer project that records books in the public domain and gives the recordings away free. Its help is written for two kinds of people: listeners, who want to find and play the audiobooks, and volunteers, who read, edit, proof-listen and coordinate the recordings. Both are here.\r\n\r\nThe wiki gives its pages no trail, so the categories come from what each page is about. Left out on purpose: the same guides in other languages, yearly lists of staff picks and other reading lists, old announcements, and pages about running the wiki itself. Much of the recording advice is about Audacity, which has its own guide in this collection."),
        ("Google Calendar", "GoogleCalendarHelp", readGoogleTopics, "GoogleCalendar.md", "Google Calendar help",
         "This guide holds Google's own help for Google Calendar, gathered from support.google.com on 14 November 2026. It covers calendars, events, appointment schedules, sharing, settings and Tasks in Calendar, on a computer and on an iPhone or iPad. Using Calendar with a screen reader is under Get started.\r\n\r\nGoogle writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are Google's own topics: Google no longer puts a trail above each article, so each article is filed under the topic its help centre lists it in."),
        ("Google Chat", "GoogleChatHelp", readGoogleTopics, "GoogleChat.md", "Google Chat help",
         "This guide holds Google's own help for Google Chat, gathered from support.google.com on 14 November 2026. It covers messages, spaces, calls, files and notifications in Chat, on its own and inside Gmail.\r\n\r\nGoogle writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are Google's own topics: Google no longer puts a trail above each article, so each article is filed under the topic its help centre lists it in."),
        ("Google Keep", "GoogleKeepHelp", readGoogleTopics, "GoogleKeep.md", "Google Keep help",
         "This guide holds Google's own help for Google Keep, gathered from support.google.com on 14 November 2026. It covers notes, lists, reminders, labels and sharing in Keep.\r\n\r\nGoogle writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are Google's own topics: Google no longer puts a trail above each article, so each article is filed under the topic its help centre lists it in."),
        ("Google Sites", "GoogleSitesHelp", readGoogleTopics, "GoogleSites.md", "Google Sites help",
         "This guide holds Google's own help for Google Sites, gathered from support.google.com on 14 November 2026. It covers making, editing, sharing and publishing a site with Google Sites. Google's help for Sites is short, and so is this guide.\r\n\r\nGoogle writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are Google's own topics: Google no longer puts a trail above each article, so each article is filed under the topic its help centre lists it in."),
        ("Google Tasks", "GoogleTasksHelp", readGoogleTopics, "GoogleTasks.md", "Google Tasks help",
         "This guide holds Google's own help for Google Tasks, gathered from support.google.com on 14 November 2026. It covers tasks and lists in the Tasks app and beside Gmail, Calendar, Chat and the Docs editors. Some of it repeats what the Google Calendar guide says about tasks there.\r\n\r\nGoogle writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are Google's own topics: Google no longer puts a trail above each article, so each article is filed under the topic its help centre lists it in."),
        ("Google Docs", "GoogleDocsEditorsHelp", readGoogleDocs, "GoogleDocs.md", "Google Docs help",
         "This guide holds Google's own help for Google Docs, gathered from support.google.com on 14 November 2026. It covers writing and formatting documents, pages and layout, smart chips and building blocks, tabs, citations, tools, sharing and Gemini, on a computer and on an iPhone or iPad. Using Docs with a screen reader or a braille display is under Accessibility and Use a screen reader on your computer.\r\n\r\nGoogle keeps the help for Docs, Sheets, Slides, Forms and Vids in one help centre, and this guide holds the part of it about Docs. Articles that serve every editor alike -- sharing, Google Drive, working offline, accessibility, Gemini and getting help -- are in the Docs, Sheets and Slides guides alike, under their own topics, so a reader of any one of them has them.\r\n\r\nGoogle writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa, and so are its policy and legal notices. The categories are Google's own topics, each article filed under the topic of its own product that lists it most."),
        ("Google Sheets", "GoogleDocsEditorsHelp", readGoogleSheets, "GoogleSheets.md", "Google Sheets help",
         "This guide holds Google's own help for Google Sheets, gathered from support.google.com on 14 November 2026. It covers making and formatting spreadsheets, sorting and filtering, pivot tables, charts, connected data, tools and sharing, and it holds Google's whole function list: each function is an article of its own, under its family, such as Math, Statistical, Text, Date and Lookup.\r\n\r\nGoogle keeps the help for Docs, Sheets, Slides, Forms and Vids in one help centre, and this guide holds the part of it about Sheets. Articles that serve every editor alike -- sharing, Google Drive, working offline, accessibility, Gemini and getting help -- are in the Docs, Sheets and Slides guides alike, under their own topics, so a reader of any one of them has them.\r\n\r\nGoogle writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa, and so are its policy and legal notices. The categories are Google's own topics, each article filed under the topic of its own product that lists it most."),
        ("Google Slides", "GoogleDocsEditorsHelp", readGoogleSlides, "GoogleSlides.md", "Google Slides help",
         "This guide holds Google's own help for Google Slides, gathered from support.google.com on 14 November 2026. It covers making a presentation, editing and arranging slides, shapes and images, animations, presenting and printing, collaborating and Gemini, on a computer and on an iPhone or iPad.\r\n\r\nGoogle keeps the help for Docs, Sheets, Slides, Forms and Vids in one help centre, and this guide holds the part of it about Slides. Articles that serve every editor alike -- sharing, Google Drive, working offline, accessibility, Gemini and getting help -- are in the Docs, Sheets and Slides guides alike, under their own topics, so a reader of any one of them has them.\r\n\r\nGoogle writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa, and so are its policy and legal notices. The categories are Google's own topics, each article filed under the topic of its own product that lists it most."),
        ("Google Vids", "GoogleDocsEditorsHelp", readGoogleVids, "GoogleVids.md", "Google Vids help",
         "This guide holds Google's own help for Google Vids, Google's video maker for work, gathered from support.google.com on 14 November 2026. It covers starting a video, adding scenes, recordings, voiceovers and captions, customizing a video, and making one with Gemini. It is a young product, so this guide is short.\r\n\r\nGoogle keeps the help for Docs, Sheets, Slides, Forms and Vids in one help centre, and this guide holds the part of it about Vids. Google writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are Google's own topics."),
        ("Google Forms", "GoogleDocsEditorsHelp", readGoogleFormsEditors, "GoogleForms.md", "Google Forms help",
         "This guide holds Google's own help for Google Forms, gathered from support.google.com on 14 November 2026, and replaces September's: it is fuller and current. It covers making and editing a form, question types, quizzes, sharing a form, and collecting and viewing responses.\r\n\r\nGoogle keeps the help for Docs, Sheets, Slides, Forms and Vids in one help centre, and this guide holds the part of it about Forms. Google writes the same article once for each device it runs on, so where an article differs by platform the heading says which one it is for: Computer, or iPhone and iPad. Google's Android editions are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are Google's own topics."),
        ("Box", "BoxHelp", readBox, "Box.md", "Box help",
         "This guide holds Box's own help, gathered from support.box.com on 15 November 2026. Box is an online service for keeping, sharing, signing and working on files with other people. Its help centre has almost 2,900 articles; this guide keeps the 668 written for a person who uses Box on Windows, the web, or an iPhone or iPad, under Box's own product names, with each product's troubleshooting beside its guides. Files, folders and sharing come under Using Box, and every app Box works inside, such as Microsoft Office, Teams, Slack, Google Workspace, Outlook and Zoom, comes under Box with other apps.\r\n\r\nLeft out on purpose: 1,729 release notes and announcements, which are a history of changes rather than help; the administrator's console and the products only an administrator runs, such as Shield, Governance, Shuttle and the developer platform; the integrations with business systems such as Salesforce and NetSuite; and Box's training and certification pages. If you run Box for an organisation, Box's own help centre has those pages."),
        ("Fiverr", "FiverrHelp", readZendeskSection, "Fiverr.md", "Fiverr help",
         "This guide holds Fiverr's own help, gathered from help.fiverr.com in November 2026. Fiverr is a marketplace where people hire freelancers for small jobs, from writing and design to voice work and programming. It covers hiring as a client or a Pro client, selling as a freelancer, orders, payments and your account. Each heading names who it is for, then the subject.\r\n\r\nLeft out on purpose: legal pages such as terms and privacy policies, pages for law enforcement and developers, and Android-only articles, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are the publisher's own."),
        ("GoFundMe", "GoFundMeHelp", readZendeskPlain, "GoFundMe.md", "GoFundMe help",
         "This guide holds GoFundMe's own help, gathered from support.gofundme.com in November 2026. GoFundMe is a site for raising money for a person, a cause or a charity. It covers starting and sharing a fundraiser, donating, withdrawing the money, safety and refunds, and fundraising for nonprofits.\r\n\r\nLeft out on purpose: legal pages such as terms and privacy policies, pages for law enforcement and developers, and Android-only articles, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are the publisher's own."),
        ("Kickstarter", "KickstarterHelp", readUdio, "Kickstarter.md", "Kickstarter help",
         "This guide holds Kickstarter's own help, gathered from help.kickstarter.com in November 2026. Kickstarter is a site where creators raise money from backers to make a project, such as a book, a game, an album or a gadget. It covers the basics, backing a project, running one as a creator, and Kickstarter's resources for creators. The categories are Kickstarter's own collections.\r\n\r\nLeft out on purpose: Android-only articles, as this collection covers Windows, the web, iPhone and iPad, and Alexa."),
        ("Ko-fi", "KofiHelp", readZendeskSection, "Kofi.md", "Ko-fi help",
         "This guide holds Ko-fi's own help, gathered from help.ko-fi.com in November 2026. Ko-fi is a site where creators take tips, memberships, commissions and shop sales from their supporters. It covers getting started, ways to earn, payments, and using Ko-fi with other platforms. Patreon, a similar site, has a guide of its own in this collection.\r\n\r\nLeft out on purpose: legal pages such as terms and privacy policies, pages for law enforcement and developers, and Android-only articles, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are the publisher's own."),
        ("Shop", "ShopHelp", readShop, "Shop.md", "Shop help",
         "This guide holds Shopify's own help for Shop, gathered from help.shop.app in November 2026. Shop is Shopify's shopping and delivery tracking app, on the iPhone and on the web at shop.com. It covers getting started, shopping, tracking deliveries, managing orders, Shop Cash rewards, and reporting a problem.\r\n\r\n Shop and Shop Pay share one help centre, so this collection splits it in two: Shop.md for the Shop app and ShopPay.md for paying with Shop Pay and Shop Pay Installments. Each section opens with Shopify's own overview of it. Shopify's help for store owners is a separate guide, Shopify.md. Android-only articles are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa."),
        ("Shop Pay", "ShopHelp", readShopPay, "ShopPay.md", "Shop Pay help",
         "This guide holds Shopify's own help for Shop Pay, gathered from help.shop.app in November 2026. Shop Pay saves your payment and shipping details so you can check out faster at stores that use Shopify. It covers paying online and in stores, the cards it accepts, its settings and security, and Shop Pay Installments, which splits a purchase into payments.\r\n\r\n Shop and Shop Pay share one help centre, so this collection splits it in two: Shop.md for the Shop app and ShopPay.md for paying with Shop Pay and Shop Pay Installments. Each section opens with Shopify's own overview of it. Shopify's help for store owners is a separate guide, Shopify.md."),
        ("HubSpot account", "HubSpotHelp", readHubSpotAccount, "HubSpotAccount.md", "HubSpot help: account and setup",
         "This guide holds HubSpot's own help for setting up and running a HubSpot account, gathered from knowledge.hubspot.com in November 2026: users and permissions, settings, billing, security, integrations, getting started, HubSpot's AI tools, and its partner program.\r\n\r\nHubSpot's knowledge base is too large for one guide, so this collection splits it by HubSpot's own top categories into four: HubSpotAccount.md for account setup, getting started, its AI tools and partners; HubSpotCrm.md for the CRM, sales, service and revenue tools; HubSpotData.md for automation, data and reporting; and HubSpotMarketing.md for marketing and content. The categories are HubSpot's own, from the trail above each article. Android-only articles are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. HubSpot's developer documentation is a separate site and is not here."),
        ("HubSpot CRM", "HubSpotHelp", readHubSpotCrm, "HubSpotCrm.md", "HubSpot help: CRM, sales, service and revenue",
         "This guide holds HubSpot's own help for its customer records and the tools built on them, gathered from knowledge.hubspot.com in November 2026: contacts, companies, deals and tickets, the sales tools, the help desk and other service tools, and payments, quotes and other revenue tools.\r\n\r\nHubSpot's knowledge base is too large for one guide, so this collection splits it by HubSpot's own top categories into four: HubSpotAccount.md for account setup, getting started, its AI tools and partners; HubSpotCrm.md for the CRM, sales, service and revenue tools; HubSpotData.md for automation, data and reporting; and HubSpotMarketing.md for marketing and content. The categories are HubSpot's own, from the trail above each article. Android-only articles are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. HubSpot's developer documentation is a separate site and is not here."),
        ("HubSpot data", "HubSpotHelp", readHubSpotData, "HubSpotData.md", "HubSpot help: automation, data and reporting",
         "This guide holds HubSpot's own help for automating work and understanding data, gathered from knowledge.hubspot.com in November 2026: workflows and sequences, importing, cleaning and syncing data, and reports, dashboards and analytics.\r\n\r\nHubSpot's knowledge base is too large for one guide, so this collection splits it by HubSpot's own top categories into four: HubSpotAccount.md for account setup, getting started, its AI tools and partners; HubSpotCrm.md for the CRM, sales, service and revenue tools; HubSpotData.md for automation, data and reporting; and HubSpotMarketing.md for marketing and content. The categories are HubSpot's own, from the trail above each article. Android-only articles are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. HubSpot's developer documentation is a separate site and is not here."),
        ("HubSpot marketing", "HubSpotHelp", readHubSpotMarketing, "HubSpotMarketing.md", "HubSpot help: marketing and content",
         "This guide holds HubSpot's own help for marketing and content, gathered from knowledge.hubspot.com in November 2026: email, forms, ads, social media, campaigns, and building websites, landing pages and blogs.\r\n\r\nHubSpot's knowledge base is too large for one guide, so this collection splits it by HubSpot's own top categories into four: HubSpotAccount.md for account setup, getting started, its AI tools and partners; HubSpotCrm.md for the CRM, sales, service and revenue tools; HubSpotData.md for automation, data and reporting; and HubSpotMarketing.md for marketing and content. The categories are HubSpot's own, from the trail above each article. Android-only articles are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa. HubSpot's developer documentation is a separate site and is not here."),
        ("Mercury", "MercuryHelp", readZendeskSection, "Mercury.md", "Mercury help",
         "This guide holds Mercury's own help, gathered from support.mercury.com in November 2026. Mercury is a financial technology company that offers business and personal banking through partner banks. The guide covers opening an account, sending and receiving money, cards, statements and documents, and Mercury's other business tools. Each heading names the category, Business or Personal, then the subject.\r\n\r\nLeft out on purpose: legal pages such as terms, privacy policies and disclosures, pages for law enforcement and developers, and Android-only articles, as this collection covers Windows, the web, iPhone and iPad, and Alexa."),
        ("Patreon", "PatreonHelp", readZendeskSection, "Patreon.md", "Patreon help",
         "This guide holds Patreon's own help, gathered from support.patreon.com in November 2026. Patreon is a site where creators earn from members who pay each month for their work. It covers joining and paying as a member, and setting up, earning and getting paid as a creator. Each heading names who it is for, then the subject. Ko-fi, a similar site, has a guide of its own in this collection.\r\n\r\nLeft out on purpose: legal pages such as terms and privacy policies, pages for law enforcement and developers, and Android-only articles, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are the publisher's own."),
        ("Alpha Anywhere", "AlphaAnywhereHelp", readAlphaAnywhere, "AlphaAnywhere.md", "Alpha Anywhere help",
         "This guide holds Alpha Software's own documentation for Alpha Anywhere, gathered from documentation.alphasoftware.com in December 2026. Alpha Anywhere, the successor to the Alpha Five database program, builds database applications for the web, phones and the Windows desktop. The guide holds its User's Guide, its How To articles, its Troubleshooting and FAQ pages and its Getting Started tutorials, each heading naming the publisher's own section.\r\n\r\nLeft out on purpose: the programming reference for Xbasic, the client and server programming interfaces and Action Javascript, which is for programmers and runs to tens of thousands of pages; the server administration pages; and pages the publisher marks obsolete."),
        ("Gusto", "GustoHelp", readGusto, "Gusto.md", "Gusto help",
         "This guide holds Gusto's own help, gathered from support.gusto.com in December 2026. Gusto is an online service for small businesses that runs payroll and handles benefits, taxes and hiring, used by owners and administrators, by employees and contractors who are paid through it, and by accountants. Many titles name who the article is for, such as admins or employees.\r\n\r\nGusto's help centre draws its topic pages with script, so they could not give each article its place; the categories here are chosen from the words of each title, such as payroll, benefits, taxes and integrations, and an article that fits none is under Other topics."),
        ("TestRail", "TestRailHelp", readTestRail, "TestRail.md", "TestRail help",
         "This guide holds TestRail's own help, gathered from support.testrail.com in December 2026. TestRail, made by Gurock under IDERA, is a web application for planning software tests, writing test cases, running them and reporting results. The guide covers its User Guide, its integrations with tools such as Jira, and its test automation command line, each heading naming the publisher's section.\r\n\r\nLeft out on purpose: the API Manual, which is for programmers; the Server Guide, for whoever installs and runs TestRail Server; the Release Notes, which are history; and legal pages."),
        ("Twitch", "TwitchHelp", readTwitch, "Twitch.md", "Twitch help",
         "This guide holds Twitch's own help, gathered from help.twitch.tv in November 2026. Twitch is a live streaming site, best known for games, music and talk shows. Its help is written mostly for people who stream: setting up a channel and a broadcast, chat and moderation, the Affiliate and Partner programs and how they pay, and keeping an account safe. Viewers will find the account, purchase and safety articles most useful.\r\n\r\nTwitch's help centre draws every page with script, so each page was drawn by Microsoft Edge before it was saved, and the gathering followed the links between articles. An article no other article links to may be missing. The categories are Twitch's own, from the trail printed above each article. Legal pages such as terms of service are not part of the help centre and are not here."),
        ("Wyzant", "WyzantHelp", readWyzant, "Wyzant.md", "Wyzant help",
         "This guide holds Wyzant's own help, gathered from support.wyzant.com in November 2026. Wyzant is a site for finding a private tutor and taking lessons, online or in person. It covers students and parents, tutors, the online learning studio, and Wyzant's programs for schools and colleges.\r\n\r\nLeft out on purpose: legal pages such as terms and privacy policies, pages for law enforcement and developers, and Android-only articles, as this collection covers Windows, the web, iPhone and iPad, and Alexa. The categories are the publisher's own."),
        ("PiccyBot", "PiccyBotHelp", readPiccyBot, "PiccyBot.md", "PiccyBot help",
         "This guide holds PiccyBot's own words about using it, gathered from piccybot.com on 23 November 2026. PiccyBot describes photos and videos aloud on the iPhone and on Android, answers questions about them, and works through WhatsApp, including hands-free with Meta's Ray-Ban glasses. It covers how the app works, its features, setting it up on WhatsApp and the glasses, and what the free and Pro plans include.\r\n\r\nThis is a short guide, because PiccyBot publishes its help on a single page. That page also lists common questions, but it shows each answer only when its question is opened, so the answers did not come with the page and the questions are left out rather than given without answers. Also left out: the welcome, what users say, the video showcase, honors, donations and the technology partner, which are not help. The categories are PiccyBot's own headings."),
        ("Clubhouse", "ClubhouseHelp", readClubhouse, "Clubhouse.md", "Clubhouse help",
         "This guide holds Clubhouse's own help, gathered from support.clubhouse.com in November 2026. Clubhouse is a social app for talking live in rooms, sending voice messages and chats, and building groups called houses. It covers signing up and your profile, the hallway and explore, live rooms, messages, friends and houses, Clubhouse Plus, and trust and safety, for the iPhone and iPad app and the web. Android-only articles are left out, as this collection covers Windows, the web, iPhone and iPad, and Alexa.\r\n\r\nLeft out on purpose: Clubhouse's legal pages, its policies, its pages for law enforcement and government requests, its copyright notices and its country notices. The categories are Clubhouse's own."),
        ("Egnyte", "EgnyteHelp", readEgnyte, "Egnyte.md", "Egnyte help",
         "This guide holds Egnyte's own help, gathered from helpdesk.egnyte.com on 15 November 2026. Egnyte is an online service that businesses use to store, share and work on files. Its help centre has about 1,500 articles, most written for the company administrators who set it up; this guide keeps the 421 written for a person who uses it: the web app, the desktop app, the iPhone and iPad app, the AI assistant, and Egnyte with Microsoft 365 and Google.\r\n\r\nLeft out on purpose: 607 announcements, release notes and known issues, which are a history of changes rather than help; the administrators' pages, such as users and groups, governance, reporting, migration and the storage appliances; and the editions for architects and life sciences companies. If you run Egnyte for your company, Egnyte's own help centre has those pages."),
        ("Excel", "ExcelHelp", readMicrosoftExcel, "Excel.md", "Excel help",
         "This guide holds Microsoft's own help for Excel, gathered from support.microsoft.com on 14 November 2026. It is the largest guide in this collection: Microsoft documents every Excel function in an article of its own, and they are kept together under Excel functions.\r\n\r\nMicrosoft writes one article for many versions of each app. This guide keeps the latest only, on the surfaces this collection covers: the Microsoft 365 app on Windows, the web version, and the iPhone and iPad apps. An article Microsoft wrote only for a Mac, for Android, or for an older version such as 2016 or 2021 is left out, and so are legal pages and programmers' references. Each article's first line says which versions it applies to, and where an article has a part for each platform, each part is headed with its platform's name. Microsoft files many articles in no topic of their own, so this guide places them by the words in their titles; what fits no topic is under Miscellaneous. The accessibility articles, which include Microsoft's instructions for using the app with a screen reader, are under Accessibility and keyboard."),
        ("OneDrive", "OneDriveHelp", readMicrosoftOneDrive, "OneDrive.md", "OneDrive help",
         "This guide holds Microsoft's own help for OneDrive, gathered from support.microsoft.com on 14 November 2026. It replaces the guide gathered in August, which came from a crawl of the site rather than Microsoft's own list of articles.\r\n\r\nMicrosoft writes one article for many versions of each app. This guide keeps the latest only, on the surfaces this collection covers: the Microsoft 365 app on Windows, the web version, and the iPhone and iPad apps. An article Microsoft wrote only for a Mac, for Android, or for an older version such as 2016 or 2021 is left out, and so are legal pages and programmers' references. Each article's first line says which versions it applies to, and where an article has a part for each platform, each part is headed with its platform's name. Microsoft files many articles in no topic of their own, so this guide places them by the words in their titles; what fits no topic is under Miscellaneous. The accessibility articles, which include Microsoft's instructions for using the app with a screen reader, are under Accessibility and keyboard."),
        ("Outlook", "OutlookHelp", readMicrosoftOutlook, "Outlook.md", "Outlook help",
         "This guide holds Microsoft's own help for Outlook, gathered from support.microsoft.com on 14 November 2026. It covers both the new Outlook for Windows and classic Outlook, and Outlook on the web, which Microsoft documents side by side.\r\n\r\nMicrosoft writes one article for many versions of each app. This guide keeps the latest only, on the surfaces this collection covers: the Microsoft 365 app on Windows, the web version, and the iPhone and iPad apps. An article Microsoft wrote only for a Mac, for Android, or for an older version such as 2016 or 2021 is left out, and so are legal pages and programmers' references. Each article's first line says which versions it applies to, and where an article has a part for each platform, each part is headed with its platform's name. Microsoft files many articles in no topic of their own, so this guide places them by the words in their titles; what fits no topic is under Miscellaneous. The accessibility articles, which include Microsoft's instructions for using the app with a screen reader, are under Accessibility and keyboard."),
        ("PowerPoint", "PowerPointHelp", readMicrosoftPowerPoint, "PowerPoint.md", "PowerPoint help",
         "This guide holds Microsoft's own help for PowerPoint, gathered from support.microsoft.com on 14 November 2026. It covers making slides, animations, presenting and recording, and Copilot in PowerPoint.\r\n\r\nMicrosoft writes one article for many versions of each app. This guide keeps the latest only, on the surfaces this collection covers: the Microsoft 365 app on Windows, the web version, and the iPhone and iPad apps. An article Microsoft wrote only for a Mac, for Android, or for an older version such as 2016 or 2021 is left out, and so are legal pages and programmers' references. Each article's first line says which versions it applies to, and where an article has a part for each platform, each part is headed with its platform's name. Microsoft files many articles in no topic of their own, so this guide places them by the words in their titles; what fits no topic is under Miscellaneous. The accessibility articles, which include Microsoft's instructions for using the app with a screen reader, are under Accessibility and keyboard."),
        ("SharePoint", "SharePointHelp", readMicrosoftSharePoint, "SharePoint.md", "SharePoint help",
         "This guide holds Microsoft's own help for SharePoint, gathered from support.microsoft.com on 14 November 2026. It covers sites, pages, lists and document libraries as a person who uses SharePoint meets them. Microsoft's pages for administrators of SharePoint are left out.\r\n\r\nMicrosoft writes one article for many versions of each app. This guide keeps the latest only, on the surfaces this collection covers: the Microsoft 365 app on Windows, the web version, and the iPhone and iPad apps. An article Microsoft wrote only for a Mac, for Android, or for an older version such as 2016 or 2021 is left out, and so are legal pages and programmers' references. Each article's first line says which versions it applies to, and where an article has a part for each platform, each part is headed with its platform's name. Microsoft files many articles in no topic of their own, so this guide places them by the words in their titles; what fits no topic is under Miscellaneous. The accessibility articles, which include Microsoft's instructions for using the app with a screen reader, are under Accessibility and keyboard."),
        ("DbDo", "HomerSuiteHelp", readDbDo, "DbDo.md", "DbDo help",
         "This guide holds the user guide and its questions and answers for DbDo, a relational database manager built for keyboard and screen reader users: tables, records, related records, filters, SQL, reports and its library of ready-made databases, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\nDbDo is one of the four programs of the Homer Suite. The other three, EdSharp, FileDir and HomerView, each have a guide of their own in this collection. Its history of changes and its notes for developers are not here."),
        ("EdSharp", "HomerSuiteHelp", readEdSharp, "EdSharp.md", "EdSharp help",
         "This guide holds the user guide and its questions and answers for EdSharp, a text and code editor built for screen reader users, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\nEdSharp is one of the four programs of the Homer Suite. The other three, DbDo, FileDir and HomerView, each have a guide of their own in this collection. Its history of changes and its notes for developers are not here."),
        ("FileDir", "HomerSuiteHelp", readFileDir, "FileDir.md", "FileDir help",
         "This guide holds the user guide and its questions and answers for FileDir, a file and folder manager built for screen reader users, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\nFileDir is one of the four programs of the Homer Suite. The other three, DbDo, EdSharp and HomerView, each have a guide of their own in this collection. Its history of changes and its notes for developers are not here."),
        ("HomerView", "HomerSuiteHelp", readHomerView, "HomerView.md", "HomerView help",
         "This guide holds the user guide for HomerView, a companion to JAWS and NVDA for reading the web and documents in Microsoft Edge, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\nHomerView is one of the four programs of the Homer Suite. The other three, DbDo, EdSharp and FileDir, each have a guide of their own in this collection. Its history of changes and its notes for developers are not here."),
        ("2htm", "HomerToolsHelp", read2htm, "2htm.md", "2htm help",
         "This guide holds the user guide for 2htm, which converts documents to accessible web pages, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\n2htm is one of the Homer Tools, programs by Jamal Mazrui built for screen reader users. Its history of changes, its tutorials and its notes for developers are not here."),
        ("BatCon", "HomerToolsHelp", readBatCon, "BatCon.md", "BatCon help",
         "This guide holds the user guide for BatCon, which converts a batch of files between formats with the Homer Development Kit's conversions, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\nBatCon is one of the Homer Tools, programs by Jamal Mazrui built for screen reader users. Its history of changes, its tutorials and its notes for developers are not here."),
        ("bookFido", "HomerToolsHelp", readBookFido, "bookFido.md", "bookFido help",
         "This guide holds the user guide for bookFido, which gathers your book lists from Audible, Kindle, Goodreads, Bookshare and the National Library Service into one catalog, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\nbookFido is one of the Homer Tools, programs by Jamal Mazrui built for screen reader users. Its history of changes, its tutorials and its notes for developers are not here."),
        ("extCheck", "HomerToolsHelp", readExtCheck, "extCheck.md", "extCheck help",
         "This guide holds the user guide for extCheck, which checks Office and Markdown files for accessibility, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\nextCheck is one of the Homer Tools, programs by Jamal Mazrui built for screen reader users. Its history of changes, its tutorials and its notes for developers are not here."),
        ("HomerScribe", "HomerToolsHelp", readHomerScribe, "HomerScribe.md", "HomerScribe help",
         "This guide holds the user guide for HomerScribe, which describes videos and transcribes audio on your own computer, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\nHomerScribe is one of the Homer Tools, programs by Jamal Mazrui built for screen reader users. Its history of changes, its tutorials and its notes for developers are not here."),
        ("urlCheck", "HomerToolsHelp", readUrlCheck, "urlCheck.md", "urlCheck help",
         "This guide holds the user guide for urlCheck, which checks web pages for accessibility, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\nurlCheck is one of the Homer Tools, programs by Jamal Mazrui built for screen reader users. Its history of changes, its tutorials and its notes for developers are not here."),
        ("urlFido", "HomerToolsHelp", readUrlFido, "urlFido.md", "urlFido help",
         "This guide holds the user guide for urlFido, which downloads the files of the types you choose, such as PDFs, from web pages, gathered from its public repository on GitHub in December 2026. The user guide's own parts are the categories and its sections the articles.\r\n\r\nurlFido is one of the Homer Tools, programs by Jamal Mazrui built for screen reader users. Its history of changes, its tutorials and its notes for developers are not here."),
        # FEDERAL MOBILE APPS: one guide for each app since 21 December 2026, added after this list by federalAppPlan.
        ("OneCourt", "OneCourtHelp", readOneCourt, "OneCourt.md", "OneCourt help",
         "This guide holds what OneCourt publishes about its tactile broadcast device, gathered in December 2026: its pages on the at-home device, with its questions and answers, on where to try OneCourt live, and its preorder terms, with the pages two NBA teams, the Detroit Pistons and the Brooklyn Nets, keep about the devices at their arenas. OneCourt has no help centre of its own yet.\r\n\r\nOneCourt, a Seattle company, makes a tablet-sized device with a raised outline of the court or field that you follow with your fingertips: vibrations show where the ball is and what happens in the game, from the league's live data, with spoken play-by-play. Teams lend the devices free at their games; the at-home device needs OneCourt's app and a subscription."),
        ("insideSUPRA", "InsideSupraHelp", readInsideSupra, "InsideSupra.md", "insideSUPRA help",
         "This guide holds Insidevision's English user guide for the insideSUPRA, gathered from the product page in December 2026, in both of its editions: the standard guide, and the guide for insideSUPRA with Home, Insidevision's simplified suite of apps. Each edition is a category and each section of its guide an article.\r\n\r\ninsideSUPRA, made in France by Insidevision, is a braille notetaker that is also a full Windows 11 computer, with a 32-cell braille display and a Perkins-style braille keyboard, read by touch, and the NVDA or JAWS screen reader by ear."),
        ("Mushroom FM", "MushroomFmHelp", readMushroomFm, "MushroomFm.md", "Mushroom FM help",
         "This guide holds what Mushroom FM publishes about listening to it, gathered in December 2026: its Ways to Listen page and its blog posts on how to listen, on a computer, a smart speaker, a phone or a stand-alone player, and its pages on Mushroom Escape, the schedule, the team, joining, and keeping up by email and on Mastodon. Mushroom FM has no help centre of its own.\r\n\r\nMushroom FM is a licensed internet radio station in New Zealand, run by volunteer presenters, playing music from the 1950s to the 1980s; Mushroom Escape, its second channel, plays old-time radio drama, comedy and science fiction."),
        ("The Ink", "TheInkHelp", readTheInk, "TheInk.md", "The Ink help",
         "This guide holds what The Ink publishes about itself, gathered in December 2026 from its About page: what the newsletter is, what subscribers get, including live events, chat and comments, and who writes it. The Ink has no help centre of its own.\r\n\r\nThe Ink is Anand Giridharadas's newsletter on politics and culture, money and power, published on Substack at the.ink. For signing in, paying, managing a subscription, and reading or listening in the Substack app, see the Substack guide in this collection."),
        ("Persuasion", "PersuasionHelp", readPersuasion, "Persuasion.md", "Persuasion help",
         "This guide holds what Persuasion publishes about itself, gathered in December 2026: its About page, on what it is and does, why to subscribe, its model and how to pitch it; its founding manifesto and its convictions; its events and book clubs; and how to donate. Persuasion has no help centre of its own.\r\n\r\nPersuasion is a publication and community led by Yascha Mounk, a project of the nonprofit Persuasion Institute, published on Substack at persuasion.community, with a podcast, The Good Fight, and a sister project, American Purpose. For signing in, paying, managing a subscription, and reading or listening in the Substack app, see the Substack guide in this collection."),
        ("The Binge", "TheBingeHelp", readTheBinge, "TheBinge.md", "The Binge help",
         "This guide holds what The Binge says about itself on its Apple Podcasts channel page, gathered in December 2026: what a subscription gives, and the shows it holds. The Binge has no help pages of its own.\r\n\r\nThe Binge is Sony Music Entertainment's true crime podcast channel, with a new series each month; subscribers hear every episode of every show at once, without ads. It is sold through Apple Podcasts subscriptions and through Patreon, where it also offers a free newsletter. For joining, paying and listening through Patreon, see the Patreon guide in this collection; in Apple Podcasts, a subscription is managed from your profile on the Listen Now tab."),
        ("Skydive", "SkydiveHelp", readSkydive, "Skydive.md", "Skydive help",
         "This guide holds OpenAI's help for Skydive, gathered in December 2026: its help article, Using Skydive on Mac and Windows, each section an article under Using Skydive, and OpenAI's announcement, Meet Skydive, under About Skydive. Skydive, launched on 14 December 2026 in the ChatGPT desktop app for macOS and since offered on Windows too, sees your screen and works in your apps from what you say or type, either guiding you through a task or doing it for you.\r\n\r\nOn a Mac, Skydive uses the Accessibility permission to click and type for you, and it can take the pointer while you work. It draws on your plan's ChatGPT and Codex usage."),
        # BRAILLE DEVICES (16 December 2026): user guides, mostly Word files, read by readDeviceManuals.
        ("Monarch", "MonarchHelp", readMonarch, "Monarch.md", "Monarch help",
         "This guide holds the user guide for the Monarch, the tablet from APH and HumanWare that shows ten lines of braille and tactile graphics, gathered from HumanWare's support page in December 2026. HumanWare keeps older editions there too; only the newest English edition is here. Its chapters are the categories and their sections the articles.\r\n\r\nThe Monarch runs KeySoft, like HumanWare's BrailleNote notetakers, whose help is in the HumanWare braille devices guide. The user guide can also be read on the Monarch itself, in its User Guide app."),
        ("HumanWare braille devices", "HumanWareBrailleHelp", readHumanWareBraille, "HumanWareBraille.md", "HumanWare braille devices help",
         "This guide holds HumanWare's user guides for its braille devices, gathered from HumanWare's support pages in December 2026: the BrailleNote evolve and BrailleNote Touch Plus notetakers, the Brailliant BI 20X and 40X braille displays, which share one user guide, and the Mantis Q40, a braille display with a typing keyboard, with HumanWare's answers to common questions about the evolve and the Mantis. Each device is a category and each section of its user guide an article. Only the newest English edition of each guide is here.\r\n\r\nThe Monarch, from APH and HumanWare, has a guide of its own in this collection."),
        ("Dot Pad", "DotPadHelp", readDotPad, "DotPad.md", "Dot Pad help",
         "This guide holds Dot Inc.'s user manuals for its Dot Pad tactile displays, gathered from Dot's resources page in December 2026: the Dot Pad X, whose manual also holds Dot's guides to using a Dot Pad with Dot Canvas, NVDA, JAWS and VoiceOver, and the Dot Pad 320, which Dot also calls the Dot Pad A. Each device is a category and each section of its manual an article.\r\n\r\nA Dot Pad shows braille and tactile graphics on one surface of pins, so a picture or a chart can be felt by touch."),
        ("BT Speak and BT Braille", "BlazieHelp", readBlazie, "BTSpeak.md", "BT Speak and BT Braille help",
         "This guide holds the user's manuals for Blazie Technologies' BT Speak and BT Braille notetakers, gathered from the manuals page of the company's site in December 2026. Each device is a category and each section of its manual an article.\r\n\r\nBlazie Technologies was started by Deane Blazie, who made the Braille 'n Speak in the 1980s; the BT Speak is a pocket computer with a braille keyboard and speech, and the BT Braille adds a braille display. The company also offers audio tutorials, webinars and an email list for users on its site."),
        ("Orbit Research braille devices", "OrbitBrailleHelp", readOrbitBraille, "OrbitResearch.md", "Orbit Research braille devices help",
         "This guide holds Orbit Research's user guides for its braille devices, gathered from Orbit's support pages in December 2026, among them the Orbit Reader 20, Orbit Reader 40, Orbit Reader Q20 and Q40, Orbit Flow 40 and Orbit Writer. Each device is a category and each section of its user guide an article. Only the newest English edition of each guide is here.\r\n\r\nOrbit's quick start guides and command references repeat what the user guides say, so they are not here."),
        ("B2G", "B2GHelp", readB2G, "B2G.md", "B2G help",
         "This guide holds the documents for the B2G (Braille to Go), the braille notetaker from National Braille Press (NBP), made with help from Deane Blazie, gathered in December 2026 from the archive of its documents kept by BRLTTY, whose maintainer wrote the B2G's user interface. Each document, such as the quick start, the user interface manual and the guide to its editor, is a category, and its sections the articles."),
        ("Bee", "BeeHelp", readBee, "Bee.md", "Bee help",
         "This guide holds the help for Bee, the personal AI wearable that listens to conversations and turns them into summaries, reminders and to-dos, which Amazon bought in 2025 and sells as Bee Frontier, worn on the wrist or clipped on, and Bee Eclipse, attached to a phone. It was gathered in December 2026 from Bee's help centre, a public Notion site, each of its topics a category.\r\n\r\nBee records conversations, including other people's, so its privacy topic is worth reading before you wear it."),
        ("Muse Charm", "MuseCharmHelp", readMuseCharm, "MuseCharm.md", "Muse Charm help",
         "This guide holds Meta's help for Muse Charm, the keychain-sized device with a small touch screen, cameras and its own cellular connection that gives you Muse, Meta's personal AI agent, without your phone, gathered from Meta's help centre in December 2026: setting it up, using it, and troubleshooting.\r\n\r\nMuse Charm is set up with two apps signed in to the same Meta account: the Meta AI app pairs the device and handles its settings, and the Muse app sets up the agent and its connected apps. The help for Muse itself is a guide of its own in this collection."),
        ("Plaud", "PlaudHelp", readPlaud, "Plaud.md", "Plaud help",
         "This guide holds Plaud's help centre, gathered from support.plaud.ai in December 2026: its devices that record and transcribe conversations, Plaud Note, Plaud Note Pro, Plaud NotePin and Plaud NotePin S, and the Plaud app, each with its getting-started articles, questions and answers, and troubleshooting, under the device's name.\r\n\r\nPlaud's devices record what people say near them; where you are, the law may require everyone's consent to be recorded."),
        # THE ALEXA+ SERVICES (18 December 2026): thirteen guides from the AlexaSkills directory.
        ('Amazon Fresh and Whole Foods Market', 'AmazonFreshHelp', readAmazonFresh, 'AmazonFresh.md', 'Amazon Fresh and Whole Foods Market help',
         "This guide holds Amazon's own help for grocery shopping with Amazon Fresh and Whole Foods Market on Amazon, gathered from Amazon's help pages in December 2026: getting started, delivery and pickup, changing an upcoming order, and items that arrive wrong, damaged or missing. Alexa+ can order from both for you."),
        ('Apple Music', 'AppleMusicHelp', readAppleMusic, 'AppleMusic.md', 'Apple Music help',
         "This guide holds Apple's user guide for Apple Music on the web, gathered from support.apple.com in December 2026: subscribing, searching for music, playing your library and radio, favorites and lyrics. The Music app on the iPhone and the Mac is covered in Apple's guides to those devices. Alexa+ can play Apple Music once your account is linked."),
        # THE ECHO'S RIVALS (19 December 2026): Google's and Apple's speakers and displays.
        ('Apple HomeView', 'AppleHomeViewHelp', readAppleHomeView, 'AppleHomeView.md', 'Apple HomeView help',
         "This guide holds Apple's HomeView User Guide, gathered from support.apple.com in December 2026. HomeView is Apple's smart display, its answer to Amazon's Echo Show: a small screen with speakers and a camera, set on a speaker base or mounted on a wall, run by Siri. The guide covers setting it up, Siri, its faces, apps and widgets, Control Center, settings, user profiles, smart home control, updates and resetting."),
        ("Arby's", 'ArbysHelp', readArbys, 'Arbys.md', "Arby's help",
         "This guide holds Arby's own Contact Us and FAQ page, gathered from arbys.com in December 2026: the Arby's app, ordering online and paying, delivery, the rewards program, promo codes, coupons and gift cards. Amazon has named Arby's as a partner for Alexa+."),
        ('Cengage', 'CengageHelp', readCengage, 'Cengage.md', 'Cengage help',
         "This guide holds Cengage's help for students and instructors, gathered from help.cengage.com in December 2026: signing in, joining a course, course keys and access codes, and the help for each of its learning platforms, such as MindTap and WebAssign, each article under the topic or platform that lists it."),
        ('Gemini for Home', 'GeminiForHomeHelp', readGoogleTopics, 'GeminiForHome.md', 'Gemini for Home help',
         "This guide holds Google's own help for its smart speakers and displays and their voice assistant, Gemini for Home, gathered from the Google Home help centre at support.google.com in December 2026. These are Google's answer to Amazon's Echo and Alexa: the Google Home Speaker of 2026 and the Nest Mini, Nest Audio and Nest Hub before it. Gemini for Home replaced Google Assistant on them, and you still wake it by saying \"Hey Google.\" The guide covers setting up a speaker or display, talking with Gemini, music and media, alarms and timers, calls and broadcasts, routines and smart home control, and fixing problems.\r\n\r\nGoogle keeps this help in one centre with its cameras, doorbells, thermostats and locks, so the gathering kept to the speakers, displays and the voice assistant; an article it reached on another device is kept under its own topic. The categories are Google's own topics."),
        ('HomePod', 'HomePodHelp', readHomePod, 'HomePod.md', 'HomePod help',
         "This guide holds Apple's HomePod User Guide, gathered from support.apple.com in December 2026. HomePod and HomePod mini are Apple's smart speakers, its answer to Amazon's Echo, run by Siri. The guide covers setting up a HomePod or a stereo pair, touch controls, Siri, playing music, podcasts and radio, calls, alarms and timers, Intercom, controlling your home, profiles for each person in it, and using HomePod with an iPhone, Apple TV or Mac. Using HomePod with VoiceOver is under Accessibility."),
        # AI CODING HELPERS (19 December 2026): the tools in a BITS Development thread; Claude Code and Visual Studio
        # Code have guides of their own.
        ('GitHub Copilot', 'GitHubCopilotHelp', readGitHubCopilot, 'GitHubCopilot.md', 'GitHub Copilot help',
         "This guide holds GitHub's own documentation for GitHub Copilot, its AI coding assistant, gathered from docs.github.com in December 2026: Copilot in your editor, in GitHub's command-line tool and on github.com, its plans, and setting it up for students and teachers. It also holds GitHub's accessibility guides, such as the one on setting up Copilot's command-line tool for a screen reader. The categories are the sections of GitHub's documentation."),
        ('CodeRoad', 'CodeRoadHelp', readCodeRoad, 'CodeRoad.md', 'CodeRoad help',
         "This guide holds CodeRoad's own documentation, gathered from coderoad.github.io in December 2026. CodeRoad is a free extension for Visual Studio Code that plays interactive coding tutorials inside the editor: you read each step, write the code, and its tests check your work as you go. freeCodeCamp uses it for some of its courses. The documentation covers setting it up, how it works, and building, testing and editing a tutorial of your own. The categories are the sections of CodeRoad's own sidebar."),
        ('Indeed', 'IndeedHelp', readIndeed, 'Indeed.md', 'Indeed help',
         "This guide holds Indeed's Job Seeker Help Center, gathered from support.indeed.com in December 2026: your account, searching and applying for jobs, your resume and profile, messages with employers, company pages and reviews, staying safe, and fixing problems. It is for job seekers; Indeed's help for employers is left out. The categories are the Help Center's own topics."),
        ('Belarc Advisor', 'BelarcAdvisorHelp', readBelarcAdvisor, 'BelarcAdvisor.md', 'Belarc Advisor help',
         "This guide holds what Belarc publishes about its free Belarc Advisor, gathered from belarc.com in December 2026: what the Advisor reports about a computer, and its frequently asked questions -- privacy, installing and removing it, security definitions and errors. Belarc publishes no help centre for it. Each question is a section of its own."),
        ('TripIt', 'TripItHelp', readTripIt, 'TripIt.md', 'TripIt help',
         "This guide holds TripIt's help centre, gathered from help.tripit.com in December 2026: adding and editing travel plans, sharing trips, TripIt Pro, the apps, Inbox Sync, calendars and account settings. The categories are TripIt's own folders."),
        ('Fandango', 'FandangoHelp', readFandango, 'Fandango.md', 'Fandango help',
         "This guide holds Fandango's help site, gathered from support.fandango.com in December 2026: its answers to questions from people who buy movie tickets. Amazon has said Alexa+ will buy movie tickets through Fandango."),
        ('Headspace', 'HeadspaceHelp', readHeadspace, 'Headspace.md', 'Headspace help',
         "This guide holds Headspace's help centre, gathered from help.headspace.com in December 2026: help for its meditation and mindfulness app, each article under Headspace's own category."),
        ('Ticketmaster', 'TicketmasterHelp', readTicketmaster, 'Ticketmaster.md', 'Ticketmaster help',
         "This guide holds Ticketmaster's help centre, gathered from help.ticketmaster.com in December 2026: presales, accessible tickets, mobile tickets, VIP packages and the Face Value Exchange, among its general help. Ticketmaster also keeps ticket help for many tours, gathered under a heading of their own. Alexa+ can remind you when tickets go on sale."),
        ('Vagaro', 'VagaroHelp', readVagaro, 'Vagaro.md', 'Vagaro help',
         "This guide holds Vagaro's help centre, gathered from support.vagaro.com in December 2026. Vagaro books appointments with salons, spas and fitness studios. Most of its help is written for the businesses that use it. Alexa+ can book appointments through Vagaro."),
        ('Yahoo Sports', 'YahooSportsHelp', readYahooSports, 'YahooSports.md', 'Yahoo Sports help',
         "This guide holds Yahoo's help for Yahoo Sports and Yahoo Fantasy, gathered from help.yahoo.com in December 2026: mostly playing Yahoo Fantasy football and its other fantasy games, each article under the topic that lists it."),
        ('Yelp', 'YelpHelp', readYelp, 'Yelp.md', 'Yelp help',
         "This guide holds Yelp's support site, in its United States English edition, gathered from yelp-support.com in December 2026: Yelp for Consumers, reviews and photos, claiming a business page, advertising on Yelp, and legal questions. Amazon has said Alexa+ will find local businesses and home services through Yelp."),
        ("Notion", "NotionHelp", readNotion, "Notion.md", "Notion help",
         "This guide holds Notion's help centre, in its United States English edition, gathered from notion.com/help in December 2026: its reference docs and its step-by-step guides, each under the topic that lists it, such as Notion basics, Pages and blocks, Databases and Notion AI. Notion's own article on keyboard shortcuts is among them.\r\n\r\nNotion Academy's courses, the templates gallery, the developers' site and the editions for other countries and languages are not here."),
        ("Canva", "CanvaHelp", readCanva, "Canva.md", "Canva help",
         "This guide holds Canva's help centre, in its United States English edition, gathered from canva.com/help in December 2026, each article under the topic that lists it. Among them are Canva's own pages on using a screen reader in the editor, its accessibility features and its keyboard shortcuts.\r\n\r\nCanva lets a visitor read only so many help pages at a time, so the help was gathered over several days. Its policies, its developers' site and its editions for other countries and languages are not here."),
        ("Mozilla Thunderbird", "MozillaThunderbirdHelp", readThunderbird, "MozillaThunderbird.md", "Mozilla Thunderbird help",
         "This guide holds Mozilla's help for Thunderbird, its free email program for the desktop, gathered from Mozilla's support site in December 2026. Each of Mozilla's ten Thunderbird topics, such as Accounts, Accessibility and Email and messaging, is a category, and each article is under the topic that lists it.\r\n\r\nThunderbird for Android, the forums and the help in other languages are not here, and neither are Firefox articles that a Thunderbird article links."),
        ("ARC", "ArcHelp", readArc, "Arc.md", "ARC help",
         "This guide holds what TPGi, now part of Vispero, publishes openly about ARC, its platform for testing and monitoring the accessibility of websites, gathered in December 2026: the ARC Platform's own page and its user flows page, with their questions and answers; the page for the free ARC Toolkit, a browser extension that tests the page in front of you from the browser's developer tools; the page for JAWS Connect, a free way to hear from JAWS users about a site; and a transcript of the ARC HelpDesk quick guide. Most of TPGi's older ARC pages now lead to Vispero's one ARC page, so each is here once.\r\n\r\nThe ARC Platform's own user guide is inside the platform, for people with an ARC account, so it is not here. The help for JAWS Inspect, TPGi's other testing tool, is a guide of its own in this collection."),
        ("JAWS Inspect", "JawsInspectHelp", readJawsInspect, "JawsInspect.md", "JAWS Inspect help",
         "This guide holds the help for JAWS Inspect, Vispero's tool for testing how the JAWS screen reader reads a web page or a document, gathered in December 2026 from TPGi's JAWS Inspect download and support page: how to install and license it, its installation settings, its release notes, its Quick Start Guide, its guide to a license server, and the transcripts of its six video tutorials, one for each of its reports. TPGi's article on testing for JAWS compatibility is here too.\r\n\r\nJAWS Inspect is sold by subscription; without a license it runs as a demonstration that gives only part of its text. JAWS itself need not be installed. The help for ARC, TPGi's testing platform, is a guide of its own in this collection."),
        ("Arke", "ArkeHelp", readArke, "Arke.md", "Arke help",
         "This guide holds the help for Arke, a free, open source file manager for Windows by the developer known as Koimsurai, gathered in December 2026 from the readme and documentation pages in its public repository on GitHub. Arke says every command can be reached from the keyboard and that it works with screen readers, checked with NVDA. The readme's parts are under About Arke; each documentation page, such as the keyboard guide, is a category of its own.\r\n\r\nArke is published only on GitHub, in its Scoop bucket and in a mirror on SourceForge; its developer warns that other download sites serve files that do not match, some of them malware. Its history of changes, its notes for contributors and its code layout are not here, and neither are its pictures."),
        # BLIND APPS: one guide for each app since 21 December 2026, added after this list by blindAppPlan.
        ("TTCom", "TtcomHelp", readDougLee, "Ttcom.md", "TTCom and Doug Lee's scripts",
         "This guide holds Doug Lee's own documentation, gathered from dlee.org in December 2026: TTCom, his text-based TeamTalk client, and the JAWS scripts and NVDA add-ons he publishes for programs made by others, including his scripts for ham radio programs. Each page of his is one article. One publisher, several programs, as with Hartgen Consultancy elsewhere in this collection.\r\n\r\nThe help for many of the programs his scripts work with has a guide of its own here, among them Discord, MicroSIP, TeamSpeak, TeamTalk, TeamViewer, 3CX, Virtual Audio Cable, Winlink and Wireshark."),
        # EMACS AND EMACSPEAK (4 December 2026): Texinfo manuals, read by readTexinfo.
        ("Emacspeak", "EmacspeakHelp", readEmacspeak, "Emacspeak.md", "Emacspeak help",
         "This guide holds the Emacspeak user manual by T. V. Raman, gathered from the project's own site in December 2026. Emacspeak is a speech interface to the Emacs editor, which its author calls the complete audio desktop: it speaks what Emacs shows, with changes of voice for structure such as headings and code.\r\n\r\nThe manual covers installing Emacspeak, its basic use, the audio desktop, its online help, and the many Emacs packages it speaks for, one section each. The manual's copyright page, its chapter on how to write for the manual and its author's look back over twenty years are left out, with its indexes."),
        ("GNU Emacs", "EmacsHelp", readEmacs, "Emacs.md", "GNU Emacs help",
         "This guide holds the GNU Emacs manual, gathered from gnu.org in December 2026, a chapter to a category: the screen, keys and commands, files and buffers, windows, searching, editing text and programs, and customizing Emacs. Emacs runs on Windows as on other systems.\r\n\r\nThe manual's indexes, the licenses it prints and the GNU Manifesto are left out. For a speech interface to Emacs, see the Emacspeak guide."),
        # GUIDECONNECT, LIBREOFFICE BASE AND B.SUITE (4 December 2026): the rest of the Homer Suite comparison.
        ("Dolphin GuideConnect", "DolphinGuideConnectHelp", readDolphinGuideConnect, "GuideConnect.md", "GuideConnect help",
         "This guide holds Dolphin's own help for GuideConnect, gathered from its knowledge base, its questions page and its user manual in December 2026. GuideConnect is Dolphin's simple, talking, large-print way to use a computer, tablet or TV for email, books, news, the web and documents, made for people with sight loss and run with a keyboard or a remote control.\r\n\r\nThe knowledge base's own folders are the categories: setting up and running GuideConnect, troubleshooting, email, dictation, books and news, and Connect and View, its camera tool. Dolphin's questions page follows, a category for each of its groups. Then comes the GuideConnect User Manual, each of its chapters a category beginning \"Manual:\", among them the address book, where contacts are added, edited, sorted and used for email, letters and video calls. Articles about Dolphin's other products, SuperNova and EasyReader, are left out."),
        ("LibreOffice Base", "LibreOfficeBaseHelp", readLibreOfficeBase, "LibreOfficeBase.md", "LibreOffice Base help",
         "This guide holds the help for LibreOffice Base, the database part of the free LibreOffice suite, gathered from help.libreoffice.org in December 2026. Base makes and opens databases of its own and connects to others, with tables, queries, forms and reports.\r\n\r\nIts how-to pages come first, then Base's windows, menus and dialogs, its wizards and its shortcut keys. The help for Writer, Calc and LibreOffice's other parts is not here."),
        ("Eurobraille b.suite", "EurobrailleBSuiteHelp", readEurobrailleBSuite, "BSuite.md", "Eurobraille b.suite help",
         "This guide holds Eurobraille's documentation for b.suite, its braille transcription software for Windows, gathered from Eurobraille's site in December 2026. b.suite turns text, mathematics and music into braille and back, and replaces Eurobraille's older esysuite.\r\n\r\nEurobraille publishes two documents, the manual and the music guide, each a category here, split at its own chapters."),
        ("Access", "AccessHelp", readMicrosoftAccess, "Access.md", "Access help",
         "This guide holds Microsoft's own help for Access, its desktop database app, gathered from support.microsoft.com in December 2026. It covers tables, fields and relationships, queries, forms, reports, macros, importing and linking data, and managing a database file, with Microsoft's articles on using Access with a screen reader.\r\n\r\nMicrosoft writes one article for many versions of each app. This guide keeps the latest only: the Microsoft 365 app on Windows, which is where Access runs. An article Microsoft wrote only for an older version such as 2016 or 2021 is left out, and so are legal pages and programmers' references."),
        ("Word", "WordHelp", readMicrosoftWord, "Word.md", "Word help",
         "This guide holds Microsoft's own help for Word, gathered from support.microsoft.com on 14 November 2026. It covers writing, formatting, layout, reviewing, mail merge, references and Word's field codes.\r\n\r\nMicrosoft writes one article for many versions of each app. This guide keeps the latest only, on the surfaces this collection covers: the Microsoft 365 app on Windows, the web version, and the iPhone and iPad apps. An article Microsoft wrote only for a Mac, for Android, or for an older version such as 2016 or 2021 is left out, and so are legal pages and programmers' references. Each article's first line says which versions it applies to, and where an article has a part for each platform, each part is headed with its platform's name. Microsoft files many articles in no topic of their own, so this guide places them by the words in their titles; what fits no topic is under Miscellaneous. The accessibility articles, which include Microsoft's instructions for using the app with a screen reader, are under Accessibility and keyboard."),
        ("Claude web", "ClaudeHelp", readClaudeWeb, "ClaudeWeb.md", "Claude help: web, plans and connectors",
         "This guide holds Anthropic's own help for Claude on the web at claude.ai, gathered from support.claude.com in November 2026. It covers getting started, chats and projects, features such as artifacts, memory and research, settings, usage limits, troubleshooting, the paid plans, connectors to other apps, Claude in Chrome, Claude for Education, and Anthropic's safety rules for users.\r\n\r\nAnthropic writes one help centre for every way of using Claude, so this collection splits it into six guides: ClaudeWeb.md for Claude on the web and in Chrome, with plans, connectors and safety; ClaudeDesktop.md for the Windows app; ClaudeIos.md for the iPhone and iPad app; ClaudeCowork.md for Cowork; ClaudeCode.md for Claude Code; and ClaudeDuet.md for Duet. Each article is in one guide only. Articles written only for a Mac or for Android are left out, since this collection covers Windows, the web and the iPhone and iPad. Also left out are pages for an organization's administrators, and Anthropic's collections on its programming interface and Console, Amazon Bedrock, identity management, and privacy and legal terms. The categories are Anthropic's own, taken from the trail of collections printed above each article."),
        ("Claude desktop", "ClaudeHelp", readClaudeDesktop, "ClaudeDesktop.md", "Claude help: the Windows desktop app",
         "This guide holds Anthropic's own help for the Claude desktop app on Windows, gathered from support.claude.com in November 2026. It covers installing and updating the app, its settings and shortcuts, and desktop extensions, which let Claude reach programs and files on your computer.\r\n\r\nAnthropic writes one help centre for every way of using Claude, so this collection splits it into six guides: ClaudeWeb.md for Claude on the web and in Chrome, with plans, connectors and safety; ClaudeDesktop.md for the Windows app; ClaudeIos.md for the iPhone and iPad app; ClaudeCowork.md for Cowork; ClaudeCode.md for Claude Code; and ClaudeDuet.md for Duet. Each article is in one guide only. Articles written only for a Mac or for Android are left out, since this collection covers Windows, the web and the iPhone and iPad. Also left out are pages for an organization's administrators, and Anthropic's collections on its programming interface and Console, Amazon Bedrock, identity management, and privacy and legal terms. The categories are Anthropic's own, taken from the trail of collections printed above each article."),
        ("Claude iOS", "ClaudeHelp", readClaudeIos, "ClaudeIos.md", "Claude help: the iPhone and iPad app",
         "This guide holds Anthropic's own help for the Claude app on the iPhone and iPad, gathered from support.claude.com in November 2026. It covers installing the app, signing in, voice mode, and the features the app shares with the web.\r\n\r\nAnthropic writes one help centre for every way of using Claude, so this collection splits it into six guides: ClaudeWeb.md for Claude on the web and in Chrome, with plans, connectors and safety; ClaudeDesktop.md for the Windows app; ClaudeIos.md for the iPhone and iPad app; ClaudeCowork.md for Cowork; ClaudeCode.md for Claude Code; and ClaudeDuet.md for Duet. Each article is in one guide only. Articles written only for a Mac or for Android are left out, since this collection covers Windows, the web and the iPhone and iPad. Also left out are pages for an organization's administrators, and Anthropic's collections on its programming interface and Console, Amazon Bedrock, identity management, and privacy and legal terms. The categories are Anthropic's own, taken from the trail of collections printed above each article."),
        ("Claude Cowork", "ClaudeHelp", readClaudeCowork, "ClaudeCowork.md", "Claude help: Cowork",
         "This guide holds Anthropic's own help for Cowork, gathered from support.claude.com in November 2026. Cowork is Claude's way of taking on longer tasks that work with your files and apps and hand back finished work. The guide covers starting a task, connecting folders and apps, scheduled tasks, and what Cowork can and cannot do.\r\n\r\nAnthropic writes one help centre for every way of using Claude, so this collection splits it into six guides: ClaudeWeb.md for Claude on the web and in Chrome, with plans, connectors and safety; ClaudeDesktop.md for the Windows app; ClaudeIos.md for the iPhone and iPad app; ClaudeCowork.md for Cowork; ClaudeCode.md for Claude Code; and ClaudeDuet.md for Duet. Each article is in one guide only. Articles written only for a Mac or for Android are left out, since this collection covers Windows, the web and the iPhone and iPad. Also left out are pages for an organization's administrators, and Anthropic's collections on its programming interface and Console, Amazon Bedrock, identity management, and privacy and legal terms. The categories are Anthropic's own, taken from the trail of collections printed above each article."),
        ("Claude Code", "ClaudeHelp", readClaudeCode, "ClaudeCode.md", "Claude help: Claude Code",
         "This guide holds Anthropic's own help for Claude Code, gathered from support.claude.com in November 2026. Claude Code is Anthropic's coding agent, used from a terminal, the web, the desktop app or a phone. The guide covers setting it up with a paid plan, its usage limits, and Anthropic's launch guides. Anthropic's full technical reference for Claude Code lives in its developer documentation, which this guide does not hold.\r\n\r\nAnthropic writes one help centre for every way of using Claude, so this collection splits it into six guides: ClaudeWeb.md for Claude on the web and in Chrome, with plans, connectors and safety; ClaudeDesktop.md for the Windows app; ClaudeIos.md for the iPhone and iPad app; ClaudeCowork.md for Cowork; ClaudeCode.md for Claude Code; and ClaudeDuet.md for Duet. Each article is in one guide only. Articles written only for a Mac or for Android are left out, since this collection covers Windows, the web and the iPhone and iPad. Also left out are pages for an organization's administrators, and Anthropic's collections on its programming interface and Console, Amazon Bedrock, identity management, and privacy and legal terms. The categories are Anthropic's own, taken from the trail of collections printed above each article."),
        ("Claude Duet", "ClaudeHelp", readClaudeDuet, "ClaudeDuet.md", "Claude help: Duet",
         "This guide holds Anthropic's own help for Claude Duet, gathered from support.claude.com in November 2026. It covers getting started with Duet and paying through Link by Stripe or Shop Pay. It is short because the source is short.\r\n\r\nAnthropic writes one help centre for every way of using Claude, so this collection splits it into six guides: ClaudeWeb.md for Claude on the web and in Chrome, with plans, connectors and safety; ClaudeDesktop.md for the Windows app; ClaudeIos.md for the iPhone and iPad app; ClaudeCowork.md for Cowork; ClaudeCode.md for Claude Code; and ClaudeDuet.md for Duet. Each article is in one guide only. Articles written only for a Mac or for Android are left out, since this collection covers Windows, the web and the iPhone and iPad. Also left out are pages for an organization's administrators, and Anthropic's collections on its programming interface and Console, Amazon Bedrock, identity management, and privacy and legal terms. The categories are Anthropic's own, taken from the trail of collections printed above each article."),
        # THE QUILL FAMILY (10 December 2026): six apps from one gathering of quillforall.org, a guide each.
        ("QUILL", "QuillHelp", readQuill, "Quill.md", "QUILL help",
         "This guide holds Community Access's own help for QUILL, its free, screen-reader-first writing and document studio for Windows and macOS, gathered from quillforall.org in December 2026: the user guide, the hands-on tutorials, the questions page and the release notes. Its GitHub and WordPress workbenches have guides of their own, Quill GitHub and QuillPress. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("QUILL Lite", "QuillHelp", readQuillLite, "QuillLite.md", "QUILL Lite help",
         "This guide holds Community Access's own help for QUILL Lite, its small talking text editor for Windows with optional AI help and dictation, gathered from quillforall.org in December 2026: the user guide, the lessons, the AI guide and the release notes. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("Quill Radio", "QuillHelp", readQuillRadio, "QuillRadio.md", "Quill Radio help",
         "This guide holds Community Access's own help for Quill Radio, its internet radio player for Windows and the successor to the ACB Radio Tuner, gathered from quillforall.org in December 2026: the user guide, the tutorials and the release notes. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("Quill Weather", "QuillHelp", readQuillWeather, "QuillWeather.md", "Quill Weather help",
         "This guide holds Community Access's own help for Quill Weather, its weather app for Windows that reads conditions and forecasts and watches saved places for alerts, gathered from quillforall.org in December 2026: the user guide, the lessons and the release notes. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("QUILL Scan", "QuillHelp", readQuillScan, "QuillScan.md", "QUILL Scan help",
         "This guide holds Community Access's own help for QUILL Scan, its free Windows app for scanning pages and reading them with a screen reader, gathered from quillforall.org in December 2026: the user guide, the keyboard reference and the release notes. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("Quill Converter", "QuillHelp", readQuillConverter, "QuillConverter.md", "Quill Converter help",
         "This guide holds Community Access's own help for Quill Converter, its Windows app that changes sound and video files from one format to another, gathered from quillforall.org in December 2026: the user guide, the keyboard reference and the release notes. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("QUILL Cast", "QuillHelp", readQuillCast, "QuillCast.md", "QUILL Cast help",
         "This guide holds Community Access's own help for QUILL Cast, its podcast player for Windows made for listening with a screen reader, gathered from quillforall.org in December 2026: the user guide, the tutorials, the release notes and the changelog. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("QUILL Transcribe", "QuillHelp", readQuillTranscribe, "QuillTranscribe.md", "QUILL Transcribe help",
         "This guide holds Community Access's own help for QUILL Transcribe, its Windows app that types what you say into the program you are using, gathered from quillforall.org in December 2026: the user guide, the tutorials, the release notes and the changelog. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("QUILL Studio", "QuillHelp", readQuillStudio, "QuillStudio.md", "QUILL Studio help",
         "This guide holds Community Access's own help for QUILL Studio, its audiobook and audio production app for Windows, gathered from quillforall.org in December 2026: the user guide and the release notes. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("QUILL Media Player", "QuillHelp", readQuillPlayer, "QuillMediaPlayer.md", "QUILL Media Player help",
         "This guide holds Community Access's own help for the QUILL Media Player, its audiobook and media player for screen reader and braille display users, used inside QUILL or as an app of its own, gathered from quillforall.org in December 2026. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("Quill Inkwell", "QuillHelp", readQuillInkwell, "QuillInkwell.md", "Quill Inkwell help",
         "This guide holds Community Access's own help for Quill Inkwell, its Windows app that expands abbreviations in every program, gathered from quillforall.org in December 2026: the user guide and the release notes. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("Quill GitHub", "QuillHelp", readQuillGitHub, "QuillGitHub.md", "Quill GitHub help",
         "This guide holds Community Access's own help for Quill GitHub, its GitHub Workbench for Windows, used inside QUILL or as an app of its own, gathered from quillforall.org in December 2026: the user guide, the full GitHub guide, the keyboard and screen reader reference and the release notes. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("QuillPress", "QuillHelp", readQuillPress, "QuillPress.md", "QuillPress help",
         "This guide holds Community Access's own help for QuillPress, its WordPress Workbench for Windows for writing, publishing and managing a WordPress site and its forms, used inside QUILL or as an app of its own, gathered from quillforall.org in December 2026: the user guide, the full WordPress and forms guide and the release notes. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("QUILL Tasks", "QuillHelp", readQuillTasks, "QuillTasks.md", "QUILL Tasks help",
         "This guide holds Community Access's own help for QUILL Tasks, its task list app, gathered from quillforall.org in December 2026: the user guide, three lessons and the development release notes. The app is an early preview with no installer yet, meant for trying with made-up tasks, so the guide is short because the source is short. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        ("QuillVille", "QuillHelp", readQuillVille, "QuillVille.md", "QuillVille help",
         "This guide holds Community Access's own help for QuillVille, its free Windows app that finds, installs, opens and updates the QUILL family of apps, gathered from quillforall.org in December 2026: the user guide, the key card, the release notes and the changelog. Its sibling guides cover the rest of the QUILL family from the same publisher: QUILL, QUILL Cast, Quill Converter, Quill GitHub, Quill Inkwell, QUILL Lite, QUILL Media Player, QuillPress, Quill Radio, QUILL Scan, QUILL Studio, QUILL Tasks, QUILL Transcribe, QuillVille and Quill Weather."),
        # PAYMENTS (24 November 2026)
        ("Stripe", "StripeHelp", readStripe, "Stripe.md", "Stripe help",
         "This guide holds Stripe's own support articles, gathered from support.stripe.com on 20 November 2026. Stripe is a service businesses use to take payments online and in person, send invoices, run subscriptions and get paid out to their bank. The articles are written for the people who run a Stripe account: payments, refunds and disputes, payouts, billing and invoices, taxes and tax forms, verifying a business, Connect for platforms and marketplaces, Terminal card readers, and keeping an account secure. The categories are Stripe's own topics.\r\n\r\nLeft out on purpose: articles for programmers, that is the API and Webhooks topics, the move off Stripe's older Sources API, and any article whose title names an API; legal notices and policy statements; and articles for Android alone, as this collection covers Windows, the web, iPhone and iPad, and Alexa. Stripe's developer documentation is a separate site and is not here. Link, Stripe's checkout for shoppers, has a guide of its own, Link.md."),
        ("Link", "LinkHelp", readLink, "Link.md", "Link help",
         "This guide holds the support articles for Link, gathered from support.link.com on 20 November 2026. Link is Stripe's way to save your payment details once and check out quickly at the many online stores that use Stripe. It covers your Link account, paying and purchases, verifying who you are, keeping your data private, the Link card and balance, buying cryptocurrency, and paying through AI agents. The categories are Link's own topics.\r\n\r\nLink is run by Stripe, whose help for businesses is a separate guide, Stripe.md. When a charge on your statement says it was sold through Link, the article on that charge explains who to contact."),
        # MAPPING (28 November 2026)
        ("QGIS", "QgisHelp", readQgis, "QGIS.md", "QGIS help",
         "This guide holds the QGIS project's own documentation for QGIS 3.44, gathered from docs.qgis.org in November 2026. QGIS is a free, open-source geographic information system: a desktop program for making maps and for studying data tied to places, such as the bus stops, routes and timetables a transit agency publishes. It holds three of the project's manuals, each under its own headings: the User Guide, which documents every part of the program; the Training Manual, a course of lessons with exercises; and A Gentle Introduction to GIS, which explains the ideas behind maps and spatial data.\r\n\r\nFor transit work, three places are worth knowing first. The network analysis algorithms, which find shortest paths and the area reachable within a distance or time along a network, are in the User Guide under Processing providers and algorithms, and the Training Manual teaches them in its Vector Analysis module. Using processing from the command line, under QGIS processing framework, describes qgis_process, which runs any of those algorithms from a command prompt rather than the map window. QGIS has no tools of its own for GTFS, the format transit agencies publish schedules in; that work is done with plugins, whose help is kept by their own authors and is not here.\r\n\r\nThe manuals are written for every desktop system QGIS runs on, so a few passages speak of macOS or Linux; they are left as the publisher wrote them. Left out on purpose: the PyQGIS cookbook, the server manual and the developers' guide, which are written for programmers and server administrators; the Training Manual's module on QGIS Server; the manual's page on contributing to itself; and the translated editions. A chapter's opening page that only lists its sections is not repeated here, since its sections are. The licence A Gentle Introduction to GIS is published under, the GNU Free Documentation License, is left out as legal text.\r\n\r\nMany chapters are a single long page. A category here needs at least two articles, so each manual's one-page chapters are gathered under that manual's Other chapters heading, each still titled with its chapter's own name."),
        # RESEARCH REPOSITORIES (29 November 2026)
        ("Figshare", "FigshareHelp", readFigshare, "Figshare.md", "Figshare help",
         "This guide holds Figshare's own user guides, gathered from info.figshare.com in November 2026. Figshare is a repository where researchers share data, figures, papers and software and give each a DOI, a lasting address for citing it. It covers signing up, uploading files, describing and publishing your work, embargoes and versions, projects and collections, searching and reusing others' work, and meeting funders' data-sharing rules. The categories are Figshare's own.\r\n\r\nLeft out on purpose: the guides to Figshare's programming interface and OAI-PMH service, which are written for programmers, and Figshare's policies, which are legal text. Figshare's separate help site for institutions that run their own Figshare is not here either, as most of it is written for those institutions' administrators. Zenodo, the Open Science Framework and OpenAIRE have guides of their own in this collection."),
        ("OpenAIRE", "OpenAIREHelp", readOpenAire, "OpenAIRE.md", "OpenAIRE help",
         "This guide holds OpenAIRE's own help, gathered in November 2026 from its helpdesk at helpdesk.openaire.eu and its guides at www.openaire.eu. OpenAIRE is a European organization that links research publications, data and software from repositories around the world, and runs services built on those links: Argos for data management plans, CONNECT and MONITOR for research communities and funders, PROVIDE for repositories, and others. The helpdesk's answers are filed under each service, as OpenAIRE files them; the guides are filed under the headings of OpenAIRE's Guides page, including its guides for researchers on managing and sharing data.\r\n\r\nLeft out on purpose: the helpdesk's legal answers, on terms, licences, privacy and data governance; the guides written for funders and research administrators, such as policy checklists and model policies; and the guidelines for repository developers, which live on other sites. Zenodo, the repository OpenAIRE works with most closely, has a guide of its own in this collection, as do Figshare and the Open Science Framework."),
        ("Open Science Framework", "OSFHelp", readOsf, "OpenScienceFramework.md", "Open Science Framework help",
         "This guide holds the Center for Open Science's own help for the Open Science Framework, OSF for short, gathered from help.osf.io in November 2026. OSF is a free web site for planning, running and sharing research: projects and their components, registrations and preregistrations, preprints, and links to institutions and to storage services such as Dropbox. It covers getting started, accounts and security, the move to OSF's newer design, projects, registrations, preprints, and OSF's work with institutions, meetings and collections. The categories are OSF's own collections.\r\n\r\nLeft out on purpose: the translated help guides, which are these same guides in other languages; the pages for member institutions of the Center for Open Science; and pages about OSF's programming interface, which are written for programmers. Zenodo, Figshare and OpenAIRE have guides of their own in this collection."),
        ("Zenodo", "ZenodoHelp", readZenodo, "Zenodo.md", "Zenodo help",
         "This guide holds Zenodo's own help, gathered in November 2026 from help.zenodo.org and its question-and-answer pages at support.zenodo.org. Zenodo is a free repository run by CERN, where anyone can share research data, software, papers and other work and get a DOI, a lasting address for citing it. The Docs sections cover getting started, depositing, sharing and collaborating, communities, your profile, and GitHub and software. The Guides explain using Zenodo to meet Horizon Europe and NIH data-sharing rules. The answers to common questions are under headings that begin with FAQ, in Zenodo's own categories, so they stay apart from the Docs on the same subjects.\r\n\r\nLeft out on purpose: Zenodo's pages for developers, which document its programming interface, and its policy and privacy answers, which are legal text. OpenAIRE, which works closely with Zenodo, has a guide of its own in this collection, as do Figshare and the Open Science Framework."),
    ]
    lPlan += blindAppPlan() + federalAppPlan()
    # ONE ENTRY PER GUIDE (version 2). The plan had grown a second copy of twenty entries, from Org mode to Remote
    # Incident Manager, so those guides were built twice in every run; the first entry for a guide now wins.
    # A GUIDE MADE FROM A NEWER HARVEST (15 November 2026): Google Forms is now built from the Docs editors' harvest,
    # and September's GoogleFormsHelp entry stays for its record. The first entry whose harvest is here wins; when none
    # is here, the first entry, as before.
    lPlan = sorted(lPlan, key=lambda t: 0 if os.path.isdir(os.path.join(sParent, t[1])) else 1)
    lUnique, setFiles = [], set()
    for tEntry in lPlan:
        if tEntry[3].lower() in setFiles:
            logging.info("plan: a second entry for %s is ignored", tEntry[3])
            continue
        setFiles.add(tEntry[3].lower())
        lUnique.append(tEntry)
    lPlan = lUnique
    if lOnly:
        setOnly = {s.lower() for s in lOnly}
        lPlan = [t for t in lPlan if t[0].lower() in setOnly or os.path.splitext(t[3])[0].lower() in setOnly or t[3].lower() in setOnly]
    lResults, lsShrunk = [], []
    iNoHarvest = iCurrent = 0
    dRebuilt = readRebuiltRecord(sParent)
    # NEVER SILENT FOR MINUTES (15 November 2026): Excel's guide takes minutes to build, and this script said nothing
    # until every guide was done, so a build that was working looked hung and was stopped. Each guide is now named as it
    # starts and its result said as it ends.
    print("Checking %d guide%s against their harvests." % (len(lPlan), "" if len(lPlan) == 1 else "s"), flush=True)
    for sProduct, sFolder, functionRead, sFile, sTitle, sPreamble in lPlan:
        sHarvest = os.path.join(sParent, sFolder)
        if not os.path.isdir(sHarvest):
            iNoHarvest += 1
            logging.info("%s: no harvest folder at %s, so it is not built", sProduct, sHarvest)
            # A READER CHANGED AFTER ITS HARVEST WAS DELETED (23 November 2026): the guide cannot be rebuilt here, so
            # say how to get it rebuilt rather than leave it silently stale.
            nGone = readerChangedTime(sFile)
            sGuideGone = os.path.join(sOutput, sFile)
            if nGone and os.path.isfile(sGuideGone) and os.path.getmtime(sGuideGone) < nGone:
                print("%s: its reader changed, but its harvest was deleted after it was built; harvestQueue gathers it "
                      "again in the next cycle, and it is rebuilt then." % sFile, flush=True)
                logging.info("%s: reader changed after its harvest was deleted; it needs a fresh gathering", sProduct)
            continue
        sGuide = os.path.join(sOutput, sFile)
        # A GUIDE IS REBUILT ONLY WHEN ITS HARVEST IS NEWER (version 2): the Homer rule that a build does again only
        # what has changed. A guide named on the command line is always rebuilt, which is how a guide whose reader
        # changed is brought up to date: build GoodMaps.
        # A READER THAT CHANGED REBUILDS ITS GUIDES (1.264.1, 20 November 2026): the Claude guides built on 19 November
        # kept duplicate articles and owners' pages after their reader was fixed, because their harvest was older than
        # they were, and naming them on a command line is a step outside build_release. dReaderChanged gives the time a
        # guide's reader last changed; a guide older than that is rebuilt by the ordinary build, once, and logged.
        if readerNeedsRebuild(sFile, sGuide, dRebuilt):
            logging.info("%s: its reader changed (%s) since %s was rebuilt for it, so it is rebuilt", sProduct, dReaderChanged[sFile], sFile)
        elif bChanged and not lOnly and os.path.isfile(sGuide) and os.path.getmtime(sGuide) >= newestTime(sHarvest):
            iCurrent += 1
            logging.info("%s: %s is newer than its harvest, so it is left as it is", sProduct, sFile)
            continue
        print("Building %s from %s..." % (sFile, sFolder), flush=True)
        nStarted = time.time()
        try:
            lArticles = functionRead(sHarvest)
            sPath = os.path.join(sOutput, sFile)
            # A GATHERING THAT CAME BACK EMPTY DOES NOT REPLACE A GUIDE (16 December 2026): a guide gathered again,
            # because its reader changed after its harvest was deleted, is kept as it was when the new gathering
            # yields no article, such as when a site starts refusing the harvester.
            # NOR IS A GUIDE WRITTEN FROM NO ARTICLE (16 December 2026, the 15:16 and 15:23 builds): Skydive's and
            # Thunderbird's harvests hold only refusals, so each build wrote an empty guide, failed its gates, and moved
            # it to notes\retired again (Skydive-3.md, Skydive-4.md). A harvest that gives no article now builds
            # nothing, logged, and is not counted as a failure; the guide waits for a gathering that succeeds.
            if not lArticles and sProduct in setGroupedBlindApps: continue
            if not lArticles and (sProduct in setThinBlindApps or sProduct in setThinFederalApps):
                print("  %s: its help is too short for a guide of its own, so none is written." % sProduct, flush=True)
                continue
            if not lArticles:
                bKept = os.path.isfile(sPath) and re.search(r"^### ", io.open(sPath, encoding="utf-8-sig", errors="replace").read(), re.M)
                logging.warning("%s: its harvest gave no article, so %s", sProduct, "%s is kept as it was" % sFile if bKept else "no guide is written")
                print("  %s: its harvest gave no article, so %s." % (sProduct, "the guide is kept as it was" if bKept else "no guide is written"), flush=True)
                continue
            sWas = io.open(sPath, encoding="utf-8-sig", errors="replace").read() if os.path.isfile(sPath) else ""
            sText = buildGuide(sProduct, sTitle, sPreamble, lArticles, sPath)
            sShrunk = noteShrinkage(sProduct, sWas, sText)
            if sShrunk: lsShrunk.append(sShrunk)
            if dReaderChanged.get(sFile, "") >= sRecordSince:
                dRebuilt[sFile.lower()] = dReaderChanged[sFile]
                writeRebuiltRecord(sParent, dRebuilt)
                logging.info("%s: recorded in %s as rebuilt for its reader change of %s", sProduct, sRebuiltRecord, dReaderChanged[sFile])
            lFailures = runGates(sProduct, sPath, sText)
            lResults.append((sProduct, len(re.findall(r"^### ", sText, re.M)), len(sText.split()), len(lFailures)))
        except Exception as oError:
            logging.exception("%s failed to build: %s", sProduct, oError)
            lResults.append((sProduct, 0, 0, -1))
        sProduct, iArticles, iWords, iFailures = lResults[-1]
        print("  %s: %d articles, %d words, %s, %d seconds" % (sProduct, iArticles, iWords,
              "all clean" if iFailures == 0 else ("failed to build" if iFailures < 0 else "%d gate failures" % iFailures),
              int(time.time() - nStarted)), flush=True)
    # A GUIDE WITH NO ARTICLES IS NOT PUBLISHED (16 December 2026). OpenAI's help answered Skydive's gathering, even in
    # Edge, with Cloudflare's check for a person, so its guide was written with a preamble and no article, failed its
    # gates, and was still pushed as Skydive.htm. A planned guide that holds no article now moves, with its page, to
    # notes\retired, logged, so the push drops it; when a later gathering succeeds, the guide is built afresh.
    if bBuild:
        for tEntry in lPlan:
            sEmpty = os.path.join(sOutput, tEntry[3])
            if not os.path.isfile(sEmpty): continue
            if re.search(r"^### ", io.open(sEmpty, encoding="utf-8-sig", errors="replace").read(), re.M): continue
            lRetiredNow = []
            for sName in (tEntry[3], os.path.splitext(tEntry[3])[0] + ".htm"):
                if os.path.isfile(os.path.join(sOutput, sName)):
                    moveInto(os.path.join(sOutput, sName), os.path.join(sOutput, "notes", "retired"), lRetiredNow)
            logging.info("retire %s: it holds no article; moved %s", tEntry[3], "; ".join("%s -> %s" % t for t in lRetiredNow))
            print("%s holds no article, so it is not published; it is in notes\\retired until a gathering succeeds." % tEntry[3])
    # A GUIDE REPLACED BY OTHERS IS RETIRED BY THE BUILD (19 November 2026). Claude.md, one guide for all of Claude, gave
    # way that day to six guides, one a surface. Once every guide that replaces it is built and passes its gates, the old
    # guide and its page move to notes\retired, logged, so the push drops them and nothing is deleted.
    if bBuild:
        for sOld, lNew in [("Claude.md", ["ClaudeWeb.md", "ClaudeDesktop.md", "ClaudeIos.md", "ClaudeCowork.md", "ClaudeCode.md", "ClaudeDuet.md"])]:
            if not os.path.isfile(os.path.join(sOutput, sOld)) and not os.path.isfile(os.path.join(sOutput, os.path.splitext(sOld)[0] + ".htm")): continue
            lMissing = [s for s in lNew if not os.path.isfile(os.path.join(sOutput, s))]
            lFailed = [t[0] for t in lResults if t[3] != 0 and any(os.path.splitext(s)[0].lower() == t[0].replace(" ", "").lower() for s in lNew)]
            if lMissing or lFailed:
                logging.info("retire %s: waiting, since %s", sOld, "missing " + ", ".join(lMissing) if lMissing else "failed " + ", ".join(lFailed))
                continue
            lRetiredNow = []
            for sName in (sOld, os.path.splitext(sOld)[0] + ".htm"):
                if os.path.isfile(os.path.join(sOutput, sName)):
                    moveInto(os.path.join(sOutput, sName), os.path.join(sOutput, "notes", "retired"), lRetiredNow)
            if lRetiredNow:
                logging.info("retire %s: replaced by %s; moved %s", sOld, ", ".join(lNew), "; ".join("%s -> %s" % t for t in lRetiredNow))
                print("Retired %s, replaced by %d guides; it is in notes\\retired." % (sOld, len(lNew)))
    # BLIND APPS GIVE WAY TO A GUIDE EACH (21 December 2026): BlindApps.md is retired once every app in blindApps.tsv
    # that was built this run is clean and every other app either has its guide or was found too small for one.
    if bBuild and os.path.isdir(os.path.join(sParent, "BlindAppsHelp")):
        sOld = "BlindApps.md"
        lApps = [t for t in lPlan if t[1] == "BlindAppsHelp"]
        # An app none of whose pages is in the harvest does not hold the old guide back, which never held it either;
        # its guide comes with the gathering that brings it.
        lMissing = [t[0] for t in lApps if t[0] not in setThinBlindApps and t[0] not in setGroupedBlindApps
                    and t[0] not in setUngatheredApps and not os.path.isfile(os.path.join(sOutput, t[3]))]
        lFailed = [t[0] for t in lResults if t[3] != 0 and any(t[0] == u[0] for u in lApps)]
        if lMissing or lFailed:
            logging.info("retire %s: waiting, since %s", sOld, "missing " + ", ".join(lMissing) if lMissing else "failed " + ", ".join(lFailed))
        else:
            lRetiredNow = []
            for sName in (sOld, "BlindApps.htm"):
                if os.path.isfile(os.path.join(sOutput, sName)):
                    moveInto(os.path.join(sOutput, sName), os.path.join(sOutput, "notes", "retired"), lRetiredNow)
            if lRetiredNow:
                iBuilt = len([t for t in lApps if os.path.isfile(os.path.join(sOutput, t[3]))])
                logging.info("retire %s: replaced by %d guides; moved %s", sOld, iBuilt, "; ".join("%s -> %s" % t for t in lRetiredNow))
                print("Retired BlindApps.md: the blind apps now have %d guides, a maker's small apps sharing one; the old "
                      "guide is in notes\\retired." % iBuilt)
    # AN APP THAT JOINS ITS MAKER'S SHARED GUIDE GIVES UP ITS OWN (31 December 2026). When a maker's second small app is
    # added, both move to the shared guide, and the first app's old guide stayed beside it (AccDCTechnicalStyleGuide.htm).
    # Once the shared guide is built and clean, the app's own guide moves to notes\\retired.
    if bBuild and os.path.isdir(os.path.join(sParent, "BlindAppsHelp")):
        dRead, dGroup = blindGrouping(os.path.join(sParent, "BlindAppsHelp"))
        for sApp, sMaker in sorted(dGroup.items()):
            if not any(t[0] == "Apps by %s" % makerKey(sMaker) and t[3] == 0 for t in lResults): continue
            lRetiredNow = []
            for sName in (blindAppFile(sApp), os.path.splitext(blindAppFile(sApp))[0] + ".htm"):
                if os.path.isfile(os.path.join(sOutput, sName)):
                    moveInto(os.path.join(sOutput, sName), os.path.join(sOutput, "notes", "retired"), lRetiredNow)
            if lRetiredNow:
                logging.info("retire %s: %s is now in %s; moved %s", blindAppFile(sApp), sApp, makerFile(sMaker), "; ".join("%s -> %s" % t for t in lRetiredNow))
                print("Retired %s: %s is now in %s; the old guide is in notes\\retired." % (blindAppFile(sApp), sApp, makerFile(sMaker)))
    if bBuild and os.path.isdir(os.path.join(sParent, "FederalMobileAppsHelp")):
        lApps = [t for t in lPlan if t[1] == "FederalMobileAppsHelp"]
        lMissing = [t[0] for t in lApps if t[0] not in setThinFederalApps and t[0] not in setUngatheredApps
                    and not os.path.isfile(os.path.join(sOutput, t[3]))]
        lFailed = [t[0] for t in lResults if t[3] != 0 and any(t[0] == u[0] for u in lApps)]
        if lMissing or lFailed:
            logging.info("retire FederalMobileApps.md: waiting, since %s", "missing " + ", ".join(lMissing) if lMissing else "failed " + ", ".join(lFailed))
        else:
            lRetiredNow = []
            for sName in ("FederalMobileApps.md", "FederalMobileApps.htm"):
                if os.path.isfile(os.path.join(sOutput, sName)):
                    moveInto(os.path.join(sOutput, sName), os.path.join(sOutput, "notes", "retired"), lRetiredNow)
            if lRetiredNow:
                logging.info("retire FederalMobileApps.md: replaced by a guide for each app; moved %s", "; ".join("%s -> %s" % t for t in lRetiredNow))
                print("Retired FederalMobileApps.md: each federal app with enough help now has a guide of its own; the old "
                      "guide is in notes\\retired.")
    iBuilt = len(lResults)
    print("Guides built: %d; already current: %d; no harvest here: %d." % (iBuilt, iCurrent, iNoHarvest))
    for sLine in lsShrunk: print("Worth a look: " + sLine)
    logging.info("SUMMARY: %d built, %d current, %d without a harvest", iBuilt, iCurrent, iNoHarvest)
    iResult = 1 if any(t[3] != 0 for t in lResults) else 0
    if iResult: print("A guide failed its gates or its build, so this run fails; the log names the failures.")
    if bBuild:
        # THE TIDY STEP (1 December 2026): before the pages are made, so each guide it mends gets its page rebuilt.
        try:
            tidyCollection(sOutput)
        except Exception as oError:
            logging.exception("tidy: stopped with an error, and the guides it had not reached are unchanged: %s", oError)
            print("The tidy step stopped with an error; the log has it. The build goes on.")
        lMasked = maskSecretsInGuides(sOutput)
        if lMasked: print("Cut secret-shaped keys from %s, so the push is not refused." % ", ".join(lMasked))
    # THE .htm OF EVERY CHANGED GUIDE (version 2): the kit's fixPages, which gives each page one level-one heading,
    # its language, a main landmark and working links, and reports what it could not settle.
    if bBuild:
        sFix = os.path.join(kitFolder(), "scripts", "fixPages.py")
        lCommand = [sys.executable, sFix, sOutput, "--changed"]
        if not os.path.isfile(sFix):
            logging.error("the kit's fixPages.py is not at %s, so no .htm was built", sFix)
            print("The kit's fixPages.py was not found, so no web page was built.")
            iResult = 1
        else:
            oRun = subprocess.run(lCommand, capture_output=True, text=True, errors="replace")
            logging.info("RUN %s: exit %d", " ".join(lCommand), oRun.returncode)
            for sLine in (oRun.stdout or "").splitlines(): logging.info("    fixPages: %s", sLine)
            for sLine in (oRun.stderr or "").splitlines(): logging.error("    fixPages: %s", sLine)
            sSaid = [sLine for sLine in (oRun.stdout or "").splitlines() if not re.match(r"\d+ of \d+: ", sLine)]
            for sLine in sSaid: print(sLine)
            if oRun.returncode != 0: iResult = 1
    if bBuild: pruneHarvests(sParent, sOutput, lPlan, lResults)
    logging.info("RUN ENDED %s", "with failures" if iResult else "cleanly")
    print("Log: " + sLogPath)
    return iResult


if __name__ == "__main__": sys.exit(main())
