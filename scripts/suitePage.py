"""suitePage.py -- the Homer Suite page: DbDo, EdSharp, FileDir and HomerView, what they share, and a direct link to every
spoken tutorial of each.

    suitePage                        write the page where MyPages keeps it (<drive>:\\MyPages\\pages\\HomerSuite),
                                     or in the kit's work\\HomerSuite
    suitePage <folder>               write it in that folder
    suitePage <folder> --app DbDo=<folder> --app EdSharp=<folder> ...
                                     read an app from the folder given, as a test does

WHY (3 December 2026). Jamal asked for a Homer Suite page about the four programs together, each with a Tutorials
heading listing its 10 spoken tutorials, and the features they share highlighted -- not every one, and an example only
where a concept needs one. MyPages' post runs this before it posts, as it runs libraryPage for DbDo Library and
skillsPage for Homer Skills, so the links follow each app's walks.

WHERE THE WORDS COME FROM:
    the apps' walks    libraryPage.walks(), the one reader of an app's help\\Tutorial_<n>_<Name>.inix and
                       help\\TutorialFeed.xml: each walk's title, recording, transcript anchor and length, with the
                       branch each repository serves (EdSharp and FileDir serve master).
    the suite catalog  the kit's data\\SuiteCatalog.inix, for how many commands two or more of the four share.
    this script        the introduction, what they share, and a paragraph on each app, kept here as libraryPage keeps
                       its own.
Nothing is written when nothing changed, so the page is posted only when a walk or this script changed.

THE LOG is HomerDev-suitePage-<stamp>.log in the kit's logs folder, or %LOCALAPPDATA%\\HomerDev\\logs.
"""

import datetime, io, os, platform, re, string, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import libraryPage
import suiteSetup

sOwner = "JamalMazrui"
sPage = "HomerSuite"

# The apps, in alphabetical order: name, anchor, a paragraph, and the installer's file name.
# JAMAL'S OWN WORDS (30 December 2026): these paragraphs, the introduction and the opening of What They Share are the text
# he wrote by hand to announce the suite on 29 December 2026. Keep them as he wrote them. Two facts were fitted to the page:
# the recipe collection comes from the DbDo Library rather than with DbDo, and url is lower case, as everywhere in Homer.
lApps = [
    ("DbDo", "dbdo", "Manage data in relational databases, with features for querying, importing, exporting, scripting, and reporting information, including dedicated support for field types of text, numeric, time, url, and Markdown. Several template databases are built in, such as for tracking a job search, music library, or bookshelf, and the [DbDo Library](https://JamalMazrui.github.io/DbDoLibrary/) offers many more, such as a recipe collection.", "DbDo_setup.exe"),
    ("EdSharp", "edsharp", "Create documents in popular formats including Word documents (.docx), Excel workbooks (.xlsx), PowerPoint presentations (.pptx), Portable Document Format (.pdf), and Markdown (.md). Markdown is the native format of EdSharp, and every import and export to and from that format has been optimized to use the best tools and techniques available, prioritizing the accessibility and usability of each conversion.", "EdSharp_Setup.exe"),
    ("FileDir", "filedir", "Navigate drives and directories of your computer, with convenient hotkeys for searching, sorting, and filtering the list of files and folders in various ways. Additional features, beyond Windows File Explorer, include saying the content of any file type, without moving keyboard focus; converting files to a different format with batch operations; identifying duplicate files for deletion; and playing any audiovisual media in a flexible dialog, with hotkeys for navigating and recording content.", "FileDir_setup.exe"),
    ("HomerView", "homerview", "Browse files of almost any type including EPUB, PDF, PowerPoint, and Excel formats, which are auto-converted to a virtual web page, with many enhancements to existing screen reader features in a browser. Features, supported in both JAWS and NVDA, include reporting on the accessibility of any page, downloading files from it, or extracting its main content for reading.", "HomerView_setup.exe"),
]

# What they share: same-shaped items, in alphabetical order, each with one example only where it helps.
lsShared = [
    "**Commands found by name.** Alt+F10, the Alternate Menu, lists every command with its key, so you can search for a command whose key you forget.",
    "**Dialogs alike.** OK, Cancel and Help sit in the same order; Control+Enter means OK and F1 means Help from any control.",
    "**Help on demand.** Control+F1 turns on the Key Describer: then a key says what it would do instead of doing it.",
    "**Local AI.** In DbDo, EdSharp and FileDir, F12 asks the AI model on your own computer, so nothing leaves it.",
    "**One key, one meaning.** A shared command has the same key in each app: F3 repeats your last search, forward, in all four.",
    "**Speech from your own screen reader.** Each app speaks through JAWS or NVDA directly, in your voice and settings, and through a Windows notification for Narrator and others.",
    "**The same documents.** Each has a ReadMe, a full guide, a list of hotkeys and a history of changes, in HTML and Markdown.",
    "**Updates in one key.** F11 downloads and installs the newest version (Control+F11 in HomerView, since F11 is the browser's).",
]

sLogPath = ""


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


def appFolder(sAppName, sOut, sKit):
    """The app's project folder, with its walks: beside MyPages or the kit, or at the root of any drive."""
    lsTries = [os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(sOut))), sAppName),
               os.path.join(os.path.dirname(sKit), sAppName)]
    if os.name == "nt":
        lsTries += ["%s:\\%s" % (s, sAppName) for s in string.ascii_uppercase if os.path.isdir("%s:\\" % s)]
    for sTry in lsTries:
        if os.path.isfile(os.path.join(sTry, "help", "TutorialFeed.xml")): return sTry
    return ""


def sharedCommands(sKit):
    """How many commands of the suite catalog two or more of the four apps have; 0 when the catalog cannot be read."""
    sCatalog = os.path.join(sKit, "data", "SuiteCatalog.inix")
    if not os.path.isfile(sCatalog): return 0
    setApps = set(sName for sName, _, _, _ in suiteMembers())
    iCount, bCommand = 0, False
    for sLine in io.open(sCatalog, encoding="utf-8-sig"):
        sLine = sLine.strip()
        if sLine.startswith("["):
            bCommand = sLine.startswith("[command ")
            continue
        if bCommand and sLine.lower().startswith("apps="):
            if len(setApps & set(s.strip() for s in sLine.split("=", 1)[1].split(","))) >= 2: iCount += 1
    return iCount


def suiteMembers():
    """lApps in the order and membership data\\Projects.inix gives (suite=yes), the one list of the suite's apps (3 December
    2026), so the page and HomerSuite_setup.exe always name the same apps. An app the list adds that has no sentence
    here gets its summary from the list."""
    dOwn = dict((t[0], t) for t in lApps)
    lOut = []
    for d in suiteSetup.suiteApps():
        lOut.append(dOwn.get(d["name"], (d["name"], d["name"].lower(), "", "%s_setup.exe" % d["name"])))
    return lOut or list(lApps)


dInstaller = {}


def installerUrl():
    """HomerSuite_setup.exe's address, once it is known to be published: from suiteSetup's record, or, where this
    computer has none (3 December 2026: the page is posted from MyPages, which may run where the kit never published),
    from the release itself, asked once a run; "" when neither says it is there."""
    if "url" in dInstaller: return dInstaller["url"]
    sUrl = suiteSetup.readState().get("url", "")
    sHow = "suiteSetup's record"
    if not sUrl:
        sHow = "the release"
        try:
            import urllib.request
            oRequest = urllib.request.Request(suiteSetup.sUrl, method="HEAD", headers={"User-Agent": "HomerDev-suitePage"})
            with urllib.request.urlopen(oRequest, timeout=20) as oResponse:
                if oResponse.status == 200: sUrl = suiteSetup.sUrl
        except Exception as oError:
            logLine("INSTALLER not confirmed at %s: %s" % (suiteSetup.sUrl, oError))
    logLine("INSTALLER %s, from %s" % (sUrl or "not linked", sHow))
    dInstaller["url"] = sUrl
    return sUrl


def installerLine():
    """A sentence linking HomerSuite_setup.exe, only when it is published; "" otherwise."""
    sUrl = installerUrl()
    if not sUrl: return ""
    return ("To install or update all %d at once, download [HomerSuite_setup.exe](%s). It looks at what is on your computer, "
            "offers Install, Update or Reinstall for each app, and runs each app's own newest setup program. Each app also has "
            "its own installer, linked in its section below." % (len(suiteMembers()), sUrl))


def suiteWalks(sOut):
    """The suite's own walks, as scripts\\suiteTutorials put them in the page's tutorials folder: [{title, file, minutes,
    anchor}], in order, from the feed there; [] when there are none yet."""
    import xml.etree.ElementTree
    sFeed = os.path.join(sOut, "tutorials", "TutorialFeed.xml")
    if not os.path.isfile(sFeed): return []
    lOut = []
    for oItem in xml.etree.ElementTree.parse(sFeed).getroot().iter("item"):
        oEnclosure = oItem.find("enclosure")
        sFile = os.path.basename(oEnclosure.get("url", "")) if oEnclosure is not None else ""
        if not sFile or not os.path.isfile(os.path.join(sOut, "tutorials", sFile)): continue
        sDuration = next(((o.text or "").strip() for o in oItem if o.tag.endswith("duration")), "")
        lsParts = [int(x) for x in sDuration.split(":") if x.isdigit()]
        iSeconds = sum(i * 60 ** n for n, i in enumerate(reversed(lsParts)))
        lOut.append({"title": (oItem.findtext("title") or "").strip(), "file": "tutorials/" + sFile,
                     "minutes": max(1, round(iSeconds / 60.0)) if iSeconds else 0})
    for d in lOut[:1]:
        d["htm"] = os.path.isfile(os.path.join(sOut, "tutorials", "Tutorials.htm"))
        d["m3u"] = os.path.isfile(os.path.join(sOut, "tutorials", "Tutorials.m3u"))
    logLine("SUITE WALKS %d in %s" % (len(lOut), sFeed))
    return lOut


def pageText(dWalks, iShared, lSuite=None):
    """The page's Markdown."""
    iWalks = sum(len(l) for l in dWalks.values())
    iMinutes = sum(w["minutes"] for l in dWalks.values() for w in l)
    lsOut = ["---", 'title: "Homer Suite"',
             # A DIRECTORY'S SUBTITLE (3 December 2026): MyPages' build requires every page's subtitle to begin "A Directory of"
             # and its count, so the count of apps comes first and the names after.
             'subtitle: "A Directory of %d Free Productivity Apps for Screen Reader Users: DbDo, EdSharp, FileDir and HomerView"' % len(suiteMembers()),
             'description: "Four free, open source Windows apps for screen reader users that work alike: manage and query data with DbDo, create and edit documents with EdSharp, navigate files and directories with FileDir, and browse and view pages with HomerView, with links to each one\'s spoken tutorials."',
             'author: "Jamal Mazrui"', 'date: "%s"' % datetime.date.today().strftime("%B %Y"),
             'license: "%s"' % libraryPage.sLicense, 'license_url: "%s"' % libraryPage.sLicenseUrl, "lang: en", "---", "",
             "# Homer Suite", "", "## Table of Contents {#table-of-contents}", "",
             "- [Introduction](#introduction)"] + (["- [Install](#install)"] if installerUrl() else []) + (
             ["- [Suite Tutorials](#suite-tutorials)"] if lSuite else []) + ["- [By the Numbers](#by-the-numbers)", "- [What They Share](#what-they-share)"]
    for sName, sAnchor, _, _ in suiteMembers():
        lsOut += ["- [%s](#%s)" % (sName, sAnchor), "    - [Tutorials](#%s-tutorials)" % sAnchor]
    lsOut += ["", "## Introduction {#introduction}", "",
              # THE FOUR LINES (13 December 2026, Jamal's phrases, made parallel): two verbs and one noun each, and the nouns --
              # data, documents, files, pages -- run in the same order as the programs' names.
              "Homer Suite is a set of sophisticated, open source apps designed to optimize productivity by blind users of Windows. Four apps work consistently in the suite, enabling friendly and efficient productivity from the keyboard, across a wide range of tasks that may be executed for purposes of education, employment, or independent living. The rich feature set is a culmination of decades of design and development work, incorporating feedback and suggestions from many years of user experience.",
              "",
              "In brief, by ear or by touch, you can:",
              "",
              "- **Manage and query data** with [DbDo](#dbdo).",
              "- **Create and edit documents** with [EdSharp](#edsharp).",
              "- **Navigate files and directories** with [FileDir](#filedir).",
              "- **Browse and view pages** with [HomerView](#homerview).",
              "",
              "Each app comes with a set of ten five-minute tutorials, spoken walks through it with a screen reader. Each tutorial below links straight to its audio, and each app's transcript holds the text of them all.",
              "",
              "The suite is part of [Homer Apps][p-apps], and everything Homer is listed in [Homer Resources][p-resources]. This page's own text and arrangement are available under [%s](%s)." % (libraryPage.sLicense, libraryPage.sLicenseUrl),
              ""]
    # INSTALL, A HEADING OF ITS OWN (3 December 2026, Jamal: "ensure that there is an installer, HomerSuite_setup.exe
    # available publicly and references from the HomerSuite GH Page"), so the table of contents reaches it in one step.
    if installerUrl(): lsOut += ["## Install {#install}", "", installerLine(), ""]
    # THE SUITE'S OWN WALKS (3 December 2026): ten that take the highlights of the four apps' forty and join them.
    if lSuite:
        lsOut += ["## Suite Tutorials {#suite-tutorials}", "",
                  "%s through the four apps together: the keys they share, the one installer, and a day's work that moves from one app to the next. Start here; each app's own walks below go further." % libraryPage.countNoun(len(lSuite), "spoken walk").capitalize(), ""]
        for w in lSuite:
            lsOut.append("- [%s](%s)%s" % (w["title"], w["file"], (" (%s)" % libraryPage.countNoun(w["minutes"], "minute")) if w["minutes"] else ""))
        lsLinks = [s for s in ("[Transcript of all %d](tutorials/Tutorials.htm)." % len(lSuite) if lSuite[0].get("htm") else "",
                                "[Playlist](tutorials/Tutorials.m3u)." if lSuite[0].get("m3u") else "") if s]
        lsOut += ([""] + [" ".join(lsLinks)] if lsLinks else []) + [""]
    lsOut += ["## By the Numbers {#by-the-numbers}", ""]
    if lSuite: lsOut.append("- %s of the suite's own, and below, each app's." % libraryPage.countNoun(len(lSuite), "spoken tutorial"))
    lsOut.append("- %s, each with %s: %d in all%s." % (libraryPage.countNoun(len(suiteMembers()), "app"),
        " or ".join(sorted(set(libraryPage.countNoun(len(l), "spoken tutorial") for l in dWalks.values()))), iWalks,
        (", running %s" % libraryPage.countNoun(iMinutes, "minute")) if iMinutes else ""))
    if iShared: lsOut.append("- %s that two or more of the four share, each with the same key and wording wherever it appears." % libraryPage.countNoun(iShared, "command"))
    lsOut += ["", "## What They Share {#what-they-share}", "",
              "Throughout Homer Suite, common commands have the same names and hotkeys, including those related to navigating windows, selecting items, searching for text, and updating to the latest release. Global hotkeys can describe the purpose of the current control or window context. What you learn in one app, you already know in the others.", "",
              "Here are a few of the things that work alike, in alphabetical order:", ""]
    lsOut += ["- " + s for s in lsShared]
    for sName, sAnchor, sAbout, sSetup in suiteMembers():
        sBase = "https://github.com/%s/%s" % (sOwner, sName)
        lsOut += ["", "## %s {#%s}" % (sName, sAnchor), "", sAbout, "",
                  "[Project page](%s). [Installer](%s/releases/latest/download/%s)." % (sBase, sBase, sSetup), "",
                  "### Tutorials {#%s-tutorials}" % sAnchor, ""]
        lWalks = dWalks.get(sName, [])
        for w in lWalks:
            lsOut.append("- [%s](%s)%s" % (w["title"], w["mp3"], (" (%s)" % libraryPage.countNoun(w["minutes"], "minute")) if w["minutes"] else ""))
        if lWalks:
            sTranscript = re.sub(r"#.*$", "", lWalks[0]["transcript"])
            lsOut += ["", "[Transcript of all %d](%s)" % (len(lWalks), sTranscript)]
        else:
            lsOut.append("- The tutorials are listed in the app's own help.")
    lsOut += ["", "[p-apps]: https://JamalMazrui.github.io/HomerApps/", "[p-resources]: https://JamalMazrui.github.io/HomerResources/"]
    return "\n".join(lsOut) + "\n"


def main(lsArgs):
    global sLogPath
    sKit = libraryPage.kitFolder()
    sLogs = os.path.join(sKit, "logs")
    try:
        os.makedirs(sLogs, exist_ok=True)
        open(os.path.join(sLogs, ".write-test"), "w").close(); os.remove(os.path.join(sLogs, ".write-test"))
    except OSError:
        sLogs = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "HomerDev", "logs")
        os.makedirs(sLogs, exist_ok=True)
    sLogPath = os.path.join(sLogs, "HomerDev-suitePage-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    libraryPage.sLogPath = sLogPath
    logLine("suitePage %s; Python %s on %s; kit %s; working folder %s; command line %s" % (
        os.path.abspath(__file__), platform.python_version(), platform.platform(), sKit, os.getcwd(), " ".join(sys.argv)))
    dGiven, lsFolders, i = {}, [], 0
    while i < len(lsArgs):
        sArg = lsArgs[i]
        if sArg[:1] in ("-", "/") and sArg.lower().lstrip("-/") == "app" and i + 1 < len(lsArgs) and "=" in lsArgs[i + 1]:
            sName, sFolder = lsArgs[i + 1].split("=", 1); dGiven[sName.strip().lower()] = sFolder.strip(); i += 2; continue
        lsFolders.append(sArg); i += 1
    sOut = os.path.abspath(lsFolders[0]) if lsFolders else libraryPage.defaultFolder(sKit, sPage)
    dWalks, lsMissing = {}, []
    for sName, _, _, _ in suiteMembers():
        sApp = os.path.abspath(dGiven[sName.lower()]) if sName.lower() in dGiven else appFolder(sName, sOut, sKit)
        logLine("app %s at %s" % (sName, sApp or "(not found)"))
        if not sApp:
            lsMissing.append(sName); continue
        dWalks[sName] = libraryPage.walks(sApp, sName)
        logLine("%s: %s, branch %s" % (sName, libraryPage.countNoun(len(dWalks[sName]), "walk"), libraryPage.branchOf(sApp, sName)))
    if lsMissing:
        say("Homer Suite page: %s not found, so the page was left as it is." % " and ".join(lsMissing))
        return 1
    iShared = sharedCommands(sKit)
    logLine("commands two or more of the four share: %d" % iShared)
    lSuite = suiteWalks(sOut)
    sText = pageText(dWalks, iShared, lSuite)
    iWritten = libraryPage.writeIfChanged(os.path.join(sOut, sPage + ".md"), b"\xef\xbb\xbf" + sText.replace("\n", "\r\n").encode("utf-8"))
    say("Homer Suite page: %s, %s and %s of the suite's own in %s; %s." % (libraryPage.countNoun(len(suiteMembers()), "app"),
        libraryPage.countNoun(sum(len(l) for l in dWalks.values()), "walk"), libraryPage.countNoun(len(lSuite), "walk"), sOut, "the page was written" if iWritten else "nothing changed"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as oError:
        import traceback
        logLine("CRASH " + traceback.format_exc())
        print("suitePage stopped: %s. The log is %s." % (oError, sLogPath))
        sys.exit(1)
