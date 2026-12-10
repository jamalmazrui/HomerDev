"""kdpSubmit.py -- fills in the Kindle Direct Publishing form for a book, from its answers file.

HOW IT WORKS. The script drives a real Microsoft Edge window on this PC with Playwright
(Google Chrome with --chrome), using its own browser profile under %LOCALAPPDATA%\\KdpSubmit.
The first run asks you to sign in to KDP in that ordinary browser window, which works with
JAWS and NVDA; the script notices when the Bookshelf appears, and the sign-in is remembered
for later runs. The script never types a password or a one-time code.

It reads configs\\<Book>_KDP.inix in the project folder (the parent of scripts\\) -- the book named by --book, or the
only such file -- checks that every answer it needs
is there and supported, rebuilds the book's EPUB (with buildBooks in a book publishing project, or a build.py) when its
sources are newer than it, opens the existing draft of the book and confirms the draft's title,
enters only the answers that differ from what KDP already holds, uploads the EPUB and cover
when KDP does not hold these exact files (a receipt in logs\\kdpSubmit-receipt.inix records
what was sent), saves a draft after each tab and confirms the save, and then presses
Publish Your Kindle eBook and waits for KDP's acknowledgement. Nothing is reported as done
unless the page showed it.

USAGE
  kdpSubmit.cmd --ask                  ask before the permanent Details fields, the Content tab, the Pricing tab, and Publish
  kdpSubmit.cmd --no-publish           do everything but stop with the draft saved
  kdpSubmit.cmd --stop-after details   stop after that tab, draft saved; also content or pricing
  kdpSubmit.cmd                       build what changed, then submit every book whose manuscript, cover or answers changed, asking nothing
  kdpSubmit.cmd --list                say which books a bare run would submit, and why, and stop
  kdpSubmit.cmd --book My_Book       that book alone, whose answers are configs\\My_Book_KDP.inix
  kdpSubmit.cmd --title-id ABCDE12345 --start-at content   restart at the Content (or pricing) tab of that draft
  kdpSubmit.cmd --reupload             upload the EPUB and cover again even if the receipt says KDP has them
  kdpSubmit.cmd --create-new           allow a new title to be created when no draft of the book is found
  kdpSubmit.cmd --inspect              open KDP, wait while you move to a page, record its controls
  kdpSubmit.cmd --copy-profile         try copying your own browser's cookies into the automated profile (browser closed first)
  kdpSubmit.cmd --chrome               use Google Chrome instead of Microsoft Edge
Unknown options stop the script before it does anything.

EXIT CODES  0 submitted and the Bookshelf no longer shows Draft; 2 options, answers or files wrong;
3 a page timed out; 4 crash; 5 draft kept (asked for, or items left to check); 6 Publish pressed but outcome unknown.

The console is short. Every step, value, question, warning and page message goes to
logs\\<Project>-kdpSubmit-<date>-<time>.log, appended as it happens.
Values of password, code, card and tax fields are never written to the log.
"""

import datetime, glob, json, os, platform, re, shutil, subprocess, sys, time, traceback
PlaywrightTimeout, sync_playwright = TimeoutError, None  # set by loadPlaywright() once the log is open, so an import failure is logged

iProcessingMinutes, iSaveWaitSeconds, iSettleSeconds, iSignInMinutes = 20, 45, 20, 15
sVersion = "2026-12-09 version 54: a setup page sent back to a Bookshelf that lists the title is a review lock even when no status label can be read, and the page text after the title is read for its status; 2026-12-05 version 53: an upload receipt with no sources fingerprint records the sources as they stand and uploads nothing, as version 48 meant, in the upload step kdpUpdate uses too; version 52: an upload counts as submitted only once Publish is confirmed -- a book whose manuscript was uploaded but not published (KDP stayed on a tab, or Publish gave no answer) is submitted again by the next bare run, and a review lock on such a book means KDP took it after all; KDP's praise (Well done! ... does not have spelling errors) no longer reads as a refusal on Save and Continue. Before: 2026-11-12 version 51: a cleared rejection is a change -- a book whose last build was rejected and whose ready EPUB KDP was never given is submitted, with no argument; a baseline book is named on its own line; version 49: when the Bookshelf has not drawn its status label after Publish, the status is read from KDP's own acknowledgement, which names it (Live, Updates in review is In Review); version 48: a manuscript is new only when its book's sources changed, never because its EPUB was rebuilt; --list shows what a run would submit. Before: 2026-11-02 version 47: a book whose setup page KDP locks during a review is reported as in review, not blocked, and a bare run waits for the review to end, trying again every hour for up to 72 hours, then submits it, so a revised manuscript reaches KDP without another run; the Bookshelf reads In Review or Publishing before Live, since a live book with an update pending shows both; was version 46: a tab is acted on only once its address has stopped changing, so a late second Save and Continue that carries KDP past a tab no longer stops the run, and a title the Bookshelf page in view does not show is looked for on every page before its status is called unknown; 2026-10-26 version 45: every accuracy box marked, the focus kept in the page rather than the address bar, a line every 30 seconds during uploads, and a plain message when the window is touched by hand; version 44: a book that is not ready by its audit is neither listed nor submitted, and kept AI answers no longer stop the Content tab with KeyError 'tools'; version 43: no question before submitting and no pause after each book, so a bare run builds and submits every changed book unattended; version 42: missing metadata is filled in when found -- a book KDP holds with no answers file gets one made from KDP's own record, keeping everything but the manuscript, and kdpUpdate's receipts are adopted where kdpSubmit had none; was 2026-10-15 version 41: a save is confirmed before the next tab is opened directly; the fallback .inix reader reads fences; version 40: with no --book, it builds what changed and submits every book whose manuscript, cover or answers differ from its own receipt; version 39: a book is named with --book whenever more than one is on file; the answers may keep KDP's cover (coverFile = Keep KDP's cover) and its AI-generated content answers (aiContent used = Keep), so a live book's manuscript is replaced without touching what KDP already holds right; was version 38: DRM that cannot be confirmed off blocks Publish; version 37: an upload is judged only by what KDP says after it, praise and recommendations are not problems, and done means KDP names the file just sent; version 36, from the 11:39 run: KDP took 33 seconds to leave the Details tab after the second Save and Continue, the page was still changing when its messages were read, and the third press landed on the Content tab's own Save and Continue, which moved to Pricing and skipped the EPUB upload, then crashed the control dump; now Save and Continue is never pressed again once the page has left its tab, a run whose messages cannot be read waits for the page to settle before deciding, the Content and Pricing steps open their own tab address when the browser is elsewhere, and a control dump interrupted by a navigation is read again; was version 35: before touching KDP, the EPUB is rebuilt with build.py when it is missing or older than the manuscript or its build files (the 6 October edition added Blind Apps passages), so a run always submits the latest text and a failed build stops the run with exit code 2; was version 34, from the 13:42 run of kdpBooks on 5 October, from the 13:42 run of kdpBooks, which finished twelve books and left four at two categories: Add another category does add a chain, but KDP pre-fills the new chain's top menu with the last chain's first step, so the script saw no empty top menu, pressed Add again, found it disabled and gave up; a chain that appears after Add another category is now used for the next path whether or not it is pre-filled, and the save-and-reopen fallback presses Add another category once the picker is open again; the Remove existing categories? dialog was answered with Continue on the four older books and their categories verified; was version 33, from the 10:43 run of kdpBooks, which chose all three categories on nine books but lost them on three older ones and stopped at two on two more: after Save categories, KDP asks Remove existing categories? on a book whose categories predate the picker, and closeNotice pressed that dialog's Close, throwing the choices away, so the dialog is now answered with its continue button and the buttons seen are logged; and when Add another category is disabled after a finished chain (Self-Help > Memory Improvement), the chosen categories are saved and the picker reopened, which gives a fresh chain for the next path; was version 32, from the 09:15 run of kdpBooks, which chose none or one of three categories on seven books: KDP keeps the menus of saved and reset chains on the page, so a path's first step was looked for after the last filled menu and found a sub-menu instead, where a containing name (Art for Arts & Photography) was taken and the real top menu never used; now the top-level menus are found by content, a new path starts in the last empty one (Add another category is pressed again when there is none), a menu is checked to have taken its option, only an exact name is accepted anywhere, and the wait after a pick is for the menu below to show new options or new boxes to appear, up to 10 seconds, with 15 seconds for the placement box; was version 31: no category is ever replaced by General or by an unrelated name; a path KDP does not offer is dropped and reported with the placements KDP offers there, a path whose placement name is already chosen for the book is skipped as a duplicate (Tennis twice, 19:10 run), and General is marked only when no proposed path can be chosen at all, since KDP needs one category to save; the console names each category by its whole path; was version 30, from the 17:38 run of kdpBooks: a picker menu is used whether or not it is visible, since KDP hides its native menus behind styled drop-downs (version 29 required visibility and found no first step on three books); a Content tab that KDP leaves by itself no longer waits 30 seconds for DRM radios; was version 29, from the 16:46 run of kdpBooks: the picker's placement boxes are read as they are (KDP reuses the same box elements with new labels when a menu changes, so marking them as seen hid every placement and three books were published with one category); a step is looked for only in menus after the one the last step used; a chain that ends without a placement is dropped and its menus reused after Reset, since Add another category is disabled until the chain is complete; the Content tab's accuracy confirmation boxes are marked when KDP asks (Confirm your answers are accurate and check the box), and that message now stops Save and Continue instead of being pressed through; a navigation aborted by a hand on the browser no longer crashes the run; DRM is left alone when KDP has already moved past the Content tab; was version 28, from the 15:15 run of kdpBooks: the picker's Reset clears only the newest chain of menus, so the saved chains are removed one by one through their Remove links (they had counted toward the three and hidden Add another category on nine books); the DRM consent box is found by its words (version 27 looked for a literal backslash) after waiting for the Content tab to draw; KDP's Categories update notice is closed before Save as Draft, and a button the ordinary click cannot reach is clicked by script; a path ending above a placement takes General or a placement sharing a word with the path, never an unrelated first one (Gun & Firearm Policy was marked for Communication Policy); was version 27: the category picker uses only its newest menu and waits for the next menu to draw (on 4 October a History step was matched in the top menu and saved History > General instead of Mathematics > History); a step KDP does not offer is replaced by the nearest offered name, then the General placement, then the first placement, so every path ends on a placement and the book keeps three categories, with the paths chosen reported; the DRM No choice also marks KDP's new consent box (Consent is required when not applying Digital Rights Management); page messages read during a navigation no longer crash the run; was version 26: the Bookshelf row's labels are all read, so Live followed by Updates in review stops the run before the setup page, and an aborted navigation to that page is treated as the same lock rather than a crash (the 16:42 run); was version 25: a live book with updates in review is reported as such and left alone until the update is live; was version 24: publishes unless KDP refused a save or a file failed to upload; everything else unconfirmed is listed to check afterwards; was version 23: the royalty radio selector is quoted (the 15:05 run crashed on it one step before Publish); a submission acknowledged by KDP counts as submitted even when the Bookshelf label cannot be read; was version 22: the accessibility radio is chosen by its label, since KDP briefly gives all four the same value after an upload; the release option and a missing Bookshelf status no longer count as problems; a processed upload is recognized by file name; was version 21: the Draft2Digital section no longer leaks into KDP's ISBN and publisher; saved categories are kept without opening the picker; KDP's spelling notice is not treated as a refusal; was version 20: .inix answers, Homer layout"
lProfileSkip = ["Cache", "Code Cache", "GPUCache", "Service Worker", "DawnCache", "GrShaderCache", "ShaderCache", "blob_storage", "File System", "IndexedDB", "Session Storage", "Storage", "Extensions", "Extension State", "Extension Rules", "optimization_guide_hint_cache_store", "Platform Notifications"]
lListKeys = ["afterPublishing", "categories", "contributors", "keywords", "priceReasoning", "recommended"]  # .inix keys whose value is a list: one item per line, or comma-separated on one line
lNestedSections = ["accessibility", "aiContent", "draft2digital", "notes"]  # .inix sections kept as dictionaries under their own name; every other section is flattened into the answers. draft2digital holds another store's answers (its isbn and publisher once overrode KDP's and KDP refused the save)
sBookshelfUrl, sTitleSetup = "https://kdp.amazon.com/en_US/bookshelf", "https://kdp.amazon.com/en_US/title-setup/kindle/"
# NO BOOK OF ITS OWN (8 October 2026, when these tools moved into the HomerDev kit): the answers file, its older format
# predecessor, the log's name and the draft's title ID come from the project and the book, never from the script.
sKnownTitleId = ""
# dCategoryFixes corrects paths from older answers to the names KDP's picker used on 2 October 2026 (the answers file itself now carries the new names).
dCategoryFixes = {"Kindle eBooks > Computers & Technology > Computer Science > Artificial Intelligence": "Kindle eBooks > Computers & Technology > Computer Science > Artificial Intelligence > Generative AI", "Kindle eBooks > Computers & Technology > Web Development & Design > User Experience & Usability": "Kindle eBooks > Computers & Technology > Web Development > User Experience & Usability"}

bYes = "--ask" not in sys.argv  # questions are asked only with --ask; the answers file's answers stand otherwise
dAnswers = {}
lLog = []
lUnresolved = []
sStatusText = ""  # the Bookshelf's words around the status, for precise messages
sBookStatus = ""  # Bookshelf status read before the run: Draft, In Review, Publishing, Live, Blocked or not shown
sFolder = os.path.dirname(os.path.abspath(__file__))
sProject = os.path.dirname(sFolder) if os.path.basename(sFolder).lower() in ("scripts", "tools") else sFolder  # Homer layout: the script lives in scripts\, the project is its parent
# THE PROJECT A CALLER NAMES (6 November 2026): the kit's copy of this script, run from C:\\HomerDev\\scripts, took the
# kit as its project. A caller working for another project -- kdpFix for C:\\MyBooks -- sets HOMER_PROJECT to that
# project's folder, and the scripts it starts inherit it; run any other way, the project is the parent of scripts\\.
if os.path.isdir(os.environ.get("HOMER_PROJECT", "")): sProject = os.path.abspath(os.environ["HOMER_PROJECT"])
sLogPath = ""


# A BROWSER MESSAGE ONCE, NOT A THOUSAND TIMES (kit 1.64.6): KDP's own pages log the
# same 404 again and again -- 1,187 of one 13,858-line log on 8 October 2026. Each
# distinct message is written its first three times, then counted at 10, 100 and
# 1,000, so nothing is hidden and the log stays readable.
dBrowserSeen = {}


def logBrowserEntry(d):
    dEntry = d.get("entry", {})
    if dEntry.get("level") not in ("error", "warning"): return
    sText = "BROWSER log " + dEntry.get("level", "") + ": " + str(dEntry.get("text", ""))[:160]
    iSeen = dBrowserSeen.get(sText, 0) + 1
    dBrowserSeen[sText] = iSeen
    if iSeen <= 3: log(sText)
    elif iSeen in (10, 100, 1000): log("%s -- seen %d times so far" % (sText, iSeen))


def kitInix():
    """The HomerDev kit's inix module, which reads and writes every form of the format (help\\Inix.md in the kit), or None when
    the kit is not on this PC. Book projects share data files written by the kit's writer, with values between backtick fences
    that this script's own reader, kept below as the fallback, would misread (7 October 2026, from MyBooks)."""
    global oKitInix
    if oKitInix is not None: return oKitInix or None
    oKitInix = False
    # THE KIT THIS SCRIPT IS IN COMES FIRST (14 October 2026, from a second audit by another AI): with no HomerDev variable
    # and the kit not at C:\HomerDev -- a fresh checkout, the audit's own test -- the fallback reader was used, and it misread
    # a fenced list. This script lives in the kit's scripts folder, so the kit's reader is the one beside it.
    sOwnKit = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for sDir in [sOwnKit, os.environ.get("HomerDev", ""), os.environ.get("HOMERDEV", ""), r"C:\HomerDev"]:
        sPython = os.path.join(sDir, "exec", "Python") if sDir else ""
        if sPython and os.path.isfile(os.path.join(sPython, "inix.py")):
            if sPython not in sys.path: sys.path.insert(0, sPython)
            try:
                import inix as oModule
                oKitInix = oModule
            except Exception as oError:
                log("The kit's inix.py at " + sPython + " could not be loaded: " + str(oError)[:120] + "; using this script's own reader")
            break
    return oKitInix or None


oKitInix = None

# A BOOK'S SOURCES, BY CONTENT (9 October 2026). The fingerprint of everything a book is made from: every file in its
# folder -- the manuscript, cover, bibliography, citation style, stylesheet and pictures -- by relative path and content.
# Text files count by their text, so a change of line endings or byte order mark alone is no change. Files the build
# writes into the folder itself are left out, so a rebuild changes nothing. No file name or time is trusted.
# buildBooks records it in each book's audit and kdpUpdate in each submission, so a book that has not changed is not
# sent to KDP again.
lsSourceText = [".md", ".markdown", ".txt", ".bib", ".csl", ".css", ".yaml", ".yml", ".inix", ".json", ".lua", ".htm", ".html", ".svg"]
lsNotSources = ["found.inix", "thumbs.db", "desktop.ini"]


def bookSourcesSha(sFolder):
    """SHA-256 of a book's sources in sFolder; "" when the folder is missing."""
    import hashlib
    if not sFolder or not os.path.isdir(sFolder): return ""
    oHash = hashlib.sha256(b"book sources 1\n")
    lsFiles = []
    for sDir, lsDirs, lsNames in os.walk(sFolder):
        lsDirs[:] = [s for s in lsDirs if s.lower() not in ("logs", "temp", "__pycache__") and not s.startswith(".")]
        for sName in lsNames:
            if sName.lower() in lsNotSources or sName.startswith((".", "~$")) or sName.endswith(".writing"): continue
            lsFiles.append(os.path.join(sDir, sName))
    for sFile in sorted(lsFiles, key=lambda s: os.path.relpath(s, sFolder).replace("\\", "/").lower()):
        oHash.update(os.path.relpath(sFile, sFolder).replace("\\", "/").lower().encode("utf-8") + b"\n")
        with open(sFile, "rb") as f: bData = f.read()
        if os.path.splitext(sFile)[1].lower() in lsSourceText:
            bData = bData[3:] if bData.startswith(b"\xef\xbb\xbf") else bData
            bData = bData.replace(b"\r\n", b"\n")
        oHash.update(hashlib.sha256(bData).digest())
    return oHash.hexdigest()


# THE SOURCES BEHIND A MANUSCRIPT (3 November 2026). A bare run uploaded 17 manuscripts when one or two had changed: it
# compared the EPUB's own bytes with the receipt, and a rebuilt EPUB differs in its stamps even when not a word of the book
# did -- ten of the seventeen were the same size as their last upload, give or take eight bytes. A manuscript is now new
# only when the book's sources are: the files in books\<Book>, by content (bookSourcesSha above, which buildBooks and
# kdpUpdate already use). A rebuild, or a change in how books are built, uploads nothing.
def sourcesShaFor(sManuscript):
    """The sources fingerprint of the book an EPUB is built from: books\\<stem of results\\<stem>.epub>."""
    sStem = os.path.splitext(os.path.basename(str(sManuscript or "")))[0]
    return bookSourcesSha(os.path.join(sProject, "books", sStem)) if sStem else ""


def readInix(sPath):
    oKit = kitInix()
    if oKit: return oKit.readInix(sPath)
    return readInixOwn(sPath)


def readInixOwn(sPath):
    """Reads an .inix file into {section: {key: value}}. Rules of the dialect this script reads and writes (see help\\Inix.md):
    [section] lines start a section; key = value is one value; a key line with nothing after the equals sign starts a block value
    that runs, kept exactly as written, until the next key line, section line or end of file (blank lines inside it are kept,
    blank lines at its end are dropped); lines starting with ; or # outside a block are comments; a line of a block that would
    read as a key line is written with one leading space, which the reader removes.
    FENCES TOO (15 October 2026, from an audit of MyBooks): a key whose value is a lone backtick, or three double quotes,
    starts a fenced value that runs, verbatim, to the line holding only that fence -- the Homer INIX forms for a value
    containing "=" or a backtick. Receipts are written fenced, and without this the fallback read a fenced keyword list as
    a list holding one backtick. kdpReport's fallback reads the same three forms; testKdpUpdate holds both to it."""
    dSections, sSection, sKey, lBlock, bBlock, sFence = {}, "", "", [], False, ""
    oKeyLine = re.compile(r"^([A-Za-z_][\w.\-]*)\s*=(.*)$")
    def closeBlock():
        if sKey and bBlock:
            while lBlock and not lBlock[-1].strip(): lBlock.pop()
            dSections[sSection][sKey] = "\n".join(lBlock)
    with open(sPath, encoding="utf-8-sig") as f:
        for sLine in f.read().replace("\r\n", "\n").split("\n"):
            if sFence:
                if sLine.strip() == sFence:
                    dSections[sSection][sKey] = "\n".join(lBlock)
                    sKey, lBlock, sFence = "", [], ""
                else:
                    lBlock.append(sLine)
                continue
            if bBlock and sLine.startswith(" ") and oKeyLine.match(sLine[1:]):
                lBlock.append(sLine[1:])  # an escaped line of a block value
                continue
            sTrim = sLine.strip()
            if sTrim.startswith("[") and sTrim.endswith("]"):
                closeBlock()
                sSection, sKey, bBlock = sTrim[1:-1].strip(), "", False
                dSections.setdefault(sSection, {})
                continue
            oMatch = oKeyLine.match(sLine)
            if oMatch:
                closeBlock()
                dSections.setdefault(sSection, {})
                sKey, sValue = oMatch.group(1), oMatch.group(2)
                if sValue.strip() in ("`", '"""'):
                    sFence, bBlock, lBlock = sValue.strip(), False, []
                elif sValue.strip() == "":
                    bBlock, lBlock = True, []
                else:
                    bBlock = False
                    dSections[sSection][sKey] = sValue.strip()
                continue
            if bBlock:
                lBlock.append(sLine)
            elif sTrim.startswith((";", "#")) or not sTrim:
                continue
            else:
                log("Ignored line outside any key in " + os.path.basename(sPath) + ": " + sLine[:80])
    closeBlock()
    if sFence:
        dSections[sSection][sKey] = "\n".join(lBlock)
        log("Fence " + sFence + " for " + sKey + " never closed in " + os.path.basename(sPath) + "; kept what followed it")
    return dSections


def writeInix(sPath, dSections):
    oKit = kitInix()
    if oKit:
        dPlain = {sSection: {sKey: ("\n".join(v) if isinstance(v, list) else str(v)) for sKey, v in dValues.items()} for sSection, dValues in dSections.items()}
        return oKit.writeInix(sPath, dPlain)
    return writeInixOwn(sPath, dSections)


def writeInixOwn(sPath, dSections):
    """Writes {section: {key: value}} as .inix: one line when the value has no newline, a block otherwise. Lists are joined one item per line."""
    lOut = []
    oKeyLine = re.compile(r"^[A-Za-z_][\w.\-]*\s*=")
    for sSection, dKeys in dSections.items():
        lOut.append("[" + sSection + "]")
        for sKey, vValue in dKeys.items():
            if isinstance(vValue, (list, tuple)): vValue = "\n".join(str(v) for v in vValue)
            sValue = "" if vValue is None else str(vValue)
            if "\n" in sValue or (len(sValue) > 0 and oKeyLine.match(sValue)):
                lOut.append(sKey + " =")
                lOut.extend((" " + l if oKeyLine.match(l) else l) for l in sValue.split("\n"))
            else:
                lOut.append(sKey + " = " + sValue)
        lOut.append("")
    with open(sPath, "w", encoding="utf-8-sig", newline="\r\n") as f: f.write("\n".join(lOut))
    return True


def inixList(sValue):
    """A list from an .inix value: one item per line when it holds newlines, else comma-separated; an empty value is an empty list."""
    if not sValue or not sValue.strip(): return []
    if "\n" in sValue: return [l.strip() for l in sValue.split("\n") if l.strip()]
    return [v.strip() for v in sValue.split(",") if v.strip()]


def answersFromInix(dSections):
    """Flattens the KDP answers file into the dictionary the rest of the script uses: every section's keys at the top level,
    except the nested sections (aiContent, accessibility, notes), with list keys parsed into lists."""
    dOut = {}
    for sSection, dKeys in dSections.items():
        if sSection in lNestedSections:
            dOut[sSection] = dict(dKeys)
            continue
        for sKey, sValue in dKeys.items():
            dOut[sKey] = inixList(sValue) if sKey in lListKeys else sValue
    if "priceUsd" in dOut:
        try: dOut["priceUsd"] = float(dOut["priceUsd"])
        except ValueError: pass
    return dOut


def descriptionHtml(sText):
    """Turns the plain description (paragraphs separated by blank lines, list items starting with '- ', **bold** phrases)
    into the HTML KDP accepts: p, ul, li and b, with &, < and > escaped. No div tags, which KDP rejects."""
    fEscape = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    fBold = lambda t: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", fEscape(t))
    lHtml = []
    for sPara in re.split(r"\n\s*\n", sText.strip()):
        lLines = [l.rstrip() for l in sPara.split("\n") if l.strip()]
        if lLines and all(l.lstrip().startswith("- ") for l in lLines):
            lHtml.append("<ul>" + "".join("<li>" + fBold(l.lstrip()[2:].strip()) + "</li>" for l in lLines) + "</ul>")
        else:
            lHtml.append("<p>" + fBold(" ".join(l.strip() for l in lLines)) + "</p>")
    return "".join(lHtml)


def answersName():
    """The book's answers file name: <book>_KDP.inix for the book named by --book, or the only *_KDP.inix in configs."""
    sBook = argValue("--book") if "--book" in sys.argv else ""
    if sBook: return sBook + "_KDP.inix"
    lFound = sorted(glob.glob(os.path.join(sProject, "configs", "*_KDP.inix")))
    return os.path.basename(lFound[0]) if len(lFound) == 1 else "Book_KDP.inix"


def currentBook():
    """The book this run submits: the <Book> of its answers file."""
    return answersName()[:-len("_KDP.inix")]


def receiptEntry(dReceipt, sBook, sKind, sFile):
    """A book's receipt entry for one asset (manuscript, cover or answers). EACH BOOK HAS ITS OWN (13 October 2026): the
    receipt held one "manuscript" and one "cover", so with several books each upload overwrote another book's record.
    Entries are now <Book>.<kind>; an older shared entry still counts for the book whose file it names."""
    dEntry = dReceipt.get(sBook + "." + sKind, {})
    if not dEntry:
        dOld = dReceipt.get(sKind, {})
        if dOld and sFile and dOld.get("file", "").lower() == os.path.basename(sFile).lower(): dEntry = dOld
    return dEntry


def booksOnFile():
    """Every book with an answers file: the <Book> of each configs\\<Book>_KDP.inix."""
    return sorted(os.path.basename(s)[:-len("_KDP.inix")] for s in glob.glob(os.path.join(sProject, "configs", "*_KDP.inix")))


def logStem():
    """The log's name: the project folder's, then -kdpSubmit."""
    return os.path.basename(sProject) + "-kdpSubmit"


def loadAnswers():
    """Reads configs\\<Book>_KDP.inix (preferred), or an answers file in the older format beside the script or the project, into dAnswers. Returns the path used or ''."""
    global dAnswers
    for sPath in [os.path.join(sProject, "configs", answersName()), os.path.join(sProject, answersName()), os.path.join(sFolder, answersName())]:
        if os.path.exists(sPath):
            dAnswers = answersFromInix(readInix(sPath))
            return sPath
    for sPath in [os.path.join(sProject, "configs", answersName()[:-5] + ".json"), os.path.join(sProject, answersName()[:-5] + ".json"), os.path.join(sFolder, answersName()[:-5] + ".json")]:
        if os.path.exists(sPath):
            with open(sPath, encoding="utf-8-sig") as f: dAnswers = json.load(f)
            return sPath
    return ""


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(sText):
    """Appends one line to the log at once (append and flush), so a crash never loses earlier lines."""
    sLine = now() + " " + re.sub(r"(ap/signin|/ap/)[^\s]*", r"\1...", sText)
    lLog.append(sLine)
    if sLogPath:
        bNew = not os.path.exists(sLogPath)
        with open(sLogPath, "a", encoding="utf-8" if not bNew else "utf-8-sig", newline="\r\n") as f:
            f.write(sLine + "\n")
            f.flush()
    return True


def saveLog():
    return True


def askLine(sPrompt):
    """A question on the console, and the answer typed to it. THE QUESTION IS SPOKEN, NOT WRITTEN TO ERRORS (13 October
    2026): input() writes its prompt to the error stream when run in a console, and kdpSubmit.cmd sends that stream to
    logs\\...-kdpSubmit-errors.txt, so every question went into that file and the console was silent; a run waited 22
    minutes for an answer to a question nobody heard. The question now goes out through say, to the console and the
    log, and input() reads the answer with no prompt of its own."""
    say(sPrompt.rstrip())
    try: sys.stdout.flush()
    except Exception: pass
    return input()

def say(sText):
    print(sText)
    log("CONSOLE: " + sText)
    return True


def ask(sQuestion):
    """Yes/no question on the console. Without --ask every question is answered yes from the answers file and logged as AUTO-YES."""
    if bYes:
        log("AUTO-YES: " + sQuestion)
        return True
    sAnswer = askLine(sQuestion + " Type yes or no, then Enter: ").strip().lower()
    log("ASKED: " + sQuestion + " ANSWER: " + sAnswer)
    return sAnswer in ("y", "yes")


def pause(sMessage):
    print(sMessage)
    log("PAUSE: " + sMessage)
    askLine("Press Enter here when you are done: ")
    log("Resumed after pause.")
    return True


def argValue(sFlag):
    if sFlag not in sys.argv: return ""
    iIndex = sys.argv.index(sFlag)
    return sys.argv[iIndex + 1] if iIndex + 1 < len(sys.argv) else ""


def unresolved(sWhat, sWhy):
    lUnresolved.append(sWhat + ": " + sWhy)
    log("UNRESOLVED " + sWhat + " -- " + sWhy)
    return False


sDeepAll = """(sSelector) => { const lOut = []; const walk = (root) => { for (const e of root.querySelectorAll("*")) { if (e.matches(sSelector)) lOut.push(e); if (e.shadowRoot) walk(e.shadowRoot); } }; walk(document); return lOut; }"""
sDeepText = """() => { const l = []; const walk = (n) => { for (const c of n.childNodes) { if (c.nodeType === 3) l.push(c.textContent); else if (c.nodeType === 1 && !/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE)$/.test(c.tagName)) { if (c.shadowRoot) walk(c.shadowRoot); walk(c); } } }; if (document.body) walk(document.body); return l.join(" ").replace(/\\s+/g, " ").trim(); }"""
sDeepHtml = """() => { const ser = (n) => { let s = ""; for (const c of n.childNodes) { if (c.nodeType === 3) s += c.textContent; else if (c.nodeType === 1) { const sTag = c.tagName.toLowerCase(); let sAttr = ""; for (const a of c.attributes) sAttr += " " + a.name + "='" + String(a.value).replace(/'/g, "&#39;") + "'"; s += "<" + sTag + sAttr + ">"; if (c.shadowRoot) s += "<template shadowrootmode='open'>" + ser(c.shadowRoot) + "</template>"; s += ser(c) + "</" + sTag + ">"; } } return s; }; return "<!DOCTYPE html>" + ser(document.documentElement.parentNode); }"""


def deepText(page):
    """The page's text including the text inside shadow roots, which innerText and page.content() leave out; Author Central draws its
    book cards and buttons inside such roots, which is why the 11:56 run saw '1 EDITIONS' and 'ADDED' but no titles and no buttons."""
    try:
        return page.evaluate(sDeepText) or ""
    except Exception as oError:
        log("deepText raised " + str(oError)[:100])
        return ""


def deepHtml(page):
    """The page's HTML with every shadow root written out as a template element, for saving."""
    try:
        return page.evaluate(sDeepHtml) or page.content()
    except Exception as oError:
        log("deepHtml raised " + str(oError)[:100])
        return page.content()


def dumpControls(page, sLabel, bRetry=True):
    """Writes every visible form control on the page to the log, so a mismatch can be fixed. A page that changes while it is read is read once more after it settles."""
    try:
        lRows = controlRows(page)
    except Exception as oError:
        if not bRetry or "destroyed" not in str(oError): raise
        log("dumpControls: the page changed while it was read (" + str(oError).splitlines()[0][:120] + "); waiting and reading again")
        try:
            page.wait_for_load_state("domcontentloaded", timeout=20000)
        except Exception: pass
        time.sleep(3)
        return dumpControls(page, sLabel, False)
    log("CONTROLS ON PAGE (" + sLabel + "): " + str(len(lRows)) + " -- tag | type | id | name | label | value | checked")
    for sRow in lRows: log("  " + sRow)
    return True


def controlRows(page):
    """The visible form controls of the page as log rows."""
    return page.evaluate("""() => {
        const lOut = [];
        const lAll = []; const walk = (root) => { for (const e of root.querySelectorAll("*")) { if (e.matches("input, select, textarea, button, a[href], [role=radio], [role=checkbox], [role=combobox], [role=button], [role=link], [contenteditable=true], h5")) lAll.push(e); if (e.shadowRoot) walk(e.shadowRoot); } }; walk(document);  // shadow roots included
        for (const o of lAll) {
            const r = o.getBoundingClientRect();
            if (r.width === 0 && r.height === 0) continue;
            let sLabel = "";
            if (o.labels && o.labels.length) sLabel = o.labels[0].innerText;
            const sBy = o.getAttribute("aria-labelledby");
            if (!sLabel && sBy) { const e = document.getElementById(sBy.split(" ")[0]); if (e) sLabel = e.innerText; }
            if (!sLabel && o.closest("label")) sLabel = o.closest("label").innerText;
            const sIdName = ((o.id || "") + " " + (o.name || "") + " " + (o.autocomplete || "") + " " + (sLabel || "")).toLowerCase();
            const bSecret = o.type === "password" || /passw|otp|one-time|verification code|mfa|card|cvv|ssn|tax|routing|account number|iban|secret|token/.test(sIdName);
            const sValue = o.value === undefined ? "" : (bSecret ? "[redacted]" : String(o.value).slice(0, 60));
            lOut.push([o.tagName.toLowerCase(), o.type || o.getAttribute("role") || "", o.id || "", o.name || "", (sLabel || o.getAttribute("aria-label") || o.innerText || o.placeholder || "").trim().replace(/\\s+/g, " ").slice(0, 90), sValue, o.checked === undefined ? "" : String(o.checked)].join(" | "));
        }
        return lOut;
    }""")


def pageMessages(page):
    """Collects alert, error and status texts shown on the page. A page that is changing under the script (its execution context destroyed
    by a navigation, as at the ICT Standards book on 4 October 2026) gives an empty list instead of a crash."""
    try:
        lTexts = page.evaluate("""() => {
        const lOut = [];
        for (const o of document.querySelectorAll("[role=alert], .a-alert-content, [class*=error-message], [class*=errorMessage], [class*=warning], [class*=success], [class*=status], [data-status]")) {
            const r = o.getBoundingClientRect();
            if (r.width === 0 && r.height === 0) continue;
            const s = (o.innerText || "").trim();
            if (s && s.length < 600 && !lOut.includes(s)) lOut.push(s);
        }
        return lOut;
    }""")
    except Exception as oError:
        log("pageMessages could not read the page (it was changing): " + str(oError).splitlines()[0][:120])
        return []
    return [s for s in lTexts if s]


lPageMessages = []  # every message logMessages has seen, so a caller can read what KDP said (kdpUpdate's manuscript check)


def logMessages(page, sWhen):
    lTexts = pageMessages(page)
    lPageMessages.extend(lTexts)
    log("PAGE MESSAGES " + sWhen + ": " + (str(len(lTexts)) if lTexts else "none"))
    for sText in lTexts: log("  MESSAGE: " + sText.replace("\n", " / "))
    if any(re.search(r"possible spelling error", t, re.I) for t in lTexts): captureSpelling(page)
    return lTexts


bSpellingCaptured = False


def captureSpelling(page):
    """THE WORDS, NOT ONLY THE COUNT (13 October 2026, from an audit). KDP said "We found 16 possible spelling errors" for
    Blind Vibe Coding and the log kept only that sentence, so nobody could tell which words. Once per run, KDP's spelling
    review is opened, every flagged word or passage is logged as KDP SPELLING, and it is closed again. Nothing here can
    stop a submission: a failure is logged and the run goes on."""
    global bSpellingCaptured
    if bSpellingCaptured: return False
    bSpellingCaptured = True
    try:
        oOpen = None
        for sRole in ("button", "link"):
            oFound = page.get_by_role(sRole, name=re.compile(r"spelling", re.I))
            if oFound.count() and oFound.first.is_visible(): oOpen = oFound.first; break
        if oOpen is None:
            log("KDP SPELLING: KDP reported possible spelling errors, but no control to review them was found; review them in Kindle Previewer or KDP's content tab")
            return False
        log("KDP SPELLING: opening KDP's review, by '" + (oOpen.inner_text() or "").strip()[:60] + "'")
        oOpen.click()
        time.sleep(3)
        oDialog = page.get_by_role("dialog")
        sText = oDialog.first.inner_text() if oDialog.count() else ""
        lLines = [s.strip() for s in sText.split("\n") if s.strip()]
        for sLine in lLines[:200]: log("KDP SPELLING: " + sLine)
        say("KDP flagged possible spelling errors; " + ("the " + str(len(lLines)) + " lines of its review are in the log, marked KDP SPELLING." if lLines else "its review could not be read; check KDP's content tab."))
        page.keyboard.press("Escape")
        time.sleep(1)
        return bool(lLines)
    except Exception as oError:
        log("KDP SPELLING: the review could not be read: " + str(oError)[:200])
        try: page.keyboard.press("Escape")
        except Exception: pass
        return False


def firstVisible(page, lSelectors):
    for sSelector in lSelectors:
        try:
            oAll = page.locator(sSelector)
            for iIndex in range(oAll.count()):  # a published book can show a hidden disabled copy of a field beside the live one
                oLocator = oAll.nth(iIndex)
                if oLocator.is_visible(): return oLocator
        except Exception as oError:
            log("selector " + sSelector + " raised " + str(oError)[:120])
    return None


def fillText(page, sWhat, lSelectors, sValue):
    oField = firstVisible(page, lSelectors)
    if oField is None: return unresolved(sWhat, "no visible field matched " + " or ".join(lSelectors))
    sBefore = oField.input_value()
    if sBefore.strip() == sValue.strip():
        log("KEPT " + sWhat + " = " + sValue + " (already saved)")
        return True
    if not oField.is_enabled() or oField.get_attribute("readonly") is not None:
        return unresolved(sWhat, "KDP has locked this field (the book is published), and it holds '" + sBefore[:80] + "' rather than '" + sValue + "'")
    oField.click()
    oField.fill(sValue)
    oField.press("Tab")
    sNow = oField.input_value()
    log("FILLED " + sWhat + " = " + sValue + ("" if sBefore == "" else " (was: " + sBefore + ")"))
    if sNow.strip() != sValue.strip(): return unresolved(sWhat, "field holds '" + sNow[:80] + "' after filling")
    return True


def setNativeSelect(page, sWhat, sSelector, sValue):
    """Sets a hidden native select behind an Amazon dropdown by value or option text, then fires change."""
    bDone = page.evaluate("""([sSelector, sValue]) => {
        const l = Array.from(document.querySelectorAll(sSelector));
        const o = l.find(x => !x.disabled) || l[0];  // a published book shows a disabled copy of some selects beside the live one
        if (!o) return false;
        for (const opt of o.options) {
            if (opt.value.toLowerCase() === sValue.toLowerCase() || opt.text.trim().toLowerCase() === sValue.toLowerCase()) {
                if (o.value === opt.value) return "kept";
                o.value = opt.value;
                o.dispatchEvent(new Event("change", {bubbles: true}));
                return true;
            }
        }
        return false;
    }""", [sSelector, sValue])
    log(("KEPT " if bDone == "kept" else "SELECTED " if bDone else "COULD NOT SELECT ") + sWhat + " = " + sValue + " via " + sSelector + (" (already saved)" if bDone == "kept" else ""))
    if not bDone: unresolved(sWhat, "no option " + sValue + " in " + sSelector)
    return bDone


def clickRadio(page, sWhat, lSelectors):
    """Clicks the label around a radio or checkbox input, which Amazon styles over the real input."""
    for sSelector in lSelectors:
        oInput = page.locator(sSelector).first
        if not oInput.count(): continue
        if oInput.is_checked():
            log(sWhat + " already set (" + sSelector + ")")
            return True
        oLabel = oInput.locator("xpath=ancestor::label[1]")
        (oLabel.first if oLabel.count() else oInput).click(force=True)
        time.sleep(0.5)
        if oInput.is_checked():
            log("CHOSE " + sWhat + " (" + sSelector + ")")
            return True
    return unresolved(sWhat, "no radio matched " + " or ".join(lSelectors))


sDrmBoxesScript = """() => {
  const lOut = [];
  const lBoxes = Array.from(document.querySelectorAll("input[type=checkbox], [role=checkbox]"));
  lBoxes.forEach((o, i) => {
    const r = o.getBoundingClientRect();
    const sOwn = ((o.getAttribute("aria-label") || "") + " " + (o.labels && o.labels[0] ? o.labels[0].innerText : "") + " " + (o.closest("label") ? o.closest("label").innerText : "") + " " + (o.parentElement ? o.parentElement.innerText || "" : "")).replace(/\\s+/g, " ").trim().slice(0, 200);
    let p = o, bInDrm = false, iUp = 0;
    while (p && iUp < 8) { if (p.querySelector && p.querySelector("input[name='data[is_drm]-radio']")) { bInDrm = p !== document.body && p !== document.documentElement; break; } p = p.parentElement; iUp++; }
    const bChecked = o.checked === undefined ? (o.getAttribute("aria-checked") === "true") : o.checked;
    lOut.push({index: i, text: sOwn, visible: r.width > 0 && r.height > 0, inDrm: bInDrm, checked: bChecked});
  });
  return lOut;
}"""


def setDrm(page, bNoDrm):
    """Sets the Content tab's DRM radio and, for No, marks the consent box KDP added in 2026: on 4 October 2026 Save and Continue answered
    'Consent is required when not applying Digital Rights Management' on two books. The box is found by its words or by sitting in the
    DRM section; when none is found, every check box on the page is logged so the next version can name it."""
    if "/content" not in page.url:
        log("Not on the Content tab (URL " + page.url + "), so DRM is left as KDP holds it; KDP itself moved past the tab")
        return True
    for iTick in range(30):  # the Content tab draws its controls a few seconds after the address changes; on 4 October 2026 the radio was looked for too soon
        if page.locator("input[name='data[is_drm]-radio']").count(): break
        if "/content" not in page.url:
            log("KDP moved on from the Content tab by itself (URL " + page.url + "), so DRM is left as KDP holds it")
            return True
        time.sleep(1)
    else:
        log("The DRM radios did not appear within 30 seconds")
    clickRadio(page, "DRM", ["input[name='data[is_drm]-radio'][value=" + ("false" if bNoDrm else "true") + "]"])
    if not bNoDrm: return True
    time.sleep(2)
    try:
        lBoxes = page.evaluate(sDrmBoxesScript)
    except Exception as oError:
        log("The check boxes could not be read: " + str(oError).splitlines()[0][:120])
        return True
    log("Check boxes on the Content tab: " + "; ".join(("[DRM section] " if d["inDrm"] else "") + (d["text"][:80] or "(no text)") + (" checked" if d["checked"] else "") for d in lBoxes if d["visible"]))
    lFits = [d for d in lBoxes if d["visible"] and (d["inDrm"] or re.search(r"digital rights|\bDRM\b|consent", d["text"], re.I)) and not re.search(r"answers are accurate", d["text"], re.I)]
    if not lFits:
        log("No DRM consent box found on the page; if KDP asks for consent, the control list above is the clue")
        return True
    for d in lFits:
        if d["checked"]:
            log("DRM consent already marked: " + d["text"][:100])
            continue
        oBox = page.locator("input[type=checkbox], [role=checkbox]").nth(d["index"])
        oLabel = oBox.locator("xpath=ancestor::label[1]")
        say("Marking the DRM consent box.")
        (oLabel.first if oLabel.count() else oBox).click(force=True)
        time.sleep(1)
        bNow = oBox.evaluate("o => o.checked === undefined ? o.getAttribute('aria-checked') === 'true' : o.checked")
        log("MARKED DRM consent: " + d["text"][:100] + (" (checked)" if bNow else " (NOT checked)"))
        if not bNow: oBox.check(force=True)
    return True


def keepFocusInPage(page):
    """THE FOCUS IN THE PAGE, NOT THE ADDRESS BAR (26 October 2026). Edge opened by the script leaves the keyboard focus in
    its address bar, so during a long wait the author heard only the address, and pressing F5 there reloaded KDP under the
    script. The tab is brought to the front and the page itself takes the focus."""
    try:
        page.bring_to_front()
        page.evaluate("""() => {
            const o = document.querySelector("main h1, h1, main") || document.body;
            if (!o.hasAttribute("tabindex")) o.setAttribute("tabindex", "-1");
            o.focus();
        }""")
    except Exception as oError:
        log("keepFocusInPage: " + str(oError).splitlines()[0][:120])


def confirmAnswers(page):
    """Marks every unmarked 'By clicking this, I confirm that my answers are accurate' box on the Content tab. KDP shows one under the
    AI-content questions and one under the accessibility questions, and asks for them again after a new upload or a changed answer;
    on 4 October 2026 Save and Continue was refused three times with 'Confirm your answers are accurate and check the box.'"""
    try:
        lIndexes = page.evaluate("""() => {
            const lOut = [];
            Array.from(document.querySelectorAll("[role=checkbox], input[type=checkbox]")).forEach((o, i) => {
                let p = o, sText = "";
                for (let k = 0; k < 4 && p; k++) { sText += " " + (p.innerText || p.getAttribute("aria-label") || ""); p = p.parentElement; }
                const r = o.getBoundingClientRect();
                const bChecked = o.checked === undefined ? o.getAttribute("aria-checked") === "true" : o.checked;
                if (r.width > 0 && /answers are accurate/i.test(sText) && !bChecked) lOut.push(i);
            });
            return lOut;
        }""")
    except Exception as oError:
        log("confirmAnswers could not read the page: " + str(oError).splitlines()[0][:120])
        return False
    if not lIndexes:
        log("No unmarked confirmation box on the Content tab")
        return False
    say("Confirming that the answers are accurate (" + str(len(lIndexes)) + " box" + ("" if len(lIndexes) == 1 else "es") + ").")
    for iIndex in lIndexes:
        oBox = page.locator("[role=checkbox], input[type=checkbox]").nth(iIndex)
        oBox.scroll_into_view_if_needed()
        oBox.click(force=True)
        time.sleep(1)
        log("MARKED confirmation box " + str(iIndex) + ": now " + str(oBox.evaluate("o => o.checked === undefined ? o.getAttribute('aria-checked') : o.checked")))
    return True


def clickAria(page, sWhat, sRole, sText, bWantChecked=True):
    """Clicks a div-based radio or check box (role=radio or role=checkbox) whose own text, or its nearest container's text, holds sText."""
    oHandle = page.evaluate_handle("""([sRole, sText]) => {
        const sWant = sText.toLowerCase();
        const lAll = Array.from(document.querySelectorAll("[role=" + sRole + "]"));
        const fText = o => (o.innerText || o.getAttribute("aria-label") || "").trim().toLowerCase();
        let o = lAll.find(o => fText(o) === sWant) || lAll.find(o => { const p = o.parentElement; return p && fText(p).startsWith(sWant); }) || lAll.find(o => { let p = o; for (let i = 0; i < 4 && p; i++) { p = p.parentElement; if (p && fText(p).includes(sWant)) return true; } return false; });
        return o || null;
    }""", [sRole, sText])
    oElement = oHandle.as_element()
    if oElement is None: return unresolved(sWhat, "no " + sRole + " with the text " + sText)
    sWant = "true" if bWantChecked else "false"
    sState = oElement.get_attribute("aria-checked") or "false"
    if sState == sWant:
        log(sWhat + " already " + ("set" if bWantChecked else "clear") + " (" + sText + ")")
        return True
    oElement.scroll_into_view_if_needed()
    oElement.click(force=True)
    time.sleep(1.5)
    sState = oElement.get_attribute("aria-checked") or "false"
    log("CLICKED " + sWhat + " = " + sText + " (aria-checked now " + sState + ", wanted " + sWant + ")")
    if sState != sWant: return unresolved(sWhat, "state is " + sState + " after clicking; wanted " + sWant)
    return True


def waitForRadio(page, sSelector, iSeconds=60):
    dtEnd = datetime.datetime.now() + datetime.timedelta(seconds=iSeconds)
    while datetime.datetime.now() < dtEnd:
        if page.locator(sSelector).count(): return True
        time.sleep(2)
    return False


def clickLabel(page, sWhat, lTexts, sRole="radio"):
    """Chooses a radio or checkbox whose label text contains one of lTexts."""
    for sText in lTexts:
        for oLocator in [page.get_by_role(sRole, name=re.compile(re.escape(sText), re.I)), page.get_by_label(re.compile(re.escape(sText), re.I)), page.locator("label", has_text=re.compile(re.escape(sText), re.I))]:
            try:
                if oLocator.count() and oLocator.first.is_visible():
                    oLocator.first.click()
                    log("CHOSE " + sWhat + " = " + sText)
                    return True
            except Exception as oError:
                log("clickLabel " + sText + " raised " + str(oError)[:120])
    return unresolved(sWhat, "no visible " + sRole + " labelled " + " or ".join(lTexts))


def clickButton(page, sWhat, lSelectorsOrTexts, bRequired=True):
    """Clicks the first match; an entry starting with # or . is a selector, anything else is button text."""
    for sEntry in lSelectorsOrTexts:
        if sEntry[:1] in "#.[":
            oLocator = page.locator(sEntry)
        else:
            oLocator = page.get_by_role("button", name=re.compile(re.escape(sEntry), re.I))
            if not oLocator.count(): oLocator = page.get_by_role("link", name=re.compile(re.escape(sEntry), re.I))
            if not oLocator.count(): oLocator = page.locator("button, a, input[type=submit], span.a-button-text, h5", has_text=re.compile(re.escape(sEntry), re.I))
        try:
            if oLocator.count() and oLocator.first.is_visible():
                oLocator.first.click()
                log("CLICKED " + sWhat + " (" + sEntry + ")")
                page.wait_for_load_state("domcontentloaded")
                time.sleep(2)
                return True
        except Exception as oError:
            log("clickButton " + sEntry + " raised " + str(oError).replace("\n", " / ")[:400])
            try:  # a button present but covered or unsettled, as Save as Draft was behind the Categories update notice on 4 October 2026, is clicked by script
                if oLocator.count() and oLocator.first.is_disabled():
                    log(sWhat + " is disabled, so it is not pressed")
                elif oLocator.count():
                    closeNotice(page)
                    oLocator.first.evaluate("o => o.click()")
                    log("CLICKED " + sWhat + " (" + sEntry + ") by script, since the ordinary click did not go through")
                    page.wait_for_load_state("domcontentloaded")
                    time.sleep(2)
                    return True
            except Exception as oError2:
                log("the script click raised " + str(oError2).replace("\n", " / ")[:200])
    if bRequired: unresolved(sWhat, "nothing visible matched " + " or ".join(lSelectorsOrTexts))
    return False


def closeNotice(page):
    """Closes KDP's Categories update notice when it is showing. On 4 October 2026, on books whose categories predated KDP's
    three-category picker, Save categories left a notice ("Categories update: You can now choose three categories...") with a
    Close button that took the focus, and Save as Draft could not be pressed behind it."""
    try:
        if not re.search(r"Categories update", deepText(page)): return False
        oClose = page.get_by_role("button", name=re.compile("^\\s*Close\\s*$", re.I))
        for iIndex in range(oClose.count()):
            if oClose.nth(iIndex).is_visible():
                oClose.nth(iIndex).click(force=True)
                time.sleep(1)
                log("CLOSED the Categories update notice")
                return True
        page.keyboard.press("Escape")
        log("Categories update notice has no visible Close button; pressed Escape")
    except Exception as oError:
        log("closeNotice: " + str(oError).splitlines()[0][:160])
    return False


def confirmRemoveExisting(page):
    """Answers KDP's 'Remove existing categories?' question, which appears after Save categories on a book whose categories
    predate the three-category picker. On 5 October 2026 the Close button of that dialog was pressed by closeNotice and the new
    categories were thrown away on three books; the dialog's continue button is pressed instead, and the buttons seen are logged."""
    try:
        time.sleep(1.5)
        if not re.search(r"Remove existing categories", deepText(page)): return False
        oButtons = page.get_by_role("button")
        lNames = [(oButtons.nth(i).inner_text() or oButtons.nth(i).get_attribute("aria-label") or "").strip() for i in range(oButtons.count()) if oButtons.nth(i).is_visible()]
        log("Remove existing categories? dialog; visible buttons: " + "; ".join(n for n in lNames if n))
        for sPattern in ["^\\s*Continue\\s*$", "^\\s*Remove (existing )?categories", "^\\s*Remove and continue", "^\\s*Confirm", "^\\s*Yes", "^\\s*OK\\s*$"]:  # never a bare Remove, which is the link beside each saved chain
            oButton = page.get_by_role("button", name=re.compile(sPattern, re.I))
            for iIndex in range(oButton.count()):
                if oButton.nth(iIndex).is_visible():
                    oButton.nth(iIndex).click(force=True)
                    time.sleep(2)
                    log("CONFIRMED the removal of the old categories with the button matching " + sPattern)
                    return True
        log("Remove existing categories? dialog has no continue button among: " + "; ".join(lNames))
    except Exception as oError:
        log("confirmRemoveExisting: " + str(oError).splitlines()[0][:160])
    return False


def saveDraft(page):
    """Presses Save as Draft and returns True only when KDP reports the save."""
    closeNotice(page)
    if not clickButton(page, "Save as Draft", ["#save-announce", "Save as Draft"], True): return False
    for iTick in range(10):
        lTexts = pageMessages(page)
        if any("save successful" in t.lower() for t in lTexts): break
        time.sleep(1)
    lTexts = logMessages(page, "after Save as Draft")
    if not any("save successful" in t.lower() for t in lTexts):
        lProblems = [t for t in lTexts if re.search(r"fix the highlighted|must|required|invalid|error", t, re.I) and not re.search(r"possible spelling errors", t, re.I)]
        return unresolved("Save as Draft", "KDP did not report Save Successful" + ("; it says: " + " | ".join(lProblems)[:300] if lProblems else ""))
    log("Save as Draft confirmed by KDP")
    return True


def tabLooksReady(page, sExpected):
    """True when the page shows a control that belongs to the expected tab, so a URL alone is never trusted."""
    dMarkers = {"content": "input[type=file], input[name*='drm'], #data-is-drm, [id*='manuscript']", "pricing": "#data-is-select, input[id*='price'], input[name*='price']", "details": "#data-title"}
    try:
        return page.locator(dMarkers.get(sExpected, "body")).count() > 0
    except Exception as oError:
        log("tabLooksReady raised " + str(oError)[:120])
        return False


# What KDP says when a tab's values are stored (15 October 2026): "Save Successful" is the message the logs show; the
# other wordings are its usual variants. Matched case-blind, anywhere in a message.
oSavedMessage = re.compile(r"save successful|saved successfully|successfully saved|changes (have been |were )?saved|draft saved", re.I)


def saveAndContinue(page, sExpected):
    """Presses Save and Continue and checks that KDP moved to the next tab. KDP stays put when a field is rejected, but on
    3 October 2026 it also stayed put after a successful save of a published book until the button was pressed again, so the
    script now waits up to 30 seconds, presses again when KDP reported Save Successful without an error, and finally opens
    the next tab's own address, which is the same as the tab link, since the draft is already saved.
    SAVED MEANS SEEN SAVED (15 October 2026, from an audit of MyBooks): the direct opening assumed KDP had said Save
    Successful without checking, so a save that silently failed could be followed by a tab whose values were never
    stored. Now a save-success message must actually be read, in some attempt, before the next tab is opened directly;
    without one the script stops and says the save was not confirmed, rather than guessing."""
    sBefore = page.url
    bSavedSeen = False
    sTitleId = titleIdFrom(page.url)
    keepFocusInPage(page)
    # A box KDP adds after Save as Draft -- it asks again after a new upload -- is marked before the button is pressed.
    if "/content" in page.url: confirmAnswers(page)
    for iAttempt in range(1, 4):
        if sBefore.split("/")[-1] not in page.url.split("/")[-1]:
            log("The page has already left " + sBefore.split("/")[-1] + " (URL now " + page.url + "); Save and Continue is not pressed again")
            break
        clickButton(page, "Save and Continue (attempt " + str(iAttempt) + ")", ["#save-and-continue-announce", "Save and Continue"])
        for iTick in range(iSaveWaitSeconds):
            if "/" + sExpected in page.url: break
            time.sleep(1)
        lTexts = logMessages(page, "after Save and Continue, attempt " + str(iAttempt))
        if any(oSavedMessage.search(t) for t in lTexts):
            bSavedSeen = True
            log("KDP confirmed the save in attempt " + str(iAttempt))
        if not lTexts and "/" + sExpected not in page.url:
            # The page may be changing under the script: on 6 October 2026 KDP took 33 seconds to leave Details after the second press, the messages could not be read, and a third press landed on the Content tab's own Save and Continue, which skipped that tab.
            log("No messages could be read; waiting for the page to settle before deciding")
            try:
                page.wait_for_load_state("domcontentloaded", timeout=20000)
            except Exception as oError:
                log("Waiting for the page to settle raised " + str(oError).splitlines()[0][:120])
            for iTick in range(iSettleSeconds):
                if "/" + sExpected in page.url: break
                time.sleep(1)
        log("URL now " + page.url)
        if "/" + sExpected in page.url: break
        # PRAISE IS NOT A REFUSAL (4 December 2026, from the 16:13 run of 3 December). Captivating Numbers' Content tab
        # said "Well done! Your manuscript does not have spelling errors or image issues." -- holding the word errors -- and
        # KDP, having confirmed the save, simply stayed put; the praise was read as a refusal and the run stopped with the
        # new EPUB uploaded but never published. The upload check's own rule for praise now applies here too, so the
        # script presses again and then opens the Pricing tab directly, as it does for any confirmed save.
        lErrors = [t for t in lTexts if re.search(r"fix the highlighted|must |required|invalid|error|unsupported|remove any|check the box|confirm your answers", t, re.I) and not re.search(r"possible spelling errors", t, re.I) and not oPraise.search(t)]  # KDP's spelling notice and its praise are advice, not a refusal
        if lErrors:
            unresolved("Save and Continue to " + sExpected, "KDP stayed on " + sBefore.split("/")[-1] + " and says: " + " | ".join(lErrors)[:400])
            say("KDP did not accept the tab. Its messages: " + " | ".join(lErrors) + ". Stopping here; the tab's changes may not be saved.")
            return False
        log("KDP stayed on " + sBefore.split("/")[-1] + " without an error message (" + " | ".join(lTexts)[:200] + "); pressing Save and Continue again")
        time.sleep(3)
    if "/" + sExpected not in page.url and sTitleId and not bSavedSeen:
        unresolved("Save and Continue to " + sExpected, "KDP stayed on " + sBefore.split("/")[-1] + " and never said the save succeeded, so the next tab was not opened")
        say("KDP did not move on and did not confirm the save, so the next tab was not opened. Stopping here; check the " + sBefore.split("/")[-1] + " tab in KDP.")
        return False
    if "/" + sExpected not in page.url and sTitleId:
        sTarget = sTitleSetup + sTitleId + "/" + sExpected
        log("Save and Continue did not move on, but KDP confirmed the save, so opening the " + sExpected + " tab directly at " + sTarget)
        try:
            page.goto(sTarget)
            page.wait_for_load_state("domcontentloaded")
        except Exception as oError:  # a hand on the browser at the same moment (Save and Continue pressed by the user on 4 October 2026) aborts the script's own navigation
            log("Opening the " + sExpected + " tab directly was interrupted: " + str(oError).splitlines()[0][:160])
        time.sleep(4)
        logMessages(page, "after opening the " + sExpected + " tab directly")
    if "/" + sExpected not in page.url or not tabLooksReady(page, sExpected):
        unresolved("Save and Continue to " + sExpected, "KDP stayed on " + sBefore.split("/")[-1] + " and the " + sExpected + " tab could not be opened directly either (URL now " + page.url + ")")
        say("KDP would not show the " + sExpected + " tab. Stopping here" + ("; KDP had confirmed the save." if bSavedSeen else "."))
        return False
    say("Moved on to the " + sExpected + " tab.")
    return True


def titleIdFrom(sUrl):
    oMatch = re.search(r"title-setup/kindle/([A-Z0-9]+)/", sUrl)
    return oMatch.group(1) if oMatch else ""


def signedIn(page):
    """True when any open tab shows a KDP page other than the sign-in page."""
    for oPage in page.context.pages:
        sUrl = oPage.url
        if "kdp.amazon.com" in sUrl and "signin" not in sUrl and "/ap/" not in sUrl: return True
    return False


def waitForSignIn(page):
    if signedIn(page): return True
    try:
        page.bring_to_front()
    except Exception as oError:
        log("bring_to_front raised " + str(oError)[:120])
    say("KDP wants a sign-in. The automated browser window is on the Amazon sign-in page and is the window Alt+Tab reaches first. Sign in there, not in another browser window, then come back here. I never type passwords or codes.")
    say("Waiting up to " + str(iSignInMinutes) + " minutes. Every 30 seconds I quietly check whether the sign-in has taken, without touching the page you are typing in.")
    dtEnd = datetime.datetime.now() + datetime.timedelta(minutes=iSignInMinutes)
    iTick = 0
    while datetime.datetime.now() < dtEnd:
        time.sleep(3)
        iTick += 3
        if signedIn(page):
            log("Signed in; URLs " + str([o.url[:100] for o in page.context.pages]))
            say("Signed in. Carrying on.")
            return True
        if not page.context.pages:
            say("The automated browser window was closed, so I cannot continue. Run the script again and sign in inside the window it opens.")
            return False
        if iTick % 30 == 0:
            log("Still waiting; URLs " + str([o.url[:100] for o in page.context.pages]))
            try:
                oResponse = page.context.request.get(sBookshelfUrl, max_redirects=5)
                log("Quiet Bookshelf check: status " + str(oResponse.status) + ", landed on " + oResponse.url[:100])
                if "kdp.amazon.com" in oResponse.url and "signin" not in oResponse.url and "/ap/" not in oResponse.url:
                    page.goto(sBookshelfUrl)
                    page.wait_for_load_state("domcontentloaded")
                    time.sleep(2)
                    if signedIn(page):
                        say("Signed in. Carrying on.")
                        return True
            except Exception as oError:
                log("quiet check raised " + str(oError)[:120])
    say("No sign-in after " + str(iSignInMinutes) + " minutes. Stopping; run the script again when ready.")
    return False


sWatchScript = """(() => {
  if (window.__homerWatching) return; window.__homerWatching = true;
  const sLabel = (o) => { if (!o || !o.tagName) return ""; const s = (o.getAttribute && (o.getAttribute("aria-label") || "")) || (o.labels && o.labels[0] ? o.labels[0].innerText : "") || o.innerText || o.value || o.placeholder || ""; return (o.tagName.toLowerCase() + (o.type ? "[" + o.type + "]" : "") + " " + String(s).replace(/\\s+/g, " ").trim().slice(0, 60)).trim(); };
  const bField = (o) => o && (/^(INPUT|TEXTAREA|SELECT)$/.test(o.tagName) || o.isContentEditable);
  const send = (s) => { try { window.homerEvent(s); } catch (e) {} };
  document.addEventListener("keydown", (e) => {
    const bNamed = e.key.length > 1;  // Enter, Tab, F5, arrows, Escape, Backspace: named keys only; a typed character is never recorded, so nothing typed into a sign-in page can reach the log
    if (!bNamed && !(e.ctrlKey || e.altKey || e.metaKey)) { if (bField(e.target)) return; send("KEY character in " + sLabel(e.target)); return; }
    send("KEY " + (e.ctrlKey ? "Control+" : "") + (e.altKey ? "Alt+" : "") + (e.shiftKey ? "Shift+" : "") + (bNamed ? e.key : "letter") + " in " + sLabel(e.target));
  }, true);
  document.addEventListener("click", (e) => send("CLICK on " + sLabel(e.target.closest("a, button, input, [role=button], [role=link], label") || e.target) + (e.isTrusted ? " (by hand or by the script)" : " (by script)")), true);
  document.addEventListener("focusin", (e) => send("FOCUS " + sLabel(e.target)), true);
  document.addEventListener("visibilitychange", () => send("PAGE " + document.visibilityState));
})();"""


def watchBrowser(page):
    """Records what the browser does and what is done to it, through the Chrome DevTools Protocol and a small script in every page:
    navigations with their reason (reload for F5, anchorClick for a link, scriptInitiated for the site), the lifecycle of each page
    (DOMContentLoaded, load, networkIdle), console messages and script errors, failed and document requests, dialogs, and in the page
    itself named key presses (Enter, Tab, F5, arrows; never a typed character), clicks and focus moves with the control they landed on.
    Every line goes to the log as BROWSER ..., so a run with manual nudges can be read afterwards."""
    dMain = {"id": ""}  # filled below; the handlers read it when events arrive (the 11:56 run crashed the watcher because it was assigned after them)
    try:
        oCdp = page.context.new_cdp_session(page)
        oCdp.send("Page.enable")
        oCdp.send("Page.setLifecycleEventsEnabled", {"enabled": True})
        oCdp.send("Runtime.enable")
        oCdp.send("Network.enable")
        oCdp.send("Log.enable")
        oCdp.on("Page.frameRequestedNavigation", lambda d: log("BROWSER navigation requested, reason " + d.get("reason", "?") + ", to " + d.get("url", "")[:140]))
        oCdp.on("Page.frameNavigated", lambda d: log("BROWSER navigated to " + d.get("frame", {}).get("url", "")[:140]) if not d.get("frame", {}).get("parentId") else None)
        oCdp.on("Page.navigatedWithinDocument", lambda d: log("BROWSER moved within the page to " + d.get("url", "")[:140]))
        oCdp.on("Page.lifecycleEvent", lambda d: log("BROWSER lifecycle " + d.get("name", "")) if d.get("name") in ("DOMContentLoaded", "load", "networkIdle") and d.get("frameId") == dMain.get("id") else None)
        oCdp.on("Page.javascriptDialogOpening", lambda d: log("BROWSER dialog " + d.get("type", "") + ": " + d.get("message", "")[:160]))
        oCdp.on("Page.frameStoppedLoading", lambda d: log("BROWSER frame finished loading") if d.get("frameId") == dMain.get("id") else None)
        oCdp.on("Runtime.consoleAPICalled", lambda d: log("BROWSER console." + d.get("type", "") + " " + " ".join(str(a.get("value", a.get("description", "")))[:120] for a in d.get("args", [])[:3])) if d.get("type") in ("error", "warning") else None)
        oCdp.on("Runtime.exceptionThrown", lambda d: log("BROWSER script error: " + str(d.get("exceptionDetails", {}).get("text", ""))[:160]))
        oCdp.on("Log.entryAdded", logBrowserEntry)
        oCdp.on("Network.requestWillBeSent", lambda d: log("BROWSER document request " + d.get("request", {}).get("method", "") + " " + d.get("request", {}).get("url", "")[:140]) if d.get("type") == "Document" else None)
        oCdp.on("Network.loadingFailed", lambda d: log("BROWSER request failed: " + d.get("errorText", "") + (" (" + d.get("type", "") + ")" if d.get("type") else "")) if not d.get("canceled") else None)
        dMain["id"] = oCdp.send("Page.getFrameTree").get("frameTree", {}).get("frame", {}).get("id", "")
        page.context.expose_binding("homerEvent", lambda oSource, sText: log("BROWSER " + str(sText)[:200]))
        page.context.add_init_script(sWatchScript)
        page.evaluate(sWatchScript)
        log("Browser watching is on: navigations with reasons, page lifecycle, console errors, failed requests, named keys, clicks and focus")
    except Exception as oError:
        log("watchBrowser could not start: " + str(oError)[:160])
    return True


def closeLeftovers(sProfile):
    """Ends browser processes left from an earlier run of this script (they lock the copied profile)."""
    if platform.system() != "Windows": return False
    sCommand = "Get-CimInstance Win32_Process | Where-Object { ($_.Name -eq 'msedge.exe' -or $_.Name -eq 'chrome.exe') -and $_.CommandLine -like '*" + sProfile + "*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force; $_.ProcessId }"
    try:
        oResult = subprocess.run(["powershell", "-NoProfile", "-Command", sCommand], capture_output=True, text=True, timeout=60)
        lIds = [s for s in oResult.stdout.split() if s.isdigit()]
        log("Leftover browser processes from earlier runs ended: " + (", ".join(lIds) if lIds else "none"))
    except Exception as oError:
        log("closeLeftovers raised " + str(oError)[:120])
    return True


def browserRunning(sExeName):
    if platform.system() != "Windows": return False
    try:
        oResult = subprocess.run(["tasklist", "/FI", "IMAGENAME eq " + sExeName], capture_output=True, text=True, timeout=30)
        return sExeName.lower() in oResult.stdout.lower()
    except Exception as oError:
        log("tasklist raised " + str(oError)[:120])
        return False


def copyProfile(sSource, sTarget, sExeName):
    """Copies the browser profile's sign-in state (not its caches) so the automated window is signed in.
    The browser locks its Cookies file while it runs, so the user is asked to close it first."""
    if not os.path.isdir(sSource):
        log("No browser profile at " + sSource)
        return False
    closeLeftovers(sTarget)
    time.sleep(2)
    for iAttempt in range(3):
        if browserRunning(sExeName):
            # NO KEY TO PRESS (25 October 2026): the run waits by itself, checking every two seconds for up to two
            # minutes, rather than for Enter, so nothing a script does waits on a key.
            say(sExeName + " is running, and it locks the sign-in cookies while open. Close every " + sExeName.replace(".exe", "") + " window; the script waits up to two minutes, then reopens the browser itself.")
            for iWait in range(60):
                if not browserRunning(sExeName): break
                time.sleep(2)
            log("Waited for the browser to close; running now: " + str(browserRunning(sExeName)))
        if os.path.isdir(sTarget): shutil.rmtree(sTarget, ignore_errors=True)
        os.makedirs(os.path.join(sTarget, "Default"), exist_ok=True)
        iCopied, lSkipped = 0, []
        sFrom = os.path.join(sSource, "Local State")
        if os.path.exists(sFrom): shutil.copy2(sFrom, os.path.join(sTarget, "Local State")); iCopied += 1
        sDefaultFrom, sDefaultTo = os.path.join(sSource, "Default"), os.path.join(sTarget, "Default")
        for sName in os.listdir(sDefaultFrom):
            if sName in lProfileSkip or sName.lower().startswith("lock"): continue
            sItemFrom, sItemTo = os.path.join(sDefaultFrom, sName), os.path.join(sDefaultTo, sName)
            try:
                if os.path.isdir(sItemFrom):
                    shutil.copytree(sItemFrom, sItemTo, ignore=shutil.ignore_patterns("LOCK", "LOG", "LOG.old", "*.ldb", "*-journal"))
                else:
                    shutil.copy2(sItemFrom, sItemTo)
                iCopied += 1
            except Exception as oError:
                lSkipped.append(sName)
                log("profile copy skipped " + sName + ": " + str(oError)[:160])
        sCookies = os.path.join(sDefaultTo, "Network", "Cookies")
        bCookies = os.path.exists(sCookies) and os.path.getsize(sCookies) > 0
        log("Profile copy attempt " + str(iAttempt + 1) + " from " + sSource + " to " + sTarget + ": " + str(iCopied) + " items copied, " + str(len(lSkipped)) + " skipped (" + ", ".join(lSkipped[:12]) + "); Cookies " + ("copied, " + format(os.path.getsize(sCookies), ",") + " bytes" if bCookies else "MISSING"))
        if bCookies: return True
        say("The sign-in cookies could not be copied because the browser still had them open.")
    say("Going on without the copied sign-in; KDP will ask you to sign in in the automated window.")
    return False


def titleMatches(sHeld):
    """True when a saved title equals the answers file's title, ignoring case and a subtitle after a colon."""
    return sHeld.split(":")[0].strip().lower() == dAnswers["title"].strip().lower()


def bookshelfStatus(page, sWhen):
    """Reads the book's status from the Bookshelf page already open: Draft, In Review, Publishing, Live, Blocked, or 'not shown'.
    The page is read in document order: the first status label (a span whose id holds status-popover and ends with -label) that
    follows the book's title and comes before the next book's title is the book's status. This does not depend on table rows,
    which is how version 18's row-based reading came up empty on 3 October 2026 while the book was in review."""
    try:
        page.locator("span.title-link-label").first.wait_for(state="attached", timeout=20000)
    except Exception:
        log("No title rows appeared on the Bookshelf within 20 seconds")
    for iTry in range(5):  # the status labels render after the title rows; try for up to 20 seconds
        dRow = page.evaluate("""(sTitle) => {
        const sWant = sTitle.toLowerCase();
        const lAll = Array.from(document.querySelectorAll("span.title-link-label, span[id*='status-popover'][id$='-label'], span[id*='publishing-status']"));
        let bInside = false, sLabel = "", sRow = "", sTextAfter = "";
        for (const o of lAll) {
            const bTitle = o.classList.contains("title-link-label");
            const sText = (o.innerText || o.textContent || "").replace(/\\s+/g, " ").trim();
            if (bTitle) {
                if (bInside) break;
                if (sText.toLowerCase().startsWith(sWant)) { bInside = true; sRow = sText; }
                continue;
            }
            if (bInside && sText) sLabel = sLabel ? sLabel + "; " + sText : sText;  // every label of the row: a live book under review shows Live and then Updates in review
        }
        if (bInside && !sLabel) {
            const oTitle = Array.from(document.querySelectorAll("span.title-link-label")).find(o => (o.innerText || "").trim().toLowerCase().startsWith(sWant));
            let o = oTitle; for (let i = 0; i < 6 && o; i++) o = o.parentElement;
            sTextAfter = o ? (o.innerText || "").replace(/\\s+/g, " ").trim().slice(0, 400) : "";
        }
        return {label: sLabel, row: sRow.slice(0, 200), next: sTextAfter, found: bInside};
    }""", dAnswers["title"])
        if dRow["label"] or not dRow.get("found", True): break
        time.sleep(4)
    global bShelfTitleFound
    bShelfTitleFound = bool(dRow.get("found", False))
    sText = (dRow["label"] + " " + dRow["next"]).lower()
    sStatus = next((w for w in ["In Review", "Publishing", "Live", "Draft", "Blocked"] if w.lower() in sText), "not shown")
    # THE PAGE'S OWN TEXT, WHEN NO LABEL IS FOUND (version 54, 9 December 2026). Four runs on 9 December found Blind Vibe
    # Coding's title on the Bookshelf with no status label beside it, and the text around the title held only "by Jamal
    # Mazrui Manage title": KDP's layout keeps the status elsewhere. The page's whole text is read from the title on, up
    # to the next title, and its words are logged for the next fix; a status word found there is used.
    if sStatus == "not shown" and bShelfTitleFound:
        try:
            sAfter = page.evaluate("""(sTitle) => {
                const sBody = (document.body.innerText || "").replace(/\\s+/g, " ");
                const i = sBody.toLowerCase().indexOf(sTitle.toLowerCase());
                if (i < 0) return "";
                const sRest = sBody.slice(i + sTitle.length, i + sTitle.length + 600);
                const lTitles = Array.from(document.querySelectorAll("span.title-link-label")).map(o => (o.innerText || "").trim()).filter(t => t && !t.toLowerCase().startsWith(sTitle.toLowerCase()));
                let iEnd = sRest.length;
                for (const t of lTitles) { const j = sRest.indexOf(t.slice(0, 30)); if (j >= 0 && j < iEnd) iEnd = j; }
                return sRest.slice(0, iEnd);
            }""", dAnswers["title"])
            log("Bookshelf page text after the title, for the next fix: '" + sAfter[:600] + "'")
            sLower = sAfter.lower()
            sFound = "In Review" if "in review" in sLower else next((w for w in ["Publishing", "Live", "Draft", "Blocked"] if re.search(r"\b" + w.lower() + r"\b", sLower)), "")
            if sFound:
                sStatus = sFound
                sText = sText + " " + sLower
                log("Bookshelf status read from the page text after the title: " + sStatus)
        except Exception as oError:
            log("Bookshelf page text could not be read: " + str(oError)[:100])
    global sStatusText
    sStatusText = sText
    if "updates in review" in sText: sStatus = "In Review"  # a live book whose update KDP is still reviewing: its setup pages are locked until the update goes live
    if sStatus == "not shown" and dRow.get("found", True):
        try:
            sAround = page.evaluate("""(sTitle) => {
                const oTitle = Array.from(document.querySelectorAll("span.title-link-label")).find(o => (o.innerText || "").trim().toLowerCase().startsWith(sTitle.toLowerCase()));
                let o = oTitle; for (let i = 0; i < 10 && o && (o.innerText || "").length < 1500; i++) o = o.parentElement;
                const lIds = o ? Array.from(o.querySelectorAll("[id]")).map(x => x.id).filter(x => /status|state|live|draft|review/i.test(x)).slice(0, 20) : [];
                return (o ? (o.innerText || "").replace(/\\s+/g, " ").slice(0, 700) : "") + " || ids: " + lIds.join(", ");
            }""", dAnswers["title"])
            log("Bookshelf text around the title, for the next fix: " + sAround)
        except Exception as oError:
            log("Bookshelf surroundings could not be read: " + str(oError)[:100])
    log("Bookshelf status " + sWhen + ": " + sStatus + "; status label '" + dRow["label"] + "'; title '" + dRow["row"] + "'" + ("; nearby text '" + dRow["next"] + "'" if dRow["next"] else "") + ("" if dRow.get("found", True) else "; the title was not found on the Bookshelf"))
    return sStatus


def fullShelfStatus(page, sTitleId):
    """The title's status from every page of the Bookshelf, read by kdpBooks' shared reader: Live, In Review, Publishing,
    Draft, Blocked, or "not shown". Loaded here rather than at the top, because kdpBooks imports this script."""
    try:
        import kdpBooks
        lRows = kdpBooks.bookshelfRows(page) or []
    except Exception as oError:
        log("The full Bookshelf could not be read: " + str(oError).splitlines()[0][:160])
        return "not shown"
    for dRow in lRows:
        if dRow.get("id") == sTitleId:
            sStatus = "In Review" if dRow.get("review") else (dRow.get("status") or "not shown")
            log("The full Bookshelf shows title " + sTitleId + " (" + dRow.get("title", "") + ") as " + sStatus + "; the row's words: " + repr(dRow.get("text", ""))[:400])
            return sStatus
    log("The full Bookshelf, " + str(len(lRows)) + " titles, does not hold title " + sTitleId)
    return "not shown"


def findDraft(page):
    """Returns the id of the existing draft of this book, verified by its title; "" when none, "AMBIGUOUS" for several, "STOP" when sign-in failed.
    The id comes from the answers file (kdpTitleId) or the built-in constant; the Bookshelf is searched only when that id does not open this book."""
    page.goto(sBookshelfUrl)
    page.wait_for_load_state("domcontentloaded")
    time.sleep(3)
    if not waitForSignIn(page): return "STOP"
    global sBookStatus
    sStatus = sBookStatus = bookshelfStatus(page, "before this run")
    say("The Bookshelf shows the book as " + sStatus + "." + (" This run updates the published book: changed files are uploaded, and Publish sends the update." if sStatus in ("Live", "In Review", "Publishing") else ""))
    if sStatus in ("In Review", "Publishing"):
        say("KDP is still reviewing the last submission" + (", the update of the live book" if "updates in review" in sStatusText else "") + ". It does not allow edits until that is done, usually within 72 hours. Nothing was changed; run this again once the Bookshelf shows Live alone.")
        log("Stopped: the book is " + sStatus + "; KDP locks the title setup pages during review")
        return "REVIEW"
    sKnown = str(dAnswers.get("kdpTitleId", "") or sKnownTitleId)
    if sKnown:
        try:
            page.goto(sTitleSetup + sKnown + "/details")
            page.wait_for_load_state("domcontentloaded")
        except Exception as oError:  # KDP aborts the navigation (net::ERR_ABORTED) and sends the browser to the Bookshelf while an update is in review; the 16:42 run on 3 October crashed here
            log("Opening the setup page was interrupted: " + str(oError).splitlines()[0][:160])
        time.sleep(3)
        if sKnown not in page.url:
            # WHAT WAS SEEN, APART FROM WHY (30 October 2026, from ChatGPT's audit of the logs). The redirect was said to
            # mean a review was under way, but when the Bookshelf did not find the title at all, that was never shown:
            # the title ID may be stale, the Bookshelf filtered, or the session odd. When the Bookshelf showed the
            # title, the review reason stands; when it did not, the cause is said to be unknown.
            # THE WHOLE BOOKSHELF, NOT ONE PAGE (2 November 2026). bookshelfStatus reads only the Bookshelf page in view,
            # and Mastery in Popular Song, live with an update publishing, was not on it: two runs said the cause was
            # unknown while kdpReport, reading every page through kdpBooks, listed the title. Before saying "unknown",
            # the title is looked for by its ID on every page, with the same shared reader.
            if sStatus in ("not shown", ""):
                sStatus = fullShelfStatus(page, sKnown)
            # THE TITLE WAS THERE, ONLY ITS LABEL WAS NOT (version 54, 9 December 2026). At 19:35 the Bookshelf listed Blind
            # Vibe Coding but no status could be read, and this was called unknown, though the rule above says a redirect
            # with the title shown means a review. So it is reported as a review, and a book submitted again only because
            # its last Publish went unanswered is then marked published, as A LOCK MEANS KDP TOOK IT says, rather than
            # pressing Publish again on every run.
            if sStatus in ("not shown", "") and bShelfTitleFound:
                say("KDP sent the book's setup page back to the Bookshelf, which lists the title but shows no status this script can read; KDP does that while it reviews or publishes the last submission. Nothing was changed.")
                log("Review lock: title-setup for " + sKnown + " redirected to " + page.url + "; the Bookshelf lists the title with no readable status")
                return "REVIEW"
            if sStatus in ("not shown", ""):
                say("KDP sent the title's setup page back to the Bookshelf, and the Bookshelf did not show this title, so why is not known: a review in progress, a title ID that has changed, or a Bookshelf filter could each do it. Nothing was changed. Check the title on the Bookshelf, then run this again.")
                log("Stopped: title-setup for " + sKnown + " redirected to " + page.url + "; Bookshelf status " + repr(sStatus))
                return "STOP"
            # A LIVE BOOK WHOSE SETUP PAGE IS LOCKED HAS AN UPDATE IN REVIEW (2 November 2026, version 47). The 12:44 and
            # 12:45 runs read both books as Live and were still sent back to the Bookshelf: KDP keeps the earlier edition on
            # sale while it reviews or publishes the update. The redirect is KDP's own answer, so it is reported as a
            # review, which a bare run waits out, never as a plain block.
            say("KDP is still reviewing or publishing the last submission of this book, so it locks the book's setup pages; the Bookshelf shows " + sStatus + (", the edition already on sale" if sStatus == "Live" else "") + ". Nothing was changed.")
            log("Review lock: title-setup for " + sKnown + " redirected to " + page.url + "; Bookshelf status " + repr(sStatus))
            return "REVIEW"
        if sKnown in page.url and page.locator("#data-title").count():
            sHeld = page.locator("#data-title").first.input_value()
            sAuthor = (page.locator("#data-primary-author-first-name").first.input_value() + " " + page.locator("#data-primary-author-last-name").first.input_value()).strip() if page.locator("#data-primary-author-first-name").count() else ""
            if titleMatches(sHeld) or not sHeld.strip():
                say("Opened your existing draft, id " + sKnown + ", currently titled '" + sHeld + "' by " + (sAuthor or "no author yet") + ". Your earlier entries stay unless the answers file says otherwise.")
                log("Using the known draft id " + sKnown + "; title '" + sHeld + "', author '" + sAuthor + "'")
                return sKnown
            log("The known draft id " + sKnown + " holds a different book: '" + sHeld + "'. Not touching it.")
            say("The draft id in the answers file belongs to a different book, '" + sHeld + "'. Nothing was changed.")
            return "AMBIGUOUS"
        log("The known draft id " + sKnown + " did not open a Details page (URL " + page.url + "); looking on the Bookshelf instead")
        page.goto(sBookshelfUrl)
        page.wait_for_load_state("domcontentloaded")
        time.sleep(3)
    try:
        page.locator("span.title-link-label").first.wait_for(timeout=15000)
    except Exception:
        log("No title rows appeared on the Bookshelf within 15 seconds")
    oRows = page.locator("span.title-link-label")
    lMatches = [i for i in range(oRows.count()) if titleMatches(oRows.nth(i).inner_text())]
    lIds = sorted(set((oRows.nth(i).get_attribute("id") or "").split("-")[-1] for i in lMatches))  # the span id ends with the title's row id; the page can render a title twice
    log("Bookshelf rows whose title is exactly '" + dAnswers["title"] + "': " + str(len(lMatches)) + " of " + str(oRows.count()) + "; distinct titles " + str(len(lIds)) + " " + str(lIds))
    if not lMatches: return ""
    if len(lIds) > 1:
        log("More than one distinct title matches; refusing to guess")
        return "AMBIGUOUS"
    oRows.nth(lMatches[0]).click()
    try:
        page.wait_for_url(re.compile("title-setup/kindle/[A-Z0-9]+/"), timeout=20000)
    except Exception:
        log("Clicking the title did not open its setup page; URL " + page.url)
        return "AMBIGUOUS"
    oMatch = re.search(r"title-setup/kindle/([A-Z0-9]+)/", page.url)
    sId = oMatch.group(1) if oMatch else ""
    log("Opened the draft from the Bookshelf; id " + sId + "; URL " + page.url)
    return sId or "AMBIGUOUS"


def fillDescription(page):
    """Sets the description through KDP's CKEditor, using the answers file's HTML version, which has only the tags KDP supports."""
    sHtml = dAnswers.get("descriptionHtml") or descriptionHtml(dAnswers["description"])
    sWanted = re.sub(r"\*\*", "", dAnswers["description"])
    fPlain = lambda sText: re.sub(r"\W+", " ", re.sub(r"<[^>]+>", " ", sText)).strip().lower()
    try:
        sCurrent = page.evaluate("() => window.CKEDITOR && Object.values(CKEDITOR.instances).length ? Object.values(CKEDITOR.instances)[0].getData() : ''")
    except Exception:
        sCurrent = ""
    if sCurrent and fPlain(sCurrent) == fPlain(sHtml):
        log("KEPT Description (already saved; " + str(len(sCurrent)) + " characters of HTML)")
        return True
    try:
        iLength = page.evaluate("""(sHtml) => {
            if (!window.CKEDITOR) return -1;
            const lEditors = Object.values(CKEDITOR.instances);
            if (!lEditors.length) return -2;
            const oEditor = lEditors[0];
            oEditor.setData(sHtml);
            oEditor.updateElement();
            oEditor.fire("change");
            return oEditor.getData().length;
        }""", sHtml)
    except Exception as oError:
        iLength = -3
        log("CKEditor call raised " + str(oError)[:160])
    if iLength < 0:
        log("CKEditor API not reachable (code " + str(iLength) + "); typing the plain description instead")
        oBody = page.frame_locator("div.editor iframe").first.locator("body")
        oBody.click()
        page.keyboard.press("Control+A")
        page.keyboard.press("Delete")
        page.keyboard.insert_text(sWanted)
    time.sleep(1)
    sHeld = page.frame_locator("div.editor iframe").first.locator("body").inner_text()
    sFirst, sLast = sHeld.strip().split(".")[0], sHeld.strip()[-70:]
    log("DESCRIPTION set: editor HTML " + str(iLength) + " characters; visible text " + str(len(sHeld)) + " characters (plain version is " + str(len(sWanted)) + "). First sentence: " + sFirst[:120] + ". Ends: " + sLast)
    if len(sHeld.strip()) < len(sWanted) * 0.8: unresolved("Description", "editor shows only " + str(len(sHeld)) + " characters")
    return True


def chooseCategories(page):
    """Opens KDP's category picker and chooses each path in dAnswers['categories'] with its drop-down menus.
    When the Details page already lists every wanted path, the picker is left closed: on a published book it opened empty on 3 October 2026.
    A path that KDP's menus do not offer exactly is completed as near as the menus allow (the step's closest offered name, then the
    General placement, then the first placement offered), said and logged as 'chosen instead', so every book still gets three categories."""
    lSaved = [dCategoryFixes.get(sPath, sPath) for sPath in dAnswers["categories"]]
    sShown = page.evaluate("""() => { const o = document.querySelector(".react-categories"); return o ? o.innerText.replace(/\\s+/g, " ") : ""; }""")
    if sShown and all(pathShown(sShown, sPath) for sPath in lSaved):
        say("Categories already saved as the answers file wants; leaving them.")
        log("KEPT categories; the Details page lists: " + sShown[:400])
        return True
    if not clickButton(page, "Choose categories", ["Edit categories", "Choose categories"], False):
        return unresolved("Categories", "no Choose categories or Edit categories button; the Adult-only question must be answered first")
    time.sleep(2)
    clickButton(page, "Remove existing categories warning", ["Continue"], False) if page.get_by_text("Remove existing categories?").count() else None
    try:
        page.locator("select[name^=react-aui]").first.wait_for(timeout=15000)
    except Exception:
        log("No picker menus appeared within 15 seconds")
    oModal = page  # the picker's menus are the only select[name^=react-aui] elements and the only check boxes on the Details page
    log("Picker menus on the page: " + str(page.locator("select[name^=react-aui]").count()) + "; check boxes: " + str(page.get_by_role("checkbox").count()))
    dumpControls(page, "category picker")
    lPaths = lSaved
    lWantedLeaves = sorted(sPath.split(">")[-1].strip().lower() for sPath in lPaths)
    lBoxes = oModal.get_by_role("checkbox")
    lChecked = sorted((lBoxes.nth(i).evaluate("o => (o.labels && o.labels[0] ? o.labels[0].innerText : (o.closest('label') ? o.closest('label').innerText : (o.getAttribute('aria-label') || '')))") or "").strip().lower() for i in range(lBoxes.count()) if lBoxes.nth(i).is_checked())
    log("Placements already chosen in the picker: " + str(lChecked) + "; wanted: " + str(lWantedLeaves))
    if lChecked == lWantedLeaves and pickerCount(oModal).startswith(str(len(lPaths))):
        say("Categories already saved as the answers file wants; leaving them.")
        log("KEPT categories: " + pickerCount(oModal))
        clickButton(page, "Cancel the category picker", ["Cancel"], False)
        time.sleep(1)
        return True
    clearCategories(page, oModal)
    time.sleep(2)
    if not oModal.locator("select[name^=react-aui]").count():
        clickButton(page, "Add another category (first picker)", ["Add another category"], False)
        time.sleep(2)
        log("Picker had no menus after clearing; added one")
    for sOld, sNew in zip(dAnswers["categories"], lPaths):
        if sOld != sNew: log("Category path from the answers corrected to KDP's current name: " + sOld + " -> " + sNew)
    lActual = []
    bLastMarked = True
    for iPath, sPath in enumerate(lPaths):
        lParts = [s.strip() for s in sPath.split(">")]
        if lParts and lParts[0].lower().startswith("kindle"): lParts = lParts[1:]
        say("Category " + str(iPath + 1) + ": " + " > ".join(lParts) + ".")
        if lParts and lParts[-1].lower() in [a.split(">")[-1].strip().lower() for a in lActual]:
            say("  Skipped: a category named " + lParts[-1] + " is already chosen for this book.")
            unresolved("Category " + sPath, "its placement name is already chosen under another path; a second category of the same name adds nothing, so it was dropped")
            continue
        dPicker["topsBefore"] = len(topMenus(oModal))
        if iPath > 0:
            if bLastMarked:  # Add another category is enabled only while the current chain ends on a marked placement
                if not clickButton(page, "Add another category", ["Add another category"], False):
                    log("Add another category could not be pressed; the picker reports " + pickerCount(oModal) + " with " + str(oModal.locator("select[name^=react-aui]").count()) + " menus")
                    dumpControls(page, "picker without Add another category")
            else:  # the chain before chose nothing, so its menus are reused after Reset
                clearCategories(page, oModal, bRemoveSaved=False)
        time.sleep(1)
        if not oModal.locator("select[name^=react-aui]").count():
            clickButton(page, "Add another category (no menus yet)", ["Add another category"], False)
            time.sleep(2)
        lSelects = oModal.locator("select[name^=react-aui]")
        lTops = topMenus(oModal)
        lEmptyTops = [i for i in lTops if selectedText(lSelects.nth(i)).lower() in ("", "select one")]
        iTopsBefore = dPicker.get("topsBefore", 0)  # how many top menus there were before Add another category was pressed for this path
        bNewChain = iPath > 0 and len(lTops) > iTopsBefore  # Add another category added a chain; KDP pre-fills its top menu with the last chain's first step, so it is not empty
        if not lEmptyTops and not bNewChain and iPath > 0:
            if clickButton(page, "Add another category (no new chain yet)", ["Add another category"], False):
                time.sleep(2)
                lTops = topMenus(oModal)
                lEmptyTops = [i for i in lTops if selectedText(lSelects.nth(i)).lower() in ("", "select one")]
                bNewChain = len(lTops) > iTopsBefore
        log("  top menus at " + str(lTops) + ", empty ones at " + str(lEmptyTops) + (", a new chain" if bNewChain else "") + ", of " + str(lSelects.count()) + " menus; chosen so far: " + str(len(lActual)))
        if not lTops:
            unresolved("Category " + sPath, "the picker shows no top-level menu")
            continue
        if not lEmptyTops and not bNewChain and lActual:
            # Saving what is chosen and reopening the picker turns the chosen chains into saved links and lets Add another category work again (5 October 2026).
            log("  no fresh chain of menus; saving the chosen categories and reopening the picker")
            if clickButton(page, "Save categories (to reopen)", ["Save categories"], False):
                time.sleep(2)
                confirmRemoveExisting(page)
                time.sleep(2)
                closeNotice(page)
                time.sleep(1)
                if clickButton(page, "Edit categories (reopen)", ["Edit categories", "Choose categories"], False):
                    time.sleep(2)
                    closeNotice(page)
                    try:
                        page.locator("select[name^=react-aui]").first.wait_for(timeout=15000)
                    except Exception:
                        log("No picker menus appeared within 15 seconds after reopening")
                    time.sleep(2)
                    lSelects = oModal.locator("select[name^=react-aui]")
                    iTopsBefore = len(topMenus(oModal))
                    if clickButton(page, "Add another category (after reopening)", ["Add another category"], False): time.sleep(2)
                    lTops = topMenus(oModal)
                    lEmptyTops = [i for i in lTops if selectedText(lSelects.nth(i)).lower() in ("", "select one")]
                    bNewChain = len(lTops) > iTopsBefore
                    log("  after reopening: top menus at " + str(lTops) + ", empty ones at " + str(lEmptyTops) + (", a new chain" if bNewChain else "") + ", of " + str(lSelects.count()) + " menus; " + pickerCount(oModal))
            if not lEmptyTops and not bNewChain:
                unresolved("Category " + sPath, "the picker offered no new chain of menus, even after saving and reopening it, so this path could not be started without undoing one already chosen")
                continue
        iTop = lTops[-1] if bNewChain else (lEmptyTops[-1] if lEmptyTops else lTops[-1])
        dPicker["afterIndex"] = iTop - 1  # the path's first step is taken in this top menu, the next steps in the menus after it
        dPicker["lastWasBox"], dPicker["steps"] = False, 0
        lChosen = []
        for sPart in lParts:
            sGot = pickCategoryLevel(page, oModal, sPart)
            if not sGot: break
            lChosen.append(sGot)
        if lChosen and not lastStepWasPlacement(oModal, lChosen[-1]):
            sPlacement = tickPlacement(oModal, " > ".join(lChosen))
            if sPlacement: lChosen.append(sPlacement)
        bLastMarked = bool(lChosen) and lastStepWasPlacement(oModal, lChosen[-1])
        if lChosen and not bLastMarked:
            unresolved("Category " + sPath, "ended on " + lChosen[-1] + " without a placement, so it counts for nothing; the path is dropped")
            lChosen = []
        sActual = "Kindle eBooks > " + " > ".join(lChosen) if lChosen else ""
        if not lChosen:
            unresolved("Category " + sPath, "none of its steps is offered by KDP's menus")
        elif sActual.lower() == sPath.lower():
            log("CATEGORY chosen: " + sPath)
        else:
            say("  KDP's menus do not offer that path exactly; chosen instead: " + sActual.split(">", 1)[1].strip() + ".")
            log("CATEGORY chosen instead of " + sPath + ": " + sActual)
        if sActual: lActual.append(sActual)
        log("Picker now reports: " + pickerCount(oModal))
    if not lActual and lPaths:
        # KDP needs at least one category to save. Only then is General taken, under the first path's deepest menu that KDP offers.
        say("None of the proposed paths is offered, and KDP needs one category; marking General under the first path's menus.")
        clearCategories(page, oModal, bRemoveSaved=False)
        lTops = topMenus(oModal)
        dPicker["afterIndex"], dPicker["lastWasBox"], dPicker["steps"] = (lTops[-1] - 1 if lTops else oModal.locator("select[name^=react-aui]").count() - 2), False, 0
        lChosen = []
        for sPart in [p.strip() for p in lPaths[0].split(">") if not p.strip().lower().startswith("kindle")]:
            sGot = pickCategoryLevel(page, oModal, sPart)
            if not sGot or dPicker.get("lastWasBox"): break
            lChosen.append(sGot)
        oBox = levelBox(oModal, "General")
        if lChosen and oBox is not None:
            oBox.check(force=True)
            time.sleep(1)
            if oBox.is_checked():
                lActual.append("Kindle eBooks > " + " > ".join(lChosen) + " > General")
                log("CATEGORY chosen as the one KDP requires: " + lActual[-1])
    sCount = pickerCount(oModal)
    log("Picker reports: " + sCount)
    if not sCount.startswith(str(len(lActual))): unresolved("Categories", "the picker reports " + sCount + " but " + str(len(lActual)) + " path" + ("" if len(lActual) == 1 else "s") + " were chosen")
    if len(lActual) < len(lPaths): say("  " + str(len(lActual)) + " of " + str(len(lPaths)) + " proposed categories could be chosen; the rest are reported, not replaced.")
    if not clickButton(page, "Save categories", ["Save categories"], True): return False
    time.sleep(2)
    confirmRemoveExisting(page)
    time.sleep(2)
    closeNotice(page)
    time.sleep(1)
    dAnswers["categoriesChosen"] = lActual
    return verifySavedCategories(page, lActual)


def pathShown(sShown, sPath):
    """True when the Details page's category text lists sPath whole, level by level (KDP writes 'Kindle Books › A › B ↗')."""
    sFlat = re.sub(r"\s*[›>]\s*", " > ", re.sub(r"\s+", " ", sShown or "")).lower()
    lParts = [p.strip() for p in sPath.split(">") if not p.strip().lower().startswith("kindle")]
    return " > ".join(lParts).lower() in sFlat


def verifySavedCategories(page, lPaths):
    """Reads the categories KDP now lists on the Details page and checks every chosen path, level by level."""
    sShown = page.evaluate("""() => { const o = document.querySelector(".react-categories"); return o ? o.innerText.replace(/\\s+/g, " ") : ""; }""")
    log("Categories shown on the Details page: " + sShown[:600])
    dAnswers["categoriesShown"] = sShown
    bOk = True
    for sPath in lPaths:
        if not pathShown(sShown, sPath):
            bOk = unresolved("Category " + sPath, "the saved categories do not show this path: " + sShown[:200])
    if bOk: log("All " + str(len(lPaths)) + " category paths verified on the Details page")
    return bOk


def pickerCount(oModal):
    oText = oModal.get_by_text(re.compile("out of 3 category placements selected"))
    return oText.first.inner_text().strip() if oText.count() else "count not shown"


dPicker = {"afterIndex": -1}  # the index of the menu the last step was chosen in; the next step is looked for only in menus after it


def levelBox(oModal, sName):
    """The visible placement check box named sName, newest first, or None. KDP's picker shows check boxes only for the chain being
    chosen (saved placements are links with Remove beside them), so every visible box belongs to the current level. Marking boxes as
    seen, tried on 4 October 2026, failed because KDP reuses the same box elements with new labels when a menu changes."""
    oPattern = re.compile("^\\s*" + re.escape(sName) + "\\s*$", re.I)
    lBoxes = oModal.get_by_role("checkbox")
    oTicked = None
    for iIndex in range(lBoxes.count() - 1, -1, -1):
        oBox = lBoxes.nth(iIndex)
        if oBox.is_visible() and oPattern.match(boxName(oBox) or ""):
            if not oBox.is_checked(): return oBox
            oTicked = oTicked or oBox
    return oTicked


def lastStepWasPlacement(oModal, sPart):
    """True when the last step chosen was a marked placement box, not a menu."""
    return bool(dPicker.get("lastWasBox"))


def boxName(oBox):
    return (oBox.get_attribute("aria-label") or oBox.evaluate("o => (o.labels && o.labels[0] ? o.labels[0].innerText : (o.closest('label') ? o.closest('label').innerText : ''))") or "").strip()


def offeredPlacements(oModal):
    """The visible, unmarked placement check boxes now offered, in page order."""
    lBoxes = oModal.get_by_role("checkbox")
    return [boxName(lBoxes.nth(i)) for i in range(lBoxes.count()) if lBoxes.nth(i).is_visible() and not lBoxes.nth(i).is_checked()]


def boxNames(oModal):
    lBoxes = oModal.get_by_role("checkbox")
    return [boxName(lBoxes.nth(i)) for i in range(lBoxes.count()) if lBoxes.nth(i).is_visible()]


def tickPlacement(oModal, sPath):
    """The path ended on a drop-down, so KDP wants one more choice: a placement check box. General is the usual fit; failing that,
    the first placement offered, so the book is not left short of a category. Returns the placement's name, or '' when there is none."""
    time.sleep(2)
    lNames = [n for n in offeredPlacements(oModal) if n]
    log("  placements offered below " + sPath.split(">")[-1].strip() + ": " + "; ".join(lNames))
    # No substitute is marked: a General or a nearby placement is a wasted category (the author's ruling of 4 October 2026).
    # The path is dropped and reported with what KDP offered there, so the proposal can be corrected from data\kdpCategories.md.
    unresolved("Category " + sPath, "ends on a menu, not a placement, so it was dropped; placements KDP offers there: " + ("; ".join(lNames)[:300] or "none"))
    return ""


def clearCategories(page, oModal, bRemoveSaved=True):
    """Resets the picker's current chain of menus and, unless told otherwise, removes every saved placement, so the answers list
    replaces whatever was chosen."""
    oReset = oModal.get_by_role("button", name=re.compile("^Reset$", re.I))
    if not oReset.count(): oReset = oModal.locator("a, button", has_text=re.compile("^\\s*Reset\\s*$"))
    if oReset.count() and oReset.first.is_visible():
        oReset.first.click()
        time.sleep(2)
        log("Category picker reset; menus now: " + str(oModal.locator("select[name^=react-aui]").count()))
    else:
        log("No Reset button in the picker")
    # Reset clears only the newest chain of menus: on 4 October 2026 the saved chains stayed, counted toward the three, and hid
    # Add another category, so the third path was never offered. Each saved chain has its own Remove link; press them all.
    for iRound in range(6):
        if not bRemoveSaved: break
        oRemove = oModal.locator("a", has_text=re.compile("^\\s*Remove\\s*$"))
        lVisible = [oRemove.nth(i) for i in range(oRemove.count()) if oRemove.nth(i).is_visible()]
        if not lVisible: break
        lVisible[-1].click(force=True)
        time.sleep(1.5)
        log("Removed a saved category chain; Remove links left: " + str(len(lVisible) - 1) + "; menus now: " + str(oModal.locator("select[name^=react-aui]").count()))
    log("Picker cleared; menus: " + str(oModal.locator("select[name^=react-aui]").count()) + "; " + pickerCount(oModal))
    return True


def sameName(sA, sB):
    """True when two category names are the same apart from case, spacing and 'and' against '&'."""
    def norm(sText): return re.sub(r"\s+", " ", sText.strip().lower().replace(" and ", " & "))
    return norm(sA) == norm(sB)


def nearestOption(sPart, lOptions):
    """The offered name that is sPart itself, apart from case, spacing and 'and' against '&'; '' when none. No other substitute is
    taken: on 5 October 2026 a containing name let 'Art' stand in for 'Arts & Photography' and 'Instruction & Reference' for
    'Reference', so a path landed in the wrong tree."""
    for sOption in lOptions:
        if sameName(sOption, sPart): return sOption.strip()
    return ""


def topMenus(oModal):
    """The indices of the picker's top-level menus, found by content: every menu whose options are the same list as the first menu's,
    which is always a top-level menu. KDP keeps the menus of saved and reset chains on the page, so counting from the last menu is
    not safe (5 October 2026)."""
    lSelects = oModal.locator("select[name^=react-aui]")
    lTops, lTopOptions = [], None
    for iIndex in range(lSelects.count()):
        try:
            lOptions = [t.strip() for t in lSelects.nth(iIndex).locator("option").all_inner_texts()]
        except Exception:
            continue
        if lTopOptions is None: lTopOptions = lOptions
        if lOptions == lTopOptions: lTops.append(iIndex)
    return lTops


def selectedText(oSelect):
    try:
        return (oSelect.evaluate("o => o.selectedIndex >= 0 ? o.options[o.selectedIndex].text : ''", timeout=5000) or "").strip()
    except Exception:
        return ""


def pickCategoryLevel(page, oModal, sPart):
    """Chooses sPart at the current level of the picker: a placement is a check box, the levels above it are drop-down menus.
    A menu is used only if it comes after the menu the last step was chosen in, so a name that also exists higher up (History at
    the top as well as under Mathematics, 4 October 2026) cannot be taken from the wrong level; after a pick the script waits for
    the next menu or the next set of placement boxes to draw. Returns the name chosen, the nearest offered one when sPart itself is
    not offered, or '' when nothing at this level fits."""
    dtEnd = datetime.datetime.now() + datetime.timedelta(seconds=15)
    while datetime.datetime.now() < dtEnd:
        oBox = levelBox(oModal, sPart) if dPicker.get("steps", 0) else None  # a path's first step is a top menu, never a box; an earlier chain's marked box with the same name stays visible until the picker is saved
        if oBox is not None:
            dPicker["steps"] = dPicker.get("steps", 0) + 1
            if not oBox.is_checked(): oBox.check(force=True)
            time.sleep(1)
            log("  marked placement " + sPart + (" (checked)" if oBox.is_checked() else " (NOT checked)"))
            dPicker["lastWasBox"] = oBox.is_checked()
            return sPart if oBox.is_checked() else ""
        lSelects = oModal.locator("select[name^=react-aui]")
        iFirst = dPicker["afterIndex"] + 1
        iLast = iFirst + 1 if dPicker.get("steps", 0) == 0 else lSelects.count()  # a path's first step is taken only in its top menu; later steps in any menu after the last pick
        for iIndex in range(iFirst, min(iLast, lSelects.count())):
            oSelect = lSelects.nth(iIndex)  # KDP's native menus can be hidden behind its styled drop-downs, so visibility is not required; version 29 skipped them and found nothing
            lOptions = [t.strip() for t in oSelect.locator("option").all_inner_texts()]
            sGot = nearestOption(sPart, lOptions)
            if not sGot: continue
            lBefore, iSelectsBefore = boxNames(oModal), lSelects.count()
            lNextBefore = [t.strip() for t in lSelects.nth(iIndex + 1).locator("option").all_inner_texts()] if iIndex + 1 < iSelectsBefore else []
            try:
                oSelect.select_option(label=sGot, force=True, timeout=5000)
            except Exception as oError:
                log("  select_option raised " + str(oError)[:100] + "; setting the value by script")
            if not sameName(selectedText(oSelect), sGot):
                oSelect.evaluate("(o, s) => { for (const opt of o.options) if (opt.text.trim().toLowerCase() === s.toLowerCase()) { o.value = opt.value; o.dispatchEvent(new Event('change', {bubbles: true})); } }", sGot)
                time.sleep(1)
            if not sameName(selectedText(oSelect), sGot):
                log("  menu " + str(iIndex + 1) + " did not take " + sGot + "; it shows '" + selectedText(oSelect) + "'")
                continue
            dPicker["afterIndex"] = iIndex
            dPicker["lastWasBox"], dPicker["steps"] = False, dPicker.get("steps", 0) + 1
            log("  picked " + sGot + " in menu " + str(iIndex + 1) + " of " + str(iSelectsBefore))
            for iTick in range(20):  # up to 10 seconds for the next menu or the placement boxes below it to draw
                time.sleep(0.5)
                lNow = oModal.locator("select[name^=react-aui]")
                lNextNow = [t.strip() for t in lNow.nth(iIndex + 1).locator("option").all_inner_texts()] if iIndex + 1 < lNow.count() else []
                if lNextNow and lNextNow != lNextBefore: break
                if boxNames(oModal) != lBefore: break
            time.sleep(1)
            return sGot
        time.sleep(1)
    lPlacements = [n for n in offeredPlacements(oModal) if n]
    sNear = nearestOption(sPart, lPlacements)
    if sNear:
        oBox = levelBox(oModal, sNear)
        oBox.check(force=True)
        time.sleep(1)
        log("  '" + sPart + "' is not offered; marked the nearest placement " + sNear + (" (checked)" if oBox.is_checked() else " (NOT checked)"))
        dPicker["lastWasBox"] = oBox.is_checked()
        return sNear if oBox.is_checked() else ""
    lSelects = oModal.locator("select[name^=react-aui]")
    lMenus = ["; ".join(t.strip() for t in lSelects.nth(i).locator("option").all_inner_texts()) for i in range(dPicker["afterIndex"] + 1, lSelects.count())]
    log("  '" + sPart + "' is not offered. Menus after the last pick: " + " || ".join(lMenus)[:600] + ". Placements: " + "; ".join(lPlacements)[:300])
    return ""


def fillDetails(page):
    say("Details tab.")
    d = dAnswers
    lName = d["author"].split()
    sFirst, sLast = " ".join(lName[:-1]), lName[-1]
    if not ask("Permanent answers: language " + d["language"] + "; title " + d["title"] + "; subtitle " + d["subtitle"] + "; edition " + d["editionNumber"] + "; author " + d["author"] + ". KDP never lets these change after publishing. Use them?"):
        say("Stopped at your request before entering the permanent fields.")
        return False
    page.wait_for_load_state("domcontentloaded")
    time.sleep(3)
    say("Recording the page's controls in the log, then filling. Each group of fields is announced here.")
    dumpControls(page, "details, before filling")
    say("Language, title, subtitle, edition, author.")
    setNativeSelect(page, "Language", "#data-language-native", d["language"])
    fillText(page, "Title", ["#data-title"], d["title"])
    fillText(page, "Subtitle", ["#data-subtitle"], d["subtitle"])
    fillText(page, "Edition number", ["#data-edition-number"], d["editionNumber"])
    fillText(page, "Author first name", ["#data-primary-author-first-name"], sFirst)
    fillText(page, "Author last name", ["#data-primary-author-last-name"], sLast)
    if page.locator("#edit_series_description").count() and page.locator("#edit_series_description").first.is_visible():
        unresolved("Series", "the draft is part of a series, but the answers file says it stands alone; remove it from the series in the browser window")
    else:
        log("Series: none, as the answers file says")
    say("Description.")
    fillDescription(page)
    say("Publishing rights, adult content, marketplace.")
    clickRadio(page, "Publishing rights", ["#non-public-domain" if d["publishingRights"].lower().startswith("i own") else "#public-domain"])
    clickRadio(page, "Adult content: " + d["sexuallyExplicit"], ["input[name='data[is_adult_content]-radio'][value=" + ("true" if d["sexuallyExplicit"].strip().lower() == "yes" else "false") + "]"])
    # On a published book KDP renders each of these selects twice (a live one and a disabled copy), so read through JavaScript, never a strict locator.
    for sAge in ["#data-reading-interest-age-start-input-native", "#data-reading-interest-age-end-input-native"]:
        sHeld = page.evaluate("(s) => { const l = Array.from(document.querySelectorAll(s)); const o = l.find(x => !x.disabled) || l[0]; return o ? (o.value || '') : ''; }", sAge)
        if sHeld.strip():
            unresolved("Reading age", "the draft has a reading age set (" + sHeld + "), but the answers file says to leave it blank; clear it in the browser window")
    log("Reading age: blank, as the answers file says") if not any(u.startswith("Reading age") for u in lUnresolved) else None
    setNativeSelect(page, "Primary marketplace", "select[name='data[digital][home_marketplace]']", "US" if d["primaryMarketplace"].lower() == "amazon.com" else d["primaryMarketplace"])
    lKeywords = (list(d["keywords"]) + [""] * 7)[:7]
    say(str(len(d["keywords"])) + " keyword" + ("" if len(d["keywords"]) == 1 else "s") + ".")
    for iIndex, sKeyword in enumerate(lKeywords):
        fillText(page, "Keyword " + str(iIndex + 1), ["#data-keywords-" + str(iIndex)], sKeyword)
    lHeld = [page.locator("#data-keywords-" + str(i)).first.input_value() for i in range(7)]
    log("Keyword boxes now hold: " + " | ".join(lHeld))
    if [k.strip() for k in lHeld] != [k.strip() for k in lKeywords]: unresolved("Keywords", "boxes hold " + " | ".join(lHeld))
    say("Categories, three paths. This takes about a minute.")
    chooseCategories(page)
    say("Release option, then Save as Draft.")
    if sBookStatus in ("Live", "In Review", "Publishing"):
        log("Release option: the book is already published (" + sBookStatus + "), so KDP no longer shows it; nothing to set")
    elif d.get("releaseOption", "Release now").lower().startswith("release now"):
        if not clickButton(page, "Release now", ["I am ready to release my book now"], False):
            log("Release option: not shown on this Details page; KDP shows it only for a book that has never been published, so nothing to set")
    else:
        unresolved("Release option", "the answers file asks for a pre-order, which this script does not set up")
    logMessages(page, "details filled")
    saveDraft(page)
    say("Details tab filled and saved as a draft." + ((" Items to check: " + str(len(lUnresolved))) if lUnresolved else ""))
    return True


def fileSha256(sPath):
    import hashlib
    oHash = hashlib.sha256()
    with open(sPath, "rb") as f:
        for bChunk in iter(lambda: f.read(1 << 20), b""): oHash.update(bChunk)
    return oHash.hexdigest()


def receiptPath():
    """The upload receipt lives in data\\, which is kept across sessions; logs\\ is emptied when its files are zipped and sent (moved from logs\\ on 4 October 2026)."""
    sNew, sOld = os.path.join(sProject, "data", "kdpSubmit-receipt.inix"), os.path.join(sProject, "logs", "kdpSubmit-receipt.inix")
    os.makedirs(os.path.dirname(sNew), exist_ok=True)
    if not os.path.exists(sNew) and os.path.exists(sOld):
        try:
            shutil.copy2(sOld, sNew)
            log("Receipt copied from logs to data: " + sNew)
        except Exception as oError:
            log("Receipt could not be copied to data: " + str(oError)[:100])
    return sNew


def readReceipt():
    """The receipt is an .inix file with one section per asset (manuscript, cover) holding file, sha256 and uploaded. A receipt in the older format is read too."""
    try:
        if os.path.exists(receiptPath()): return readInix(receiptPath())
        sOld = receiptPath()[:-5] + ".json"
        if os.path.exists(sOld):
            with open(sOld, encoding="utf-8-sig") as f: return json.load(f)
    except Exception as oError:
        log("Receipt could not be read: " + str(oError)[:120])
    return {}


def writeReceipt(dReceipt):
    os.makedirs(os.path.dirname(receiptPath()), exist_ok=True)
    return writeInix(receiptPath(), dReceipt)


def fileInputFor(page, sButtonId):
    """Returns the file input that belongs to the upload button with the given id, by walking up from the button, or None."""
    oHandle = page.evaluate_handle("""(sId) => {
        const oButton = document.getElementById(sId);
        if (!oButton) return null;
        let o = oButton;
        for (let i = 0; i < 10 && o; i++) {
            const oInput = o.querySelector("input[type=file]");
            if (oInput) return oInput;
            o = o.parentElement;
        }
        return null;
    }""", sButtonId)
    return oHandle.as_element()


def uploadFile(page, sWhat, sPath, sButtonId, sDonePattern):
    """Uploads one asset through its own section's file input and waits for KDP's message about that asset.
    sDonePattern is a regular expression that only this asset's success message matches."""
    if not os.path.exists(sPath): return unresolved(sWhat, "file missing: " + sPath)
    oInput = fileInputFor(page, sButtonId)
    if oInput is None: return unresolved(sWhat, "no file input found in the section of button #" + sButtonId)
    lBefore = pageMessages(page)
    try:
        oInput.set_input_files(sPath)
    except Exception as oError:
        return unresolved(sWhat, "upload failed: " + str(oError)[:200])
    sSha = fileSha256(sPath)
    log("UPLOADING " + sWhat + " from " + sPath + " (" + format(os.path.getsize(sPath), ",") + " bytes, sha256 " + sSha[:16] + "...)")
    say("Uploading the " + sWhat.lower() + ". KDP processing can take several minutes.")
    oDone, oError = re.compile(sDonePattern, re.I), re.compile(r"\b(error|errors|failed|not supported|could not|unable)\b", re.I)
    # Only what KDP says after this upload counts (7 October 2026, from MyBooks): a published book's Content tab already shows
    # messages about its old file -- "Missing Table of Contents", a recommendation, and "Well done! Your manuscript does not
    # have spelling errors", praise holding the word errors -- and reading those as a verdict on the new file stopped seven
    # uploads in their first second. Praise and recommendations are logged, never treated as problems; and done means KDP
    # names the file just sent, since the old file's "uploaded successfully" is on the page too.
    oFine = oPraise
    sSentName = os.path.basename(sPath).lower()
    setBefore = set(lBefore)
    bSeenChange = False
    # ONLY A NEW SUCCESS COUNTS (30 October 2026, from an audit by another AI). A success message already on the page,
    # about the file KDP held before, still matched, and when no success message quoted a file name any one was taken
    # as naming this file; with one unrelated new notice, the upload was taken as done and a receipt written for bytes
    # KDP had not acknowledged. Now a success message counts only if it appeared after this upload began, or came back
    # after the old one went away while KDP processed; and one that quotes a file name must quote this one. Without
    # such a message the upload stays unconfirmed, and the run says so.
    setDoneBefore = set(t for t in lBefore if oDone.search(t))
    bDoneCleared = False
    dtEnd = datetime.datetime.now() + datetime.timedelta(minutes=iProcessingMinutes)
    # NEVER SILENT WHILE KDP PROCESSES (26 October 2026): a manuscript can take minutes, and the author heard nothing but
    # the address bar. A short line every 30 seconds says the run is alive and what it waits for.
    dtWaitStart = datetime.datetime.now()
    iNextWord = 30
    keepFocusInPage(page)
    while datetime.datetime.now() < dtEnd:
        iWaited = int((datetime.datetime.now() - dtWaitStart).total_seconds())
        if iWaited >= iNextWord:
            say("Still processing the " + sWhat.lower() + " on KDP, " + (str(iWaited) + " seconds" if iWaited < 60 else str(round(iWaited / 60)) + " min") + ".")
            iNextWord += 30
        lTexts = pageMessages(page)
        if lTexts != lBefore: bSeenChange = True
        lMine = [t for t in lTexts if re.search(sWhat.split()[0], t, re.I) and t not in setBefore]
        if any(oError.search(t) and not oFine.search(t) for t in lMine):
            logMessages(page, sWhat + " problem")
            say("KDP reported a problem with the " + sWhat.lower() + ". The exact message is in the log.")
            return unresolved(sWhat, " | ".join(lMine)[:300])
        if setDoneBefore and not any(t in setDoneBefore for t in lTexts): bDoneCleared = True
        lFresh = [t for t in lTexts if oDone.search(t) and (bDoneCleared or t not in setDoneBefore)]
        lQuoted = [t for t in lFresh if re.search(r'"[^"]+\.[a-z0-9]{2,5}"', t)]
        bNamed = any(sSentName in t.lower() for t in lQuoted) if lQuoted else True
        if bSeenChange and lFresh and bNamed and not any("processing your file" in t.lower() for t in lMine):
            for t in [t for t in lTexts if t not in setBefore and re.match(r"(?i)we recommend|missing ", t)]: log("KDP RECOMMENDS (not a problem): " + t[:300])
            logMessages(page, sWhat + " done")
            say(sWhat + " uploaded and processed.")
            dReceipt = readReceipt()
            dReceipt[currentBook() + "." + sWhat.lower()] = {"file": os.path.basename(sPath), "sha256": sSha, "bytes": os.path.getsize(sPath), "uploaded": now(), "kdpMessage": lFresh[0][:200]}
            if sWhat.lower() == "manuscript": dReceipt[currentBook() + ".manuscript"]["sourcesSha"] = sourcesShaFor(sPath)
            writeReceipt(dReceipt)
            # THE REJECTION IS CLEARED ON KDP (12 November 2026): once KDP holds the book's good EPUB, its old rejected
            # EPUB has done its work; removed, so a later rebuild from the same sources is never taken for a new fix.
            sRejected = os.path.splitext(sPath)[0] + ".rejected.epub"
            if sWhat.lower() == "manuscript" and os.path.exists(sRejected):
                os.remove(sRejected)
                log("removed " + sRejected + ": KDP now holds the book's good EPUB")
            log("Receipt written for " + sWhat.lower() + " (a local record of what was sent, not a server-side check)")
            return True
        time.sleep(10)
    return unresolved(sWhat, "KDP did not confirm the " + sWhat.lower() + " within " + str(iProcessingMinutes) + " minutes")


def setSelectByWords(page, sWhat, oSelect, lWords):
    """Chooses the option of a (possibly hidden) native select whose text contains every word in lWords."""
    lOptions = [t.strip() for t in oSelect.locator("option").all_inner_texts()]
    lHits = [o for o in lOptions if all(w.lower() in o.lower() for w in lWords)]
    if not lHits:
        log("  options for " + sWhat + ": " + "; ".join(lOptions))
        return unresolved(sWhat, "no option containing " + " and ".join(lWords) + "; offered: " + "; ".join(lOptions)[:300])
    oSelect.evaluate("(o, s) => { for (const opt of o.options) if (opt.text.trim() === s) { o.value = opt.value; o.dispatchEvent(new Event('change', {bubbles: true})); } }", lHits[0])
    log("SELECTED " + sWhat + " = " + lHits[0])
    return True


def answerAiContent(page):
    """Answers KDP's AI-generated content section from the answers file: Yes, then the extent of text, images and translations."""
    dAi = dAnswers["aiContent"]
    if not clickAria(page, "AI-generated content used", "radio", "Yes"): return False
    time.sleep(2)
    dumpControls(page, "AI content section after Yes")
    lSelects = page.locator("select")
    def wordsFor(sAnswer):
        """Turns an answer such as 'Entire work, with extensive editing' into the words KDP's option must contain."""
        sLower = sAnswer.lower()
        lWords = []
        for sPhrase in ["none", "entire work", "some sections", "one or a few", "many"]:
            if sPhrase in sLower: lWords.append(sPhrase); break
        if "extensive" in sLower: lWords.append("extensive")
        elif "minimal" in sLower or "no editing" in sLower: lWords.append("minimal")
        return lWords or [sAnswer]
    dWanted = {"text": wordsFor(dAi["texts"]), "image": wordsFor(dAi["images"]), "translation": wordsFor(dAi["translations"])}
    log("AI extents wanted by the answers file: " + str(dWanted))
    dDone = {}
    for iIndex in range(lSelects.count()):
        oSelect = lSelects.nth(iIndex)
        sName = (oSelect.get_attribute("name") or "") + " " + (oSelect.get_attribute("id") or "")
        sLabel = oSelect.evaluate("o => { const r = o.closest('.a-row, .a-section, fieldset, div'); return r ? r.innerText.slice(0, 120) : ''; }")
        sKey = next((k for k in dWanted if k in (sName + " " + sLabel).lower()), "")
        if not sKey or sKey in dDone: continue
        dDone[sKey] = setSelectByWords(page, "AI " + sKey + " extent", oSelect, dWanted[sKey])
    for sKey in dWanted:
        if sKey not in dDone:
            lRadios = page.get_by_role("radio", name=re.compile(".*".join(re.escape(w) for w in dWanted[sKey]), re.I))
            if lRadios.count():
                lRadios.first.click()
                dDone[sKey] = True
                log("CHOSE AI " + sKey + " extent radio: " + " ".join(dWanted[sKey]))
            else:
                unresolved("AI " + sKey + " extent", "no menu or radio found for it; wanted " + " ".join(dWanted[sKey]))
    sTools = dAi["tools"]
    for sKind in ["texts", "images"]:
        lBoxes = page.get_by_label(re.compile("AI-generated " + sKind, re.I))
        iVisible = -1
        for iIndex in range(lBoxes.count()):
            if lBoxes.nth(iIndex).is_visible():
                iVisible = iIndex
                break
        if iVisible < 0:
            oAll = page.locator("input[type=text]")
            for iIndex in range(oAll.count()):
                sLabel = (oAll.nth(iIndex).get_attribute("aria-label") or oAll.nth(iIndex).get_attribute("placeholder") or "").lower()
                if "ai-generated " + sKind in sLabel and oAll.nth(iIndex).is_visible():
                    lBoxes, iVisible = oAll, iIndex
                    break
        if iVisible < 0:
            unresolved("AI tool for " + sKind, "no visible box asking which tool made the AI-generated " + sKind)
            continue
        oBox = lBoxes.nth(iVisible)
        if oBox.input_value().strip() == sTools:
            log("KEPT AI tool for " + sKind + " = " + sTools)
            continue
        oBox.click()
        oBox.fill(sTools)
        oBox.press("Tab")
        time.sleep(1)
        log("FILLED AI tool for " + sKind + " = " + sTools + " (box now holds '" + oBox.input_value() + "')")
    return True


def chooseAccessibilityRadio(page, sLabelStart):
    """Chooses the image-reading radio by the words its label starts with. Right after a new upload KDP re-renders these four
    radios and for a moment every one carries the value 'readable', so choosing by value picked 'I don't know' on 3 October 2026;
    the label is the only thing that tells them apart. Waits up to 30 seconds for four radios with four different values."""
    sScript = """(sStart) => {
        const l = Array.from(document.querySelectorAll("input[name='data[accessibility][image_reading]']"));
        const lValues = new Set(l.map(o => o.value));
        const fLabel = o => (o.labels && o.labels[0] ? o.labels[0].innerText : (o.closest("label") ? o.closest("label").innerText : "")).replace(/\\s+/g, " ").trim().toLowerCase();
        const oWant = l.find(o => fLabel(o).startsWith(sStart));
        return {count: l.length, distinct: lValues.size, found: !!oWant, checked: oWant ? oWant.checked : false, value: oWant ? oWant.value : "", labels: l.map(o => fLabel(o).slice(0, 40) + "=" + o.value + (o.checked ? " (checked)" : ""))};
    }"""
    dState = {}
    for iTick in range(30):
        dState = page.evaluate(sScript, sLabelStart)
        if dState["count"] >= 4 and dState["distinct"] >= 4 and dState["found"]: break
        time.sleep(1)
    if not dState.get("found"): return unresolved("Accessibility: informative images", "no radio labelled '" + sLabelStart + "...' among " + str(dState.get("labels")))
    if dState["checked"]:
        log("Accessibility: informative images already set (" + sLabelStart + "..., value " + dState["value"] + ")")
        return True
    page.evaluate("""(sStart) => {
        const l = Array.from(document.querySelectorAll("input[name='data[accessibility][image_reading]']"));
        const fLabel = o => (o.labels && o.labels[0] ? o.labels[0].innerText : (o.closest("label") ? o.closest("label").innerText : "")).replace(/\\s+/g, " ").trim().toLowerCase();
        const o = l.find(o => fLabel(o).startsWith(sStart));
        (o.labels && o.labels[0] ? o.labels[0] : o).click();
    }""", sLabelStart)
    time.sleep(1)
    dState = page.evaluate(sScript, sLabelStart)
    if dState["checked"]:
        log("CHOSE Accessibility: informative images = " + sLabelStart + "... (value " + dState["value"] + "); radios now " + str(dState["labels"]))
        return True
    return unresolved("Accessibility: informative images", "the radio '" + sLabelStart + "...' did not take; radios now " + str(dState["labels"]))


def uploadsDone(page):
    lTexts = pageMessages(page)
    sJoined = " | ".join(lTexts).lower()
    bManuscript = any("manuscript" in t.lower() and "uploaded successfully" in t.lower() for t in lTexts) and not any("manuscript" in t.lower() and "processing your file" in t.lower() for t in lTexts)
    bCover = any("cover uploaded successfully" in t.lower() for t in lTexts) and not any("cover" in t.lower() and "processing your file" in t.lower() for t in lTexts)
    return bManuscript, bCover, sJoined


def assetNeedsUpload(sKind, sPath, bKdpShowsIt):
    """Decides from the local receipt whether KDP already holds this exact file. --reupload forces both assets."""
    if "--reupload" in sys.argv:
        log(sKind + ": --reupload given; uploading again")
        return True
    if not bKdpShowsIt:
        log(sKind + ": KDP does not show it as uploaded and processed; uploading")
        return True
    dEntry = receiptEntry(readReceipt(), currentBook(), sKind.lower(), sPath)
    sSha = fileSha256(sPath)
    if dEntry.get("sha256") == sSha and dEntry.get("file") == os.path.basename(sPath):
        log(sKind + ": the receipt from " + str(dEntry.get("uploaded")) + " matches this file's sha256 " + sSha[:16] + "...; not uploading again")
        return False
    # The same sources, rebuilt: KDP already holds this book's text, so nothing is sent (3 November 2026).
    if sKind.lower() == "manuscript" and dEntry.get("sourcesSha") and dEntry.get("sourcesSha") == sourcesShaFor(sPath):
        log(sKind + ": the EPUB was rebuilt, but from the same sources as the upload of " + str(dEntry.get("uploaded")) + "; not uploading again")
        return False
    # A RECEIPT FROM BEFORE SOURCES WERE RECORDED (5 December 2026). Version 48 meant a book whose upload receipt has no
    # sources fingerprint to be recorded as it stands, with nothing uploaded -- its History says so -- but only the bare
    # kdpSubmit run did that; this step, which kdpUpdate uses, uploaded. A kdpUpdate run on 5 December then sent the
    # manuscript of every book whose receipt predated version 48, each into KDP's review. Now the step does what
    # version 48 said: KDP shows a manuscript, the receipt holds no sources to compare, so the sources are recorded and
    # nothing is sent. --reupload sends one on purpose.
    if sKind.lower() == "manuscript" and dEntry and not dEntry.get("sourcesSha"):
        dReceipt = readReceipt()
        sKey = currentBook() + ".manuscript"
        if not isinstance(dReceipt.get(sKey), dict): dReceipt[sKey] = dict(dEntry)   # an older shared entry becomes the book's own
        dReceipt[sKey]["sourcesSha"] = sourcesShaFor(sPath)
        dReceipt[sKey]["sourcesRecorded"] = now() + ", as it stood; no upload"
        writeReceipt(dReceipt)
        log(sKind + ": the receipt from " + str(dEntry.get("uploaded")) + " predates sources fingerprints; KDP shows a manuscript, so its sources are recorded as it stands and nothing is uploaded (--reupload sends it)")
        return False
    log(sKind + ": no receipt matching this file (receipt sha256 " + str(dEntry.get("sha256", ""))[:16] + ", file " + sSha[:16]
        + ("; its sources changed since the upload of " + str(dEntry.get("uploaded")) if dEntry.get("sourcesSha") else "") + "); uploading so KDP holds this exact version")
    return True


def waitForSteadyUrl(page, iQuietSeconds=4, iMaxSeconds=30):
    """Waits until the page's address has not changed for iQuietSeconds, up to iMaxSeconds, and returns the address.
    A LATE PRESS CARRIES ON (2 November 2026). A first Save and Continue on Details took effect over a minute late, after the
    second; KDP went to Content and, four seconds later, on to Pricing by itself. The script read Content, began the tab,
    met Pricing, and its own attempt to reopen Content collided with KDP's navigation, so a run that would have
    succeeded stopped. Acting only on a settled address lets KDP finish moving first."""
    sLast = page.url
    nSince = time.time()
    nStart = nSince
    while time.time() - nStart < iMaxSeconds:
        time.sleep(0.5)
        sNow = page.url
        if sNow != sLast:
            log("The address moved while settling: " + sLast + " to " + sNow)
            sLast = sNow
            nSince = time.time()
        elif time.time() - nSince >= iQuietSeconds:
            return sNow
    log("The address was still changing after " + str(iMaxSeconds) + " seconds; going on with " + sLast)
    return sLast


def onTab(page, sTab):
    """True once the browser shows the given setup tab, opening its address directly when it is elsewhere (the pricing tab, after the 6 October run's stray press), and waiting for the page to settle."""
    for iTry in range(2):
        try:
            page.wait_for_load_state("domcontentloaded", timeout=20000)
        except Exception as oError:
            log("Waiting for the " + sTab + " tab to load raised " + str(oError).splitlines()[0][:120])
        waitForSteadyUrl(page)
        if "/" + sTab in page.url and tabLooksReady(page, sTab): return True
        sTitleId = titleIdFrom(page.url)
        if iTry == 1 or not sTitleId: break
        sTarget = sTitleSetup + sTitleId + "/" + sTab
        log("Not on the " + sTab + " tab (URL " + page.url + "); opening it directly at " + sTarget)
        try:
            page.goto(sTarget)
        except Exception as oError:
            log("Opening the " + sTab + " tab raised " + str(oError).splitlines()[0][:160])
    return "/" + sTab in page.url and tabLooksReady(page, sTab)


def fillContent(page):
    say("Content tab.")
    d = dAnswers
    if not onTab(page, "content"): return unresolved("Content tab", "not on the Content page (URL " + page.url + ") and it could not be opened directly; nothing clicked there")
    dumpControls(page, "content, before filling")
    # AI ANSWERS KEPT NAME NO TOOLS (26 October 2026). With used = Keep -- every answers file that keeps KDP's AI
    # disclosure, the fourteen kdpSubmit made among them -- there is no tools answer, and this message, built even when
    # nobody is asked, read it anyway: every book's run of 25 October stopped here with KeyError 'tools'.
    dAiWords = d.get("aiContent", {})
    sAiWords = "AI-generated content kept as KDP holds it" if keepsAi(d) else ("AI-generated content " + str(dAiWords.get("used", "")) + " with the extents in the answers file, tool " + str(dAiWords.get("tools", "")))
    if not ask("Content tab: DRM " + d["drm"] + "; upload " + d["manuscriptFile"] + " and " + d["coverFile"] + " if KDP does not already hold them; " + sAiWords + "; accessibility answer from the answers file. Proceed?"):
        return unresolved("Content tab", "you chose not to proceed")
    bNoDrm = d["drm"].strip().lower().startswith("no")
    say("DRM: " + ("no, as the answers file says." if bNoDrm else "yes, as the answers file says."))
    setDrm(page, bNoDrm)
    bManuscript, bCover, sJoined = uploadsDone(page)
    log("Before uploading, KDP shows manuscript done: " + str(bManuscript) + ", cover done: " + str(bCover))
    sManuscript, sCover = os.path.join(sProject, d["manuscriptFile"]), os.path.join(sProject, d["coverFile"])
    if assetNeedsUpload("Manuscript", sManuscript, bManuscript and os.path.basename(d["manuscriptFile"]).lower() in sJoined):
        uploadFile(page, "Manuscript", sManuscript, "data-assets-interior-file-upload-browse-button-announce", r"manuscript .*uploaded successfully")
    else:
        say("The manuscript " + d["manuscriptFile"] + " is already uploaded and processed; not uploading it again.")
    if keepsCover(d):
        say("The cover: kept as KDP holds it, as the answers say.")
        if not bCover: unresolved("Cover", "the answers say to keep KDP's cover, but KDP shows no cover for this book")
    elif assetNeedsUpload("Cover", sCover, bCover):
        clickButton(page, "Upload a cover you already have", ["Upload a cover you already have"], False)
        uploadFile(page, "Cover", sCover, "data-assets-cover-file-upload-browse-button-announce", r"cover uploaded successfully")
    else:
        say("The cover is already uploaded; not uploading it again.")
    say("Waiting for KDP to finish processing the files.")
    dtEnd = datetime.datetime.now() + datetime.timedelta(minutes=iProcessingMinutes)
    while datetime.datetime.now() < dtEnd:
        bManuscript, bCover, sJoined = uploadsDone(page)
        if bManuscript and bCover: break
        time.sleep(10)
    logMessages(page, "after processing wait")
    if bManuscript and bCover:
        say("Processing finished.")
    else:
        unresolved("File processing", "KDP had not finished processing the " + ("manuscript" if not bManuscript else "cover") + " after " + str(iProcessingMinutes) + " minutes")
        say("Processing is still running; this blocks publishing until it finishes.")
    if keepsAi(d):
        say("AI-generated content: kept exactly as KDP holds it, as the answers say.")
        log("KEPT the AI-generated content section untouched (aiContent used = Keep)")
    else:
        say("AI-generated content: yes; text, images and translations as the answers file says.")
        answerAiContent(page)
    sAccess = str(d.get("accessibility", {}).get("imageReading", "All")).lower()
    sValue = "readable" if sAccess.startswith("all") else "partially_readable" if sAccess.startswith("some") else "not_readable" if sAccess.startswith("none") else "unknown"
    say("Accessibility: " + {"readable": "all informative images have alternative text.", "partially_readable": "some informative images have alternative text.", "not_readable": "no informative images have alternative text.", "unknown": "unknown."}[sValue])
    sLabelStart = {"readable": "all informative images", "partially_readable": "some informative images", "not_readable": "none of the informative images", "unknown": "i don't know"}[sValue]
    chooseAccessibilityRadio(page, sLabelStart)
    for sPart in ["navigation", "reading_order", "structure", "text_"]:
        oMore = page.locator("input[name^='data[accessibility]'][name*='" + sPart + "']")
        if oMore.count():
            log("Another accessibility question is on the page: " + sPart + "; its controls follow.")
            dumpControls(page, "accessibility " + sPart)
            unresolved("Accessibility question " + sPart, "answer it in the browser window: the EPUB is all text, navigable by headings, table of contents and landmarks, with a described cover")
    if page.locator("[role=checkbox]").count():
        # EVERY CONFIRMATION BOX (26 October 2026). KDP shows two "I confirm that my answers are accurate" boxes when a new
        # manuscript is uploaded -- one under the AI questions, one under accessibility -- and this marked only the first:
        # nine books of 26 October stopped with "Confirm your answers are accurate and check the box". confirmAnswers,
        # written for exactly this on 4 October, marks every unmarked one; it had never been called.
        if not confirmAnswers(page): log("No unmarked confirmation box was left to mark")
    else:
        log("No confirmation check box on the page this time (KDP shows it only after a new upload)")
    for sWhat, sSelector, sWanted in [("ISBN", "#data-digital-isbn", d.get("isbn", "")), ("Publisher", "#data-publisher", d.get("publisher", ""))]:
        sKeep = "" if sWanted.lower().startswith(("none", "leave blank", "blank")) else sWanted
        oField = page.locator(sSelector + ":not([disabled])").first if page.locator(sSelector + ":not([disabled])").count() else page.locator(sSelector).first
        if oField.count():
            sHeld = oField.input_value()
            if sHeld.strip() != sKeep.strip():
                oField.fill(sKeep)
                log("SET " + sWhat + " = '" + sKeep + "' (was '" + sHeld + "')")
            else:
                log("KEPT " + sWhat + " = '" + sHeld + "'")
    dumpControls(page, "content, after filling")
    logMessages(page, "content filled")
    saveDraft(page)
    say("Content tab filled and saved as a draft." + ((" Items to check: " + str(len(lUnresolved))) if lUnresolved else ""))
    return True


def marketplacePrices(lNamed):
    """(marketplace code, price) from (input name, value) pairs. THE INCLUSIVE PRICE FIELD ONLY (11 October 2026, from
    an audit of that day's log): every marketplace has a blank helper input whose name also holds "price", listed
    before the real price_vat_inclusive one, so the check read the blank and warned that every price was missing when
    each held its price. When price_vat_inclusive fields are present, only they are read; one code appears once."""
    lPairs = [(sName, sValue) for sName, sValue in lNamed if sName.endswith("[price_vat_inclusive]")] or list(lNamed)
    dSeen = {}
    for sName, sValue in lPairs:
        lParts = sName.split("][")
        sCode = lParts[3] if len(lParts) > 3 else sName
        if sCode not in dSeen or (not dSeen[sCode].strip() and (sValue or "").strip()): dSeen[sCode] = sValue or ""
    return list(dSeen.items())


def fillPricing(page):
    say("Pricing tab.")
    d = dAnswers
    if not onTab(page, "pricing"): return unresolved("Pricing tab", "not on the Pricing page (URL " + page.url + ") and it could not be opened directly; nothing clicked there")
    if keepsPricing(d):
        # Nothing is clicked: pressing All territories or the lending box would change a setting already right.
        dumpControls(page, "pricing, kept as KDP holds it")
        say("Pricing: kept exactly as KDP holds it, as the answers say; nothing on the tab was touched.")
        log("KEPT the Pricing tab untouched (keepPricing = Yes)")
        return True
    dumpControls(page, "pricing, before filling")
    if not ask("Pricing tab: KDP Select " + d["kdpSelect"] + "; territories " + d["territories"] + "; royalty " + d["royalty"] + "; US list price $" + str(d["priceUsd"]) + ". Proceed?"):
        return unresolved("Pricing tab", "you chose not to proceed")
    oSelect = page.locator("#data-is-select").first
    if d["kdpSelect"].lower().startswith("do not"):
        if oSelect.count() and oSelect.is_checked():
            oSelect.locator("xpath=ancestor::label[1]").first.click(force=True) if oSelect.locator("xpath=ancestor::label[1]").count() else oSelect.click(force=True)
            log("KDP Select box was marked; unmarked it (now " + str(oSelect.is_checked()) + ")")
        say("KDP Select: not enrolling, as the answers file says.")
    else:
        clickRadio(page, "KDP Select", ["#data-is-select"])
    bAll = d["territories"].lower().startswith("all")
    say("Territories: " + ("all." if bAll else "individual, as the answers file says.") + " Royalty " + d["royalty"] + " at $" + str(d["priceUsd"]) + ".")
    if bAll:
        clickButton(page, "All territories", ["All territories (worldwide rights)", "All territories"], True)
    else:
        unresolved("Territories", "the answers file asks for individual territories, which this script does not fill; choose them in the browser window")
    sRate = "70_PERCENT" if d["royalty"].strip().startswith("70") else "35_PERCENT"
    clickRadio(page, "Royalty plan " + d["royalty"], ["input[name='data[digital][royalty_rate]-radio'][value='" + sRate + "']"])  # the value must be quoted: 70_PERCENT starts with a digit, and an unquoted one crashed the 15:05 run on 3 October
    sPrice = "%.2f" % float(d["priceUsd"])
    fillText(page, "US list price", ["input[name='data[digital][channels][amazon][US][price_vat_inclusive]']"], sPrice)
    time.sleep(3)
    lOther = page.locator("input[name^='data[digital][channels][amazon]'][name*='price']")
    lHeld = marketplacePrices([(lOther.nth(i).get_attribute("name"), lOther.nth(i).input_value()) for i in range(lOther.count())])
    log("Marketplace prices now: " + "; ".join(sCode + "=" + (sValue or "blank") for sCode, sValue in lHeld))
    sUs = next((sValue for sCode, sValue in lHeld if sCode == "US"), "")
    if sUs.strip() not in (sPrice, sPrice.rstrip("0").rstrip(".")): unresolved("US list price", "box holds '" + sUs + "' instead of " + sPrice)
    lBlank = [sCode for sCode, sValue in lHeld if sCode != "US" and not sValue.strip()]
    if lBlank: log("Other marketplaces still blank after the US price: " + ", ".join(lBlank) + " (KDP normally converts them from the US price when saving)")
    clickLabel(page, "Kindle Book Lending", ["Allow lending", "Kindle Book Lending"], "checkbox") if page.get_by_text(re.compile("Book Lending", re.I)).count() else log("No Book Lending option seen")
    logMessages(page, "pricing filled")
    saveDraft(page)
    lAfter = marketplacePrices([(lOther.nth(i).get_attribute("name"), lOther.nth(i).input_value()) for i in range(lOther.count())])
    log("Marketplace prices after Save as Draft: " + "; ".join(sCode + "=" + (sValue or "blank") for sCode, sValue in lAfter))
    lStillBlank = [sCode for sCode, sValue in lAfter if not sValue.strip()]
    if lStillBlank: unresolved("Marketplace prices", "still blank after saving: " + ", ".join(lStillBlank))
    lTexts = pageMessages(page)
    lProblems = [t for t in lTexts if re.search(r"fix the highlighted|must be|required|invalid|between \$", t, re.I)]
    if lProblems: unresolved("Pricing tab", "KDP says: " + " | ".join(lProblems)[:300])
    say("Pricing tab filled and saved as a draft." + ((" Items to check: " + str(len(lUnresolved))) if lUnresolved else ""))
    return True


def finalReview(page):
    d = dAnswers
    say("Review of what the answers file asked for. Title: " + d["title"] + ". Subtitle: " + d.get("subtitle", "kept as KDP holds it") + ". Author: " + d.get("author", "kept as KDP holds it") + ".")
    if keepsDetails(d):
        say("Description, categories and keywords: kept as KDP holds them.")
    else:
        say("First sentence of the description: " + d["description"].split(".")[0] + ".")
        say("Categories: " + "; ".join(dCategoryFixes.get(sPath, sPath) for sPath in d["categories"]) + ".")
        say("Keywords: " + "; ".join(d["keywords"]) + ".")
    say("DRM: " + d["drm"] + ". " + ("Pricing: kept as KDP holds it." if keepsPricing(d) else "KDP Select: " + d["kdpSelect"] + ". Royalty: " + d["royalty"] + " at $" + str(d["priceUsd"]) + "."))
    lBlocking = [u for u in lUnresolved if u.split(":")[0].strip() in lBlockingNames]
    lAdvisory = [u for u in lUnresolved if u not in lBlocking]
    if lBlocking:
        say(str(len(lBlocking)) + " item" + ("" if len(lBlocking) == 1 else "s") + " stop" + ("s" if len(lBlocking) == 1 else "") + " publishing, because KDP refused it or a file did not upload:")
        for sItem in lBlocking: say("  - " + sItem)
        for sItem in lAdvisory: say("  - also to check: " + sItem)
        say("The draft is saved. Fix those in the browser window, which stays open, or send the log back for a script fix.")
        return "blocked"
    if lAdvisory:
        say(str(len(lAdvisory)) + " item" + ("" if len(lAdvisory) == 1 else "s") + " could not be confirmed, but KDP accepted every save, so publishing goes ahead. Check these afterwards:")
        for sItem in lAdvisory: say("  - " + sItem)
    if "--no-publish" in sys.argv:
        say("Everything is saved as a draft. Not publishing, because --no-publish was given.")
        return "draft"
    if "--ask" in sys.argv:
        sAnswer = askLine("Everything is saved as a draft. Publishing makes the book available for sale on Amazon, usually within 72 hours, and the title, subtitle, author and edition can no longer be changed. Type publish to press Publish Your Kindle eBook, or press Enter to keep the draft: ").strip().lower()
        log("PUBLISH PROMPT ANSWER: " + sAnswer)
        if sAnswer != "publish":
            say("Draft kept. Nothing was published.")
            return "draft"
    say("Everything is filled and saved. Pressing Publish Your Kindle eBook now, as instructed. For a new book this makes title, subtitle, author and edition permanent; for a published book it sends the update, which KDP usually makes live within 72 hours.")
    dumpControls(page, "pricing, before Publish")
    sBefore = page.url
    setBefore = set(pageMessages(page))
    if not clickButton(page, "Publish Your Kindle eBook", ["#save-and-publish-announce", "Publish Your Kindle eBook"]):
        say("The Publish button was not found. The draft is saved; nothing was submitted.")
        return "draft"
    time.sleep(5)
    for iTry in range(3):
        oConfirm = page.get_by_role("button", name=re.compile("^(Publish|Confirm|Yes, publish)$", re.I))
        if oConfirm.count() and oConfirm.first.is_visible():
            oConfirm.first.click()
            log("Confirmed a follow-up Publish dialog")
            time.sleep(5)
        else:
            break
    # ONLY WHAT KDP SAYS AFTER THE PRESS COUNTS (13 October 2026). The test searched the page's messages and its title
    # for words such as "publishing", and the title is "... | Amazon Kindle Direct Publishing": KDP's own name was taken
    # for its acknowledgement five seconds after the press, every time, and the run went straight to the Bookshelf.
    # Now an acknowledgement is a specific phrase in a message that was not on the page before Publish was pressed, or
    # KDP leaving the pricing page, as it does once it takes a publish. Anything else, for two minutes, is unknown.
    oAck = re.compile(r"congratulations|has been submitted|submitted for (publishing|review)|is publishing|in review|will be available|successfully published|being published", re.I)
    sOutcome, lTexts, sHow = "unknown", [], ""
    for iTry in range(24):
        lTexts = pageMessages(page)
        lNew = [t for t in lTexts if t not in setBefore]
        oSaid = oAck.search(" | ".join(lNew))
        if oSaid:
            sOutcome = "submitted"
            sHow = "KDP said: " + " | ".join(t for t in lNew if oAck.search(t))
            break
        # LEAVING THE PAGE IS A LEAD, NOT A RECEIPT (13 October 2026, audit MB-01): a sign-in page or any other page
        # also leaves pricing. A sign-in is unknown at once; any other move is confirmed below by the Bookshelf.
        if re.search(r"signin|/ap/|login", page.url, re.I):
            sHow = "KDP sent the browser to sign in, at " + page.url
            break
        if "/pricing" not in page.url and "kdp.amazon.com" in page.url:
            sOutcome = "left"
            sHow = "KDP left the pricing page for " + page.url
            break
        if any(re.search(r"fix the highlighted|invalid|must be|is required", t, re.I) and not re.search(r"possible spelling errors", t, re.I) for t in lNew):
            sOutcome = "rejected"
            break
        time.sleep(5)
    log("URL after Publish: " + page.url + "; outcome judged " + sOutcome + ("; " + sHow if sHow else "") + "; after " + str(iTry * 5 + 5) + " seconds")
    dumpControls(page, "after Publish")
    lTexts = logMessages(page, "after Publish")
    say("Page now: " + page.title() + ", at " + page.url)
    if sOutcome == "left":
        page.goto(sBookshelfUrl)
        time.sleep(5)
        sStatus = bookshelfStatus(page, "after publishing")
        if re.search(r"in review|publishing|live", sStatus, re.I):
            sOutcome, sHow = "submitted", sHow + ", and the Bookshelf shows the book as " + sStatus
        else:
            say("Pressed Publish and KDP left the pricing page, but gave no acknowledgement, and the Bookshelf shows the book as "
                + sStatus + ", so whether KDP took it is unknown. Check the Bookshelf before trying again.")
            log("PUBLISH OUTCOME: unknown; " + sHow + "; Bookshelf status " + sStatus)
            return "unknown"
    if sOutcome == "submitted":
        page.goto(sBookshelfUrl)
        time.sleep(5)
        sStatus = bookshelfStatus(page, "after publishing")
        say("Submitted. " + sHow + ". The Bookshelf now shows the book as: " + sStatus + ".")
        log("PUBLISH OUTCOME: submitted; Bookshelf status " + sStatus)
        if sStatus == "Draft":
            say("The Bookshelf still says Draft, so KDP may not have taken the submission; check it before running again.")
            return "unknown"
        if sStatus == "not shown":
            # KDP'S OWN ACKNOWLEDGEMENT NAMES THE STATUS (1.207.0). On 11 November 2026 the Bookshelf drew Blind Vibe
            # Coding's title before its status labels, so the label read empty, while the acknowledgement already said
            # "Live / Updates in review". The same rule reads it: Updates in review is In Review.
            sAck = sHow.lower()
            sFromAck = "In Review" if "updates in review" in sAck else next((w for w in ["In Review", "Publishing", "Live"] if w.lower() in sAck), "")
            if sFromAck:
                say("The Bookshelf's label was not drawn yet, but KDP's acknowledgement says the book is " + sFromAck + ".")
                log("PUBLISH STATUS from the acknowledgement: " + sFromAck)
            else:
                say("The Bookshelf's status label could not be read; the evidence that KDP took the submission is what is above: " + sHow + ". Check the Bookshelf to be sure.")
        return "submitted"
    if sOutcome == "rejected":
        say("KDP refused to publish. Its messages: " + " | ".join(lTexts)[:400])
        unresolved("Publish", "KDP refused: " + " | ".join(lTexts)[:300])
        return "draft"
    # THE BOOKSHELF IS ASKED (26 October 2026). Blind Vibe Coding's run of 24 October uploaded its manuscript, pressed
    # Publish, and saw no acknowledgement in two minutes, so it ended "outcome unknown" and left the checking to the
    # author. The Bookshelf says whether KDP took it: In Review or Publishing means it did.
    try:
        page.goto(sBookshelfUrl)
        page.wait_for_load_state("domcontentloaded")
        time.sleep(5)
        sAfter = bookshelfStatus(page, "after a silent Publish")
        log("PUBLISH: no acknowledgement on the page; Bookshelf now says " + sAfter)
        if sAfter in ("In Review", "Publishing"):
            say("KDP's page said nothing after Publish, but the Bookshelf shows the book as " + sAfter + ", so KDP took the submission.")
            log("PUBLISH OUTCOME: submitted, by the Bookshelf (" + sAfter + ")")
            return "submitted"
    except Exception as oError:
        log("PUBLISH: the Bookshelf could not be read after Publish: " + str(oError)[:160])
    say("Pressed Publish, but KDP showed neither an acknowledgement nor an error within two minutes, and the Bookshelf does not show it in review. Outcome unknown; check the Bookshelf before trying again.")
    if sHow: say("What happened instead: " + sHow + ".")
    log("PUBLISH OUTCOME: unknown" + ("; " + sHow if sHow else ""))
    return "unknown"


lFlags = ["--ask", "--book", "--chrome", "--copy-profile", "--create-new", "--inspect", "--list", "--no-publish", "--no-wait", "--reupload", "--start-at", "--stop-after", "--title-id", "--yes"]
# KDP's praise and advice, which can hold words such as "errors" but never refuse anything.
bShelfTitleFound = False  # set by bookshelfStatus: whether the Bookshelf listed the book's title at all
sUnconfirmedReason = "its last upload was not confirmed published"
oPraise = re.compile(r"^(well done|we recommend)|does not have|no (spelling )?errors", re.I)
dExit = {"submitted": 0, "draft": 5, "blocked": 5, "unknown": 6, "review": 7}  # 7: KDP is reviewing or publishing an earlier submission and locks the setup pages; a bare run waits and tries again
lBlockingNames = ["DRM", "Manuscript", "Cover", "Confirmation that the answers are accurate", "Save as Draft", "Save and Continue to content", "Save and Continue to pricing", "Pricing tab", "Publish"]  # only these stop Publish: a refused save, a failed upload, or the confirmation box; everything else is read out afterwards


def checkOptions():
    """Rejects unknown or misspelled options and impossible combinations before anything else happens."""
    lArgs = sys.argv[1:]
    iIndex = 0
    while iIndex < len(lArgs):
        sArg = lArgs[iIndex]
        if sArg not in lFlags: return "Unknown option " + sArg + ". Allowed: " + " ".join(lFlags)
        if sArg in ("--book", "--start-at", "--stop-after", "--title-id"):
            if iIndex + 1 >= len(lArgs) or lArgs[iIndex + 1].startswith("--"): return sArg + " needs a value"
            sValue = lArgs[iIndex + 1]
            if sArg == "--start-at" and sValue not in ("content", "pricing"): return "--start-at takes content or pricing"
            if sArg == "--stop-after" and sValue not in ("details", "content", "pricing"): return "--stop-after takes details, content or pricing"
            if sArg == "--title-id" and not re.fullmatch(r"[A-Z0-9]{10,16}", sValue): return "--title-id should look like ABCDE12345, ten to sixteen capital letters and digits"
            iIndex += 1
        iIndex += 1
    sStart, sStop = argValue("--start-at"), argValue("--stop-after")
    if sStart == "pricing" and sStop in ("details", "content"): return "--stop-after " + sStop + " comes before --start-at pricing"
    if sStart == "content" and sStop == "details": return "--stop-after details comes before --start-at content"
    return ""


def checkAnswers(d):
    """Makes sure the answers file holds every answer the script needs, with values it knows how to enter."""
    lProblems = []
    # A tab the answers keep as KDP holds it needs no answers of its own (12 October 2026).
    lDetails = [] if keepsDetails(d) else ["language", "title", "subtitle", "editionNumber", "author", "description", "publishingRights", "sexuallyExplicit", "primaryMarketplace", "categories", "keywords"]
    lPricing = [] if keepsPricing(d) else ["kdpSelect", "territories", "royalty", "priceUsd"]
    # title is needed even when the Details are kept: the Bookshelf row is found, and its status checked, by it.
    for sKey in sorted(set(lDetails + ["title"])) + ["manuscriptFile", "drm", "coverFile", "aiContent"] + lPricing:
        if sKey not in d: lProblems.append("missing " + sKey)
    if keepsDetails(d) and not str(d.get("kdpTitleId", "")).strip(): lProblems.append("keepDetails needs the book's kdpTitleId, since only a book already on KDP has details to keep")
    if lProblems: return lProblems
    if not keepsDetails(d): lProblems += checkDetailAnswers(d)
    if not d["drm"].strip().lower().startswith(("yes", "no")): lProblems.append("drm must start with Yes or No")
    return lProblems + checkRest(d)


def checkDetailAnswers(d):
    """The Details answers, checked only when the Details tab is to be filled."""
    lProblems = []
    if len(d["author"].split()) < 2: lProblems.append("author needs a first and last name")
    if not d["publishingRights"].lower().startswith("i own"): lProblems.append("publishingRights: only 'I own the copyright...' is supported")
    if d["sexuallyExplicit"].strip().lower() not in ("yes", "no"): lProblems.append("sexuallyExplicit must be Yes or No")
    if d["primaryMarketplace"].lower() not in ("amazon.com", "us"): lProblems.append("primaryMarketplace: only Amazon.com is supported")
    if len(d["categories"]) != 3: lProblems.append("categories must list exactly 3 paths")
    if not (1 <= len(d["keywords"]) <= 7): lProblems.append("keywords must list 1 to 7 phrases")
    return lProblems


def checkRest(d):
    """The AI-content and Pricing answers."""
    lProblems = []
    # KEEP (12 October 2026): a live book whose AI disclosure KDP already holds as it should be -- the music books name
    # their text tools and their image tool separately, which this script's single tools answer cannot -- says
    # used = Keep, and the section is left exactly as KDP has it.
    if not keepsAi(d):
        for sKey in ["used", "texts", "images", "translations", "tools"]:
            if sKey not in d["aiContent"]: lProblems.append("aiContent." + sKey + " missing")
        if d["aiContent"].get("used", "").lower() != "yes": lProblems.append("aiContent.used: only Yes or Keep is supported by this script")
    if keepsPricing(d): return lProblems
    if not d["kdpSelect"].lower().startswith(("do not", "enroll")): lProblems.append("kdpSelect must start with 'Do not' or 'Enroll'")
    if not d["territories"].lower().startswith("all"): lProblems.append("territories: only 'All territories' is filled by this script")
    if not d["royalty"].strip().startswith(("35", "70")): lProblems.append("royalty must be 35% or 70%")
    try:
        fPrice = float(d["priceUsd"])
        if d["royalty"].strip().startswith("70") and not (2.99 <= fPrice <= 12.99): lProblems.append("priceUsd must be 2.99 to 12.99 for the 70% plan")
    except Exception:
        lProblems.append("priceUsd must be a number")
    return lProblems


def keepsDetails(d):
    """True when the answers keep the Details tab as KDP holds it (keepDetails = Yes): the run starts at Content."""
    return str(d.get("keepDetails", "")).strip().lower().startswith("y")


def keepsPricing(d):
    """True when the answers keep the Pricing tab as KDP holds it (keepPricing = Yes): nothing on it is touched."""
    return str(d.get("keepPricing", "")).strip().lower().startswith("y")


def keepsCover(d):
    """True when the answers say to keep the cover KDP already holds (coverFile = Keep KDP's cover)."""
    return str(d.get("coverFile", "")).strip().lower().startswith("keep")


def keepsAi(d):
    """True when the answers say to keep KDP's AI-generated content answers as they are (aiContent used = Keep)."""
    return str(d.get("aiContent", {}).get("used", "")).strip().lower().startswith("keep")


def finish(page, browser, sState, sNote):
    """Reports the run's outcome, keeps the browser open for checking, and returns the exit code for that state."""
    say(sNote + " Log: " + sLogPath)
    if sState == "submitted": say("Follow-ups: listen to the book's Amazon page when it goes live; add the book to your Amazon author page; with DRM off, download the published ebook and spot-check notes and links.")
    log("RUN OUTCOME: " + sState + " (exit code " + str(dExit.get(sState, 1)) + ")")
    # THE RUN MOVES ON BY ITSELF (25 October 2026): the browser stayed open after every book until Enter was pressed,
    # which stopped an unattended run after its first book. It is kept open for checking only when --inspect or --ask
    # asks for a person at the keyboard.
    if "--inspect" in sys.argv or "--ask" in sys.argv: pause("The browser window stays open so you can check anything. Close it yourself when done.")
    try:
        browser.close()
    except Exception as oError:
        log("Browser already closed: " + str(oError)[:80])
    return dExit.get(sState, 1)


def loadPlaywright():
    """Imports Playwright after the log is open, so a missing or broken installation leaves a useful log line."""
    global PlaywrightTimeout, sync_playwright
    try:
        from playwright.sync_api import TimeoutError as oTimeout, sync_playwright as fStart
        import playwright
        PlaywrightTimeout, sync_playwright = oTimeout, fStart
        log("Playwright " + str(getattr(playwright, "__version__", "version unknown")) + " imported from " + os.path.dirname(playwright.__file__))
        return True
    except Exception as oError:
        log("Playwright could not be imported: " + traceback.format_exc())
        say("The Playwright package is not usable: " + str(oError)[:160] + ". Run kdpSubmit.cmd again so it can install it, and send the log if that fails.")
        return False


def bookReady(sStem):
    """Is the book ready by its audit? buildBooks writes results\\<stem>-audit.md with a line "Ready to submit" when it
    is, and reads it back the same way. A book with no audit is not ready.

    READY IS CHECKED, NOT ASSUMED (26 October 2026). The run said "A book that is not ready is not submitted" but did
    not check: it listed Legacy of Mazrui, whose twelve pictures are still missing, and that book's own run went
    straight to KDP's Content tab, since its EPUB was current and only a rebuild was ever checked."""
    return not auditProblem(sStem, os.path.join(sProject, "results", sStem + ".epub"))


def auditProblem(sStem, sEpub, sInProject=None):
    """Why the book's audit does not approve sEpub, or "" when it does: the audit must say ready to submit and name
    this exact EPUB's fingerprint.

    ONE RULE FOR BOTH SUBMITTERS (30 October 2026, from an audit by another AI). kdpUpdate required the audited EPUB's
    exact fingerprint; kdpSubmit asked only for a line saying Ready to submit, so an EPUB replaced after its audit --
    damaged, or built from other sources -- passed. This is now the one check, here, and kdpUpdate calls it."""
    sAudit = os.path.join(sInProject or sProject, "results", sStem + "-audit.md")
    if not os.path.exists(sAudit): return "it has no audit; run scripts\\buildBooks.cmd"
    try: sText = open(sAudit, encoding="utf-8-sig", errors="replace").read()
    except OSError as oError: return "its audit could not be read: " + str(oError)
    if not re.search(r"(?m)^Ready to submit", sText): return "its audit does not say ready to submit; read results\\" + sStem + "-audit.htm"
    oSha = re.search(r"(?m)^- EPUB SHA-256: ([0-9a-f]{64})", sText)
    if not oSha: return "its audit names no EPUB fingerprint, as audits from before 8 October do not; run scripts\\buildBooks.cmd"
    if not os.path.exists(sEpub): return "it has no EPUB in results; run scripts\\buildBooks.cmd"
    if oSha.group(1) != fileSha256(sEpub): return "the EPUB in results is not the one its audit approved; run scripts\\buildBooks.cmd"
    return ""


def ensureEpub(sEpub):
    """Rebuilds the EPUB with build.py when it is missing or older than the manuscript and its build files, so the submission carries the latest text. Returns an empty string, or the reason the build failed."""
    sStem = os.path.splitext(os.path.basename(sEpub))[0]
    # A BOOK PUBLISHING PROJECT (configs\\books.inix, books\\<Book>\\) builds with buildBooks; an older project of one
    # book builds with its own build.py beside the manuscript.
    sBookDir = os.path.join(sProject, "books", sStem)
    if os.path.isfile(os.path.join(sProject, "configs", "books.inix")) and os.path.isdir(sBookDir):
        # EVERY FILE IN THE BOOK'S FOLDER (30 October 2026, from an audit by another AI): the list named the manuscript
        # and a few companions, so a changed picture or a .png cover did not make the EPUB stale. And readiness is the
        # audit's exact EPUB fingerprint, not its first line, so an EPUB replaced after its audit is not taken.
        lSources = [os.path.join(sRoot, sName) for sRoot, _, lNames in os.walk(sBookDir) for sName in lNames]
        bStale = not os.path.exists(sEpub) or any(os.path.getmtime(sPath) > os.path.getmtime(sEpub) for sPath in lSources)
        if not bStale:
            sProblem = auditProblem(sStem, sEpub)
            return "" if not sProblem else "the book is not ready: " + sProblem
        sBuild = os.path.join(sFolder, "buildBooks.py")
        if not os.path.exists(sBuild): return "the EPUB is out of date and scripts\\buildBooks.py is missing"
        say("Rebuilding " + sStem + " with buildBooks, since its sources are newer than its EPUB.")
        oResult = subprocess.run([sys.executable, sBuild, "--book", sStem], cwd=sProject, capture_output=True, text=True, encoding="utf-8", errors="replace")
        log("buildBooks exit " + str(oResult.returncode))
        for sLine in ((oResult.stdout or "") + (oResult.stderr or "")).strip().splitlines()[-40:]: log("  | " + sLine)
        if oResult.returncode != 0 or not os.path.exists(sEpub): return "buildBooks did not produce a ready EPUB; read its audit in results\\"
        sProblem = auditProblem(sStem, sEpub)
        if sProblem: return "the book is not ready: " + sProblem
        return ""
    lSources = [os.path.join(sProject, sStem + sExt) for sExt in (".md", ".yaml", ".bib", ".csl", ".jpg")] + [os.path.join(sProject, sName) for sName in ("book.css", "tocMarker.lua")]
    lSources = [sPath for sPath in lSources if os.path.exists(sPath)]
    if not lSources: return "no manuscript source found beside the project; expected " + sStem + ".md"
    bStale = not os.path.exists(sEpub) or any(os.path.getmtime(sPath) > os.path.getmtime(sEpub) for sPath in lSources)
    log("EPUB " + sEpub + (" is missing" if not os.path.exists(sEpub) else " is " + ("older than a source; rebuilding" if bStale else "newer than every source; kept")) + "; sources checked: " + ", ".join(os.path.basename(sPath) for sPath in lSources))
    if not bStale: return ""
    sBuild = os.path.join(sProject, "build.py")
    if not os.path.exists(sBuild): return "the EPUB is out of date and build.py is missing"
    say("Rebuilding the EPUB from " + sStem + ".md with build.py, since the manuscript is newer than the EPUB.")
    oResult = subprocess.run([sys.executable, sBuild], cwd=sProject, capture_output=True, text=True, encoding="utf-8", errors="replace")
    sOut = ((oResult.stdout or "") + (oResult.stderr or "")).strip()
    log("build.py exit " + str(oResult.returncode))
    for sLine in sOut.splitlines()[-40:]: log("  | " + sLine)
    if oResult.returncode != 0: return "build.py ended with exit code " + str(oResult.returncode) + "; see its log in logs\\"
    if not os.path.exists(sEpub): return "build.py finished but " + sEpub + " was not produced"
    log("EPUB rebuilt: " + format(os.path.getsize(sEpub), ",") + " bytes, sha256 " + fileSha256(sEpub)[:16])
    return ""


# MISSING METADATA IS FILLED IN WHEN FOUND (25 October 2026, the author's request: "unblock the kdpSubmit process by
# ensuring that missing metadata is replaced when discovered"). Two gaps stopped it. Fourteen of the 22 books had no
# answers file, and kdpSubmit follows only books that have one, so they were invisible to it. And its receipt knew one
# book, while data\\receipts\\<Book>.inix held kdpUpdate's record of every upload, file and fingerprint as KDP
# confirmed them, which it never read. Both are now taken from where they already are: the answers from KDP's own
# record of the book (data\\books\\<Book>.inix, read from its KDP pages by kdpReport), the receipt from kdpUpdate's.
# Nothing is sent because of either: the list of books to submit, and the author's Y, still come first.

def fillMissingAnswers():
    """Writes configs\\<Book>_KDP.inix for each book KDP holds that has none, in the same safe form as the others: KDP's
    details, cover, AI answers and pricing kept as KDP holds them, so a submission replaces only the manuscript with the
    EPUB buildBooks makes. The title id and DRM come from KDP's record; DRM cannot change after publishing. Returns the
    books given one."""
    lMade = []
    for sRecord in sorted(glob.glob(os.path.join(sProject, "data", "books", "*.inix"))):
        sBook = os.path.basename(sRecord)[:-5]
        sAnswers = os.path.join(sProject, "configs", sBook + "_KDP.inix")
        if os.path.exists(sAnswers): continue
        try: dRecord = readInix(sRecord)
        except Exception as oError:
            log(sBook + ": KDP's record could not be read, so no answers file was made: " + str(oError)[:120]); continue
        dKdp = dRecord.get("kdp", {})
        sTitleId, sStatus, sTitle = str(dKdp.get("titleId", "")).strip(), str(dKdp.get("status", "")).strip(), str(dKdp.get("title", "")).strip()
        if not sTitleId or not sStatus:
            log(sBook + ": KDP's record has no title id or status, so no answers file was made"); continue
        sDrmRead = " ".join(str(d.get("drm", "")) for d in dRecord.values() if isinstance(d, dict)).strip()
        sDrm = "No (do not apply DRM)" if re.search(r"\bNo\b", sDrmRead) else "Yes (apply DRM)"
        lLines = ["; " + sBook + "_KDP.inix -- kdpSubmit's answers for " + (sTitle or sBook) + ", a book " + sStatus.lower() + " on KDP.",
                  ";", "; MADE BY KDPSUBMIT on " + now() + " from KDP's own record of the book (data\\books\\" + sBook + ".inix, read",
                  "; " + str(dKdp.get("readOn", "")) + "), because the book had no answers file and kdpSubmit follows only books that have one.",
                  "; Like the others, it keeps the Details tab, the cover, the AI-generated content answers and the Pricing tab exactly",
                  "; as KDP holds them, so a submission replaces only the manuscript, with the EPUB buildBooks makes. DRM is as KDP",
                  "; read it (" + (sDrmRead[:60] or "not read") + "), since it cannot be changed after publishing. Edit any answer to change it.",
                  "", "[details]", "keepDetails = Yes", "kdpTitleId = " + sTitleId, "title = " + sTitle, "",
                  "[content]", "manuscriptFile = results/" + sBook + ".epub", "coverFile = Keep KDP's cover", "drm = " + sDrm, "",
                  "[aiContent]", "used = Keep", "", "[pricing]", "keepPricing = Yes", "",
                  "[status]", "prepared = " + now().split(" ")[0], "status = Made from KDP's record; every answer is kept as KDP holds it but the manuscript.", ""]
        with open(sAnswers, "w", encoding="utf-8-sig", newline="\r\n") as oOut: oOut.write("\n".join(lLines))
        log(sBook + ": answers file made from KDP's record: " + sAnswers)
        lMade.append(sBook)
    if lMade: say(str(len(lMade)) + (" book" if len(lMade) == 1 else " books") + " had no answers file, so " + ("one was" if len(lMade) == 1 else "each was") + " made from KDP's own record, keeping everything as KDP holds it but the manuscript: " + ", ".join(lMade) + ".")
    return lMade


def bookReceipt(sBook):
    """kdpUpdate's record of a book's uploads, data\\receipts\\<Book>.inix: its [manuscript] and [cover] sections give the
    file and fingerprint KDP confirmed. {} when there is none."""
    sPath = os.path.join(sProject, "data", "receipts", sBook + ".inix")
    if not os.path.exists(sPath): return {}
    try: return readInix(sPath)
    except Exception as oError:
        log(sBook + ": kdpUpdate's receipt could not be read: " + str(oError)[:120])
        return {}


def answersSha(sBook):
    sPath = os.path.join(sProject, "configs", sBook + "_KDP.inix")
    return fileSha256(sPath) if os.path.exists(sPath) else ""


def submitChanged(lBooks):
    """Builds every book whose sources changed (buildBooks keeps the unchanged), then submits, one after another, each
    book whose manuscript, cover or answers differ from its receipt. Each submission is this script run with --book, the
    path every single-book submission takes. Returns 0 when nothing failed."""
    for sOption in ("--title-id", "--start-at", "--stop-after"):
        if sOption in sys.argv and len(lBooks) != 1:
            say(sOption + " applies to one book; name it with --book. Nothing was done.")
            return 2
    if not lBooks:
        say("No book has an answers file in " + os.path.join(sProject, "configs") + ", so there is nothing to submit.")
        return 0
    say("Building any book whose sources changed.")
    sBuild = os.path.join(sFolder, "buildBooks.py")
    oBuild = subprocess.run([sys.executable, sBuild], cwd=sProject)
    log("buildBooks exit code " + str(oBuild.returncode))
    # NOT READY IS NOT A FAILURE (13 October 2026). buildBooks exits 1 when any book is not ready -- a missing cover is
    # now enough -- and that stopped every submission, even of a finished book. Only a failed build (2 or more) stops
    # here; each book is built again on its own when submitted, and must come back ready.
    if oBuild.returncode >= 2:
        say("The build failed (exit code " + str(oBuild.returncode) + "), so nothing was submitted. Its log says why.")
        return oBuild.returncode
    if oBuild.returncode == 1:
        say("Some books are not ready; results\\Audit_Summary.htm says why. A book that is not ready is not submitted.")
    dReceipt = readReceipt()
    lDue, lSame, lNew, lBaselined = [], [], [], []
    bBaseline = False
    bAdopted = False
    lNotReady = []
    for sBook in lBooks:
        d = answersFromInix(readInix(os.path.join(sProject, "configs", sBook + "_KDP.inix")))
        lReasons = []
        sStem = os.path.splitext(os.path.basename(str(d.get("manuscriptFile", ""))))[0] or sBook
        if not bookReady(sStem):
            log(sBook + ": not ready by its audit, so it is not submitted")
            lNotReady.append(sBook)
            continue
        sManuscript = os.path.join(sProject, str(d.get("manuscriptFile", "")))
        if adoptUnconfirmed(dReceipt, sBook): bBaseline = True  # written below, like a baseline
        dManuscript = receiptEntry(dReceipt, sBook, "manuscript", sManuscript)
        # A RECEIPT FROM KDPUPDATE (25 October 2026): its record of what KDP confirmed is adopted into this receipt, with
        # where it came from, so it is filled in once and followed from then on.
        if not dManuscript:
            dKept = bookReceipt(sBook)
            for sKind in ("manuscript", "cover"):
                dFound = dKept.get(sKind, {})
                if dFound.get("sha256") and not receiptEntry(dReceipt, sBook, sKind, ""):
                    dReceipt[sBook + "." + sKind] = {"file": dFound.get("file", ""), "sha256": dFound.get("sha256", ""), "uploaded": dFound.get("uploaded", ""),
                                                      "from": "kdpUpdate's receipt, data\\receipts\\" + sBook + ".inix"}
                    bAdopted = True
                    log(sBook + ": " + sKind + " receipt adopted from data\\receipts\\" + sBook + ".inix (uploaded " + str(dFound.get("uploaded", "")) + ")")
            dManuscript = receiptEntry(dReceipt, sBook, "manuscript", sManuscript)
        # ON KDP, BUT NO RECORD OF ITS FILE: KDP's own record says the book is there, so it is offered for submission --
        # behind the same list and the same Y as every other -- rather than left out because no receipt names its file.
        if not dManuscript:
            dKdp = readInix(os.path.join(sProject, "data", "books", sBook + ".inix")).get("kdp", {}) if os.path.exists(os.path.join(sProject, "data", "books", sBook + ".inix")) else {}
            if str(dKdp.get("status", "")).strip():
                log(sBook + ": no receipt names the file KDP holds; KDP shows the book " + str(dKdp.get("status", "")).strip() + ", so it is offered")
                lDue.append((sBook, ["no record of the manuscript KDP holds (KDP shows it " + str(dKdp.get("status", "")).strip() + ")"]))
                continue
            log(sBook + ": no receipt and no KDP record, so it is not submitted automatically")
            lNew.append(sBook)
            continue
        # The answers' first record is a baseline: later edits are seen, and this run submits nothing because of it.
        if not receiptEntry(dReceipt, sBook, "answers", ""):
            dReceipt[sBook + ".answers"] = {"file": sBook + "_KDP.inix", "sha256": answersSha(sBook), "submitted": "baseline " + now()}
            bBaseline = True
            log(sBook + ": answers recorded as the baseline for later changes")
        if d.get("manuscriptFile") and os.path.exists(sManuscript):
            # BY ITS SOURCES, NOT ITS BYTES (3 November 2026). A receipt without a sources record gets one now: from this
            # very EPUB when KDP was given it, else as a baseline -- recorded, said, and not uploaded, since nothing says
            # the text changed; --book <Book> --reupload sends it on purpose.
            sSourcesNow = sourcesShaFor(sManuscript)
            if not dManuscript.get("sourcesSha"):
                dManuscript["sourcesSha"] = sSourcesNow
                dReceipt[sBook + ".manuscript"] = dManuscript
                bBaseline = True
                if dManuscript.get("sha256") == fileSha256(sManuscript): log(sBook + ": its sources recorded with the manuscript KDP was given")
                else:
                    log(sBook + ": no record of the sources behind its last upload, so they are recorded now as the baseline and nothing is uploaded for its manuscript")
                    lBaselined.append(sBook)
            elif dManuscript.get("sourcesSha") != sSourcesNow: lReasons.append("its sources changed")
            elif dManuscript.get("unconfirmed"): lReasons.append(sUnconfirmedReason)
            elif dManuscript.get("sha256") != fileSha256(sManuscript): log(sBook + ": its EPUB was rebuilt from the same sources; not a new manuscript")
        sCoverName = str(d.get("coverFile", ""))
        if sCoverName and not sCoverName.strip().lower().startswith("keep"):
            sCover = os.path.join(sProject, sCoverName)
            if os.path.exists(sCover) and receiptEntry(dReceipt, sBook, "cover", sCover).get("sha256") != fileSha256(sCover): lReasons.append("a new cover")
        if receiptEntry(dReceipt, sBook, "answers", "").get("sha256") != answersSha(sBook): lReasons.append("changed answers")
        # A CLEARED REJECTION IS A CHANGE (12 November 2026, his ruling: build_release submits without further manual
        # intervention, and no arguments for typical work). A book that is not ready is skipped before any baseline is
        # recorded, so the first ready run recorded the fixed sources as its starting point and sent nothing: Legacy
        # of Mazrui, fixed and ready, stayed unsubmitted. When the book's last build was rejected (its .rejected.epub
        # lies beside the EPUB, older than it) and KDP was never given this EPUB, the fix is the change, and it is sent.
        if not lReasons and d.get("manuscriptFile") and os.path.exists(sManuscript):
            sRejected = os.path.splitext(sManuscript)[0] + ".rejected.epub"
            if os.path.exists(sRejected) and os.path.getmtime(sRejected) < os.path.getmtime(sManuscript) \
                    and receiptEntry(dReceipt, sBook, "manuscript", sManuscript).get("sha256") != fileSha256(sManuscript):
                lReasons.append("it passes its audit now, after a rejected build")
                if sBook in lBaselined: lBaselined.remove(sBook)
        log(sBook + ": " + (", ".join(lReasons) if lReasons else "nothing changed since its last submission"))
        # A BASELINE IS NOT "NOTHING CHANGED" (12 November 2026). Legacy of Mazrui was fixed and built ready, yet the
        # console listed it with the unchanged books, while the log said kdpSubmit had only recorded a starting point.
        # Such a book is now named on its own line with the command that sends it.
        if lReasons: lDue.append((sBook, lReasons))
        elif sBook not in lBaselined: lSame.append((sBook, lReasons))
    if lBaselined: say(", ".join(lBaselined) + ": kdpSubmit had no record of what KDP was last given, so today's sources are now the starting point; the next change to " + ("it is" if len(lBaselined) == 1 else "any of them is") + " submitted.")
    if lNotReady: say(", ".join(lNotReady) + (": not ready, so not submitted; its audit in results says why." if len(lNotReady) == 1 else ": not ready, so not submitted; each one's audit in results says why."))
    if (bBaseline or bAdopted) and "--list" not in sys.argv: writeReceipt(dReceipt)  # --list changes nothing
    if bAdopted: say("Receipts kdpUpdate kept were adopted for the books kdpSubmit had none for, so each is followed from now on.")
    if lNew: say(", ".join(lNew) + ": neither a receipt nor KDP's own record says " + ("this book is" if len(lNew) == 1 else "these books are")
                 + " on KDP, so " + ("it is" if len(lNew) == 1 else "they are") + " not submitted; kdpReport reads KDP's records, after which kdpSubmit follows " + ("it." if len(lNew) == 1 else "them.")),
    if lSame: say(", ".join(b for b, _ in lSame) + ": nothing changed since " + ("its" if len(lSame) == 1 else "their") + " last submission, so " + ("it is" if len(lSame) == 1 else "they are") + " left as " + ("it is" if len(lSame) == 1 else "they are") + ".")
    if not lDue:
        say("Nothing to submit.")
        return 0
    # NO QUESTION BEFORE SUBMITTING (25 October 2026, the author's ruling: "no confirmation prompt in any of the MyBooks
    # scripts and no argument needed for typical functionality"). Running kdpSubmit is the author's say-so: it builds
    # what changed, then submits, one after another, every book whose manuscript, cover or answers differ from what KDP
    # was last given, and lists each with its reasons first, on the console and in the log. --yes is still accepted,
    # and changes nothing.
    if "--list" in sys.argv:
        say(str(len(lDue)) + (" book" if len(lDue) == 1 else " books") + " would be submitted:")
        for sBook, lReasons in lDue: say("  " + sBook + ": " + ", ".join(lReasons))
        say("Nothing was sent: --list only says what a run would do.")
        return 0
    say("Submitting " + str(len(lDue)) + (" book" if len(lDue) == 1 else " books") + ":")
    for sBook, lReasons in lDue: say("  " + sBook + ": " + ", ".join(lReasons))
    lFailed, lReview = [], []
    lPass = [s for s in sys.argv[1:] if s in ("--reupload", "--no-publish", "--ask", "--chrome", "--copy-profile")]
    for sBook, lReasons in lDue:
        say("Submitting " + sBook + ": " + ", ".join(lReasons) + ".")
        iCode = submitOne(sBook, lPass)
        if iCode == dExit["review"] and lReasons == [sUnconfirmedReason]:
            # A LOCK MEANS KDP TOOK IT (4 December 2026): a book submitted again only because its last Publish went
            # unanswered, and now locked for review, was taken by KDP after all; nothing is waited for.
            dReceipt = readReceipt()
            markPublished(dReceipt, sBook, "KDP's review lock found " + now() + ", so the unanswered Publish was taken")
            writeReceipt(dReceipt)
            say(sBook + ": KDP is reviewing it, so its last Publish was taken after all; nothing more to send.")
        elif iCode == dExit["review"]: lReview.append(sBook)
        elif iCode != 0: lFailed.append(sBook)
    lReview = waitForReviews(lReview, lPass, lFailed)
    noteReviews(lReview, [b for b, _ in lDue if b not in lReview and b not in lFailed])
    iDone = len(lDue) - len(lFailed) - len(lReview)
    say(str(iDone) + " of " + str(len(lDue)) + " submitted" + ("; still in KDP's review: " + ", ".join(lReview) + ", which the next run submits once KDP has finished" if lReview else "")
        + ("; not finished: " + ", ".join(lFailed) + ". Each book's log says why." if lFailed else "."))
    if lFailed: return 1
    return dExit["review"] if lReview else 0


def submitOne(sBook, lPass):
    """Submits one book by running this script with --book, records its answers on success, and returns the exit code."""
    sStart = now()
    oRun = subprocess.run([sys.executable, os.path.abspath(__file__), "--book", sBook] + lPass, cwd=os.getcwd())
    log(sBook + ": kdpSubmit --book exit code " + str(oRun.returncode))
    dReceipt = readReceipt()
    dManuscript = dReceipt.get(sBook + ".manuscript", {})
    if oRun.returncode == 0:
        dReceipt[sBook + ".answers"] = {"file": sBook + "_KDP.inix", "sha256": answersSha(sBook), "submitted": now()}
        if dManuscript: markPublished(dReceipt, sBook, "Publish confirmed " + now())
    elif oRun.returncode != dExit["review"] and dManuscript and str(dManuscript.get("uploaded", "")) >= sStart:
        # UPLOADED IS NOT SUBMITTED (4 December 2026). The receipt is written when KDP takes the file, before Publish;
        # on 3 December Blind Vibe Coding (Publish gave no answer) and Captivating Numbers (KDP stayed on its Content tab)
        # had their new EPUBs uploaded but not published, and the 17:07 run called both "nothing changed". Such an upload
        # is now marked unconfirmed, and the next bare run submits the book again.
        dManuscript["unconfirmed"] = "uploaded " + str(dManuscript.get("uploaded", "")) + ", run ended with exit code " + str(oRun.returncode)
        dReceipt[sBook + ".manuscript"] = dManuscript
        log(sBook + ": its manuscript was uploaded but Publish was not confirmed, so the next run submits it again")
    writeReceipt(dReceipt)
    return oRun.returncode


def markPublished(dReceipt, sBook, sHow):
    """Records that KDP took the book's last upload, clearing any unconfirmed mark."""
    dManuscript = dReceipt.get(sBook + ".manuscript", {})
    dManuscript.pop("unconfirmed", None)
    dManuscript["published"] = sHow
    dReceipt[sBook + ".manuscript"] = dManuscript


def adoptUnconfirmed(dReceipt, sBook):
    """THE UPLOADS OF 3 DECEMBER 2026, BEFORE VERSION 52 (4 December 2026). A manuscript receipt with neither a published
    nor an unconfirmed mark was written by an earlier version, which did not say whether Publish followed. The newest
    single-book log that uploaded this very file says: if its run did not end "submitted", the upload is marked
    unconfirmed, so it is submitted again; otherwise, or with no such log, it is marked published. Done once per book."""
    dManuscript = dReceipt.get(sBook + "." + "manuscript", {})
    if not dManuscript or "published" in dManuscript or "unconfirmed" in dManuscript or not dManuscript.get("sha256"): return False
    sFound = ""
    for sLog in sorted(glob.glob(os.path.join(sProject, "logs", logStem() + "-*.log")), reverse=True)[:200]:
        try:
            with open(sLog, encoding="utf-8-sig", errors="replace") as f: sText = f.read()
        except OSError: continue
        if not re.search(r"command line [^\n]*--book " + re.escape(sBook) + r"(\s|$)", sText, re.M): continue
        if "sha256 " + dManuscript["sha256"][:16] not in sText or "Receipt written for manuscript" not in sText: continue
        lOutcomes = re.findall(r"RUN OUTCOME: (\w+)", sText)
        sFound = lOutcomes[-1] if lOutcomes else "none"
        log(sBook + ": the upload of its current manuscript receipt is in " + sLog + ", whose run ended " + sFound)
        break
    if sFound and sFound != "submitted":
        dManuscript["unconfirmed"] = "uploaded " + str(dManuscript.get("uploaded", "")) + ", run ended " + sFound + " (read from its log)"
        dReceipt[sBook + ".manuscript"] = dManuscript
    else:
        markPublished(dReceipt, sBook, "assumed: recorded before version 52" + (", its run ended submitted" if sFound else ", no log of the upload"))
    return True


def noteReviews(lLocked, lCleared):
    """HOW LONG KDP HAS HELD EACH BOOK (2 November 2026, version 47). The receipt keeps, per book, when a review lock was
    first met, so every run can say how long it has lasted; Mastery in Popular Song met one run after run for days. KDP
    says reviews take up to 72 hours, so a lock older than that is reported as KDP waiting on something, most often an
    email asking a question, rather than as a review still running. A submitted book's note is removed."""
    dReceipt = readReceipt()
    bChanged = False
    for sBook in lCleared:
        if dReceipt.pop(sBook + ".review", None) is not None: bChanged = True
    for sBook in lLocked:
        dNote = dReceipt.get(sBook + ".review", {}) or {}
        if not dNote.get("since"):
            dReceipt[sBook + ".review"] = {"since": now()}
            bChanged = True
            continue
        try:
            nHours = (datetime.datetime.now() - datetime.datetime.strptime(str(dNote["since"])[:19], "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600
        except ValueError:
            log(sBook + ": the review note's time could not be read: " + repr(dNote.get("since")))
            continue
        log(sBook + ": locked by a KDP review since " + str(dNote["since"]) + ", " + str(int(nHours)) + " hours")
        if nHours > 72:
            say(sBook + ": KDP has held this book for " + str(int(nHours // 24)) + " days, longer than the 72 hours KDP gives for a review. KDP is most likely waiting on you: look for an email from KDP about this title, and read the title's line on the Bookshelf.")
    if bChanged: writeReceipt(dReceipt)
    return True


def reviewSettings():
    """How long a bare run waits for KDP's reviews and how often it tries: configs\\kdpSubmit.inix, section [review], keys
    waitHours and checkMinutes, 72 and 60 unless that file says otherwise (checkMinutes at least 15). waitHours = 0 turns the
    waiting off for good; --no-wait turns it off for one run."""
    iHours, iMinutes = 72, 60
    sPath = os.path.join(sProject, "configs", "kdpSubmit.inix")
    if os.path.exists(sPath):
        dReview = readInix(sPath).get("review", {})
        try:
            iHours = int(str(dReview.get("waitHours", iHours)).strip())
            iMinutes = max(15, int(str(dReview.get("checkMinutes", iMinutes)).strip()))
        except ValueError:
            log("configs\\kdpSubmit.inix [review] holds a value that is not a whole number; using 72 hours and 60 minutes")
            iHours, iMinutes = 72, 60
    if "--no-wait" in sys.argv: iHours = 0
    log("Review wait: up to " + str(iHours) + " hours, trying every " + str(iMinutes) + " minutes")
    return iHours, iMinutes


def waitForReviews(lReview, lPass, lFailed):
    """WAIT OUT KDP'S REVIEW (2 November 2026, version 47). KDP locks a book's setup pages while it reviews or publishes an
    earlier submission, usually for hours and at most 72. Blind Vibe Coding's revised EPUB sat unsent behind such a lock:
    each run stopped, and nothing reached KDP unless someone ran it again at the right time. Now a bare run keeps going,
    tries each locked book again every hour, says when the next try is, and submits the book as soon as KDP allows it.
    Edge opens for about a minute at each try. Control+C stops the waiting; the next run picks up from there.
    Returns the books still locked when the waiting ends; a book that fails for another reason joins lFailed."""
    iHours, iMinutes = reviewSettings()
    if not lReview or iHours <= 0: return lReview
    dtEnd = datetime.datetime.now() + datetime.timedelta(hours=iHours)
    say(", ".join(lReview) + ": KDP is still reviewing the last submission, so this run waits, trying again every " + str(iMinutes) + " minutes for up to " + str(iHours) + " hours, until " + dtEnd.strftime("%A %H:%M") + ". Edge opens for about a minute at each try. Control+C stops the waiting; the next run picks up from there.")
    try:
        while lReview and datetime.datetime.now() < dtEnd:
            dtNext = min(dtEnd, datetime.datetime.now() + datetime.timedelta(minutes=iMinutes))
            say("Waiting until " + dtNext.strftime("%H:%M") + ", " + str(iMinutes) + " minutes, before trying " + ", ".join(lReview) + " again.")
            while datetime.datetime.now() < dtNext: time.sleep(min(30, max(1, (dtNext - datetime.datetime.now()).total_seconds())))
            lStill = []
            for sBook in lReview:
                say("Trying " + sBook + " again.")
                iCode = submitOne(sBook, lPass)
                if iCode == dExit["review"]: lStill.append(sBook)
                elif iCode == 0: say(sBook + ": submitted.")
                else: lFailed.append(sBook)
            lReview = lStill
    except KeyboardInterrupt:
        say("Waiting stopped. Still in KDP's review: " + ", ".join(lReview) + ". Run kdpSubmit again later and it submits them.")
        log("Review wait stopped by Control+C")
    if lReview: log("Review wait ended at " + now() + "; still locked: " + ", ".join(lReview))
    return lReview


def main():
    global dAnswers, sLogPath
    os.makedirs(os.path.join(sProject, "logs"), exist_ok=True)
    sLogPath = os.path.join(sProject, "logs", logStem() + "-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".log")
    log("kdpSubmit.py started; " + sVersion + "; script " + os.path.abspath(__file__))
    print("kdpSubmit " + sVersion.split(":")[0])
    log("Python " + sys.version.split()[0] + " on " + platform.platform() + "; script folder " + sFolder + "; project folder " + sProject + "; command line " + " ".join(sys.argv))
    sBad = checkOptions()
    if sBad:
        say(sBad + ". Nothing was done.")
        return 2
    if not loadPlaywright(): return 2
    sStopAfter, sTitleId, sStartAt = argValue("--stop-after"), argValue("--title-id"), argValue("--start-at")
    # EVERY BOOK THAT CHANGED, NONE THAT DID NOT (13 October 2026). Version 39 made a run without --book do nothing
    # when several books were on file, after a bare run once opened the only book and republished it unasked. That
    # stopped the wrong book by stopping every book. Now a bare run builds what changed and submits only the books whose
    # own manuscript, cover or answers differ from what the receipt says KDP was last given; an unchanged book is
    # never opened. --book still submits that one book alone.
    fillMissingAnswers()
    lBooks = booksOnFile()
    if "--book" not in sys.argv:
        return submitChanged(lBooks)
    sAnswers = loadAnswers()
    if not sAnswers:
        say("Missing " + os.path.join(sProject, "configs", answersName()))
        return 2
    log("Answers loaded from " + sAnswers + "; prepared " + str(dAnswers.get("prepared")) + "; status: " + str(dAnswers.get("status")))
    lProblems = checkAnswers(dAnswers)
    if lProblems:
        say("The answers file cannot be used as it stands: " + "; ".join(lProblems) + ". Nothing was done.")
        return 2
    if keepsDetails(dAnswers) and sStartAt != "pricing":
        if sStartAt != "content": log("keepDetails = Yes: the Details tab is kept as KDP holds it, so the run starts at Content")
        sStartAt = "content"
        say("Details: kept exactly as KDP holds them, as the answers say; the run starts at the Content tab.")
    sBuildProblem = ensureEpub(os.path.join(sProject, dAnswers["manuscriptFile"]))
    if sBuildProblem:
        say("The EPUB could not be brought up to date: " + sBuildProblem + ". Nothing was sent to KDP.")
        return 2
    for sKey in ("manuscriptFile", "coverFile"):
        if sKey == "coverFile" and keepsCover(dAnswers):
            log("coverFile: keep the cover KDP already holds, as the answers say")
            continue
        sPath = os.path.join(sProject, dAnswers[sKey])
        log(sKey + " " + sPath + (" exists, " + format(os.path.getsize(sPath), ",") + " bytes, sha256 " + fileSha256(sPath)[:16] if os.path.exists(sPath) else " MISSING"))
        if not os.path.exists(sPath):
            say("Missing file " + dAnswers[sKey] + ". Run build.cmd first.")
            return 2
    bChrome = "--chrome" in sys.argv
    sLocal = os.environ.get("LOCALAPPDATA", sFolder)
    sSource = os.path.join(sLocal, "Google", "Chrome", "User Data") if bChrome else os.path.join(sLocal, "Microsoft", "Edge", "User Data")
    sProfile = os.path.join(sLocal, "KdpSubmit", "chromeProfile" if bChrome else "edgeProfile")
    closeLeftovers(sProfile)
    time.sleep(2)
    if "--copy-profile" in sys.argv:
        copyProfile(sSource, sProfile, "chrome.exe" if bChrome else "msedge.exe")
    elif os.path.isdir(sProfile):
        log("Keeping the automated browser profile from the last run at " + sProfile + "; its KDP sign-in is remembered")
    else:
        os.makedirs(sProfile, exist_ok=True)
        log("New automated browser profile at " + sProfile + "; KDP will ask for one sign-in, which is then remembered")
    with sync_playwright() as p:
        browser = p.chromium.launch_persistent_context(sProfile, channel="chrome" if bChrome else "msedge", headless=False, args=["--start-maximized"], viewport=None, accept_downloads=True, ignore_default_args=["--enable-automation"])
        log("Launched " + ("Google Chrome" if bChrome else "Microsoft Edge") + " with the automated profile")
        page = browser.pages[0] if browser.pages else browser.new_page()
        page.set_default_timeout(20000)
        watchBrowser(page)
        say("Opening KDP in " + ("Chrome" if bChrome else "Edge") + ". Leave that window alone while the book runs: the script fills and saves each tab itself and says here what it is waiting for.")
        if "--inspect" in sys.argv:
            page.goto(sBookshelfUrl)
            time.sleep(3)
            if not waitForSignIn(page): return 1
            pause("Inspect mode. In the browser window, move to the KDP page you want recorded, then come back here.")
            dumpControls(page, "inspect: " + page.url)
            logMessages(page, "inspect")
            say("Controls written to " + sLogPath)
            return 0
        if not sTitleId:
            sFound = findDraft(page)
            if sFound == "REVIEW": return finish(page, browser, "review", "KDP must finish its review before this book can be changed.")
            if sFound == "STOP": return finish(page, browser, "blocked", "Nothing was changed.") if sBookStatus or "bookshelf" in page.url else 1
            if sFound == "AMBIGUOUS": return finish(page, browser, "blocked", "More than one draft matches the title, so nothing was changed.")
            sTitleId = sFound
        if not sTitleId and "--create-new" not in sys.argv:
            return finish(page, browser, "blocked", "No draft of " + dAnswers["title"] + " was found and --create-new was not given, so no title was created.")
        if sTitleId and sStartAt:
            page.goto(sTitleSetup + sTitleId + "/" + sStartAt)
            log("Opened draft " + sTitleId + " at the " + sStartAt + " tab, as asked")
            if "signin" in page.url and not waitForSignIn(page): return 1
            if sStartAt == "content":
                fillContent(page)
                if sStopAfter == "content": return finish(page, browser, "draft" if not lUnresolved else "blocked", "Stopped after Content, as asked.")
                if not saveAndContinue(page, "pricing"):
                    finalReview(page)
                    return finish(page, browser, "blocked", "KDP would not leave the Content tab.")
            fillPricing(page)
            if sStopAfter == "pricing": return finish(page, browser, "draft" if not lUnresolved else "blocked", "Stopped after Pricing, as asked; nothing was published.")
            sState = finalReview(page)
            return finish(page, browser, sState, "Finished with outcome: " + sState + ".")
        if sTitleId:
            page.goto(sTitleSetup + sTitleId + "/details")
            log("Opened draft " + sTitleId)
        else:
            page.goto(sBookshelfUrl)
            time.sleep(2)
            clickButton(page, "Create new title", ["Create new title", "Create"])
            clickButton(page, "Create eBook", ["Create eBook", "Kindle eBook"], False)
            time.sleep(3)
            log("New title URL " + page.url + " (--create-new was given)")
        if "signin" in page.url and not waitForSignIn(page): return 1
        if not fillDetails(page): return finish(page, browser, "blocked", "Stopped on the Details tab.")
        if sStopAfter == "details": return finish(page, browser, "draft" if not lUnresolved else "blocked", "Stopped after Details, as asked. Draft saved.")
        if not saveAndContinue(page, "content"):
            finalReview(page)
            return finish(page, browser, "blocked", "KDP would not leave the Details tab.")
        fillContent(page)
        if sStopAfter == "content": return finish(page, browser, "draft" if not lUnresolved else "blocked", "Stopped after Content, as asked. Draft saved.")
        if not saveAndContinue(page, "pricing"):
            finalReview(page)
            return finish(page, browser, "blocked", "KDP would not leave the Content tab.")
        fillPricing(page)
        if sStopAfter == "pricing": return finish(page, browser, "draft" if not lUnresolved else "blocked", "Stopped after Pricing, as asked; nothing was published.")
        sState = finalReview(page)
        return finish(page, browser, sState, "Finished with outcome: " + sState + ".")
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except PlaywrightTimeout as oError:
        log("TIMEOUT: " + traceback.format_exc())
        say("A page did not respond in time: " + str(oError)[:200] + ". Details in the log.")
        sys.exit(3)
    except KeyboardInterrupt:
        say("Stopped by Control+C. The draft saved so far stays on KDP.")
        sys.exit(130)
    except SystemExit:
        raise
    except Exception as oError:
        log("CRASH: " + traceback.format_exc())
        # A WINDOW TOUCHED BY HAND (26 October 2026): pressing Save and Continue, F5 or closing the window while the script
        # works pulls the page out from under it, and Playwright reports the page closed. That is said plainly.
        if re.search(r"has been closed|Target page|Execution context was destroyed|navigation", str(oError), re.I):
            say("The KDP page changed or closed while the script was working on it -- a key or button pressed in the Edge window can do that. This book is not finished; the draft saved so far stays on KDP, and running kdpSubmit again picks it up.")
        else:
            say("The script hit an error: " + str(oError)[:200] + ". The full details are in the log; the draft saved so far stays on KDP.")
        sys.exit(4)
