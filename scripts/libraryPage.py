"""libraryPage.py -- a Homer app's database library as one web page, with a direct download for every database and a
direct link to every spoken tutorial of the app.

    libraryPage                      write DbDo's library page where MyPages keeps it
                                     (<drive>:\\MyPages\\pages\\DbDoLibrary), or in the kit's work\\DbDoLibrary
    libraryPage <folder>             write it in that folder; the folder's name, less "Library", names the app
    libraryPage <folder> --app <app folder> --registry <library.inix>
                                     read the app and the registry from these, as a test does

WHY (2 December 2026). Jamal asked for DbDoLibrary, a Homer directory page of the free knowledge bases and other
databases DbDo's library offers, with a direct download of each, a description and its facts, and a direct link to each
of DbDo's tutorials, as another way for people to learn what is available. MyPages' post runs this before it posts, as it
runs skillsPage for Homer Skills, so the page always says what the library's own list says.

WHERE THE WORDS COME FROM, so the page can never disagree with the app:
    the registry       library.inix in the library's repository, as published: each database's title, kind, summary,
                       version, download address, sizes, license and source. Read from GitHub; when GitHub cannot be
                       read, the copy the app's last publish left in work\\library\\publish.
    the app's settings configs\\Library.inix: the library's repository and readmeIntro, the paragraph on getting a
                       database from inside the app.
    the app's walks    help\\Tutorial_<n>_<Name>.inix for each walk's title and one-line intro, and help\\TutorialFeed.xml
                       for its recording and length. Each heading links to the mp3 in the app's repository, which plays
                       at once; Transcript links to the walk in help\\Tutorials.md as GitHub shows it.
Nothing is written when nothing changed, so the page is posted only when the library or the walks changed.

THE LOG is HomerDev-libraryPage-<stamp>.log in the kit's logs folder, or %LOCALAPPDATA%\\HomerDev\\logs when the kit's
folder cannot be written.
"""

import datetime, io, os, platform, re, string, sys, urllib.request, xml.etree.ElementTree

sBranch = "main"
sLicense = "CC BY-SA 4.0"
sLicenseUrl = "https://creativecommons.org/licenses/by-sa/4.0/"
sOwner = "JamalMazrui"
sUserAgent = "HomerDev-libraryPage/1.0 (https://github.com/JamalMazrui/HomerDev)"

# The groups, in the order the page shows them, and a sentence for each. KNOWLEDGEBASES AND TRAILS (13 December 2026,
# Jamal): one word, like database, which a screen reader says as he hopes, beside trails. The registry's value stays
# "knowledge base", which every DbDo already installed accepts; kindKey reads either spelling, and the heading and its
# anchor say knowledgebase.
lKinds = [
    ("knowledge base", "Knowledgebases", "Collections to search and read, most of them searched by whole words with full-text search."),
    ("trail", "Trails", "Databases for your own records, each with examples to show the way: a job search, books, music, radio and more."),
    ("sample", "Samples", "The sample databases many SQL lessons use, for practicing queries."),
]

sLogPath = ""


def kindKey(sKind):
    """A database's kind as the groups name it: "knowledgebase", one word, is the registry's "knowledge base"."""
    s = (sKind or "").strip().lower()
    return "knowledge base" if s == "knowledgebase" else s


def logLine(sText):
    """One line in the log."""
    if not sLogPath: return False
    with io.open(sLogPath, "a", encoding="utf-8") as fLog:
        fLog.write(datetime.datetime.now().strftime("%H:%M:%S") + "  " + sText + "\n")
    return True


def say(sText):
    """A line for the console, and the log."""
    print(sText, flush=True)
    return logLine("SAY " + sText)


def kitFolder():
    """The kit's folder: the parent of scripts."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def countNoun(iCount, sNoun, sPlural=""):
    """1 database, 2 databases."""
    return "%d %s" % (iCount, sNoun if iCount == 1 else (sPlural or sNoun + "s"))


def sizeText(iBytes):
    """A size as a person says it: 15 KB, 1.6 MB, 38 MB."""
    if iBytes >= 10 * 1000 * 1000: return "%d MB" % round(iBytes / 1e6)
    if iBytes >= 1000 * 1000: return "%.1f MB" % (iBytes / 1e6)
    return "%d KB" % max(1, round(iBytes / 1e3))


def titleKey(sTitle):
    """The order by title: case ignored, and a leading A, An or The."""
    return re.sub(r"^(a|an|the)\s+", "", sTitle.strip().lower())


def readInix(sText):
    """An .inix text as {section: {key: value}}; keys before any section are under "". Multi-line values are not used
    by the files read here."""
    dOut, sSection = {"": {}}, ""
    for sLine in sText.replace("\r\n", "\n").split("\n"):
        sStrip = sLine.strip()
        if not sStrip or sStrip.startswith(";"): continue
        oMatch = re.match(r"^\[(.+)\]$", sStrip)
        if oMatch:
            sSection = oMatch.group(1); dOut.setdefault(sSection, {}); continue
        if "=" in sStrip:
            sKey, sValue = sStrip.split("=", 1)
            dOut[sSection][sKey.strip()] = sValue.strip()
    return dOut


def fetchText(sUrl):
    """The text at a web address, or "" when it cannot be read."""
    try:
        oRequest = urllib.request.Request(sUrl, headers={"User-Agent": sUserAgent})
        with urllib.request.urlopen(oRequest, timeout=60) as oResponse:
            sText = oResponse.read().decode("utf-8-sig", "replace")
        logLine("GET %s -> %d characters" % (sUrl, len(sText)))
        return sText
    except Exception as oError:
        logLine("GET %s failed: %s" % (sUrl, oError))
        return ""


def registryText(sApp, sRepository, sRegistryPath):
    """The published registry: from the path given, else GitHub, else the app's last publish."""
    if sRegistryPath:
        logLine("registry from %s, as asked" % sRegistryPath)
        return io.open(sRegistryPath, encoding="utf-8-sig").read()
    sText = fetchText("https://raw.githubusercontent.com/%s/%s/library.inix" % (sRepository, sBranch))
    if "[" in sText: return sText
    sCopy = os.path.join(sApp, "work", "library", "publish", "library.inix")
    if os.path.isfile(sCopy):
        say("The library's list could not be read from GitHub, so the copy from the app's last publish is used.")
        return io.open(sCopy, encoding="utf-8-sig").read()
    return ""


def appFolder(sAppName, sOut, sKit):
    """The app's project folder: beside MyPages or the kit, or at the root of any drive."""
    lsTries = [os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(sOut))), sAppName),
               os.path.join(os.path.dirname(sKit), sAppName)]
    if os.name == "nt":
        lsTries += ["%s:\\%s" % (s, sAppName) for s in string.ascii_uppercase if os.path.isdir("%s:\\" % s)]
    for sTry in lsTries:
        if os.path.isfile(os.path.join(sTry, "configs", "Library.inix")): return sTry
    return ""


def githubAnchor(sHeading):
    """The anchor GitHub gives a Markdown heading: lower case, punctuation but hyphens and spaces gone, spaces hyphens."""
    sOut = re.sub(r"[^\w\- ]", "", sHeading.strip().lower())
    return sOut.replace(" ", "-")


# THE BRANCH THE REPOSITORY SERVES (3 December 2026): EdSharp and FileDir serve master, the rest main. The project's own
# git checkout says which; these are the answers when it cannot be read. suitePage reads every Homer Suite app's walks
# through walks() below, so its links and this page's are made the same way.
dBranches = {"EdSharp": "master", "FileDir": "master"}


def branchOf(sApp, sAppName):
    """The branch the app's repository serves: from its checkout's .git/HEAD, else dBranches, else main."""
    try:
        sHead = io.open(os.path.join(sApp, ".git", "HEAD"), encoding="utf-8").read().strip()
        oMatch = re.match(r"^ref: refs/heads/(.+)$", sHead)
        if oMatch: return oMatch.group(1)
    except OSError:
        pass
    return dBranches.get(sAppName, sBranch)


def walks(sApp, sAppName, sBranchName=""):
    """The app's spoken tutorials: [{number, title, intro, mp3, transcript, minutes}], in order. sBranchName is the
    repository's branch, by default the one branchOf reads."""
    sServed = sBranchName or branchOf(sApp, sAppName)
    sHelp = os.path.join(sApp, "help")
    dLengths, dFiles = {}, {}
    sFeed = os.path.join(sHelp, "TutorialFeed.xml")
    if os.path.isfile(sFeed):
        for oItem in xml.etree.ElementTree.parse(sFeed).getroot().iter("item"):
            sTitle = (oItem.findtext("title") or "").strip()
            oEnclosure = oItem.find("enclosure")
            sDuration = ""
            for oChild in oItem:
                if oChild.tag.endswith("duration"): sDuration = (oChild.text or "").strip()
            dFiles[sTitle] = oEnclosure.get("url", "") if oEnclosure is not None else ""
            lsParts = [int(s) for s in sDuration.split(":") if s.isdigit()]
            iSeconds = sum(i * 60 ** n for n, i in enumerate(reversed(lsParts)))
            if iSeconds: dLengths[sTitle] = max(1, round(iSeconds / 60.0))
    lsHeadings = []
    sTranscript = os.path.join(sHelp, "Tutorials.md")
    if os.path.isfile(sTranscript):
        lsHeadings = [m.group(1) for m in re.finditer(r"^## (.+)$", io.open(sTranscript, encoding="utf-8-sig").read(), re.M)]
    lOut = []
    for sName in sorted(os.listdir(sHelp)):
        oMatch = re.match(r"^Tutorial_(\d)_(.+)\.inix$", sName)
        if not oMatch: continue
        dAbout = readInix(io.open(os.path.join(sHelp, sName), encoding="utf-8-sig").read()).get("about", {})
        sTitle = dAbout.get("Title", "%s - %s" % (oMatch.group(1), oMatch.group(2).replace("_", " ")))
        sFile = dFiles.get(sTitle, "tutorials/%s_%s.mp3" % (oMatch.group(1), oMatch.group(2)))
        sHeading = next((s for s in lsHeadings if s.strip() == sTitle), "")
        lOut.append({"number": int(oMatch.group(1)), "title": sTitle, "intro": dAbout.get("Intro", "").strip(),
                     "mp3": "https://github.com/%s/%s/raw/%s/help/%s" % (sOwner, sAppName, sServed, sFile),
                     "transcript": "https://github.com/%s/%s/blob/%s/help/Tutorials.md%s" % (sOwner, sAppName, sServed, ("#" + githubAnchor(sHeading)) if sHeading else ""),
                     "minutes": dLengths.get(sTitle, 0)})
        logLine("WALK %s: %s minutes, %s" % (sTitle, dLengths.get(sTitle, "?"), sFile))
    return lOut


def databases(dRegistry):
    """The registry's databases: [{name, title, kind, summary, ...}]."""
    lOut = []
    for sName, dEntry in dRegistry.items():
        if not sName or not dEntry.get("url"): continue
        d = dict(dEntry); d["name"] = sName; d["title"] = dEntry.get("title", sName)
        d["size"] = int(dEntry.get("size", "0") or 0); d["dbSize"] = int(dEntry.get("dbSize", "0") or 0)
        lOut.append(d)
    return lOut


def anchorOf(dDb):
    """A database's heading anchor."""
    return "db-" + re.sub(r"[^a-z0-9]+", "-", dDb["name"].lower()).strip("-")


def linked(sText, sUrl):
    """Text as a link when there is an address."""
    return "[%s](%s)" % (sText, sUrl) if sUrl else sText


def pageText(sAppName, lDbs, lWalks, dSettings):
    """The page's Markdown."""
    sPage = sAppName + " Library"
    lsKinds = [k for k, _, _ in lKinds]
    dGroups = {k: sorted([d for d in lDbs if kindKey(d.get("kind", "")) == k], key=lambda d: titleKey(d["title"])) for k in lsKinds}
    lOther = sorted([d for d in lDbs if kindKey(d.get("kind", "")) not in lsKinds], key=lambda d: titleKey(d["title"]))
    iDbs = len(lDbs)
    lShipped = [d for d in lDbs if d.get("ship", "").lower() == "yes"]
    iMinutes = sum(w["minutes"] for w in lWalks)
    sMonth = datetime.date.today().strftime("%B %Y")
    lsOut = ["---",
             'title: "%s"' % sPage,
             'subtitle: "A Directory of %d Free Databases for %s, the Database Program Built for Working by Ear or by Touch"' % (iDbs, sAppName),
             'description: "Free knowledgebases and trails, ready-made databases for %s, each heading a direct download, with what each holds, its size, license and source, and the spoken tutorials that teach %s."' % (sAppName, sAppName),
             'author: "Jamal Mazrui"',
             'date: "%s"' % sMonth,
             "lang: en-US",
             'license: "%s"' % sLicense,
             'license_url: "%s"' % sLicenseUrl,
             "keywords:", "  - blind", "  - databases", "  - knowledgebases", "  - screen readers", "  - %s" % sAppName,
             "---", ""]
    # Introduction
    sIntro = re.sub(r"\[%s\]\([^)]*\)" % re.escape(sAppName), sAppName, dSettings.get("readmeIntro", ""))
    sIntro = sIntro.replace("The public databases %s can install, each with a sentence on what it holds. " % sAppName, "")
    # Where the downloads live is said in the notes; the page keeps only how to get a database from inside the app.
    sIntro = re.sub(r"\s*Each database is one SQLite file.*$", "", sIntro, flags=re.S)
    lsOut += ["## Introduction {#introduction}", "",
              "%s is a directory of %d free databases for %s, a database program for Windows designed for people who "
              "use a screen reader, by ear through speech or by touch through braille. Some are knowledgebases, collections to search and read "
              "such as talking books, accessibility guidelines and audio-described films. Others are ready-made databases for your "
              "own records, such as a job search, books you read and internet radio stations to play." % (sPage, iDbs, sAppName), "",
              "Each database is one file that carries everything it needs: its tables, its saved searches and reports, and the "
              "notices its sources ask for. Every heading below is a direct download of that file. Under it comes a "
              "sentence on what it holds, then its facts in alphabetical order, among them what it holds and does: its "
              "records and tables, and the views, reports and saved searches it carries. %d of them come with %s itself; the rest are "
              "a download away." % (len(lShipped), sAppName), ""]
    if sIntro.strip(): lsOut += [sIntro.strip(), ""]
    lsOut += ["After the databases come %s's spoken tutorials, %s that teach the program by walking through the databases, then "
              "notes and two appendixes, which list the databases again by title and by size." % (sAppName, countNoun(len(lWalks), "walk")), "",
              "The databases belong to their sources, under the licenses each names. This directory's own text and arrangement "
              "are available under [%s](%s)." % (sLicense, sLicenseUrl), ""]
    # Table of contents
    lsOut += ["## Table of Contents {#table-of-contents}", "", "- [Introduction](#introduction)", "- [By the Numbers](#by-the-numbers)",
              "- [Getting %s](#getting-the-app)" % sAppName, "- [Getting a Database](#getting-a-database)"]
    for sKind, sHeading, _ in lKinds:
        if dGroups[sKind]: lsOut.append("- [%s (%d)](#kind-%s)" % (sHeading, len(dGroups[sKind]), sKind.replace(" ", "")))
    if lOther: lsOut.append("- [Other Databases (%d)](#kind-other)" % len(lOther))
    if lWalks: lsOut.append("- [%s Tutorials (%d)](#tutorials)" % (sAppName, len(lWalks)))
    lsOut += ["- [Notes](#notes)", "- [Appendix A: Databases by Title](#appendix-a-databases-by-title)",
              "- [Appendix B: Databases by Size](#appendix-b-databases-by-size)", ""]
    # By the numbers
    dLargest = max(lDbs, key=lambda d: d["dbSize"]) if lDbs else None
    # COUNTED FROM THE DATABASES, NOT THEIR SUMMARIES (30 December 2026). The page said 8 databases have full-text search
    # because 8 summaries happen to say "full text"; 36 of the 43 have an index. caps, read from each database, says so;
    # a summary is asked only about a database whose file could not be read.
    iFullText = sum(1 for d in lDbs if (d["caps"].get("search") if d.get("caps") else "full text" in d.get("summary", "").lower()))
    lsLicenses = sorted({d.get("license", "") for d in lDbs if d.get("license")})
    lsOut += ["## By the Numbers {#by-the-numbers}", ""]
    lsOut.append("- %s in %d groups: %s." % (countNoun(iDbs, "database"), sum(1 for k in lsKinds if dGroups[k]) + (1 if lOther else 0),
                 ", ".join("%d %s" % (len(dGroups[k]), h.lower()) for k, h, _ in lKinds if dGroups[k])))
    lsOut.append("- %s with %s; the other %d %s downloaded from inside it or from this page." % (
        countNoun(len(lShipped), "database") + (" comes" if len(lShipped) == 1 else " come"), sAppName, iDbs - len(lShipped), "is" if iDbs - len(lShipped) == 1 else "are"))
    if dLargest:
        lsOut.append("- Together they come to %s; the largest, [%s](#%s), is %s." % (
            sizeText(sum(d["dbSize"] for d in lDbs)), dLargest["title"], anchorOf(dLargest), sizeText(dLargest["dbSize"])))
    if iFullText: lsOut.append("- %s searched by whole words with full-text search." % (countNoun(iFullText, "database") + (" is" if iFullText == 1 else " are")))
    lCaps = [d["caps"] for d in lDbs if d.get("caps")]
    if lCaps:
        lsOut.append("- Together they carry %s, %s and %s, each one a key or a menu away in %s." % (
            countNoun(sum(c.get("views", 0) for c in lCaps), "view"), countNoun(sum(c.get("reports", 0) for c in lCaps), "report"),
            countNoun(sum(c.get("scripts", 0) for c in lCaps), "saved search or script", "saved searches and scripts"), sAppName))
    if lWalks: lsOut.append("- %d spoken %s %s %d minutes in all." % (len(lWalks), "tutorial" if len(lWalks) == 1 else "tutorials", "runs" if len(lWalks) == 1 else "run", iMinutes))
    lsOut.append("")
    # Getting the app
    lsOut += ["## Getting %s {#getting-the-app}" % sAppName, "",
              "%s is free and open source, for Windows. [The %s installer](https://github.com/%s/%s/releases/latest/download/%s_setup.exe) "
              "downloads the latest version directly; it installs %s with its own databases and offers what it works best with, "
              "such as scripts for your screen reader. [%s on GitHub](https://github.com/%s/%s) has its source, its guide and its "
              "history." % (sAppName, sAppName, sOwner, sAppName, sAppName, sAppName, sAppName, sOwner, sAppName), "",
              "A database here is a SQLite file, so any program that reads SQLite can open it too; %s is the one built for a "
              "screen reader." % sAppName, ""]
    # Getting a database (2 December 2026, as Jamal asked): the two ways from this page into the app, in alphabetical
    # order. Get Database (Control+Shift+G) takes a database on this computer or at a web address, so a listener can either
    # download a database or copy its link from the browser's context menu and paste it there.
    lsOut += ["## Getting a Database {#getting-a-database}", "",
              "Each heading below links to a database's download. There are two ways to bring one into %s:" % sAppName, "",
              "- **Copy its address, then paste it.** On a database's heading, press Shift+F10 for the browser's context "
              "menu and choose Copy link (in Chrome, Copy link address). In %s, press Control+Shift+G for Get Database, paste "
              "the address into Source path or url with Control+V, and press Control+Enter. %s downloads the database, "
              "checks it and opens it." % (sAppName, sAppName),
              "- **Download it, then install it.** Press Enter on a database's heading to download it. In %s, "
              "press Control+Shift+G for Get Database, choose Browse local file, and pick the file you downloaded. %s "
              "checks the database, copies it into its own folder and opens it." % (sAppName, sAppName), ""]
    # The databases
    def entry(d):
        ls = ["### [%s](%s) {#%s}" % (d["title"], d["url"], anchorOf(d)), "", d.get("summary", "").strip() or d["title"], ""]
        dFields = {}
        if d.get("ship", "").lower() == "yes": dFields["Comes with %s" % sAppName] = "yes"
        if d.get("holds"): dFields["Holds"] = d["holds"][:1].upper() + d["holds"][1:] + "."
        if d.get("license"): dFields["License"] = linked(d["license"], d.get("licenseUrl", ""))
        # One size, the database's own (2 December 2026: no Download field, as Jamal asked; the heading is the download).
        if d["dbSize"]: dFields["Size"] = sizeText(d["dbSize"])
        if d.get("source"): dFields["Source"] = linked(d["source"], d.get("sourceUrl", ""))
        if d.get("version"): dFields["Version"] = d["version"]
        for sKey in sorted(dFields, key=str.lower): ls += ["**%s:** %s" % (sKey, dFields[sKey]), ""]
        return ls
    for sKind, sHeading, sNote in lKinds:
        if not dGroups[sKind]: continue
        lsOut += ["## %s (%d) {#kind-%s}" % (sHeading, len(dGroups[sKind]), sKind.replace(" ", "")), "", sNote, ""]
        for d in dGroups[sKind]: lsOut += entry(d)
    if lOther:
        lsOut += ["## Other Databases (%d) {#kind-other}" % len(lOther), ""]
        for d in lOther: lsOut += entry(d)
    # The walks
    if lWalks:
        lsOut += ["## %s Tutorials (%d) {#tutorials}" % (sAppName, len(lWalks)), "",
                  "%s spoken walks, %d minutes in all, teach %s through the databases above. Two voices take them: a host who "
                  "says what she does, and a second voice playing the screen reader, so you hear what you would hear. Each heading "
                  "opens the walk's recording, an mp3 file; Transcript is every word, with the keys pressed." % (len(lWalks), iMinutes, sAppName), ""]
        for w in lWalks:
            lsOut += ["### [%s](%s) {#walk-%d}" % (w["title"], w["mp3"], w["number"]), ""]
            if w["intro"]: lsOut += [w["intro"], ""]
            lsOut += ["[Transcript](%s)" % w["transcript"], ""]
            if w["minutes"]: lsOut += ["**Length:** %s" % countNoun(w["minutes"], "minute"), ""]
    # Notes
    lsOut += ["## Notes {#notes}", "",
              "- **Made from the library's own list.** This page is written from library.inix, the list %s reads to offer its "
              "databases, so the two always agree. Each download is a release of [the library's repository](https://github.com/%s), "
              "checked after it was published." % (sAppName, dSettings.get("repository", "%s/%sLibrary" % (sOwner, sAppName))),
              "- **A new version replaces an old one.** When a database is rebuilt, its version and download change, and %s's Get "
              "Database offers the update." % sAppName,
              "- **Your own copy is yours.** A database you have changed is not overwritten by an update unless you choose it.", ""]
    # Appendixes
    lsOut += ["## Appendix A: Databases by Title {#appendix-a-databases-by-title}", ""]
    lsOut += ["- [%s](#%s)" % (d["title"], anchorOf(d)) for d in sorted(lDbs, key=lambda d: titleKey(d["title"]))] + [""]
    lsOut += ["## Appendix B: Databases by Size {#appendix-b-databases-by-size}", "", "Largest first.", ""]
    lsOut += ["- [%s](#%s) (%s)" % (d["title"], anchorOf(d), sizeText(d["dbSize"])) for d in sorted(lDbs, key=lambda d: (-d["dbSize"], titleKey(d["title"])))] + [""]
    return "\n".join(lsOut)


def writeIfChanged(sPath, binData):
    """Writes the bytes only when they differ from the file's; returns 1 when written."""
    if os.path.isfile(sPath) and open(sPath, "rb").read() == binData: return 0
    os.makedirs(os.path.dirname(sPath), exist_ok=True)
    with open(sPath, "wb") as fOut: fOut.write(binData)
    logLine("wrote %s, %d bytes" % (sPath, len(binData)))
    return 1


def defaultFolder(sKit, sPage):
    """MyPages' folder for the page on any drive, else the kit's work folder."""
    lsTries = []
    if os.name == "nt":
        lsTries = ["%s:\\MyPages" % s for s in string.ascii_uppercase if os.path.isdir("%s:\\" % s)]
    lsTries.append(os.path.join(os.path.dirname(sKit), "MyPages"))
    for sTry in lsTries:
        if os.path.isdir(os.path.join(sTry, "pages")): return os.path.join(sTry, "pages", sPage)
    return os.path.join(sKit, "work", sPage)


def main(lsArgs):
    global sLogPath
    sKit = kitFolder()
    sLogs = os.path.join(sKit, "logs")
    try:
        os.makedirs(sLogs, exist_ok=True)
        open(os.path.join(sLogs, ".write-test"), "w").close(); os.remove(os.path.join(sLogs, ".write-test"))
    except OSError:
        sLogs = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "HomerDev", "logs")
        os.makedirs(sLogs, exist_ok=True)
    sLogPath = os.path.join(sLogs, "HomerDev-libraryPage-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    logLine("libraryPage %s; Python %s on %s; kit %s; working folder %s; command line %s" % (
        os.path.abspath(__file__), platform.python_version(), platform.platform(), sKit, os.getcwd(), " ".join(sys.argv)))
    dOptions, lsFolders, i = {}, [], 0
    while i < len(lsArgs):
        sArg = lsArgs[i]
        sSwitch = sArg.lower().lstrip("-/")
        if sArg[:1] in ("-", "/") and sSwitch in ("app", "registry") and i + 1 < len(lsArgs):
            dOptions[sSwitch] = lsArgs[i + 1]; i += 2; continue
        lsFolders.append(sArg); i += 1
    sOut = os.path.abspath(lsFolders[0]) if lsFolders else defaultFolder(sKit, "DbDoLibrary")
    sPage = os.path.basename(sOut.rstrip("\\/"))
    sAppName = re.sub(r"Library$", "", sPage) or "DbDo"
    sApp = os.path.abspath(dOptions["app"]) if dOptions.get("app") else appFolder(sAppName, sOut, sKit)
    logLine("output folder %s; app %s at %s" % (sOut, sAppName, sApp or "(not found)"))
    if not sApp:
        say("%s Library page: the %s project, with configs\\Library.inix, was not found, so the page was left as it is." % (sAppName, sAppName))
        return 1
    dSettings = readInix(io.open(os.path.join(sApp, "configs", "Library.inix"), encoding="utf-8-sig").read()).get("", {})
    sRepository = dSettings.get("repository", "%s/%sLibrary" % (sOwner, sAppName))
    sRegistry = registryText(sApp, sRepository, dOptions.get("registry", ""))
    lDbs = databases(readInix(sRegistry)) if sRegistry else []
    if not lDbs:
        say("%s Library page: the library's list could not be read, so the page was left as it is." % sAppName)
        return 1
    lWalks = walks(sApp, sAppName)
    # WHAT EACH HOLDS AND DOES (kit 1.442.0, 10 December 2026, Jamal: "Consider how DbDoLibrary should be updated as a
    # page"). The library's front page on GitHub has said it since kit 1.424.0; this page now says the same, from the
    # same code in publishLibrary, read from the database the app's build made, so the two pages never disagree.
    try:
        import publishLibrary
        for d in lDbs:
            d["caps"] = publishLibrary.capabilities(os.path.join(sApp, "templates", d["name"], d["name"] + ".db"))
            d["holds"] = publishLibrary.capabilitiesText(d["caps"])
    except Exception as oError:
        logLine("what each database holds was not read: %s" % oError)
    for d in lDbs: logLine("DB %s: %s, %s, version %s" % (d["name"], d.get("kind", ""), sizeText(d["size"]), d.get("version", "")))
    sText = pageText(sAppName, lDbs, lWalks, dSettings)
    iWritten = writeIfChanged(os.path.join(sOut, sPage + ".md"), b"\xef\xbb\xbf" + sText.replace("\n", "\r\n").encode("utf-8"))
    say("%s Library page: %s and %s in %s; %s." % (sAppName, countNoun(len(lDbs), "database"), countNoun(len(lWalks), "walk"), sOut,
        "the page was written" if iWritten else "nothing changed"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as oError:
        import traceback
        logLine("CRASH " + traceback.format_exc())
        print("libraryPage stopped: %s. The log is %s." % (oError, sLogPath))
        sys.exit(1)
