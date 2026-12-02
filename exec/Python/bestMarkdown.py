r"""bestMarkdown.py -- the best Markdown a document's files can give, for a person who reads with a screen reader.

WHY (28 November 2026, Jamal, on the knowledge-base databases DbDo shows with Preview Markdown in Web Browser): "make
sure you put the best markdown in the textmarkdown field, whether you get it from a pdf, docx, or .htm file -- whatever
source or format results in the best Markdown version of the article or document. The Markdown doc should preserve
structure but not visual frills that do not help readability for a screen reader user."

A publication in his collections is often kept twice or three times: a Word document or PDF as published, and an .htm
that Word or Pandoc made from it. The copies are not equal. Word's filtered .htm turns a bulleted list into paragraphs
that begin with a Symbol-font dot, so a list read as a list in the .doc reads as loose lines in the .htm; a PDF has no
lists at all, only lines of type in sizes, and its running heads and page numbers repeat on every page. So every copy
is converted, each result is measured, and the best is kept -- not the copy that happens to be first.

    import bestMarkdown
    dBest = bestMarkdown.pick([r"C:\Pubs\Guide.doc", r"C:\Pubs\Guide.htm", r"C:\Pubs\Guide.pdf"], fnLog=log, sCacheDir=sCache)
    dBest["markdown"], dBest["path"], dBest["why"], dBest["candidates"]   # each candidate: path, route, metrics, score, error

THE CONVERSIONS are the kit's (conversion.py), so a route is decided once for every Homer program:

    .htm .html    Pandoc, from the page in the character set its meta tag names (Word writes windows-1252)
    .docx .epub .odt .rtf .md    Pandoc
    .doc          Word, by the kit's officecom route, to .docx, then Pandoc; passed over, and said, where Word is absent
    .pdf          the kit's pdf2md route (the PDF's type sizes as headings, or recognition of a scan), then Pandoc

Plain .txt is never a candidate: Markdown made from it would invent structure the text does not hold.

ONE FILTER FOR EVERY FORMAT (bestMarkdown.lua, written beside the cache). Pandoc runs every candidate through it, so the
frills go the same way whatever the source:

    kept          headings, paragraphs, lists, block quotes, real tables, links to other pages, emphasis, strong, code
    lists         Word's Symbol-font bullet paragraphs and its typed "1." paragraphs become the lists they were
    tables        a table of one row or one column, or one with a heading inside a cell, was there for layout: its
                  contents are kept in reading order, without the table. A data table stays a table, each cell on one
                  line, so it can be a pipe table that a screen reader reads by row and column
    pictures      dropped, since their files are not in the database; a picture's own description is kept, as
                  "(Picture: ...)", unless it is a file name or Word's "generated automatically" guess
    taken out     underline and small capitals (kept as plain words), horizontal rules, empty headings and paragraphs,
                  class and style attributes, links into the same page (their words are kept), bold inside a heading

THE MEASURE. Each candidate's Markdown is counted: words, headings, list items, table rows, and defects -- Word bullets
left as text, mangled characters, lines that are only a page number, short lines repeated three or more times (a PDF's
running heads), words broken by a hyphen at a line's end. A candidate holding under nine tenths of the distinct words of the
richest one is missing text and is passed over: distinct words, since a PDF's running heads add many words but few new
ones. Of the rest, the highest score wins:

    score = 2 x headings + 0.5 x list items (to 300) + 0.25 x table rows (to 300) - defects + the format's standing

    standing      md 4, docx 3, doc 3, epub 3, odt 2, rtf 2, htm 1, pdf 0: an author's own structure is surer than a
                  structure rebuilt from a page's look
    a PDF         its headings, guessed from type sizes, count half; past one heading for every forty words the rest
                  count as defects, since a guess that finds that many is finding big type, not sections

Every candidate's numbers and the reason for the choice are given back, for the caller's log.

THE CACHE (sCacheDir, optional). Converting a long PDF or opening Word takes seconds; a collection of hundreds takes
long. A candidate's Markdown, or the reason it failed, is kept under a name made from the file's path, size, time and
this module's version, so an unchanged file is not converted again. Delete the folder to convert everything afresh.
"""

import hashlib
import os
import re
import shutil
import subprocess
import tempfile

import conversion

sVersion = "2026-11-29 version 8"
iNoWindow = getattr(subprocess, "CREATE_NO_WINDOW", 0)
iTimeoutSeconds = 600
iUnreadableFloor = 200
nCompleteShare = 0.9
iListCap, iRowCap = 300, 300
nWordsPerPdfHeading = 40
dStanding = {"md": 4, "docx": 3, "doc": 3, "epub": 3, "odt": 2, "rtf": 2, "htm": 1, "pdf": 0}
lsCandidateTypes = ["md", "docx", "doc", "epub", "odt", "rtf", "htm", "pdf"]
# Pandoc's Markdown without what a person reading it does not need: raw HTML, divs and spans, attributes, and the two
# table forms a screen reader cannot read by row and column (grid and multiline); a data table becomes a pipe table.
# Without smart, an apostrophe is written as itself, not as \' to keep it from turning curly (28 November 2026: the body
# read "organization\'s" in DbDo's grid).
sWriter = ("markdown-raw_html-native_divs-native_spans-fenced_divs-bracketed_spans-link_attributes-header_attributes"
           "-raw_attribute-grid_tables-multiline_tables-simple_tables-fenced_code_attributes-inline_code_attributes-smart")

sFilter = r'''-- bestMarkdown.lua, written by the kit's bestMarkdown.py: what a screen reader user needs, without visual frills.
local glyphs = {"\u{B7}", "\u{2022}", "\u{F0B7}", "\u{A7}", "\u{D8}", "\u{FC}", "\u{27A2}", "\u{25AA}", "\u{25A0}", "\u{25E6}", "\u{F0A7}", "\u{F0D8}", "\u{F0FC}"}
local subGlyphs = {"o"}

local function blank(s) return s:gsub("\u{A0}", ""):match("^%s*$") ~= nil end

-- A string without the spaces and no-break spaces it starts with.
local function lstrip(s)
  while true do
    if s:sub(1, 2) == "\u{A0}" then s = s:sub(3)
    elseif s:sub(1, 1):match("%s") then s = s:sub(2)
    else return s end
  end
end

local function trimLead(inlines)
  while #inlines > 0 do
    local x = inlines[1]
    if x.t == "Space" or x.t == "SoftBreak" or x.t == "LineBreak" or (x.t == "Str" and blank(x.text)) then inlines:remove(1)
    elseif x.t == "Str" and x.text:sub(1, 2) == "\u{A0}" then inlines[1] = pandoc.Str(lstrip(x.text)); break
    else break end
  end
  return inlines
end

-- The marker a Word list paragraph starts with: ("bullet", 1), ("sub", 2) or ("number", n), and the paragraph without
-- it. Word writes the marker, then no-break spaces, sometimes in the same word as the text: "1.\u{A0}First".
local function marker(block)
  if block.t ~= "Para" and block.t ~= "Plain" then return nil end
  local inl = trimLead(pandoc.Inlines(block.content))
  if #inl < 1 or inl[1].t ~= "Str" then return nil end
  local s = inl[1].text
  local head, tail = s, ""
  local a = s:find("\u{A0}", 1, true)
  if a then head = s:sub(1, a - 1); tail = lstrip(s:sub(a)) end
  local function rest()
    if tail ~= "" then inl[1] = pandoc.Str(tail) else inl:remove(1) end
    return trimLead(inl)
  end
  local spaced = a ~= nil or (#inl >= 2 and (inl[2].t == "Space" or (inl[2].t == "Str" and (blank(inl[2].text) or inl[2].text:sub(1, 2) == "\u{A0}"))))
  if not spaced then return nil end
  for _, g in ipairs(glyphs) do
    if head == g then local r = rest(); if #r > 0 then return "bullet", 1, r end; return nil end
  end
  for _, g in ipairs(subGlyphs) do
    if head == g then local r = rest(); if #r > 0 then return "sub", 2, r end; return nil end
  end
  local n = head:match("^(%d+)[%.%)]$")
  if n then local r = rest(); if #r > 0 then return "number", tonumber(n), r end end
  return nil
end

function Blocks(blocks)
  local out = pandoc.Blocks{}
  local i = 1
  while i <= #blocks do
    local kind, value, inl = marker(blocks[i])
    if kind == "bullet" then
      local items = {}
      while i <= #blocks do
        local k, v, rest = marker(blocks[i])
        if k == "bullet" then table.insert(items, {pandoc.Plain(rest)})
        elseif k == "sub" and #items > 0 then
          local last = items[#items]
          if last[#last].t == "BulletList" then last[#last].content:insert({pandoc.Plain(rest)})
          else table.insert(last, pandoc.BulletList({{pandoc.Plain(rest)}})) end
        else break end
        i = i + 1
      end
      out:insert(pandoc.BulletList(items))
    elseif kind == "number" then
      -- Numbered paragraphs become a list only when two or more run in order, so "2016. A year" stays a paragraph.
      local j, expect, items = i, value, {}
      while j <= #blocks do
        local k, v, rest = marker(blocks[j])
        if k == "number" and v == expect then table.insert(items, {pandoc.Plain(rest)}); expect = expect + 1; j = j + 1
        else break end
      end
      if #items >= 2 then out:insert(pandoc.OrderedList(items, pandoc.ListAttributes(value))); i = j
      else out:insert(blocks[i]); i = i + 1 end
    else
      out:insert(blocks[i]); i = i + 1
    end
  end
  return out
end

local function noise(alt)
  return alt == "" or alt:match("%.%a%a%a?%a?$") or alt:lower():match("generated") or alt:match("^[Pp]icture %d+$") or alt:match("^[Ii]mage%d*$")
end

function Image(el)
  local alt = pandoc.utils.stringify(el.caption):gsub("^%s*[Dd]escription:%s*", "")
  if noise(alt) then return {} end
  return {pandoc.Str("(Picture:"), pandoc.Space(), pandoc.Str(alt .. ")")}
end

function Underline(el) return el.content end
function SmallCaps(el) return el.content end
function Span(el) return el.content end
function Div(el) return el.content end
function HorizontalRule(el) return {} end
function RawBlock(el) return {} end
function RawInline(el) return {} end

function Link(el)
  if el.target:sub(1, 1) == "#" or el.target == "" then return el.content end
  el.attr = pandoc.Attr(); return el
end

function Strong(el) if blank(pandoc.utils.stringify(el)) then return el.content end end
function Emph(el) if blank(pandoc.utils.stringify(el)) then return el.content end end

function Header(el)
  if blank(pandoc.utils.stringify(el)) then return {} end
  el.content = el.content:walk{Strong = function(s) return s.content end}
  el.attr = pandoc.Attr(); return el
end

function Para(el) if blank(pandoc.utils.stringify(el)) and not el.content:find_if(function(x) return x.t == "Image" end) then return {} end end
function Plain(el) if blank(pandoc.utils.stringify(el)) and not el.content:find_if(function(x) return x.t == "Image" end) then return {} end end

local function cellsOf(tbl)
  local rows = {}
  for _, r in ipairs(tbl.head.rows) do table.insert(rows, r) end
  for _, b in ipairs(tbl.bodies) do
    for _, r in ipairs(b.head) do table.insert(rows, r) end
    for _, r in ipairs(b.body) do table.insert(rows, r) end
  end
  for _, r in ipairs(tbl.foot.rows) do table.insert(rows, r) end
  return rows
end

local function cellLine(blocks)
  local inl = pandoc.Inlines{}
  for _, b in ipairs(blocks) do
    local part
    if b.t == "Para" or b.t == "Plain" then part = pandoc.Inlines(b.content)
    elseif b.t == "BulletList" or b.t == "OrderedList" then
      local items = {}
      for _, item in ipairs(b.content) do table.insert(items, pandoc.utils.stringify(item)) end
      part = pandoc.Inlines{pandoc.Str(table.concat(items, "; "))}
    else part = pandoc.Inlines{pandoc.Str(pandoc.utils.stringify(b))} end
    if #part > 0 then
      if #inl > 0 then
        local last = pandoc.utils.stringify(inl)
        if last:match("[%.:;!%?]$") then inl:insert(pandoc.Space()) else inl:extend{pandoc.Str(";"), pandoc.Space()} end
      end
      inl:extend(part)
    end
  end
  return inl
end

function Table(el)
  local rows = cellsOf(el)
  -- Rows with nothing in them are spacing, and go first.
  local kept = {}
  for _, r in ipairs(rows) do
    local any = false
    for _, c in ipairs(r.cells) do if not blank(pandoc.utils.stringify(c.contents)) then any = true end end
    if any then table.insert(kept, r) end
  end
  local cells, filled = 0, 0
  for _, r in ipairs(kept) do
    for _, c in ipairs(r.cells) do
      cells = cells + 1
      if not blank(pandoc.utils.stringify(c.contents)) then filled = filled + 1 end
    end
  end
  -- A table half of empty cells, or with a column that is empty all the way down, was laying out a page, not holding
  -- data: Word's reflow of a PDF puts a page's margin in a column of its own.
  local layout = #el.colspecs <= 1 or #kept <= 1 or filled * 2 <= cells
  if not layout then
    for iCol = 1, #el.colspecs do
      local any = false
      for _, r in ipairs(kept) do
        local c = r.cells[iCol]
        if c and not blank(pandoc.utils.stringify(c.contents)) then any = true end
      end
      if not any then layout = true end
    end
  end
  if not layout then
    for _, r in ipairs(rows) do
      for _, c in ipairs(r.cells) do
        for _, b in ipairs(c.contents) do
          if b.t == "Header" or b.t == "Table" or b.t == "BlockQuote" or b.t == "CodeBlock" then layout = true end
        end
      end
    end
  end
  if layout then
    local out = pandoc.Blocks{}
    for _, r in ipairs(rows) do for _, c in ipairs(r.cells) do out:extend(c.contents) end end
    return out
  end
  for _, r in ipairs(rows) do
    for _, c in ipairs(r.cells) do
      local inl = cellLine(c.contents)
      c.contents = #inl > 0 and pandoc.Blocks{pandoc.Plain(inl)} or pandoc.Blocks{}
    end
  end
  for _, b in ipairs(el.bodies) do
    local body = {}
    for _, r in ipairs(b.body) do
      local any = false
      for _, c in ipairs(r.cells) do if #c.contents > 0 then any = true end end
      if any then table.insert(body, r) end
    end
    b.body = body
  end
  return el
end
'''


def nothing(sText): pass


def pageText(sPath):
    """A web page's text, read in the character set its meta tag names; Word writes windows-1252, Pandoc UTF-8."""
    binPage = open(sPath, "rb").read()
    if binPage.startswith(b"\xef\xbb\xbf"): return binPage[3:].decode("utf-8", errors="replace")
    oCharset = re.search(rb"charset=[\"']?([\w-]+)", binPage[:4096])
    sCharset = oCharset.group(1).decode("ascii").lower() if oCharset else ""
    if sCharset in ("", "windows-1252", "iso-8859-1", "latin1", "us-ascii", "ascii"):
        try: return binPage.decode("utf-8")
        except UnicodeDecodeError: sCharset = "cp1252"
    try: return binPage.decode(sCharset, errors="replace")
    except LookupError: return binPage.decode("cp1252", errors="replace")


def pandocPath():
    return conversion.programFor("pandoc")


def prepare(fnLog=None):
    """WHAT THE ROUTES NEED, FETCHED (kit 1.309.0, by Jamal's rule that a build fetches what it needs): pdfminer.six for a
    PDF's structure, and on Windows pywin32, through which Word opens a .doc. Each missing one is installed with this
    Python's pip, and each try is logged; a failure leaves that route passed over, and said so, not the build stopped."""
    import importlib, sys as oSys
    fnLog = fnLog or nothing
    dPackages = {"pdfminer.six": "pdfminer"}
    if os.name == "nt": dPackages["pywin32"] = "win32com.client"
    for sPackage, sModule in dPackages.items():
        try:
            importlib.import_module(sModule); fnLog("PREPARE %s present" % sPackage); continue
        except ImportError:
            pass
        try:
            oRun = subprocess.run([oSys.executable, "-m", "pip", "install", "--user", "--disable-pip-version-check", "--quiet", sPackage],
                                  capture_output=True, text=True, timeout=iTimeoutSeconds, creationflags=iNoWindow)
            # A --user install goes where this Python may not have looked when it started; its .pth files (pywin32's
            # among them) are read by addsitedir.
            import site
            site.addsitedir(site.getusersitepackages())
            importlib.invalidate_caches()
            fnLog("PREPARE pip install %s: exit %d%s" % (sPackage, oRun.returncode, (" -- " + (oRun.stderr or "").strip()[-300:]) if oRun.returncode else ""))
        except Exception as oError:
            fnLog("PREPARE pip install %s could not run: %s" % (sPackage, oError))
    fnLog("PREPARE engines: pdfstructure %s, officecom %s, pandoc %s" % (conversion.engineAvailable("pdfstructure"),
          conversion.engineAvailable("officecom"), pandocPath() or "absent"))
    return True


def filterPath(sDir):
    sPath = os.path.join(sDir, "bestMarkdown.lua")
    if not os.path.isfile(sPath) or open(sPath, encoding="utf-8").read() != sFilter:
        open(sPath, "w", encoding="utf-8", newline="\n").write(sFilter)
    return sPath


def pandoc(sPandoc, sFilterPath, sReader, sInput="", sFile=""):
    """Markdown from Pandoc, through the filter; sInput is text for its standard input, sFile a file to read."""
    lsCommand = [sPandoc, "-f", sReader, "-t", sWriter, "--wrap=none", "--lua-filter=" + sFilterPath]
    if sFile: lsCommand.insert(1, sFile)
    oRun = subprocess.run(lsCommand, input=sInput.encode("utf-8") if not sFile else None, capture_output=True,
                          timeout=iTimeoutSeconds, creationflags=iNoWindow)
    if oRun.returncode != 0: raise RuntimeError("Pandoc exit %d: %s" % (oRun.returncode, oRun.stderr.decode("utf-8", "replace")[:300]))
    return oRun.stdout.decode("utf-8", "replace")


def undouble(oMatch):
    s = oMatch.group(0)
    return s[0::2] if len(s) % 2 == 0 and s[0::2] == s[1::2] else s


def spaced(sLine):
    """One space between words: Word's justified lines come through Pandoc as runs of spaces. A line's indent and
    list marker are kept, and a table row or indented code is left as it is."""
    if sLine.startswith(("|", "    ", "\t")) and not re.match(r"\s*([-*+]|\d+[.)])\s", sLine): return sLine
    oLead = re.match(r"^(\s*(?:(?:[-*+]|\d+[.)])\s+)?)(.*)$", sLine)
    return oLead.group(1) + re.sub(r"(?<=\S)[ \t]{2,}(?=\S)", " ", oLead.group(2))


def tidy(sMarkdown, sType=""):
    """What is left after Pandoc: Word's lone backslash lines, trailing spaces, runs of blank lines, a paragraph that
    is only a page's number, and headings that start below level one, raised so the first level used is one. From a
    PDF, the doubled letters of type made bold by printing it twice ("NNoottiiffyy" is "Notify")."""
    sMarkdown = sMarkdown.replace("\r\n", "\n").replace("\u00a0", " ")
    if sType == "pdf": sMarkdown = re.sub(r"\S{4,}", undouble, sMarkdown)
    sMarkdown = re.sub(r"(?m)(^|\n\n)[ \t]*(?:[Pp]age[ \t]+)?\d{1,4}(?:[ \t]+of[ \t]+\d{1,4})?[ \t]*(?=\n\n|\n?$)", r"\1", sMarkdown)
    sMarkdown = re.sub(r"(?m)^[ \t]*\\[ \t]*$", "", sMarkdown)
    # A contents page's dot leaders are drawn, not read: "Fair Housing Act ........ 9" reads "Fair Housing Act, page 9".
    sMarkdown = re.sub(r"[ \t]*(?:\\?\.[ \t]?){4,}[ \t]*(\d+)\b", r", page \1", sMarkdown)
    sMarkdown = re.sub(r"[ \t]*(?:\\?\.[ \t]?){4,}", " ", sMarkdown)
    # A form's blank to write on is a line of underscores, which a screen reader reads one by one.
    sMarkdown = re.sub(r"(?:\\?_){4,}", "(blank)", sMarkdown)
    sMarkdown = "\n".join(spaced(s) for s in sMarkdown.split("\n"))
    sMarkdown = re.sub(r"[ \t]+\n", "\n", sMarkdown)
    sMarkdown = re.sub(r"\n{3,}", "\n\n", sMarkdown).strip()
    liLevels = [len(s) for s in re.findall(r"(?m)^(#{1,6}) ", sMarkdown)]
    if liLevels and min(liLevels) > 1:
        iShift = min(liLevels) - 1
        sMarkdown = re.sub(r"(?m)^(#{1,6}) ", lambda m: "#" * (len(m.group(1)) - iShift) + " ", sMarkdown)
    return sMarkdown


def convertOne(sPath, sPandoc, sFilterPath):
    """(markdown, route) for one file, by its type."""
    sType = conversion.typeOf(sPath)
    if sType == "htm":
        sPage = re.sub(r"(?is)<head\b.*?</head>", "", pageText(sPath))
        return pandoc(sPandoc, sFilterPath, "html", sInput=sPage), "htm > pandoc"
    if sType in ("docx", "epub", "odt", "rtf"):
        return pandoc(sPandoc, sFilterPath, sType, sFile=sPath), sType + " > pandoc"
    if sType == "md":
        return pandoc(sPandoc, sFilterPath, "markdown", sInput=conversion.decodeText(open(sPath, "rb").read())), "md > pandoc"
    sDir = tempfile.mkdtemp(prefix="homerBest-")
    try:
        if sType == "doc":
            sDocx = os.path.join(sDir, "converted.docx")
            dDone = conversion.convert(sPath, sDocx)
            return pandoc(sPandoc, sFilterPath, "docx", sFile=sDocx), "doc > %s > pandoc" % dDone["route"]
        if sType == "pdf":
            sMd = os.path.join(sDir, "converted.md")
            dDone = conversion.convert(sPath, sMd)
            return pandoc(sPandoc, sFilterPath, "markdown", sInput=conversion.decodeText(open(sMd, "rb").read())), "pdf > %s > pandoc" % dDone["route"]
    finally:
        shutil.rmtree(sDir, ignore_errors=True)
    raise ValueError("a .%s file is not converted to Markdown here" % sType)


def plainWords(sMarkdown):
    """The words alone, without Markdown: what is counted, and what a full-text index reads."""
    sText = re.sub(r"(?m)^#+\s*", "", sMarkdown)
    sText = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", sText)
    sText = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|<>$'\"~^@])", r"\1", sText)
    sText = re.sub(r"(?m)^\s*\|?[-:| ]{3,}\|?\s*$", " ", sText)
    sText = re.sub(r"[*_`|>~^]+|-{3,}", " ", sText)
    return re.sub(r"\s+", " ", sText).strip()


def measure(sMarkdown, sType):
    lsLines = sMarkdown.split("\n")
    iWords = len(re.findall(r"\w+", plainWords(sMarkdown)))
    iHeadings = sum(1 for s in lsLines if re.match(r"#{1,6} ", s))
    iItems = sum(1 for s in lsLines if re.match(r"\s*([-*+]|\d+[.)])\s+\S", s))
    iRows = sum(1 for s in lsLines if s.startswith("|") and not re.match(r"^\|[-:| ]+\|$", s))
    iFaux = sum(1 for s in lsLines if re.match("^\\s*(\u00b7|\u2022|\uf0b7|\u00a7|\uf0a7|\u00d8|\uf0d8)\\s", s))
    iMangled = len(re.findall("\u00e2\u20ac|\u00c3[\u0080-\u00bf]|\ufffd", sMarkdown))
    iPageNumbers = sum(1 for s in lsLines if re.match(r"^\s*(page\s+)?\d{1,4}(\s+of\s+\d{1,4})?\s*$", s, re.I))
    dShort = {}
    for s in lsLines:
        s = s.strip()
        if 3 <= len(s) <= 60 and not s.startswith("|"): dShort[s] = dShort.get(s, 0) + 1
    # Running heads and feet come from a PDF's pages; elsewhere a repeated short line is the author's (an address).
    iRepeats = sum(n - 1 for n in dShort.values() if n >= 3) if sType == "pdf" else 0
    iBroken = len(re.findall(r"\b[a-z]{2,}- [a-z]{2,}\b", sMarkdown))
    # A list run into a paragraph, its bullets left among the words.
    iInline = len(re.findall("\\S[ \t]+(?:\u2022|\u25aa|\u25a0|\u25cf|\uf0b7)[ \t]+\\S", sMarkdown))
    # A page's number left at a paragraph's end, and paragraphs run together across a page: a reflowed PDF's marks.
    lsParagraphs = [s for s in re.split(r"\n\s*\n", sMarkdown) if s.strip() and not s.lstrip().startswith(("|", "#", "-", "*"))]
    iGlued = sum(1 for s in lsParagraphs if re.search(r"[.:;!?)\"]\s+\d{1,4}\s*$", s))
    iLong = sum(len(s.split()) // 250 for s in lsParagraphs)
    nDefects = iFaux + 2 * iMangled + iPageNumbers + iRepeats + 0.5 * iBroken + iGlued + iLong + 0.5 * iInline
    nHeadingCredit = 2.0 * iHeadings
    if sType == "pdf":
        iFair = max(1, iWords // nWordsPerPdfHeading)
        nHeadingCredit = 1.0 * min(iHeadings, iFair)
        nDefects += max(0, iHeadings - iFair)
    nStructure = nHeadingCredit + 0.5 * min(iItems, iListCap) + 0.25 * min(iRows, iRowCap)
    return {"words": iWords, "headings": iHeadings, "items": iItems, "rows": iRows, "faux": iFaux, "mangled": iMangled,
            "pageNumbers": iPageNumbers, "repeats": iRepeats, "broken": iBroken, "glued": iGlued, "long": iLong, "inline": iInline, "defects": round(nDefects, 1),
            "structure": round(nStructure, 1), "score": round(nStructure - nDefects + dStanding.get(sType, 0), 1)}


def vocabulary(sMarkdown):
    return {s.lower() for s in re.findall(r"[A-Za-z]{4,}", plainWords(sMarkdown))}


def cachePath(sCacheDir, sPath):
    oStat = os.stat(sPath)
    sKey = "%s|%d|%d|%s" % (os.path.abspath(sPath).lower(), oStat.st_size, int(oStat.st_mtime), sVersion)
    # ANY NAME HASHES (29 November 2026): a name the file system could not decode, such as a zip's curly apostrophe on
    # Linux, holds a lone surrogate, which strict UTF-8 refuses; surrogateescape gives its own bytes back instead.
    return os.path.join(sCacheDir, hashlib.sha1(sKey.encode("utf-8", "surrogateescape")).hexdigest())


def candidateFiles(sStemPath):
    """Every file of one publication: the same name with each type a candidate can be."""
    sStem = os.path.splitext(sStemPath)[0]
    sFolder, sBase = os.path.split(sStem)
    try: lsNames = os.listdir(sFolder or ".")
    except OSError: return []
    lsFound = []
    for sName in lsNames:
        sRoot, sExt = os.path.splitext(sName)
        if sRoot == sBase and sExt.lstrip(".").lower() in lsCandidateTypes + ["html"]: lsFound.append(os.path.join(sFolder, sName))
    return sorted(lsFound, key=lambda s: lsCandidateTypes.index(conversion.typeOf(s)) if conversion.typeOf(s) in lsCandidateTypes else 99)


def unreadable(sMarkdown, dMetrics):
    """Why a converted copy is not readable text, or "" when it is.
    WHY (kit 1.357.0, 1 December 2026). DbDo's AccessICT build of 1 December kept two .htm bodies, of 116,201 and 64,921
    words, with not one word of four letters or more: "0% of the vocabulary", scores of -69 and -21. Text like that
    is garbled -- a page in one encoding read as another, which leaves letters standing alone -- and it went into a
    public database because it was the only copy that converted. A copy of 200 words or more in which fewer than
    1 word in 100 is a run of four or more letters is now refused, as a failed conversion is. Letters of any
    alphabet count, so a page in Arabic, Chinese or Russian is still read; only text broken into lone letters is not."""
    if not sMarkdown: return ""
    iWords = (dMetrics or {}).get("words", 0)
    if iWords < iUnreadableFloor: return ""
    iRuns = len(re.findall(r"[^\W\d_]{4,}", plainWords(sMarkdown)))
    if iRuns * 100 >= iWords: return ""
    return "not readable text: %d words, but only %d of four letters or more, so it is likely garbled" % (iWords, iRuns)


def pick(lsPaths, fnLog=None, sCacheDir="", sPandoc=""):
    """The best Markdown of one publication's files. Returns {markdown, path, route, why, candidates}; markdown is ""
    when no file could be converted, and why says so."""
    fnLog = fnLog or nothing
    sPandoc = sPandoc or pandocPath()
    if not sPandoc: raise RuntimeError("Pandoc is not on this computer; the kit's installPandoc puts it there")
    sWork = sCacheDir or tempfile.mkdtemp(prefix="homerBestFilter-")
    os.makedirs(sWork, exist_ok=True)
    sFilterPath = filterPath(sWork)
    lCandidates = []
    for sPath in lsPaths:
        sType = conversion.typeOf(sPath)
        dOne = {"path": sPath, "type": sType, "route": "", "markdown": "", "error": "", "metrics": {}, "cached": False}
        sCache = cachePath(sCacheDir, sPath) if sCacheDir else ""
        if sCache and os.path.isfile(sCache + ".md"):
            sText = open(sCache + ".md", encoding="utf-8").read()
            dOne["route"], _, dOne["markdown"] = sText.partition("\n")
            dOne["cached"] = True
        elif sCache and os.path.isfile(sCache + ".fail"):
            dOne["error"] = open(sCache + ".fail", encoding="utf-8").read()
            dOne["cached"] = True
        else:
            try:
                sMarkdown, dOne["route"] = convertOne(sPath, sPandoc, sFilterPath)
                dOne["markdown"] = tidy(sMarkdown, sType)
                if sCache: open(sCache + ".md", "w", encoding="utf-8", newline="\n").write(dOne["route"] + "\n" + dOne["markdown"])
            except Exception as oError:
                dOne["error"] = str(oError).replace("\n", " ")[:400]
                # A failure is remembered only where it is the file's, not the computer's: Word or Pandoc missing
                # today may be present tomorrow.
                if sCache and not re.search(r"not present|no route|not on this computer", dOne["error"]):
                    open(sCache + ".fail", "w", encoding="utf-8").write(dOne["error"])
        if dOne["markdown"]: dOne["metrics"] = measure(dOne["markdown"], sType)
        sUnreadable = unreadable(dOne["markdown"], dOne["metrics"])
        if sUnreadable:
            dOne["error"], dOne["markdown"] = sUnreadable, ""
            fnLog("MARKDOWN REJECTED %s: %s" % (os.path.basename(sPath), sUnreadable))
        lCandidates.append(dOne)
    lMade = [d for d in lCandidates if d["markdown"]]
    if not lMade:
        sWhy = "no file could be converted: " + "; ".join("%s: %s" % (os.path.basename(d["path"]), d["error"]) for d in lCandidates)
        fnLog("MARKDOWN NONE " + sWhy)
        return {"markdown": "", "path": "", "route": "", "why": sWhy, "candidates": lCandidates}
    # WHOLE OR NOT, BY ITS VOCABULARY. A count of words misleads both ways: a PDF's running heads and page numbers
    # add words that say nothing, so a whole .htm looked short beside it, while a copy missing its second half can
    # still be within a fifth of the others. So a copy is whole when it holds nine tenths or more of the distinct
    # words (of four letters or more) of the copy with the most distinct words.
    for d in lMade: d["vocabulary"] = vocabulary(d["markdown"])
    dRichest = max(lMade, key=lambda d: len(d["vocabulary"]))
    for d in lMade:
        d["metrics"]["coverage"] = round(len(d["vocabulary"] & dRichest["vocabulary"]) / max(1, len(dRichest["vocabulary"])), 3)
    lWhole = [d for d in lMade if d["metrics"]["coverage"] >= nCompleteShare]
    # NO VOCABULARY, NO VERDICT (HomerDev 1.321.0, 29 November 2026): when even the richest copy has no word of four letters
    # or more -- a page of pictures, or a few short words -- every copy's coverage is zero, no copy was whole, and max()
    # stopped DbDo's AccessICT build. Then each copy that gave text is whole, and the score decides.
    if not lWhole: lWhole = lMade
    dBest = max(lWhole, key=lambda d: (d["metrics"]["score"], -lsCandidateTypes.index(d["type"]) if d["type"] in lsCandidateTypes else -99))
    lsNotes = []
    for d in lCandidates:
        if d["error"]: lsNotes.append("%s failed (%s)" % (d["type"], d["error"][:160])); continue
        if not d["markdown"]: lsNotes.append("%s gave no text" % d["type"]); continue
        m = d["metrics"]
        sShort = "" if d in lWhole else ", not whole"
        lsNotes.append("%s %s: %d words (%d%% of the vocabulary), %d headings, %d items, %d rows, %s defects%s" % (d["type"], m["score"], m["words"],
                       round(100 * m["coverage"]), m["headings"], m["items"], m["rows"], m["defects"], sShort))
    sWhy = "%s chosen; %s" % (dBest["type"], "; ".join(lsNotes))
    fnLog("MARKDOWN %s: %s" % (os.path.basename(dBest["path"]), sWhy))
    return {"markdown": dBest["markdown"], "path": dBest["path"], "route": dBest["route"], "why": sWhy, "candidates": lCandidates}
