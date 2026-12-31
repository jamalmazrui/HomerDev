r"""makeHarvester.py version 19

VERSION 21 (20 December 2026). CODEROAD. Jamal asked for a guide to CodeRoad, the Visual Studio Code extension that
plays interactive coding tutorials in the editor (freeCodeCamp uses it). Its documentation is a small Docusaurus site at
coderoad.github.io/docs, drawn on the server, so a plain request reads it.

VERSION 20 (20 December 2026). SKYDIVE AGAIN, ON MAC AND WINDOWS. OpenAI's article is now Using Skydive on Mac and
Windows, and on 20 December it answered an ordinary request rather than a check for a person. Its fence takes any name
after the article's number, so the renamed address is gathered too. Nothing works around a check: if one answers again,
the guide waits as before.

VERSION 19 (19 December 2026). INDEED FOR JOB SEEKERS. Jamal asked for help guides for job seekers, not employers.
Indeed's guide of July held 116 employer articles and 28 for job seekers. Indeed's Job Seeker Help Center, a Zendesk
at support.indeed.com, is gathered again on its own: its site map names every article, and only English (United
States) articles, sections and categories are inside the fence. Its employer help is a separate site, never entered.
Visual Studio Code, added in version 18, is taken back out: a guide to it has been in the collection since July.

VERSION 18 (19 December 2026). AI CODING HELPERS. Jamal forwarded a BITS Development thread about GitHub Copilot's
command-line tool, Copilot in Visual Studio Code and Claude Code. Claude Code already had a guide. GitHub Copilot comes
from docs.github.com/en/copilot, with GitHub's own accessibility guides for Copilot and VS Code beside it, and Visual
Studio Code from its documentation at code.visualstudio.com/docs. Both sites serve their pages whole, so no browser is
needed. Groups.io, where the thread was posted, is not gathered: its robots.txt says AI crawlers need a licence.

VERSION 17 (19 December 2026). THE ECHO'S RIVALS. Gemini for Home (Google's speakers and displays, from the Google Home
help centre, held to them by a subject gate), HomePod and Apple HomeView (Apple's user guides, drawn by Edge from their
contents pages).

VERSION 15 (16 December 2026). A WORD MANUAL KEEPS ITS KIND. The braille devices Jamal asked for that day (HumanWare's
line and the Monarch, Dot Pad, Blazie Technologies' BT Speak and BT Braille, and Orbit Research's line) publish their
user guides as Word files more than as web pages. A body that is a Word file (a zip holding word/document.xml) is now
saved as .docx, as a PDF is saved as .pdf, and no links are looked for inside it; the guide builder reads it through
the kit's Pandoc conversion. As with a PDF, the estate's fence decides which Word files come in.

VERSION 14 (16 December 2026). A RUN STOPPED FROM THE KEYBOARD SAYS SO. Jamal stopped Canva's harvest by hand while it
rested; the harvester caught the stop and exited 0, harvestQueue read that as finished, the guide was built from 396 of
about 950 pages, and the harvest folder was deleted as done. A keyboard stop now exits 130, which harvestQueue (version
12) leaves unfinished, so the next build resumes.

VERSION 13 (16 December 2026). A SITE THAT RATIONS PAGES IS NOT WAITED OUT. Canva's help centre gave 196 pages and then
answered 429, too many requests, at one page every one and a half seconds; at one page every six it gave 200 and then
429 again. Its ration is a count of pages, not a pace, and the rests of 2, 4 and 8 minutes only kept the run waiting,
quiet on the console, until it was stopped by hand. An estate may now name its own rests, "sRestMinutes": "" for none:
three refusals in a row then stop the run at once with exit 75, harvestQueue builds whatever else is ready, and the
next build resumes from the queue. Other estates keep "2, 4, 8", the default.

VERSION 12 (10 December 2026). THE CAP BOUNDS THE ESTATE. maxPages now counts the pages already on disk as well as
this run's, so a resumed run cannot gather another maxPages; Alpha Anywhere's cap drops to 3,200, just above the 3,050
pages its first run saved before it was stopped, since its search address was leading into the programming reference.

VERSION 11 (10 December 2026). ALPHA ANYWHERE'S ADDRESSES. Its documentation names pages with spaces in their paths
(pages/HowTo/Installation/Install Alpha Anywhere.xml), which Python refuses to request, and links most guides through
its own search address (documentation/index?search=guides desktop), whose search field the cleaner used to strip, leaving
an address that leads nowhere. Two changes. EVERY PATH IS PERCENT-ENCODED as it is cleaned: a space becomes %20 and any
other character an address may not carry is encoded, while one already encoded is left as it is, so addresses that
worked before are unchanged. AN ESTATE MAY KEEP QUERY FIELDS: "sKeepFields" is a pattern of field names the cleaner
keeps for that estate alone (Alpha Anywhere keeps "search"); every other estate keeps only the fields it kept before.

VERSION 10 (6 December 2026). THE EMACS RUN LOOKED HUNG A THIRD TIME. gnu.org has not answered Jamal's computer since
3 December. Each page cost some 80 seconds: Windows says at once that gnu.org's IPv6 address is on "an unreachable
network" (WinError 10051), then waits 21 seconds for its IPv4 address, which never answers, and that was tried three
times a page, with nothing said on the console. Jamal stopped it after three minutes, a minute before it would have
stopped itself. Two changes. NO ROUTE IS NOT RETRIED: an address that fails with no route to the host (10051, 10065,
or the same errors by their Linux names) is tried once, not three times, since a second try seconds later meets the
same wall; a run refused from the start now stops in about a minute and a quarter. THE CONSOLE SAYS SO: the first page
that gets no answer, in a run where nothing has answered yet, is said aloud with how many more pages will be tried
before the run stops. harvestQueue version 11 also stops asking a site that has refused two builds running.

VERSION 9 (4 December 2026). THREE GATHERINGS THAT STOPPED SHORT. LibreOffice Base gave 3 pages of some 150, because
help.libreoffice.org writes its links relative to a <base href="../../../"> and the harvester resolved them against
the page's own address, which put every link outside the fence; links are now resolved against the page's base when
it names one. Eurobraille's b.suite gave its 2 download pages but not the manual they offer, because the file's
address differs from its page only by ?wpdmdl=36189, a field cleanAddress dropped; that field is now kept (the
changing refresh= token beside it still goes). And the manual is a PDF, which was saved under a .html name; a file
whose bytes begin %PDF is now saved as .pdf, so the guide builder reads it as one.

VERSION 8 (4 December 2026). A SITE THAT NEVER ANSWERS IS A BLOCK, NOT A PAUSE. The next day gnu.org still refused
Jamal's computer outright ("a socket operation was attempted to an unreachable network") on every page, so the rests of
version 7 waited 2, 4 and 8 minutes for nothing, again and again, and the Emacs gathering held up the three guides
queued behind it. Now, when not one page has answered in a run, three pages in a row with no answer stop the run at
once, with no rest, and say the site seems to be refusing this computer; it exits 75, unfinished, and the next build
tries again (harvestQueue version 10 puts it after the new gatherings). Rests are still taken once a site has answered,
as a site that slows mid-run usually comes back.


VERSION 7 (3 December 2026). THE EMACS RUN LOOKED HUNG. gnu.org gave 350 pages in eight minutes and then stopped
answering ("unreachable network", "forcibly closed"); every later page spent three tries of some 22 seconds each, so
the run crawled at about a page a minute, quiet between progress lines, until it was stopped from the keyboard, and
its log then said "0 pages saved this run" though 475 were on disk. Three changes. A RUNNING COUNT: the pages saved
are counted as they are saved, so a run stopped from the keyboard reports them truly. A REST WHEN A SITE STOPS
ANSWERING: three pages in a row that get no answer at all start a rest of 2 minutes, then 4, then 8, each said on the
console with the time it ends; a page that answers ends the streak. If the site still gives nothing after the third
rest, the run stops itself, says so, and exits 75, which harvestQueue (version 9) reads as "not finished, the next
build resumes", so the rest of the estate is gathered later rather than lost. A HEARTBEAT: when a minute passes with
nothing on the console, one line says how many pages are saved and queued and what the last answer was. gnu.org's
own pace is also slowed, to 3 seconds a page.

VERSION 6 ALSO UNPACKS COMPRESSED ANSWERS (unpackBody): see that function for schema.org's seventeen lost pages.

VERSION 6 (1 December 2026). THE ECHO SHOW RUN LOOKED HUNG. It saved about 840 of Amazon's pages (258 MB, since every
Amazon page carries some 300 KB of script) and then went silent for fourteen minutes while it packed its own archive,
until it was stopped; the archive it left had every page but no closing directory, so the stall came after the last
page was packed and before the archive was closed. Under harvestQueue that archive was never wanted: harvestQueue
writes the trimmed archive, the one to upload, as soon as the harvester returns. So a harvester run by harvestQueue
(HOMER_HARVEST_QUEUE=1 in its environment) now leaves the archive to harvestQueue, and a harvester run by hand still
writes its own, saying as it goes how many files of how many are packed, and logging before and after it closes the
archive, so a stall is never silent and its log names the step.

VERSION 5 HISTORY:

VERSION 5 (22 November 2026, restored here on 23 November). Two ways round a closed door, both in the harvester every
block writes. A host that refuses Python's TLS handshake has the rest of its pages fetched by curl.exe, Windows' own,
since Chatter's Knowledge Base refused Python 3.14. And Edge, when it prints nothing, is tried each way known --
msedge.exe and a waiting new_msedge.exe, each with --headless=new and then --headless -- keeping the first that prints a
page, with what Edge said logged. This file's own copy of version 5 was rebuilt from the harvesters it wrote that day
(getChatterHelp, getOOrionHelp and getPiccyBotHelp), and regenerates all three byte for byte; only these opening notes
are written anew.

Writes a harvester: a standalone Python crawler for ONE product's help estate.

HOW TO USE IT. Add a block to the configuration list near the bottom of this
file — product name, script name, folder name, seed addresses, fence pattern,
optional subject gate — then run it. It writes get<Product>Help.py, and a .cmd
that runs it, into the folder you name: by default the scripts folder of the
collection in the current folder (C:\AppHelpGuides\scripts), else the current
folder. That script is what you hand to the person who will run it.

THE HOMER LAYOUT (version 2, 11 November 2026). A harvester in a collection's
scripts folder keeps everything where the Homer tree says it belongs:

    data\harvests\<Product>Help\   the saved pages and manifest.txt. They are
                                    kept between runs, because a run resumes
                                    over them and buildGuide reads them.
    results\<Product>Help.zip      the archive to upload: an output, which may
                                    be moved away; nothing reads it again.
    logs\<Collection>-get<Product>Help-yyyyMMdd-HHmmss.log
                                    one log per run, UTF-8 with a byte order
                                    mark and Windows line endings; a copy goes
                                    into the archive, so one upload carries both.

A harvester run from anywhere else (sent to somebody on its own) keeps all of
that beside itself, as Homer's logging convention says of a standalone script.

WHY A GENERATOR RATHER THAN ONE PARAMETERISED CRAWLER. Every harvester is a
single self-contained file needing nothing beyond the standard library, so it
can be sent to somebody, read, and run with no setup. The generator keeps the
crawling machinery in one place while each estate keeps its own fence, seeds
and ceiling.

WHAT EVERY GENERATED HARVESTER DOES: refuses addresses outside its fence,
refuses translated editions, sends a Referer naming the site's front page,
waits between requests, stops at a page ceiling, writes a debugging log in the
Homer place, saves each page with a manifest, and zips the folder at the end.

EDGE FOR A PAGE DRAWN BY SCRIPT (version 3, 14 November 2026). An estate whose
block says "sFetch": "edge" is fetched by Microsoft Edge rather than by Python:
Edge loads each page headless in a profile of its own, lets its script run for
"iBrowserWait" seconds (30 unless the block says otherwise), and prints the
finished page. Salesforce help centres need it -- OpenTable's articles arrived
only at thirty seconds, in September -- and Glassdoor is the first block to use
it. Such a run also refuses any page nine tenths the same as the first page it
saved: that is the site's scaffolding arriving without its article. Every other
block is fetched by Python as before.

THE FENCE FAULTS THAT HAVE COST RUNS are in references/fence-faults.md. Read
that before writing a new fence.
"""

import io, os, sys

sChassis = r'''"""
{sScriptName}

Gathers the {sProduct} help estate ({sSystem}).
Written by the HomerDev kit's makeHarvester. In a collection's scripts folder
it keeps the Homer layout:

    data\\harvests\\{sFolder}\\    the saved pages, and manifest.txt naming each
    results\\{sZipName}    the archive to upload, with this run's log inside
    logs\\<Collection>-<script>-yyyyMMdd-HHmmss.log    this run's detailed log

Run from anywhere else, it keeps the same three things beside itself.

Nothing is fetched twice: a page already saved is skipped, so the script
can be stopped and run again.
"""

import gzip, hashlib, html, http.client, io, json, logging, os, platform, re, shutil, socket, ssl, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request, zipfile, zlib

dDefaultHeaders = {{"Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
             "Accept-Encoding": "gzip, deflate",
             "Accept-Language": "en-US,en;q=0.9",
             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}}
iBrowserWait = {iBrowserWait}
iMaxPages = {iMaxPages}
iMaxRepeatLines = 25
iRetries = 3
lLanguageCodes = ["af", "am", "ar", "az", "be", "bg", "bn", "bs", "ca", "cs", "cy", "da", "de", "el", "es", "et",
                    "eu", "fa", "fi", "fr", "ga", "gl", "gu", "ha", "he", "hi", "hr", "hu", "hy", "id", "is", "it",
                    "ja", "ka", "kk", "km", "kn", "ko", "lo", "lt", "lv", "mk", "ml", "mn", "mr", "ms", "mt", "my",
                    "nb", "ne", "nl", "nn", "no", "pa", "pl", "pt", "ro", "ru", "si", "sk", "sl", "sq", "sr", "sv",
                    "sw", "ta", "te", "th", "tl", "tr", "uk", "ur", "uz", "vi", "zh", "zu"]
nDelay = {nDelay}
nTimeout = 30
sFetchMode = "{sFetch}"
sEdgePattern = r"{sEdgePattern}"
sKeepFields = r"{sKeepFields}"
sFolderName = "{sFolder}"
sProduct = "{sProduct}"
sSubjectPattern = r"{sSubjectPattern}"
sZipName = "{sZipName}"

g_dBrowser = {{"sProfile": "", "setFirstWords": None, "tWorking": None}}
g_dCurlHosts = {{}}
g_dPaths = {{"sLog": ""}}
g_dRepeatCounts = {{}}
g_dRun = {{"iSaved": 0, "bUnfinished": False, "nLastSaid": 0.0}}
g_dSeenFingerprints = {{}}


def logCapped(sKind, sMessage):
    """Logs a repeating kind of line up to a cap, then only tallies it."""
    iCount = g_dRepeatCounts.get(sKind, 0) + 1
    g_dRepeatCounts[sKind] = iCount
    if iCount <= iMaxRepeatLines: logging.info(sMessage)
    elif iCount == iMaxRepeatLines + 1: logging.info("further '%s' lines are tallied rather than written", sKind)
    return True


def hasControlCharacters(sUrl):
    """True when an address carries characters no address may contain. calibre's
    manual quotes a Kindle position marker that looks like a link, and the fetcher
    raised on it three times before giving up; now it is refused once, quietly."""
    return any(ord(sCharacter) < 32 or ord(sCharacter) == 127 for sCharacter in sUrl)


def edgePath():
    """Microsoft Edge's program, where Windows installs it, else on the PATH; "" when there is none."""
    for sBase in (os.environ.get("ProgramFiles(x86)", ""), os.environ.get("ProgramFiles", ""), os.environ.get("LOCALAPPDATA", "")):
        if not sBase: continue
        sPath = os.path.join(sBase, "Microsoft", "Edge", "Application", "msedge.exe")
        if os.path.isfile(sPath): return sPath
    return shutil.which("msedge") or ""


def edgePrograms():
    """The Edge programs to try, in order: msedge.exe, then new_msedge.exe beside it. While an update waits for every
    Edge window to close -- and HomerView keeps one open -- Edge leaves the new program as new_msedge.exe, and
    msedge.exe may hand a headless run on to it and exit at once, having printed nothing (22 November 2026)."""
    sEdge = edgePath()
    lFound = [sEdge] if sEdge else []
    if sEdge:
        sNew = os.path.join(os.path.dirname(sEdge), "new_msedge.exe")
        if os.path.isfile(sNew): lFound.append(sNew)
    return lFound


def runEdge(sProgram, sHeadless, sUrl, iLimit):
    """One headless Edge run; returns the finished process, or None when it could not run in time."""
    lCommand = [sProgram, sHeadless, "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                "--user-data-dir=" + g_dBrowser["sProfile"], "--virtual-time-budget=%d" % (iBrowserWait * 1000),
                "--dump-dom", sUrl]
    try:
        return subprocess.run(lCommand, capture_output=True, timeout=iLimit)
    except subprocess.TimeoutExpired:
        logging.warning("Edge (%s, %s) did not finish %s within %d seconds", os.path.basename(sProgram), sHeadless, sUrl, iLimit)
    except OSError as oError:
        logging.warning("Edge (%s) could not be started for %s: %s", sProgram, sUrl, oError)
    return None


def fetchWithEdge(sUrl):
    """Has Microsoft Edge load one page headless, let its script run for iBrowserWait seconds, and print the finished
    page. Edge runs in a profile of its own, made for this run, so it never touches the profile of an Edge already
    open. Returns what fetchAddress returns.

    WHEN EDGE PRINTS NOTHING (22 November 2026). OOrion's and PiccyBot's first runs had Edge exit 0 in a tenth of a
    second with nothing printed, for every page, and the log could not say why. Now what Edge wrote to its error
    stream is logged, and the run tries each way it knows -- msedge.exe and a waiting new_msedge.exe, each with
    --headless=new and then the older --headless -- and keeps the first that prints a page for the rest of the run."""
    lPrograms = edgePrograms()
    if not lPrograms:
        logCapped("no edge", "Microsoft Edge was not found, so this page could not be drawn: " + sUrl)
        return 0, b"", "", sUrl
    if not g_dBrowser["sProfile"]: g_dBrowser["sProfile"] = tempfile.mkdtemp(prefix="homerHarvest")
    iLimit = iBrowserWait + 90
    lWays = [g_dBrowser["tWorking"]] if g_dBrowser["tWorking"] else [(sProgram, sHeadless) for sProgram in lPrograms for sHeadless in ("--headless=new", "--headless")]
    for sProgram, sHeadless in lWays:
        logging.info("Edge (%s, %s): waiting up to %d seconds for %s", os.path.basename(sProgram), sHeadless, iLimit, sUrl)
        oRun = runEdge(sProgram, sHeadless, sUrl, iLimit)
        if oRun is None: continue
        logging.info("Edge: exit %d, %d bytes, for %s", oRun.returncode, len(oRun.stdout), sUrl)
        # A CRASH AFTER THE PAGE IS PRINTED (19 November 2026): headless Edge on Twitch's Salesforce pages exited 39 times
        # in 196 with 0xC0000005, an access violation as it shut down, after printing the whole page. A finished page --
        # one that closes its html element -- is kept whatever the exit code; the ready pattern still judges it.
        bFinished = b"</html>" in oRun.stdout[-4096:].lower()
        if oRun.returncode != 0 and bFinished: logCapped("edge crash after page", "Edge exited %d after printing the whole page, which is kept: %s" % (oRun.returncode, sUrl))
        if oRun.stdout.strip() and (oRun.returncode == 0 or bFinished):
            if not g_dBrowser["tWorking"]:
                g_dBrowser["tWorking"] = (sProgram, sHeadless)
                logging.info("Edge works as %s with %s; the rest of this run uses that", sProgram, sHeadless)
            return 200, oRun.stdout, "text/html", sUrl
        sSaid = (oRun.stderr + oRun.stdout).decode("utf-8", "replace").strip().replace("\r", " ").replace("\n", " | ")
        logCapped("edge printed nothing", "Edge (%s, %s) printed no page; it said: %s" % (os.path.basename(sProgram), sHeadless, sSaid[:600] or "nothing at all"))
    return 0, b"", "", sUrl


def fetchWithCurl(sUrl):
    """Fetches one address with Windows' own curl.exe, which speaks TLS through Windows itself, as Edge does.

    WHY (22 November 2026). Chatter's Knowledge Base answered every request from Python 3.14 with a TLS "internal
    error" alert, three times for each of eight addresses, while browsers read it. Python's OpenSSL offers key
    exchanges some servers refuse at the handshake; curl.exe in Windows uses Schannel. Once a host fails that way, the
    rest of the run sends it straight to curl. Returns what fetchAddress returns."""
    sCurl = shutil.which("curl.exe") or os.path.join(os.environ.get("SystemRoot", "C:/Windows"), "System32", "curl.exe")
    if not os.path.isfile(sCurl):
        logCapped("no curl", "curl.exe was not found, so this page could not be fetched another way: " + sUrl)
        return 0, b"", "", sUrl
    oParts = urllib.parse.urlsplit(sUrl)
    sOut = os.path.join(tempfile.gettempdir(), "homerHarvest-curl-%d.bin" % os.getpid())
    lCommand = [sCurl, "-sS", "-L", "--max-time", str(int(nTimeout)), "-A", dDefaultHeaders["User-Agent"],
                "-H", "Accept-Language: en-US,en;q=0.9", "-H", "Referer: " + oParts.scheme + "://" + oParts.netloc + "/",
                "-o", sOut, "-w", "%{{http_code}}|%{{content_type}}|%{{url_effective}}", sUrl]
    for iAttempt in range(1, iRetries + 1):
        try:
            oRun = subprocess.run(lCommand, capture_output=True, timeout=nTimeout + 30)
        except (subprocess.TimeoutExpired, OSError) as oError:
            logging.warning("curl attempt %d for %s failed: %s", iAttempt, sUrl, oError)
            time.sleep(nDelay * iAttempt)
            continue
        lAnswer = oRun.stdout.decode("utf-8", "replace").strip().split("|", 2)
        binBody = b""
        try:
            with open(sOut, "rb") as fHandle: binBody = fHandle.read()
            os.remove(sOut)
        except OSError:
            pass
        iStatus = int(lAnswer[0]) if lAnswer and lAnswer[0].isdigit() else 0
        logging.info("curl: exit %d, status %d, %d bytes, for %s", oRun.returncode, iStatus, len(binBody), sUrl)
        if oRun.returncode == 0 and iStatus:
            sType = lAnswer[1].split(";")[0].strip() if len(lAnswer) > 1 else ""
            sFinal = lAnswer[2] if len(lAnswer) > 2 and lAnswer[2] else sUrl
            return iStatus, binBody, sType, sFinal
        logging.warning("curl attempt %d for %s: %s", iAttempt, sUrl, oRun.stderr.decode("utf-8", "replace").strip()[:300])
        time.sleep(nDelay * iAttempt)
    return 0, b"", "", sUrl


def pageWords(binBody):
    """The distinct words a reader would hear on a page: its text without markup, script or style, lowercased."""
    sText = binBody.decode("utf-8", "replace")
    sText = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", sText)
    sText = html.unescape(re.sub(r"(?s)<[^>]+>", " ", sText)).lower()
    return set(re.findall(r"[a-z0-9']+", sText))


def isPersonCheck(binBody):
    """True for a page that asks the browser to prove a person is there: Cloudflare's "Just a moment..." challenge."""
    sHead = binBody[:6000].decode("utf-8", "replace")
    return bool(re.search(r"(?is)<title[^>]*>\s*(Just a moment|Attention Required|Checking your browser)", sHead)
                or "cf-challenge" in sHead or "challenge-platform" in sHead)


def sameAsFirst(sUrl, binBody):
    """True when a page drawn by Edge is nine tenths the same words as the first page this run saved: the site's
    scaffolding arrived without its article (OpenTable, September 2026). The first page is remembered, never refused."""
    setWords = pageWords(binBody)
    if g_dBrowser["setFirstWords"] is None:
        g_dBrowser["setFirstWords"] = setWords
        return False
    setFirst = g_dBrowser["setFirstWords"]
    if not setWords: return True
    nSame = len(setWords & setFirst) / float(max(len(setWords), len(setFirst)))
    if nSame > 0.9:
        logCapped("same as first", "%s is %d%% the same as the first page saved, so it is scaffolding without its article; refused" % (sUrl, int(nSame * 100)))
        return True
    return False


def unpackBody(binBody, sEncoding, sUrl):
    """A compressed answer, unpacked (version 6, 1 December 2026). Python's urllib does not undo gzip or deflate, so a
    server that compresses its answer handed the crawler bytes, not a page. schema.org's first gathering turned away 17
    of its 31 pages as "no title" pages of 87 to 1,079 "words" -- what compressed bytes look like when counted as text.
    Harvesters now ask for gzip or deflate only (never brotli, which the standard library cannot read) and unpack what
    comes, by its header or, failing that, by gzip's own opening bytes."""
    sEncoding = (sEncoding or "").lower()
    try:
        if "gzip" in sEncoding or binBody[:2] == b"\x1f\x8b": return gzip.decompress(binBody)
        if "deflate" in sEncoding:
            try: return zlib.decompress(binBody)
            except zlib.error: return zlib.decompress(binBody, -15)
    except Exception as oError:
        logging.warning("%s came compressed (%s) and could not be unpacked: %s", sUrl, sEncoding or "gzip bytes", oError)
    return binBody


def fetchAddress(sUrl):
    if hasControlCharacters(sUrl):
        logCapped("unfetchable address", "refused: it carries control characters")
        return 0, b"", "", sUrl
    if sFetchMode == "edge": return fetchWithEdge(sUrl)
    # SOME PAGES BY EDGE, THE REST BY PYTHON (5 December 2026). Dolphin's manuals page draws its list of manuals with
    # script, while the manuals themselves are PDF files that Edge would show in its viewer rather than hand over. An
    # estate's sEdgePattern names the pages Edge draws; every other address, the files among them, is fetched as before.
    if sEdgePattern and re.search(sEdgePattern, sUrl, re.I): return fetchWithEdge(sUrl)
    """Fetches one address, returning status, body bytes, content type and the final address."""
    if urllib.parse.urlsplit(sUrl).netloc.lower() in g_dCurlHosts: return fetchWithCurl(sUrl)
    for iAttempt in range(1, iRetries + 1):
        try:
            # Send a Referer naming the site's own front page. A browser always
            # sends one when following a link, and some defended sites answer 404
            # to a request that carries none — Rolling Stone's FAQ answered a
            # probe and then refused the harvester minutes later.
            dHeaders = dict(dDefaultHeaders)
            oParts = urllib.parse.urlsplit(sUrl)
            dHeaders["Referer"] = oParts.scheme + "://" + oParts.netloc + "/"
            oRequest = urllib.request.Request(sUrl, headers=dHeaders)
            with urllib.request.urlopen(oRequest, timeout=nTimeout) as oResponse:
                binBody = unpackBody(oResponse.read(), oResponse.headers.get("Content-Encoding", ""), sUrl)
                return oResponse.status, binBody, oResponse.headers.get_content_type(), oResponse.geturl()
        except urllib.error.HTTPError as oError:
            binBody = b""
            try: binBody = oError.read()
            except Exception: pass
            logging.warning("attempt %d for %s answered %d", iAttempt, sUrl, oError.code)
            if oError.code in (403, 404, 410): return oError.code, binBody, "", sUrl
        except (urllib.error.URLError, http.client.HTTPException, socket.timeout, ConnectionError) as oError:
            logging.warning("attempt %d for %s failed: %s", iAttempt, sUrl, oError)
            # NO ROUTE IS NOT RETRIED (version 10): Windows' 10051 and 10065, Linux's 101 and 113.
            oReason = getattr(oError, "reason", oError)
            if isinstance(oReason, OSError) and (getattr(oReason, "winerror", None) in (10051, 10065) or oReason.errno in (101, 113, 10051, 10065)):
                logging.warning("%s has no route from this computer, so it is not tried again for this page", urllib.parse.urlsplit(sUrl).netloc)
                return 0, b"", "", sUrl
            if isinstance(getattr(oError, "reason", None), ssl.SSLError) or isinstance(oError, ssl.SSLError):
                sHost = urllib.parse.urlsplit(sUrl).netloc.lower()
                g_dCurlHosts[sHost] = True
                logging.info("%s refused Python's TLS handshake; it and the rest of its pages go through curl.exe", sHost)
                return fetchWithCurl(sUrl)
        time.sleep(nDelay * iAttempt)
    return 0, b"", "", sUrl


def isEnglish(sUrl):
    """Refuses a translated edition, by path segment and by query field."""
    oParts = urllib.parse.urlsplit(sUrl)
    lSegments = [s for s in oParts.path.split("/") if s]
    # A translated edition may name its language with an underscore rather than a
    # hyphen — calibre publishes /zh_CN/, /pt_BR/, /et/ — so the segment is
    # normalised and only its BASE code is compared. Reading only the exact
    # segment let 128 translated pages into the calibre harvest.
    if lSegments:
        sFirst = lSegments[0].lower().replace("_", "-").split("-")[0]
        if sFirst in lLanguageCodes and sFirst != "en": return False
    dQuery = urllib.parse.parse_qs(oParts.query)
    for sField in ("lang", "language", "locale", "setln", "hl"):
        for sValue in dQuery.get(sField, []):
            # A NUMBER IS A FORM'S CHOICE, NOT A LANGUAGE CODE (5 December 2026): Dolphin's manuals form sends
            # language=2 for English (United States), and the run refused its own seed as a translation.
            if sValue.isdigit(): continue
            if sValue.lower().replace("_", "-").split("-")[0] not in ("en", ""): return False
    return True


def cleanAddress(sUrl):
    """Drops tracking fields, keeps paging fields, and undoes HTML entities FIRST."""
    sUrl = html.unescape(sUrl).strip()
    oParts = urllib.parse.urlsplit(sUrl)
    lKeep = []
    for sField, sValue in urllib.parse.parse_qsl(oParts.query):
        if sField.lower() in ("page", "per_page", "start_page"): lKeep.append((sField, sValue))
        elif sField.lower() in ("cds_mag_code", "cds_page_id", "cds_to_id"): lKeep.append((sField, sValue))
        elif sField.lower() in ("nodeid", "title"): lKeep.append((sField, sValue))
        elif sField.lower() == "wpdmdl": lKeep.append((sField, sValue))   # a WordPress Download Manager file (version 9)
        # pid NAMES THE PRODUCT (5 December 2026): Dolphin's manuals page, support/manuals?pid=16, lists GuideConnect's
        # manuals; stripped to support/manuals it fell outside the fence, and the first run gathered no manual at all.
        elif sField.lower() == "pid": lKeep.append((sField, sValue))
        # A SUBMITTED SEARCH FORM KEEPS ITS ANSWERS (5 December 2026). Dolphin's manuals page lists no manual until its
        # form is sent, a plain GET: support/manuals?product=16&version=1&language=2&submitted=submitted. An address
        # that says submitted keeps the form's product, version and language, so the list of manuals is reachable.
        elif sField.lower() in ("product", "version", "language", "submitted") and any(
                s.lower() == "submitted" for s, _ in urllib.parse.parse_qsl(oParts.query)): lKeep.append((sField, sValue))
        elif sField.lower() in ("co", "answer", "topic", "sjid"): lKeep.append((sField, sValue)) if sField.lower() == "co" else None
        # FIELDS AN ESTATE KEEPS (version 11): Alpha Anywhere links its guides through its search address.
        elif sKeepFields and re.fullmatch(sKeepFields, sField, re.I): lKeep.append((sField, sValue))
    # EVERY PATH PERCENT-ENCODED (version 11): a space or other unsafe character becomes its %XX form; an address already
    # encoded comes out the same, since it is decoded first.
    sPath = urllib.parse.quote(urllib.parse.unquote(oParts.path), safe="/:@!$&'()*+,;=-._~")
    # APPLE'S GUIDES KEEP THEIR LOCALE (version 16, 18 December 2026): Apple Music's guide links its pages as
    # support.apple.com/guide/..., and every such page answered a plain request with 404, while the same page under
    # /en-us/guide/ answered with its text. A guide address on support.apple.com without a locale gets en-us.
    if oParts.netloc.lower() == "support.apple.com" and sPath.startswith("/guide/"): sPath = "/en-us" + sPath
    return urllib.parse.urlunsplit((oParts.scheme, oParts.netloc, sPath, urllib.parse.urlencode(lKeep), ""))


def makeFileName(sUrl):
    """Builds a file name that cannot collide, remembering that a name cannot tell a slash from a hyphen."""
    oParts = urllib.parse.urlsplit(sUrl)
    sName = (oParts.netloc + oParts.path).replace("/", "_").replace(":", "_")
    if oParts.query: sName = sName + "_" + oParts.query.replace("&", "_").replace("=", "-")
    sName = re.sub(r"[^A-Za-z0-9_.-]", "_", sName).strip("_")
    if not sName.lower().endswith((".html", ".json")): sName = sName + (".json" if "/api/" in oParts.path else ".html")
    return sName[:180]


def isReady(binBody, sContentType):
    """Tests for what the page MUST CONTAIN. Never a length test, and never an 'or' with one."""
    if "json" in sContentType: return True
    sText = binBody.decode("utf-8", "replace")
    return bool(re.search(r"{sReadyPattern}", sText, re.I))


def savePage(sFolder, sUrl, binBody, lManifest):
    """Writes one page byte for byte, refusing a twin already saved under another address."""
    sFingerprint = hashlib.sha1(binBody).hexdigest()
    if sFingerprint in g_dSeenFingerprints:
        logCapped("twin", "twin of " + g_dSeenFingerprints[sFingerprint] + " refused: " + sUrl)
        return False
    sName = makeFileName(sUrl)
    # A PDF keeps its kind (version 9), named .pdf once: an address already ending .pdf was saved as .pdf.pdf (version 10).
    if binBody[:5] == b"%PDF-": sName = re.sub(r"(\.pdf)?\.(html|json)$", "", sName, flags=re.I) + ".pdf"
    # A Word file keeps its kind too (version 15): a zip that holds word/document.xml is saved as .docx.
    if isWordFile(binBody): sName = re.sub(r"(\.docx)?\.(html|json)$", "", sName, flags=re.I) + ".docx"
    sPath = os.path.join(sFolder, sName)
    fHandle = io.open(sPath, "wb")
    fHandle.write(binBody)
    fHandle.close()
    g_dSeenFingerprints[sFingerprint] = sUrl
    lManifest.append(sUrl + "\t" + sName + "\t" + str(len(binBody)))
    return True


def isWordFile(binBody):
    """True for a Word file: a zip archive that holds word/document.xml (version 15)."""
    return binBody[:4] == b"PK\x03\x04" and b"word/document.xml" in binBody


def belongs(sUrl):
    """The positive fence: an address is followed only if it is inside the help estate."""
    if not isEnglish(sUrl): return False
    # A PDF THE FENCE NAMES IS WANTED (5 December 2026): a manual published as a PDF, such as GuideConnect's, is let in
    # when the estate's fence itself ends in \.pdf; every other PDF, and every picture, style and script, stays out.
    bPdfWanted = r"{sFencePattern}".find(r"\.pdf") >= 0 and bool(re.search(r"\.pdf$", sUrl, re.I))
    if not bPdfWanted and re.search(r"\.(css|js|png|jpe?g|gif|svg|ico|woff2?|ttf|eot|pdf|zip)(\?|$)", sUrl, re.I): return False
    return bool(re.search(r"{sFencePattern}", sUrl, re.I))


def say(sText):
    """A console line, flushed, that also resets the heartbeat clock (version 7)."""
    print(sText, flush=True)
    g_dRun["nLastSaid"] = time.time()


def heartbeat(iSaved, iQueued, sLast):
    """A minute with nothing on the console gets one line, so a slow run is never mistaken for a hung one (version 7)."""
    if time.time() - g_dRun["nLastSaid"] < 60: return
    say("%s: still working, %d page%s saved, %d queued; last: %s" % (sProduct, iSaved, "" if iSaved == 1 else "s", iQueued, sLast))


def gatherEstate(sFolder, lManifest):
    """Walks the estate and returns how many pages were saved."""
    lQueue = [{sSeeds}]
    lSeen = set()
    iSaved = 0
    # A run that refuses its own seeds must say so loudly rather than finish
    # quietly with nothing. That fault shipped once and cost a whole round.
    for sSeed in lQueue:
        if not belongs(sSeed):
            logging.error("SEED REFUSED BY ITS OWN FENCE: %s — the fence pattern is wrong, nothing will be gathered", sSeed)
            print("STOPPING: the seed " + sSeed + " fails this script's own fence. See " + g_dPaths["sLog"])
            return 0
    iChecks = 0
    iRefused = 0
    iRests = 0
    lRestMinutes = [{sRestMinutes}]
    sLast = "starting"
    lStreak = []
    setRetried = set()
    iAnswered = 0
    g_dRun["nLastSaid"] = time.time()
    # THE CAP COUNTS THE PAGES ON DISK (version 12, 10 December 2026). maxPages had counted only this run's pages, so a
    # resumed run could gather maxPages more: Alpha Anywhere's, stopped by hand at 3,050, would have gone on to 9,000.
    # Pages already saved now count toward the cap, so it bounds the whole estate however many runs it takes.
    iOnDisk = len([s for s in os.listdir(sFolder) if s.lower() != "manifest.txt"]) if os.path.isdir(sFolder) else 0
    if iOnDisk: logging.info("%d pages already on disk count toward the cap of %d", iOnDisk, iMaxPages)
    while lQueue:
        heartbeat(iSaved, len(lQueue), sLast)
        if iSaved + iOnDisk >= iMaxPages:
            logging.warning("SAFETY VALVE: stopped at %d pages (%d this run) with %d addresses still queued", iSaved + iOnDisk, iSaved, len(lQueue))
            break
        sUrl = cleanAddress(lQueue.pop(0))
        if sUrl in lSeen: continue
        lSeen.add(sUrl)
        if not belongs(sUrl):
            logCapped("outside", "outside the estate: " + sUrl)
            continue
        sName = makeFileName(sUrl)
        for sPdfName in (re.sub(r"(\.pdf)?\.(html|json)$", "", sName, flags=re.I) + ".pdf", re.sub(r"\.(html|json)$", "", sName) + ".pdf",
                         re.sub(r"(\.docx)?\.(html|json)$", "", sName, flags=re.I) + ".docx"):
            if not os.path.isfile(os.path.join(sFolder, sName)) and os.path.isfile(os.path.join(sFolder, sPdfName)): sName = sPdfName
        if os.path.isfile(os.path.join(sFolder, sName)):
            logCapped("already", "already saved, skipping: " + sUrl)
            binBody = io.open(os.path.join(sFolder, sName), "rb").read()
            if subjectAllows(binBody): lQueue.extend(queueable(findLinks(sUrl, binBody), lSeen, lQueue))
            continue
        iStatus, binBody, sContentType, sFinal = fetchAddress(sUrl)
        time.sleep(nDelay)
        sLast = "%s answered %s" % (sUrl.rsplit("/", 1)[-1] or sUrl, iStatus if iStatus else "nothing")
        if iStatus == 0:
            # NO ANSWER AT ALL (version 7): the site refused or dropped the connection on every try. Three such pages
            # in a row mean the site has stopped answering this crawler for now, so rest, and say so.
            iRefused += 1
            lStreak.append(sUrl)
            logging.warning("%s gave no answer and was not saved (%d in a row)", sUrl, iRefused)
            if iRefused == 1 and iAnswered == 0:
                say("%s: %s is not answering; trying 2 more pages before this run stops." % (sProduct, urllib.parse.urlsplit(sUrl).netloc))
            # REFUSED FROM THE START (version 8): nothing has answered in this run, so this is a block, not a pause.
            if iRefused >= 3 and iAnswered == 0:
                g_dRun["bUnfinished"] = True
                iLeft = len(lQueue) + len(lStreak)
                logging.warning("STOPPED: %s gave no answer to the first %d pages of this run, so it seems to be refusing this "
                                "computer for now; %d address%s stay queued for the next run",
                                urllib.parse.urlsplit(sUrl).netloc, iRefused, iLeft, "" if iLeft == 1 else "es")
                say("%s: %s is not answering this computer at all, so this run stops; the next build tries again." %
                    (sProduct, urllib.parse.urlsplit(sUrl).netloc))
                break
            if iRefused >= 3:
                if iRests >= len(lRestMinutes):
                    g_dRun["bUnfinished"] = True
                    iLeft = len(lQueue) + len(lStreak)
                    logging.warning("STOPPED: %s still gives no answer after %d rests; %d address%s stay queued for the next run",
                                    urllib.parse.urlsplit(sUrl).netloc, iRests, iLeft, "" if iLeft == 1 else "es")
                    say("%s: the site still is not answering after %d rests, so this run stops; the next build resumes." % (sProduct, iRests))
                    break
                iMinutes = lRestMinutes[iRests]
                iRests += 1
                sUntil = time.strftime("%H:%M", time.localtime(time.time() + iMinutes * 60))
                logging.warning("REST %d: %d pages in a row gave no answer; resting %d minutes, until %s", iRests, iRefused, iMinutes, sUntil)
                say("%s: the site stopped answering after %d pages, so resting %d minutes, until %s (rest %d of %d)."
                    % (sProduct, iSaved, iMinutes, sUntil, iRests, len(lRestMinutes)))
                # EVERY PAGE OF THE STREAK GOES BACK to the front of the queue, to be asked again after the rest.
                for sBack in reversed(lStreak):
                    lQueue.insert(0, sBack)
                    lSeen.discard(sBack)
                lStreak = []
                time.sleep(iMinutes * 60)
                iRefused = 0
            continue
        iAnswered += 1
        if iRests and iStatus in ({sOkStatuses}):
            # THE SITE ANSWERS AGAIN: its rests start over, so a later stall gets the full three.
            logging.info("%s answered %d after rest %d; the rests start over", sUrl, iStatus, iRests)
            say("%s: the site is answering again." % sProduct)
            iRests = 0
        # A SHORT STREAK THAT ENDED: its pages go to the back of the queue, once each, rather than being lost.
        for sBack in lStreak:
            if sBack in setRetried: continue
            setRetried.add(sBack)
            lQueue.append(sBack)
            lSeen.discard(sBack)
        lStreak = []
        iRefused = 0
        if iStatus not in ({sOkStatuses}):
            logging.warning("%s answered %d and was not saved", sUrl, iStatus)
            continue
        if not isReady(binBody, sContentType):
            sText = binBody.decode("utf-8", "replace")
            oTitle = re.search(r"(?is)<title[^>]*>(.*?)</title>", sText)
            sPageTitle = re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", "", oTitle.group(1)))).strip() if oTitle else "no title"
            iWords = len(re.sub(r"(?s)<[^>]+>", " ", sText).split())
            logging.warning("%s answered %d but does not carry the expected content; kept out. It calls itself '%s' and holds %d words; it starts %s",
                            sUrl, iStatus, sPageTitle[:80], iWords, binBody[:12].hex())
            continue
        if isPersonCheck(binBody):
            # A CHECK FOR A PERSON (version 4, 15 November 2026): Cloudflare answers "Just a moment..." with a page that
            # asks the browser to prove a person is there. Glassdoor's help did this to every page Edge drew, and the
            # run saved four copies of the check. Such a page is never help; five in a row with nothing saved means
            # the site refuses this crawler, and the run stops and says so rather than spending hours on it.
            iChecks += 1
            logCapped("person check", "%s answered with a check for a person (Cloudflare's \"Just a moment\"); not saved" % sUrl)
            if iChecks >= 5 and iSaved == 0:
                logging.warning("STOPPED: the first %d pages were all checks for a person, so this site refuses this crawler", iChecks)
                print("%s: the site answers every page with a check for a person, so nothing can be gathered; stopped." % sProduct, flush=True)
                break
            continue
        if sFetchMode == "edge" and sameAsFirst(sUrl, binBody): continue
        try:
            if savePage(sFolder, sUrl, binBody, lManifest):
                iSaved += 1
                g_dRun["iSaved"] = iSaved
                if iSaved % 25 == 0: say("%s: %d pages saved so far" % (sProduct, iSaved))
            if subjectAllows(binBody): lQueue.extend(queueable(findLinks(sUrl, binBody), lSeen, lQueue))
        except Exception as oError:
            logging.exception("one page raised an error and the crawl continues: %s (%s)", sUrl, oError)
        if iSaved % 25 == 0 and iSaved: logging.info("progress: %d saved, %d queued", iSaved, len(lQueue))
    # UNANSWERED AT THE END (version 8): pages still waiting on a site that never answered them -- even the only seed --
    # leave the run unfinished, so the queue does not mark a gathering done that never got a page.
    if lStreak:
        g_dRun["bUnfinished"] = True
        logging.warning("UNFINISHED: %d page%s gave no answer and %s not tried again before the run ran out of pages",
                        len(lStreak), "" if len(lStreak) == 1 else "s", "was" if len(lStreak) == 1 else "were")
    return iSaved


def subjectAllows(binBody):
    """True when this page may have its links followed.

    On an estate that publishes everything a company sells under one help tree,
    an address says nothing about its subject, so the gate reads THE PAGE'S OWN
    HEADING instead. This is the rule that stopped an earlier Kindle crawl from
    drowning in Echo devices and business accounts."""
    if not sSubjectPattern: return True
    sText = binBody.decode("utf-8", "replace")
    lHeadings = re.findall(r"(?is)<h1[^>]*>(.*?)</h1>", sText) + re.findall(r"(?is)<title[^>]*>(.*?)</title>", sText)
    sHeading = " ".join(re.sub(r"(?s)<[^>]+>", " ", s) for s in lHeadings)
    if re.search(sSubjectPattern, html.unescape(sHeading), re.I): return True
    logCapped("off subject", "kept, but its links were not followed: " + sHeading.strip()[:70])
    return False


def queueable(lFound, lSeen, lQueue):
    """Keeps only addresses inside the estate that are not already seen or queued,
    so the queue depth the safety valve reports is a real number of pages to fetch
    rather than a count of every link on every page."""
    lQueued = set(lQueue)
    lOut = []
    for sUrl in lFound:
        sClean = cleanAddress(sUrl)
        if sClean in lSeen or sClean in lQueued: continue
        if not belongs(sClean): continue
        lQueued.add(sClean)
        lOut.append(sClean)
    return lOut


def findLinks(sUrl, binBody):
    """Scans EVERY href on the page, not the last per anchor, and resolves it against this address, or against the
    page's <base href> when it names one (version 9)."""
    lFound = []
    if binBody[:5] == b"%PDF-" or isWordFile(binBody): return lFound
    sText = binBody.decode("utf-8", "replace")
    oBase = re.search(r'<base[^>]*\shref\s*=\s*["\']([^"\']+)["\']', sText, re.I)
    if oBase: sUrl = urllib.parse.urljoin(sUrl, html.unescape(oBase.group(1)).strip())
{sExtraLinks}
    for oMatch in re.finditer(r'href\s*=\s*["\']([^"\']+)["\']', sText, re.I):
        sHref = html.unescape(oMatch.group(1)).strip()
        if sHref.startswith(("mailto:", "javascript:", "#", "tel:")): continue
        lFound.append(urllib.parse.urljoin(sUrl, sHref))
    # A FRAMESET NAMES ITS PAGES WITH src, NOT href. An older help system built
    # in frames therefore looks empty to a crawler that reads only href, which is
    # exactly how EndNote's manual measured as 241 words with one link.
    for oMatch in re.finditer(r'<(?:frame|iframe)[^>]*\ssrc\s*=\s*["\']([^"\']+)["\']', sText, re.I):
        sHref = html.unescape(oMatch.group(1)).strip()
        if sHref.startswith(("mailto:", "javascript:", "#", "tel:", "data:", "about:")): continue
        lFound.append(urllib.parse.urljoin(sUrl, sHref))
    return lFound


def writeArchive(sFolder, sZipPath):
    """Packs the folder at level 6, walking subfolders so nothing is silently dropped. NEVER SILENT (version 6): the
    console hears every hundred files and the log every fifty, then a line before and after the archive is closed."""
    lPaths = []
    for sRoot, lDirs, lFiles in os.walk(sFolder):
        lDirs.sort()
        for sFile in sorted(lFiles): lPaths.append(os.path.join(sRoot, sFile))
    print("Packing %d files into %s ..." % (len(lPaths), os.path.basename(sZipPath)), flush=True)
    logging.info("archive: packing %d files into %s", len(lPaths), sZipPath)
    oZip = zipfile.ZipFile(sZipPath, "w", zipfile.ZIP_DEFLATED, compresslevel=6)
    iFiles = 0
    for sPath in lPaths:
        oZip.write(sPath, os.path.relpath(sPath, os.path.dirname(sFolder)))
        iFiles += 1
        if iFiles % 50 == 0: logging.info("archive: %d of %d packed, last %s", iFiles, len(lPaths), os.path.basename(sPath))
        if iFiles % 100 == 0: print("  %d of %d files packed" % (iFiles, len(lPaths)), flush=True)
    logging.info("archive: all %d packed; closing the archive", iFiles)
    oZip.close()
    logging.info("archive: closed, %.1f MB", os.path.getsize(sZipPath) / 1048576.0)
    return iFiles


def homerPlaces(sScriptDir):
    """Where this run keeps its pages, its archive and its log: (pages, results, logs, log name prefix).

    In a collection's scripts folder the Homer tree decides (version 2, 11 November 2026): pages in
    data\\harvests, which a later run resumes over and the guide builder reads; the archive in results, an output
    that may be moved away; the log in logs, named <Collection>-<script>-<stamp>.log. Anywhere else, everything
    stays beside the script, as the logging convention says of a standalone script."""
    sStem = os.path.splitext(os.path.basename(os.path.abspath(__file__)))[0]
    if os.path.basename(sScriptDir).lower() == "scripts":
        sRoot = os.path.dirname(sScriptDir)
        sCollection = os.path.basename(sRoot) or "Homer"
        return (os.path.join(sRoot, "data", "harvests", sFolderName), os.path.join(sRoot, "results"),
                os.path.join(sRoot, "logs"), sCollection + "-" + sStem)
    return os.path.join(sScriptDir, sFolderName), sScriptDir, sScriptDir, sStem


def main():
    """Gathers the estate, writes the manifest and the archive, and says what to upload."""
    sScriptDir = os.path.dirname(os.path.abspath(__file__))
    sFolder, sResults, sLogs, sLogPrefix = homerPlaces(sScriptDir)
    for sMake in (sFolder, sResults, sLogs): os.makedirs(sMake, exist_ok=True)
    sLogPath = os.path.join(sLogs, sLogPrefix + "-" + time.strftime("%Y%m%d-%H%M%S") + ".log")
    # Two runs in the same second must not share a log, or the second erases the first.
    iSame = 2
    while os.path.exists(sLogPath):
        sLogPath = os.path.join(sLogs, sLogPrefix + "-" + time.strftime("%Y%m%d-%H%M%S") + "-%d.log" % iSame)
        iSame += 1
    g_dPaths["sLog"] = sLogPath
    # UTF-8 WITH A BYTE ORDER MARK AND WINDOWS LINE ENDINGS, on every system: the stream is opened here rather than
    # by logging.basicConfig, which takes neither choice.
    fLogStream = io.open(sLogPath, "w", encoding="utf-8-sig", newline="\r\n", errors="backslashreplace")
    oHandler = logging.StreamHandler(fLogStream)
    oHandler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logging.getLogger().addHandler(oHandler)
    logging.getLogger().setLevel(logging.INFO)
    sys.excepthook = lambda oType, oValue, oTrace: logging.error(
        "UNCAUGHT %s: %s", oType.__name__, oValue, exc_info=(oType, oValue, oTrace))
    logging.info("{sScriptName} (makeHarvester version 19) for %s", sProduct)
    logging.info("script %s", os.path.abspath(__file__))
    logging.info("Python %s on %s", platform.python_version(), platform.platform())
    logging.info("working directory %s; command line %s", os.getcwd(), " ".join(sys.argv))
    logging.info("settings: maxPages %d, delay %.1f, timeout %d, retries %d, fetch %s, browser wait %d", iMaxPages, nDelay,
                 nTimeout, iRetries, sFetchMode, iBrowserWait)
    logging.info("places: pages %s; archive %s; log %s", sFolder, os.path.join(sResults, sZipName), sLogPath)
    print("Gathering %s help. Pages go to %s" % (sProduct, sFolder))
    lManifest = []
    # A RESUMED RUN KEEPS ITS MANIFEST (version 6, 1 December 2026). The manifest was written from this run's pages
    # alone, so Echo Show's resumed run, which fetched nothing new, emptied a manifest of 841 pages, and harvestQueue,
    # which counts pages from it, said "0 pages; no page was saved". The earlier lines are read back first.
    sOldManifest = os.path.join(sFolder, "manifest.txt")
    if os.path.isfile(sOldManifest):
        try:
            lOld = io.open(sOldManifest, encoding="utf-8-sig").read().splitlines()[1:]
            lManifest.extend(sLine for sLine in lOld if sLine.strip() and os.path.isfile(os.path.join(sFolder, sLine.split("\t")[1] if "\t" in sLine else "")))
            logging.info("manifest: %d pages from earlier runs kept", len(lManifest))
        except Exception as oError:
            logging.warning("manifest: the earlier manifest could not be read, so it is rebuilt from this run: %s", oError)
    iSaved = 0
    iResult = 0
    try:
        iSaved = gatherEstate(sFolder, lManifest)
    except KeyboardInterrupt:
        # THE COUNT SURVIVES THE STOP (version 7): gatherEstate never returned, so its running count is read instead.
        iSaved = g_dRun["iSaved"]
        logging.warning("stopped from the keyboard after %d pages saved; what is on disk is still good and a later run resumes", iSaved)
        iResult = 130   # not finished (version 14)
    except BaseException as oError:
        logging.exception("the crawl ended with an error: %s: %s", type(oError).__name__, oError)
        iResult = 1
    # Everything below used to sit OUTSIDE any protection, so a fault here left a
    # console traceback and a log that simply stopped in mid air. It is inside now,
    # and the log always ends with a RUN ENDED line saying how the run finished.
    try:
        fHandle = io.open(os.path.join(sFolder, "manifest.txt"), "w", encoding="utf-8-sig", newline="\r\n")
        fHandle.write("address\tfile\tbytes\r\n")
        for sLine in lManifest: fHandle.write(sLine + "\r\n")
        fHandle.close()
    except BaseException as oError:
        logging.exception("the manifest could not be written: %s: %s", type(oError).__name__, oError)
        iResult = 1
    if g_dBrowser["sProfile"]: shutil.rmtree(g_dBrowser["sProfile"], ignore_errors=True)
    for sKind, iCount in sorted(g_dRepeatCounts.items()):
        logging.info("tally: %s occurred %d times", sKind, iCount)
    sZipPath = os.path.join(sResults, sZipName)
    iFiles = 0
    # LEFT TO harvestQueue (version 6): it writes the trimmed archive, the one to upload, with this log inside.
    bQueued = os.environ.get("HOMER_HARVEST_QUEUE", "") == "1"
    if bQueued:
        logging.info("archive: left to harvestQueue, which writes the trimmed archive to upload")
        logging.info("VERDICT: %d pages saved this run", iSaved)
    else:
        try:
            iFiles = writeArchive(sFolder, sZipPath)
            logging.info("VERDICT: %d pages saved this run, %d files in the archive, %.1f MB",
                         iSaved, iFiles, os.path.getsize(sZipPath) / 1048576.0)
        except BaseException as oError:
            logging.exception("the archive could not be written: %s: %s", type(oError).__name__, oError)
            iResult = 1
    # UNFINISHED IS NOT AN ERROR (version 7): a site that stopped answering leaves the rest queued, and exit 75 tells
    # harvestQueue not to mark the gathering finished, so the next build resumes it.
    if g_dRun["bUnfinished"] and not iResult: iResult = 75
    logging.info("RUN ENDED %s: %d pages saved, %d files archived",
                 "with an error" if iResult == 1 else ("unfinished, the site stopped answering" if iResult == 75 else "cleanly"), iSaved, iFiles)
    # THE LOG GOES INTO THE ARCHIVE LAST, complete with its RUN ENDED line, so one upload carries the pages and the
    # account of how they were gathered.
    try:
        oHandler.flush()
        if os.path.isfile(sZipPath) and not bQueued:
            with zipfile.ZipFile(sZipPath, "a", zipfile.ZIP_DEFLATED) as oZip: oZip.write(sLogPath, os.path.basename(sLogPath))
    except BaseException as oError:
        logging.exception("the log could not be added to the archive: %s: %s", type(oError).__name__, oError)
    print("Saved this run: %d" % iSaved)
    if not bQueued:
        print("Files in the archive: %d" % iFiles)
        print("UPLOAD THIS FILE: " + sZipPath)
    print("Log: " + sLogPath)
    if iResult == 75: print("THE SITE STOPPED ANSWERING, so the run stopped early; the next build resumes it.")
    elif iResult: print("THE RUN ENDED WITH AN ERROR. Its reason is written in the log.")
    logging.getLogger().removeHandler(oHandler)
    fLogStream.close()
    return iResult


if __name__ == "__main__": sys.exit(main())
'''

def microsoftEstate(sProduct, sScriptName, sFolder, sArea, sWhat):
    """One block for an app Microsoft documents at support.microsoft.com (14 November 2026). Microsoft publishes a
    site map per product, word_en-us_1.xml and its kin, listed in _sitemaps/sitemapindex.xml, with every article under
    /en-us/<area>/; and a second map, accessibility_en-us_1.xml, whose /en-us/accessibility/<area>/ articles are the
    screen reader instructions. The index is the seed, so a second map (_2) is found as well as the first, and the
    fence keeps only this product's English maps and articles. A crawl from the product's front page reached a
    dozen Copilot pages in October; the maps list everything. Which versions an article applies to is read when the
    guide is built, from its Applies To line."""
    return {
        "sProduct": sProduct,
        "sScriptName": sScriptName,
        "sSystem": "Microsoft's support pages for %s, read from its site maps, with the accessibility articles about it" % sWhat,
        "sFolder": sFolder,
        "sZipName": sFolder + ".zip",
        "iMaxPages": 4000,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.microsoft.com/_sitemaps/sitemapindex.xml",\n'
                   '              "https://support.microsoft.com/_sitemaps/accessibility_en-us_1.xml"'),
        "sFencePattern": (r"^https://support\.microsoft\.com/(_sitemaps/(sitemapindex|%s_en-us_\d+|accessibility_en-us_\d+)\.xml"
                          r"|en-us/(%s|accessibility/%s)(/[a-z0-9-]+)*/?)$") % (sArea, sArea, sArea),
        "sSubjectPattern": "",
        "sReadyPattern": r"(<sitemapindex|<urlset|supMainContent|<main)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "    for oMatch in re.finditer(r'<loc>\\s*([^<]+?)\\s*</loc>', sText, re.I): lFound.append(html.unescape(oMatch.group(1)).strip())",
    }


def googleEstate(sProduct, sScriptName, sFolder, sCentre, lSeedPaths, iMaxPages):
    """One block for a Google help centre at support.google.com/<centre> (14 November 2026), the shape that gathered
    Gmail and Meet. Only the centre's front page, its topics and its answers are inside the fence -- not its community
    threads, which "/<centre>/" alone let in -- and an answer's co= field, which names its platform, is kept."""
    return {
        "sProduct": sProduct,
        "sScriptName": sScriptName,
        "sSystem": "Google's own help centre at support.google.com/%s" % sCentre,
        "sFolder": sFolder,
        "sZipName": sFolder + ".zip",
        "iMaxPages": iMaxPages,
        "nDelay": 1.0,
        "sSeeds": ",\n              ".join('"https://support.google.com/%s/%s"' % (sCentre, sPath) for sPath in lSeedPaths),
        "sFencePattern": r"^https://support\.google\.com/%s/((answer|topic)/\d+|\?|$)" % sCentre,
        "sSubjectPattern": "",
        "sReadyPattern": r"(<article|support\.google\.com|Help)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    }


def zendeskEstate(sProduct, sScriptName, sFolder, sHost, iMaxPages):
    """One block for a Zendesk help centre read by the listing route (14 November 2026): the article, category and
    section listings name every article with its body, and that is all readZendesk reads.

    LISTINGS ONLY (1.224.0). The first Egnyte run also crawled the centre's web pages, and Zendesk serves each article
    under two or three addresses (its bare number, its old title, its new one) and each section with a stray
    subscription.html beside it: 1,200 pages saved and 800 more queued in 36 minutes, none of which the builder reads.
    The listings are about one fetch per hundred articles."""
    sHostPattern = sHost.replace(".", "\\.")
    return {
        "sProduct": sProduct,
        "sScriptName": sScriptName,
        "sSystem": "Zendesk at %s, by the listing route" % sHost,
        "sFolder": sFolder,
        "sZipName": sFolder + ".zip",
        "iMaxPages": iMaxPages,
        "nDelay": 1.0,
        "sSeeds": ('"https://%s/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://%s/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://%s/api/v2/help_center/en-us/sections.json?per_page=100"') % (sHost, sHost, sHost),
        "sFencePattern": r"^https://%s/api/v2/help_center/en-us/(articles|categories|sections)\.json" % sHostPattern,
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|\"articles\")",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    }


# BLIND APPS (5 December 2026, Jamal: "please check that all blind apps have app help guides, if possible"). Of the 204
# apps in his BlindCreations directory, about seventy small ones by blind makers had no guide. Each keeps its help in
# the readme of its public GitHub repository, so the guide is gathered from those readmes, fetched plainly from
# raw.githubusercontent.com as AI Content Describer's is. The list lives in blindApps.tsv beside this script, so
# buildGuide names each app and its maker from the same rows (Homer DRY). Every row was seen to answer on 5 December
# 2026: its repository, its default branch and its readme file were read with git before it was written down. Left
# out: apps with no readme or under 80 words (Frame PDF Studio, News Fusion, ScanMaster), apps made only for a Mac,
# Android or hardware, and apps whose only page is a shop or an app store listing.
def readBlindAppsList():
    """The rows of blindApps.tsv: (app, maker, home, source)."""
    sPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blindApps.tsv")
    lRows = []
    with io.open(sPath, "r", encoding="utf-8-sig") as fHandle:
        for sLine in fHandle.read().splitlines()[1:]:
            lParts = sLine.split("\t")
            if len(lParts) == 4 and lParts[3].startswith("https://"): lRows.append(tuple(lParts))
    return lRows


def blindAppsEstate():
    """The harvester block for the BlindApps guide: exactly the readmes blindApps.tsv names, and nothing they link to."""
    import re, urllib.parse
    lSources = [t[3] for t in readBlindAppsList()]
    return {
        "sProduct": "Blind Apps",
        "sScriptName": "getBlindAppsHelp.py",
        "sSystem": "the readmes of small apps by blind makers, in their public GitHub repositories",
        "sFolder": "BlindAppsHelp",
        "sZipName": "BlindAppsHelp.zip",
        "iMaxPages": len(lSources) + 10,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"%s"' % s for s in lSources),
        # AN ADDRESS IS FENCED AS IT IS FETCHED (15 December 2026): the crawler reads %27 as an apostrophe, so Time Zone
        # Teller, whose default branch is named main' with the apostrophe, was refused as outside the estate. Both
        # spellings of each address are inside.
        "sFencePattern": "^(" + "|".join(sorted(set(re.escape(x) for s in lSources for x in (s, urllib.parse.unquote(s))))) + ")$",
        "sSubjectPattern": "",
        "sReadyPattern": r"\w",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    }


# FEDERAL MOBILE APPS (15 December 2026, Jamal: "ensure app help guides for ... current, free mobile apps published by
# U.S. federal agencies"). USA.gov's Federal Mobile Apps Directory, which once listed them all, is gone, so the list is
# made here, from apps whose agency's own page was seen to answer: BARD Mobile (the Library of Congress's NLS), FEMA,
# the IRS app (IRS2Go until 25 September 2026), Mobile Passport Control (CBP), the NPS App and VA: Health and
# Benefits. Each agency writes a page or two about its app rather than a help centre, so, as with Blind Apps, the
# pages are named one by one in federalApps.tsv beside this script and one guide holds them all; buildGuide reads the
# same rows (Homer DRY). The one widening: NLS keeps BARD Mobile's user guides under its own bard-access pages and
# at nlsbard.loc.gov, so links into those two places are followed. Apps with no help page of their own, and apps
# made only for an agency's staff, are not listed.
def readFederalAppsList():
    """The rows of federalApps.tsv: (app, agency, home, source); an app may have several rows, one per page."""
    sPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "federalApps.tsv")
    lRows = []
    with io.open(sPath, "r", encoding="utf-8-sig") as fHandle:
        for sLine in fHandle.read().splitlines()[1:]:
            lParts = sLine.split("\t")
            if len(lParts) == 4 and lParts[3].startswith("https://"): lRows.append(tuple(lParts))
    return lRows


def federalAppsEstate():
    """The harvester block for the FederalMobileApps guide: the pages federalApps.tsv names, and BARD Mobile's guides."""
    import re
    lSources = [t[3] for t in readFederalAppsList()]
    sBard = r"https://www\.loc\.gov/nls/braille-audio-reading-materials/bard-access/bard-mobile[a-z0-9-]*/?|https://nlsbard\.loc\.gov/apidocs/BARDMobile\.userguide\.iOS[0-9.]*\.html"
    return {
        "sProduct": "Federal Mobile Apps",
        "sScriptName": "getFederalMobileAppsHelp.py",
        "sSystem": "each federal agency's own page about its free mobile app",
        "sFolder": "FederalMobileAppsHelp",
        "sZipName": "FederalMobileAppsHelp.zip",
        "iMaxPages": 60,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"%s"' % s for s in lSources),
        "sFencePattern": "^(" + "|".join(re.escape(s) for s in lSources) + "|" + sBard + ")$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)app",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
        # FEMA REFUSES PYTHON (15 December 2026): its page answered 403 to the first run, while every other agency's
        # answered, so Edge draws fema.gov alone.
        "sEdgePattern": r"^https://www\.fema\.gov/",
        "iBrowserWait": 20,
    }


lEstates = [
    {
        "sProduct": "Blinkist",
        "sScriptName": "getBlinkistHelp.py",
        "sSystem": "Intercom",
        "sFolder": "BlinkistHelp",
        "sLogName": "getBlinkistHelp.log",
        "sZipName": "BlinkistHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.0,
        "sSeeds": '"https://support.blinkist.com/en/"',
        "sFencePattern": r"^https://support\.blinkist\.com/en(/|$)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(intercom|help center|<article|collections/)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Vox",
        "sScriptName": "getVoxHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "VoxHelp",
        "sLogName": "getVoxHelp.log",
        "sZipName": "VoxHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.0,
        "sSeeds": ('"https://voxmembership.zendesk.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://voxmembership.zendesk.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://voxmembership.zendesk.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://voxmembership.zendesk.com/hc/en-us"'),
        "sFencePattern": r"^https://voxmembership\.zendesk\.com/(hc/en-us|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(<article|hc/en-us/articles/|help center)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Slate",
        "sScriptName": "getSlateHelp.py",
        "sSystem": "Freshdesk",
        "sFolder": "SlateHelp",
        "sLogName": "getSlateHelp.log",
        "sZipName": "SlateHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.0,
        "sSeeds": ('"https://slatehelp.freshdesk.com/support/solutions",\n'
                   '              "https://slatehelp.freshdesk.com/support/home"'),
        "sFencePattern": r"^https://slatehelp\.freshdesk\.com/support/(solutions|home)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(support/solutions|freshdesk|<article)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "TIME",
        "sScriptName": "getTimeHelp.py",
        "sSystem": "one page, served whole",
        "sFolder": "TimeHelp",
        "sLogName": "getTimeHelp.log",
        "sZipName": "TimeHelp.zip",
        "iMaxPages": 20,
        "nDelay": 1.0,
        "sSeeds": '"https://support.time.com/"',
        "sFencePattern": r"^https://support\.time\.com/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(Managing Your Subscription|Reaching Customer Care|support pages for time)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "The Atlantic",
        "sScriptName": "getAtlanticHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "AtlanticHelp",
        "sLogName": "getAtlanticHelp.log",
        "sZipName": "AtlanticHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.theatlantic.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.theatlantic.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.theatlantic.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.theatlantic.com/hc/en-us"'),
        "sFencePattern": r"^https://support\.theatlantic\.com/(hc/en-us|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|\"articles\")",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Nature",
        "sScriptName": "getNatureHelp.py",
        "sSystem": "Freshdesk",
        "sFolder": "NatureHelp",
        "sLogName": "getNatureHelp.log",
        "sZipName": "NatureHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.nature.com/en/support/home",\n'
                   '              "https://support.nature.com/en/support/solutions"'),
        "sFencePattern": r"^https://support\.nature\.com/en/support/(home|solutions)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(support/solutions|freshdesk|knowledge base)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "New Scientist",
        "sScriptName": "getNewScientistHelp.py",
        "sSystem": "one page, served whole",
        "sFolder": "NewScientistHelp",
        "sLogName": "getNewScientistHelp.log",
        "sZipName": "NewScientistHelp.zip",
        "iMaxPages": 20,
        "nDelay": 1.0,
        "sSeeds": '"https://www.newscientist.com/help/"',
        "sFencePattern": r"^https://www\.newscientist\.com/help/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(subscription|account|newsletter)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Snopes",
        "sScriptName": "getSnopesHelp.py",
        "sSystem": "one page, served whole",
        "sFolder": "SnopesHelp",
        "sLogName": "getSnopesHelp.log",
        "sZipName": "SnopesHelp.zip",
        "iMaxPages": 20,
        "nDelay": 1.0,
        "sSeeds": '"https://www.snopes.com/faqs/"',
        "sFencePattern": r"^https://www\.snopes\.com/faqs/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked|faq|snopes)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "The Nation",
        "sScriptName": "getNationHelp.py",
        "sSystem": "two pages, served whole",
        "sFolder": "NationHelp",
        "sLogName": "getNationHelp.log",
        "sZipName": "NationHelp.zip",
        "iMaxPages": 20,
        "nDelay": 1.0,
        "sSeeds": ('"https://www.thenation.com/help/",\n'
                   '              "https://www.thenation.com/donation/faq/"'),
        "sFencePattern": r"^https://www\.thenation\.com/(help|donation/faq)/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(subscription|donation|account|faq)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Scientific American",
        "sScriptName": "getSciAmHelp.py",
        "sSystem": "one page, served whole",
        "sFolder": "SciAmHelp",
        "sLogName": "getSciAmHelp.log",
        "sZipName": "SciAmHelp.zip",
        "iMaxPages": 20,
        "nDelay": 1.0,
        "sSeeds": '"https://www.scientificamerican.com/contact-us/"',
        "sFencePattern": r"^https://www\.scientificamerican\.com/(page/)?contact-us/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(subscription|customer service|contact)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Smithsonian",
        "sScriptName": "getSmithsonianHelp.py",
        "sSystem": "an outsourced customer service site",
        "sFolder": "SmithsonianHelp",
        "sLogName": "getSmithsonianHelp.log",
        "sZipName": "SmithsonianHelp.zip",
        "iMaxPages": 60,
        "nDelay": 1.5,
        "sSeeds": '"https://ssl.drgnetwork.com/SMT/cs/gidSMALL/faq"',
        "sFencePattern": r"^https://ssl\.drgnetwork\.com/SMT/cs/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(subscription|faq|customer service)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Nature",
        "sScriptName": "getNatureHelp2.py",
        "sSystem": "Freshdesk, second run",
        "sFolder": "NatureHelp",
        "sLogName": "getNatureHelp2.log",
        "sZipName": "NatureHelp2.zip",
        "iMaxPages": 2500,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.nature.com/en/support/home",\n'
                   '              "https://support.nature.com/en/support/solutions"'),
        "sFencePattern": r"^https://support\.nature\.com/en/support/(home|solutions)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(support/solutions|freshdesk|knowledge base)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Magazine subscriber service (Vogue, Glamour, Cosmopolitan, Men's Health)",
        "sScriptName": "getMagazineServiceHelp.py",
        "sSystem": "the fulfilment contractor that publishes these magazines' answers",
        "sFolder": "MagazineServiceHelp",
        "sLogName": "getMagazineServiceHelp.log",
        "sZipName": "MagazineServiceHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://w1.buysub.com/pubs/N3/VO3/FAQ_new.jsp?cds_mag_code=VO3",\n'
                   '              "https://w1.buysub.com/pubs/N3/VO3/Sitemap.jsp?cds_mag_code=VO3",\n'
                   '              "https://w1.buysub.com/pubs/N3/VOG/VOG_FAQ2.jsp?cds_mag_code=VOG",\n'
                   '              "https://w1.buysub.com/pubs/N3/VOG/FAQ_new.jsp?cds_mag_code=VOG",\n'
                   '              "https://w1.buysub.com/pubs/N3/GLM/FAQ_new.jsp?cds_mag_code=GLM",\n'
                   '              "https://w1.buysub.com/pubs/N4/GLM/FAQ_new.jsp?cds_mag_code=GLM",\n'
                   '              "https://w1.buysub.com/pubs/HR/COS/FAQ_new.jsp?cds_mag_code=COS",\n'
                   '              "https://w1.buysub.com/pubs/HR/COS/COS_FAQ2.jsp?cds_mag_code=COS",\n'
                   '              "https://w1.buysub.com/pubs/HR/MEH/FAQ_new.jsp?cds_mag_code=MEH",\n'
                   '              "https://w1.buysub.com/pubs/HR/MEH/MEH_FAQ2.jsp?cds_mag_code=MEH"'),
        "sFencePattern": r"^https://w1\.buysub\.com/pubs/[A-Z0-9]{1,3}/(VO3|VOG|GLM|COS|MEH)/(?!.*(RegistrationGateway|account_summary|login|signin|cofe_new|payment|renew_))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked questions|customer (service|care))",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Magazine subscriber service, second run",
        "sScriptName": "getMagazineServiceHelp2.py",
        "sSystem": "the fulfilment contractor, with more page names tried",
        "sFolder": "MagazineServiceHelp",
        "sLogName": "getMagazineServiceHelp2.log",
        "sZipName": "MagazineServiceHelp2.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://w1.buysub.com/pubs/HR/COS/COS_FAQ.jsp?cds_mag_code=COS",\n'
                   '              "https://w1.buysub.com/pubs/HR/COS/faq.jsp?cds_mag_code=COS",\n'
                   '              "https://w1.buysub.com/pubs/HR/COS/COS_faq2.jsp?cds_mag_code=COS",\n'
                   '              "https://w1.buysub.com/pubs/HR/COS/Sitemap.jsp?cds_mag_code=COS",\n'
                   '              "https://w1.buysub.com/pubs/HR/COS/customer_service.jsp?cds_mag_code=COS",\n'
                   '              "https://w1.buysub.com/pubs/HR/MEH/MEH_FAQ.jsp?cds_mag_code=MEH",\n'
                   '              "https://w1.buysub.com/pubs/HR/MEH/faq.jsp?cds_mag_code=MEH",\n'
                   '              "https://w1.buysub.com/pubs/HR/MEH/Sitemap.jsp?cds_mag_code=MEH",\n'
                   '              "https://w1.buysub.com/pubs/HR/MH1/FAQ_new.jsp?cds_mag_code=MH1",\n'
                   '              "https://w1.buysub.com/pubs/N3/GLA/FAQ_new.jsp?cds_mag_code=GLA",\n'
                   '              "https://w1.buysub.com/pubs/N3/GLR/FAQ_new.jsp?cds_mag_code=GLR",\n'
                   '              "https://w1.buysub.com/pubs/N3/GL1/FAQ_new.jsp?cds_mag_code=GL1",\n'
                   '              "https://w1.buysub.com/pubs/N3/VOG/FAQ_new.jsp?cds_mag_code=VOG",\n'
                   '              "https://w1.buysub.com/pubs/N3/VO3/FAQ_new.jsp?cds_mag_code=VO3"'),
        "sFencePattern": r"^https://w1\.buysub\.com/pubs/[A-Z0-9]{1,3}/(VO3|VOG|GLM|GLA|GLR|GL1|COS|MEH|MH1)/(?!.*(RegistrationGateway|account_summary|login|signin|cofe_new|payment|renew_))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked questions|customer (service|care))",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Men's Health",
        "sScriptName": "getMensHealthHelp.py",
        "sSystem": "the fulfilment contractor, magazine code MHL",
        "sFolder": "MensHealthHelp",
        "sLogName": "getMensHealthHelp.log",
        "sZipName": "MensHealthHelp.zip",
        "iMaxPages": 200,
        "nDelay": 1.5,
        "sSeeds": ('"https://w1.buysub.com/pubs/HR/MHL/MHL_FAQ.jsp?cds_mag_code=MHL",\n'
                   '              "https://w1.buysub.com/pubs/HR/MHL/FAQ_new.jsp?cds_mag_code=MHL",\n'
                   '              "https://w1.buysub.com/pubs/HR/MHL/MHL_FAQ2.jsp?cds_mag_code=MHL",\n'
                   '              "https://w1.buysub.com/pubs/HR/MHL/Sitemap.jsp?cds_mag_code=MHL",\n'
                   '              "https://w1.buysub.com/servlet/CSGateway?cds_mag_code=MHL"'),
        "sFencePattern": r"^https://w1\.buysub\.com/(pubs/[A-Z0-9]{1,3}/MHL/(?!.*(RegistrationGateway|account_summary|login|signin|cofe_new|payment|renew_))|servlet/CSGateway)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked questions|customer (service|care))",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Strava",
        "sScriptName": "getStravaHelp.py",
        "sSystem": "Intercom",
        "sFolder": "StravaHelp",
        "sLogName": "getStravaHelp.log",
        "sZipName": "StravaHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.strava.com/en-us/",\n'
                   '              "https://support.strava.com/en-us/collections/19657601-getting-started"'),
        "sFencePattern": r"^https://support\.strava\.com/en-us(/|$)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(intercom|help center|<article|collections/)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Halo",
        "sScriptName": "getHaloHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "HaloHelp",
        "sLogName": "getHaloHelp.log",
        "sZipName": "HaloHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.halowaypoint.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.halowaypoint.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.halowaypoint.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.halowaypoint.com/hc/en-us"'),
        "sFencePattern": r"^https://support\.halowaypoint\.com/(hc/en-us|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|\"articles\")",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "CrimeCon",
        "sScriptName": "getCrimeConHelp.py",
        "sSystem": "one page, served whole",
        "sFolder": "CrimeConHelp",
        "sLogName": "getCrimeConHelp.log",
        "sZipName": "CrimeConHelp.zip",
        "iMaxPages": 20,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.crimecon.com/faq",\n'
                   '              "https://www.crimecon.com/contact"'),
        "sFencePattern": r"^https://www\.crimecon\.com/(faq|contact)/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked|faq|ticket|badge)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Medium",
        "sScriptName": "getMediumHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "MediumHelp",
        "sLogName": "getMediumHelp.log",
        "sZipName": "MediumHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.medium.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://help.medium.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://help.medium.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://help.medium.com/hc/en-us"'),
        "sFencePattern": r"^https://help\.medium\.com/(hc/en-us|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n        try:\n            dPayload = json.loads(sText)\n            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n        except Exception as oError:\n            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Substack",
        "sScriptName": "getSubstackHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "SubstackHelp",
        "sLogName": "getSubstackHelp.log",
        "sZipName": "SubstackHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.substack.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.substack.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.substack.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.substack.com/hc/en-us"'),
        "sFencePattern": r"^https://support\.substack\.com/(hc/en-us|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n        try:\n            dPayload = json.loads(sText)\n            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n        except Exception as oError:\n            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Reddit",
        "sScriptName": "getRedditHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "RedditHelp",
        "sLogName": "getRedditHelp.log",
        "sZipName": "RedditHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.reddithelp.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.reddithelp.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.reddithelp.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.reddithelp.com/hc/en-us"'),
        "sFencePattern": r"^https://support\.reddithelp\.com/(hc/en-us|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n        try:\n            dPayload = json.loads(sText)\n            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n        except Exception as oError:\n            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Good Housekeeping",
        "sScriptName": "getGoodHousekeepingHelp.py",
        "sSystem": "the fulfilment contractor, magazine code GHK",
        "sFolder": "GoodHousekeepingHelp",
        "sLogName": "getGoodHousekeepingHelp.log",
        "sZipName": "GoodHousekeepingHelp.zip",
        "iMaxPages": 200,
        "nDelay": 1.5,
        "sSeeds": ('"https://w1.buysub.com/pubs/HR/GHK/GHK_FAQ.jsp?cds_mag_code=GHK",\n'
                   '              "https://w1.buysub.com/pubs/HR/GHK/FAQ_new.jsp?cds_mag_code=GHK"'),
        "sFencePattern": r"^https://w1\.buysub\.com/pubs/[A-Z0-9]{1,3}/GHK/(?!.*(RegistrationGateway|account_summary|login|signin|cofe_new|payment|renew_))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked questions|customer (service|care))",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Sports Illustrated",
        "sScriptName": "getSportsIllustratedHelp.py",
        "sSystem": "the fulfilment contractor, magazine code SPI",
        "sFolder": "SportsIllustratedHelp",
        "sLogName": "getSportsIllustratedHelp.log",
        "sZipName": "SportsIllustratedHelp.zip",
        "iMaxPages": 200,
        "nDelay": 1.5,
        "sSeeds": ('"https://w1.buysub.com/pubs/MT/SPI/SPI_FAQ.jsp?cds_mag_code=SPI",\n'
                   '              "https://w1.buysub.com/pubs/MT/SPI/FAQ_new.jsp?cds_mag_code=SPI",\n'
                   '              "https://w1.buysub.com/pubs/MT/SPI/Sitemap.jsp?cds_mag_code=SPI"'),
        "sFencePattern": r"^https://w1\.buysub\.com/pubs/[A-Z0-9]{1,3}/SPI/(?!.*(RegistrationGateway|account_summary|login|signin|cofe_new|payment|renew_))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked questions|customer (service|care))",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Jira",
        "sScriptName": "getJiraHelp.py",
        "sSystem": "Atlassian's own documentation site",
        "sFolder": "JiraHelp",
        "sLogName": "getJiraHelp.log",
        "sZipName": "JiraHelp.zip",
        "iMaxPages": 2000,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.atlassian.com/jira-software-cloud/",\n'
                   '              "https://support.atlassian.com/jira-software-cloud/docs/"'),
        "sFencePattern": r"^https://support\.atlassian\.com/jira-software-cloud/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(atlassian|jira)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Confluence",
        "sScriptName": "getConfluenceHelp.py",
        "sSystem": "Atlassian's own documentation site",
        "sFolder": "ConfluenceHelp",
        "sLogName": "getConfluenceHelp.log",
        "sZipName": "ConfluenceHelp.zip",
        "iMaxPages": 2000,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.atlassian.com/confluence-cloud/",\n'
                   '              "https://support.atlassian.com/confluence-cloud/docs/"'),
        "sFencePattern": r"^https://support\.atlassian\.com/confluence-cloud/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(atlassian|confluence)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Rocket Money",
        "sScriptName": "getRocketMoneyHelp.py",
        "sSystem": "Intercom",
        "sFolder": "RocketMoneyHelp",
        "sLogName": "getRocketMoneyHelp.log",
        "sZipName": "RocketMoneyHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.rocketmoney.com/en/",\n'
                   '              "https://help.rocketmoney.com/en/articles/934773-common-linking-issues"'),
        "sFencePattern": r"^https://help\.rocketmoney\.com/en(/|$)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(intercom|help center|<article|collections/)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Poe",
        "sScriptName": "getPoeHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "PoeHelp",
        "sLogName": "getPoeHelp.log",
        "sZipName": "PoeHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.poe.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://help.poe.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://help.poe.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://help.poe.com/hc/en-us"'),
        "sFencePattern": r"^https://help\.poe\.com/(hc/en-us|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Fire TV",
        "sScriptName": "getFireTvHelp.py",
        "sSystem": "Amazon's one help tree, held to Fire TV by a subject gate",
        "sFolder": "FireTvHelp",
        "sLogName": "getFireTvHelp.log",
        "sZipName": "FireTvHelp.zip",
        "iMaxPages": 500,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.amazon.com/gp/help/customer/display.html?nodeId=GHH5TUHA7677G4HJ",\n'
                   '              "https://www.amazon.com/gp/help/customer/display.html?nodeId=GYCLCP2N9RUB5G6R",\n'
                   '              "https://www.amazon.com/gp/help/customer/display.html?nodeId=G8ZS4V2RFVDTEPWZ"'),
        "sFencePattern": r"^https://www\.amazon\.com/gp/help/customer/display\.html\?nodeId=[A-Z0-9]+$",
        "sSubjectPattern": r"(fire tv|fire stick|firestick|fire television|alexa voice remote|omni|4k stick)",
        "sReadyPattern": r"(help|amazon)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Sword and Scale",
        "sScriptName": "getSwordAndScaleHelp.py",
        "sSystem": "Freshdesk",
        "sFolder": "SwordAndScaleHelp",
        "sLogName": "getSwordAndScaleHelp.log",
        "sZipName": "SwordAndScaleHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.swordandscale.com/support/home",\n'
                   '              "https://support.swordandscale.com/support/solutions"'),
        "sFencePattern": r"^https://support\.swordandscale\.com/support/(home|solutions)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(support/solutions|freshdesk|knowledge base|sword)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "The Moth",
        "sScriptName": "getMothHelp.py",
        "sSystem": "one page, served whole",
        "sFolder": "MothHelp",
        "sLogName": "getMothHelp.log",
        "sZipName": "MothHelp.zip",
        "iMaxPages": 20,
        "nDelay": 1.5,
        "sSeeds": '"https://www.themoth.org/about/faq"',
        "sFencePattern": r"^https://www\.themoth\.org/about/faq/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked|faq|story|moth)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "RISK!",
        "sScriptName": "getRiskShowHelp.py",
        "sSystem": "two pages, served whole",
        "sFolder": "RiskShowHelp",
        "sLogName": "getRiskShowHelp.log",
        "sZipName": "RiskShowHelp.zip",
        "iMaxPages": 20,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.risk-show.com/podcast/help/",\n'
                   '              "https://risk-show.com/faq/"'),
        "sFencePattern": r"^https://(www\.)?risk-show\.com/(podcast/help|faq)/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(podcast|faq|episode|risk)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "RISK!, second run",
        "sScriptName": "getRiskShowHelp2.py",
        "sSystem": "a handful of named pages, no crawling",
        "sFolder": "RiskShowHelp",
        "sLogName": "getRiskShowHelp2.log",
        "sZipName": "RiskShowHelp2.zip",
        "iMaxPages": 20,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.risk-show.com/podcast/help/",\n'
                   '              "https://www.risk-show.com/podcast/faq/",\n'
                   '              "https://www.risk-show.com/faq/",\n'
                   '              "https://www.risk-show.com/help/",\n'
                   '              "https://www.risk-show.com/support/",\n'
                   '              "https://www.risk-show.com/about-us/",\n'
                   '              "https://www.risk-show.com/contactus/",\n'
                   '              "https://www.risk-show.com/contact/"'),
        "sFencePattern": r"^https://(www\.)?risk-show\.com/(podcast/(help|faq)|faq|help|support|about-us|contact|contactus)/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(risk|podcast|story|contact)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Truepic",
        "sScriptName": "getTruepicHelp.py",
        "sSystem": "Intercom",
        "sFolder": "TruepicHelp",
        "sLogName": "getTruepicHelp.log",
        "sZipName": "TruepicHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.0,
        "sSeeds": '"https://help.truepic.com/en/"',
        "sFencePattern": r"^https://help\.truepic\.com/en(/|$)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(intercom|help center|<article|collections/)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Fire TV, second run",
        "sScriptName": "getFireTvHelp2.py",
        "sSystem": "Amazon's one help tree, held to Fire TV by a subject gate",
        "sFolder": "FireTvHelp",
        "sLogName": "getFireTvHelp2.log",
        "sZipName": "FireTvHelp2.zip",
        "iMaxPages": 1200,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.amazon.com/gp/help/customer/display.html?nodeId=GHH5TUHA7677G4HJ",\n'
                   '              "https://www.amazon.com/gp/help/customer/display.html?nodeId=GYCLCP2N9RUB5G6R",\n'
                   '              "https://www.amazon.com/gp/help/customer/display.html?nodeId=G8ZS4V2RFVDTEPWZ"'),
        "sFencePattern": r"^https://www\.amazon\.com/gp/help/customer/display\.html\?nodeId=[A-Z0-9]+$",
        "sSubjectPattern": r"(fire tv|fire stick|firestick|fire television|alexa voice remote|omni|4k stick|recast)",
        "sReadyPattern": r"(help|amazon)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # ECHO SHOW (1 December 2026): Jamal's new Echo Show 11 (2025 release), with VoiceView. Amazon's one help tree,
    # held to the Echo Show and the accessibility pages for Echo devices with a screen by a subject gate, as Fire TV
    # was. The four seeds were seen answering in Amazon's own help system that day: Support for Echo Show (202138870),
    # Accessibility for Alexa (GP97Y4RS3R5T7CCP), the Guide to the VoiceView Screen Reader on Your Echo Device with a
    # Screen (G202158220), and How to Set Up Your Echo Show 11 (2025 release) (TWt5KgH2NryrpzptJZ). Newer node ids mix
    # upper and lower case; the fence is matched without regard to case, so they pass. buildGuide's readEchoShow leaves
    # out pages written only for other models.
    {
        "sProduct": "Echo Show",
        "sScriptName": "getEchoShowHelp.py",
        "sSystem": "Amazon's one help tree, held to the Echo Show and its accessibility pages by a subject gate",
        "sFolder": "EchoShowHelp",
        "sZipName": "EchoShowHelp.zip",
        "iMaxPages": 900,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.amazon.com/gp/help/customer/display.html?nodeId=202138870",\n'
                   '              "https://www.amazon.com/gp/help/customer/display.html?nodeId=GP97Y4RS3R5T7CCP",\n'
                   '              "https://www.amazon.com/gp/help/customer/display.html?nodeId=G202158220",\n'
                   '              "https://www.amazon.com/gp/help/customer/display.html?nodeId=TWt5KgH2NryrpzptJZ"'),
        "sFencePattern": r"^https://www\.amazon\.com/gp/help/customer/display\.html\?nodeId=[A-Za-z0-9]+$",
        "sSubjectPattern": r"(echo show|voiceview|devices? with a screen|accessibility|vision|screen magnifier|show and tell|support for echo)",
        "sReadyPattern": r"(help|amazon)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Furnished Finder and KeyCheck",
        "sScriptName": "getFurnishedFinderHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "FurnishedFinderHelp",
        "sLogName": "getFurnishedFinderHelp.log",
        "sZipName": "FurnishedFinderHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.furnishedfinder.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.furnishedfinder.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.furnishedfinder.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.furnishedfinder.com/hc/en-us"'),
        "sFencePattern": r"^https://support\.furnishedfinder\.com/(hc/en-us|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
{
        "sProduct": "Sports Illustrated, second run",
        "sScriptName": "getSportsIllustratedHelp2.py",
        "sSystem": "the fulfilment contractor, more page names tried",
        "sFolder": "SportsIllustratedHelp",
        "sLogName": "getSportsIllustratedHelp2.log",
        "sZipName": "SportsIllustratedHelp2.zip",
        "iMaxPages": 200,
        "nDelay": 1.5,
        "sSeeds": ('"https://w1.buysub.com/pubs/MT/SPI/contact_cs_conf.jsp?cds_mag_code=SPI",\n'
                   '              "https://w1.buysub.com/pubs/MT/SPI/contact_cs_new.jsp?cds_mag_code=SPI",\n'
                   '              "https://w1.buysub.com/pubs/MT/SPI/SPI_FAQ2.jsp?cds_mag_code=SPI",\n'
                   '              "https://w1.buysub.com/pubs/MT/SPI/faq.jsp?cds_mag_code=SPI",\n'
                   '              "https://w1.buysub.com/pubs/MT/SPI/help.jsp?cds_mag_code=SPI",\n'
                   '              "https://w1.buysub.com/pubs/MT/SPI/customer_service.jsp?cds_mag_code=SPI",\n'
                   '              "https://w1.buysub.com/pubs/MT/SPI/SPI_customer_service.jsp?cds_mag_code=SPI",\n'
                   '              "https://w1.buysub.com/servlet/CSGateway?cds_mag_code=SPI"'),
        "sFencePattern": r"^https://w1\.buysub\.com/(pubs/[A-Z0-9]{1,3}/SPI/(?!.*(RegistrationGateway|account_summary|login|signin|cofe_new|payment|renew_))|servlet/CSGateway)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked questions|customer (service|care))",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "iHeartRadio",
        "sScriptName": "getIHeartHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "IHeartHelp",
        "sLogName": "getIHeartHelp.log",
        "sZipName": "IHeartHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.iheart.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://help.iheart.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://help.iheart.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://help.iheart.com/hc/en-us"'),
        "sFencePattern": r"^https://help\.iheart\.com/(hc/en-us|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Freedom Scientific",
        "sScriptName": "getFreedomScientificHelp.py",
        "sSystem": "the publisher's own support and training pages",
        "sFolder": "FreedomScientificHelp",
        "sLogName": "getFreedomScientificHelp.log",
        "sZipName": "FreedomScientificHelp.zip",
        "iMaxPages": 900,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.freedomscientific.com/support",\n'
                   '              "https://support.freedomscientific.com/SurfsUp/1-StartHere.htm",\n'
                   '              "https://support.freedomscientific.com/Services/TrainingAndCertification",\n'
                   '              "https://support.freedomscientific.com/teachers/lessons/7.1.1_WhatIsSurfsUp.htm",\n'
                   '              "https://www.freedomscientific.com/training/jaws/",\n'
                   '              "https://www.freedomscientific.com/training/"'),
        "sFencePattern": r"^https://(support|www)\.freedomscientific\.com/(?!.*(/downloads/|\.exe|\.msi|\.zip|\.dmg|/cart|/store))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(jaws|zoomtext|fusion|freedom scientific|surf)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Ablr",
        "sScriptName": "getAblrHelp.py",
        "sSystem": "the company's own reference pages",
        "sFolder": "AblrHelp",
        "sLogName": "getAblrHelp.log",
        "sZipName": "AblrHelp.zip",
        "iMaxPages": 200,
        "nDelay": 1.5,
        "sSeeds": ('"https://ablr360.com/faqs/",\n'
                   '              "https://ablr360.com/accessibility-dictionary/",\n'
                   '              "https://ablr360.com/welcome-to-ablr/",\n'
                   '              "https://ablr360.com/disability-inclusion/accessibility-training-sessions/",\n'
                   '              "https://ablr360.com/resources/"'),
        "sFencePattern": r"^https://(www\.)?ablr360\.com/(?!(wp-|category/|tag/|author/|podcast|news|press-release|20\d\d/))(faqs|accessibility-dictionary|welcome-to-ablr|resources|disability-inclusion|services|training)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(accessibility|ablr|disability)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Rolling Stone",
        "sScriptName": "getRollingStoneHelp.py",
        "sSystem": "one FAQ page, plus the fulfilment host tried by name",
        "sFolder": "RollingStoneHelp",
        "sLogName": "getRollingStoneHelp.log",
        "sZipName": "RollingStoneHelp.zip",
        "iMaxPages": 60,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.rollingstone.com/faq/",\n'
                   '              "https://w1.buysub.com/pubs/BA/RST/RST_FAQ.jsp?cds_mag_code=RST",\n'
                   '              "https://w1.buysub.com/pubs/BA/RST/FAQ_new.jsp?cds_mag_code=RST",\n'
                   '              "https://w1.buysub.com/pubs/BA/RST/contact_cs_conf.jsp?cds_mag_code=RST",\n'
                   '              "https://w1.buysub.com/pubs/BA/RST/Sitemap.jsp?cds_mag_code=RST"'),
        "sFencePattern": r"^https://(www\.rollingstone\.com/faq/?$|w1\.buysub\.com/pubs/[A-Z0-9]{1,3}/RST/(?!.*(RegistrationGateway|account_summary|login|signin|cofe_new|payment|renew_)))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked|faq|subscription|customer (service|care))",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Rolling Stone, second run",
        "sScriptName": "getRollingStoneHelp2.py",
        "sSystem": "one FAQ page, asked more patiently",
        "sFolder": "RollingStoneHelp",
        "sLogName": "getRollingStoneHelp2.log",
        "sZipName": "RollingStoneHelp2.zip",
        "iMaxPages": 60,
        "nDelay": 4.0,
        "sSeeds": ('"https://www.rollingstone.com/faq",\n'
                   '              "https://www.rollingstone.com/faq/",\n'
                   '              "https://rollingstone.com/faq/",\n'
                   '              "https://www.rollingstone.com/subscribe-faq/",\n'
                   '              "https://w1.buysub.com/pubs/BA/RST/RST_FAQ2.jsp?cds_mag_code=RST"'),
        "sFencePattern": r"^https://((www\.)?rollingstone\.com/(faq|subscribe-faq)/?$|w1\.buysub\.com/pubs/[A-Z0-9]{1,3}/RST/(?!.*(RegistrationGateway|account_summary|login|signin|cofe_new|payment|renew_)))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked|faq|subscription|customer (service|care))",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Udemy",
        "sScriptName": "getUdemyHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "UdemyHelp",
        "sLogName": "getUdemyHelp.log",
        "sZipName": "UdemyHelp.zip",
        "iMaxPages": 1200,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.udemy.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.udemy.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.udemy.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.udemy.com/hc/en-us"'),
        "sFencePattern": r"^https://support\.udemy\.com/(hc/en-us|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Khan Academy",
        "sScriptName": "getKhanAcademyHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "KhanAcademyHelp",
        "sLogName": "getKhanAcademyHelp.log",
        "sZipName": "KhanAcademyHelp.zip",
        "iMaxPages": 1200,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.khanacademy.org/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.khanacademy.org/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.khanacademy.org/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.khanacademy.org/hc/en-us"'),
        "sFencePattern": r"^https://support\.khanacademy\.org/(hc/en-us(?!/community)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
{
        "sProduct": "Rolling Stone, third run",
        "sScriptName": "getRollingStoneHelp3.py",
        "sSystem": "four named FAQ pages found by their own titles",
        "sFolder": "RollingStoneHelp",
        "sLogName": "getRollingStoneHelp3.log",
        "sZipName": "RollingStoneHelp3.zip",
        "iMaxPages": 60,
        "nDelay": 3.0,
        "sSeeds": ('"https://www.rollingstone.com/customer-service-subscriptions/",\n'
                   '              "https://www.rollingstone.com/digital-subscription-faq/",\n'
                   '              "https://www.rollingstone.com/app-faq/",\n'
                   '              "https://www.rollingstone.com/charts-faq/",\n'
                   '              "https://www.rollingstone.com/contact/"'),
        "sFencePattern": r"^https://(www\.)?rollingstone\.com/(customer-service-subscriptions|digital-subscription-faq|app-faq|charts-faq|contact)/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(subscription|faq|customer service|rolling stone)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Airbnb",
        "sScriptName": "getAirbnbHelp.py",
        "sSystem": "the publisher's own help articles, numbered",
        "sFolder": "AirbnbHelp",
        "sLogName": "getAirbnbHelp.log",
        "sZipName": "AirbnbHelp.zip",
        "iMaxPages": 1500,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.airbnb.com/help",\n'
                   '              "https://www.airbnb.com/help/home",\n'
                   '              "https://www.airbnb.com/help/article/832",\n'
                   '              "https://www.airbnb.com/help/article/1319"'),
        "sFencePattern": r"^https://www\.airbnb\.com/help(/|$)(?!.*(/contact|/feedback))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(airbnb|help center|host|reservation)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "T-Mobile",
        "sScriptName": "getTMobileHelp.py",
        "sSystem": "the publisher's own support tree",
        "sFolder": "TMobileHelp",
        "sLogName": "getTMobileHelp.log",
        "sZipName": "TMobileHelp.zip",
        "iMaxPages": 1200,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.t-mobile.com/support",\n'
                   '              "https://www.t-mobile.com/support/phones-tablets-devices",\n'
                   '              "https://www.t-mobile.com/support/plans-features",\n'
                   '              "https://www.t-mobile.com/support/account/accessibility-support"'),
        "sFencePattern": r"^https://www\.t-mobile\.com/support(/|$)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(t-mobile|support|account|device)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Verizon",
        "sScriptName": "getVerizonHelp.py",
        "sSystem": "the publisher's own support tree",
        "sFolder": "VerizonHelp",
        "sLogName": "getVerizonHelp.log",
        "sZipName": "VerizonHelp.zip",
        "iMaxPages": 1200,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.verizon.com/support/",\n'
                   '              "https://www.verizon.com/about/accessibility"'),
        "sFencePattern": r"^https://www\.verizon\.com/(support/|about/accessibility)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(verizon|support|account|device)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "AT&T",
        "sScriptName": "getAttHelp.py",
        "sSystem": "the publisher's own support tree",
        "sFolder": "AttHelp",
        "sLogName": "getAttHelp.log",
        "sZipName": "AttHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.att.com/support/",\n'
                   '              "https://www.att.com/support/wireless/",\n'
                   '              "https://www.att.com/support/article/wireless/KM1008618/"'),
        "sFencePattern": r"^https://www\.att\.com/support(/|$)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(at&t|att|support|wireless)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Internet Archive",
        "sScriptName": "getArchiveHelp.py",
        "sSystem": "the publisher's own help site, listing tried first",
        "sFolder": "ArchiveHelp",
        "sLogName": "getArchiveHelp.log",
        "sZipName": "ArchiveHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.5,
        "sSeeds": ('"https://help.archive.org/",\n'
                   '              "https://help.archive.org/hc/en-us",\n'
                   '              "https://help.archive.org/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://help.archive.org/help/"'),
        "sFencePattern": r"^https://help\.archive\.org/(?!.*(wp-json|/feed/?$|/comment))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(archive|help|wayback|item)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "shopDisney",
        "sScriptName": "getShopDisneyHelp.py",
        "sSystem": "one customer service page and what it links to",
        "sFolder": "ShopDisneyHelp",
        "sLogName": "getShopDisneyHelp.log",
        "sZipName": "ShopDisneyHelp.zip",
        "iMaxPages": 120,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.shopdisney.com/faq",\n'
                   '              "https://www.shopdisney.com/customer-service"'),
        "sFencePattern": r"^https://www\.shopdisney\.com/(faq|customer-service|help|shipping|returns|order)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(shopdisney|order|shipping|return|disney)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Airbnb, second run",
        "sScriptName": "getAirbnbHelp2.py",
        "sSystem": "the publisher's own help articles, resuming",
        "sFolder": "AirbnbHelp",
        "sLogName": "getAirbnbHelp2.log",
        "sZipName": "AirbnbHelp2.zip",
        "iMaxPages": 2600,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.airbnb.com/help",\n'
                   '              "https://www.airbnb.com/help/home",\n'
                   '              "https://www.airbnb.com/help/article/832"'),
        "sFencePattern": r"^https://www\.airbnb\.com/help(/|$)(?!.*(/contact|/feedback))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(airbnb|help center|host|reservation)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Verizon, second run",
        "sScriptName": "getVerizonHelp2.py",
        "sSystem": "the publisher's own support tree, resuming",
        "sFolder": "VerizonHelp",
        "sLogName": "getVerizonHelp2.log",
        "sZipName": "VerizonHelp2.zip",
        "iMaxPages": 3500,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.verizon.com/support/",\n'
                   '              "https://www.verizon.com/about/accessibility"'),
        "sFencePattern": r"^https://www\.verizon\.com/(support/|about/accessibility)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(verizon|support|account|device)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Handshake",
        "sScriptName": "getHandshakeHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "HandshakeHelp",
        "sLogName": "getHandshakeHelp.log",
        "sZipName": "HandshakeHelp.zip",
        "iMaxPages": 1500,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.joinhandshake.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.joinhandshake.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.joinhandshake.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.joinhandshake.com/hc/en-us"'),
        "sFencePattern": r"^https://support\.joinhandshake\.com/(hc/en-us(?!/community)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "CNBC",
        "sScriptName": "getCnbcHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "CnbcHelp",
        "sLogName": "getCnbcHelp.log",
        "sZipName": "CnbcHelp.zip",
        "iMaxPages": 1200,
        "nDelay": 1.0,
        "sSeeds": ('"https://cnbc.zendesk.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://cnbc.zendesk.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://cnbc.zendesk.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://cnbc.zendesk.com/hc/en-us"'),
        "sFencePattern": r"^https://cnbc\.zendesk\.com/(hc/en-us(?!/community)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "CQ Roll Call",
        "sScriptName": "getCqRollCallHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "CqRollCallHelp",
        "sLogName": "getCqRollCallHelp.log",
        "sZipName": "CqRollCallHelp.zip",
        "iMaxPages": 1200,
        "nDelay": 1.0,
        "sSeeds": ('"https://cqhelp.zendesk.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://cqhelp.zendesk.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://cqhelp.zendesk.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://cqhelp.zendesk.com/hc/en-us"'),
        "sFencePattern": r"^https://cqhelp\.zendesk\.com/(hc/en-us(?!/community)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Publication FAQs",
        "sScriptName": "getPublicationFaqs.py",
        "sSystem": "six named pages on five hosts",
        "sFolder": "PublicationFaqs",
        "sLogName": "getPublicationFaqs.log",
        "sZipName": "PublicationFaqs.zip",
        "iMaxPages": 60,
        "nDelay": 2.5,
        "sSeeds": ('"https://www.newyorker.com/about/faq",\n'
                   '              "https://www.wired.com/about/faq/",\n'
                   '              "https://w1.buysub.com/pubs/HR/ESQ/ESQ_FAQ.jsp?cds_mag_code=ESQ",\n'
                   '              "https://help.usatoday.com/",\n'
                   '              "https://www.macworld.com/faq",\n'
                   '              "https://www.pcworld.com/faq",\n'
                   '              "https://w1.buysub.com/pubs/N3/WIR/FAQ_new.jsp?cds_mag_code=WIR",\n'
                   '              "https://w1.buysub.com/pubs/N3/NYR/FAQ_new.jsp?cds_mag_code=NYR"'),
        "sFencePattern": r"^https://(www\.newyorker\.com/about/faq|www\.wired\.com/about/faq|help\.usatoday\.com/|www\.(macworld|pcworld)\.com/faq|w1\.buysub\.com/pubs/[A-Z0-9]{1,3}/(ESQ|WIR|NYR)/)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked|faq|subscription|customer (service|care))",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Google Meet",
        "sScriptName": "getGoogleMeetHelp.py",
        "sSystem": "Google's own help centre",
        "sFolder": "GoogleMeetHelp",
        "sLogName": "getGoogleMeetHelp.log",
        "sZipName": "GoogleMeetHelp.zip",
        "iMaxPages": 900,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.google.com/meet/?hl=en",\n'
                   '              "https://support.google.com/meet/answer/7317473?hl=en",\n'
                   '              "https://support.google.com/meet/topic/7306097?hl=en",\n'
                   '              "https://support.google.com/meet/answer/9302870?hl=en"'),
        "sFencePattern": r"^https://support\.google\.com/meet/(answer|topic)?",
        "sSubjectPattern": "",
        "sReadyPattern": r"(meet|google|meeting)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "IFTTT",
        "sScriptName": "getIftttHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "IftttHelp",
        "sLogName": "getIftttHelp.log",
        "sZipName": "IftttHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.ifttt.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://help.ifttt.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://help.ifttt.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://help.ifttt.com/hc/en-us"'),
        "sFencePattern": r"^https://help\.ifttt\.com/(hc/en-us(?!/community)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Zapier",
        "sScriptName": "getZapierHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "ZapierHelp",
        "sLogName": "getZapierHelp.log",
        "sZipName": "ZapierHelp.zip",
        "iMaxPages": 2000,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.zapier.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://help.zapier.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://help.zapier.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://help.zapier.com/hc/en-us"'),
        "sFencePattern": r"^https://help\.zapier\.com/(hc/en-us(?!/community)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Todoist",
        "sScriptName": "getTodoistHelp.py",
        "sSystem": "the publisher's own help site",
        "sFolder": "TodoistHelp",
        "sLogName": "getTodoistHelp.log",
        "sZipName": "TodoistHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.todoist.com/help",\n'
                   '              "https://www.todoist.com/help/articles"'),
        "sFencePattern": r"^https://www\.todoist\.com/help(/|$)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(todoist|task|project|help)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Microsoft To Do",
        "sScriptName": "getMicrosoftToDoHelp.py",
        "sSystem": "Microsoft's own support pages",
        "sFolder": "MicrosoftToDoHelp",
        "sLogName": "getMicrosoftToDoHelp.log",
        "sZipName": "MicrosoftToDoHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.microsoft.com/en-us/todo",\n'
                   '              "https://support.microsoft.com/en-us/office/microsoft-to-do-help"'),
        "sFencePattern": r"^https://support\.microsoft\.com/en-us/(todo|office/)",
        "sSubjectPattern": r"(to do|to-do|todo|task)",
        "sReadyPattern": r"(to do|task|microsoft)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "mpv",
        "sScriptName": "getMpvHelp.py",
        "sSystem": "the project's own reference manual",
        "sFolder": "MpvHelp",
        "sLogName": "getMpvHelp.log",
        "sZipName": "MpvHelp.zip",
        "iMaxPages": 40,
        "nDelay": 1.5,
        "sSeeds": ('"https://mpv.io/manual/stable/",\n'
                   '              "https://mpv.io/faq/",\n'
                   '              "https://mpv.io/installation/"'),
        "sFencePattern": r"^https://mpv\.io/(manual/stable|faq|installation)(/|$)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(mpv|player|option|playback)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Windows Media Player",
        "sScriptName": "getWindowsMediaPlayerHelp.py",
        "sSystem": "Microsoft's own support pages, held to the player by a subject gate",
        "sFolder": "WindowsMediaPlayerHelp",
        "sLogName": "getWindowsMediaPlayerHelp.log",
        "sZipName": "WindowsMediaPlayerHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.microsoft.com/en-us/windows/windows-media-player-d10303a5-896c-2ce2-53d4-5bd5b9fd888b",\n'
                   '              "https://support.microsoft.com/en-us/windows/media-player-in-windows-11-4a4a3e2a-3f1c-4d5a-8b1e-1a1b1c1d1e1f",\n'
                   '              "https://support.microsoft.com/en-us/windows/getting-started-with-media-player-8c0dcb4b-0d34-4dd1-9d1f-1e6a2f1a8a3a"'),
        "sFencePattern": r"^https://support\.microsoft\.com/en-us/(windows|topic|office)/",
        "sSubjectPattern": r"(media player|windows media|groove music|movies ?& ?tv)",
        "sReadyPattern": r"(media player|windows|microsoft)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Windows Media Player, second run",
        "sScriptName": "getWindowsMediaPlayerHelp2.py",
        "sSystem": "Microsoft's own support pages, seeded from addresses that exist",
        "sFolder": "WindowsMediaPlayerHelp",
        "sLogName": "getWindowsMediaPlayerHelp2.log",
        "sZipName": "WindowsMediaPlayerHelp2.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.microsoft.com/en-us/windows/help-in-windows-media-player-9b5f941d-466b-0573-d1f5-badff727b557",\n'
                   '              "https://support.microsoft.com/en-us/windows/windows-media-player-d10303a5-896c-2ce2-53d4-5bd5b9fd888b",\n'
                   '              "https://support.microsoft.com/en-us/windows/windows-media-player-on-windows-10-c7d62061-c106-6005-10c9-52bb8df98ef1",\n'
                   '              "https://support.microsoft.com/en-us/windows/apps/windowsmediaplayer/troubleshoot-windows-media-player-errors",\n'
                   '              "https://support.microsoft.com/en-us/topic/resources-for-troubleshooting-issues-in-windows-media-player-e638202d-ecdc-2154-2ea1-d129fc0f63b4",\n'
                   '              "https://support.microsoft.com/en-us/windows/experience/platform-variants/media-feature-pack-for-windows-n"'),
        "sFencePattern": r"^https://support\.microsoft\.com/en-us/(windows|topic)/",
        "sSubjectPattern": r"(media player|windows media|codec|groove music|movies ?& ?tv|media feature pack)",
        "sReadyPattern": r"(media player|windows|microsoft)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "EndNote",
        "sScriptName": "getEndNoteHelp.py",
        "sSystem": "the older online help, built in frames",
        "sFolder": "EndNoteHelp",
        "sLogName": "getEndNoteHelp.log",
        "sZipName": "EndNoteHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.myendnoteweb.com/help/en_us/ENW/help.htm",\n'
                   '              "https://www.myendnoteweb.com/help/en_us/ENW/hs_toc.htm",\n'
                   '              "https://www.myendnoteweb.com/help/en_us/ENW/hsr_home.htm"'),
        "sFencePattern": r"^https://www\.myendnoteweb\.com/help/en_us/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(endnote|reference|citation|library|help)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Mendeley",
        "sScriptName": "getMendeleyHelp.py",
        "sSystem": "Elsevier's support site",
        "sFolder": "MendeleyHelp",
        "sLogName": "getMendeleyHelp.log",
        "sZipName": "MendeleyHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.elsevier.support/mendeley",\n'
                   '              "https://www.elsevier.support/mendeley/topics",\n'
                   '              "https://www.mendeley.com/guides"'),
        "sFencePattern": r"^https://(www\.elsevier\.support/mendeley|www\.mendeley\.com/guides)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(mendeley|reference|citation|library)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "MiKTeX",
        "sScriptName": "getMiktexHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "MiktexHelp",
        "sLogName": "getMiktexHelp.log",
        "sZipName": "MiktexHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.5,
        "sSeeds": ('"https://miktex.org/docs",\n'
                   '              "https://docs.miktex.org/manual/",\n'
                   '              "https://miktex.org/faq",\n'
                   '              "https://miktex.org/howto"'),
        "sFencePattern": r"^https://(miktex\.org/(docs|faq|howto|kb)|docs\.miktex\.org/)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(miktex|tex|package|latex)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "TeX Live",
        "sScriptName": "getTexLiveHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "TexLiveHelp",
        "sLogName": "getTexLiveHelp.log",
        "sZipName": "TexLiveHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://tug.org/texlive/doc.html",\n'
                   '              "https://tug.org/texlive/",\n'
                   '              "https://tug.org/texlive/quickinstall.html"'),
        "sFencePattern": r"^https://tug\.org/texlive/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(tex live|texlive|install|package)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Typst",
        "sScriptName": "getTypstHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "TypstHelp",
        "sLogName": "getTypstHelp.log",
        "sZipName": "TypstHelp.zip",
        "iMaxPages": 900,
        "nDelay": 1.5,
        "sSeeds": ('"https://typst.app/docs/",\n'
                   '              "https://typst.app/docs/tutorial/",\n'
                   '              "https://typst.app/docs/reference/"'),
        "sFencePattern": r"^https://typst\.app/docs/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(typst|document|reference|tutorial)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "reveal.js",
        "sScriptName": "getRevealHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "RevealHelp",
        "sLogName": "getRevealHelp.log",
        "sZipName": "RevealHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://revealjs.com/",\n'
                   '              "https://revealjs.com/installation/",\n'
                   '              "https://revealjs.com/markdown/"'),
        "sFencePattern": r"^https://revealjs\.com/(?!.*(#|/pricing))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(reveal|slide|presentation|markdown)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # SCHEMA.ORG (30 November 2026, Jamal: "Please do an app help guide for schema.org"; JobTrail is to read schema.org's
    # JobPosting). Probed first: schema.org/docs/documents.html answered with the documentation's own list -- about,
    # getting started, the FAQ, how schema.org works, the schemas, the full type hierarchy, the data model, the style
    # guide, the extension mechanism, and the topic notes (datasets, health, hotels, autos, banks). LEFT OUT, by the
    # collection's rules: the developers' page and vocabulary downloads (developer material), the releases page (a
    # version history), the terms (legal), the usage statistics and the feedback form. The vocabulary itself is some
    # eight hundred type pages, each a table of properties; the guide keeps the twenty types DbDo's templates match --
    # JobPosting for JobTrail, Book for BookTrail, MusicAlbum for MusicTrail, RadioStation, Recipe and their kin --
    # rather than a reference manual nobody reads through.
    {
        "sProduct": "SchemaOrg",
        "sScriptName": "getSchemaOrgHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "SchemaOrgHelp",
        "sLogName": "getSchemaOrgHelp.log",
        "sZipName": "SchemaOrgHelp.zip",
        "iMaxPages": 120,
        "nDelay": 1.5,
        "sSeeds": ('"https://schema.org/docs/documents.html",\n'
                   '              "https://schema.org/docs/gs.html",\n'
                   '              "https://schema.org/docs/faq.html",\n'
                   '              "https://schema.org/Article",\n'
                   '              "https://schema.org/Book",\n'
                   '              "https://schema.org/CreativeWork",\n'
                   '              "https://schema.org/Dataset",\n'
                   '              "https://schema.org/Event",\n'
                   '              "https://schema.org/JobPosting",\n'
                   '              "https://schema.org/Movie",\n'
                   '              "https://schema.org/MusicAlbum",\n'
                   '              "https://schema.org/MusicGroup",\n'
                   '              "https://schema.org/MusicRecording",\n'
                   '              "https://schema.org/Organization",\n'
                   '              "https://schema.org/Person",\n'
                   '              "https://schema.org/Place",\n'
                   '              "https://schema.org/PodcastEpisode",\n'
                   '              "https://schema.org/PodcastSeries",\n'
                   '              "https://schema.org/PostalAddress",\n'
                   '              "https://schema.org/RadioStation",\n'
                   '              "https://schema.org/Recipe",\n'
                   '              "https://schema.org/Thing",\n'
                   '              "https://schema.org/VideoObject"'),
        "sFencePattern": r"^https://schema\.org/(docs/(?!developers|terms|feedback|releases|usage_stats)[a-z_-]+\.html|(Article|Book|CreativeWork|Dataset|Event|JobPosting|Movie|MusicAlbum|MusicGroup|MusicRecording|Organization|Person|Place|PodcastEpisode|PodcastSeries|PostalAddress|RadioStation|Recipe|Thing|VideoObject))$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(schema\.org|property|type|vocabulary)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "WeasyPrint",
        "sScriptName": "getWeasyPrintHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "WeasyPrintHelp",
        "sLogName": "getWeasyPrintHelp.log",
        "sZipName": "WeasyPrintHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://doc.courtbouillon.org/weasyprint/stable/",\n'
                   '              "https://doc.courtbouillon.org/weasyprint/stable/first_steps.html"'),
        "sFencePattern": r"^https://doc\.courtbouillon\.org/weasyprint/stable/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(weasyprint|pdf|css|document)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Quarto",
        "sScriptName": "getQuartoHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "QuartoHelp",
        "sLogName": "getQuartoHelp.log",
        "sZipName": "QuartoHelp.zip",
        "iMaxPages": 1500,
        "nDelay": 1.5,
        "sSeeds": ('"https://quarto.org/docs/guide/",\n'
                   '              "https://quarto.org/docs/get-started/",\n'
                   '              "https://quarto.org/docs/reference/"'),
        "sFencePattern": r"^https://quarto\.org/docs/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(quarto|document|render|markdown)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Calibre",
        "sScriptName": "getCalibreHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "CalibreHelp",
        "sLogName": "getCalibreHelp.log",
        "sZipName": "CalibreHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.5,
        "sSeeds": ('"https://manual.calibre-ebook.com/",\n'
                   '              "https://manual.calibre-ebook.com/gui.html"'),
        "sFencePattern": r"^https://manual\.calibre-ebook\.com/(?!(zh|et|pt|de|fr|es|it|ja|ru|nl|pl|tr|ko|cs|sv|fi|da|nb|uk|hu|ro|sr|sk|bg|el|he|ar|fa|hi|id|vi|th|ca|gl|eu)/)(?!.*(_static|_sources|_modules|generated/|/api))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(calibre|ebook|library|book)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Jupyter",
        "sScriptName": "getJupyterHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "JupyterHelp",
        "sLogName": "getJupyterHelp.log",
        "sZipName": "JupyterHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.5,
        "sSeeds": ('"https://docs.jupyter.org/en/latest/",\n'
                   '              "https://docs.jupyter.org/en/latest/start/index.html"'),
        "sFencePattern": r"^https://docs\.jupyter\.org/en/latest/(?!(contributing|community|projects)/)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(jupyter|notebook|kernel|install)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "TeX Live, second run",
        "sScriptName": "getTexLiveHelp2.py",
        "sSystem": "the project's own documentation, fenced away from the archive",
        "sFolder": "TexLiveHelp2",
        "sLogName": "getTexLiveHelp2.log",
        "sZipName": "TexLiveHelp2.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://tug.org/texlive/doc.html",\n'
                   '              "https://tug.org/texlive/",\n'
                   '              "https://tug.org/texlive/quickinstall.html",\n'
                   '              "https://tug.org/texlive/windows.html",\n'
                   '              "https://tug.org/texlive/upgrade.html"'),
        "sFencePattern": r"^https://tug\.org/texlive/([a-z0-9-]*\.html)?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(tex live|texlive|install|package)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Stack Overflow and Stack Exchange",
        "sScriptName": "getStackHelp.py",
        "sSystem": "the network's shared help centre, on both hosts",
        "sFolder": "StackHelp",
        "sLogName": "getStackHelp.log",
        "sZipName": "StackHelp.zip",
        "iMaxPages": 600,
        "nDelay": 2.0,
        "sSeeds": ('"https://stackoverflow.com/help",\n'
                   '              "https://stackoverflow.com/help/asking",\n'
                   '              "https://stackoverflow.com/help/whats-reputation",\n'
                   '              "https://stackoverflow.com/help/privileges"'),
        "sFencePattern": r"^https://stackoverflow\.com/help(/|$)(?!badges)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(help center|stack|question|answer|reputation)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "MediaWiki",
        "sScriptName": "getMediaWikiHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "MediaWikiHelp",
        "sLogName": "getMediaWikiHelp.log",
        "sZipName": "MediaWikiHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.mediawiki.org/wiki/Help:Contents",\n'
                   '              "https://www.mediawiki.org/wiki/Help:Formatting",\n'
                   '              "https://www.mediawiki.org/wiki/Help:Editing_pages"'),
        "sFencePattern": r"^https://www\.mediawiki\.org/wiki/Help:(?!.*(/|Special:))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(mediawiki|wiki|page|edit)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Org mode",
        "sScriptName": "getOrgModeHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "OrgModeHelp",
        "sLogName": "getOrgModeHelp.log",
        "sZipName": "OrgModeHelp.zip",
        "iMaxPages": 500,
        "nDelay": 1.5,
        "sSeeds": ('"https://orgmode.org/manual/",\n'
                   '              "https://orgmode.org/guide/",\n'
                   '              "https://orgmode.org/features.html"'),
        "sFencePattern": r"^https://orgmode\.org/(manual|guide|features\.html|quickstart\.html)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(org|emacs|document|outline)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # THREE SQLITE AND DATABASE TOOLS (6 December 2026, Jamal: "do app help guides for SQLiteStudio, DB Browser for
    # SQLite, and dbeaver -- also looking for learnings from each"). Each is gathered from its publisher's own
    # documentation: Letos's and DB Browser's GitHub wikis, and DBeaver's documentation site.
    #
    # LETOS, FORMERLY SQLITESTUDIO. The project was renamed in 2026 and its wiki moved with the repository to
    # pawelsalawa/letos; the user manual is a wiki page of contents linking a page a topic. Only top-level wiki pages are
    # in the fence (a page's history and comparisons are a level deeper); the reader leaves out pages for developers.
    {
        "sProduct": "Letos (formerly SQLiteStudio)",
        "sScriptName": "getLetosHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "LetosHelp",
        "sLogName": "getLetosHelp.log",
        "sZipName": "LetosHelp.zip",
        "iMaxPages": 150,
        "nDelay": 2.0,
        "sSeeds": ('"https://github.com/pawelsalawa/letos/wiki/User_Manual",\n'
                   '              "https://github.com/pawelsalawa/letos/wiki",\n'
                   '              "https://github.com/pawelsalawa/letos/wiki/FAQ"'),
        "sFencePattern": r"^https://github\.com/pawelsalawa/letos/wiki(/[^/?#]+)?/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(markdown-body|wiki)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # DB BROWSER FOR SQLITE. Its documentation is its GitHub wiki; the home page lists the pages for users and the pages
    # for its developers, and the reader keeps the users'.
    {
        "sProduct": "DB Browser for SQLite",
        "sScriptName": "getDbBrowserHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "DbBrowserHelp",
        "sLogName": "getDbBrowserHelp.log",
        "sZipName": "DbBrowserHelp.zip",
        "iMaxPages": 150,
        "nDelay": 2.0,
        "sSeeds": ('"https://github.com/sqlitebrowser/sqlitebrowser/wiki",\n'
                   '              "https://github.com/sqlitebrowser/sqlitebrowser/wiki/Keyboard-shortcuts",\n'
                   '              "https://github.com/sqlitebrowser/sqlitebrowser/wiki/Browse-Data"'),
        "sFencePattern": r"^https://github\.com/sqlitebrowser/sqlitebrowser/wiki(/[^/?#]+)?/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(markdown-body|wiki)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # DBEAVER. The documentation of DBeaver Community, the free edition, at dbeaver.com/docs/dbeaver/, the current
    # release only: the same pages are kept for each past release under a version number (24.3/, 25.1/), which the fence
    # leaves out. It has its own Accessibility Guide and shortcut lists, seeded so they come first.
    {
        "sProduct": "DBeaver",
        "sScriptName": "getDbeaverHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "DbeaverHelp",
        "sLogName": "getDbeaverHelp.log",
        "sZipName": "DbeaverHelp.zip",
        "iMaxPages": 1200,
        "nDelay": 1.0,
        "sSeeds": ('"https://dbeaver.com/docs/dbeaver/",\n'
                   '              "https://dbeaver.com/docs/dbeaver/Accessibility-Guide/",\n'
                   '              "https://dbeaver.com/docs/dbeaver/Shortcuts/"'),
        "sFencePattern": r"^https://dbeaver\.com/docs/dbeaver/(?!\d+\.\d+/)[^?#]*$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(dbeaver|md-content)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # NOTEPAD++ (5 December 2026). The Notepad++ guide of 30 July lost nearly every bit of inline code as it was made:
    # "Find Next (`F3`)" became "Find Next (0)", and the shortcuts, tag names and file names with it -- 141 lost in all.
    # It is gathered again from the manual's own site, a page a section, and built by buildGuide's readNotepadPlusPlus,
    # which keeps inline code. The seeds are the manual's own contents.
    {
        "sProduct": "Notepad++",
        "sScriptName": "getNotepadPlusPlusHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "NotepadPlusPlusHelp",
        "sLogName": "getNotepadPlusPlusHelp.log",
        "sZipName": "NotepadPlusPlusHelp.zip",
        "iMaxPages": 120,
        "nDelay": 1.5,
        "sSeeds": ('"https://npp-user-manual.org/docs/getting-started/",\n'
                   '              "https://npp-user-manual.org/docs/files/",\n'
                   '              "https://npp-user-manual.org/docs/editing/",\n'
                   '              "https://npp-user-manual.org/docs/searching/",\n'
                   '              "https://npp-user-manual.org/docs/views/",\n'
                   '              "https://npp-user-manual.org/docs/session/",\n'
                   '              "https://npp-user-manual.org/docs/function-list/",\n'
                   '              "https://npp-user-manual.org/docs/auto-completion/",\n'
                   '              "https://npp-user-manual.org/docs/programing-languages/",\n'
                   '              "https://npp-user-manual.org/docs/user-defined-language-system/",\n'
                   '              "https://npp-user-manual.org/docs/udl/introduction/",\n'
                   '              "https://npp-user-manual.org/docs/macros/",\n'
                   '              "https://npp-user-manual.org/docs/run-menu/",\n'
                   '              "https://npp-user-manual.org/docs/plugins/",\n'
                   '              "https://npp-user-manual.org/docs/plugin-communication/",\n'
                   '              "https://npp-user-manual.org/docs/command-prompt/",\n'
                   '              "https://npp-user-manual.org/docs/preferences/",\n'
                   '              "https://npp-user-manual.org/docs/config-files/",\n'
                   '              "https://npp-user-manual.org/docs/encoding/",\n'
                   '              "https://npp-user-manual.org/docs/themes/",\n'
                   '              "https://npp-user-manual.org/docs/binary-translation/",\n'
                   '              "https://npp-user-manual.org/docs/user-interface/",\n'
                   '              "https://npp-user-manual.org/docs/upgrading/",\n'
                   '              "https://npp-user-manual.org/docs/shell-extension/",\n'
                   '              "https://npp-user-manual.org/docs/ghost-typing/",\n'
                   '              "https://npp-user-manual.org/docs/other-resources/"'),
        "sFencePattern": r"^https://npp-user-manual\.org/docs/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(notepad|editing|search|plugin|macro)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Typora",
        "sScriptName": "getTyporaHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "TyporaHelp",
        "sLogName": "getTyporaHelp.log",
        "sZipName": "TyporaHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.typora.io/",\n'
                   '              "https://support.typora.io/Markdown-Reference/"'),
        "sFencePattern": r"^https://support\.typora\.io/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(typora|markdown|document|export)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Zettlr",
        "sScriptName": "getZettlrHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "ZettlrHelp",
        "sLogName": "getZettlrHelp.log",
        "sZipName": "ZettlrHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://docs.zettlr.com/en/",\n'
                   '              "https://docs.zettlr.com/en/getting-started/"'),
        "sFencePattern": r"^https://docs\.zettlr\.com/en/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(zettlr|markdown|document|project)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Mermaid",
        "sScriptName": "getMermaidHelp.py",
        "sSystem": "the project's own documentation",
        "sFolder": "MermaidHelp",
        "sLogName": "getMermaidHelp.log",
        "sZipName": "MermaidHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://mermaid.js.org/intro/",\n'
                   '              "https://mermaid.js.org/syntax/flowchart.html",\n'
                   '              "https://mermaid.js.org/ecosystem/tutorials.html"'),
        "sFencePattern": r"^https://mermaid\.js\.org/(?!(config|community)/)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(mermaid|diagram|chart|syntax)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Craigslist",
        "sScriptName": "getCraigslistHelp.py",
        "sSystem": "the site's own help pages",
        "sFolder": "CraigslistHelp",
        "sLogName": "getCraigslistHelp.log",
        "sZipName": "CraigslistHelp.zip",
        "iMaxPages": 400,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.craigslist.org/about/help/",\n'
                   '              "https://www.craigslist.org/about/scams",\n'
                   '              "https://www.craigslist.org/about/safety",\n'
                   '              "https://www.craigslist.org/about/prohibited",\n'
                   '              "https://www.craigslist.org/about/help/posting"'),
        "sFencePattern": r"^https://www\.craigslist\.org/about/(help|scams|safety|prohibited|charges|classified|craigslist_is_hiring|terms)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(craigslist|posting|account|help|scam)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "TaskRabbit",
        "sScriptName": "getTaskRabbitHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "TaskRabbitHelp",
        "sLogName": "getTaskRabbitHelp.log",
        "sZipName": "TaskRabbitHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.taskrabbit.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.taskrabbit.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.taskrabbit.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.taskrabbit.com/hc/en-us"'),
        "sFencePattern": r"^https://support\.taskrabbit\.com/(hc/en-us(?!/community)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Angi",
        "sScriptName": "getAngiHelp.py",
        "sSystem": "the one page of theirs that answers, and what it links to",
        "sFolder": "AngiHelp",
        "sLogName": "getAngiHelp.log",
        "sZipName": "AngiHelp.zip",
        "iMaxPages": 200,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.angi.com/faq.htm",\n'
                   '              "https://www.angi.com/membership.htm",\n'
                   '              "https://www.angi.com/about.htm"'),
        "sFencePattern": r"^https://www\.angi\.com/(faq|membership|aboutus|about\.htm|company/|terms|privacy)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(angi|angie|member|pro|review|question)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Mermaid accessibility page",
        "sScriptName": "getMermaidHelp2.py",
        "sSystem": "the one page the first fence wrongly refused",
        "sFolder": "MermaidHelp",
        "sLogName": "getMermaidHelp2.log",
        "sZipName": "MermaidHelp2.zip",
        "iMaxPages": 20,
        "nDelay": 1.5,
        "sSeeds": ('"https://mermaid.js.org/config/accessibility.html",\n'
                   '              "https://mermaid.js.org/config/theming.html",\n'
                   '              "https://mermaid.js.org/config/usage.html"'),
        "sFencePattern": r"^https://mermaid\.js\.org/config/(accessibility|theming|usage|math|img-size|directives)\.html$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(mermaid|diagram|accessib|theme)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "NVDA user guide",
        "sScriptName": "getNvdaUserGuide.py",
        "sSystem": "NV Access's own documentation",
        "sFolder": "NvdaHelp",
        "sLogName": "getNvdaUserGuide.log",
        "sZipName": "NvdaHelp.zip",
        "iMaxPages": 40,
        "nDelay": 1.5,
        "sSeeds": ('"https://download.nvaccess.org/documentation/userGuide.html",\n'
                   '              "https://download.nvaccess.org/documentation/keyCommands.html",\n'
                   '              "https://download.nvaccess.org/documentation/changes.html"'),
        "sFencePattern": r"^https://download\.nvaccess\.org/documentation/(userGuide|keyCommands|changes)\.html$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(nvda|screen reader|nv access)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "NVDA developer documentation",
        "sScriptName": "getNvdaDeveloperDocs.py",
        "sSystem": "NV Access's developer guide, and the add-on guide if it answers",
        "sFolder": "NvdaDevHelp",
        "sLogName": "getNvdaDeveloperDocs.log",
        "sZipName": "NvdaDevHelp.zip",
        "iMaxPages": 120,
        "nDelay": 1.5,
        "sSeeds": ('"https://download.nvaccess.org/documentation/developerGuide.html",\n'
                   '              "https://addonteam.github.io/DevGuide/",\n'
                   '              "https://addonteam.github.io/DevGuide/dev-guide.html",\n'
                   '              "https://github.com/nvdaaddons/DevGuide/blob/master/dev-guide.md",\n'
                   '              "https://www.nvaccess.org/files/nvda/documentation/developerGuide.html"'),
        "sFencePattern": r"^https://(download\.nvaccess\.org/documentation/developerGuide\.html|www\.nvaccess\.org/files/nvda/documentation/developerGuide\.html|addonteam\.github\.io/DevGuide|github\.com/nvdaaddons/DevGuide)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(nvda|add-?on|plugin|developer)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "NVDA add-on development guide",
        "sScriptName": "getNvdaAddonGuide.py",
        "sSystem": "the add-on team's wiki, where the guide actually lives",
        "sFolder": "NvdaDevHelp",
        "sLogName": "getNvdaAddonGuide.log",
        "sZipName": "NvdaAddonHelp.zip",
        "iMaxPages": 120,
        "nDelay": 1.5,
        "sSeeds": ('"https://github.com/nvdaaddons/DevGuide/wiki/NVDA-Add-on-Development-Guide",\n'
                   '              "https://github.com/nvdaaddons/DevGuide/wiki",\n'
                   '              "https://addons.nvda-project.org/devDocs/devDocs.en.html"'),
        "sFencePattern": r"^https://(github\.com/nvdaaddons/DevGuide/wiki(?!.*(/_|_history|/[0-9a-f]{40}))|addons\.nvda-project\.org/devDocs/)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(add-?on|nvda|plugin|guide)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Windows Narrator",
        "sScriptName": "getNarratorHelp.py",
        "sSystem": "Microsoft's complete guide to Narrator",
        "sFolder": "NarratorHelp",
        "sLogName": "getNarratorHelp.log",
        "sZipName": "NarratorHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.microsoft.com/en-us/windows/complete-guide-to-narrator-e4397a0d-ef4f-b386-d8ae-c172f109bdb1",\n'
                   '              "https://support.microsoft.com/en-us/accessibility/windows/narrator/complete-guide-to-narrator",\n'
                   '              "https://support.microsoft.com/en-us/windows/chapter-1-introducing-narrator-af1ad9b1-8e07-1b04-a9b3-b8e60b0c088a",\n'
                   '              "https://support.microsoft.com/en-us/windows/appendix-a-supported-languages-and-voices-4486e345-7730-53da-fcfe-55cc64300f01"'),
        "sFencePattern": r"^https://support\.microsoft\.com/en-us/(windows|accessibility/windows|topic)/",
        "sSubjectPattern": r"(narrator|screen reader|braille|speech|voice access)",
        "sReadyPattern": r"(narrator|windows|microsoft)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Plain language",
        "sScriptName": "getPlainLanguageHelp.py",
        "sSystem": "the United States government's plain-language guidance, at its new home",
        "sFolder": "PlainLanguageHelp",
        "sLogName": "getPlainLanguageHelp.log",
        "sZipName": "PlainLanguageHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://digital.gov/guides/plain-language/",\n'
                   '              "https://digital.gov/topics/plain-language/",\n'
                   '              "https://digital.gov/guides/plain-language/write-for-your-audience/",\n'
                   '              "https://digital.gov/guides/plain-language/plain-language-checklist/"'),
        "sFencePattern": r"^https://digital\.gov/(guides/plain-language|topics/plain-language)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(plain language|writing|audience|guideline)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Android accessibility, including Lookout",
        "sScriptName": "getLookoutHelp.py",
        "sSystem": "Google's Android accessibility help centre",
        "sFolder": "LookoutHelp",
        "sLogName": "getLookoutHelp.log",
        "sZipName": "LookoutHelp.zip",
        "iMaxPages": 500,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.google.com/accessibility/android/answer/9031274?hl=en",\n'
                   '              "https://support.google.com/accessibility/android/?hl=en",\n'
                   '              "https://support.google.com/accessibility/android/topic/6007234?hl=en",\n'
                   '              "https://support.google.com/accessibility/android/answer/6283677?hl=en"'),
        "sFencePattern": r"^https://support\.google\.com/accessibility/android/(answer|topic)?",
        "sSubjectPattern": "",
        "sReadyPattern": r"(lookout|talkback|accessibility|android)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "VDScan",
        "sScriptName": "getVdscanHelp.py",
        "sSystem": "the publisher's own site and its help host, whichever answers",
        "sFolder": "VdscanHelp",
        "sLogName": "getVdscanHelp.log",
        "sZipName": "VdscanHelp.zip",
        "iMaxPages": 200,
        "nDelay": 2.0,
        "sSeeds": ('"https://vdscan.app/",\n'
                   '              "https://vdscan.app/help",\n'
                   '              "https://vdscan.app/support",\n'
                   '              "https://www.voicedream.com/support/",\n'
                   '              "https://help.voicedream.com/"'),
        "sFencePattern": r"^https://(vdscan\.app/|(www\.)?voicedream\.com/(support|help)|help\.voicedream\.com/)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(vdscan|voice dream|scan|ocr|reader)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "MakeMKV",
        "sScriptName": "getMakeMkvHelp.py",
        "sSystem": "the publisher's own online help",
        "sFolder": "MakeMkvHelp",
        "sLogName": "getMakeMkvHelp.log",
        "sZipName": "MakeMkvHelp.zip",
        "iMaxPages": 200,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.makemkv.com/onlinehelp/",\n'
                   '              "https://www.makemkv.com/developers/",\n'
                   '              "https://www.makemkv.com/developers/usage.txt",\n'
                   '              "https://www.makemkv.com/faq/"'),
        "sFencePattern": r"^https://www\.makemkv\.com/(onlinehelp|developers|faq)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(makemkv|disc|title|mkv|drive)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Envision",
        "sScriptName": "getEnvisionHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "EnvisionHelp",
        "sLogName": "getEnvisionHelp.log",
        "sZipName": "EnvisionHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.letsenvision.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.letsenvision.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.letsenvision.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.letsenvision.com/hc/en-us"'),
        "sFencePattern": r"^https://support\.letsenvision\.com/(hc/en-us(?!/community)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Suno",
        "sScriptName": "getSunoHelp.py",
        "sSystem": "the publisher's own help site",
        "sFolder": "SunoHelp",
        "sLogName": "getSunoHelp.log",
        "sZipName": "SunoHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.5,
        "sSeeds": ('"https://help.suno.com/en/",\n'
                   '              "https://help.suno.com/",\n'
                   '              "https://help.suno.com/en/collections",\n'
                   '              "https://help.suno.com/en/articles/2551617"'),
        "sFencePattern": r"^https://help\.suno\.com/(en(/|$)|$)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(suno|song|music|credit|prompt)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Jammable",
        "sScriptName": "getJammableHelp.py",
        "sSystem": "whichever of its help addresses answers",
        "sFolder": "JammableHelp",
        "sLogName": "getJammableHelp.log",
        "sZipName": "JammableHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://help.jammable.com/en/",\n'
                   '              "https://help.jammable.com/",\n'
                   '              "https://www.jammable.com/help",\n'
                   '              "https://support.jammable.com/",\n'
                   '              "https://www.jammable.com/faq"'),
        "sFencePattern": r"^https://(help\.jammable\.com/|support\.jammable\.com/|(www\.)?jammable\.com/(help|faq|support))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(jammable|voice|cover|model|song)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "ElevenLabs",
        "sScriptName": "getElevenLabsHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "ElevenLabsHelp",
        "sLogName": "getElevenLabsHelp.log",
        "sZipName": "ElevenLabsHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.elevenlabs.io/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://help.elevenlabs.io/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://help.elevenlabs.io/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://help.elevenlabs.io/hc/en-us"'),
        "sFencePattern": r"^https://help\.elevenlabs\.io/(hc/en-us(?!/(community|requests))|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Udio",
        "sScriptName": "getUdioHelp.py",
        "sSystem": "whichever of its help addresses answers",
        "sFolder": "UdioHelp",
        "sLogName": "getUdioHelp.log",
        "sZipName": "UdioHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://help.udio.com/en/",\n'
                   '              "https://help.udio.com/",\n'
                   '              "https://support.udio.com/",\n'
                   '              "https://www.udio.com/help",\n'
                   '              "https://udio.com/faq"'),
        "sFencePattern": r"^https://(help\.udio\.com/|support\.udio\.com/|(www\.)?udio\.com/(help|faq|support))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(udio|song|music|credit|prompt)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Bitwarden",
        "sScriptName": "getBitwardenHelp.py",
        "sSystem": "the publisher's own help centre",
        "sFolder": "BitwardenHelp",
        "sLogName": "getBitwardenHelp.log",
        "sZipName": "BitwardenHelp.zip",
        "iMaxPages": 900,
        "nDelay": 1.5,
        "sSeeds": ('"https://bitwarden.com/help/",\n'
                   '              "https://bitwarden.com/help/getting-started-webvault/",\n'
                   '              "https://bitwarden.com/help/password-manager-overview/"'),
        "sFencePattern": r"^https://bitwarden\.com/help/(?!(api|contributing|release-notes|self-host|deploy|install-on|kubernetes|cli|scim|directory-connector|sdk|secrets-manager-cli|public-api))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(bitwarden|vault|password|item|login)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Gmail",
        "sScriptName": "getGmailHelp.py",
        "sSystem": "Google's own help centre",
        "sFolder": "GmailHelp",
        "sLogName": "getGmailHelp.log",
        "sZipName": "GmailHelp.zip",
        "iMaxPages": 900,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.google.com/mail/?hl=en",\n'
                   '              "https://support.google.com/mail/answer/6579?hl=en",\n'
                   '              "https://support.google.com/mail/topic/7065107?hl=en",\n'
                   '              "https://support.google.com/mail/answer/7190?hl=en"'),
        "sFencePattern": r"^https://support\.google\.com/mail/(answer|topic)?",
        "sSubjectPattern": "",
        "sReadyPattern": r"(gmail|mail|inbox|message)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "HumanWare",
        "sScriptName": "getHumanWareHelp.py",
        "sSystem": "the publisher's own support pages and user guides",
        "sFolder": "HumanWareHelp",
        "sLogName": "getHumanWareHelp.log",
        "sZipName": "HumanWareHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.humanware.com/en-usa/support",\n'
                   '              "https://www.humanware.com/en-usa/support",\n'
                   '              "https://support.humanware.com/en-canada/support/victor_reader_stream_user_guide",\n'
                   '              "https://www.humanware.com/en-usa/support/victor_reader_stream_2/victor_reader_stream_2_faq",\n'
                   '              "https://www.humanware.com/wp-content/uploads/2024/11/Victor-Reader-Stream-User-Guide.html"'),
        "sFencePattern": r"^https://(support\.humanware\.com/en-(usa|canada)/|www\.humanware\.com/(en-usa/support|wp-content/uploads/[0-9]{4}/[0-9]{2}/(?!(AR|DA|NL|DE|ES|IT|PT|SV|NO|FI|PL|JA|ZH|KO|RU)-)[A-Za-z0-9-]+\.html))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(humanware|victor|braille|stream|support)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Remote Incident Manager",
        "sScriptName": "getRimHelp.py",
        "sSystem": "the product's own manual site",
        "sFolder": "RimHelp",
        "sLogName": "getRimHelp.log",
        "sZipName": "RimHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://manual.getrim.app/",\n'
                   '              "https://manual.getrim.app/mobile/",\n'
                   '              "https://manual.getrim.app/windows/",\n'
                   '              "https://manual.getrim.app/mac/",\n'
                   '              "https://pneumasolutions.com/remote-incident-manager-rim/"'),
        "sFencePattern": r"^https://(manual\.getrim\.app/|pneumasolutions\.com/remote-incident-manager)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(rim|remote incident|controller|target|session)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Google Forms",
        "sScriptName": "getGoogleFormsHelp.py",
        "sSystem": "Google's editors help centre, held to Forms by a subject gate",
        "sFolder": "GoogleFormsHelp",
        "sLogName": "getGoogleFormsHelp.log",
        "sZipName": "GoogleFormsHelp.zip",
        "iMaxPages": 500,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.google.com/docs/topic/9055404?hl=en",\n'
                   '              "https://support.google.com/docs/answer/6281888?hl=en",\n'
                   '              "https://support.google.com/docs/answer/2839737?hl=en",\n'
                   '              "https://support.google.com/docs/answer/2917686?hl=en"'),
        "sFencePattern": r"^https://support\.google\.com/docs/(answer|topic)?",
        "sSubjectPattern": r"(\bforms?\b|\bquiz|\bsurvey|\bresponses?\b)",
        "sReadyPattern": r"(form|google|docs)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Microsoft Forms",
        "sScriptName": "getMicrosoftFormsHelp.py",
        "sSystem": "Microsoft's support pages, held to Forms by a subject gate",
        "sFolder": "MicrosoftFormsHelp",
        "sLogName": "getMicrosoftFormsHelp.log",
        "sZipName": "MicrosoftFormsHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.microsoft.com/en-us/forms",\n'
                   '              "https://support.microsoft.com/en-us/office/create-a-form-with-microsoft-forms-4ffb64cc-7d5d-402f-b82e-b1d49418fd9d",\n'
                   '              "https://support.microsoft.com/en-us/office/microsoft-forms-help-and-learning-7145d8e0-f4de-4bd0-a4b7-fbc9d4e8a90f"'),
        "sFencePattern": r"^https://support\.microsoft\.com/en-us/(office|forms|topic)",
        "sSubjectPattern": r"(forms?|quiz|survey|response)",
        "sReadyPattern": r"(forms|microsoft|quiz)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Muse",
        "sScriptName": "getMuseHelp.py",
        "sSystem": "Meta's help centre for Muse, whichever address answers",
        "sFolder": "MuseHelp",
        "sLogName": "getMuseHelp.log",
        "sZipName": "MuseHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://help.meta.com/muse/",\n'
                   '              "https://muse.ai/help",\n'
                   '              "https://www.muse.ai/help",\n'
                   '              "https://help.meta.com/",\n'
                   '              "https://muse.ai/faq"'),
        "sFencePattern": r"^https://(help\.meta\.com/|(www\.)?muse\.ai/(help|support|faq))",
        "sSubjectPattern": r"(muse|agent|connector|secure vm|subscription)",
        "sReadyPattern": r"(muse|meta|agent|help)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
{
        "sProduct": "Muse, second run",
        "sScriptName": "getMuseHelp2.py",
        "sSystem": "the Meta Help Center section where Muse actually lives",
        "sFolder": "MuseHelp",
        "sLogName": "getMuseHelp2.log",
        "sZipName": "MuseHelp2.zip",
        "iMaxPages": 400,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.meta.com/help/artificial-intelligence/1687253048996149/",\n'
                   '              "https://www.meta.com/help/artificial-intelligence/1047255454427887/",\n'
                   '              "https://www.meta.com/help/artificial-intelligence/",\n'
                   '              "https://ai.meta.com/muse/"'),
        "sFencePattern": r"^https://(www\.meta\.com/help/artificial-intelligence/|ai\.meta\.com/muse)",
        "sSubjectPattern": r"(muse|agent|connector|virtual machine|subscription|approval)",
        "sReadyPattern": r"(muse|meta|agent|connector)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "BrailleBlaster",
        "sScriptName": "getBrailleBlasterHelp.py",
        "sSystem": "the publisher's own user guide",
        "sFolder": "BrailleBlasterHelp",
        "sLogName": "getBrailleBlasterHelp.log",
        "sZipName": "BrailleBlasterHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://brailleblaster.org/userGuide.php",\n'
                   '              "https://www.brailleblaster.org/",\n'
                   '              "https://brailleblaster.org/faq.php"'),
        "sFencePattern": r"^https://(www\.)?brailleblaster\.org/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(braille|blaster|document|translat)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Paperback",
        "sScriptName": "getPaperbackHelp.py",
        "sSystem": "the publisher's own documentation",
        "sFolder": "PaperbackHelp",
        "sLogName": "getPaperbackHelp.log",
        "sZipName": "PaperbackHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://paperback.dev/docs/",\n'
                   '              "https://paperback.dev/",\n'
                   '              "https://paperback.dev/help/"'),
        "sFencePattern": r"^https://paperback\.dev/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(paperback|book|read|library)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Hartgen Consultancy",
        "sScriptName": "getHartgenHelp.py",
        "sSystem": "one publisher, three products: J-Say, Leasey and the Zoom scripts",
        "sFolder": "HartgenHelp",
        "sLogName": "getHartgenHelp.log",
        "sZipName": "HartgenHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://hartgenconsultancy.com/leaseycentral/",\n'
                   '              "https://hartgenconsultancy.com/j-say/",\n'
                   '              "https://hartgenconsultancy.com/zoom-professional-scripts/",\n'
                   '              "https://hartgenconsultancy.com/support/"'),
        "sFencePattern": r"^https://(www\.)?hartgenconsultancy\.com/(?!(cart|checkout|my-account|product/|shop|basket))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(leasey|j-say|jaws|zoom|script|support)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Get Accessible Apps",
        "sScriptName": "getAccessibleAppsHelp.py",
        "sSystem": "one publisher, two products: CAPTCHA Be Gone and QRead",
        "sFolder": "AccessibleAppsHelp",
        "sLogName": "getAccessibleAppsHelp.log",
        "sZipName": "AccessibleAppsHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://getaccessibleapps.com/",\n'
                   '              "https://getaccessibleapps.com/qread/",\n'
                   '              "https://getaccessibleapps.com/captchabegone/",\n'
                   '              "https://getaccessibleapps.com/support/"'),
        "sFencePattern": r"^https://(www\.)?getaccessibleapps\.com/(?!(cart|checkout|my-account|shop))",
        "sSubjectPattern": "",
        "sReadyPattern": r"(qread|captcha|accessible|document|read)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "ACB Link",
        "sScriptName": "getAcbLinkHelp.py",
        "sSystem": "the publisher's own help pages",
        "sFolder": "AcbLinkHelp",
        "sLogName": "getAcbLinkHelp.log",
        "sZipName": "AcbLinkHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://link.acb.org/",\n'
                   '              "https://link.acb.org/help",\n'
                   '              "https://link.acb.org/faq",\n'
                   '              "https://www.acb.org/acb-link"'),
        "sFencePattern": r"^https://(link\.acb\.org/|(www\.)?acb\.org/acb-link)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(acb|link|app|stream|event)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "TifloAcosta",
        "sScriptName": "getTifloAcostaHelp.py",
        "sSystem": "the app's own library of guides",
        "sFolder": "TifloAcostaHelp",
        "sLogName": "getTifloAcostaHelp.log",
        "sZipName": "TifloAcostaHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.5,
        "sSeeds": ('"https://tifloacosta.com/",\n'
                   '              "https://tifloacosta.com/guias",\n'
                   '              "https://tifloacosta.com/en/",\n'
                   '              "https://tifloacosta.com/en/guides"'),
        "sFencePattern": r"^https://(www\.)?tifloacosta\.com/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(tiflo|guia|guide|iphone|voiceover)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Start Testing",
        "sScriptName": "getStartTestingHelp.py",
        "sSystem": "the publisher's own site",
        "sFolder": "StartTestingHelp",
        "sLogName": "getStartTestingHelp.log",
        "sZipName": "StartTestingHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://starttesting.net/",\n'
                   '              "https://starttesting.net/help",\n'
                   '              "https://starttesting.net/docs"'),
        "sFencePattern": r"^https://(www\.)?starttesting\.net/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(test|start|accessib|screen reader)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "GLOW Accessibility Toolkit",
        "sScriptName": "getGlowHelp.py",
        "sSystem": "the BITS site that publishes it",
        "sFolder": "GlowHelp",
        "sLogName": "getGlowHelp.log",
        "sZipName": "GlowHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://bits-acb.org/",\n'
                   '              "https://bits-acb.org/glow",\n'
                   '              "https://bits-acb.org/resources"'),
        "sFencePattern": r"^https://(www\.)?bits-acb\.org/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(glow|toolkit|accessib|bits)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Quill",
        "sScriptName": "getQuillHelp.py",
        "sSystem": "one publisher, Community Access, and its whole family of apps",
        "sFolder": "QuillHelp",
        "sLogName": "getQuillHelp.log",
        "sZipName": "QuillHelp.zip",
        # THE WHOLE QUILL FAMILY (10 December 2026, Jamal: "ensure there are app help guides for all Quill apps").
        # September's gathering made one guide of QUILL and Quill Radio. Community Access now publishes a user guide,
        # tutorials, a keyboard reference and release notes for each of its apps under quillforall.org/docs -- QUILL,
        # QUILL Lite, Quill Radio, Quill Weather, QUILL Scan and Quill Converter -- so each app's pages are seeds and
        # buildGuide makes a guide of each. The EPUB copies of the same guides, the downloads, the product
        # requirements and the project's own pages (contributing, governance) are fenced out.
        "iMaxPages": 600,
        "nDelay": 1.5,
        "sSeeds": ('"https://quillforall.org/",\n'
                   '              "https://quillforall.org/docs.html",\n'
                   '              "https://quillforall.org/faq.html",\n'
                   '              "https://quillforall.org/tutorials/index.html",\n'
                   '              "https://quillforall.org/docs/userguide.html",\n'
                   '              "https://quillforall.org/quilllite.html",\n'
                   '              "https://quillforall.org/docs/quilllite-userguide.html",\n'
                   '              "https://quillforall.org/docs/quilllite-tutorials.html",\n'
                   '              "https://quillforall.org/docs/quilllite-ai-guide.html",\n'
                   '              "https://quillforall.org/radio.html",\n'
                   '              "https://quillforall.org/docs/radio-userguide.html",\n'
                   '              "https://quillforall.org/docs/radio-tutorials.html",\n'
                   '              "https://quillforall.org/weather/",\n'
                   '              "https://quillforall.org/docs/weather-userguide.html",\n'
                   '              "https://quillforall.org/docs/weather-tutorials.html",\n'
                   '              "https://quillforall.org/scan/",\n'
                   '              "https://quillforall.org/docs/quillscan-userguide.html",\n'
                   '              "https://quillforall.org/docs/quillscan-keyboard-reference.html",\n'
                   '              "https://quillforall.org/converter.html",\n'
                   '              "https://quillforall.org/docs/converter-userguide.html",\n'
                   '              "https://quillforall.org/docs/converter-keyboard-reference.html",\n'
                   # QUILLVILLE (30 December 2026): the family's own installer and updater, opened on 24 December.
                   '              "https://quillforall.org/quillville/",\n'
                   '              "https://quillforall.org/docs/quillville-userguide.html",\n'
                   '              "https://quillforall.org/docs/quillville-key-card.html",\n'
                   '              "https://quillforall.org/docs/quillville-release-notes.html",\n'
                   '              "https://quillforall.org/docs/quillville-changelog.html",\n'
                   # FROM THE PROJECT'S REPOSITORY (31 December 2026). The site stopped linking these in December, and
                   # QuillPress's guide lost 49,000 words, though the project still keeps them: the QuillPress manual,
                   # the GitHub Workbench reference, and QUILL's dictation and voice references. QUILL Tasks is new.
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-01-getting-started.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-02-the-workbench.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-03-writing-and-publishing.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-04-blocks.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-05-pictures-and-media.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-06-comments-people-and-menus.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-07-checking.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-08-running-your-site.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-09-moving-and-copying.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-10-shop-events-seo-memberships.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-11-writing-forms.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-12-forms-on-the-web-and-paper.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-13-forms-in-the-workbench.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-14-quill-lite.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-15-troubleshooting.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-16-keys.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-17-workbench-reference.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-appendix-a-features.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/wordpress-and-forms/wordpress-forms-guide.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/github/workbench-reference.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/dictation-commands.html",\n'
                   '              "https://raw.githubusercontent.com/Community-Access/quill/main/docs/user%20guide/voice-interaction.html",\n'
                   '              "https://quillforall.org/docs/quilltasks-userguide.html",\n'
                   '              "https://quillforall.org/docs/guide/tasks-guide-01-your-first-task.html",\n'
                   '              "https://quillforall.org/docs/guide/tasks-guide-02-try-sync.html",\n'
                   '              "https://quillforall.org/docs/guide/tasks-guide-03-replace-a-device.html"'),
        "sFencePattern": r"^https://(www\.)?quillforall\.org/(?!.*\.(epub|zip|exe|msi|mp3|m4a|pdf)(\?|#|$))(?!.*(-prd\.html|contributing|governance))"
                         r"|^https://raw\.githubusercontent\.com/Community-Access/quill/main/docs/(user(%20| )guide/(wordpress-and-forms/wordpress-forms-[a-z0-9-]+|dictation-commands|voice-interaction)|github/workbench-reference)\.html$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(quill|read|radio|weather|scan|convert)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "TTCom",
        "sScriptName": "getTtcomHelp.py",
        "sSystem": "the author's own documentation",
        "sFolder": "TtcomHelp",
        "sLogName": "getTtcomHelp.log",
        "sZipName": "TtcomHelp.zip",
        # MORE OF DOUG LEE'S PAGES (5 December 2026). September's gathering stopped at 300 pages before it reached his
        # ham radio scripts (OpenGD77CPS, RT Systems RadioEngine, iaxRpt, NetLogger, Winlink), his NVDA add-ons for
        # TeamSpeak and Virtual Audio Cable, and his scripts for Dell Audio, JGauge, MuseScore and TeamViewer. Each is
        # now a seed, so it is gathered first, and the limit is 500. The ham radio index was seen to answer, with
        # those five links, on 5 December 2026.
        "iMaxPages": 500,
        "nDelay": 1.5,
        "sSeeds": ('"https://www.dlee.org/",\n'
                   '              "https://www.dlee.org/ttcom/",\n'
                   '              "https://www.dlee.org/ttcom/doc/",\n'
                   '              "https://www.dlee.org/ham/",\n'
                   '              "https://www.dlee.org/ham/opengd77/",\n'
                   '              "https://www.dlee.org/ham/radioEngine/",\n'
                   '              "https://www.dlee.org/ham/iaxrpt/",\n'
                   '              "https://www.dlee.org/ham/netlogger/",\n'
                   '              "https://www.dlee.org/ham/winlink/",\n'
                   '              "https://www.dlee.org/dell/",\n'
                   '              "https://www.dlee.org/dmr/",\n'
                   '              "https://www.dlee.org/jgauge/",\n'
                   '              "https://www.dlee.org/musescore3/",\n'
                   '              "https://www.dlee.org/teamviewer/",\n'
                   '              "https://www.dlee.org/teamspeak/NVDA/",\n'
                   '              "https://www.dlee.org/vac/NVDA/"'),
        "sFencePattern": r"^https://(www\.)?dlee\.org/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(ttcom|teamtalk|client|command)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Sam Tupy games",
        "sScriptName": "getSamTupyHelp.py",
        "sSystem": "one publisher, several audio games",
        "sFolder": "SamTupyHelp",
        "sLogName": "getSamTupyHelp.log",
        "sZipName": "SamTupyHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://samtupy.com/",\n'
                   '              "https://samtupy.com/games.php",\n'
                   '              "https://survivethewild.net/"'),
        "sFencePattern": r"^https://(www\.)?(samtupy\.com|survivethewild\.net)/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(game|wild|play|manual|guide)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "LWorks audio games",
        "sScriptName": "getLWorksHelp.py",
        "sSystem": "one publisher, several audio games",
        "sFolder": "LWorksHelp",
        "sLogName": "getLWorksHelp.log",
        "sZipName": "LWorksHelp.zip",
        "iMaxPages": 300,
        "nDelay": 1.5,
        "sSeeds": ('"https://l-works.net/",\n'
                   '              "https://l-works.net/games.php",\n'
                   '              "https://l-works.net/support.php"'),
        "sFencePattern": r"^https://(www\.)?l-works\.net/",
        "sSubjectPattern": "",
        "sReadyPattern": r"(game|play|manual|guide|support)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # LEARNING PLATFORMS (12 October 2026). Udemy is already a guide and Coursera is refused (its help is drawn in the
    # browser). Every seed below was seen answering before this was written.
    {
        "sProduct": "edX",
        "sScriptName": "getEdxHelp.py",
        "sSystem": "Zendesk, by the listing route, on its learner and business hosts",
        "sFolder": "EdxHelp",
        "sLogName": "getEdxHelp.log",
        "sZipName": "EdxHelp.zip",
        "iMaxPages": 1500,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.edx.org/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.edx.org/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.edx.org/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.edx.org/hc/en-us/categories/200357087-FAQ",\n'
                   '              "https://business-support.edx.org/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://business-support.edx.org/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://business-support.edx.org/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://business-support.edx.org/hc/en-us/categories/4424971801239-Learner-Experience"'),
        "sFencePattern": r"^https://(support|business-support)\.edx\.org/(hc/en-us(?!/community|/requests|/signin)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|edx help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Skillshare",
        "sScriptName": "getSkillshareHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "SkillshareHelp",
        "sLogName": "getSkillshareHelp.log",
        "sZipName": "SkillshareHelp.zip",
        "iMaxPages": 1200,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.skillshare.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://help.skillshare.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://help.skillshare.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://help.skillshare.com/hc/en-us/sections/200706918-Navigating-Skillshare-Classes"'),
        "sFencePattern": r"^https://help\.skillshare\.com/(hc/en-us(?!/community|/requests|/signin)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|skillshare help center|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "MasterClass",
        "sScriptName": "getMasterClassHelp.py",
        "sSystem": "the publisher's own help centre, one section per product",
        "sFolder": "MasterClassHelp",
        "sLogName": "getMasterClassHelp.log",
        "sZipName": "MasterClassHelp.zip",
        "iMaxPages": 700,
        "nDelay": 1.0,
        "sSeeds": ('"https://www.masterclass.com/help-center/masterclass",\n'
                   '              "https://masterclass.com/help-center/masterclass-at-work",\n'
                   '              "https://www.masterclass.com/help-center/masterclass/answers/Contacting-MasterClass-Support---id--6sH8j_CwT9iEZ_BJq_p6Sg",\n'
                   '              "https://www.masterclass.com/help-center/certificates/answers/contacting-support--id--DDSE2BDjTSijyXsayqbMBQ",\n'
                   '              "https://www.masterclass.com/help-center/oncall/answers/contacting-support--id--8DgXvrBRSUmsJbi4dWGu1w",\n'
                   '              "https://www.masterclass.com/help-center/executive/answers/contacting-support--id--Foq1XppLTFS6Z88ftPbDcg"'),
        "sFencePattern": r"^https://(www\.)?masterclass\.com/help-center/(?!(.*/)?(search|requests|login|signin)\b)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(masterclass)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "The Great Courses Plus",
        "sScriptName": "getGreatCoursesPlusHelp.py",
        "sSystem": "one page, served whole",
        "sFolder": "GreatCoursesPlusHelp",
        "sLogName": "getGreatCoursesPlusHelp.log",
        "sZipName": "GreatCoursesPlusHelp.zip",
        "iMaxPages": 3,
        "nDelay": 1.0,
        "sSeeds": '"https://thegreatcoursesplus.com/faq"',
        "sFencePattern": r"^https://thegreatcoursesplus\.com/faq/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(frequently asked questions|great courses)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # DOUG LEE'S SCRIPTED APPS (2 November 2026). Doug Lee (dlee.org) writes JAWS scripts for 37 programs made by others;
    # ten already had a guide. These thirteen estates were each seen answering on 2 November 2026; they replace a one-off
    # harvester, getDougLeeTargetsHelp.py, written outside this generator against the Homer DRY rule. Dell Command Update
    # and Twitch are not here: their help is drawn in the browser, and these harvesters have no browser road.
    {
        "sProduct": "3CX",
        "sScriptName": "getThreeCxHelp.py",
        "sSystem": "the publisher's user manual, one page per topic",
        "sFolder": "ThreeCxHelp",
        "sLogName": "getThreeCxHelp.log",
        "sZipName": "ThreeCxHelp.zip",
        "iMaxPages": 200,
        "nDelay": 1.0,
        "sSeeds": ('"https://www.3cx.com/user-manual/",\n'
                   '              "https://www.3cx.com/user-manual/web-client/"'),
        "sFencePattern": r"^https://www\.3cx\.com/user-manual/[^?#]*$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(Last Updated|user manual)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Adobe Connect",
        "sScriptName": "getAdobeConnectHelp.py",
        "sSystem": "Adobe's helpx user guide; administration, installation and server guides fenced out",
        "sFolder": "AdobeConnectHelp",
        "sLogName": "getAdobeConnectHelp.log",
        "sZipName": "AdobeConnectHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://helpx.adobe.com/adobe-connect/using/topics.html",\n'
                   '              "https://helpx.adobe.com/adobe-connect/using/starting-attending-meetings.html",\n'
                   '              "https://helpx.adobe.com/adobe-connect/using/share-a-document.html"'),
        "sFencePattern": r"^https://helpx\.adobe\.com/adobe-connect/(using/)?(?![^?#]*(administ|install|server|web-?services|developer|api))[^?#/]+\.html$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(Adobe Connect)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Discord",
        "sScriptName": "getDiscordHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "DiscordHelp",
        "sLogName": "getDiscordHelp.log",
        "sZipName": "DiscordHelp.zip",
        "iMaxPages": 1500,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.discord.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.discord.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.discord.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.discord.com/hc/en-us/categories/115000217151"'),
        "sFencePattern": r"^https://support\.discord\.com/(hc/en-us(?!/community|/requests|/signin)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|discord|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Dixa",
        "sScriptName": "getDixaHelp.py",
        "sSystem": "the publisher's own help centre; the API documentation at docs.dixa.io is a different host",
        "sFolder": "DixaHelp",
        "sLogName": "getDixaHelp.log",
        "sZipName": "DixaHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.dixa.help/en/",\n'
                   '              "https://support.dixa.help/en/articles/2094"'),
        "sFencePattern": r"^https://support\.dixa\.help/en(/(?![^?#]*(api|developer))[^?#]*)?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(dixa)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "MicroSIP",
        "sScriptName": "getMicroSIPHelp.py",
        "sSystem": "two pages: documentation and questions",
        "sFolder": "MicroSIPHelp",
        "sLogName": "getMicroSIPHelp.log",
        "sZipName": "MicroSIPHelp.zip",
        "iMaxPages": 5,
        "nDelay": 1.0,
        "sSeeds": ('"https://www.microsip.org/help",\n'
                   '              "https://www.microsip.org/faq"'),
        "sFencePattern": r"^https://www\.microsip\.org/(help|faq)/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(MicroSIP)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "MuseScore Studio 4",
        "sScriptName": "getMuseScoreHelp.py",
        "sSystem": "the community-written handbook on musescore.org; older handbooks and the handbook's own editing pages fenced out",
        "sFolder": "MuseScoreHelp",
        "sLogName": "getMuseScoreHelp.log",
        "sZipName": "MuseScoreHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.0,
        "sSeeds": ('"https://musescore.org/en/handbook/4",\n'
                   '              "https://musescore.org/en/handbook/4/introduction-musescore-4"'),
        "sFencePattern": r"^https://musescore\.org/en/handbook/4(/(?!handbook-musescore-[123]x|editing-handbook|guidelines-writing)[^?#]*)?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(handbook)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "NetLogger",
        "sScriptName": "getNetLoggerHelp.py",
        "sSystem": "the program's site; its full help ships inside the program",
        "sFolder": "NetLoggerHelp",
        "sLogName": "getNetLoggerHelp.log",
        "sZipName": "NetLoggerHelp.zip",
        "iMaxPages": 40,
        "nDelay": 1.0,
        "sSeeds": ('"https://www.netlogger.org/"'),
        "sFencePattern": r"^https://www\.netlogger\.org/(?![^?#]*\.(exe|msi|zip|dmg|deb|rpm|xml)$)[^?#]*$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(netlogger)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "TeamSpeak",
        "sScriptName": "getTeamSpeakHelp.py",
        "sSystem": "Zendesk, by the listing route",
        "sFolder": "TeamSpeakHelp",
        "sLogName": "getTeamSpeakHelp.log",
        "sZipName": "TeamSpeakHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.teamspeak.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://support.teamspeak.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://support.teamspeak.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://support.teamspeak.com/hc/en-us/categories/360000306218-TeamSpeak-6"'),
        "sFencePattern": r"^https://support\.teamspeak\.com/(hc/en-us(?!/community|/requests|/signin)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|teamspeak|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "TeamTalk 5",
        "sScriptName": "getTeamTalkHelp.py",
        "sSystem": "the client manual at bearware.dk; the SDK documentation fenced out",
        "sFolder": "TeamTalkHelp",
        "sLogName": "getTeamTalkHelp.log",
        "sZipName": "TeamTalkHelp.zip",
        "iMaxPages": 100,
        "nDelay": 1.0,
        "sSeeds": ('"https://bearware.dk/beta/docs/",\n'
                   '              "https://bearware.dk/beta/docs/advanced.html"'),
        "sFencePattern": r"^https://bearware\.dk/beta/docs/[^?#]*$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(TeamTalk)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "TeamViewer",
        "sScriptName": "getTeamViewerHelp.py",
        "sSystem": "the knowledge base for TeamViewer Remote and Classic; Tensor, Frontline and API pages fenced out",
        "sFolder": "TeamViewerHelp",
        "sLogName": "getTeamViewerHelp.log",
        "sZipName": "TeamViewerHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.0,
        "sSeeds": ('"https://www.teamviewer.com/en/global/support/knowledge-base/teamviewer-classic/community/community-guide-incl-best-practices/",\n'
                   '              "https://www.teamviewer.com/en/global/support/knowledge-base/teamviewer-classic/community/community-explained/"'),
        "sFencePattern": r"^https://www\.teamviewer\.com/en/global/support/knowledge-base/(teamviewer-remote|teamviewer-classic)/(?![^?#]*(tensor|frontline|api|integration|developer|mass-deployment))[^?#]*$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(TeamViewer)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Virtual Audio Cable",
        "sScriptName": "getVirtualAudioCableHelp.py",
        "sSystem": "the publisher's user manual, also shipped as a .chm",
        "sFolder": "VirtualAudioCableHelp",
        "sLogName": "getVirtualAudioCableHelp.log",
        "sZipName": "VirtualAudioCableHelp.zip",
        "iMaxPages": 150,
        "nDelay": 1.0,
        "sSeeds": ('"https://vac.muzychenko.net/en/manual",\n'
                   '              "https://vac.muzychenko.net/en/manual/troubles.htm"'),
        "sFencePattern": r"^https://vac\.muzychenko\.net/en/manual(/[^?#]*)?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(Virtual Audio Cable|Virtual Cable)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Winlink Express",
        "sScriptName": "getWinlinkExpressHelp.py",
        "sSystem": "the Winlink site's program and help pages; gateway maps and sysop pages fenced out",
        "sFolder": "WinlinkExpressHelp",
        "sLogName": "getWinlinkExpressHelp.log",
        "sZipName": "WinlinkExpressHelp.zip",
        "iMaxPages": 250,
        "nDelay": 1.0,
        "sSeeds": ('"https://winlink.org/WinlinkExpress",\n'
                   '              "https://winlink.org/content/user_support_and_help",\n'
                   '              "https://winlink.org/node/162"'),
        "sFencePattern": r"^https://winlink\.org/(WinlinkExpress|content/(?!gateway_locations|[^?#]*sysop)[^?#]+|node/\d+)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(winlink)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Wireshark",
        "sScriptName": "getWiresharkHelp.py",
        "sSystem": "the user's guide, one page per section",
        "sFolder": "WiresharkHelp",
        "sLogName": "getWiresharkHelp.log",
        "sZipName": "WiresharkHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.0,
        "sSeeds": ('"https://www.wireshark.org/docs/wsug_html_chunked/index.html"'),
        "sFencePattern": r"^https://www\.wireshark\.org/docs/wsug_html_chunked/[^?#]*$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(Wireshark)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # INTERNET RADIO DIRECTORIES (3 November 2026), the two sources behind RadioTrail and the Homer Player's stations.
    {
        "sProduct": "Shoutcast",
        "sScriptName": "getShoutcastHelp.py",
        "sSystem": "Zendesk, by the listing route: the directory, the Radio Manager and the server software",
        "sFolder": "ShoutcastHelp",
        "sLogName": "getShoutcastHelp.log",
        "sZipName": "ShoutcastHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.shoutcast.com/api/v2/help_center/en-us/articles.json?per_page=100",\n'
                   '              "https://help.shoutcast.com/api/v2/help_center/en-us/categories.json?per_page=100",\n'
                   '              "https://help.shoutcast.com/api/v2/help_center/en-us/sections.json?per_page=100",\n'
                   '              "https://help.shoutcast.com/hc/en-us/articles/360003410493-Shoutcast-Server-Configuration-New-Features-"'),
        "sFencePattern": r"^https://help\.shoutcast\.com/(hc/en-us(?!/community|/requests|/signin)|api/v2/help_center/en-us)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hc/en-us/articles/|shoutcast|articles.:)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": ('    if sText.lstrip().startswith("{"):\n'
                        '        try:\n'
                        '            dPayload = json.loads(sText)\n'
                        '            if dPayload.get("next_page"): lFound.append(dPayload["next_page"])\n'
                        '        except Exception as oError:\n'
                        '            logging.warning("a listing page was not readable as JSON: %s", oError)\n'),
    },
    {
        "sProduct": "Radio Browser",
        "sScriptName": "getRadioBrowserHelp.py",
        "sSystem": "the community directory's own pages for listeners: its questions page and how to add a station; its programming interface is left out",
        "sFolder": "RadioBrowserHelp",
        "sLogName": "getRadioBrowserHelp.log",
        "sZipName": "RadioBrowserHelp.zip",
        "iMaxPages": 20,
        "nDelay": 1.0,
        "sSeeds": ('"https://www.radio-browser.info/faq",\n'
                   '              "https://www.radio-browser.info/add"'),
        "sFencePattern": r"^https://www\.radio-browser\.info/(?!.*(api|json|xml|m3u|pls))[a-z]*$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(radio|station)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # GOODMAPS (11 November 2026). A HubSpot knowledge base whose articles moved under /migration/: the four article
    # addresses a first probe saw all answered 404 on the day of the run, while the site map listed every article at
    # its new address. So the site map is a seed, its <loc> entries are read as links, and the fence admits the
    # map and the /migration/ tree, less HubSpot's search, ticket and 404 pages.
    {
        "sProduct": "GoodMaps",
        "sScriptName": "getGoodMapsHelp.py",
        "sSystem": "the HubSpot knowledge base at support.goodmaps.com, read from its site map and its /migration/ tree",
        "sFolder": "GoodMapsHelp",
        "sZipName": "GoodMapsHelp.zip",
        "iMaxPages": 150,
        "nDelay": 2.0,
        "sSeeds": ('"https://support.goodmaps.com/sitemap.xml",\n'
                   '              "https://support.goodmaps.com/migration"'),
        "sFencePattern": r"^https://support\.goodmaps\.com/(sitemap\.xml|migration(/(?!kb-search-results|kb-tickets|kb-404)[a-z0-9._-]+)?)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(hs-kb-|article-wrapper|<urlset|<sitemapindex)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "    for oMatch in re.finditer(r'<loc>\\s*([^<]+?)\\s*</loc>', sText, re.I): lFound.append(html.unescape(oMatch.group(1)).strip())",
    },
    # AI CONTENT DESCRIBER (11 November 2026). The NVDA add-on's manual is one long readme in its GitHub repository,
    # fetched plainly from raw.githubusercontent.com (the default branch, main, confirmed by GitHub's own answer).
    # Ten translations in addon/doc and the developer document on adding a service are outside the fence.
    {
        "sProduct": "AI Content Describer",
        "sScriptName": "getAiContentDescriberHelp.py",
        "sSystem": "the NVDA add-on's readme in its GitHub repository; translations and developer documents are left out",
        "sFolder": "AiContentDescriberHelp",
        "sZipName": "AiContentDescriberHelp.zip",
        "iMaxPages": 5,
        "nDelay": 2.0,
        "sSeeds": '"https://raw.githubusercontent.com/cartertemm/AI-content-describer/main/readme.md"',
        "sFencePattern": r"^https://raw\.githubusercontent\.com/cartertemm/AI-content-describer/main/readme\.md$",
        "sSubjectPattern": "",
        "sReadyPattern": r"AI Content Describer",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # THE NOVEMBER 2026 LIST (14 November 2026): the Microsoft 365 apps, two file-sharing services, two audiobook
    # libraries, an AI assistant for blind Windows users, and Glassdoor. Every address below was seen to answer.
    # Microsoft 365: one guide per app, desktop on Windows and the web together, as Microsoft writes them; OneDrive
    # again, since August's guide was a crawl of 207 pages and the site map lists them all.
    microsoftEstate("Excel", "getExcelHelp.py", "ExcelHelp", "excel", "Excel"),
    microsoftEstate("OneDrive", "getOneDriveHelp.py", "OneDriveHelp", "onedrive", "OneDrive"),
    microsoftEstate("Outlook", "getOutlookHelp.py", "OutlookHelp", "outlook", "Outlook"),
    microsoftEstate("PowerPoint", "getPowerPointHelp.py", "PowerPointHelp", "powerpoint", "PowerPoint"),
    microsoftEstate("SharePoint", "getSharePointHelp.py", "SharePointHelp", "sharepoint", "SharePoint"),
    microsoftEstate("Word", "getWordHelp.py", "WordHelp", "word", "Word"),
    # THE HOMER SUITE COMPARISON (3 December 2026, Jamal: "Ensure there are app help guides in the collection for all
    # current apps mentioned in the ChatGPT comparison"). That report set Homer Suite beside Microsoft Access, LibreOffice
    # Base, Dolphin's GuideConnect, GNU Emacs and Eurobraille's b.suite, which the collection lacked; JAWS, NVDA,
    # Narrator, Leasey, VS Code, Windows, QUILL and Freedom Scientific's OpenBook it already holds. Every address below
    # was seen to answer. Microsoft Access: its own site map, access_en-us_1.xml, is listed in Microsoft's index.
    microsoftEstate("Access", "getAccessHelp.py", "AccessHelp", "access", "Access"),
    # DOLPHIN GUIDECONNECT: Dolphin's knowledge base is Freshdesk at support.yourdolphin.com, whose GuideConnect category
    # holds five folders of 29 articles (setup, troubleshooting, email, dictation, books and news); its frequently asked
    # questions are a page of Dolphin's own site. The other categories, SuperNova and EasyReader, are outside the fence,
    # and the subject gate keeps a related article about another product from leading the crawl away.
    {
        "sProduct": "Dolphin GuideConnect",
        "sScriptName": "getDolphinGuideConnectHelp.py",
        "sSystem": "Freshdesk at support.yourdolphin.com, with Dolphin's own questions page",
        "sFolder": "DolphinGuideConnectHelp",
        "sZipName": "DolphinGuideConnectHelp.zip",
        "iMaxPages": 120,
        "nDelay": 1.5,
        "sSeeds": ('"https://support.yourdolphin.com/support/solutions/103000259903",\n'
                   '              "https://yourdolphin.com/guideconnect-faqs",\n'
                   '              "https://yourdolphin.com/support/manuals?pid=16",\n'
                   '              "https://yourdolphin.com/support/manuals?product=16&version=1&language=2&submitted=submitted",\n'
                   '              "https://yourdolphin.com/support/manuals?product=16&version=1&language=1&submitted=submitted"'),
        # THE USER MANUAL TOO (5 December 2026, Jamal: "Either revise the existing Dolphin docs or create a new app help
        # guide for this addressbook"). The knowledge base says almost nothing of GuideConnect's address book; the user
        # manual has its chapter. Dolphin's manuals page lists the manuals by script, so Edge draws it (sEdgePattern),
        # and the fence admits English GuideConnect manuals in PDF from Dolphin's upload folder, which Python fetches.
        # The manuals form, sent for GuideConnect in US and UK English, is itself a seed (second run, 5 December 2026:
        # the page lists nothing until its form is sent), and any PDF in Dolphin's manuals folder is let in, since only
        # those result pages link to one and a manual's file name need not say GuideConnect.
        # THE QUICK REFERENCE GUIDE (6 December 2026, third run). The sent form's pages came back, but what they offer
        # for GuideConnect is a Quick Reference Guide in Dolphin's QRGs folder (US_GuideConnect_QRG_V1.10-web.pdf, and
        # UK_GC_QRG_WEB.pdf for the UK), not its manuals folder, so the fence turned it away. Both folders are let in.
        "sFencePattern": (r"^https://(support\.yourdolphin\.com/support/solutions/(103000259903|folders/\d+|articles/\d+-[a-z0-9-]+)"
                          r"|yourdolphin\.com/guideconnect-faqs|yourdolphin\.com/support/manuals\?(pid=16|product=16&[^#]*submitted=submitted)"
                          r"|yourdolphin\.com/assets/upload/(manuals|QRGs)/[^?#]*\.pdf)/?$"),
        "sEdgePattern": r"yourdolphin\.com/support/manuals",
        "sSubjectPattern": r"(guide ?connect|guide|manual)",
        "sReadyPattern": r"(support/solutions|freshdesk|GuideConnect|%PDF)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # LIBREOFFICE BASE: the database part of LibreOffice, documented at help.libreoffice.org: its own pages under
    # text/sdatabase, the database pages of the shared guide (data_ and database_), the older Base pages under
    # text/shared/explorer/database, and the database shortcut keys. Writer, Calc and the rest are outside the fence.
    {
        "sProduct": "LibreOffice Base",
        "sScriptName": "getLibreOfficeBaseHelp.py",
        "sSystem": "LibreOffice's own help at help.libreoffice.org, the latest edition in English",
        "sFolder": "LibreOfficeBaseHelp",
        "sZipName": "LibreOfficeBaseHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.libreoffice.org/latest/en-US/text/sdatabase/main.html",\n'
                   '              "https://help.libreoffice.org/latest/en-US/text/shared/guide/database_main.html",\n'
                   '              "https://help.libreoffice.org/latest/en-US/text/shared/04/01020000.html"'),
        "sFencePattern": (r"^https://help\.libreoffice\.org/latest/en-US/text/(sdatabase/[A-Za-z0-9_]+"
                          r"|shared/guide/(data|database)_[A-Za-z0-9_]+|shared/explorer/database/[A-Za-z0-9_]+|shared/04/01020000)\.html$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(LibreOffice|Base|database)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # GNU EMACS: the GNU Emacs manual, one node a page at gnu.org, which runs on Windows as elsewhere. Emacspeak has
    # its own estate, below (Jamal asked for it on 4 December 2026); Org mode, which runs inside Emacs, has its own guide. gnu.org stopped answering after 350 pages at one a
    # second (3 December 2026), so this estate goes at one every 3 seconds, and the rests of version 7 cover the rest.
    {
        "sProduct": "GNU Emacs",
        "sScriptName": "getEmacsHelp.py",
        "sSystem": "the GNU Emacs manual at gnu.org, one node a page",
        "sFolder": "EmacsHelp",
        "sZipName": "EmacsHelp.zip",
        "iMaxPages": 900,
        "nDelay": 3.0,
        "sSeeds": '"https://www.gnu.org/software/emacs/manual/html_node/emacs/index.html"',
        "sFencePattern": r"^https://www\.gnu\.org/software/emacs/manual/html_node/emacs/[A-Za-z0-9_.%-]+\.html$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(Emacs|GNU)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # EMACSPEAK: T. V. Raman's speech interface to Emacs, "the complete audio desktop". Its user manual is Texinfo HTML,
    # one node a page, on the project's GitHub Pages site (tvraman.github.io), which Jamal's computer reaches as it
    # reaches GitHub; gnu.org, which refused it, is not needed. Its chapter 12 gives one page to each Emacs package
    # Emacspeak speaks for, which makes the manual long.
    {
        "sProduct": "Emacspeak",
        "sScriptName": "getEmacspeakHelp.py",
        "sSystem": "the Emacspeak user manual at tvraman.github.io, one node a page",
        "sFolder": "EmacspeakHelp",
        "sZipName": "EmacspeakHelp.zip",
        "iMaxPages": 900,
        "nDelay": 1.0,
        "sSeeds": '"https://tvraman.github.io/emacspeak/manual/index.html"',
        "sFencePattern": r"^https://tvraman\.github\.io/emacspeak/manual/[A-Za-z0-9_.%-]+\.html$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(Emacspeak|Emacs)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # EUROBRAILLE B.SUITE: braille transcription for Windows (text, mathematics, music), replacing esysuite. Its whole
    # documentation is two files on its download pages, the manual (422 KB, updated 19 November 2026) and the music
    # guide; each page links its file with a token that changes on every visit, so the pages are the seeds and the
    # fence keeps the file links they carry. The installer and the VLC and Tesseract installers stay out.
    {
        "sProduct": "Eurobraille b.suite",
        "sScriptName": "getEurobrailleBSuiteHelp.py",
        "sSystem": "Eurobraille's download pages for the b.suite manual and music guide",
        "sFolder": "EurobrailleBSuiteHelp",
        "sZipName": "EurobrailleBSuiteHelp.zip",
        "iMaxPages": 10,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.eurobraille.com/download/b-suite-documentation/",\n'
                   '              "https://www.eurobraille.com/download/b-suite-music/"'),
        "sFencePattern": r"^https://www\.eurobraille\.com/download/b-suite-(documentation|music)/(\?wpdmdl=\d+.*)?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(b\.suite|%PDF|wpdmdl|PK)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # THE HOMER SUITE ITSELF: DbDo, EdSharp, FileDir and HomerView, from each program's own user guide and questions in
    # its public repository, as AI Content Describer is gathered. Their developer notes, history and tutorials stay out.
    {
        "sProduct": "Homer Suite",
        "sScriptName": "getHomerSuiteHelp.py",
        "sSystem": "the user guides in the four programs' public repositories",
        "sFolder": "HomerSuiteHelp",
        "sZipName": "HomerSuiteHelp.zip",
        "iMaxPages": 20,
        "nDelay": 2.0,
        "sSeeds": ('"https://raw.githubusercontent.com/jamalmazrui/DbDo/main/help/DbDo.md",\n'
                   '              "https://raw.githubusercontent.com/jamalmazrui/DbDo/main/help/FAQ.md",\n'
                   '              "https://raw.githubusercontent.com/jamalmazrui/EdSharp/master/help/EdSharp.md",\n'
                   '              "https://raw.githubusercontent.com/jamalmazrui/EdSharp/master/help/FAQ.md",\n'
                   '              "https://raw.githubusercontent.com/jamalmazrui/FileDir/master/help/FileDir.md",\n'
                   '              "https://raw.githubusercontent.com/jamalmazrui/FileDir/master/help/FAQ.md",\n'
                   '              "https://raw.githubusercontent.com/jamalmazrui/HomerView/main/help/HomerView.md"'),
        "sFencePattern": (r"^https://raw\.githubusercontent\.com/jamalmazrui/(DbDo/main/help/(DbDo|FAQ)|EdSharp/master/help/(EdSharp|FAQ)"
                          r"|FileDir/master/help/(FileDir|FAQ)|HomerView/main/help/HomerView)\.md$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(DbDo|EdSharp|FileDir|HomerView)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # THE HOMER TOOLS (5 December 2026): seven more of Jamal's programs, each from its own user guide in its public
    # repository, as the Homer Suite is gathered. Each repository's default branch, main, and its help file were read
    # with git on 5 December 2026. Their history, announcements, tutorials and developer notes stay out.
    {
        "sProduct": "Homer Tools",
        "sScriptName": "getHomerToolsHelp.py",
        "sSystem": "the user guides in seven programs' public repositories",
        "sFolder": "HomerToolsHelp",
        "sZipName": "HomerToolsHelp.zip",
        "iMaxPages": 20,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"https://raw.githubusercontent.com/jamalmazrui/%s/main/help/%s.md"' % (s, s)
                                           for s in ("2htm", "BatCon", "bookFido", "extCheck", "HomerScribe", "urlCheck", "urlFido")),
        "sFencePattern": r"^https://raw\.githubusercontent\.com/jamalmazrui/(2htm|BatCon|bookFido|extCheck|HomerScribe|urlCheck|urlFido)/main/help/\1\.md$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(2htm|BatCon|bookFido|extCheck|HomerScribe|urlCheck|urlFido)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    blindAppsEstate(),
    federalAppsEstate(),
    # BRAILLE DEVICES (16 December 2026, Jamal: "app help guides for braille devices including Monarch, Dotpad, the
    # BT line, the Humanware line, the Orbit line, and the NBP B2G line"). Their makers publish user guides as Word files
    # on support pages (version 15 keeps them as .docx); each fence lets in the support pages and the English user guides
    # they link, older editions included, and the guide builder keeps each model's newest.
    {
        "sProduct": "Monarch",
        "sScriptName": "getMonarchHelp.py",
        "sSystem": "HumanWare's Monarch support page and the English user guides it links",
        "sFolder": "MonarchHelp",
        "sZipName": "MonarchHelp.zip",
        "iMaxPages": 15,
        "nDelay": 2.0,
        "sSeeds": '"https://www.humanware.com/support/monarch/"',
        "sFencePattern": r"^https://(www\.)?humanware\.com/(support/monarch/?|wp-content/uploads/\d{4}/\d{2}/EN-UG-Monarch-[^/?#]+\.docx)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)(monarch|PK)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "HumanWare braille devices",
        "sScriptName": "getHumanWareBrailleHelp.py",
        "sSystem": "HumanWare's support pages for its braille notetakers and displays and the English user guides they link",
        "sFolder": "HumanWareBrailleHelp",
        "sZipName": "HumanWareBrailleHelp.zip",
        "iMaxPages": 40,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"https://www.humanware.com/support/%s/"' % s for s in
                                         ("braillenote-evolve", "braillenote_touch_plus", "brailliant-bi-40x", "brailliant-bi-20x", "mantis_q40")),
        "sFencePattern": (r"^https://(www\.)?humanware\.com/(support/(braillenote-evolve|braillenote_touch_plus|brailliant-bi-[24]0x|mantis_q40)/?"
                          r"|wp-content/uploads/\d{4}/\d{2}/(EN-UG-(BNTouch|BNE)|Brailliant-EN-UG|Mantis-Q40-EN-UG|BrailleNote-Evolve-FAQ|Mantis-FAQs-EN)[^/?#]*\.docx)$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)(humanware|PK)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Dot Pad",
        "sScriptName": "getDotPadHelp.py",
        "sSystem": "Dot Inc.'s resources page and its English user manuals for the Dot Pad X and Dot Pad 320",
        "sFolder": "DotPadHelp",
        "sZipName": "DotPadHelp.zip",
        "iMaxPages": 10,
        "nDelay": 2.0,
        "sSeeds": ('"https://dotincorp.com/en/resources",\n'
                   '              "https://www.dotincorp.com/guide/resources/products/DPA320X-UserManual-English.docx",\n'
                   '              "https://www.dotincorp.com/guide/resources/products/DPA320A-UserManual-English.docx"'),
        "sFencePattern": r"^https://(www\.)?dotincorp\.com/(en/resources/?|guide/resources/products/DPA320[AX]-UserManual-English\.docx)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)(dot|PK)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "BT Speak and BT Braille",
        "sScriptName": "getBlazieHelp.py",
        "sSystem": "Blazie Technologies' manuals page and the Word editions of its user's manuals",
        "sFolder": "BlazieHelp",
        "sZipName": "BlazieHelp.zip",
        "iMaxPages": 10,
        "nDelay": 2.0,
        "sSeeds": '"https://www.blazietech.com/manual-collection"',
        "sFencePattern": r"^https://(www\.)?blazietech\.com/(manual-collection|_files/ugd/[0-9a-f]+_[0-9a-f]+\.docx(\?.*)?)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)(blazie|BT Speak|PK)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "Orbit Research braille devices",
        "sScriptName": "getOrbitBrailleHelp.py",
        "sSystem": "Orbit Research's support pages for its braille devices, their user guide download pages and the Word user guides",
        "sFolder": "OrbitBrailleHelp",
        "sZipName": "OrbitBrailleHelp.zip",
        "iMaxPages": 80,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"https://www.orbitresearch.com/support/%s/"' % s for s in
                                         ("orbit-flow-40-support", "orbit-reader-20-support", "orbit-reader-20-plus-support", "orbit-reader-q20-support",
                                          "orbit-reader-40-support", "orbit-reader-q40", "orbit-slate-520-support", "orbit-slate-340-support", "orbit-writer-support",
                                          "orbit-speak-support", "orbit-chat-support", "orbit-teacher-support", "orbit-teacher-remote-support")),
        # Version 15's first run (16 December 2026) found no user guide for the Q20, Q40 and Writer: their download pages
        # are at the site's top level or directly under support, not under the device's support page, so any
        # orbit-...-user-guide... page is let in. The Speak, Chat, Teacher and Teacher Remote, braille devices too, joined.
        "sFencePattern": (r"^https://(www\.)?orbitresearch\.com/(support/orbit-(flow-40|reader-20|reader-20-plus|reader-q20|reader-40|reader-q40|slate-520|slate-340|writer|speak|chat|teacher|teacher-remote)(-support)?/([a-z0-9-]*user-guide[a-z0-9-]*/)?"
                          r"|(support/)?orbit-[a-z0-9-]*user-guide[a-z0-9-]*/"
                          r"|(wp-content/uploads/\d{4}/\d{2}|support_files)/[^?#]*User-?[Gg]uide[^/?#]*\.docx)$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)(orbit|PK)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    {
        "sProduct": "B2G",
        "sScriptName": "getB2GHelp.py",
        "sSystem": "the B2G documents in BRLTTY's archive",
        "sFolder": "B2GHelp",
        "sZipName": "B2GHelp.zip",
        "iMaxPages": 40,
        "nDelay": 2.0,
        "sSeeds": '"http://brltty.app/archive/B2G/"',
        "sFencePattern": r"^https?://brltty\.app/archive/B2G/([A-Za-z0-9_-]+\.html)?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)(B2G|NBP)",   # the Calculator page names only "The NBP Calculator" (16 December 2026)
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # SKYDIVE (16 December 2026, Jamal: "Also do Skydive by OpenAI"). OpenAI's interface in the ChatGPT desktop app for
    # macOS that operates the computer from spoken or typed requests, launched 14 December 2026. Its help is one article
    # in OpenAI's help centre, Using Skydive on your Mac; OpenAI's announcement, Meet Skydive, is gathered beside it.
    # OpenAI's sites often refuse a plain request, so Edge draws each page, as for Meta's.
    {
        "sProduct": "Skydive",
        "sScriptName": "getSkydiveHelp.py",
        "sSystem": "OpenAI's help article on Skydive and its announcement",
        "sFolder": "SkydiveHelp",
        "sZipName": "SkydiveHelp.zip",
        "sFetch": "edge",
        "iBrowserWait": 15,
        "iMaxPages": 5,
        "nDelay": 3.0,
        "sSeeds": ('"https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows",\n'
                   '              "https://openai.com/index/meet-skydive/"'),
        # ANY NAME AFTER THE NUMBER (version 20): the article was renamed from "on your Mac" to "on Mac and Windows".
        "sFencePattern": r"^https://(help\.openai\.com/en/articles/20001745(-[a-z0-9-]+)?|openai\.com/index/meet-skydive/?)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)skydive",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # ONECOURT (16 December 2026, Jamal: "OneCourt (a device for nonvisual access to pro sports games)"). OneCourt has no
    # help centre: its Squarespace site's pages on the at-home device (with its questions and answers), where to try one
    # live, and its preorder terms are gathered, with the questions two NBA teams answer about the devices at their arenas.
    {
        "sProduct": "OneCourt",
        "sScriptName": "getOneCourtHelp.py",
        "sSystem": "OneCourt's own pages and two NBA teams' OneCourt pages",
        "sFolder": "OneCourtHelp",
        "sZipName": "OneCourtHelp.zip",
        "iMaxPages": 12,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"%s"' % s for s in (
            "https://www.onecourt.io/", "https://www.onecourt.io/preorder", "https://www.onecourt.io/experience-onecourt-live",
            "https://www.onecourt.io/preorder-terms-and-conditions", "https://www.nba.com/pistons/onecourt",
            "https://www.nba.com/nets/onecourt-tactile-broadcast")),
        "sFencePattern": (r"^https://(www\.)?(onecourt\.io/(preorder|experience-onecourt-live|preorder-terms-and-conditions)?"
                          r"|nba\.com/(pistons/onecourt|nets/onecourt-tactile-broadcast))/?$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)onecourt",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # INSIDESUPRA (17 December 2026, Jamal: "a braille device called Supra or Inside Supra"). Insidevision's Windows 11
    # braille notetaker with a 32-cell display and a Perkins keyboard. Its product page lists the English user guide in
    # PDF, Word and HTML, in two editions: the standard one and one "with Home", Insidevision's simplified home suite.
    # The Word files are gathered, both editions of version 6 (25 November 2026) and whatever newer the page links.
    {
        "sProduct": "insideSUPRA",
        "sScriptName": "getInsideSupraHelp.py",
        "sSystem": "Insidevision's insideSUPRA product page and the Word editions of its English user guides",
        "sFolder": "InsideSupraHelp",
        "sZipName": "InsideSupraHelp.zip",
        "iMaxPages": 10,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.insidevision.fr/produits_braille_bloc_notes_insidesupra_EN_01.html",\n'
                   '              "https://www.insidevision.fr/supports/2026/insideSUPRA_manual_EN_V6-25-11-2026.docx",\n'
                   '              "https://www.insidevision.fr/supports/2026/insideSUPRA_manual_EN_HOME_V6-25-11-2026.docx"'),
        "sFencePattern": (r"^https://(www\.)?insidevision\.fr/(produits_braille_bloc_notes_insidesupra_EN_01\.html"
                          r"|supports/20\d\d/insideSUPRA_manual_EN_(HOME_)?V\d+-\d\d-\d\d-20\d\d\.docx)$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)(insideSUPRA|PK)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # MUSHROOM FM (17 December 2026, Jamal: "MushRoomFM"). The New Zealand internet radio station for music from the 50s
    # to the 80s, run by volunteers and popular with blind listeners, with an old-time radio channel, Mushroom Escape. It
    # has no help centre: its own pages on ways to listen, the schedule, the team, joining and its Mastodon hashtag, and
    # four blog posts on how to listen (the listener's tests, the new stream, its own Alexa skill and Google action, and
    # updating stand-alone players). Its other blog posts are show news, not help, so the fence names each page.
    {
        "sProduct": "Mushroom FM",
        "sScriptName": "getMushroomFmHelp.py",
        "sSystem": "Mushroom FM's own pages on listening, its schedule and team, and its blog posts on how to listen",
        "sFolder": "MushroomFmHelp",
        "sZipName": "MushroomFmHelp.zip",
        "iMaxPages": 16,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"https://mushroomfm.com/%s"' % s for s in (
            "home", "listen", "escape", "schedule", "funguys", "hash", "announce", "join",
            "node/30", "node/2469", "node/2884", "node/3006")),
        "sFencePattern": r"^https?://mushroomfm\.com/(home|listen|escape|schedule|funguys|hash|announce|join|node/(30|2469|2884|3006))/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)mushroom",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # THE INK (17 December 2026, Jamal: "Do app help guides for The Ink, and for Persuasion"). Anand Giridharadas's
    # newsletter on Substack, at the.ink (not theink.news). It has no help centre: its About page says what subscribers
    # get, live events, chat and comments; Substack's own guide covers accounts, payment and the app. So the fence is
    # that one page.
    {
        "sProduct": "The Ink",
        "sScriptName": "getTheInkHelp.py",
        "sSystem": "The Ink's own About page: what the newsletter is, what subscribers get, and who writes it",
        "sFolder": "TheInkHelp",
        "sZipName": "TheInkHelp.zip",
        "iMaxPages": 3,
        "nDelay": 2.0,
        "sSeeds": '"https://the.ink/about"',
        "sFencePattern": r"^https://the\.ink/about/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)the ?\.?ink",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # PERSUASION (17 December 2026, the same request). Yascha Mounk's publication and community on Substack, at
    # persuasion.community. No help centre either: its About page (what it is and does, why subscribe, its model, how to
    # pitch), its founding manifesto, its convictions, its events and book clubs, and how to donate. Its articles are
    # essays, not help, so the fence names each page.
    {
        "sProduct": "Persuasion",
        "sScriptName": "getPersuasionHelp.py",
        "sSystem": "Persuasion's own pages on what it is, its manifesto and convictions, its events, and donating",
        "sFolder": "PersuasionHelp",
        "sZipName": "PersuasionHelp.zip",
        "iMaxPages": 8,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"https://www.persuasion.community/%s"' % s for s in (
            "about", "p/the-purpose-of-persuasion", "p/about-persuasion-redefining-liberalism", "p/our-events",
            "p/37285ed0-f7a0-45be-b15b-86c6a6ecf312", "p/donate")),
        "sFencePattern": r"^https://www\.persuasion\.community/(about|p/(the-purpose-of-persuasion|about-persuasion-redefining-liberalism|our-events|37285ed0-f7a0-45be-b15b-86c6a6ecf312|donate))/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)persuasion",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # THE BINGE (17 December 2026, Jamal: "an app called something like 'The Bing' -- related to true crime"). Sony
    # Music's true crime podcast channel: every episode of every show at once, ad-free, by subscribing on Apple Podcasts
    # or on Patreon. GetTheBinge.com now only redirects to its Patreon page, and it has no help pages; its Apple
    # Podcasts channel page is where it describes itself and lists its shows. Patreon has a guide of its own here.
    {
        "sProduct": "The Binge",
        "sScriptName": "getTheBingeHelp.py",
        "sSystem": "The Binge's Apple Podcasts channel page: what the subscription gives and the shows it holds",
        "sFolder": "TheBingeHelp",
        "sZipName": "TheBingeHelp.zip",
        "iMaxPages": 3,
        "nDelay": 2.0,
        "sSeeds": '"https://podcasts.apple.com/us/channel/the-binge/id6442475215"',
        "sFencePattern": r"^https://podcasts\.apple\.com/us/channel/the-binge/id6442475215/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)binge",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # THE ALEXA+ SERVICES (18 December 2026, Jamal, from his AlexaSkills directory: "Search this doc for apps for which
    # you can build help guides, e.g., Fandango and Ticket Master. Skip hardware devices."). Of the directory's 70
    # services, the cars, appliances, speakers and other devices were skipped; Alexa, Amazon Music, Angi, Canva,
    # Greyhound, GrubHub, iHeartRadio, Lyft, OpenTable, Spotify, Suno, TaskRabbit, Uber and Uber Eats already had a
    # guide. Each estate below was seen answering on 18 December 2026, by the web fetcher here. Three are Zendesk
    # centres read by the listing route; six are ordinary pages; four draw their help by script and so are drawn by Edge
    # with its default 30 seconds for the page's script, which OpenTable's Salesforce pages needed, a first try whose
    # logs will show what came through. Refused that day, with the evidence: Priceline (help.priceline.com now leads to
    # Penny, its chat assistant, with no articles), Tripadvisor and Viator (both refuse other crawlers in robots.txt),
    # Thumbtack (refused before: browser-drawn), Atom Tickets and Brightline (no answer to the fetcher), Square (help
    # for sellers, not for people booking), and Crystal Dynamics, Fodor's and Weekend (no product help).
    #
    # AMAZON FRESH AND WHOLE FOODS MARKET: Amazon's one help tree, as for the Echo Show, held to groceries by a subject
    # gate. The seeds were seen in Amazon's help that day: Getting Started with Amazon Fresh and Whole Foods Market on
    # Amazon (GXHUK2VG7YUMY86P), Information about Amazon Fresh and Groceries on Amazon (GB4P4BZ9FYDGRV6X), Incorrect,
    # Damaged, or Missing items (GE79HVELF4QARL5X), and Modify your upcoming delivery (G4UTCUKAQHK57KKX).
    {
        "sProduct": "Amazon Fresh and Whole Foods Market",
        "sScriptName": "getAmazonFreshHelp.py",
        "sSystem": "Amazon's one help tree, held to Amazon Fresh and Whole Foods Market by a subject gate",
        "sFolder": "AmazonFreshHelp",
        "sZipName": "AmazonFreshHelp.zip",
        "iMaxPages": 300,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"https://www.amazon.com/gp/help/customer/display.html?nodeId=%s"' % s for s in (
            "GXHUK2VG7YUMY86P", "GB4P4BZ9FYDGRV6X", "GE79HVELF4QARL5X", "G4UTCUKAQHK57KKX")),
        "sFencePattern": r"^https://www\.amazon\.com/gp/help/customer/display\.html\?nodeId=[A-Za-z0-9]+$",
        "sSubjectPattern": r"(amazon fresh|whole foods|grocer)",
        "sReadyPattern": r"(help|amazon)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # APPLE MUSIC: Apple's user guide for Apple Music on the web, support.apple.com/guide/music-web, whose pages hold
    # their text; the Music app on the iPhone and the Mac has its own chapters in those devices' guides.
    {
        "sProduct": "Apple Music",
        "sScriptName": "getAppleMusicHelp.py",
        "sSystem": "Apple's user guide for Apple Music on the web",
        "sFolder": "AppleMusicHelp",
        "sZipName": "AppleMusicHelp.zip",
        # EDGE, AFTER TWO PLAIN RUNS (18 December 2026): with and without /en-us/, every guide page but the first answered
        # Python with 404, while the same addresses read as articles from elsewhere; Edge asks as a browser does.
        "sFetch": "edge",
        "iBrowserWait": 10,
        "iMaxPages": 200,
        "nDelay": 2.0,
        "sSeeds": '"https://support.apple.com/en-us/guide/music-web/welcome/web"',
        "sFencePattern": r"^https://support\.apple\.com/en-us/guide/music-web/[a-z0-9-]+/web$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)music",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # APPLE HOMEVIEW (19 December 2026): Apple's smart display of November 2026, its answer to the Echo Show, with
    # Siri; its user guide is at support.apple.com/guide/apple-homeview. Drawn by Edge from its contents page, as Apple
    # Music had to be, and its pages' last parts are allowed any form, since the guide was new and none had been seen.
    {
        "sProduct": "Apple HomeView",
        "sScriptName": "getAppleHomeViewHelp.py",
        "sSystem": "Apple's HomeView User Guide",
        "sFolder": "AppleHomeViewHelp",
        "sZipName": "AppleHomeViewHelp.zip",
        "sFetch": "edge",
        "iBrowserWait": 10,
        "iMaxPages": 200,
        "nDelay": 2.0,
        "sSeeds": '"https://support.apple.com/en-us/guide/apple-homeview/toc"',
        # ONE ADDRESS A PAGE (19 December 2026, first harvest): the open fence took each page three times, plain, with
        # its version (/27/homeview/27) and as its language chooser (/localeselector); 155 pages made 51 articles. Each
        # page is now taken once, as <topic>/homeview, beside the contents page.
        "sFencePattern": r"^https://support\.apple\.com/(?:en-us/)?guide/apple-homeview/(?:toc|[a-z0-9-]+/homeview)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)homeview",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # HOMEPOD (19 December 2026): Apple's smart speakers, HomePod and HomePod mini, its answer to the Echo, with Siri;
    # one user guide covers both, at support.apple.com/guide/homepod, drawn by Edge from its contents page.
    {
        "sProduct": "HomePod",
        "sScriptName": "getHomePodHelp.py",
        "sSystem": "Apple's HomePod User Guide",
        "sFolder": "HomePodHelp",
        "sZipName": "HomePodHelp.zip",
        "sFetch": "edge",
        "iBrowserWait": 10,
        "iMaxPages": 200,
        "nDelay": 2.0,
        "sSeeds": '"https://support.apple.com/en-us/guide/homepod/toc"',
        # THE CONTENTS PAGE INSIDE ITS OWN FENCE (19 December 2026, first harvest): the seed, .../guide/homepod/toc, has
        # no /homepod ending, so the harvester refused it and gathered nothing, as it should when a fence is wrong.
        "sFencePattern": r"^https://support\.apple\.com/(?:en-us/)?guide/homepod/(?:toc|[a-z0-9-]+/homepod)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)homepod",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # GITHUB COPILOT (19 December 2026): GitHub's documentation for Copilot -- in the editor, on the command line and on
    # github.com, its plans and free access for students and teachers -- plus GitHub's accessibility guides, such as the
    # one on making Copilot's command-line tool work well with a screen reader. Only English pages without a version
    # prefix or a query are inside the fence, so each page is taken once.
    {
        "sProduct": "GitHub Copilot",
        "sScriptName": "getGitHubCopilotHelp.py",
        "sSystem": "GitHub's own documentation",
        "sFolder": "GitHubCopilotHelp",
        "sZipName": "GitHubCopilotHelp.zip",
        "iMaxPages": 700,
        "nDelay": 1.5,
        "sSeeds": ('"https://docs.github.com/en/copilot",\n'
                   '              "https://accessibility.github.com/documentation/guide/cli/"'),
        "sFencePattern": r"^https://(?:docs\.github\.com/en/copilot(?:/[a-z0-9-]+)*|accessibility\.github\.com/documentation/guide/[a-z0-9-]+/?)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)(copilot|accessib)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # CODEROAD (20 December 2026, Jamal: "I also want one for Code Road", meaning CodeRoad). The Visual Studio Code
    # extension that plays interactive coding tutorials in the editor. Its documentation is a Docusaurus site of 16
    # pages under coderoad.github.io/docs, in four sidebar sections: Intro, Build, Development and More.
    {
        "sProduct": "CodeRoad",
        "sScriptName": "getCodeRoadHelp.py",
        "sSystem": "CodeRoad's own documentation",
        "sFolder": "CodeRoadHelp",
        "sZipName": "CodeRoadHelp.zip",
        "iMaxPages": 40,
        "nDelay": 1.5,
        "sSeeds": ('"https://coderoad.github.io/docs/overview"'),
        "sFencePattern": r"^https://coderoad\.github\.io/docs/[a-z0-9-]+/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)coderoad",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # INDEED, FOR JOB SEEKERS (19 December 2026): the Job Seeker Help Center, a Zendesk at support.indeed.com. Its
    # listing data answered 403 in July, so its site map names the articles; only en-us pages pass the fence. An
    # article can come with its name in the address or without it; buildGuide keeps one copy. Indeed's employer help
    # lives elsewhere and is never entered.
    # REFUSED (19 December 2026, first run): the site map and the Help Center's front page both answered 403, where in
    # July they answered. That is a refusal, and it stands; the guide stays the job seeker edition of July's harvest.
    {
        "sProduct": "Indeed",
        "sScriptName": "getIndeedHelp.py",
        "sSystem": "Indeed's Job Seeker Help Center, a Zendesk, by its site map",
        "sFolder": "IndeedHelp",
        "sZipName": "IndeedHelp.zip",
        "iMaxPages": 500,
        "nDelay": 2.0,
        "sSeeds": ('"https://support.indeed.com/sitemap.xml",\n'
                   '              "https://support.indeed.com/hc/en-us"'),
        "sFencePattern": r"^https://support\.indeed\.com/(?:sitemap\.xml|hc/en-us(?:/(?:articles|sections|categories)/\d+(?:-[A-Za-z0-9-]+)?)?)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)(<urlset|<sitemapindex|job seeker help|indeed)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # ARBY'S: one page, Contact Us & FAQ, of some 2,000 words on the app, ordering, delivery, rewards and gift cards.
    {
        "sProduct": "Arby's",
        "sScriptName": "getArbysHelp.py",
        "sSystem": "Arby's own Contact Us and FAQ page",
        "sFolder": "ArbysHelp",
        "sZipName": "ArbysHelp.zip",
        # EDGE (18 December 2026, second build): the page as served holds 345 KB with 0 words in its main region and no
        # structured FAQ, so its questions are drawn by script; Edge reads the page once it is drawn.
        "sFetch": "edge",
        "iBrowserWait": 12,
        "iMaxPages": 3,
        "nDelay": 2.0,
        "sSeeds": '"https://arbys.com/faq/"',
        "sFencePattern": r"^https://arbys\.com/faq/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)arby",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # CENGAGE: help.cengage.com, topic pages for students and instructors and a page for each learning platform
    # (MindTap, WebAssign and the rest), leading to short articles named .html; its text is in the page.
    {
        "sProduct": "Cengage",
        "sScriptName": "getCengageHelp.py",
        "sSystem": "Cengage Help, its topic pages and articles for each learning platform",
        "sFolder": "CengageHelp",
        "sZipName": "CengageHelp.zip",
        "iMaxPages": 1500,
        "nDelay": 1.5,
        "sSeeds": '"https://help.cengage.com/"',
        "sFencePattern": r"^https://help\.cengage\.com/[A-Za-z0-9_./-]*$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)cengage",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # TRIPADVISOR, ASKED AGAIN (18 December 2026, evening): still refused. Its help centre is on its own host,
    # www.tripadvisorsupport.com, and that host's robots.txt refuses other crawlers too, so no estate is written.
    # REFUSED AFTER THE FIRST RUN (18 December 2026), with the evidence in that morning's logs: Expedia (Edge drew
    # every help-centre address as the same page, 100% alike, so no article reached the harvest), FlixBus (Edge drew
    # a 2.5 MB page with no help address in it) and Virgin Atlantic (each category page was 91 to 94% the same as
    # the help centre's front page, and one article came through, below the guide's three). Their estates are gone.
    # BELARC ADVISOR (18 December 2026, Jamal's request, with FileDir's Computer Report modelled on it): Belarc has no
    # help centre for the free Advisor; its product page holds the description and the Frequently Asked Questions.
    {
        "sProduct": "Belarc Advisor",
        "sScriptName": "getBelarcAdvisorHelp.py",
        "sSystem": "Belarc's product page for the Advisor, with its FAQ",
        "sFolder": "BelarcAdvisorHelp",
        "sZipName": "BelarcAdvisorHelp.zip",
        "iMaxPages": 3,
        "nDelay": 2.0,
        "sSeeds": '"https://www.belarc.com/products/belarc-advisor"',
        "sFencePattern": r"^https://(www\.)?belarc\.com/products/belarc-advisor/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)belarc",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # TRIPIT (18 December 2026, Jamal's request): a Freshdesk help centre at help.tripit.com/en/support -- nine folders,
    # about 150 articles, each folder paged ten articles at a time (/page/2). Read by readTripIt in buildGuide.
    {
        "sProduct": "TripIt",
        "sScriptName": "getTripItHelp.py",
        "sSystem": "Freshdesk",
        "sFolder": "TripItHelp",
        "sZipName": "TripItHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.tripit.com/en/support/solutions",\n'
                   '              "https://help.tripit.com/en/support/home"'),
        # THUMBS PAGES LEFT OUT (18 December 2026, first run): each article's thumbs_up and thumbs_down feedback
        # addresses were saved as pages, two in three of the 299, so the cap ran out before every article came.
        "sFencePattern": r"^https://help\.tripit\.com/en/support/(home|solutions)(?!.*/thumbs_(up|down)$)",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)(support/solutions|freshdesk|tripit)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # FANDANGO: fandango.com/help leads to support.fandango.com/fandangosupport/s/, a Salesforce site that sends only
    # "Loading" to a plain request, so Edge draws it; its articles are at /s/article/ and its topics at /s/topic/.
    {
        "sProduct": "Fandango",
        "sScriptName": "getFandangoHelp.py",
        "sSystem": "Fandango's Salesforce help site, drawn by Edge",
        "sFolder": "FandangoHelp",
        "sZipName": "FandangoHelp.zip",
        "sFetch": "edge",
        "iMaxPages": 400,
        "nDelay": 3.0,
        "sSeeds": '"https://support.fandango.com/fandangosupport/s/"',
        "sFencePattern": r"^https://support\.fandango\.com/fandangosupport/s/((article|topic)/[^?#]+)?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)fandango",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # HEADSPACE, TICKETMASTER, VAGARO: Zendesk centres. Headspace's listing named 470 articles and Vagaro's 810, most of
    # Vagaro's for the businesses that use it; Ticketmaster's centre at help.ticketmaster.com draws Zendesk's pages, and
    # beside its general help it keeps a ticket-help article for many tours.
    zendeskEstate("Headspace", "getHeadspaceHelp.py", "HeadspaceHelp", "help.headspace.com", 700),
    zendeskEstate("Ticketmaster", "getTicketmasterHelp.py", "TicketmasterHelp", "help.ticketmaster.com", 3000),
    zendeskEstate("Vagaro", "getVagaroHelp.py", "VagaroHelp", "support.vagaro.com", 1200),
    # YAHOO SPORTS: Yahoo's help pages for Sports and Fantasy, help.yahoo.com/kb/sports and its fantasy topics, each
    # article named -sln<number>.html with its text in the page.
    {
        "sProduct": "Yahoo Sports",
        "sScriptName": "getYahooSportsHelp.py",
        "sSystem": "Yahoo's help pages for Sports and Fantasy",
        "sFolder": "YahooSportsHelp",
        "sZipName": "YahooSportsHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.5,
        "sSeeds": '"https://help.yahoo.com/kb/sports",\n              "https://help.yahoo.com/kb/SLN37174.html"',
        "sFencePattern": r"^https://help\.yahoo\.com/kb/((sports|fantasy-[a-z-]+)(/[a-z0-9-]+-sln\d+\.html)?|SLN37174\.html)/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)yahoo",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # YELP: yelp-support.com, its category pages (Yelp for Consumers, Reviews and Photos and the rest) and articles at
    # /article/, each with its text in the page and the language field l=en_US, which the cleaner keeps.
    {
        "sProduct": "Yelp",
        "sScriptName": "getYelpHelp.py",
        "sSystem": "Yelp Support, its categories and articles in United States English",
        "sFolder": "YelpHelp",
        "sZipName": "YelpHelp.zip",
        "iMaxPages": 900,
        "nDelay": 1.5,
        "sSeeds": ",\n              ".join('"https://www.yelp-support.com/%s?l=en_US"' % s for s in (
            "Consumers", "Reviews_Photos", "Yelp_for_Business", "Claiming_your_Business_Page")),
        "sKeepFields": "l",
        "sFencePattern": r"^https://www\.yelp-support\.com/(article/[A-Za-z0-9_%-]+|[A-Z][A-Za-z_]+)\?l=en_US$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)yelp",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # PLAUD (16 December 2026, Jamal: "something called Plaud ... which records and transcribes conversations from your
    # pocket"). Plaud's help centre is Zendesk at support.plaud.ai, one category for each device (Plaud Note, Note Pro,
    # NotePin, NotePin S) and its app, each with Get Started, FAQ and Troubleshooting sections; the listing route reads it.
    zendeskEstate("Plaud", "getPlaudHelp.py", "PlaudHelp", "support.plaud.ai", 600),
    # MUSE CHARM (16 December 2026, Jamal: "a Meta wearable device that works with Muse"). Meta's keychain-sized device
    # for its Muse agent, released in December 2026, with its own topic in Meta's help centre: the topics page and its
    # articles at meta.com/help/muse-charm/<number>/. Meta refuses a plain request, so Edge draws each page, as for the
    # Muse guide. Meta's other help is numbered the same way, so the subject gate keeps only pages that name Muse Charm.
    {
        "sProduct": "Muse Charm",
        "sScriptName": "getMuseCharmHelp.py",
        "sSystem": "Meta's help centre topic for Muse Charm",
        "sFolder": "MuseCharmHelp",
        "sZipName": "MuseCharmHelp.zip",
        "sFetch": "edge",
        "iBrowserWait": 15,
        "iMaxPages": 120,
        "nDelay": 3.0,
        "sSeeds": ('"https://www.meta.com/help/1490848039599244/",\n'
                   '              "https://www.meta.com/help/muse-charm/1400878372121018/",\n'
                   '              "https://www.meta.com/help/muse-charm/26914740741556527/"'),
        "sFencePattern": r"^https://www\.meta\.com/help/(muse-charm/)?\d+/?$",
        "sSubjectPattern": r"(?i)muse charm",
        "sReadyPattern": r"(?i)muse",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # BEE (16 December 2026, Jamal: "Amazon Bee"). The wearable Amazon bought in 2025 and relaunched in October 2026 as
    # Bee Frontier and Bee Eclipse. Its help centre is a public Notion site, bee-computer.notion.site/help-center, whose
    # topic pages hold its questions and answers. A Notion site is drawn by its script, so Edge draws each page.
    {
        "sProduct": "Bee",
        "sScriptName": "getBeeHelp.py",
        "sSystem": "Bee's help centre, a public Notion site",
        "sFolder": "BeeHelp",
        "sZipName": "BeeHelp.zip",
        "sFetch": "edge",
        "iBrowserWait": 20,
        "iMaxPages": 150,
        "nDelay": 3.0,
        "sSeeds": '"https://bee-computer.notion.site/help-center"',
        "sFencePattern": r"^https://bee-computer\.notion\.site/[A-Za-z0-9-]+/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)bee",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # NOTION (16 December 2026, Jamal: "something called Motion or Notion"; both are gathered, Motion from its
    # llms.txt by getLlmsGuide). Notion's help centre, in its United States English edition at notion.com/help: its
    # reference docs at /help/<name>, its guides at /help/guides/<name>, and the topic pages that list them at
    # /help/category/<name>/all and /help/guides/category/<name>, from which the reader takes each article's topic.
    # Editions for other countries and languages (/en-gb/help, /nb-no/help and so on) stay out, as do Notion Academy,
    # the templates gallery and the developers' site.
    {
        "sProduct": "Notion",
        "sScriptName": "getNotionHelp.py",
        "sSystem": "Notion's help centre, its reference docs and its guides",
        "sFolder": "NotionHelp",
        "sZipName": "NotionHelp.zip",
        "iMaxPages": 1500,
        "nDelay": 2.0,
        "sSeeds": ('"https://www.notion.com/help/reference",\n'
                   '              "https://www.notion.com/help/guides",\n'
                   '              "https://www.notion.com/help/category/new-to-notion/all",\n'
                   '              "https://www.notion.com/help/category/write-edit-and-customize/all"'),
        "sFencePattern": r"^https://www\.notion\.com/help/((guides/)?(category/[a-z0-9-]+(/all)?|[a-z0-9-]+)|reference|guides)/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)notion",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # JAWS INSPECT (16 December 2026, Jamal: "Do app help guides for ARC Center by TPGI ... and JAWS Inspect by
    # Vispero"). Its help is public on TPGi's download page, read 16 December 2026: release notes from June 2023 to
    # November 2026, installation settings, a Quick Start Guide and a license server guide as PDFs, and six tutorial
    # videos with transcripts as plain text. Those addresses are the seeds and the fence; TPGi's article on testing for
    # JAWS compatibility joins them. The onboarding slides (a .pptx) and the installers stay out.
    {
        "sProduct": "JAWS Inspect",
        "sScriptName": "getJawsInspectHelp.py",
        "sSystem": "TPGi's JAWS Inspect download and support page, its guides and its tutorial transcripts",
        "sFolder": "JawsInspectHelp",
        "sZipName": "JawsInspectHelp.zip",
        "iMaxPages": 20,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join([
            '"https://www.tpgi.com/jaws-inspect-download/"',
            '"https://www.tpgi.com/how-to-test-for-jaws-compatibility/"',
            '"https://www.tpgi.com/wp-content/uploads/JAWS-Inspect-Quick-Start-Guide.pdf"',
            '"https://www.tpgi.com/wp-content/uploads/JAWS-Inspect-Activating-a-License-Server-and-Configuring-the-Clients.pdf"',
            '"https://www.tpgi.com/wp-content/uploads/JI-Full-Page-Report-Onboarding-Video-Final-1.txt"', '"https://www.tpgi.com/wp-content/uploads/2_JI_Onboarding_ElementUnderMouseReport_Final.txt"', '"https://www.tpgi.com/wp-content/uploads/3_JI_Onboarding_SayAllReport_Final.txt"', '"https://www.tpgi.com/wp-content/uploads/4_JI_Onboarding_ElementPropertiesReport_Final.txt"', '"https://www.tpgi.com/wp-content/uploads/5_JI_Onboarding_ARIALiveReport_Final.txt"', '"https://www.tpgi.com/wp-content/uploads/6_JI_Onboarding_SpeechViewerReport_Final.txt"']),
        "sFencePattern": r"^https://(www\.)?tpgi\.com/(jaws-inspect-download/?|how-to-test-for-jaws-compatibility/?|wp-content/uploads/(JAWS-Inspect-[A-Za-z-]+\.pdf|[0-9A-Za-z_-]*JI[_-][A-Za-z_-]+Final(-1)?\.txt))$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)jaws inspect|inspect",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # ARC (16 December 2026, the same request: "ARC Center by TPGI (a browser-based app for accessibility testing)").
    # TPGi's ARC Platform keeps its user guide and knowledge base inside the platform, for account holders, so the
    # public pages are gathered: the ARC Platform's eight pages in tpgi.com's own menu (read from the JAWS Inspect page
    # on 16 December 2026), Vispero's ARC page and the free ARC Toolkit's page, where tpgi.com now sends some of them,
    # TPGi's free testing tools page, and its HelpDesk quick guide transcript.
    {
        "sProduct": "ARC",
        "sScriptName": "getArcHelp.py",
        "sSystem": "the ARC Platform's and ARC Toolkit's public pages at TPGi and Vispero",
        "sFolder": "ArcHelp",
        "sZipName": "ArcHelp.zip",
        "iMaxPages": 30,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"%s"' % s for s in (
            "https://www.tpgi.com/arc-platform/", "https://www.tpgi.com/arc-platform/monitoring/",
            "https://www.tpgi.com/arc-platform/user-flows/", "https://www.tpgi.com/arc-platform/program-management/",
            "https://www.tpgi.com/arc-platform/knowledgebase/", "https://www.tpgi.com/arc-platform/tutor/",
            "https://www.tpgi.com/arc-platform/arc-integrations/", "https://www.tpgi.com/arc-platform/support/",
            "https://vispero.com/accessibility-audit-vpat-testing/arc/", "https://vispero.com/arc-toolkit/",
            "https://www.tpgi.com/free-accessibility-testing-tools/",
            "https://www.tpgi.com/wp-content/uploads/HelpDesk-Quick-Guide-1.txt")),
        "sFencePattern": r"^https://(www\.tpgi\.com/(arc-platform/[a-z0-9-]*/?|free-accessibility-testing-tools/?|wp-content/uploads/HelpDesk-Quick-Guide-1\.txt)|vispero\.com/(accessibility-audit-vpat-testing/arc|arc-toolkit)/?)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(?i)\barc\b",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # ARKE (16 December 2026, Jamal: "do an app help guide for the file management app"). A free, open source file
    # manager for Windows by Koimsurai, which says it works with screen readers; forwarded by Scott Marshall from Tech-VI.
    # Its help is Markdown in its public repository: the readme and the pages under docs that the readme links (the
    # features, keyboard, search, integration, system changes, benchmarks and what-Arke-won't-do pages, as named in the
    # readme of 15 December 2026). The raw files are gathered, as the Homer Tools' are; the fence also admits any other
    # page under docs, so a page the readme adds later is taken if a fetched page links it. Its changelog, its
    # contributing notes and its architecture page are for developers and stay out.
    {
        "sProduct": "Arke",
        "sScriptName": "getArkeHelp.py",
        "sSystem": "the readme and documentation pages in Arke's public repository",
        "sFolder": "ArkeHelp",
        "sZipName": "ArkeHelp.zip",
        "iMaxPages": 40,
        "nDelay": 2.0,
        "sSeeds": ",\n              ".join('"https://raw.githubusercontent.com/Koimsurai/Arke/main/%s.md"' % s
                                           for s in ("README", "docs/features", "docs/keyboard", "docs/search", "docs/integration",
                                                     "docs/system-changes", "docs/benchmarks", "docs/what-arke-wont-do")),
        "sFencePattern": r"^https://raw\.githubusercontent\.com/Koimsurai/Arke/main/(README|docs/(?!architecture)[a-z0-9-]+)\.md$",
        "sSubjectPattern": "",
        "sReadyPattern": r"[A-Za-z]",   # docs/search.md never names Arke, and was kept out (16 December 2026)
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # MOZILLA THUNDERBIRD (15 December 2026). Mozilla's help for the Thunderbird desktop program lives in its support
    # site, support.mozilla.org, beside Firefox's. Its Thunderbird page lists ten topics (Settings 68 articles, Email
    # and messaging 62, Installation and updates 44 and so on), and each topic page lists its articles; those are the
    # seeds, so the guide's categories are Mozilla's own topics. A Thunderbird article may link a Firefox one, which
    # the gate below does not follow further and buildGuide leaves out unless a Thunderbird topic lists it. The
    # forums, translated editions (any path not under en-US) and Thunderbird for Android are outside the fence.
    # EDGE (15 December 2026): the first run saved nothing. Every page answered 200 with a 160-word page calling
    # itself "Client Challenge", a check that a browser passes by running its script and Python cannot, so Edge draws
    # every page, as it does Glassdoor's.
    {
        "sProduct": "Mozilla Thunderbird",
        "sScriptName": "getMozillaThunderbirdHelp.py",
        "sSystem": "Mozilla's support site, its Thunderbird topics and their articles",
        "sFolder": "MozillaThunderbirdHelp",
        "sZipName": "MozillaThunderbirdHelp.zip",
        "iMaxPages": 500,
        "nDelay": 1.5,
        "sFetch": "edge",
        "iBrowserWait": 15,
        "sSeeds": ('"https://support.mozilla.org/en-US/products/thunderbird",\n'
                   + ",\n".join('              "https://support.mozilla.org/en-US/products/thunderbird/%s"' % s for s in (
                       "accounts", "accessibility", "email-and-messaging", "installation-and-updates",
                       "passwords-and-sign-in", "performance-and-connectivity", "privacy-and-security",
                       "search-tag-and-share", "settings", "tips-and-tricks"))),
        "sFencePattern": r"^https://support\.mozilla\.org/en-US/(products/thunderbird(/[a-z0-9-]+)?|kb/[A-Za-z0-9_%.-]+)/?$",
        "sSubjectPattern": r"Thunderbird",
        "sReadyPattern": r"(Thunderbird|Mozilla)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # CANVA (15 December 2026). Canva's help centre answers at www.canva.com/help/<article>/ and, for a few, at
    # /help/article/<article>; the four seeds were seen in search results, among them Canva's own pages on using a
    # screen reader in the editor and its keyboard shortcuts. Every other English edition (en_gb, en_au, en_in) and
    # every machine translation sits under a locale segment before /help/, so the fence, which wants /help/ straight
    # after the host, keeps the US English edition only. Canva's policies and its developers' site (canva.dev) are
    # outside it. Canva refused the fetching service used to probe it, so this first run is a plain fetch to learn
    # whether it refuses Python too; if its log shows 403 answers, the next version sets "sFetch": "edge".
    # SLOWER (15 December 2026): it did not refuse Python. It answered 196 pages in 23 minutes and then 429, too many
    # requests, and kept saying so through three rests, so the run stopped with 422 addresses queued. The next build
    # resumes from those, one page every six seconds rather than every one and a half.
    # RATIONED, NOT RUSHED (16 December 2026): at six seconds it gave 200 pages, then 429 through two rests until it was
    # stopped by hand, with about 550 queued. Its ration is about 200 pages a run whatever the pace, so the pace goes back
    # to three seconds and there are no rests: the first three refusals in a row end the run, and each build gathers
    # about 200 more.
    {
        "sProduct": "Canva",
        "sScriptName": "getCanvaHelp.py",
        "sSystem": "Canva's help centre at canva.com/help",
        "sFolder": "CanvaHelp",
        "sZipName": "CanvaHelp.zip",
        "iMaxPages": 1500,
        "nDelay": 3.0,
        "sRestMinutes": "",
        "sSeeds": ('"https://www.canva.com/help/",\n'
                   '              "https://www.canva.com/help/screen-reader-editor/",\n'
                   '              "https://www.canva.com/help/canva-accessibility-features/",\n'
                   '              "https://www.canva.com/help/article/keyboard-shortcuts"'),
        "sFencePattern": r"^https://www\.canva\.com/help/((article/)?[a-z0-9-]+/?)?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"Canva",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # BOX AND EGNYTE: both Zendesk centres. Box's Developer Resources and its admin courses are kept out when the
    # guide is built, by section, as Bitwarden's administrator half was; the listing gathers them with the rest.
    zendeskEstate("Box", "getBoxHelp.py", "BoxHelp", "support.box.com", 2500),
    zendeskEstate("Egnyte", "getEgnyteHelp.py", "EgnyteHelp", "helpdesk.egnyte.com", 2500),
    # CLUBHOUSE (17 November 2026): a Zendesk centre at support.clubhouse.com, probed before writing: its listings
    # answer, 116 articles in 38 sections. Its legal sections are gathered with the rest and left out when built.
    zendeskEstate("Clubhouse", "getClubhouseHelp.py", "ClubhouseHelp", "support.clubhouse.com", 300),
    # LEARNING, SERVICES AND FUNDING (17 November 2026), each probed first: Patreon's listing counts 431 articles,
    # GoFundMe's 164, Fiverr's 306 and Ko-fi's 120. Wyzant's centre answers at /hc/en-us with six categories; its
    # listing refused the probe, so the run's log will say whether it answers a harvester. Legal pages are gathered
    # with the rest and left out when built.
    zendeskEstate("Patreon", "getPatreonHelp.py", "PatreonHelp", "support.patreon.com", 600),
    zendeskEstate("GoFundMe", "getGoFundMeHelp.py", "GoFundMeHelp", "support.gofundme.com", 300),
    zendeskEstate("Fiverr", "getFiverrHelp.py", "FiverrHelp", "help.fiverr.com", 500),
    zendeskEstate("Ko-fi", "getKofiHelp.py", "KofiHelp", "help.ko-fi.com", 300),
    # MERCURY (19 November 2026): business and personal banking; its centre at support.mercury.com is Zendesk, with
    # Business and Personal categories. Legal pages are gathered with the rest and left out when built.
    zendeskEstate("Mercury", "getMercuryHelp.py", "MercuryHelp", "support.mercury.com", 600),
    # TESTRAIL (10 December 2026): test case management, by Gurock under IDERA. Its centre at support.testrail.com is
    # Zendesk, probed first: its listing counts 579 articles in six categories (User Guide, Server Guide, Integrations,
    # Test Automation, API Manual, Release Notes). The API Manual, Server Guide and Release Notes are left out when built.
    zendeskEstate("TestRail", "getTestRailHelp.py", "TestRailHelp", "support.testrail.com", 800),
    # GUSTO (10 December 2026): payroll, benefits and HR for small businesses. Its own help centre at support.gusto.com
    # was probed first: a site map of hubs (/hub/Employers-and-admins/...) and articles (/article/<number>/<title>), an
    # article page answering with its text. Hub pages link each article by its bare number as well, so only the titled
    # form the site map gives is inside the fence, each article once. Its reader is written once the first harvest is
    # seen; if the article text turns out to arrive by script, the block moves to Edge.
    {
        "sProduct": "Gusto",
        "sScriptName": "getGustoHelp.py",
        "sSystem": "Gusto's own help centre at support.gusto.com, read from its site map and its hubs",
        "sFolder": "GustoHelp",
        "sZipName": "GustoHelp.zip",
        "iMaxPages": 3000,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.gusto.com/sitemap.xml",\n'
                   '              "https://support.gusto.com/hub/"'),
        "sFencePattern": (r"^https://support\.gusto\.com/(sitemap\.xml|hub(/[A-Za-z0-9%._-]+)*/?"
                          r"|article/\d+/[A-Za-z0-9%._-]+/?)$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(Gusto|<urlset)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "    for oMatch in re.finditer(r'<loc>\\s*([^<]+?)\\s*</loc>', sText, re.I): lFound.append(html.unescape(oMatch.group(1)).strip())",
    },
    # ALPHA ANYWHERE (10 December 2026, Jamal: "Alpha 5 (or whatever the database management software is now called)").
    # Alpha Five became Alpha Anywhere; its documentation at documentation.alphasoftware.com was probed first. Its
    # Getting Started, User's Guide, How To and Troubleshooting pages are gathered; the guide pages list their children,
    # mostly through the site's own search address, which answers with a real list (version 11 keeps its search field and
    # encodes the spaces in its paths). Left out by the fence: the Reference (the Xbasic and JavaScript programming
    # interfaces, tens of thousands of pages) and the Release Notes. Its reader is written once the first harvest is seen.
    {
        "sProduct": "Alpha Anywhere",
        "sScriptName": "getAlphaAnywhereHelp.py",
        "sSystem": "Alpha Software's documentation site, pages kept as XML and drawn as HTML",
        "sFolder": "AlphaAnywhereHelp",
        "sZipName": "AlphaAnywhereHelp.zip",
        # 3,200 (10 December 2026): the first run, stopped by hand at 3,050 pages with 3,000 still queued, was reaching
        # past the guides through the search address into the programming reference. Capped just above what it has,
        # the next run gathers a little more, writes the manifest and the archive, and the reader keeps the guides.
        "iMaxPages": 3200,
        "nDelay": 1.0,
        "sSeeds": ('"https://documentation.alphasoftware.com/documentation/pages/GettingStarted/index.html",\n'
                   '              "https://documentation.alphasoftware.com/documentation/pages/Guides/index.xml",\n'
                   '              "https://documentation.alphasoftware.com/documentation/pages/HowTo/index.xml",\n'
                   '              "https://documentation.alphasoftware.com/documentation/pages/Troubleshooting/index.xml"'),
        "sFencePattern": (r"^https://documentation\.alphasoftware\.com/documentation/(pages/(GettingStarted|Guides|HowTo|Troubleshooting)/"
                          r"[^?#]*\.(xml|html?)|index\?search=[^&#]+)$"),
        "sKeepFields": "search",
        "sSubjectPattern": "",
        "sReadyPattern": r"(Alpha Anywhere|Alpha Five|alphasoftware)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # GOOGLE WORKSPACE (14 November 2026). Docs, Sheets, Slides, Vids and Drawings share one centre, the Docs
    # Editors help at support.google.com/docs, so one harvest serves a guide for each, split when built by the trail
    # above each article; Forms, gathered in September through a subject gate, can be rebuilt from it if fuller.
    # Calendar, Chat, Keep, Sites and Tasks each have a centre of their own. Drive (August), Gmail and Meet are built.
    googleEstate("Google Docs Editors", "getGoogleDocsEditorsHelp.py", "GoogleDocsEditorsHelp", "docs",
                 ["?hl=en", "answer/15067819?hl=en", "answer/15082957", "answer/2839737?hl=en"], 6000),
    googleEstate("Google Calendar", "getGoogleCalendarHelp.py", "GoogleCalendarHelp", "calendar",
                 ["?hl=en", "answer/168510?hl=en", "answer/2465776"], 1500),
    googleEstate("Google Chat", "getGoogleChatHelp.py", "GoogleChatHelp", "chat",
                 ["?hl=en", "answer/9854901", "answer/13985546"], 1500),
    googleEstate("Google Keep", "getGoogleKeepHelp.py", "GoogleKeepHelp", "keep",
                 ["?hl=en", "answer/2888240?hl=en", "topic/3316156?hl=en"], 600),
    googleEstate("Google Sites", "getGoogleSitesHelp.py", "GoogleSitesHelp", "sites",
                 ["?hl=en", "answer/6372878?hl=en", "answer/98216"], 800),
    googleEstate("Google Tasks", "getGoogleTasksHelp.py", "GoogleTasksHelp", "tasks",
                 ["?hl=en", "answer/7675772", "answer/7675838", "answer/9901136"], 300),
    # GEMINI FOR HOME (19 December 2026, Jamal: guides for "the Google and Apple equivalents of the Amazon Echo/Alexa
    # device"). Google's answer to the Echo is its speakers and displays -- the Google Home Speaker of June 2026 and the
    # Nest Mini, Audio and Hub -- whose voice assistant is now Gemini for Home, the successor to Google Assistant. Their
    # help lives in the Google Home help centre, beside cameras, thermostats and locks, so a subject gate keeps the
    # crawl to speakers, displays and the voice assistant: a page off that subject is kept, but its links not followed.
    dict(googleEstate("Gemini for Home", "getGeminiForHomeHelp.py", "GeminiForHomeHelp", "googlehome",
                      ["?hl=en", "answer/16618650?hl=en", "answer/16613534?hl=en", "topic/7196250?hl=en", "answer/7029485?hl=en"], 900),
         sSubjectPattern=r"(speaker|display|gemini|hey google|nest (hub|mini|audio)|home mini|voice|assistant|alarm|timer|music|broadcast|routine|call)"),
    # KICKSTARTER (17 November 2026): an Intercom centre at help.kickstarter.com/hc/en-us, which counts its own
    # collections -- basics 54, backers 64, creators 177, creators' educational resources 14 -- so about 309 articles.
    # Intercom publishes no listing, so the crawl follows the collections to the articles.
    {
        "sProduct": "Kickstarter",
        "sScriptName": "getKickstarterHelp.py",
        "sSystem": "Intercom at help.kickstarter.com",
        "sFolder": "KickstarterHelp",
        "sZipName": "KickstarterHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": '"https://help.kickstarter.com/hc/en-us"',
        "sFencePattern": r"^https://help\.kickstarter\.com/(hc/)?en(-us)?(/(articles|collections|sections|categories)/[A-Za-z0-9_%-]+)?/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(intercom|<article|collections/|articles/)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # WYZANT (19 November 2026, third version). Wyzant's help centre is no longer Zendesk: support.wyzant.com/hc/en-us now
    # answers with a WordPress site, whose front page links six audience sections (students-parents, tutors,
    # online-learning-studio, wyzant-for-schools, wyzant-for-higher-ed, policies-and-contact-us), each linking its
    # topics (students-parents/student-billing), each topic its articles (.../student-billing/why-was-i-charged-1-00/).
    # The Zendesk fence kept every one of those out, so the run of 19 November saved nothing. The sections are the
    # seeds; the Spanish topic (en-espanol) and the legal pages (privacy-policy-and-terms-of-use) are fenced out.
    {
        "sProduct": "Wyzant",
        "sScriptName": "getWyzantHelp.py",
        "sSystem": "the WordPress help centre at support.wyzant.com",
        "sFolder": "WyzantHelp",
        "sZipName": "WyzantHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.wyzant.com/students-parents/",\n'
                   '              "https://support.wyzant.com/tutors/",\n'
                   '              "https://support.wyzant.com/online-learning-studio/",\n'
                   '              "https://support.wyzant.com/wyzant-for-schools/",\n'
                   '              "https://support.wyzant.com/wyzant-for-higher-ed/",\n'
                   '              "https://support.wyzant.com/policies-and-contact-us/"'),
        "sFencePattern": r"^https://support\.wyzant\.com/(?!.*(en-espanol|privacy-policy-and-terms-of-use))(students-parents|tutors|online-learning-studio|wyzant-for-schools|wyzant-for-higher-ed|policies-and-contact-us)(/[a-z0-9-]+){0,2}/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"Wyzant",
        "sOkStatuses": "200",
        "sExtraLinks": "",
    },
    # HOME DEPOT (17 November 2026): no help centre, but a customer service hub at /c/customer_service, probed before
    # writing, that links some fifteen pages: an FAQ of 19 questions, delivery, returns and refunds, tracking and
    # cancelling an order, the credit card, recalls, protection plans, subscriptions, gift cards, tool and truck rental
    # and the military discount. The fence names those pages and no others, so the store's catalogue and its thousands
    # of DIY project articles stay out. Home Depot's site defends itself against plain requests, so Edge draws each page.
    # REFUSED after its first run (17 November 2026): Edge was given the hub, which is only links, and an "Error Page"
    # for every page after it. Kept as the record; refusal-rules.md says why it is not run again.
    {
        "sProduct": "Home Depot",
        "sScriptName": "getHomeDepotHelp.py",
        "sSystem": "the customer service pages at homedepot.com/c, drawn by Microsoft Edge",
        "sFolder": "HomeDepotHelp",
        "sZipName": "HomeDepotHelp.zip",
        "iMaxPages": 40,
        "nDelay": 2.0,
        "sFetch": "edge",
        "iBrowserWait": 15,
        "sSeeds": ('"https://www.homedepot.com/c/customer_service",\n'
                   '              "https://www.homedepot.com/c/Customer_Support_Answers"'),
        "sFencePattern": (r"^https://www\.homedepot\.com/(c/(customer_service|Customer_Support_Answers|how-to-track-an-order|"
                          r"how-to-cancel-an-order|Return_Policy|refund-policy|delivery|credit-center|Product_Recalls|"
                          r"The_Home_Depot_Protection_Plans|subscription_service|gift-cards|tool_and_truck_rental|military)|"
                          r"rebate-center/index\.html)/?$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"Home Depot",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # GLASSDOOR: a Salesforce help centre (help.glassdoor.com/s/article/..., /s/topic/...), drawn by script in the
    # page, as OpenTable's was, so Edge fetches it with thirty seconds a page. No language field in the seeds: the
    # crawler drops it, and a seed must pass its own fence before anything is cleaned.
    {
        "sProduct": "Glassdoor",
        "sScriptName": "getGlassdoorHelp.py",
        "sSystem": "the Salesforce help centre at help.glassdoor.com, drawn by Microsoft Edge",
        "sFolder": "GlassdoorHelp",
        "sZipName": "GlassdoorHelp.zip",
        "iMaxPages": 400,
        "nDelay": 1.0,
        "sFetch": "edge",
        "iBrowserWait": 30,
        "sSeeds": ('"https://help.glassdoor.com/s/topic/0TO1E000000EMvWWAW/getting-started",\n'
                   '              "https://help.glassdoor.com/s/topic/0TO1E000000EMvRWAW/employer-center-basics",\n'
                   '              "https://help.glassdoor.com/s/article/How-to-link-your-Glassdoor-and-Indeed-accounts"'),
        "sFencePattern": r"^https://help\.glassdoor\.com/s/(article|topic)/[A-Za-z0-9_%./-]+$",
        "sSubjectPattern": "",
        "sReadyPattern": r"Glassdoor",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # CLAUDE (19 November 2026). Anthropic's help centre, support.claude.com, is Intercom, drawn on the server, so a plain
    # fetch reads it. Its collections are walked to the articles, as Kickstarter's are. Four collections are fenced
    # out because the collection leaves them out: Claude API and Console (5370014), Amazon Bedrock (4078537),
    # Identity management (17270717), and Privacy and legal (4078534). An article in one of those that another
    # article links to may still arrive; buildGuide sets it aside by its trail. The fifteen collections held about
    # 400 articles that day, so 700 pages leaves room for the collection pages and growth.
    {
        "sProduct": "Claude",
        "sScriptName": "getClaudeHelp.py",
        "sSystem": "Intercom at support.claude.com",
        "sFolder": "ClaudeHelp",
        "sZipName": "ClaudeHelp.zip",
        "iMaxPages": 700,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.claude.com/en/",\n'
                   '              "https://support.claude.com/en/collections/4078531-claude",\n'
                   '              "https://support.claude.com/en/collections/5953830-pro-max-and-ultra-plans",\n'
                   '              "https://support.claude.com/en/collections/9387370-team-and-enterprise-plans",\n'
                   '              "https://support.claude.com/en/collections/19667525-claude-cowork",\n'
                   '              "https://support.claude.com/en/collections/14445694-claude-code",\n'
                   '              "https://support.claude.com/en/collections/16163169-claude-desktop",\n'
                   '              "https://support.claude.com/en/collections/9387080-claude-mobile-apps",\n'
                   '              "https://support.claude.com/en/collections/15399129-connectors",\n'
                   '              "https://support.claude.com/en/collections/18031491-claude-in-chrome",\n'
                   '              "https://support.claude.com/en/collections/12630177-claude-for-education",\n'
                   '              "https://support.claude.com/en/collections/4078535-safeguards",\n'
                   '              "https://support.claude.com/en/articles/17631495-get-started-with-claude-duet",\n'
                   '              "https://support.claude.com/en/articles/17666484-how-to-use-link-by-stripe-with-claude-duet",\n'
                   '              "https://support.claude.com/en/articles/17666489-how-to-use-shop-pay-with-claude-duet"'),
        "sFencePattern": r"^https://support\.claude\.com/en(/(articles|collections)/(?!(5370014|4078537|17270717|4078534)-)[A-Za-z0-9_%-]+)?/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(intercom|<article|collections/|articles/)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # TWITCH (19 November 2026). help.twitch.tv is a Salesforce help centre like Glassdoor's: a plain fetch reads about
    # seven words of an empty shell, so Edge draws each page with thirty seconds a page. The front page and one article
    # known to answer that day are the seeds; each article's "Trending Articles" and topic links carry the crawl on.
    # Its reader in buildGuide waits for the first harvest, since no Salesforce page has been read here yet.
    {
        "sProduct": "Twitch",
        "sScriptName": "getTwitchHelp.py",
        "sSystem": "the Salesforce help centre at help.twitch.tv, drawn by Microsoft Edge",
        "sFolder": "TwitchHelp",
        "sZipName": "TwitchHelp.zip",
        "iMaxPages": 500,
        "nDelay": 1.0,
        "sFetch": "edge",
        "iBrowserWait": 30,
        "sSeeds": ('"https://help.twitch.tv/s/",\n'
                   '              "https://help.twitch.tv/s/article/requesting-your-data-from-twitch"'),
        "sFencePattern": r"^https://help\.twitch\.tv/s/((article|topic)/[A-Za-z0-9_%./-]+)?/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"Twitch",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # PAYMENTS AND BUSINESS TOOLS (19 November 2026), each probed first. Readers for the custom centres are written once
    # their first harvests are seen, as Twitch's was; Mercury's Zendesk listing is read by readZendeskSection.
    #
    # STRIPE AND LINK, DRAWN BY EDGE (20 November 2026): the first plain runs saved 1,367 Stripe pages whose text was the
    # title alone -- the article arrives later, by script -- so both are drawn by Edge, fifteen seconds a page. Stripe
    # takes six hours or so; Control+C stops it and the next build resumes.
    # Stripe's own support sites, articles at /questions/<slug> and topics
    # at /topics/<slug>. Stripe's developer documentation lives at docs.stripe.com, outside the fence, since this
    # collection leaves programming interfaces out. Link is Stripe's saved-checkout service, with a site of its own.
    {
        "sProduct": "Stripe",
        "sScriptName": "getStripeHelp.py",
        "sSystem": "Stripe's support site at support.stripe.com",
        "sFolder": "StripeHelp",
        "sZipName": "StripeHelp.zip",
        "iMaxPages": 3000,
        "sFetch": "edge",
        "iBrowserWait": 15,
        "nDelay": 1.0,
        "sSeeds": '"https://support.stripe.com/"',
        "sFencePattern": r"^https://support\.stripe\.com/((questions|topics)/[A-Za-z0-9_%-]+)?/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"Stripe",
        "sOkStatuses": "200",
        "sExtraLinks": ('    # Stripe\'s support sites write their question and topic links into the page\'s data, not as links,\n'
                        '    # so the first run of 20 November 2026 saved the front page and nothing else.\n'
                        '    for oFound in re.finditer(r"(?<![A-Za-z0-9_-])/?((?:questions|topics)/[a-z0-9][a-z0-9-]*)", sText):\n'
                        '        lFound.append("https://support.stripe.com/" + oFound.group(1))\n'),
    },
    {
        "sProduct": "Link",
        "sScriptName": "getLinkHelp.py",
        "sSystem": "Link's support site at support.link.com",
        "sFolder": "LinkHelp",
        "sZipName": "LinkHelp.zip",
        "iMaxPages": 400,
        "sFetch": "edge",
        "iBrowserWait": 15,
        "nDelay": 1.0,
        "sSeeds": ('"https://support.link.com/",\n'
                   '              "https://support.link.com/topics/data-privacy",\n'
                   '              "https://support.link.com/topics/crypto",\n'
                   '              "https://support.link.com/topics/link-balance",\n'
                   '              "https://support.link.com/topics/purchase-protections"'),
        "sFencePattern": r"^https://support\.link\.com/((questions|topics)/[A-Za-z0-9_%-]+)?/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"Link",
        "sOkStatuses": "200",
        "sExtraLinks": ('    # Stripe\'s support sites write their question and topic links into the page\'s data, not as links,\n'
                        '    # so the first run of 20 November 2026 saved the front page and nothing else.\n'
                        '    for oFound in re.finditer(r"(?<![A-Za-z0-9_-])/?((?:questions|topics)/[a-z0-9][a-z0-9-]*)", sText):\n'
                        '        lFound.append("https://support.link.com/" + oFound.group(1))\n'),
    },
    # SHOP AND SHOP PAY: one centre at help.shop.app, Shopify's own, with sections at /en/shop/<section> and articles at
    # /en/shop/<section>/<article>. Shop Pay and Shop Pay Installments are sections of it, so one harvest serves both
    # guides, split when built by section.
    {
        "sProduct": "Shop",
        "sScriptName": "getShopHelp.py",
        "sSystem": "Shopify's help centre for Shop and Shop Pay at help.shop.app",
        "sFolder": "ShopHelp",
        "sZipName": "ShopHelp.zip",
        "iMaxPages": 500,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.shop.app/en/shop",\n'
                   '              "https://help.shop.app/en/shop/shop-pay",\n'
                   '              "https://help.shop.app/en/shop/shop-pay-installments"'),
        "sFencePattern": r"^https://help\.shop\.app/en/shop(/[a-z0-9-]+){0,2}/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"Shop",
        "sOkStatuses": "200",
        "sExtraLinks": "",
    },
    # HUBSPOT: its knowledge base, knowledge.hubspot.com, categories at /<category> and articles at /<folder>/<slug>,
    # English at the root and sixteen languages under a prefix, all fenced out. It is large -- several thousand
    # articles -- so it comes last in a queue and its ceiling is high; a stopped run resumes where it stopped.
    # /page/<n> IS FENCED OUT (20 November 2026): the front page's paging gave 1,906 listing pages, half the first harvest,
    # each a copy of the same list; every article is reached from its category pages without them.
    {
        "sProduct": "HubSpot",
        "sScriptName": "getHubSpotHelp.py",
        "sSystem": "HubSpot's knowledge base at knowledge.hubspot.com",
        "sFolder": "HubSpotHelp",
        "sZipName": "HubSpotHelp.zip",
        "iMaxPages": 8000,
        "nDelay": 1.0,
        "sSeeds": '"https://knowledge.hubspot.com/"',
        "sFencePattern": r"^https://knowledge\.hubspot\.com/(?!(es|de|ja|pt|fr|nl|it|pl|sv|fi|zh-tw|da|no|ko|th|zh-cn|page)(/|$))([a-z0-9-]+(/[a-z0-9-]+)?)?/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"HubSpot",
        "sOkStatuses": "200",
        "sExtraLinks": "",
    },
    # GUIDE: the Windows AI assistant for blind and low-vision people that describes the screen and acts on it
    # (guideinteraction.com; not guide.co, a recruiting product). Its questions are on its front page; support,
    # about, organizations and the blog beside it. The installer, terms and privacy pages are outside the fence.
    {
        "sProduct": "Guide",
        "sScriptName": "getGuideHelp.py",
        "sSystem": "guideinteraction.com: the front page's questions, support, about, organizations and the blog",
        "sFolder": "GuideHelp",
        "sZipName": "GuideHelp.zip",
        "iMaxPages": 80,
        "nDelay": 1.0,
        "sSeeds": ('"https://www.guideinteraction.com/",\n'
                   '              "https://www.guideinteraction.com/support",\n'
                   '              "https://www.guideinteraction.com/about",\n'
                   '              "https://www.guideinteraction.com/organizations",\n'
                   '              "https://www.guideinteraction.com/blog"'),
        "sFencePattern": r"^https://www\.guideinteraction\.com/((support|about|organizations|blog)(/[a-z0-9-]+)?/?)?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"Guide",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # LEARNING ALLY: public question pages on two hosts, learningally.org/help and go.learningally.org/help, probed
    # in September (3,185 words on the first). The member sign-in is not needed and not asked for.
    {
        "sProduct": "Learning Ally",
        "sScriptName": "getLearningAllyHelp.py",
        "sSystem": "the public question pages at learningally.org/help and go.learningally.org/help",
        "sFolder": "LearningAllyHelp",
        "sZipName": "LearningAllyHelp.zip",
        "iMaxPages": 60,
        "nDelay": 1.0,
        "sSeeds": ('"https://learningally.org/help/",\n'
                   '              "https://learningally.org/help/techsupport",\n'
                   '              "https://learningally.org/Help/Membership",\n'
                   '              "https://learningally.org/help/integrations-overview",\n'
                   '              "https://go.learningally.org/help",\n'
                   '              "https://go.learningally.org/help/services",\n'
                   '              "https://go.learningally.org/help/getting-started"'),
        "sFencePattern": r"^https://(go\.|www\.)?learningally\.org/help(/[a-z0-9-]+)?/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"Learning Ally",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # LIBRIVOX: its help is its wiki -- how LibriVox works, getting its audio and podcasts, and the guides for
    # volunteers who record, edit and proof-listen. Namespaces (Special:, Talk:, User:), translated home pages and
    # templates are outside the fence; MediaWiki's ?title= links are kept by cleanAddress (version 3).
    {
        "sProduct": "LibriVox",
        "sScriptName": "getLibriVoxHelp.py",
        "sSystem": "the LibriVox wiki: listening, getting the audio, and the volunteers' guides",
        "sFolder": "LibriVoxHelp",
        "sZipName": "LibriVoxHelp.zip",
        "iMaxPages": 600,
        "nDelay": 1.0,
        "sSeeds": ('"https://wiki.librivox.org/index.php/Main_Page",\n'
                   '              "https://wiki.librivox.org/index.php/How_LibriVox_Works",\n'
                   '              "https://wiki.librivox.org/index.php/How_To_Get_LibriVox_Audio_Files",\n'
                   '              "https://wiki.librivox.org/index.php/Podcasting_and_Streaming_Audio",\n'
                   '              "https://wiki.librivox.org/index.php/Newbie_Guide_to_Recording",\n'
                   '              "https://wiki.librivox.org/index.php/How_to_Volunteer",\n'
                   '              "https://wiki.librivox.org/index.php/Guide_for_Proof-listeners",\n'
                   '              "https://wiki.librivox.org/index.php/Audacity_FAQ",\n'
                   '              "https://wiki.librivox.org/index.php/Instructional_Videos"'),
        "sFencePattern": (r"^https://wiki\.librivox\.org/index\.php(/(?![^?]*(Translation|_Old|Template|%3A))[A-Za-z0-9_%(),.!'-]+"
                          r"|\?title=(?![^&]*(Translation|_Old|Template|%3A))[A-Za-z0-9_%(),.!'+-]+)$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(mw-content-text|mediawiki)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # BLIND TRAVEL AND COMMUNITY APPS (22 November 2026), each probed first, asked for by Jamal.
    #
    # CHATTER: the social app of live audio and video rooms that the AI for the Blind group meets on. Its Knowledge Base,
    # support.chattersocial.io, is Help Scout Docs: articles at /article/<number>-<slug>, categories at
    # /category/<number>-<slug>, the release notes at /updates. Searches found the articles drawn on the server, with
    # their steps in the page. The site's robots.txt did not answer the web fetcher here, so the seeds take the front
    # page, its sitemap, and five articles seen that day; the community guidelines on the main site come too, as the
    # rules a user meets in a room.
    # FOURTH TRY THROUGH EDGE (23 November 2026). The third run reached chattersocial.io but not one page of
    # support.chattersocial.io: Python's TLS ended in "tlsv1 alert internal error" and curl's Windows TLS in
    # SEC_E_INTERNAL_ERROR, on every address, three times each, so the host refuses the handshakes Windows and
    # Python offer. Edge brings its own TLS, Chromium's, which browsers reach the knowledge base with, so the block
    # is now fetched by Edge. Help Scout draws its articles on the server, so a short wait does; the ceiling falls
    # to 150 pages, as a Help Scout base of this size has fewer than a hundred. If Edge is refused too, the log will
    # say so on the first address and Chatter is a refusal of the fourth shape: the request itself refused.
    {
        "sProduct": "Chatter",
        "sScriptName": "getChatterHelp.py",
        "sSystem": "Help Scout Docs at support.chattersocial.io, fetched by Microsoft Edge",
        "sFolder": "ChatterHelp",
        "sZipName": "ChatterHelp.zip",
        "iMaxPages": 150,
        "nDelay": 1.0,
        "sFetch": "edge",
        "iBrowserWait": 5,
        "sSeeds": ('"https://support.chattersocial.io/",\n'
                   '              "https://support.chattersocial.io/sitemap.xml",\n'
                   '              "https://support.chattersocial.io/article/5-welcome-to-chatter",\n'
                   '              "https://support.chattersocial.io/article/14-sign-up",\n'
                   '              "https://support.chattersocial.io/article/17-host-a-live-room",\n'
                   '              "https://support.chattersocial.io/article/44-find-and-join-live-rooms",\n'
                   '              "https://support.chattersocial.io/article/56-feedback-and-support",\n'
                   '              "https://support.chattersocial.io/updates",\n'
                   '              "https://chattersocial.io/community-guidelines"'),
        "sFencePattern": (r"^https://(support\.chattersocial\.io(/((article|category|collection)/[0-9]+-[A-Za-z0-9_%-]+|sitemap\.xml|[Uu]pdates))?"
                          r"|chattersocial\.io/community-guidelines)/?$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(Chatter Knowledge Base|Community Guidelines|<article)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # OORION: finds objects and text around a blind or low vision person with the phone's camera, and guides the way to
    # them. oorion.fr has no help centre, FAQ or guide; its application page describes each feature in about 800 words
    # of French ("Chercher un objet", "Chercher un texte", "Ajout d'objets personnels" and the rest). The English
    # edition the language menu offers did not load from here, so both addresses are seeds. Gathered so the build can
    # judge on the evidence: too thin for a guide of its own, by refusal-rules, unless the English page adds to it.
    {
        "sProduct": "OOrion",
        "sScriptName": "getOOrionHelp.py",
        "sSystem": "the application page of oorion.fr, in French and English",
        "sFolder": "OOrionHelp",
        "sZipName": "OOrionHelp.zip",
        "iMaxPages": 12,
        "nDelay": 1.0,
        "sFetch": "edge",
        "iBrowserWait": 10,
        "sSeeds": ('"https://www.oorion.fr/application",\n'
                   '              "https://www.oorion.fr/en/application",\n'
                   '              "https://www.oorion.fr/en"'),
        "sFencePattern": r"^https://www\.oorion\.fr/(en/?|en/application|application)$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(OOrion)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # PICCYBOT, WITH PICCYBOT LIVE: describes photos and videos aloud, and PiccyBot Live gives live descriptions through
    # Meta's smart glasses. piccybot.com is drawn entirely by script -- a plain request reads the title alone -- so Edge
    # draws it. Whether it holds any help is not yet known: the App Store listing and a long AppleVis thread are not
    # help, and the app has its own help menu. This first run is the probe the skill asks for; the reader in buildGuide
    # waits for what it brings back.
    {
        "sProduct": "PiccyBot",
        "sScriptName": "getPiccyBotHelp.py",
        "sSystem": "piccybot.com, drawn by Microsoft Edge",
        "sFolder": "PiccyBotHelp",
        "sZipName": "PiccyBotHelp.zip",
        "iMaxPages": 60,
        "nDelay": 1.0,
        "sFetch": "edge",
        "iBrowserWait": 15,
        "sSeeds": '"https://www.piccybot.com/"',
        "sFencePattern": r"^https://(www\.)?piccybot\.com(/[A-Za-z0-9_%./-]*)?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(PiccyBot)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # QGIS (28 November 2026): the free desktop GIS, asked for as a tool for transit data analysis. Its help is a Sphinx
    # site at docs.qgis.org, three manuals written for people using QGIS: the User Guide, the Training Manual and A Gentle
    # Introduction to GIS. Pinned to 3.44, the release docs.qgis.org/latest served on 28 November 2026 (its own pages
    # link to /3.44/, not /latest/), so the version list on every page cannot lead the crawl into 3.40, 3.34 or testing,
    # and one release is gathered once. Refused: the PyQGIS cookbook, the server manual and the developers' guide
    # (outside the fence: they are written for programmers and server administrators), the Training Manual's QGIS
    # Server module and its page on contributing to the manual, every translated edition (only /en/ is inside), and
    # Sphinx's own machinery (_sources, _images, _static, genindex, search). QGIS has no transit tools of its own;
    # GTFS work is done with plugins, whose help is a README on GitHub, and those are not gathered here.
    {
        "sProduct": "QGIS",
        "sScriptName": "getQgisHelp.py",
        "sSystem": "the QGIS project's own documentation, published with Sphinx",
        "sFolder": "QgisHelp",
        "sLogName": "getQgisHelp.log",
        "sZipName": "QgisHelp.zip",
        "iMaxPages": 1500,
        "nDelay": 1.5,
        "sSeeds": ('"https://docs.qgis.org/3.44/en/docs/user_manual/index.html",\n'
                   '              "https://docs.qgis.org/3.44/en/docs/training_manual/index.html",\n'
                   '              "https://docs.qgis.org/3.44/en/docs/gentle_gis_introduction/index.html"'),
        # The refusals look at the WHOLE address, so the lookahead stands before the host, not after the manual's
        # name: placed after "training_manual/", it could never see "training_manual/qgis_server/" (the leading-path
        # fault in fence-faults.md, caught here by a predicate before the first run).
        "sFencePattern": (r"^(?!.*(_sources|_images|_static|_downloads|genindex|search\.html|training_manual/qgis_server/"
                          r"|training_manual/appendix/contribute))"
                          r"https://docs\.qgis\.org/3\.44/en/docs/(user_manual|training_manual|gentle_gis_introduction)/"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(QGIS)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # ZENODO (29 November 2026): CERN's open repository for research outputs, where anyone uploads data, software or
    # papers and gets a DOI. Probed that day: the help site help.zenodo.org has Docs (Get started, Deposit, Collaborate
    # and share, Communities, and About with what's new), Guides and an FAQ, and the FAQ's articles live in a Zammad
    # knowledge base at support.zenodo.org/help/en-gb, one category per subject. Zammad addresses are
    # /help/en-gb/<category>/<answer>, each an id and a slug, drawn on the server, so Python reads them. Left out by
    # the fence: the API category (31), Policies (13) and Data privacy (32), which are developer and legal material,
    # and developers.zenodo.org, a separate host the fence never names. Every category is a seed, so a category the
    # front page does not link is still read.
    {
        "sProduct": "Zenodo",
        "sScriptName": "getZenodoHelp.py",
        "sSystem": "help.zenodo.org and its Zammad FAQ at support.zenodo.org",
        "sFolder": "ZenodoHelp",
        "sZipName": "ZenodoHelp.zip",
        "iMaxPages": 500,
        "nDelay": 1.0,
        "sSeeds": ",\n              ".join('"%s"' % sSeed for sSeed in [
            "https://help.zenodo.org/docs/",
            "https://help.zenodo.org/guides/",
            "https://help.zenodo.org/faq/",
            "https://support.zenodo.org/help/en-gb",
            "https://support.zenodo.org/help/en-gb/18-general",
            "https://support.zenodo.org/help/en-gb/22-account",
            "https://support.zenodo.org/help/en-gb/1-upload-deposit",
            "https://support.zenodo.org/help/en-gb/6-collaborate-and-share",
            "https://support.zenodo.org/help/en-gb/11-communities",
            "https://support.zenodo.org/help/en-gb/4-usage-statistics",
            "https://support.zenodo.org/help/en-gb/25-citations",
            "https://support.zenodo.org/help/en-gb/2-content",
            "https://support.zenodo.org/help/en-gb/24-github-integration"
        ]),
        "sFencePattern": (r"^https://(help\.zenodo\.org/(docs|guides|faq)(/[A-Za-z0-9._-]+)*"
                          r"|support\.zenodo\.org/help/en-gb(/(?!(31|13|32)-)[0-9]+-[A-Za-z0-9_-]+(/[0-9]+-[A-Za-z0-9_-]+)?)?)/?$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(Zenodo)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # OPENAIRE (29 November 2026): the European open science infrastructure behind Explore, Argos, Monitor, Provide,
    # OpenAPC, Episciences and the rest. Probed that day: its helpdesk is a Zammad knowledge base like Zenodo's, at
    # helpdesk.openaire.eu/help/en-gb, one category per service, every one a seed. Its www site's Guides page lists
    # about forty guides, each at a one-word address (/zenodo-guide, /making-sense-of-the-fair-principles), and the
    # www site keeps its news at the same kind of address, so the fence names each guide rather than every one-word
    # address: a fence of "any slug" would have crawled the whole site. Kept: the guides for researchers, for content
    # providers and for OpenAIRE's services. Left out: the guides for funders and research administrators (policy
    # checklists, model policies, the policy makers' toolkit), which are administrator material, and the guides on
    # other hosts (guidelines.openaire.eu, the usage statistics guidelines), which are written for repository developers.
    {
        "sProduct": "OpenAIRE",
        "sScriptName": "getOpenAIREHelp.py",
        "sSystem": "the OpenAIRE helpdesk's Zammad knowledge base and the guides on www.openaire.eu",
        "sFolder": "OpenAIREHelp",
        "sZipName": "OpenAIREHelp.zip",
        "iMaxPages": 500,
        "nDelay": 1.0,
        "sSeeds": ",\n              ".join('"%s"' % sSeed for sSeed in [
            "https://helpdesk.openaire.eu/help/en-gb",
            "https://helpdesk.openaire.eu/help/en-gb/8-argos",
            "https://helpdesk.openaire.eu/help/en-gb/11-episciences",
            "https://helpdesk.openaire.eu/help/en-gb/6-openaire-connect",
            "https://helpdesk.openaire.eu/help/en-gb/12-openaire-graph",
            "https://helpdesk.openaire.eu/help/en-gb/7-openaire-monitor",
            "https://helpdesk.openaire.eu/help/en-gb/26-openaire-openorgs",
            "https://helpdesk.openaire.eu/help/en-gb/9-openaire-provide",
            "https://helpdesk.openaire.eu/help/en-gb/10-openapc",
            "https://helpdesk.openaire.eu/help/en-gb/5-scholexplorer",
            "https://helpdesk.openaire.eu/help/en-gb/38-subscriptions",
            "https://helpdesk.openaire.eu/help/en-gb/60-myresearchfolio",
            "https://helpdesk.openaire.eu/help/en-gb/45-usagecounts",
            "https://www.openaire.eu/guides",
            "https://www.openaire.eu/faq",
            "https://www.openaire.eu/amnesia-guide",
            "https://www.openaire.eu/argos-guide",
            "https://www.openaire.eu/can-i-reuse-someone-else-research-data",
            "https://www.openaire.eu/claim-publication",
            "https://www.openaire.eu/content-enrichment-guide",
            "https://www.openaire.eu/data-reuse-use-cases",
            "https://www.openaire.eu/episciences-guide",
            "https://www.openaire.eu/guides-usage-counts",
            "https://www.openaire.eu/how-can-i-ensure-my-data-remain-understandable-over-time",
            "https://www.openaire.eu/how-can-identifiers-improve-the-dissemination-of-your-research-outputs",
            "https://www.openaire.eu/how-do-i-keep-track-of-different-versions",
            "https://www.openaire.eu/how-do-i-know-if-my-research-data-is-protected",
            "https://www.openaire.eu/how-do-i-license-my-research-data",
            "https://www.openaire.eu/how-do-i-prepare-my-data-for-sharing",
            "https://www.openaire.eu/how-should-i-organise-my-files-and-folders",
            "https://www.openaire.eu/how-to-comply-with-horizon-europe-mandate-for-publications",
            "https://www.openaire.eu/how-to-comply-with-horizon-europe-mandate-for-rdm",
            "https://www.openaire.eu/making-sense-of-the-fair-principles",
            "https://www.openaire.eu/making-your-repository-open",
            "https://www.openaire.eu/non-digital-data-guide",
            "https://www.openaire.eu/open-science-in-horizon-europe-proposal",
            "https://www.openaire.eu/openaire-explore-integration-with-the-orcid-search-and-link-wizard",
            "https://www.openaire.eu/openapc-guide",
            "https://www.openaire.eu/opencitations-guide",
            "https://www.openaire.eu/rdm-in-horizon-europe-proposals",
            "https://www.openaire.eu/register-ojs-journal",
            "https://www.openaire.eu/reporting-to-the-ec",
            "https://www.openaire.eu/research-community-gateway-guide",
            "https://www.openaire.eu/scholexplorer-guide",
            "https://www.openaire.eu/should-my-research-data-be-open",
            "https://www.openaire.eu/validator-registration-guide",
            "https://www.openaire.eu/what-changes-when-my-research-involves-sensitive-data",
            "https://www.openaire.eu/what-do-i-need-to-think-about-before-during-and-after-my-research",
            "https://www.openaire.eu/what-really-counts-as-research-data",
            "https://www.openaire.eu/what-should-i-think-about-before-i-start-collecting-data",
            "https://www.openaire.eu/where-should-i-share-my-research-data",
            "https://www.openaire.eu/where-should-my-research-data-be-stored-during-the-project",
            "https://www.openaire.eu/zenodo-guide"
        ]),
        "sFencePattern": (r"^https://(helpdesk\.openaire\.eu/help/en-gb(/[0-9]+-[A-Za-z0-9_-]+(/[0-9]+-[A-Za-z0-9_-]+)?)?"
                          r"|www\.openaire\.eu/(guides|faq|amnesia-guide|argos-guide|can-i-reuse-someone-else-research-data|claim-publication|content-enrichment-guide|data-reuse-use-cases|episciences-guide|guides-usage-counts|how-can-i-ensure-my-data-remain-understandable-over-time|how-can-identifiers-improve-the-dissemination-of-your-research-outputs|how-do-i-keep-track-of-different-versions|how-do-i-know-if-my-research-data-is-protected|how-do-i-license-my-research-data|how-do-i-prepare-my-data-for-sharing|how-should-i-organise-my-files-and-folders|how-to-comply-with-horizon-europe-mandate-for-publications|how-to-comply-with-horizon-europe-mandate-for-rdm|making-sense-of-the-fair-principles|making-your-repository-open|non-digital-data-guide|open-science-in-horizon-europe-proposal|openaire-explore-integration-with-the-orcid-search-and-link-wizard|openapc-guide|opencitations-guide|rdm-in-horizon-europe-proposals|register-ojs-journal|reporting-to-the-ec|research-community-gateway-guide|scholexplorer-guide|should-my-research-data-be-open|validator-registration-guide|what-changes-when-my-research-involves-sensitive-data|what-do-i-need-to-think-about-before-during-and-after-my-research|what-really-counts-as-research-data|what-should-i-think-about-before-i-start-collecting-data|where-should-i-share-my-research-data|where-should-my-research-data-be-stored-during-the-project|zenodo-guide))/?$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(OpenAIRE)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
    # OSF (29 November 2026): the Center for Open Science's Open Science Framework, for planning, sharing and
    # preregistering research. Probed that day: its help is Help Scout Docs at help.osf.io, the shape Chatter's was,
    # with articles at /article/<number>-<slug>, categories at /category/ and collections at /collection/. The site map
    # lists every article, so it is a seed and its <loc> entries are followed. Python reads it; Chatter needed Edge only
    # because its host refused Windows' and Python's TLS. The translated guides and the OSF Institutions pages for
    # administrators are inside this fence, since their numbers were not seen; the reader leaves them out by category.
    {
        "sProduct": "OSF",
        "sScriptName": "getOSFHelp.py",
        "sSystem": "Help Scout Docs at help.osf.io",
        "sFolder": "OSFHelp",
        "sZipName": "OSFHelp.zip",
        "iMaxPages": 800,
        "nDelay": 1.0,
        "sSeeds": ('"https://help.osf.io/",\n'
                   '              "https://help.osf.io/sitemap.xml"'),
        "sFencePattern": r"^https://help\.osf\.io(/((article|category|collection)/[0-9]+-[A-Za-z0-9_%-]+|sitemap\.xml))?/?$",
        "sSubjectPattern": "",
        "sReadyPattern": r"(OSF|<article)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "    for oMatch in re.finditer(r'<loc>\\s*([^<]+?)\\s*</loc>', sText, re.I): lFound.append(html.unescape(oMatch.group(1)).strip())",
    },
    # FIGSHARE (29 November 2026): Digital Science's repository for research data, figures and papers. Probed that
    # day: the researcher user guides are WordPress pages at info.figshare.com, 68 documents at /user-guide/<slug>/ in 14
    # categories at /user-guide-category/<slug>/, every document listed on each category page. Left out by the fence:
    # the four API and OAI-PMH documents and Figshare policies (developer and legal material), and their category
    # pages. help.figshare.com is not named: it mixes in the administrators' guides for institutional Figshare.
    {
        "sProduct": "Figshare",
        "sScriptName": "getFigshareHelp.py",
        "sSystem": "the user guides at info.figshare.com",
        "sFolder": "FigshareHelp",
        "sZipName": "FigshareHelp.zip",
        "iMaxPages": 150,
        "nDelay": 1.0,
        "sSeeds": ('"https://info.figshare.com/user-guides/",\n'
                   '              "https://info.figshare.com/user-guide-category/getting-started/"'),
        "sFencePattern": (r"^https://info\.figshare\.com/(user-guides|user-guide-category/(?!api|figshare-policies)[a-z0-9-]+"
                          r"|user-guide/(?!(how-to-use-figshares-oai-pmh-service|what-is-an-api-and-oai-pmh|how-to-get-a-personal-token"
                          r"|how-to-use-the-figshare-api|figshare-policies)/?$)[a-z0-9-]+)/?$"),
        "sSubjectPattern": "",
        "sReadyPattern": r"(figshare)",
        "sOkStatuses": "200, 202",
        "sExtraLinks": "",
    },
]


def writeScripts(sOutputFolder):
    """Writes one standalone harvester per estate and returns their paths."""
    lPaths = []
    for dEstate in lEstates:
        dFields = dict(dEstate)
        dFields.setdefault("sFetch", "plain")
        dFields.setdefault("sEdgePattern", "")
        dFields.setdefault("sKeepFields", "")
        dFields.setdefault("iBrowserWait", 30)
        dFields.setdefault("sRestMinutes", "2, 4, 8")
        # A STATUS LIST OF ONE IS STILL A LIST (17 November 2026, the second time): "(200)" is the number 200, not a
        # tuple, and Wyzant's second harvester stopped at its first page with "argument of type 'int' is not a container".
        # A trailing comma makes every list a tuple, one value or many.
        dFields["sOkStatuses"] = dFields.get("sOkStatuses", "200").strip().rstrip(",") + ","
        sText = sChassis.format(**dFields)
        sPath = os.path.join(sOutputFolder, dEstate["sScriptName"])
        fHandle = io.open(sPath, "w", encoding="utf-8-sig", newline="\r\n")
        fHandle.write(sText)
        fHandle.close()
        # EVERY SCRIPT HAS ITS .cmd (version 2): the Homer way to run a script by name. Plain ASCII with Windows line
        # endings and no byte order mark, which cmd.exe would read as part of the first command.
        sStem = os.path.splitext(dEstate["sScriptName"])[0]
        sCmd = ("@echo off\r\nrem %s.cmd -- runs %s, written by the HomerDev kit's makeHarvester. It gathers %s help into\r\n"
                "rem data\\harvests, writes the archive to upload into results and its log into logs.\r\n"
                "python \"%%~dp0%s\" %%*\r\nexit /b %%errorlevel%%\r\n") % (sStem, dEstate["sScriptName"], dEstate["sProduct"], dEstate["sScriptName"])
        io.open(os.path.join(sOutputFolder, sStem + ".cmd"), "wb").write(sCmd.encode("ascii", "replace"))
        lPaths.append(sPath)
    return lPaths


def selfTest(sPath):
    """Proves a written harvester can do the two things a doubled backslash once silently broke in every one of them
    (12 October 2026): find the links on a page, and write its manifest. The test runs on the GENERATED file, not on
    the chassis, since the fault lives in the gap between the two. Returns '' or a sentence saying what failed."""
    import importlib.util, tempfile
    try:
        oSpec = importlib.util.spec_from_file_location("harvesterUnderTest", sPath)
        oModule = importlib.util.module_from_spec(oSpec)
        oSpec.loader.exec_module(oModule)
    except Exception as oError:
        return "it does not load: " + str(oError)
    lFound = oModule.findLinks("https://example.com/help/", b'<a href="/help/a">a</a> <A HREF = \'b.htm\'>b</A> <frame src="c.htm">')
    for sWant in ("https://example.com/help/a", "https://example.com/help/b.htm", "https://example.com/help/c.htm"):
        if sWant not in lFound: return "findLinks missed " + sWant + "; it found " + repr(lFound)
    sText = io.open(sPath, encoding="utf-8-sig").read()
    for sLine in sText.splitlines():
        if "manifest.txt" in sLine and "newline=" in sLine:
            try:
                sManifest = os.path.join(tempfile.mkdtemp(), "manifest.txt")
                exec(compile(sLine.strip().replace("os.path.join(sFolder, \"manifest.txt\")", repr(sManifest)) + "\nfHandle.close()", sPath, "exec"), {"io": io, "os": os})
            except Exception as oError:
                return "its manifest cannot be written: " + str(oError)
    return ""


def main():
    """Writes one harvester per estate into the folder named on the command line, and tests each one written.

    With no folder named, a collection's scripts folder is the place when the current folder has one (version 2),
    and the current folder otherwise. Naming products after the folder writes only those."""
    sOutputFolder = sys.argv[1] if len(sys.argv) > 1 else ("scripts" if os.path.isdir("scripts") else ".")
    # The self-test imports each harvester it writes; no __pycache__ is left in the collection's scripts folder.
    sys.dont_write_bytecode = True
    lOnly = [s.lower() for s in sys.argv[2:]]
    if lOnly:
        lEstates[:] = [d for d in lEstates if d["sProduct"].lower() in lOnly or os.path.splitext(d["sScriptName"])[0].lower() in lOnly]
    lFailed = []
    for sPath in writeScripts(sOutputFolder):
        sFault = selfTest(sPath)
        if sFault: lFailed.append(os.path.basename(sPath) + ": " + sFault)
        print(("FAILED " if sFault else "wrote ") + sPath + ((": " + sFault) if sFault else ""))
    if lFailed:
        print(str(len(lFailed)) + " harvester" + ("" if len(lFailed) == 1 else "s") + " failed the self-test; do not send them.")
        return 1
    return 0


if __name__ == "__main__": sys.exit(main())
