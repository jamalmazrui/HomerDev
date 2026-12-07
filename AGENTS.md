# AGENTS.md -- the Homer Development Kit, for AI agents

HomerDev is a development kit for building Windows programs, documents, books, databases, installers and spoken tutorials for people who use screen readers. It holds shared code in C# and Python, templates, build and release scripts, checks, and twenty-four skills that state its conventions. Its programs are used with a keyboard and a screen reader -- JAWS, NVDA or Narrator -- so every rule serves one aim: the person hears each thing once, in the order they meet it, and can reach any command by a key they can guess.

This file is for any AI agent asked to use the kit. Read it first; then read the skill that matches the task before writing anything.

## The rules that matter most

Learned from an app built from the kit by another AI that had only these documents (ChatGPT's BatCon, 19 October 2026).

- **Use the kit; never copy it.** A project builds against the installed kit, wherever `scripts\kind --kit` finds it. Never put a copy of the kit, or of its folders, inside a project: the copy drifts, its changes never reach the other apps, and it hides the project from the checks that compare it with the kit. The shared check fails a project that holds one.
- **When the kit itself needs a change, change the kit.** Make the change in HomerDev, raise the kit's version.txt and its History, and deliver HomerDev.zip beside the app's zip, both in files.zip; raise the app's `kitNeeded` to the new kit version. Working without the kit on the machine, describe the change for its owner rather than copying the kit.
- **To make an app, read homer-new-app first.** It says what `newHomerApp` writes and, when it cannot be run, what to write by hand: the starter source, Elevate, the installer, the documents and the ten tutorial walks.
- **Before writing code, ask whether the kit already does it.** Conversions, settings, speech, logging, updates, dialogs and the suite's shared commands all have shared classes; homer-new-app has the table. Re-writing one of them is the most common way an app drifts from the suite.
- **The kit's C# is C# 5.** Every app's build prefers the Roslyn compiler, but exec\\CSharp is written so the .NET Framework's own compiler, which knows C# 5 only, also builds it -- no out var, patterns, expression bodies, string interpolation, nameof or ?. -- and the kit's build fails on any. An app's own code may use what its compiler allows.
- **One conversion technique.** Converting between any two formats is done one way in every Homer app: `Conversion.convert` in C#, `conversion.convert` in Python, both reading `exec\conversions.inix`. An app never converts any other way, never calls Pandoc, Office or a converter itself, and never keeps a private converter; when a conversion is missing or poor, it is added to or improved in the kit, so every app gains it at once.
- **No new top-level folders.** The Homer tree is fixed (configs, data, exec, help, logs, notes, results, scripts, templates); anything else needs the owner's approval, and the shared check warns about it.
- **Command-line switches** are lowercase words, documented as `/switch`; a program accepts `/switch`, `-switch` and `--switch` alike, in any case. homer-code has the rule.

## Using the kit from another project

- **Finding the kit.** The `HomerDev` environment variable names its folder; HomerDev_setup.exe installs it to `C:\Program Files\HomerDev`, and developers often keep it at `C:\HomerDev`. `scripts\kind --kit` prints the folder it finds. Read files there directly; do not ask the person where the kit is.
- **Connected once.** `scripts\connectAI`, which HomerDev's setup runs, puts a pointer to the kit in the personal instruction file of Claude Code, Codex, GitHub Copilot and Gemini CLI or Antigravity, and links the kit's skills into each tool's personal skills folder, Grok Build's included. It always fills `%USERPROFILE%\.agents\skills`, the shared folder of the Agent Skills standard that most other agents read. When the person mentions Homer or HomerDev, read this file, then the matching skill.
- **On the web.** The [Homer Skills page](https://JamalMazrui.github.io/HomerSkills/) lists every skill with a zip to upload to Claude or ChatGPT, one zip of them all, an Agent Skills discovery index at `.well-known/agent-skills/index.json` and an llms.txt. `scripts\skillsPage` makes it from the skills, and MyPages' post runs it before each post.

- **Claude Code, as a plugin.** `/plugin marketplace add JamalMazrui/HomerDev`, then `/plugin install homer-dev@homer-dev-kit`. The skills and the two subagents then work in any project, named `homer-dev:<skill>`.
- **Any agent, from the installer or the repository.** Run HomerDev_setup.exe from the latest release, or download `https://github.com/JamalMazrui/HomerDev/archive/main.zip` (HomerDev-main.zip) and unzip it to `C:\HomerDev`; Homer apps build against that folder and never need it once installed. `newHomerApp` starts an app; `updateAppBuilds` refreshes the kit's scripts in every app.
- **Only some parts.** Every skill, shared class and template stands on its own and may be used alone; each skill's SKILL.md names the files it relies on.

## Where things are

- `exec/CSharp/` and `exec/Python/` -- the shared code: Lbc dialogs, Say (speech through any screen reader), Log, Inix settings, Elevate (updates), the Homer Player, Mdi windows, Paths, Web, Ollama.
- `Templates/` -- a new app's starting files: source, build script, installer (`_APP__setup.iss` with `HomerComponents.iss`), acceptance checks, and the ten tutorial walks.
- `scripts/` -- the build, check, tidy, push, release, conversion, tutorial and book tools every app shares.
- `help/` -- the kit's documents: `HomerDev.md` (the guide), `Checklists.md` (the rules to go through before naming, describing or binding a command, choosing a menu letter, deciding what it says, or saving a text file), `Developer.md`, `FinishPage.md`, `Logging.md`, `Inix.md`, `BookPattern.md`, the Camel Type guides, `Hotkeys.md`, `History.md`.
- `.claude/skills/` -- the skills, one folder each, a `SKILL.md` with its rules and often `references/` and `scripts/`.
- `.claude/agents/` -- the subagents.

## Skills: which to read for which task

Each skill holds the rules for one kind of work. Claude loads a skill by its description; other agents should open the matching SKILL.md before the task. When a task spans several, read each.

- **app-help-guide** -- build a screen-reader-friendly help guide for a product from the publisher's own help pages. `.claude/skills/app-help-guide/SKILL.md`
- **blind-creators** -- add, verify or remove a person or work in the Blind Authors, Developers, Presenters, Creators, Apps, Books or Skills directories, rebuild BlindCreations.db, or screen a newsletter issue for candidates. `.claude/skills/blind-creators/SKILL.md`
- **convention-database** -- build a DbDo database of any organization's convention or conference from its agenda: sessions, rooms, speakers and sponsors, linked. `.claude/skills/convention-database/SKILL.md`
- **convention-walking-guide** -- research and write a convention walking guide for blind white cane and guide dog users, organized by the tasks a traveler sets out to do, with a separate organizer worksheet; two 2026 Virginia conventions are its worked examples. `.claude/skills/convention-walking-guide/SKILL.md`
- **readable-text** -- edit machine text -- captions, transcripts, OCR output, hard-wrapped or escaped text -- into readable, faithful prose, marking doubt rather than guessing and saying where the words came from. `.claude/skills/readable-text/SKILL.md`
- **homer-books** -- build, audit and publish Kindle books with the kit's book tools. `.claude/skills/homer-books/SKILL.md`
- **homer-build-release** -- run or troubleshoot build, tidy, push and release, with the checks inside them, and read their logs. `.claude/skills/homer-build-release/SKILL.md`
- **homer-code** -- write or review code in Camel Type with the kit's shared classes. `.claude/skills/homer-code/SKILL.md`
- **homer-convert** -- convert between any two types through the kit's one Conversion: documents, tables, media and records such as contact cards and calendars. `.claude/skills/homer-convert/SKILL.md`
- **homer-db** -- design or check a SQLite database the way DbDo opens it. `.claude/skills/homer-db/SKILL.md`
- **homer-library-source** -- add a book library, such as Apple Books, to bookFido, or a source to any harvester. `.claude/skills/homer-library-source/SKILL.md`
- **homer-docs** -- write or review an app's documents at a ninth-grade reading level. `.claude/skills/homer-docs/SKILL.md`
- **homer-elevate** -- add or fix F11, Elevate Version, the update check. `.claude/skills/homer-elevate/SKILL.md`
- **homer-installer** -- write or fix an Inno Setup installer and its finish page. `.claude/skills/homer-installer/SKILL.md`
- **homer-launch-dialog** -- build or check the one dialog, command line and Results box of a launch app such as 2htm or BatCon. `.claude/skills/homer-launch-dialog/SKILL.md`
- **homer-quality** -- check any document for accessibility and quality by extCheck's rules and the kit's finishing checks, and say what to fix. `.claude/skills/homer-quality/SKILL.md`
- **homer-gui-test** -- test a running app the way a screen reader user meets it: uiCheck reads the accessibility tree, recordWalk records what the screen reader said for each step, whoOpens finds a stray open-with prompt's source. `.claude/skills/homer-gui-test/SKILL.md`
- **homer-migrate** -- bring an existing app onto the kit, or audit one that has drifted. `.claude/skills/homer-migrate/SKILL.md`
- **homer-new-app** -- start a new app from the kit's templates. `.claude/skills/homer-new-app/SKILL.md`
- **homer-page** -- publish a document as an accessible GitHub Page. `.claude/skills/homer-page/SKILL.md`
- **homer-screen-reader** -- write or install JAWS scripts and NVDA add-ons. `.claude/skills/homer-screen-reader/SKILL.md`
- **homer-tutorial** -- write or check the spoken walkthroughs, where a host works and a screen reader answers. `.claude/skills/homer-tutorial/SKILL.md`
- **homer-ui** -- design dialogs, menus, keys and speech for screen reader users. `.claude/skills/homer-ui/SKILL.md`
- **podcast-directory** -- build a screen-reader-friendly directory of a podcast from its RSS feed. `.claude/skills/podcast-directory/SKILL.md`

## Subagents

Each works in its own context and returns a short report, so a long, read-heavy review does not crowd the main conversation. Claude Code runs them by name; another agent can follow the same procedure from the file.

- **homer-auditor** -- audits one or more projects against the kit -- installer pattern, tutorials, encoding, checks -- and reports every departure without changing anything. `.claude/agents/homer-auditor.md`
- **homer-listener** -- reads tutorial walks as a screen reader user hears them, against the app's real announcements, and reports every reader line a screen reader would not actually say. `.claude/agents/homer-listener.md`

## Rules every agent follows

- **Camel Type** for code: Hungarian prefixes (`sPath`, `bFound`, `lsFiles`), lower camel case, one statement per line, declarations alphabetical. The homer-code skill has it all.
- **The Homer encoding**: UTF-8 with a byte order mark and CRLF line endings, except the files `KeepEncoding.txt` lists, `.cmd` and `.bat` files, `version.txt` and `SKILL.md`.
- **Detailed logs** from every script and build: environment, settings, every command with its exit code, every error. The console stays brief.
- **Screen reader agnostic**: no screen reader's own vocabulary in an app's speech or documents; a tutorial names no screen reader.
- **The cycle**: in `C:\<App>`, `build_release` runs build, then `scripts\tidy`, `scripts\push` and `scripts\release`, stopping at the first that fails; push runs the project's check before it stages anything, and release again before it tags, so nothing broken is pushed. The kit's build writes it into every project from `scripts\build_release.cmd`. A fix must work through those steps; repairs to a machine's state go in the build, never in a separate script for the person to run.
- **Checks decide**: `build.py check` for the kit, `scripts\check.py` in an app (which includes the installer pattern), `scripts\checkTutorial.py` for walks. A change is done when they pass.
- **Deliver whole files**, as the project's zip, never as editing instructions.
