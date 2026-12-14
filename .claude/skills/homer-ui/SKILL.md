---
name: homer-ui
description: "Designs and reviews the user interface of a Homer Tools app for screen reader users: Lbc dialogs and their focus order, labels, accessible names and access letters, menus and trigger letters, hotkeys and key names, function-key families, speech through JAWS and NVDA, and the choice between a single dialog, a command line and a multiple-document (MDI) app. Use when building or changing a dialog, menu or key binding, choosing a hotkey, deciding what the app should speak, or reviewing a Homer app's interface for accessibility."
license: MIT
metadata:
  author: Jamal Mazrui
  group: Building Apps
  short-description: "Design dialogs, menus, keys and speech for screen readers"
  source: https://github.com/JamalMazrui/HomerDev
---

# Homer user interface

A Homer app is used with a keyboard and a screen reader. Every rule below
serves one aim: the person hears each thing once, in the order they meet it,
and can reach any command by a key they can guess.

**The suite's promise.** DbDo, EdSharp, FileDir and HomerView make one Homer
Suite, and its selling point is a comprehensive, consistent and coherent
keyboard interface: whether a person is creating documents with EdSharp,
navigating folders with FileDir, managing data with DbDo or viewing content
with HomerView, every command has a key (comprehensive), the same command has
the same name, key and description everywhere (consistent), and a key's letter
and family say what it does (coherent). Judge every new key, name, description
and spoken answer against all four apps, not one. The kit's checks enforce what
they can: SuiteCatalog.inix for shared commands, checkMenuLetters, checkKeys and
KeyOwnership.inix for reserved keys, checkDescriptions for wording, jawsKeys'
audit for JAWS key maps, and the live tests in each app's scripts\tests for what
a person actually hears.

**HomerView is the exception, by Jamal's ruling (7 December 2026).** It is a
layer on a web browser, so some suite keys belong to the browser there (F12 is
the browser's developer tools). Optimizing the suite's keys does not bend to
HomerView: DbDo, EdSharp and FileDir choose the best key for the suite, and
HomerView reaches the same command with the screen reader's key added as a
prefix (NVDA+F12, JAWS+F12, Insert+F12) wherever the plain key is the
browser's. Keep its names and descriptions the same as the other apps'.
**Before delivering, go through the kit's checklists** in `help\Checklists.md`: naming a command, describing it, choosing its key and menu letter, deciding what it says, building a dialog, writing documentation, saving a text file, and adding a command to every app. They gather the rules below and in the other Homer skills into one list per decision.

## Dialogs (Lbc)

- **Build every dialog from Lbc**, never a designer. **Add order is focus
  order**: the order of the `add` calls is the tab order and the reading
  order. When it is wrong, fix the calls or Lbc, never with TabIndex in the app.
- **A label comes just before its field**; that names the field. Never set an
  accessible name equal to a control's caption or the label before it (the
  reader would say it twice). Only a control with no visible text gets one.
- **Access letters** come from `&` in a caption or the preceding label, first
  letter of a word, no extra code. **One trigger letter per menu or dialog**:
  the first item to claim a letter keeps it; a later one gets none.
- **Fixed choices are buttons; dynamic choices are a list.** When a dialog's
  whole job is a choice among options built into the program, such as a
  filter action, a chart type or a settings category, show them as buttons
  with `runWithButtons`, and Cancel. Each button's letter begins one of its
  words, the first to claim a letter keeps it, H stays free for Help, and
  OK and Cancel get none. A pick list is for choices that come from the data
  or the session: columns, tables, open windows, recent files. A choice that
  is one field among several in a form stays a list or combo box there.
- **The words on screen are the spoken words.** A control's name comes from
  its caption or the label before it, so what a screen reader says and what a
  voice-control user says (Windows Voice Access, Dragon) are the words shown.
- **Initial focus in a multi-line text box is at its start.**
- **Save a setting as soon as the person answers**, not at exit.
- **A field earns its line**: leave out empty values, a program's word for
  empty, and facts about a file rather than its content.
- Dialog-wide keys come with Lbc: Control+Enter accepts from anywhere, Escape
  cancels, F1 is Help (ending with the version, see homer-elevate), F7 lists
  the controls.
- **A launch app's dialog is the kit's LaunchDialog**, never built by hand:
  its bands, letters, Results box and switches are in homer-launch-dialog.
- **A field inside a band has its label inside the band, just before it**;
  Lbc does this, which is what lets Insert+Tab name the field.

## Menus

Long, flat menus: arrowing is cheaper for a screen reader user than opening a
submenu. A submenu is at most one level deep, only to gather rarely used
items or to open a fresh set of trigger letters. A menu item's trigger letter
is its hotkey's letter when it has one.

## Keys

- **A hotkey's letter is the first letter of a word of its command name**,
  never mid-word; better no key than a mid-word one. Rare exceptions with a
  strong association: X for Export, Z for toggles (sleep), Shift+Z for Say
  Status (Z at the bottom, like the status bar). Explain an exception in the
  docs.
- **A one-key command works only where it belongs.** A command on a single
  printable key (Question Mark in FileDir's file list) acts only while its
  list or field has focus, never across the app, so typing elsewhere never
  sets it off (WCAG 2.1.4).
- **Alt+Control is for Windows desktop shortcuts**, never an app binding,
  function keys included. Two exceptions: the app's own desktop shortcut
  (Alt+Control+D opens DbDo), and Alt+Control with navigation keys to move
  within a window.
- **Drop the screen reader modifier** where nothing conflicts (Windows,
  Chromium, JAWS, NVDA), preferring Alt+Shift+letter to Alt+letter, since
  Chromium fires a page's access keys on Alt+letter. Keep one key on JAWS and
  NVDA where possible.
- **Do not fight Windows' selection and navigation keys.** In Homer apps:
  Shift+Home/End mark to the top or bottom, Alt+Shift+Home/End reverse that,
  Control+Home/End go to the first or last item, Control+Up/Down step through
  marked items, Control+PageUp/PageDown move between tables or windows,
  Backspace goes up a level, Alt+Left/Right go back and forward.
- **Keep a list's own keys unless a Homer goal needs them** (22 November
  2026). Overriding a key that a Windows list view or list box already
  answers -- Space, and Space with a modifier, above all -- needs a strong
  reason: a Homer aim that no other key meets. Space toggles the mark, the
  meaning Space has in a Windows list with check boxes, and a Space typed
  within a second of a letter still goes on to the list's type-ahead search.
  Control+Space toggles the mark too, the meaning it has in a multi-select
  list (toggle the focused item). Shift+Space says the marked items. Alt+Space
  is Windows' window menu and is never bound; Alt+Shift+Space and
  Control+Shift+Space stay free.
- **Function-key families**: F1 help (F1 guide, Shift+F1 what this does,
  Control+Shift+F1 history, Alt+F1 About, Control+F1 key describer); F2 edit or rename; F3 search and repeat; F4
  pick, say or close windows; F5 refresh; F6 panel focus (Control+Tab and
  Control+Shift+Tab move among the app's windows, called "<App> windows");
  F7 spell check or review; F8 selection, copy all, say all; F9 readable view;
  F10 menus (Shift+F10 context, Alt+F10 alternate); F11 version and elevation;
  F12 open or close files, or AI.
- **Shift+F1 on an item of a list says one sentence about that item**, to
  help decide whether to choose it (kit 1.436.0): a view's or table's
  description, a value's count, a folder's contents. Give a pick list a
  describer (`LbcHints.setItemDescriber`, or the `fHint` argument of `pick`,
  `listDialog` and `pickValue`); an app may describe every list's items in one
  place with `LbcHints.appItemDescriber`, and its windows in Current Windows
  with `Mdi.windowHint`. A path to a file or folder that exists, and a drive
  letter, is described with no code at all, and so is a `pick` list whose names
  stand for paths. Use the kit's describers before writing one:
  `LbcHints.valuesHint` (names standing for paths), `LbcHints.verbHint` (a
  file's context-menu actions), `LbcHints.sendToHint` and
  `Conversion.targetHint` (what a format makes). Every app with pick lists
  carries a live test, `scripts\tests\itemHints.inix`, that presses Shift+F1
  in one of them.
- **The grave accent key is speech**, where an app has speech commands: Alt
  and Alt+Shift for louder and softer, Control and Control+Shift for faster and
  slower, the screen reader key plus Grave for punctuation.
- **The more destructive of two similar commands takes the extra modifier**
  (22 November 2026, a guideline weighed among the others, not a strict
  rule). Where two commands do nearly the same thing and one also removes,
  overwrites or discards something, the safer one takes the plainer key and
  the destructive one adds a modifier, usually Shift: Zip on Control+Z and
  Zip then Delete on Control+Shift+Z; Delete Record with a question on
  Control+D and without one on Control+Shift+D. It gives way to Windows'
  own conventions (Shift+Delete deletes for good; Control+Shift+Z is Redo
  where there is an Undo) and to the suite's shared keys.
- **Key names** are written as JAWS writes them: modifiers in alphabetical
  order (Alt, Control, Shift, Windows), "Control" spelled out, the reader key
  as "JAWS" or "NVDA". Convert with KeyName, never a table of one's own.
- **One command table (KeyMap)** feeds the menus, the key describer and the
  hotkey list, so they cannot disagree.

- **Batch or single: Marked or Current** (22 November 2026, one pattern). A
  command that can act on several items or on one -- copy, mail, delete,
  open, play, convert -- asks the kit's Marked or Current question
  (LbcAsk.markedOrCurrent; FileDir's list_Helper, DbDo's scopePositions)
  whenever marked items are in view, unless the one marked item is the
  current one. Enter takes the marked ones; C takes the current one. Commands
  whose unit is the whole view (Export, Copy Grid, Read Wide) or one cell do
  not ask, and Say and Read commands never ask: their Marked forms are keys of
  their own.

## Windows and titles

- **No version in a title** (22 November 2026). A screen reader says a
  window's or dialog's title every time it gains the focus, so a version
  number there is noise. State the version once, succinctly, in the documents,
  the help screen or About, and Elevate Version (F11). check's "version in
  title" step fails a title that names it.

## Speech

- **Do not repeat what the screen reader says**: no speech for a dialog's
  title or a focused control's name. Speak only what the reader cannot know.
- **Report only what happened this session**, and match the noun to the count
  ("1 file"); zero is an answer, not an error.
- **Words that reinforce** (kit 1.469.1): a command's key letter, its
  description, its answer and its hint reuse its name's own words, and an
  app's one-line summary echoes the app's name, so each teaches the other.
  See Checklists: Choosing words that reinforce.
- **One line per item: Name (details): description** (kit 1.469.0). The name
  first, then the most useful details in parentheses, then any sentence after a
  colon. Name and parentheses within 80 characters (WCAG 1.4.8, an 80-cell
  braille line), the name within the first 40; details past 80 are dropped from
  the end. `Util.itemLine` makes it; help\Checklists.md has the rule.
- **Speak the parts of a grouped announcement as separate utterances**
  (`Say.sayParts`), with no added pauses: column, row position and value as
  three.

## Checking a control

Every control a person can reach exposes four things through UI Automation,
which is what JAWS, NVDA and Narrator read: its **name** (from its caption or
the label before it), its **role** (button, edit, list ...), its **value**
where it has one, and its **state** (checked, expanded, unavailable ...); and
it can be reached and used from the keyboard alone. What each Lbc control
exposes, and how to look at the tree with Accessibility Insights for Windows,
is in [references/uia.md](references/uia.md). A check confirms the tree; a
pass with JAWS and with NVDA confirms what the person hears.

## Shapes of app

A single tool (a command line and one dialog, the same settings in both), a
multiple-document app (DbDo, EdSharp, FileDir: one instance, opened or brought
forward by its desktop shortcut), or an NVDA add-on. The kit's guide explains
each in [references/ui-guide.md](references/ui-guide.md), with Lbc's calls,
Say's routes to each screen reader, and KeyName's conversions; it is taken
from the kit's HomerDev.md at each build.

Lists in the interface and in documents are in lowercase alphabetical order
unless another order is clearly more logical.
