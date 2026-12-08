r"""paths.py -- part of the shared Homer toolkit.

WHERE A HOMER APP PUTS ITS FILES, AND WHY THE NAMES ARE WHAT THEY ARE.

THIS MODULE AND CSharp\Paths.cs ARE THE SAME CLASS IN TWO LANGUAGES. Same
folder names, same fallback rule, same function names: start, appName,
installedFolder, userFolder, configs, data, logs, results, work, the
shipped counterparts, configFile, clearWork and workFile. The old names
temp, clearTemp and tempFile still work, as other names for the same three.

A screen reader user moves through a folder listing by first letter. Nine
folders whose names all begin with the same letter cost nine keystrokes each
time; nine whose initials differ cost one. So every folder in the Homer layout
starts with a different letter, and the letter is the fast way in:

    c  configs     settings that decide how the program starts
    d  data        databases and seed data
    h  help        the documents: the guide, the tutorials, the history
    e  exec        the program itself: .exe, .dll, .py, .vbs
    s  scripts     scripts, add-ons and plugins that change behaviour later
    l  logs        one file per session
    r  results     what the program produced
    t  templates   files a user copies and fills in
    w  work        scratch: what one run leaves, the next run deletes

ONE LETTER, ONE FOLDER (1.203.0, his ruling of 11 November 2026). The scratch
folder was called temp, which shared its t with templates; the rule had been
that the two never met in one tree. Now t means templates and nothing else, in
the installed tree and the per-user tree alike, and scratch is work: w was free.
Every new session of a Homer program or script may delete whatever a previous
session left in work, and clearWork does exactly that, once, at startup. A
temp folder an older version left in the per-user tree is deleted by clearWork
too, since it held only scratch.

THREE TREES, AND WHAT EACH HOLDS.

  The INSTALLED tree, %ProgramFiles%\<App>, read-only to the user:
      configs, data, exec, help, scripts, templates, and the documents at its
      root where a person looking for the ReadMe expects them.

  The PER-USER tree, %LOCALAPPDATA%\<App>, which the program owns and writes:
      configs, data, logs, results, scripts, work. No exec and no
      templates: those are shipped, not made.

  The DEVELOPMENT folder, <App> on any drive and at any depth, mirrors the installed tree (21 Sep 2026,
  superseding "stays flat"): sources, build files, ReadMe and License at the
  top, and configs, data, exec, help, logs, scripts and templates beneath, so
  a program run from the project's exec folder finds its files exactly as the
  installed copy does.

Usage:

    import paths
    paths.start("JobDo")
    sInix = paths.configFile("JobDo.inix")   # the user's, else the shipped one
    sOut = paths.results()                   # where output goes
    paths.clearWork()                        # at startup, once

Nothing here raises. A folder that cannot be made comes back as a path that does
not exist, and the caller's own error handling deals with it.
"""

import datetime
import glob
import os
import re
import shutil
import sys

_sAppName = ""


# --- starting ---------------------------------------------------------------

def start(sAppNameGiven):
    """Name the app, which is all this module needs. Call it beside log.start."""
    global _sAppName
    _sAppName = (sAppNameGiven or "").strip()
    return _sAppName != ""


def appName():
    """The app's name, from start, or from the running program."""
    global _sAppName
    if _sAppName: return _sAppName
    try:
        _sAppName = os.path.splitext(os.path.basename(sys.argv[0]))[0]
    except Exception:
        pass
    if not _sAppName: _sAppName = "Homer"
    return _sAppName


# --- the two trees ----------------------------------------------------------

def installedFolder():
    """Where the program was installed: its own folder, or exec's parent."""
    # A FROZEN PROGRAM ASKS sys.executable (1.43.0). sys.argv[0] is what was
    # typed: "urlCheck" run through the PATH from another folder resolved
    # against that folder, and the guide was looked for in the wrong place.
    try:
        sHere = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else sys.argv[0]))
    except Exception:
        sHere = os.getcwd()
    if os.path.basename(sHere).lower() == "exec":
        return os.path.dirname(sHere)
    return sHere


def userFolder():
    """%LOCALAPPDATA%\\<App>, which the program owns."""
    return os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), appName())


# --- the folders, by the letter a user types --------------------------------
#
# Each returns a path in the PER-USER tree and makes it when it is missing,
# because these are the ones a program writes to.

def moveFromRoaming():
    r"""A Homer app keeps nothing under %APPDATA% (1.43.49). Files an earlier
    version left in %APPDATA%\<App> -- the Roaming tree -- are moved to the same
    place under %LOCALAPPDATA%\<App>, unless a file is already there, in which
    case the Roaming copy is left and reported; the Roaming folder goes once it
    is empty. Returns one line per action, for the log. As Paths.moveFromRoaming
    in C#. Call it once, after log.start and before any setting is read."""
    lsLines = []
    try:
        sRoaming = os.path.join(os.environ.get("APPDATA", ""), appName())
        if not os.environ.get("APPDATA") or not os.path.isdir(sRoaming): return lsLines
        sLocal = userFolder()
        for sDir, lsDirs, lsFiles in os.walk(sRoaming):
            for sName in lsFiles:
                sFile = os.path.join(sDir, sName)
                sTarget = os.path.join(sLocal, os.path.relpath(sFile, sRoaming))
                try:
                    if os.path.exists(sTarget):
                        lsLines.append('roaming kept file=%s reason="a file of that name is already at %s"' % (sFile, sTarget))
                        continue
                    os.makedirs(os.path.dirname(sTarget), exist_ok=True)
                    shutil.move(sFile, sTarget)
                    lsLines.append("roaming moved file=%s to=%s" % (sFile, sTarget))
                except Exception as oError:
                    lsLines.append('roaming kept file=%s reason="%s"' % (sFile, oError))
        for sDir, lsDirs, lsFiles in sorted(os.walk(sRoaming, topdown=False), key=lambda t: -len(t[0])):
            try:
                if not os.listdir(sDir): os.rmdir(sDir)
            except Exception:
                pass
        if not os.path.isdir(sRoaming): lsLines.append("roaming removed folder=%s" % sRoaming)
    except Exception as oError:
        lsLines.append("roaming ERROR %s" % oError)
    return lsLines


def configs(): return _madeUnder(userFolder(), "configs")
def data(): return _madeUnder(userFolder(), "data")
def scripts(): return _madeUnder(userFolder(), "scripts")
def logs(): return _madeUnder(userFolder(), "logs")
def results(): return _madeUnder(userFolder(), "results")
def work(): return _madeUnder(userFolder(), "work")
def temp(): return work()   # the old name of work (1.203.0)


# The shipped folders, read-only, never created here: a program that has to
# create its own templates folder has no templates.

def shippedConfigs(): return os.path.join(installedFolder(), "configs")
def shippedData(): return os.path.join(installedFolder(), "data")
def shippedExec(): return os.path.join(installedFolder(), "exec")
def shippedHelp(): return os.path.join(installedFolder(), "help")
def shippedScripts(): return os.path.join(installedFolder(), "scripts")
def shippedTemplates(): return os.path.join(installedFolder(), "templates")


def _madeUnder(sParent, sChild):
    sPath = os.path.join(sParent, sChild)
    try:
        os.makedirs(sPath, exist_ok=True)
    except Exception:
        pass
    return sPath


# --- the pattern every app needs --------------------------------------------

def configFile(sFileName):
    """The user's copy of a settings file, falling back to the shipped one.

    This is the whole of "read the shipped default, write the user's change",
    written here once rather than in every app. The answer is a path in the
    per-user tree whenever one exists there, so a caller may write to it.
    """
    sUser = os.path.join(configs(), sFileName)
    if os.path.isfile(sUser): return sUser
    sShipped = os.path.join(shippedConfigs(), sFileName)
    if os.path.isfile(sShipped):
        try:
            shutil.copyfile(sShipped, sUser)
            return sUser
        except Exception:
            return sShipped
    return sUser


def clearWork():
    """Empty the work folder, at startup, once, and delete an older temp folder.

    Anything still in work is what a previous run could not clean up after
    itself, which is exactly what the folder is for: a crash leaves its
    half-written files somewhere known rather than somewhere shared. A temp
    folder beside it is where versions before 1.203.0 kept the same scratch.
    """
    iRemoved = 0
    try:
        sWork = work()
        lsPaths = [os.path.join(sWork, sName) for sName in os.listdir(sWork)]
        sOld = os.path.join(userFolder(), "temp")
        if os.path.isdir(sOld): lsPaths.append(sOld)
        for sPath in lsPaths:
            try:
                if os.path.isdir(sPath): shutil.rmtree(sPath)
                else: os.remove(sPath)
                iRemoved += 1
            except OSError:
                pass
    except Exception:
        pass
    return iRemoved


def clearTemp(): return clearWork()   # the old name of clearWork (1.203.0)


def workFile(sExtension=".tmp"):
    """A name inside work that nothing else is using."""
    if not sExtension.startswith("."): sExtension = "." + sExtension
    return os.path.join(work(), "%s-%s%s" % (appName(),
        datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")[:-3], sExtension))


def tempFile(sExtension=".tmp"): return workFile(sExtension)   # the old name of workFile (1.203.0)



# ======================================================================================================================
# SOURCES -- ONE WAY TO READ A LAUNCH APP'S SOURCE PATHS (kit 1.422.0, 8 December 2026). The same rules as the Sources
# class in CSharp\Paths.cs, where they are explained in full: sources separated by new lines or semicolons, typed verbatim
# with no quotes needed (quotes still accepted); an older box separated by spaces still read when every word is a source;
# each source judged by the file system first -- folder, file, pattern, @list, url or missing -- then by its shape; a
# domain such as acb.org read as https://acb.org; a domain that moved (wbu.org to wbu.ngo) mended with a note.
# ======================================================================================================================

sourceFolder, sourceFile, sourcePattern, sourceList, sourceUrl, sourceMissing = "folder", "file", "pattern", "list", "url", "missing"
dMovedDomains = {"wbu.org": "wbu.ngo", "www.wbu.org": "wbu.ngo"}
_lsFileExtensions = ["bat", "cmd", "csv", "doc", "docm", "docx", "epub", "exe", "htm", "html", "ini", "inix", "jpeg", "jpg", "js",
                     "json", "log", "m4a", "md", "mov", "mp3", "mp4", "odt", "pdf", "png", "ppt", "pptx", "py", "rtf", "srt", "tsv",
                     "txt", "wav", "xhtml", "xls", "xlsx", "xml", "zip"]
_reDomain = re.compile(r"^(?P<host>([a-z0-9]([a-z0-9\-]{0,61}[a-z0-9])?\.)+(?P<tld>[a-z]{2,63}))(?P<rest>(:\d+)?([/?#]\S*)?)$", re.I)
_reScheme = re.compile(r"^(https?|ftp|file)://", re.I)


def _unquote(s):
    s = (s or "").strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"': s = s[1:-1].strip()
    return s


def _localPath(s):
    s = os.path.expandvars(_unquote(s))
    if s.lower().startswith("file://"):
        import urllib.parse, urllib.request
        s = urllib.request.url2pathname(urllib.parse.urlparse(s).path)
    return s


def _domainUrl(s):
    oMatch = _reDomain.match(s)
    if not oMatch: return ""
    sHost, sRest = oMatch.group("host"), oMatch.group("rest") or ""
    if not sRest and oMatch.group("tld").lower() in _lsFileExtensions: return ""
    sHost = dMovedDomains.get(sHost.lower(), sHost)
    return "https://" + sHost.lower() + sRest


def sourceKind(sSource):
    """folder, file, pattern, list, url or missing."""
    s = _unquote(sSource)
    if not s: return sourceMissing
    if s.startswith("@") and len(s) > 1 and os.path.isfile(_localPath(s[1:])): return sourceList
    if _reScheme.match(s): return sourceUrl
    sLocal = _localPath(s)
    try:
        if os.path.isdir(sLocal): return sourceFolder
        if os.path.isfile(sLocal): return sourceFile
        sLast = os.path.basename(sLocal)
        if "*" in sLast or "?" in sLast:
            if os.path.isdir(os.path.dirname(sLocal) or os.getcwd()): return sourcePattern
    except (OSError, ValueError):
        pass
    return sourceUrl if _domainUrl(s) else sourceMissing


def _quotedWords(s):
    return [m.group(1).strip() if m.group(1) is not None else m.group(2) for m in re.finditer(r'"([^"]*)"|(\S+)', s) if (m.group(1) or m.group(2) or "").strip()]


def splitSources(sText):
    """The sources a box or command line holds, trimmed and unquoted, in order."""
    lOut = []
    if not sText or not sText.strip(): return lOut
    for sLineRaw in sText.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        sLine = _unquote(sLineRaw)
        if not sLine: continue
        if sourceKind(sLine) != sourceMissing: lOut.append(sLine); continue
        for sPieceRaw in sLine.split(";"):
            sPiece = _unquote(sPieceRaw)
            if not sPiece: continue
            if '"' in sPiece: lOut += _quotedWords(sPiece); continue
            if sourceKind(sPiece) != sourceMissing or not re.search(r"\s", sPiece): lOut.append(sPiece); continue
            lsWords = [w for w in re.split(r"\s+", sPiece) if w]
            if all(sourceKind(w) != sourceMissing for w in lsWords): lOut += lsWords
            else: lOut.append(sPiece)
    return lOut


def sourceItems(sText, iDepth=0):
    """splitSources, with each @list replaced by the sources it holds (three deep at most): what an app reads its box with."""
    lsOut = []
    for s in splitSources(sText) if isinstance(sText, str) else sText:
        if iDepth < 3 and sourceKind(s) == sourceList: lsOut += sourceItems(listItems(s), iDepth + 1)
        else: lsOut.append(s)
    return lsOut


def joinSources(lsSources):
    """Sources written back into a box: semicolons between, verbatim, no quotes."""
    return "; ".join(s.strip() for s in lsSources if s and s.strip())


def normalizeUrl(sSource):
    """A url as it should be fetched -- an abbreviation given its scheme, a moved domain mended -- or ""."""
    s = _unquote(sSource)
    if not s: return ""
    oMatch = re.match(r"^(?P<scheme>(https?|ftp|file)://)(?P<host>[^/:?#]+)(?P<rest>.*)$", s, re.I)
    if oMatch:
        sHost = oMatch.group("host")
        return oMatch.group("scheme") + dMovedDomains.get(sHost.lower(), sHost) + oMatch.group("rest")
    return _domainUrl(s)


def movedNote(sSource):
    """A sentence saying a domain was mended, or ""."""
    s = _unquote(sSource).lower()
    for sOld, sNew in dMovedDomains.items():
        if re.search(r"(^|//)" + re.escape(sOld) + r"($|[/:?#])", s): return "%s has moved, so %s is used in its place." % (sOld, sNew)
    return ""


def _answers(sUrl, iTimeout):
    import urllib.error, urllib.request
    try:
        oRequest = urllib.request.Request(sUrl, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Homer"})
        with urllib.request.urlopen(oRequest, timeout=iTimeout) as oResponse: return oResponse.status < 400
    except urllib.error.HTTPError as oError:
        return oError.code != 404 and oError.code < 500
    except Exception:
        return False


def reachableUrl(sSource, iTimeout=8):
    """The first of the url, its https://www. form and its http:// form that answers; only an abbreviation is varied."""
    sUrl = normalizeUrl(sSource)
    if not sUrl: return ""
    if re.match(r"^[a-z]+://", _unquote(sSource), re.I) or _answers(sUrl, iTimeout): return sUrl
    sHostRest = sUrl[len("https://"):]
    lsTry = ([] if sHostRest.lower().startswith("www.") else ["https://www." + sHostRest]) + ["http://" + sHostRest]
    for sTry in lsTry:
        if _answers(sTry, iTimeout): return sTry
    return sUrl


def expandFiles(sSource, bRecurse=False):
    """The local files a source stands for: a folder's files, a pattern's matches, a file itself; sorted."""
    sKind, sLocal = sourceKind(sSource), _localPath(sSource)
    lsOut = []
    try:
        if sKind == sourceFolder:
            if bRecurse: lsOut = [os.path.join(r, f) for r, _, fs in os.walk(sLocal) for f in fs]
            else: lsOut = [os.path.join(sLocal, f) for f in os.listdir(sLocal) if os.path.isfile(os.path.join(sLocal, f))]
        elif sKind == sourceFile: lsOut = [os.path.abspath(sLocal)]
        elif sKind == sourcePattern: lsOut = [f for f in glob.glob(sLocal, recursive=bRecurse) if os.path.isfile(f)]
    except OSError:
        pass
    return sorted(lsOut, key=str.lower)


def listItems(sSource):
    """The sources a list file (@file) holds, one a line; blank lines and # or ; lines skipped."""
    s = _unquote(sSource)
    if s.startswith("@"): s = s[1:]
    lsOut = []
    try:
        with open(_localPath(s), encoding="utf-8-sig", errors="replace") as fIn:
            for sLine in fIn:
                sLine = sLine.strip()
                if sLine and not sLine.startswith(("#", ";")): lsOut += splitSources(sLine)
    except OSError:
        pass
    return lsOut
