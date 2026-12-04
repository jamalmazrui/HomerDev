r"""homerWiki.py -- reads Wikipedia articles and Wikidata facts politely, for any Homer script that enriches a database
from them. Part of the HomerDev kit (1.348.0). A module to import, not a command.

    import homerFetch, homerWiki
    oCache = homerFetch.Cache(r"C:\DbDo\data\RadioTrail\wiki", nDelay=1.0, sUserAgent=homerWiki.userAgent("DbDo"))
    sPlain = homerWiki.articleText(oCache, "KUOW-FM")
    sHistory = homerWiki.sectionMarkdown(sPlain, "History")
    lRows = homerWiki.sparqlRows(oCache, "SELECT ?item WHERE { ?item wdt:P31 wd:Q14350 } LIMIT 5")

WHY A KIT MODULE (1 December 2026). DbDo's RadioTrail was the first to want a station's history from Wikipedia and its
dated facts from Wikidata; BookTrail and MusicTrail can want the same for books, albums and performers. Every request
goes through the kit's homerFetch cache, so an article is fetched once and kept, a rerun asks nothing it has asked
before, and a stopped run carries on where it left off.

THE PARTS.
  articleText(oCache, sTitle)        an English Wikipedia article as plain text, its headings written "== History =="
  sectionMarkdown(sPlain, sHeading)  one level-two section as Markdown, its subsections as ### headings
  trimmed(sMarkdown, iMax)           cut at a paragraph's end so it is at most iMax characters
  sparqlRows(oCache, sQuery)         a Wikidata query's rows, each a dictionary of variable to value
  fetchKept(oCache, sUrl, iDays)     an address's body, asked again only when the kept copy is older than iDays
  sparqlKept(oCache, sQuery, iDays)  sparqlRows, asked again only when the kept answer is older than iDays
  hostKey(sUrl)                      a web address reduced for matching: host without www., then the path, lowercase
  titleFromUrl(sUrl)                 the article title in a Wikipedia address, or ""

LICENSES. Wikipedia's text is under CC BY-SA 4.0: a database that keeps it must name the article it came from (a link
does) and be shared under the same license. Wikidata's facts are public domain (CC0) and need nothing.
"""

import json, re, urllib.parse

sVersion = "1.383.0"
sWikipediaApi = "https://en.wikipedia.org/w/api.php"
sWikidataSparql = "https://query.wikidata.org/sparql"


def userAgent(sApp):
    """The User-Agent Wikimedia asks every program to send: who it is and where to learn more."""
    return "%s/1.0 (Homer Tools; https://github.com/JamalMazrui/%s) homerWiki/%s" % (sApp, sApp, sVersion)


def titleFromUrl(sUrl):
    """The article title in an address such as https://en.wikipedia.org/wiki/KUOW-FM, spaces for underscores."""
    m = re.match(r"https?://en\.(?:m\.)?wikipedia\.org/wiki/([^?#]+)", (sUrl or "").strip(), re.I)
    return urllib.parse.unquote(m.group(1)).replace("_", " ") if m else ""


def articleUrl(sTitle):
    """The article's own address, for a link that names where text came from."""
    return "https://en.wikipedia.org/wiki/" + urllib.parse.quote(sTitle.replace(" ", "_"))


def articleRequest(sTitle):
    """The API address that gives the whole article as plain text, following a redirect."""
    return sWikipediaApi + "?" + urllib.parse.urlencode({"action": "query", "prop": "extracts", "explaintext": "1",
        "exsectionformat": "wiki", "redirects": "1", "titles": sTitle, "format": "json", "formatversion": "2", "maxlag": "5"})


def articleText(oCache, sTitle):
    """The article as plain text, or "" when there is none or it could not be fetched."""
    dResult = oCache.fetch(articleRequest(sTitle))
    if not dResult.get("body"): return ""
    try:
        dDoc = json.loads(dResult["body"].decode("utf-8"))
        lPages = dDoc.get("query", {}).get("pages", [])
        return (lPages[0].get("extract") or "") if lPages and not lPages[0].get("missing") else ""
    except Exception:
        return ""


def sectionMarkdown(sPlain, sHeading):
    """The level-two section whose heading begins with sHeading (History matches "History and ownership"), as
    Markdown: paragraphs kept, "=== Early years ===" written "### Early years". "" when there is no such section."""
    lsLines = (sPlain or "").replace("\r\n", "\n").split("\n")
    lsOut, bIn = [], False
    for sLine in lsLines:
        m = re.match(r"^(={2,6})\s*(.*?)\s*\1\s*$", sLine)
        if m:
            iLevel = len(m.group(1))
            if iLevel == 2:
                if bIn: break
                bIn = m.group(2).lower().startswith(sHeading.lower())
                continue
            if bIn: lsOut.append("\n" + "#" * iLevel + " " + m.group(2) + "\n")
            continue
        if bIn: lsOut.append(sLine)
    sText = "\n".join(lsOut)
    sText = re.sub(r"\n{3,}", "\n\n", sText).strip()
    # A subsection with no text of its own, often a gallery or a list the plain text leaves out, is dropped.
    sText = re.sub(r"(^|\n)#{3,6} [^\n]*\n*(?=#{3,6} |\Z)", r"\1", sText).strip()
    return sText


def trimmed(sMarkdown, iMax):
    """sMarkdown cut after the last whole paragraph that fits in iMax characters; a heading left with nothing under it
    goes too. The whole text when it already fits."""
    if len(sMarkdown or "") <= iMax: return sMarkdown or ""
    lsParts = sMarkdown.split("\n\n")
    lsOut, iLength = [], 0
    for sPart in lsParts:
        if iLength + len(sPart) + 2 > iMax: break
        lsOut.append(sPart); iLength += len(sPart) + 2
    while lsOut and lsOut[-1].startswith("#"): lsOut.pop()
    return "\n\n".join(lsOut)


def sparqlRows(oCache, sQuery):
    """A Wikidata query's rows, each a dictionary of variable name to value (an entity's address for an item). Empty
    when the query failed; the cache's log says why."""
    dResult = oCache.fetch(sWikidataSparql + "?" + urllib.parse.urlencode({"query": sQuery, "format": "json"}))
    if not dResult.get("body"): return []
    try:
        dDoc = json.loads(dResult["body"].decode("utf-8"))
        return [{k: v.get("value", "") for k, v in dRow.items()} for dRow in dDoc.get("results", {}).get("bindings", [])]
    except Exception:
        return []


def fetchKept(oCache, sUrl, iDays=30):
    """An address's body, bytes or None, from the cache while its copy is younger than iDays, else asked again (kit
    1.383.0; first written in RadioTrail's fetchStations as sparqlKept, and moved here when the award databases wanted
    it too). A monthly refresh of facts that change slowly asks nothing on the other days of the month."""
    import datetime
    sFetched = oCache.known(sUrl).get("fetched", "")
    try: bFresh = bool(sFetched) and (datetime.datetime.now() - datetime.datetime.strptime(sFetched, "%Y-%m-%d %H:%M:%S")).days < iDays
    except Exception: bFresh = False
    bWas = oCache.bTrustKept
    oCache.bTrustKept = bFresh
    try: return oCache.fetch(sUrl).get("body")
    finally: oCache.bTrustKept = bWas


def sparqlKept(oCache, sQuery, iDays=30):
    """sparqlRows, from the cache while the kept answer is younger than iDays."""
    binBody = fetchKept(oCache, sWikidataSparql + "?" + urllib.parse.urlencode({"query": sQuery, "format": "json"}), iDays)
    if not binBody: return []
    try:
        dDoc = json.loads(binBody.decode("utf-8"))
        return [{k: v.get("value", "") for k, v in dRow.items()} for dRow in dDoc.get("results", {}).get("bindings", [])]
    except Exception:
        return []


def hostKey(sUrl):
    """An address reduced for matching one site against another: lowercase host without www. or m., then the path
    without a trailing slash, index page or query. http://www.KUOW.org/ and https://kuow.org match."""
    m = re.match(r"^\s*(?:https?://)?([^/?#:]+)(?::\d+)?([^?#]*)", (sUrl or "").lower())
    if not m: return ""
    sHost = re.sub(r"^(www\d?|m)\.", "", m.group(1).strip("."))
    sPath = re.sub(r"/(index|default|home)\.(html?|php|aspx?)$", "", m.group(2)).rstrip("/")
    return sHost + sPath
