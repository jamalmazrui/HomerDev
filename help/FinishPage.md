# The finish page: what is marked and why

Every Homer installer ends with a list of checkboxes. This says what each kind
of box is called and whether it starts marked, so that pressing Enter does the
right thing without reading the list.

## The rule

- **Install** a component or model that is missing — **marked**
- **Update** a component whose newer version exists — **marked**
- **Reinstall** something already current — **unmarked**
- **Launch** the app — **marked**
- **JAWS scripts** and the **NVDA add-on** are components like any other,
  with a box each: Install or Update **marked**, Reinstall **unmarked**
- **Open documentation** (the guide, the ReadMe) — **unmarked**

So Enter installs everything missing, updates everything stale, puts the
screen-reader scripts in place, and starts the app. It reinstalls nothing that
is already current, and it does not open a browser window on top of the app.

## Why the marks are the point

The label alone is not enough. A person arrowing down a finish page should be
able to trust that the default is the sensible thing, and only unmark what they
do not want. A box that proposes what has already been done, or that opens a
document over the program they just installed, teaches the reader to stop
trusting the page.

## The order of the boxes

The finish page lists its boxes in this order, always:

1. **Install** boxes, marked, in alphabetical order.
2. **Update** boxes, marked, in alphabetical order.
3. **Reinstall** boxes, unmarked, in alphabetical order.
4. **Launch the app**, marked.
5. **Open the user guide**, unmarked.

Alphabetical order is by the component's name, ignoring case, and the JAWS
scripts and the NVDA add-on take their places among the others: "ExifTool,
ffmpeg, ImageMagick, JAWS scripts, mpv, NVDA add-on, Ollama". Launch and the
guide always come last.

## The box decides, the script does

The finish page compares versions; the script behind a box does not check
again, and does not announce a check. An Update box passes `update` to its
script and a Reinstall box `reinstall` (as in `noPause update`), so the
script upgrades, or reinstalls with `winget install --force`, and says which
it did -- "Updating Ollama to the newest version", then "Ollama was updated"
or "Ollama was NOT updated; the log has winget's answer."

The kit's `check` enforces the finish page: an Install or Update box not
marked, a Reinstall box marked, an unmarked Launch box, a component box
without Install, Update or Reinstall, a box that starts NVDA, and a label
saying NVDA must be running all fail the release.

## Whether the screen reader support is current

The JAWS scripts and the NVDA add-on are judged as every component is, so the
box says Install, Update or Reinstall, and a person pressing Enter updates
only what is stale. `installScreenReaderSupport.cmd state jaws` and `state
nvda` answer for the installer:

- **JAWS**: a fingerprint of the script sources in `<App>_JAWS.zip` (their
  names and contents, not the zip's own bytes, which change with every build)
  is compared with the one written into each JAWS version's settings folder
  when the scripts last compiled there. None there: Install. Every version
  current: Reinstall. Otherwise, including a JAWS version installed since:
  Update. Scripts from before fingerprints were kept count as Update.
- **NVDA**: the version in the add-on's own `manifest.ini` is compared with
  the installed add-on's. Not installed: Install. Different: Update. The same:
  Reinstall.
- A reader not on the computer, or one the app ships nothing for, gets no box.

`homerReaderLabel`, `homerReaderIs` and `homerReaderState` in
HomerComponents.iss word and mark the boxes from that answer.

Inno shows `[Run]` entries in the order they are written, and `Check:` hides
the ones that do not apply. So each component gets three entries -- one per
verb, each with its own `Check:` -- and the page groups itself with no
sorting code. The kit supplies the checks: `homerIs(i, 0)` for Install,
`homerIs(i, 1)` for Update, `homerIs(i, 2)` for Reinstall, and
`homerModelIs(model, False)` / `homerModelIs(model, True)` for a model's
Install and Reinstall entries (a model has no Update: `ollama pull` always
fetches the current one). The Reinstall entries carry the `unchecked` flag.

One entry per component gated on "wanted" is not enough: every component
already present simply vanishes from the page, and the person never sees a
Reinstall box.

## How the wording is decided

A finish page is arrowed through, not studied, so each box says what it does in
the fewest words, and alike in every Homer installer:

- **The verb first** -- Install, Update or Reinstall -- then the name, then a
  version where one is known: "Update Ollama from 0.34.3 to 0.34.4".
- **A use in parentheses**, three or four words, for a component or a model:
  "Install Pandoc 3.11 (converts documents)". A size goes there too when it is
  large: "(translates text, about 4.7 GB)".
- **Screen readers get a box each, worded like any component**: "Install JAWS
  scripts", "Update NVDA add-on", "Reinstall JAWS scripts". A condition the box
  depends on may follow in parentheses: "(NVDA must be running)".
- **No word the mark already says**: not "recommended", not "(current version)"
  after Reinstall, not "for <App>" -- it is that app's installer.
- **Launch and the guide**: "Launch <App> (desktop hotkey Alt+Control+X)" and
  "Open the user guide (F1 in <App>)".
- **Only this app's components.** Offer what the app itself uses, and check
  its install scripts from before HomerDev to be sure: the spell checker
  belongs to EdSharp, Whisper to HomerScribe.
- **Shared components install machine-wide**, to their own default folders
  (Pandoc, Tesseract, ffmpeg, Ollama and the like), never inside the app's
  folder, where an upgrade would remove them.


The verb comes from what the machine actually has, worked out once per
component by `HomerComponents.iss`:

- `homerLabel(i)` gives "Install X <latest>", "Update X from <old> to <new>",
  or "Reinstall X <version>", with a three-or-four-word use in parentheses.
- `homerWanted(i)` is the `Check:` — true when missing or stale.
- `homerModelLabel(model, use, size)` and `homerModelWanted(model)` do the same
  for an Ollama model, asking `ollama list` rather than winget.

Detection tries every winget id, then the file, then the executable's own
`--version`, then the registry uninstall key — because the installer runs
elevated, where winget is often unreachable and per-user tools are not on the
PATH. Missing any one of these makes an installed component read as absent.

## Order in code

`homerOrder()` returns the component indices in the order above -- Install,
Update, Reinstall, alphabetical within each -- for anything that lists the
components itself, such as the Results box.

## The launch comes after the Results box

The launch entry does not start the app. It writes a marker, and the app is
started only after the Results box has been read and closed — otherwise the
new window takes focus and the screen reader begins announcing it over the
summary of what just happened. See `startIfAsked` in any Homer installer.

## The Results box afterwards

It is titled "<App> Setup Results": `homerResultsBox(sBody)` shows it through
Windows' own MessageBox, since Inno's MsgBox takes no title of its own. The box
that appears after the finish-page scripts have run reports **one line
per box that was marked, and nothing else**. A component nobody asked about
is not an action taken this session, so it is not mentioned; when nothing was
marked, the box says only that the app is installed and where the logs are.

Each line is in the past tense, from a probe made **after** the script ran:
"Whisper 1.9.4 was installed", "Ollama was updated from 0.34.3 to 0.34.4",
"Tesseract 5.4.0 was reinstalled", or "Whisper was not installed. Its log says
why." The probe made when the wizard opened is kept for the checkbox wording
and for the "before" half of the outcome; it is never what the Results box
reports, because by then it is a minute or more out of date.

What the box holds, learned from EdSharp and HomerView on 29 September 2026:

- **The first line says where the app is**: "EdSharp 5.0.30 is installed in
  C:\Program Files\EdSharp." **The last says where the logs are.** Nothing else
  but the marked boxes' outcomes: no key hints, no "components" inventory, no
  reminders, no date line (the box has its own title).
- **The marked captions are written down when Finish is pressed**, before any
  step runs, so a separate summary program can report only on them.
- **An Update says whether it happened.** "Update Python from 3.14.3 to 3.14.7"
  once ran and changed nothing, and the box said "Python: installed, 3.14.3";
  the line must compare the version found with the one offered: "updated to
  3.14.7", or "NOT updated -- still 3.14.3".
- **At most one blank line in a row**, whatever was marked.

## Launch

The Launch box is marked, like every Homer app's. Its [Run] entry only writes
a marker; the app is started when the Results box is closed, so the box is not
hidden behind the app, and with `ExecAsOriginalUser`, so it runs as the person
and not with the installer's elevated rights. EdSharp's Launch box was once
unmarked, so pressing Enter installed it and never opened it.

The kit does this in three pieces: homerNoteTicked, called from
NextButtonClick when the page is wpFinished, records the marked captions
before any script runs; homerOutcomeLine(i) and homerModelOutcomeLine(model,
use, size) each return a line when that box was marked and an empty string
when it was not. The app adds each result to the box and skips the empty ones.

## Installing with every default: /default

`/default` installs exactly as pressing Enter on every screen would, with nothing to press: every page keeps its default, each finish-page entry marked by default runs, the Results box is shown, and when you close it the program starts, since Launch is marked.

`DbDo_setup.exe /default`

- **Any spelling:** `d`, `default` or `defaults`, in any case, with or without a leading slash or hyphens: `/default`, `-d`, `--default` and plain `default` all work. None of Inno Setup's own switches, such as `/dir=`, can be mistaken for it.
- **Each step is spoken as it starts,** through JAWS or else the Windows voice: Checking which components are installed, then Installing or Updating each one, and Downloading a model, which can take several minutes. A plain `/silent` run and `/verysilent` say nothing.
- **The progress page shows, then the Results box.** Inno Setup decides whether to show screens before any of the installer's code runs, so the run skips every page it can, shows the progress page while it installs and checks the components, and finishes the last page by itself with every box as marked by default. It is one run, approved as administrator once, with one log. (Until kit 1.424.0 it tried to start itself again silently first; Windows refused that every time on the author's computer, and this way did the whole job each time, so it is now the only way.)
- **A running copy of the program** is named on Inno Setup's own page, which asks to close it, as any install does.
- **`/verysilent /default`** shows no progress window and no Results box, for a run nobody watches: the box goes to the setup log, and the program still starts. `homerResultsShown` in HomerComponents.iss makes this choice, and each installer's Results summary asks it.
- **`/nolaunch`** leaves the program unstarted, Launch marked or not: `DbDo_setup.exe /silent /default /nolaunch`. The Launch entry says `Check: homerLaunchWanted`. `HomerSuite_setup.exe` asks for it and starts each app itself, as the person, after that app's Results box is closed, since it runs each app's setup as administrator.

In the `.iss`, each finish-page entry says `Check: homerFinishRuns`, or `Check: homerFinishRuns and` its own test, in place of the `skipifsilent` flag. `homerFinishRuns` and `homerDefaults` live in HomerComponents.iss.

## Every verdict is logged

`homerState` writes one line per component to the setup log: what was found,
what is available, and whether its box offers Install, Update or Reinstall.
So a box that was marked when it should not have been can be explained from
the log alone.

## Say "Downloading" before a long step

An install script says "Downloading" -- that plain word -- on the console
before anything that takes more than a few seconds, with a rough size and
time: "Downloading Ollama. This is about 1 GB and takes a few minutes." An
update path says so too: "Checking for a newer version" followed by a silent
two-minute download reads as a hang.

## Never silent during a long step

While a long step runs, the console keeps saying so, briefly: "Pandoc: still
working, 2 min, 45%" -- the percentage when the tool reports one -- first after
20 seconds, then every 30. The log gets the step's full output and a progress
line each time. An install script runs such a step through installCommon's
runLong: it sets sHomerRunLong to the command, then calls
`installCommon.cmd runLong "<name>"`, whose exit code is the command's.

This rule was missing. The earlier rule asked only for the line before a long
step, and the console-versus-log rule sent each tool's whole output -- winget's
and ollama's own progress included -- to the log, so for the length of every
long step the console said nothing (kit 1.93.7).

