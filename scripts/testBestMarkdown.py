r"""testBestMarkdown.py -- proves the kit's bestMarkdown refuses garbled text without Pandoc: a copy broken into lone
letters is refused, while English, a short note, and a page in another alphabet are kept. The kit's build runs it
when bestMarkdown or this test changes.

Writes logs\HomerDev-testBestMarkdown-<stamp>.log. Exit code 0 when every check passes, 1 otherwise.
"""

import datetime, os, platform, sys

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(sScriptDir), "exec", "Python"))
import bestMarkdown

sLogPath = os.path.join(os.path.dirname(sScriptDir), "logs", "HomerDev-testBestMarkdown-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".log")
lsLines = []


def check(sName, bExpected, sText):
    sWhy = bestMarkdown.unreadable(sText, bestMarkdown.measure(sText, "htm"))
    bOk = bool(sWhy) == bExpected
    lsLines.append(("PASS " if bOk else "FAIL ") + sName + ("" if bOk else " -- expected %s; got %r" % ("refused" if bExpected else "kept", sWhy)))
    return bOk


sEnglish = "Accessible graphic design makes charts and pictures clear to everyone who reads them. " * 30
sLoneLetters = "T h e g r a p h i c d e s i g n h a n d b o o k " * 40
sShort = "A b c d e f."
sRussian = "Доступный графический дизайн делает схемы понятными каждому читателю. " * 40
sMixed = sEnglish + sLoneLetters[:200]

iFailed = 0
for bOk in [
    check("English is kept", False, sEnglish),
    check("text broken into lone letters is refused", True, sLoneLetters),
    check("a short note is never judged", False, sShort),
    check("another alphabet is kept", False, sRussian),
    check("English with a little noise is kept", False, sMixed),
    check("empty text is not refused here (it gave no text)", False, ""),
]:
    if not bOk: iFailed += 1

os.makedirs(os.path.dirname(sLogPath), exist_ok=True)
with open(sLogPath, "w", encoding="utf-8") as fLog:
    fLog.write("testBestMarkdown: %s | Python %s | %s | cwd %s\n" % (os.path.abspath(__file__), sys.version.split()[0], platform.platform(), os.getcwd()))
    fLog.write("\n".join(lsLines) + "\n")
print("bestMarkdown: %d passed, %d failed. Log: %s" % (len(lsLines) - iFailed, iFailed, sLogPath))
sys.exit(1 if iFailed else 0)
