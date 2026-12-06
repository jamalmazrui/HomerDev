r"""repoStats.py -- how each of your GitHub repositories is being used: downloads, clones, views, stars and issues.

WHY (28 November 2026, Jamal: "give me any status you can about downloads or clones or pulls or pushes or whatever for
each github project"). Some of this is public -- stars, forks, open issues, the last push -- but the counts that say
whether a program is being used are not: how many times each release's setup program was downloaded, and the clones,
views and visitors of the last fourteen days, which GitHub shows only to a repository's owner. This script asks GitHub
for all of it, signed in as you through the GitHub CLI, and writes one report to read with a screen reader.

    scripts\repoStats                 every repository you own
    scripts\repoStats DbDo EdSharp    only these
    scripts\repoStats --days          also each day's clones and views

WHAT IT NEEDS. The GitHub CLI (gh), signed in. When gh is missing, the kit's installGitHubCli installs it; when it is
not signed in, the report says to run gh auth login once. GitHub keeps clone and view counts for fourteen days only, so
running this every week or two, and keeping the reports, is how a longer history is kept.

THE REPORT is results\RepoStats-<date>-<time>.md under the kit's folder, a heading a repository, most downloaded first,
with a summary at the top. The log, logs\HomerDev-repoStats-<stamp>.log, has every gh command and its exit code.
"""

import datetime
import json
import os
import platform
import shutil
import subprocess
import sys

sHere = os.path.dirname(os.path.abspath(__file__))
sKit = os.path.dirname(sHere)
iTimeout = 120
oLog = None


def log(sText):
    if oLog: oLog.write(datetime.datetime.now().strftime("%H:%M:%S") + " " + sText + "\n"); oLog.flush()
    return True


def say(sText):
    print(sText, flush=True)
    return log("SAY " + sText)


def plural(iCount, sOne, sMany=""):
    return "{:,} {}".format(iCount, sOne if iCount == 1 else (sMany or sOne + "s"))


def ghPath():
    sFound = shutil.which("gh")
    if sFound: return sFound
    for sPath in (r"%ProgramFiles%\GitHub CLI\gh.exe", r"%LOCALAPPDATA%\Programs\GitHub CLI\gh.exe"):
        sPath = os.path.expandvars(sPath)
        if os.path.isfile(sPath): return sPath
    return ""


def gh(lsArgs):
    """(exit code, parsed JSON or text) of one gh command, logged."""
    lsCommand = [sGh] + lsArgs
    try:
        oRun = subprocess.run(lsCommand, capture_output=True, text=True, encoding="utf-8", timeout=iTimeout)
    except Exception as oError:
        log("RUN %s: could not run (%s)" % (" ".join(lsArgs), oError))
        return 1, None
    log("RUN %s: exit %d%s" % (" ".join(lsArgs), oRun.returncode, (" -- " + oRun.stderr.strip()[-300:]) if oRun.returncode else ""))
    if oRun.returncode != 0: return oRun.returncode, oRun.stderr
    try: return 0, json.loads(oRun.stdout)
    except ValueError: return 0, oRun.stdout


def pages(sPath):
    """Every page of a list the API gives a page at a time."""
    # The query goes as gh's -f fields on a GET, never as "?a=1&b=2": when gh is a .cmd file, Windows' command
    # processor splits a command line at "&" (5 December 2026: homerIssues failed that way for every repository).
    sBare, _, sQuery = sPath.partition("?")
    lsFields = []
    for sField in [s for s in sQuery.split("&") if s]: lsFields += ["-f", sField]
    iCode, vResult = gh(["api", "--paginate", "-X", "GET", sBare] + lsFields)
    if iCode or not isinstance(vResult, (list, str)): return iCode, vResult if not iCode else []
    if isinstance(vResult, str):
        # --paginate joins pages as "][": one list.
        try: vResult = json.loads(vResult.replace("]\n[", ",").replace("][", ","))
        except ValueError: return 1, []
    return 0, vResult


def main(lsArgs):
    global oLog, sGh
    bDays = "--days" in [s.lower() for s in lsArgs]
    lsNamed = [s for s in lsArgs if not s.startswith("-")]
    os.makedirs(os.path.join(sKit, "logs"), exist_ok=True)
    os.makedirs(os.path.join(sKit, "results"), exist_ok=True)
    sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    sLogPath = os.path.join(sKit, "logs", "HomerDev-repoStats-%s.log" % sStamp)
    oLog = open(sLogPath, "w", encoding="utf-8-sig", newline="\r\n")
    log("repoStats.py started; Python %s at %s on %s; cwd %s; command line %s" % (platform.python_version(), sys.executable,
        platform.platform(), os.getcwd(), " ".join(sys.argv)))
    log("settings: days=%s; repositories named: %s" % (bDays, ", ".join(lsNamed) or "all you own"))

    sGh = ghPath()
    if not sGh and os.name == "nt":
        say("The GitHub CLI is not installed, so the kit's installGitHubCli is installing it.")
        oRun = subprocess.run(["cmd", "/c", os.path.join(sHere, "installGitHubCli.cmd")], env=dict(os.environ, noPause="1"))
        log("RUN installGitHubCli: exit %d" % oRun.returncode)
        sGh = ghPath()
    if not sGh:
        say("The GitHub CLI (gh) is not on this computer, so nothing could be asked of GitHub. The log: " + sLogPath)
        return 1
    log("gh %s" % sGh)
    iCode, vUser = gh(["api", "user"])
    if iCode or not isinstance(vUser, dict):
        say("The GitHub CLI is not signed in. Run gh auth login once, then run repoStats again.")
        return 1
    sOwner = vUser["login"]
    say("Signed in to GitHub as %s. Reading your repositories ..." % sOwner)

    iCode, lRepos = pages("user/repos?per_page=100&affiliation=owner")
    if iCode: say("GitHub did not list your repositories; the log says why: " + sLogPath); return 1
    if lsNamed: lRepos = [d for d in lRepos if d["name"].lower() in [s.lower() for s in lsNamed]]
    lRows = []
    for iAt, dRepo in enumerate(lRepos, 1):
        sName = dRepo["name"]
        sFull = dRepo["full_name"]
        if iAt % 10 == 0: say("  %d of %d repositories ..." % (iAt, len(lRepos)))
        dRow = {"name": sName, "url": dRepo["html_url"], "private": dRepo["private"], "fork": dRepo["fork"], "archived": dRepo["archived"],
                "stars": dRepo["stargazers_count"], "forks": dRepo["forks_count"], "issues": dRepo["open_issues_count"],
                "pushed": (dRepo.get("pushed_at") or "")[:10], "downloads": 0, "releases": [], "clones": None, "cloners": None,
                "views": None, "visitors": None, "referrers": [], "daily": []}
        iCode, lReleases = pages("repos/%s/releases?per_page=100" % sFull)
        for dRelease in (lReleases if not iCode else []):
            iRelease = sum(d.get("download_count", 0) for d in dRelease.get("assets", []))
            dRow["downloads"] += iRelease
            dRow["releases"].append((dRelease.get("tag_name") or "", (dRelease.get("published_at") or "")[:10], iRelease,
                                     ", ".join("%s %d" % (d["name"], d["download_count"]) for d in dRelease.get("assets", []))))
        # Traffic is the owner's alone, kept fourteen days.
        iCode, dClones = gh(["api", "repos/%s/traffic/clones" % sFull])
        if not iCode and isinstance(dClones, dict):
            dRow["clones"], dRow["cloners"] = dClones.get("count", 0), dClones.get("uniques", 0)
        iCode, dViews = gh(["api", "repos/%s/traffic/views" % sFull])
        if not iCode and isinstance(dViews, dict):
            dRow["views"], dRow["visitors"] = dViews.get("count", 0), dViews.get("uniques", 0)
            if bDays:
                dDays = {d["timestamp"][:10]: [0, d["count"]] for d in dViews.get("views", [])}
                for d in (dClones.get("clones", []) if isinstance(dClones, dict) else []): dDays.setdefault(d["timestamp"][:10], [0, 0])[0] = d["count"]
                dRow["daily"] = sorted(dDays.items())
        iCode, lReferrers = gh(["api", "repos/%s/traffic/popular/referrers" % sFull])
        if not iCode and isinstance(lReferrers, list):
            dRow["referrers"] = ["%s (%s)" % (d["referrer"], plural(d["count"], "view")) for d in lReferrers[:5]]
        log("REPO %s: %s downloads, clones %s, views %s" % (sName, dRow["downloads"], dRow["clones"], dRow["views"]))
        lRows.append(dRow)

    lRows.sort(key=lambda d: (-d["downloads"], -(d["clones"] or 0), d["name"].lower()))
    sReport = os.path.join(sKit, "results", "RepoStats-%s.md" % sStamp)
    lsOut = ["---", 'title: "GitHub repositories of %s"' % sOwner, "lang: en", "---", "",
             "# GitHub repositories of %s" % sOwner, "",
             "Made by HomerDev's repoStats on %s. Clones and views cover the last fourteen days, which is all GitHub keeps; "
             "downloads count every download of each release's files since it was published." % datetime.date.today().strftime("%d %B %Y"), "",
             "## Summary", "",
             "- %s, %d of them archived." % (plural(len(lRows), "repository", "repositories"), sum(1 for d in lRows if d["archived"])),
             "- %s of release files." % plural(sum(d["downloads"] for d in lRows), "download"),
             "- %s by %s in the last fourteen days." % (plural(sum(d["clones"] or 0 for d in lRows), "clone"), plural(sum(d["cloners"] or 0 for d in lRows), "cloner")),
             "- %s by %s in the last fourteen days." % (plural(sum(d["views"] or 0 for d in lRows), "view"), plural(sum(d["visitors"] or 0 for d in lRows), "visitor")),
             "- %s and %s in all." % (plural(sum(d["stars"] for d in lRows), "star"), plural(sum(d["issues"] for d in lRows), "open issue or pull request", "open issues and pull requests")), ""]
    for d in lRows:
        lsOut += ["## %s" % d["name"], "",
                  "- [Repository](%s)%s, last pushed %s." % (d["url"], ", archived" if d["archived"] else (", a fork" if d["fork"] else ""), d["pushed"] or "never"),
                  "- Downloads: %s%s." % (plural(d["downloads"], "download"), (" over " + plural(len(d["releases"]), "release")) if d["releases"] else ", no releases"),
                  "- Clones: %s." % ("not available" if d["clones"] is None else "%s by %s" % (plural(d["clones"], "clone"), plural(d["cloners"], "cloner"))),
                  "- Views: %s." % ("not available" if d["views"] is None else "%s by %s" % (plural(d["views"], "view"), plural(d["visitors"], "visitor"))),
                  "- Stars %d, forks %d, open issues and pull requests %d." % (d["stars"], d["forks"], d["issues"])]
        if d["referrers"]: lsOut.append("- Came from: %s." % "; ".join(d["referrers"]))
        for sTag, sDate, iCount, sAssets in d["releases"][:5]:
            lsOut.append("- Release %s, %s: %s%s." % (sTag, sDate or "undated", plural(iCount, "download"), (" (" + sAssets + ")") if sAssets else ""))
        for sDay, (iClones, iViews) in d["daily"]:
            lsOut.append("- %s: %s, %s." % (sDay, plural(iClones, "clone"), plural(iViews, "view")))
        lsOut.append("")
    open(sReport, "w", encoding="utf-8-sig", newline="\r\n").write("\n".join(lsOut))
    say("The report: " + sReport)
    say("The log: " + sLogPath)
    return 0


if __name__ == "__main__":
    sGh = ""
    sys.exit(main(sys.argv[1:]))
