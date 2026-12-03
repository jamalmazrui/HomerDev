"""menuCode: Homer's menu rules, shared by check.py's release gate and recordWalk.py's menu audit (3 December 2026).

Both read an app's menus from its code. Two things they had each missed, and one rule they did not have:

  liveCode(sCode)     the code with the branch a constant turns off removed. DbDo builds part of its Say menu inside
                      "if (bWhatContentOnQuestionMark) { ... } else { ... }" with the constant true; both branches
                      were read, so the menu walk expected Read Headed twice and a Hear Text that is not there.
  hidden(sTail)       true when the statement after an addItem( ends ".Visible = false" -- DbDo's retired Transfer
                      Import -- so the walk does not expect an item the menu never shows; every later step of the
                      File menu had been one item out.
  nameFindings(...)   two rules for names: a command's name has at least two words ("Jump" is "Forward Jump"), and
                      no two items of one menu share a name. A submenu's own caption (Say, Tools) and the Help
                      menu's documents, which name a window as a dialog's title does, are not commands and are left
                      out; aDocumentNames is the kit's KeyMap.aWindowNames.
"""
import re

# WINDOWS' OWN ONE-WORD COMMANDS are left as Windows names them -- New, Open, Save, Print, Cut, Copy, Paste and the
# rest -- since every Windows program uses them and a person knows them already; a two-word rule meets its purpose,
# a name that says what the command does, in them by long use. "Jump" or "Zip" is not among them.
aStandardNames = ["Close", "Copy", "Cut", "Delete", "Exit", "Find", "New", "Open", "Paste", "Print", "Properties", "Redo",
                  "Refresh", "Rename", "Replace", "Save", "Undo"]

aDocumentNames = ["About", "Announcement", "Developer Guide", "Documentation", "Frequently Asked Questions",
                  "History of Changes", "Hotkeys", "License", "ReadMe", "Tutorials", "Tutorials Transcript"]


def matchingBrace(sCode, iOpen):
    """The index of the brace that closes the one at iOpen; -1 when there is none."""
    iDepth = 0
    for iAt in range(iOpen, len(sCode)):
        if sCode[iAt] == "{": iDepth += 1
        elif sCode[iAt] == "}":
            iDepth -= 1
            if iDepth == 0: return iAt
    return -1


def liveCode(sCode):
    """sCode with the branch of each "if (constant)" that never runs taken out."""
    for sName, sValue in re.findall(r"\bconst\s+bool\s+(\w+)\s*=\s*(true|false)\s*;", sCode):
        bTrue = sValue == "true"
        while True:
            oIf = re.search(r"\bif\s*\(\s*(!?)\s*" + re.escape(sName) + r"\s*\)\s*\{", sCode)
            if not oIf: break
            bLive = bTrue != (oIf.group(1) == "!")
            iThenOpen = oIf.end() - 1
            iThenClose = matchingBrace(sCode, iThenOpen)
            if iThenClose < 0: break
            sThen = sCode[iThenOpen + 1:iThenClose]
            sElse, iEnd = "", iThenClose + 1
            oElse = re.match(r"\s*else\s*\{", sCode[iThenClose + 1:])
            if oElse:
                iElseOpen = iThenClose + 1 + oElse.end() - 1
                iElseClose = matchingBrace(sCode, iElseOpen)
                if iElseClose < 0: break
                sElse, iEnd = sCode[iElseOpen + 1:iElseClose], iElseClose + 1
            sCode = sCode[:oIf.start()] + (sThen if bLive else sElse) + sCode[iEnd:]
    return sCode


def hidden(sTail):
    """True when the text after an addItem( call, to its semicolon, sets the item invisible."""
    return bool(re.search(r"\)\s*\.\s*Visible\s*=\s*false", sTail.split(";")[0] if ";" in sTail else sTail))


dKeyNames = {"OemQuotes": "Apostrophe", "OemQuestion": "Slash", "OemPipe": "Backslash", "OemBackslash": "Backslash",
              "Oemtilde": "GraveAccent", "Oemplus": "Equals", "OemMinus": "Dash", "Oemcomma": "Comma", "OemPeriod": "Period",
              "OemSemicolon": "SemiColon", "OemOpenBrackets": "LeftBracket", "OemCloseBrackets": "RightBracket",
              "Return": "Enter", "Right": "RightArrow", "Left": "LeftArrow", "Up": "UpArrow", "Down": "DownArrow",
              "Next": "PageDown", "Prior": "PageUp", "Back": "Backspace"}


def friendlyKeys(sKeys):
    """A Keys expression from C#, such as "Keys.Control | Keys.OemQuotes", as Homer names it: "Control+Apostrophe"."""
    lParts = [s.strip().replace("Keys.", "") for s in re.split(r"\|", sKeys) if s.strip()]
    lMods = [s for s in ("Alt", "Control", "Shift") if s in lParts]
    lMain = [s for s in lParts if s not in ("Alt", "Control", "Shift")]
    lMain = [re.sub(r"^D(\d)$", r"\1", dKeyNames.get(s, s)) for s in lMain]
    return "+".join(lMods + lMain)


def words(sName):
    return re.findall(r"[A-Za-z][A-Za-z0-9']*", sName)


def oneWord(sName):
    """True when a command's name breaks the two-word rule: one word, not one of Windows' own, not a Help document."""
    return len(words(sName)) < 2 and sName not in aDocumentNames and sName not in aStandardNames


def nameFindings(sWhere, lItems):
    """Findings for one menu level: lItems are dicts with "name" and "items" (a submenu's own items)."""
    lFindings = []
    dSeen = {}
    for dItem in lItems:
        sName = dItem["name"].replace("&", "").replace("...", "").strip()
        if not sName: continue
        dSeen.setdefault(sName.lower(), []).append(sName)
        if not dItem.get("items") and oneWord(sName):
            lFindings.append("%s: %s is one word; a command's name has at least two" % (sWhere, sName))
    for sKey, lNames in sorted(dSeen.items()):
        if len(lNames) > 1: lFindings.append("%s: %s appears %d times" % (sWhere, lNames[0], len(lNames)))
    return lFindings
