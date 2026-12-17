#!/usr/bin/env python3
"""appStats.py - rewrite the "By the Numbers" section of BlindApps.md from its entries.

Every count in that section (apps, developers, average and median, platforms, categories, AI, languages, other
technology, where the apps are available, and the most prolific developers) is computed from the app entries
themselves, so adding or removing an app never means editing numbers by hand. The introduction's sentence
"This directory lists N apps and tools made by M developers" and the subtitle are refreshed too.

Run:
  appStats.cmd C:\\MyPages\\pages\\BlindApps\\BlindApps.md            rewrite the section in place
  appStats.cmd C:\\MyPages\\pages\\BlindApps\\BlindApps.md --check    only report whether it is current

The page keeps its encoding (UTF-8 with a BOM, CRLF). A detailed log goes to the kit's logs folder.
Written 7 December 2026, after a newsletter review added two apps and a dozen counts had to be found and bumped by hand.
"""
import argparse, collections, datetime, os, re, statistics, sys

sDesktop = "Linux macOS Windows"
sInside = "Ableton Move|Claude Code|Codex CLI|Gemini CLI|GitHub Copilot|JAWS|NVDA|REAPER"
sLanguages = "AngelScript|AutoHotkey|Bash|C|C#|C++|CSS|Dart|Emacs Lisp|Go|HTML|Java|JavaScript|JAWS scripts|Kotlin|Lua|Objective-C|Perl|PHP|PowerShell|Python|Ruby|Rust|Swift|Tcl|TypeScript|VBScript|Zig"
sAiPattern = r"\bAI\b|Claude(?! Code)|ChatGPT|OpenAI|Gemini|Copilot|ElevenLabs|vision model|Whisper|Ollama|\bLLM"
oLog = None


def logLine(sMsg, bConsole=False):
    if bConsole: print(sMsg)
    if oLog: oLog.write(datetime.datetime.now().strftime("%H:%M:%S ") + sMsg + "\r\n"); oLog.flush()
    return True


def openLog(sTask="appStats"):
    global oLog
    sHere = os.path.dirname(os.path.abspath(__file__))
    sKit = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(sHere))))
    sLogs = os.path.join(sKit, "logs") if os.path.isdir(os.path.join(sKit, "scripts")) else sHere
    os.makedirs(sLogs, exist_ok=True)
    sPath = os.path.join(sLogs, "HomerDev-" + sTask + "-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".log")
    oLog = open(sPath, "w", encoding="utf-8-sig", newline="")
    logLine("script %s; Python %s on %s; cwd %s; command line %s" % (os.path.abspath(__file__), sys.version.split()[0], sys.platform, os.getcwd(), " ".join(sys.argv)))
    return sPath


def readPage(sPath):
    sRaw = open(sPath, "rb").read().decode("utf-8-sig")
    return sRaw.replace("\r\n", "\n"), "\r\n" in sRaw


def writePage(sPath, sText, bCrlf=True):
    # Always the Homer encoding, UTF-8 with a BOM and CRLF, even when the page came in with LF (a GitHub copy).
    sText = sText.replace("\r\n", "\n").replace("\n", "\r\n")
    open(sPath, "w", encoding="utf-8-sig", newline="").write(sText)
    return True


def loadApps(sText):
    """Return one dictionary per app entry, read from the letter sections."""
    iStart, iEnd = sText.index("## 0-9 {#letter-0-9}"), sText.index("## Apps by Platform")
    lApps = []
    for sChunk in re.split(r"(?m)^(?=### \[)", sText[iStart:iEnd])[1:]:
        lLines = sChunk.split("\n")
        oMatch = re.match(r"### \[(.+)\]\[([^\]]+)\] \{#([^}]+)\}", lLines[0])
        dApp = {"title": oMatch.group(1), "ref": oMatch.group(2), "anchor": oMatch.group(3)}
        for sLine in lLines[1:]:
            if sLine.startswith("- ") and ": " in sLine:
                sKey, sValue = sLine[2:].split(": ", 1); dApp[sKey] = sValue
        dApp["platforms"] = [s.strip() for s in dApp["Platform"].split(",")]
        dApp["devs"] = re.findall(r"\[([^\]]+)\]\[(dev-[^\]]+)\]", dApp.get("Developer") or dApp.get("Developers"))
        dApp["tech"] = [s.strip() for s in dApp["Tech"].split(",")] if dApp.get("Tech") else []
        dApp["category"] = re.match(r"\[([^\]]+)\]", dApp["Category"]).group(1)
        dApp["source"] = dApp.get("Available from", "").split(",")[0].strip()
        lApps.append(dApp)
    return lApps


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def surname(sName):
    # A trailing parenthetical such as "(d. 2024)" is not part of the name (17 December 2026: Robin Christopherson was
    # placed after "Brandon Cole (d. 2024)", whose surname had been read as "2024)").
    sName = re.sub(r"\s*\([^)]*\)\s*$", "", sName)
    return re.sub(r'"[^"]*"\s*', "", sName).split()[-1].lower()


def countLines(oCounter, fKey, fLine):
    return [fLine(s, i) for s, i in sorted(oCounter.items(), key=fKey)]


def mostFirst(oCounter):
    # Most first; ties alphabetical, case-insensitively, with names that begin with a dot (.NET) after the rest.
    return sorted(oCounter.items(), key=lambda t: (-t[1], t[0].startswith("."), t[0].lower()))


def plural(i, sOne, sMany=None):
    return "%d %s" % (i, sOne if i == 1 else (sMany or sOne + "s"))


def renderStats(lApps):
    dDevs = collections.Counter(d for a in lApps for d in a["devs"])
    lCounts = list(dDevs.values())
    iApps, iDevs = len(lApps), len(dDevs)
    setDesktop, setInside = set(sDesktop.split()), set(sInside.split("|"))
    setLanguages = set(sLanguages.split("|"))
    lOut = []
    w = lOut.append
    w("## By the Numbers {#by-the-numbers}\n")
    w("The directory holds %d apps from %d developers, an average of %.1f apps per developer (median %s). Of these, %d developers have one app each; the most prolific are listed below.\n"
      % (iApps, iDevs, iApps / iDevs, ("%g" % statistics.median(lCounts)), sum(1 for i in lCounts if i == 1)))
    w("### Reach across platforms {#stats-reach}\n")
    w("A platform is the kind of place an app runs: an operating system, the web, a device, or another program the app lives inside, such as a screen reader, the REAPER audio workstation, a music device's own software, or an AI coding tool.\n")
    iPhone = sum(1 for a in lApps if {"Android", "iOS"} & set(a["platforms"]))
    iBoth = sum(1 for a in lApps if {"Android", "iOS"} <= set(a["platforms"]))
    dWidest = max(lApps, key=lambda a: (len(a["platforms"]), -lApps.index(a)))
    w("- Windows only: %d apps." % sum(1 for a in lApps if a["platforms"] == ["Windows"]))
    w("- More than one platform: %d apps." % sum(1 for a in lApps if len(a["platforms"]) > 1))
    w("- Living inside another program (a screen reader, REAPER, a music device's software, or an AI coding tool): %d apps." % sum(1 for a in lApps if setInside & set(a["platforms"])))
    w("- Linux, macOS, and Windows together: %d apps." % sum(1 for a in lApps if setDesktop <= set(a["platforms"])))
    w("- Desktop (Linux, macOS, or Windows): %d apps." % sum(1 for a in lApps if setDesktop & set(a["platforms"])))
    w("- Phone or tablet (Android or iOS): %d apps, of which %d run on both." % (iPhone, iBoth))
    w("- Screen reader extensions (JAWS scripts and NVDA add-ons): %d apps." % sum(1 for a in lApps if {"JAWS", "NVDA"} & set(a["platforms"])))
    w("- Widest reach: [%s](#%s), on %d platforms (%s)." % (dWidest["title"], dWidest["anchor"], len(dWidest["platforms"]), ", ".join(dWidest["platforms"])))
    w("- Co-created by two developers in this directory: %d apps.\n" % sum(1 for a in lApps if len(a["devs"]) > 1))
    w("### Apps per platform {#stats-platform}\n")
    w("Most first; an app on several platforms counts once for each.\n")
    for sName, i in mostFirst(collections.Counter(p for a in lApps for p in a["platforms"])): w("- [%s](#platform-%s): %d" % (sName, slug(sName), i))
    w("")
    w("### Apps per category {#stats-category}\n")
    w("Most first; each app has one category.\n")
    for sName, i in mostFirst(collections.Counter(a["category"] for a in lApps)): w("- [%s](#category-%s): %d" % (sName, slug(sName), i))
    w("")
    w("### AI {#stats-ai}\n")
    w("From the Tech field, where \"(to build)\" marks an AI used to make the app rather than one the app uses.\n")
    w("- Using AI while it runs: %d apps." % sum(1 for a in lApps if any(re.search(sAiPattern, t) and "(to build)" not in t for t in a["tech"])))
    w("- Built with the help of an AI: %d apps.\n" % sum(1 for a in lApps if any("(to build)" in t for t in a["tech"])))
    w("### Programming languages {#stats-languages}\n")
    w("Counted from the Tech field, which is filled in for %d of the %d apps; an app written in two languages counts once for each. Most first.\n" % (sum(1 for a in lApps if a["tech"]), iApps))
    for sName, i in mostFirst(collections.Counter(t for a in lApps for t in a["tech"] if t in setLanguages)): w("- %s: %d" % (sName, i))
    w("")
    w("### Other technology used more than once {#stats-tech}\n")
    w("Engines, frameworks, and services from the Tech field that appear in two or more apps. Most first.\n")
    for sName, i in mostFirst(collections.Counter(t for a in lApps for t in a["tech"] if t not in setLanguages)):
        if i >= 2: w("- %s: %d" % (sName, i))
    w("")
    w("### Where the apps are available {#stats-source}\n")
    w("Counted by each app's main link. GitHub links usually mean the source code is public.\n")
    dSource = collections.Counter("Developer website" if s.endswith("'s website") else s for s in (a["source"] for a in lApps))
    for sName, i in mostFirst(dSource): w("- %s: %d" % (sName, i))
    w("")
    w("### Most apps by one developer {#stats-developers}\n")
    w("Developers with three or more apps here, most first.\n")
    for (sName, sRef), i in sorted(dDevs.items(), key=lambda t: (-t[1], surname(t[0][0]), t[0][0].lower())):
        if i >= 3: w("- [%s](#by-%s): %d" % (sName, sRef, i))
    w("")
    return "\n".join(lOut) + "\n", iApps, iDevs


def refresh(sText):
    lApps = loadApps(sText)
    sStats, iApps, iDevs = renderStats(lApps)
    iStart, iEnd = sText.index("## By the Numbers {#by-the-numbers}"), sText.index("## 0-9 {#letter-0-9}")
    sNew = sText[:iStart] + sStats + sText[iEnd:]
    sNew = re.sub(r'(subtitle: "A Directory of )\d+( Apps)', r"\g<1>%d\2" % iApps, sNew, count=1)
    sNew = re.sub(r"This directory lists \d+ apps and tools made by \d+ developers", "This directory lists %d apps and tools made by %d developers" % (iApps, iDevs), sNew, count=1)
    return sNew, iApps, iDevs


def main():
    oParser = argparse.ArgumentParser(description="Rewrite BlindApps.md's By the Numbers section from its entries.")
    oParser.add_argument("page", help="path to BlindApps.md")
    oParser.add_argument("--check", action="store_true", help="only report whether the section is current")
    oArgs = oParser.parse_args()
    sLog = openLog()
    sText, bCrlf = readPage(oArgs.page)
    sNew, iApps, iDevs = refresh(sText)
    if sNew == sText:
        logLine("Current: %d apps from %d developers; nothing to change." % (iApps, iDevs), True)
    elif oArgs.check:
        import difflib
        for sLine in difflib.unified_diff(sText.split("\n"), sNew.split("\n"), lineterm="", n=0): logLine(sLine)
        logLine("Out of date: the section does not match the %d entries. The log shows the differences." % iApps, True)
        return 1
    else:
        writePage(oArgs.page, sNew, bCrlf)
        logLine("Rewrote the numbers: %d apps from %d developers." % (iApps, iDevs), True)
    logLine("Log: " + sLog, True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
