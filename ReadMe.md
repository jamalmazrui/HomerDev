---
title: "HomerDev ReadMe"
author: "Jamal Mazrui"
---

# HomerDev

HomerDev is the Homer Development Kit: the shared C# classes, Python modules,
build scripts and project templates that every Homer Tools program is built on.
One copy, in one place, so a fix reaches every app.

It is aimed at two readers. A developer who wants to build or change a Homer
app, and an AI asked to write one, which can be told: "use the Homer namespace
in `C:\HomerDev\exec\CSharp` and follow HomerDev.md."

## What HomerDev gives you

- **Conversion between almost any two file formats,** at high quality, chosen after long comparison of the free alternatives, through the .NET Framework or the Python Package Index.
- **The .inix format:** plain, readable text that reads and writes both settings and tables, in place of .csv, .json and other configuration formats in most real uses.
- **Direct speech:** messages sent straight to JAWS or NVDA through their programming interfaces, or through UI Automation, which reaches Narrator too.
- **Dialogs with the same keys everywhere:** every control has its own Alt+letter, Control+Enter presses OK and Escape presses Cancel, wherever the focus is.
- **One folder layout:** each subfolder of a project starts with a different letter -- configs, data, exec, help, logs and the rest -- so first-letter navigation lands where you mean.
- **Ready shapes for accessible apps:** a launch dialog followed by a conversion or other job, and a multiple-document app with a traditional Windows menu bar and submenus, besides command-line tools.
- **An Inno Setup installer** that installs the shared components and keeps track of which need updating later.
- **The same capabilities in C# and Python,** with generally equivalent implementations, so an app can be built in either.
- **Spoken tutorials for every app:** ten short audio walks, each under five minutes, in which a host works with a simulated screen reader voice to teach the app.

## Contents

- [What HomerDev gives you](#what-homerdev-gives-you)
- [Install](#install)
- [Quick start](#quick-start)
- [What is in the kit](#what-is-in-the-kit)
- [Where the documents are](#where-the-documents-are)
- [The other documents](#the-other-documents)


## For AI agents

An AI assistant can use the kit too. AGENTS.md, at the top of the kit, tells any agent what the kit is, where things are, which skill to read for which task, and the rules to follow; CLAUDE.md, GEMINI.md and GitHub Copilot's instructions point to it. In Claude Code, the kit is also a plugin, so its skills and two reviewing agents work in any project: type `/plugin marketplace add JamalMazrui/HomerDev`, then `/plugin install homer-dev@homer-dev-kit`.
## Install

Run `HomerDev_setup.exe` from the kit's latest release. It installs the kit to
`C:\Program Files\HomerDev`, puts the HomerDev dialog on the desktop with the
hotkey Alt+Control+Shift+D, and offers every tool Homer programs use, so one
install sets a computer up for all of them.

Or unzip `HomerDev.zip` into a folder named `HomerDev`, on any drive and at any
depth. If you work at the command line, `C:\HomerDev` keeps the paths short to
type.

You also need, and the kit will tell you if one is missing:

- Windows 10 or later, 64-bit
- the .NET Framework 4.8 Developer Pack
- the Visual Studio Build Tools, free, for the C# compiler
- Python 3, for the kit's own scripts
- Inno Setup 6, to build an installer
- git and the GitHub CLI, to publish

The kit is found by its folder name: the `HomerDev` environment variable, then
any folder above the one you are working in that is the kit or holds a
HomerDev folder, then a HomerDev folder at the top of any drive. So a kit
beside your projects needs no setting, wherever they are.

## Quick start

### 1. Install the kit

Unzip `HomerDev.zip` into a folder named `HomerDev`, such as `C:\HomerDev`
or `D:\Work\HomerDev`. That is the install. Then, in that folder:

    build

It converts every document to HTML with pandoc, fetching pandoc with winget if
this machine does not have it, then checks the kit over and reports anything
wrong. The detail goes to `build.log` beside the script.

Every build script looks for the kit in the `HomerDev` environment variable
first, then in the folder it is run from and every folder above it, then in a
HomerDev folder at the top of any drive.

### 2. Build and run the fruit basket in C#

    cd Templates\samples
    buildFruitBasketCs
    FruitBasketCs

A window opens with a fruit field, an Add button, a basket list and a Delete
button. Type a fruit and press Enter. Arrow through the basket. Press Delete on
one. Press Report to see the whole basket in a window you can read line by line.
Close it and run it again: the basket is still there.

Then try what nothing in that program had to write:

- **Alt+F** reaches the fruit field, **Alt+A** adds, **Alt+D** deletes,
  **Alt+R** reports. One ampersand in a label is the whole mechanism.
- **Control+J** in the basket searches inside the list; **F3** repeats it.
- **Control+C** in the fruit field copies the whole line with nothing selected;
  **Alt+F8** reads the field aloud; **F8** then **Shift+F8** marks a selection in
  two keystrokes instead of holding Shift.
- **F1** opens a Help window listing every field with its explanation.
- **Control+Enter** accepts from anywhere.

All of that comes from Lbc, and the program is about 250 lines including its
comments.

### 3. Build and run the same program in Python

        buildFruitBasketPy
    FruitBasketPy

The first build makes a virtual environment beside the script and installs
PyInstaller and wxPython into it, which takes a few minutes once. What comes out
is one file: `FruitBasketPy.exe`, with Python and every dependency inside it, so
whoever you give it to needs no Python of their own.

### 4. Read the two side by side

This is the part worth the time. Both files carry the same twelve markers:

    ---- BLOCK n: <title> ----

Same numbers, same titles, same function names. Nine decisions are marked
DECISION 1 to DECISION 9 where they occur in each. They are the decisions a
working program has to get right and an AI will not make for you unless you ask
for them. The AI-assisted coding part of `HomerDev.md` is written around them.

### 5. Look at where it put things

    %LOCALAPPDATA%\FruitBasketCs

Six folders, and every one of them starts with a different letter, so you reach
any of them by typing that letter: `configs` holds the settings, `data` a
database, `scripts` your own scripts, `logs` one file per session, `results` what
the program produced, `temp` what a crash left behind. An installed program adds
`exec`, `samples` and `templates` in its own folder under Program Files.

### 6. Look at the log

    %LOCALAPPDATA%\FruitBasketCs\logs

One file per session, named for when it started, holding the environment, every
setting and every error with its stack. Every Homer program writes one, from the
same `Log` class, in the same place. So does every installer.

### 7. Build the third shape, in both languages

    buildFruitBasketMdiCs
    FruitBasketMdiCs
    buildFruitBasketMdiPy
    FruitBasketMdiPy

The same fruit basket as a multiple-document program. Press Control+N for
another basket, F4 to pick between them, Shift+F4 to hear how many are open,
Alt+F10 for every command in one list, and Control+F1 to turn on the key
describer and explore the keys without running anything.

Press Alt+Shift+S for the script list and Alt+Shift+C to change a setting while
the program is running. Both are lists you reach by first letter, which is the
whole point of them.

Homer apps come in three shapes -- a single tool with a command line and a
dialog, a desktop-only program whose dependencies decided that, and a
multiple-document program. They share almost everything; `HomerDev.md` says what
differs.

### 8. Check the whole kit with a compiler

    checkHomerDev

It audits the kit, deletes what previous builds wrote, builds all three samples
from clean, and writes an evidence report. Run it after changing anything in
`exec\CSharp` or `exec\Python`, and before a release. It exists because three releases in a
row shipped a fault that only a compiler could see.

### 9. Gather evidence

    scripts\check --path Templates\samples

Eleven checks run, and an `evidence-<date>.md` appears saying what was verified,
what was not checked, and what remains uncertain. Open it. The third list is the
point: it names what no script can settle, so you know where your own judgement
is still needed.

`accept.inix` beside the source is where you write what "done" means for your
own program -- a name, a command, an expected exit code -- and the checker runs
every one of them.

### 10. Start your own app

    newHomerApp JobDo               a C# app
    newHomerApp JobDo --python      a Python app

That writes `C:\JobDo` with everything a new app needs: a working one-dialog
program, the build script, the installer script, the GitHub bootstrap, the local
AI and screen reader install scripts, `RepoFiles.txt`, `.gitignore`, `self.md`
and `version.txt`. Nothing already in the folder is overwritten.

Two things need your hand, and both are marked CHANGE ME in the installer
script: a fresh AppId, and the desktop hotkey.

### Make an older project a Homer project

    homerize C:\wcag_in_a_book

An older project of yours -- a Python script or C# program with its own GitHub
repository but no Homer build -- gets what build_release needs: a build script,
an installer script, the Homer documents and the lists of what the repository
carries. Its program, its documents and everything it already publishes are
kept. A command-line program is set up as one: no desktop shortcut, no hotkey,
and acceptance checks that ask it for --help. Then run build_release there; when
a step stops, its log says why. `homerize --dry` says what it would do.
build_release itself runs homerize first in a folder with a program and no
build.cmd, so in such a folder build_release alone is enough.

### 11. Build, run and publish

    cd \JobDo
    build
    JobDo
    createJobDoRepo
    release

`createJobDoRepo` makes the GitHub repository and pushes the first commit; after
that `build_release` is how every release goes out: build, tidy, push and
release, stopping at the first step that fails. push runs the project's check
before it stages anything, and release runs it again before it tags. Copy `release.cmd` and
`release.ps1` from `scripts\` into the app folder first, or keep one copy in a
folder on your PATH -- they act on the current directory, so one copy serves
every project.

### Listen instead

The kit's ten spoken walks, in the Homer pattern of ten, are in `help`:
`Tutorial_0_Overview.inix` to `Tutorial_9_Conclusion.inix`. Their audio comes
ready-made in `help\tutorials`, one mp3 a walk, so there is nothing to wait for.
After you change a walk, the kit's build speaks it again, and only that one.

### What gets published, and what does not

`RepoFiles.txt` names what the repository carries, and `tidy --gitignore`
turns that into a `.gitignore` that ignores everything else. A file dropped into
the folder is invisible to git until somebody names it. `self.md`, the project's
own notebook, is in the never-pushed list and stays on your machine.

## What is in the kit

- `exec\CSharp\` -- seventeen modules in the `Homer` namespace: Elevate
  (permission and updates), Inix (settings and tables), inixVert, KeyMap,
  KeyName, Lbc (dialogs), Log (the session log), Macro (recorded commands), Mdi (multiple-document
  frames), Media, MediaPlayer, Mpv, Ollama (local AI), Paths (the folder
  layout), Say (speech), Util and Web.
- `exec\Python\` -- the same toolbox for Python and NVDA add-ons: inix, lbc, log,
  paths, say, util and web, each a module imported by its own name, with the
  same names and the same behaviour.
- `Templates\` -- the files a new app starts from.
- `scripts\` -- check, push, release, tidy, buildTutorials and
  release. No editing needed; they work out the app name from the folder, and
  any of them can be run from a shared tools folder.
- `Templates\samples\` -- four fruit basket programs: the single dialog in C# and in
  Python, and the multiple-document version in C# and in Python. Each pair is
  the same program in two languages, written block for block. The teaching
  material.
- `help\` -- every document, and the tutorial scripts.

`HomerDev.md` lists every file in the kit with one line saying why it is there.

## Where the documents are

`ReadMe` and `License` are here at the top. Everything else is in `help`:

- `HomerDev.md` -- the guide: the classes, the conventions, the three shapes of
  Homer app, the folder layout, the evidence checks, and a list of every file in
  the kit with a line saying why it is there
- `Tutorials.md` -- nine worked scenarios, and the audio tutorial playlist
- `Developer.md` -- how to rebuild or change the kit
- `HomerDev_update.md` -- the briefing for bringing another Homer app up to
  the current kit: the contract, the lessons, the migration steps, and what
  DbDo and EdSharp each still need
- `History.md` -- what changed in each version, and why
- `Hotkeys.md` -- every key three ways
- `FAQ.md` -- the questions people ask, including why Windows only
- `Announce.md` -- three ready-to-post announcements, already the right length
- `Tutorial_0_Overview.inix` to `Tutorial_9_Conclusion.inix` -- the ten spoken walks, with their audio in `tutorials`

## The other documents

- `HomerDev.md` -- the complete guide: the four kinds of Homer resource (app, collection, kit and page), the `.inix` format, AI-assisted coding
  and how to teach with the samples, Camel Type, direct speech across screen
  readers, Lbc and the standard dialogs, the launch app conventions, keys,
  scripts and logs, and the installer.
- `Developer.md` -- how to change the kit itself and how a fix reaches the apps.
- `Hotkeys.md` -- the keys every Homer dialog and text box gives you.
- `History.md` -- what changed, and when.
- `License.md` -- MIT.

For resources beyond the kit on building apps with AI as a blind screen reader
user, HomerDev among them, see
[Blind Vibe Coding: Building Apps Nonvisually with AI](https://jamalmazrui.github.io/BlindVibeCoding/).
The kit's `post` script and homer-page skill publish a page like it.
