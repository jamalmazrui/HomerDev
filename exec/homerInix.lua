--[[ homerInix.lua -- a Pandoc Lua filter: a fenced block of Homer inix records becomes a table.

WHY (kit 1.469.0, 13 December 2026). Jamal's rule: Pandoc's document model is Homer's common schema, extended only in
ways Pandoc itself supports, and through Pandoc's official interfaces wherever possible. Homer lets any Markdown file
hold a table as records in a fenced block whose info string is inix, one [section] per row and name = value pairs for
its cells. Until now only the kit's own pre-processor (InixTable.expandMarkdownText in Inix.cs, expandMarkdownText in
conversion.py) understood it, so a person running Pandoc alone got a code block. This filter teaches Pandoc the same
rule through its Lua filter interface, so

    pandoc -L homerInix.lua report.md -o report.docx

makes the same table the kit makes. The kit passes it to every Pandoc run it starts; a file the pre-processor has
already expanded has no inix block left, so the two never both act.

THE RULE, as the pre-processor's:
  - a CodeBlock whose classes are exactly inix holds the records;
  - [Section] starts a record; [] or [RecordN] numbers it; [;...] is skipped; ; and # start comments;
  - name = value; a value of ` or """ or { opens a fenced value closed by the same token (} for {), and an empty value
    runs on until a line that is a section, a name = value or a comment;
  - a value in double quotes loses them;
  - [Global] beside records may set caption, and fields, the columns to show in order;
  - the columns are every name in the order first met, the first value of a name in a record wins, case aside;
  - each cell is read as Markdown, so a link or emphasis in a value works as it does in the pre-processor's table.
]]

local function trim(s)
  return (s:gsub("^%s+", ""):gsub("%s+$", ""))
end

local function isPairLine(sLine)
  local iEq = sLine:find("=", 1, true)
  return iEq ~= nil and iEq > 1
end

local function endsPlainValue(sLine)
  local sTrim = trim(sLine)
  if sTrim:sub(1, 1) == "[" and sTrim:sub(-1) == "]" then return true end
  if sTrim:sub(1, 1) == ";" then return true end
  return isPairLine(sLine) and not sTrim:match("^#")
end

local function parseRecords(sText)
  local lsLines = {}
  for sLine in (sText .. "\n"):gmatch("(.-)\r?\n") do lsLines[#lsLines + 1] = sLine end
  local lSections = { { sName = "Global", lPairs = {} } }
  local bSkip, iRecord, i = false, 0, 1
  while i <= #lsLines do
    local sLine = lsLines[i]
    local sTrim = trim(sLine)
    if sTrim:sub(1, 1) == "[" and sTrim:sub(-1) == "]" and #sTrim >= 2 then
      local sInner = trim(sTrim:sub(2, -2))
      bSkip = sInner:sub(1, 1) == ";"
      if not bSkip then
        if sInner == "" then iRecord = iRecord + 1; sInner = "Record" .. iRecord
        elseif sInner:lower():match("^record") then iRecord = iRecord + 1 end
        lSections[#lSections + 1] = { sName = sInner, lPairs = {} }
      end
      i = i + 1
    elseif bSkip or sTrim == "" or sTrim:sub(1, 1) == ";" or sTrim:sub(1, 1) == "#" or not isPairLine(sLine) then
      i = i + 1
    else
      local iEq = sLine:find("=", 1, true)
      local sKey, sValue = trim(sLine:sub(1, iEq - 1)), trim(sLine:sub(iEq + 1))
      i = i + 1
      if sValue == "`" or sValue == '"""' or sValue == "{" then
        local sClose = sValue == "{" and "}" or sValue
        local lsBody = {}
        while i <= #lsLines and trim(lsLines[i]) ~= sClose do lsBody[#lsBody + 1] = lsLines[i]; i = i + 1 end
        i = i + 1
        sValue = table.concat(lsBody, "\n")
      elseif sValue == "" then
        local lsBody = {}
        while i <= #lsLines and not endsPlainValue(lsLines[i]) do lsBody[#lsBody + 1] = lsLines[i]; i = i + 1 end
        while #lsBody > 0 and trim(lsBody[#lsBody]) == "" do lsBody[#lsBody] = nil end
        sValue = table.concat(lsBody, "\n")
      elseif #sValue >= 2 and sValue:sub(1, 1) == '"' and sValue:sub(-1) == '"' then
        sValue = sValue:sub(2, -2)
      end
      local lPairs = lSections[#lSections].lPairs
      lPairs[#lPairs + 1] = { sKey = sKey, sValue = sValue }
    end
  end
  local lKept = {}
  for _, oSection in ipairs(lSections) do if #oSection.lPairs > 0 then lKept[#lKept + 1] = oSection end end
  return lKept
end

local function cellBlocks(sValue)
  if sValue == nil or sValue == "" then return {} end
  local lBlocks = pandoc.read(sValue, "markdown").blocks
  if #lBlocks == 1 and lBlocks[1].t == "Para" then return { pandoc.Plain(lBlocks[1].content) } end
  return lBlocks
end

function CodeBlock(oBlock)
  if #oBlock.classes ~= 1 or oBlock.classes[1]:lower() ~= "inix" then return nil end
  local lSections = parseRecords(oBlock.text)
  local sCaption, lsWanted, lsFields, dSeen, ldRows = "", nil, {}, {}, {}
  for _, oSection in ipairs(lSections) do
    if oSection.sName:lower() == "global" and #lSections > 1 then
      for _, oPair in ipairs(oSection.lPairs) do
        if oPair.sKey:lower() == "caption" then sCaption = oPair.sValue end
        if oPair.sKey:lower() == "fields" then
          lsWanted = {}
          for sField in oPair.sValue:gmatch("[^,\n]+") do if trim(sField) ~= "" then lsWanted[#lsWanted + 1] = trim(sField) end end
        end
      end
    else
      local dRow = {}
      for _, oPair in ipairs(oSection.lPairs) do
        local sLower = oPair.sKey:lower()
        if dRow[sLower] == nil then dRow[sLower] = oPair.sValue end
        if not dSeen[sLower] then dSeen[sLower] = true; lsFields[#lsFields + 1] = oPair.sKey end
      end
      ldRows[#ldRows + 1] = dRow
    end
  end
  if lsWanted then
    local lsOrdered = {}
    for _, sField in ipairs(lsWanted) do if dSeen[sField:lower()] then lsOrdered[#lsOrdered + 1] = sField end end
    if #lsOrdered > 0 then lsFields = lsOrdered end
  end
  if #lsFields == 0 then return {} end
  local lHeaders, lAligns, lWidths, lRows = {}, {}, {}, {}
  for _, sField in ipairs(lsFields) do
    lHeaders[#lHeaders + 1] = cellBlocks(sField)
    lAligns[#lAligns + 1] = pandoc.AlignDefault
    lWidths[#lWidths + 1] = 0
  end
  for _, dRow in ipairs(ldRows) do
    local lCells = {}
    for _, sField in ipairs(lsFields) do lCells[#lCells + 1] = cellBlocks(dRow[sField:lower()] or "") end
    lRows[#lRows + 1] = lCells
  end
  local lCaption = sCaption ~= "" and pandoc.read(sCaption, "markdown").blocks[1].content or {}
  local oSimple = pandoc.SimpleTable(lCaption, lAligns, lWidths, lHeaders, lRows)
  return pandoc.utils.from_simple_table(oSimple)
end
