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
    this script        the introduction, what they share, and a sentence on each app, kept here as libraryPage keeps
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

# The apps, in alphabetical order: name, anchor, a sentence, and the installer's file name.
lApps = [
    ("DbDo", "dbdo", "Manages SQLite, Access, Excel and other databases from the keyboard, as Windows lists you move through cell by cell, or at a dot prompt for commands and SQL. Template databases start you off, and the [DbDo Library](https://JamalMazrui.github.io/DbDoLibrary/) offers more to download.", "DbDo_setup.exe"),
    ("EdSharp", "edsharp", "An editor for text and program code, in use since 2007, that speaks the result of each command, with snippets, structured text, math and scripting add-ins.", "EdSharp_Setup.exe"),
    ("FileDir", "filedir", "Manages files and folders by typed command rather than by mouse, in use since 2006: marking, copying, renaming, zipping, converting and playing them.", "FileDir_setup.exe"),
    ("HomerView", "homerview", "An NVDA add-on, with JAWS support in progress, that asks Microsoft Edge directly what is on a web page: counts of headings and links, accessibility problems, where a link really goes, and the main article without the clutter.", "HomerView_setup.exe"),
]

# What they share: same-shaped items, in alphabetical order, each with one example only where it helps.
lsShared = [
    "**Commands found by name.** Alt+F10, the Alternate Menu, lists every command with its key, so you can search for a command whose key you forget.",
    "**Dialogs alike.** OK, Cancel and Help sit in the same order; Control+Enter means OK and F1 means Help from any control.",
    "**Help on demand.** Control+F1 turns on the Key Describer: then a key says what it would do instead of doing it.",
    "**Local AI.** In DbDo, EdSharp and FileDir, F12 asks the AI model on your own computer, so nothing leaves it.",
    "**One key, one meaning.** A shared command has the same key in each program: F3 repeats your last search, forward, in all four.",
    "**Speech from your own screen reader.** Each program speaks through JAWS or NVDA directly, in your voice and settings, and through a Windows notification for Narrator and others.",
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


def installerLine():
    """A sentence linking HomerSuite_setup.exe, only when suiteSetup has published it; "" otherwise."""
    dState = suiteSetup.readState()
    if not dState.get("url"): return ""
    return ("To install or update all %d at once, download [HomerSuite_setup.exe](%s). It looks at what is on your computer, "
            "offers Install, Update or Reinstall for each app, and runs each app's own newest setup program."
            % (len(suiteMembers()), dState["url"]))


def pageText(dWalks, iShared):
    """The page's Markdown."""
    iWalks = sum(len(l) for l in dWalks.values())
    iMinutes = sum(w["minutes"] for l in dWalks.values() for w in l)
    lsOut = ["---", 'title: "Homer Suite"',
             # A DIRECTORY'S SUBTITLE (3 December 2026): MyPages' build requires every page's subtitle to begin "A Directory of"
             # and its count, so the count of programs comes first and the names after.
             'subtitle: "A Directory of %d Free Windows Programs That Work Alike: DbDo, EdSharp, FileDir and HomerView"' % len(suiteMembers()),
             'description: "Four free Windows programs for screen reader users -- a database manager, a text editor, a file manager and a web page reader -- that share their keys, speech, dialogs and help, with links to each one\'s spoken tutorials."',
             'author: "Jamal Mazrui"', 'date: "%s"' % datetime.date.today().strftime("%B %Y"),
             'license: "%s"' % libraryPage.sLicense, 'license_url: "%s"' % libraryPage.sLicenseUrl, "lang: en", "---", "",
             "# Homer Suite", "", "## Table of Contents {#table-of-contents}", "",
             "- [Introduction](#introduction)", "- [By the Numbers](#by-the-numbers)", "- [What They Share](#what-they-share)"]
    for sName, sAnchor, _, _ in suiteMembers():
        lsOut += ["- [%s](#%s)" % (sName, sAnchor), "    - [Tutorials](#%s-tutorials)" % sAnchor]
    lsOut += ["", "## Introduction {#introduction}", "",
              "The Homer Suite is four free Windows programs for people who work by keyboard and screen reader: **DbDo** for databases, **EdSharp** for text and code, **FileDir** for files and folders, and **HomerView** for web pages. Each does its own job, but they are built on one kit, so they share keys, speech, dialogs and help. What you learn in one, you already know in the others.",
              "",
              "Each program teaches itself in spoken tutorials, recorded walks through the program with a screen reader. Each tutorial below links straight to its audio, and each program's transcript holds the text of them all.",
              "",
              ] + ([installerLine(), ""] if installerLine() else []) + [
              "The suite is part of [Homer Apps][p-apps], and everything Homer is listed in [Homer Resources][p-resources]. This page's own text and arrangement are available under [%s](%s)." % (libraryPage.sLicense, libraryPage.sLicenseUrl),
              "", "## By the Numbers {#by-the-numbers}", ""]
    lsOut.append("- %s, each with %s: %d in all%s." % (libraryPage.countNoun(len(suiteMembers()), "program"),
        " or ".join(sorted(set(libraryPage.countNoun(len(l), "spoken tutorial") for l in dWalks.values()))), iWalks,
        (", running %s" % libraryPage.countNoun(iMinutes, "minute")) if iMinutes else ""))
    if iShared: lsOut.append("- %s that two or more of the four share, each with the same key and wording wherever it appears." % libraryPage.countNoun(iShared, "command"))
    lsOut += ["", "## What They Share {#what-they-share}", "",
              "A few of the things that work the same in all four, or in all that have the need, in alphabetical order:", ""]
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
            lsOut.append("- The tutorials are listed in the program's own help.")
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
    sText = pageText(dWalks, iShared)
    iWritten = libraryPage.writeIfChanged(os.path.join(sOut, sPage + ".md"), b"\xef\xbb\xbf" + sText.replace("\n", "\r\n").encode("utf-8"))
    say("Homer Suite page: %s and %s in %s; %s." % (libraryPage.countNoun(len(suiteMembers()), "app"),
        libraryPage.countNoun(sum(len(l) for l in dWalks.values()), "walk"), sOut, "the page was written" if iWritten else "nothing changed"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Exception as oError:
        import traceback
        logLine("CRASH " + traceback.format_exc())
        print("suitePage stopped: %s. The log is %s." % (oError, sLogPath))
        sys.exit(1)
