---
title: "Homer Checklists"
subtitle: "The rules to check before naming, describing, binding, saying, writing or saving"
author: "Jamal Mazrui"
lang: en
---

# Homer Checklists

Homer's rules live in many places: the kit's skills, its guides, its rulings
and the checks a build runs. This page gathers them into short checklists, one
for each decision a developer, or an AI helping one, makes again and again.
Go through the list that fits before the work is delivered, not after a build
refuses it.

The lists follow the order the decisions come up when a command is added:
name it, describe it, give it a key, put it on a menu, decide what it says.
The rest follow the same idea, from dialogs to the files a project saves.

Each rule here is a summary. Where a rule has a fuller home, the list says
where. Where a check in the build enforces a rule, the list names the check,
so a failure points back here.

These are weighed rules, not a formula. Optimize under the constraints; when
two rules pull against each other, say which won, and why, in a comment or
the history.

## Contents

1. [Naming a command](#naming-a-command)
2. [Describing a command](#describing-a-command)
3. [Choosing a key](#choosing-a-key)
4. [Choosing a menu trigger letter](#choosing-a-menu-trigger-letter)
5. [Deciding what a command says](#deciding-what-a-command-says)
6. [Building a dialog](#building-a-dialog)
7. [Writing documentation](#writing-documentation)
8. [Saving a text file: encoding, byte order mark and line endings](#saving-a-text-file-encoding-byte-order-mark-and-line-endings)
9. [Writing a script or a build step](#writing-a-script-or-a-build-step)
10. [Adding a command to every app](#adding-a-command-to-every-app)
11. [Defining a field in a DbDo database](#defining-a-field-in-a-dbdo-database)
12. [Writing a line in a list](#writing-a-line-in-a-list)
13. [Choosing words that reinforce](#choosing-words-that-reinforce)

## Naming a command

- **Use the same name in every Homer app for the same act.** DbDo, EdSharp,
  FileDir and HomerView make one suite. A command that exists in another app
  takes that app's name, key and description, and runs the kit's one piece of
  code for it. Check `data\SuiteCommands.inix` first.
- **Start with a verb, or with Say for a command that only speaks.** Open
  Table, Browse HTML, Say Shown.
- **Make the hotkey's letter the first letter of one of its words.** Never a
  letter from inside a word. If no good name fits the key, change the key or
  the name, not the rule. A check gives no exceptions without a ruling, and an
  exception is never a substitute for a better name (Browse HTML replaced
  Preview Markdown in Web Browser on 30 November 2026 for this reason).
- **Know the documented exceptions:** X for the sound of Export, Z for a
  toggle (sleep) or the status bar (the bottom of the alphabet), V for Invoke
  and Script, K for a link (Control+K, as in Word), Control+Z for Undo, Shift added to a command whose name begins
  Un-. A symbol key is named for its symbol: Shift+5 is Say Percent.
- **Keep it short, with no word that tells nothing.** Hear Text, not Hear
  Plain Text: everything Homer says is plain text already.
- **Prefer parallel names for partner commands.** Browse HTML and Hear Text;
  Read Lean and Read Wide.
- **Use the suite's terms:** record, field, table and marked in DbDo; item and
  marked in FileDir; script, never snippet; marked, never tagged or ticked;
  url in lowercase.
- **A rename keeps the old name findable.** Add `KeyMap.addFormerName(new,
  old)`, so the Alternate Menu still finds it.

## Describing a command

- **One sentence, starting with the command's own verb.** "Say how far
  through the records in view the current one is, and their count."
- **Parallel with its siblings.** Commands of one family share the shape of
  their sentence, so the set reads as one list.
- **Say what it does, and why its key fits when that helps memory.** Nothing
  else: no history, no implementation, no hedging.
- **The same sentence in every app** that has the command, word for word.
- **The fuller hint**, shown by the Key Describer and the guide, may add the
  key's reason and what a second press does, in a sentence or two.
- **Checked by** checkDescriptions in the kit's build.

## Choosing a key

- **Review the whole keymap first.** Read the app's `configs` key file and
  the other suite apps' before proposing a key.
- **Never take a key from Windows, JAWS or NVDA.** The kit's
  `data\KeyOwnership.inix` says which keys they own. Never break a screen
  reader's own key in the host program.
- **Alt+Control is for desktop shortcuts**, except with arrow and other
  navigation keys inside a window.
- **Shift+letter only says or moves.** A command that acts takes another
  modifier.
- **Weigh the modifier.** A command that only speaks prefers Alt; one that
  changes data prefers Control; a pick list may take either. A plain Alt+letter
  should not lead to a box for free typing. When dropping a screen reader's
  modifier, prefer Alt+Shift+letter to Alt+letter, which a browser takes.
- **Add a modifier for the more destructive twin.** Zip on Control+Z; Zip then
  Delete on Control+Shift+Z.
- **Keep families together.** Function-key families (F1 help, F2 edit, F3
  search, F4 pick, F5 refresh, F6 panels, F7 review, F8 selection, F9 readable
  view, F10 menus, F11 version, F12 files or AI); W, L and Y for reading wide,
  lean and yield; Alt from the first record, Control from the current one,
  Shift added for marked only.
- **Follow mainstream conventions where they exist:** Control+P plays media,
  Control+Slash lists keys, Control+Tab moves among an app's windows,
  Control+Shift+I imports and Control+Shift+X exports.
- **Never leave a command menu-only** when it had a key; a lost key is lost
  function. A command with no key is an exception, recorded with its reason.
- **Give one key one job.** No two commands that do the same thing; a second
  key for one command only where a convention calls for it.
- **Checked by** checkKeys (against KeyOwnership.inix and the suite
  manifest), and each app's own pattern audit.

## Choosing a menu trigger letter

- **Use the hotkey's letter** when the command has a letter key.
- **No trigger letter for a key that is not a letter:** a function key, a
  digit, a symbol or Enter.
- **One letter per menu.** The first item to claim a letter keeps it; a later
  item that would repeat it gets none. A keyed command placed first keeps its
  letter rather than lose it to a keyless one.
- **The first letter of a word**, never a letter inside one.
- **OK, Cancel and Close never get one** in a dialog; Yes is Y and No is N.
- **Checked by** checkMenuLetters and the app's pattern audit.

## Deciding what a command says

- **A Say command speaks its word, then the answer, as separate utterances:**
  "Shown", then each column. When the answer already begins with its kind,
  say it once: "12% of 74 records", not "Percent, 12%".
- **Say what the screen reader cannot.** No dialog title or focused control's
  name; the reader says those.
- **Match the noun to the count:** "1 record", "74 records". Zero is a plain
  answer, not an error, and absence is said by saying nothing: no "no related
  records", no "(no look)".
- **Succinct beats complete.** Leave out what few people need; it belongs in
  the log or Developer.md (engine and driver versions left Say Database on 30
  November 2026).
- **Plain text only**, never Markdown or other markup. Long text is read a
  paragraph at a time with the kit's ReadAloud, so Control stops it.
- **Confirm the command ran**, by its name spoken at once when nothing else
  shows it, or by the dialog or control that appears.
- **A second press spells or shows**, through KeyMap.answer; a first press
  reads everything.
- **Progress for a long wait:** say what is happening ("Loading",
  "Downloading"), then the time so far or a percent, never "this can take a
  minute". The kit's SpokenWait does this for a step that cannot report its
  own progress. No "about" before an estimate.
- **What is said is also logged**, through Say, so the log shows what the
  person heard.

## Building a dialog

- **Build it from Lbc.** The order of adding is the tab order.
- **Bands, left to right and top to bottom:** the main input, then its
  button, then choices, then the overall buttons, then OK, Cancel and Help.
- **Name each control in at least two words**, except OK, Cancel, Help and
  Close, with a trigger letter from the start of a word.
- **No accessible name equal to a control's own caption or label**; it would
  be read twice.
- **Control+Enter is OK, Escape is Cancel and F1 is Help from any control**;
  Shift+F1 gives the focused control's one-sentence hint, stored in the app's
  Hints.inix by dialog and control.
- **Fixed choices are buttons; dynamic choices are a pick list**, which opens
  on the item last chosen.
- **A confirmation is Lbc**, which may wrap the Windows message box.
- **Initial focus in a long text box is at its start.**

## Writing documentation

- **Stay in the doc set:** ReadMe, the app's guide, Developer, History,
  Hotkeys, FAQ, Tutorials, License. No stray files beside them; notes for the
  developer go in `notes`.
- **Write at a ninth-grade level** for users: plain words, short sentences,
  technical accuracy kept. Developer and history documents may be more
  technical.
- **Prefer lists to tables**, in parallel form and alphabetical order unless
  another order is clearly more logical.
- **One level-one heading per page.**
- **Links with readable text**, never a bare address, and only to an address
  checked to work.
- **Say "marked", "url" and the app's own terms**, as the commands do.
- **Change the docs with the code:** a renamed command, a new key or a
  changed answer updates the guide, the hotkeys, the tutorials and the history
  in the same delivery.
- **Never name a personal database** in a public document.

## Saving a text file: encoding, byte order mark and line endings

The authoritative list is in the kit's `scripts\fixEncoding.py`, which every
build runs over the project's own files.

- **UTF-8 with a byte order mark and Windows line endings (CRLF)** for the
  project's own text: .cs, .css, .csv, .htm, .inix, .iss, .js, .json, .lua,
  .m3u, .md, .ps1, .py, .spec, .tsv, .txt and .xml.
- **No byte order mark, but CRLF,** for .bat and .cmd files, which Windows'
  command processor would read wrongly with one.
- **No byte order mark** for .gitattributes and .gitignore (git reads a mark
  as part of the first line), for SKILL.md (its front matter must start the
  file) and for version.txt (scripts read it raw).
- **Another program's file keeps its encoding.** A file named in
  KeepEncoding.txt, such as a third-party filter or dictionary, is left
  exactly as it came.
- **A file written for another program follows that program's rule.** Pandoc
  writes .htm without a mark; the build adds it. A file another tool must read
  raw, as a JSON file a web service parses, is written the way that tool
  needs.
- **Reading a file**, detect its encoding with Ude, the detector the kit
  carries, rather than assume.
- **Inix values spanning lines are kept exactly as written**; trimming is the
  reading program's choice.

## Writing a script or a build step

- **Put it inside the cycle:** build, tidy, push or release. No other script
  for the developer to remember, and no arguments needed for the usual job.
- **Repairs go in the build:** a rename, a retired file or a moved folder is
  done and logged by the build, never by a one-off script.
- **Log in detail:** the environment, every setting, every command with its
  exit code, every error, in `logs\<App>-<task>-<date>-<time>.log`. The
  console stays short and friendly.
- **Speak or print progress** at the kit's pace in a long step: every 5 seconds
  for the first half minute, then every 10, then every 30 after two minutes
  (`ProgressPacer`, in C# and Python), with a time estimate when it will take
  more than 10 minutes.
- **Fetch what is needed**, by winget, NuGet or a direct download, comparing
  versions first and fetching only what is newer.
- **Test and learn:** when unsure, build a test with guards into the cycle and
  read the next log, rather than asking for a manual check.
- **Never close a running Homer app** from a build.
- **A .ps1 always comes with a .cmd** that passes its arguments on.

## Adding a command to every app

- **Add it to the suite manifest**, `data\SuiteCommands.inix`, for each app
  that has it, with `shared=` naming the kit method it runs.
- **Write the code once in the kit**, as a SuiteCommands method in Mdi.cs, and
  call it from each app.
- **Use the same name, key, description and answer** in each app, with the
  app's own noun (records in DbDo, items in FileDir).
- **Update each app's key file, guide, history and live test**, and raise each
  app's required kit version.
- **Checked by** checkKeys, which fails when a manifest entry's method is
  missing or an app does not call it.

## Defining a field in a DbDo database

- **Name it with a real word,** never an abbreviation: description, not
  descrip. An abbreviation adds a moment of decoding every time it is heard.
- **Let the declared type name the format:** TEXTLINE for one line, TEXTMEMO
  for plain lines of text, TEXTMARKDOWN for Markdown, TEXTURL for an address,
  and so on, so any program reading the file knows what it holds.
- **Use TEXTMARKDOWN only for long or structured text:** an article, a job
  posting, recipe steps, a list of links. A sentence or two with no headings,
  lists or links is TEXTMEMO.
- **Avoid making Browse HTML and Hear Text ask.** They act at once on a
  record's one Markdown field with text and ask when several have text, so a
  table should seldom have two filled Markdown fields. A choice is allowed but
  avoided.
- **Keep notes as TEXTMARKDOWN.** It is the person's own field, usually empty,
  and an empty field is skipped, so it costs no question.
- **Place it by the data:** a fact most records have gets a field of its own,
  words that vary go in tags one per line, and free-form text goes in notes.
- **Checked by** DbDo's retypeText build step, which warns of a Markdown field
  other than notes that is short and plain.
- **Tell url and image apart.** url is a standard field: the web page most
  about the record, for reading. image is optional: the address of one picture
  of the record, such as a book's cover, in a table only when every record is a
  thing with such a picture. Both are TEXTURL; image is the last data field.
- **Name a picture's field image,** never cover_url, picture, photo or logo,
  and fill it only with a picture its rights allow showing. Never a private
  person's photo in a shared database.
- **Give an image field a sentence saying what the picture shows,** such as
  "The book's cover", so Shift+F1 explains it.
- **Put the words about a picture beside it, not in it.** image stays a plain
  address. Its optional companions come right after it: image_summary
  (TEXTLINE), the one-line alt text, and image_details (TEXTINIX), the long
  description, author, license and source a license asks to be shown, as inix keys.

## Writing a line in a list

Screen reader users work by line: they read the current line and arrow on, and the next key cuts off what is still being said. So a longer line costs nothing, and its end is the place for what is optional, as a screen reader says a control's hint last. Every list item, status line and report line takes one shape, made by `Util.itemLine` in C# and `util.itemLine` in Python:

    Name (detail, detail): description

- **The name first,** exactly as the item is called, so typing its first letter still finds it, and within the first 40 characters where it can be, one pan of a 40-cell braille display.
- **Details in parentheses,** the most useful first, separated by commas, each a few words: a kind, a size, a count, a state, a format, a date. Match the noun to the count. Leave out what the name already says, and leave out a detail that is empty: no empty parentheses and no "(none)".
- **80 characters for the name and its parentheses.** WCAG 1.4.8 caps a line at 80 characters, terminals and PEP 8 keep to 79 or 80, and an 80-cell display shows the whole line at once. Past 80, the last details are dropped whole; the name is never cut.
- **A description after a colon,** a sentence that may run past 80, since it comes last and the next key cuts it off.
- **What the line does not say goes in the Shift+F1 hint,** and the hint does not repeat the line. A hint may be a summary followed by details in Markdown; Shift+F1 says it without the marks, and a second press shows it in a window. A command's details come from its passage in the app's guide, not from text written twice.
- **Examples:** `BlindVibeCoding (not installed, 409 KB, knowledgebase, recommended): A toolbox for building apps with AI by ear`; `Budget.xlsx (Excel workbook, 48 KB)`; `Fiction (heading 2)`; a DbDo value with its column, `Seattle (city)`.

## Choosing words that reinforce

A word the user already knows is easier to remember than a new one, and a fact tied to one already learned is easier to recall. So Homer's words echo each other: each description teaches a name, and each name recalls what it does. When two wordings are equally clear, choose the one that reinforces. Variety for its own sake is a fault here: a new word makes the user wonder whether it means something new.

- **A description echoes the name it describes.** Manage and query data with DbDo; create and edit documents with EdSharp; navigate files and directories with FileDir; browse and view pages with HomerView; convert files in batches with BatCon. The line teaches the name, and the name brings back the line.
- **A command's name returns in its key, its sentence and its answer.** The key's letter starts one of its words; the description starts with its verb; the answer uses the same word, as a marking command answers with how many are marked.
- **One word for one idea, everywhere:** menus, messages, hints, guides, tutorials and announcements. Marked, never tagged or ticked; record in DbDo and item in FileDir, in every place either appears.
- **A known word before a new one.** Prefer a word from Windows, Office, the web or another Homer app. When a new term is needed, build it from known parts, as knowledgebase and trail are, and say what it means where the user first meets it.
- **A group is named for what its members share.** A menu, a setting or a folder takes the word its contents use, so finding one finds the rest.
- **Repeat the key idea where it helps.** A walk's narration, a hint and the guide may say the same thing in the same words; that is reinforcement, not redundancy.
