r"""testWiki.py -- proves the kit's homerWiki without the network: sections, trimming, addresses and titles, on text
in the shapes Wikipedia's plain-text extracts take. The kit's build runs it when homerWiki or this test changes.

Writes logs\HomerDev-testWiki-<stamp>.log. Exit code 0 when every check passes, 1 otherwise.
"""

import datetime, os, platform, sys

sScriptDir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, sScriptDir)
import homerWiki

sLogPath = os.path.join(os.path.dirname(sScriptDir), "logs", "HomerDev-testWiki-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S") + ".log")
lsLines = []


def check(sName, vExpected, vActual):
    bOk = vExpected == vActual
    lsLines.append(("PASS " if bOk else "FAIL ") + sName + ("" if bOk else " -- expected %r; got %r" % (vExpected, vActual)))
    return bOk


sArticle = """KUOW-FM is a public radio station in Seattle.

== History ==
The station signed on in 1952 from the University of Washington.

=== Early years ===
It began as a student station.

=== Gallery ===

== Programming ==
News and talk.
"""
iFailed = 0
for bOk in [
    check("the History section, with its subsection as ###",
          "The station signed on in 1952 from the University of Washington.\n\n### Early years\n\nIt began as a student station.",
          homerWiki.sectionMarkdown(sArticle, "History")),
    check("a heading that begins with the word matches", "News and talk.", homerWiki.sectionMarkdown(sArticle, "Program")),
    check("no such section gives nothing", "", homerWiki.sectionMarkdown(sArticle, "Awards")),
    check("trimmed keeps whole paragraphs", "One.\n\nTwo.", homerWiki.trimmed("One.\n\nTwo.\n\nThree is longer.", 12)),
    check("trimmed drops a heading left alone", "One.", homerWiki.trimmed("One.\n\n### Later\n\nA long paragraph here.", 15)),
    check("trimmed leaves a short text whole", "Short.", homerWiki.trimmed("Short.", 100)),
    check("hostKey drops www, scheme, case and a trailing slash", "kuow.org", homerWiki.hostKey("http://www.KUOW.org/")),
    check("hostKey keeps the path", "bbc.co.uk/radio4", homerWiki.hostKey("https://www.bbc.co.uk/radio4/")),
    check("hostKey drops an index page and a query", "example.com/fm", homerWiki.hostKey("https://example.com/fm/index.html?x=1")),
    check("titleFromUrl reads an article address", "KUOW-FM", homerWiki.titleFromUrl("https://en.wikipedia.org/wiki/KUOW-FM")),
    check("titleFromUrl decodes and spaces", "BBC Radio 4", homerWiki.titleFromUrl("https://en.wikipedia.org/wiki/BBC_Radio_4")),
    check("titleFromUrl refuses another site", "", homerWiki.titleFromUrl("https://example.com/wiki/X")),
]:
    if not bOk: iFailed += 1

os.makedirs(os.path.dirname(sLogPath), exist_ok=True)
with open(sLogPath, "w", encoding="utf-8") as fLog:
    fLog.write("testWiki: %s | Python %s | %s | cwd %s\n" % (os.path.abspath(__file__), sys.version.split()[0], platform.platform(), os.getcwd()))
    fLog.write("\n".join(lsLines) + "\n")
print("homerWiki: %d passed, %d failed. Log: %s" % (len(lsLines) - iFailed, iFailed, sLogPath))
sys.exit(1 if iFailed else 0)
