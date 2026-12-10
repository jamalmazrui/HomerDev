---
name: homer-build-release
description: Runs and troubleshoots the build, tidy, push and release cycle of a Homer Tools app or of the Homer Development Kit (HomerDev) itself, and reads the logs those steps leave. Use when the user uploads Homer logs (often as temp.zip) and says “continue”, asks why a build, tidy, push, release or a check inside them failed, asks whether an app is released or which version is latest, or asks what to run next for an app in C:\_APP_ or C:\HomerDev.
license: MIT
metadata:
  author: Jamal Mazrui
  group: Building Apps
  short-description: "Run and troubleshoot a Homer build and release"
  source: https://github.com/JamalMazrui/HomerDev
---

# Homer build and release

Every Homer app lives in `C:\<App>` and is built against the kit in
`C:\HomerDev`. The kit is used at build time only; an installed app never needs
it. The user runs each step in a Windows console from the project folder, then
uploads the `logs` folder, usually zipped as `temp.zip`.

## Four kinds of resource

Before advising on any step, know what the folder holds: `kind` says app,
collection, kit or page, and why. Only an app runs the app build, uiCheck and
the tutorials; the kit's check is checkHomerDev, run inside push; a
collection is pushed and tidied like an app but has no build or installer; a
page is published and released by `post`. The kit's HomerDev.md, under "Four
kinds of Homer resource", lists what every script does for each kind.

## Stages

Know which stage a release is meant to be before running it: a build (the
builder alone), a development release (public, labelled as development, for
the testers who asked for new work), or a release version (made from time to
time, for everybody, after a full JAWS and NVDA test pass, testers' real use,
current documents and, for an app, an installer tried on a fresh computer).
HomerDev.md, "Stages: from a build to a release version", gives the bar for
each. A serious problem in a release version is fixed through a development
release first.

## The cycle

The steps, in order, with the commands as the user types them (backslashes:
cmd reads a forward slash as a switch):

1. `build` in C:\HomerDev, whenever the kit changed. App builds find
   the kit's code in `exec\CSharp` and `exec\Python`, and stop if the kit is
   older than their `kitNeeded`.
2. `build` (or `build nobump` to keep the version). Steps the version
   in `version.txt`, compiles into `exec`, builds `<App>_setup.exe` at the top
   of the project, refreshes the kit's scripts into `scripts` -- or, when
   nothing the app ships has changed, keeps all of it as it is.
3. A quick test of `exec\<App>.exe`.
4. `scripts\tidy`: files into place, strays into `notes`, a whitelist
   `.gitignore` from RepoFiles.txt, untracks what the whitelist leaves out.
   Acts in one run; nothing it moves is lost. What the kit places --
   `build_release.bat` at the top and the kit's tools in `scripts` -- is never
   a stray.
5. `scripts\push "What changed."`: runs the project's check first -- the
   acceptance checks: installer pattern, tutorials, encoding, documents; for the
   kit, checkHomerDev -- and stages nothing if it fails; then commits and pushes.
6. `scripts\release`: runs `scripts\check` again as the last gate, tags,
   publishes the installer, then confirms GitHub's latest release is this one.

FOUR SCRIPTS, GATES INSIDE. The cycle is build, tidy, push and release and no
other script; every audit gate (checks, self-tests, the conversion test) runs
inside one of them. `build_release`, typed in the project's folder, runs steps
2, 4, 5 and 6 in order and stops at the first that fails, naming it; it writes
`logs\<App>-build_release-<stamp>.log` with each step's exit code and time.
The kit's build writes it as `build_release.bat` at the top of the kit and of
every project beside it, from `scripts\build_release.cmd`, so every project
runs the same cycle; it is local, never pushed. Ask for that log first when a
cycle stopped.

When a change touches only build scripts, a build with `nobump` proves it; a
release can wait for the app's next real change.

NOTHING CHANGED, NOTHING DONE. Every step skips work whose inputs have not
changed since it last succeeded, and never downloads what is already current:
the kit's one fingerprint store (`scripts\fingerprint.py` in the kit, recorded in
the project's `exec\fingerprints.json`) decides, and each decision is in the
log. A job's inputs are exactly what it is made from -- a sample's own classes,
not the whole of `exec\CSharp` -- and a job is current only while its outputs
are the ones it last made. An app build that finds nothing it ships changed --
the program's sources and kit classes, and everything the installer packs --
compiles nothing, keeps its version number and keeps its installer, so release
finds that version already published. When anything shipped changed, even a help
page, the build is the full one with a new number, so the change reaches users.
`build fresh` builds regardless. A new step follows the same rule: name its
inputs and outputs, check before the work, record after success.

## Reading uploaded logs

Run the summary with its review first. The summary says what each run did; the review lists what a quick reading
misses:

```bash
python scripts/summarizeLogs.py /path/to/logs-or-zip --review
```

**Every line the review lists is accounted for in the answer**: explained, fixed, or named as open. None is skimmed
past. This replaced "read only the logs the summary points at" on 13 October 2026, after a reading for "warn" and
"error" missed what another AI found in the same files: sixteen possible spelling errors KDP reported, two audit
checks skipped on every run, fourteen evidence reports claiming a clean build of samples their own logs said were
reused, and a known warning set aside unexamined. Each was there in words nobody searched for.

The review is the floor, not the ceiling. In reviewing anything someone sends:

1. **Read each output document whole,** not an extracted section, and quote samples from its body to show it was
   read. A section pulled out by pattern hides the sentence beside it.
2. **Test every claim against another file.** A report against the log written the same minute; a success against
   the page messages around it; a count against what the count is of.
3. **Verify a fix everywhere it applies.** Seen working in one project's report, look in each other project's.
4. **List known warnings; never filter them unseen.** Say why each is harmless, from current evidence, not from
   memory.
5. **A narrow question does not excuse the review.** Answer what was asked first, then add a short "Also in these
   logs" section for the review's other findings. On 13 October 2026 a question about one installer switch was
   answered and the rest of a 236-line review set aside; another AI then reported four findings from those lines.
6. **When another AI reviews the same files,** list what it found that this review did not, say why it was missed,
   and extend `--review` so the next one is found mechanically.

It reports, per app and task: build result, check counts and failures,
release outcome with version and whether GitHub confirmed it as latest, tidy
changes, and any ERROR lines. Uploads may hold unrelated `.log` files from
elsewhere on the machine and names with numeric suffixes added on upload; the
script ignores what is not `<App>-<task>-yyyyMMdd-HHmmss.log`.

Then:

- A **release** is done only when its log says `=== <App> <version> published`
  and `GitHub's latest release: v<version>`. "Already released" can mean a
  draft; see failures.md.
- A **check** failure names its check (documents, empty, encoding, keys,
  naming, accept, and so on); the check log has one line per finding.
- A **build** ends with `build end result=succeeded` or `result=failed`
  (older logs: "Build succeeded" / "Build FAILED"). Search upward from the end
  for the first ERROR.

## Answering

State what succeeded with versions, what failed and why, the fix delivered
as files in `<App>.zip` (never manual edits), and the numbered next steps as
commands. Deliver a kit change as `HomerDev.zip` and say the kit must be
built before the apps.

When a fix answers a failed check or a reported fault, say which, and look
for that same check or symptom in the next logs: a fix is shown to work by
the check that failed now passing, not by the build succeeding.

## References

- **Lists, whitelist and git rules** (RepoFiles.txt, LocalFiles.txt,
  KeepEncoding.txt, what stays tracked): read
  [references/lists-and-git.md](references/lists-and-git.md).
- **The log line format** and where each log is written: read
  [references/log-format.md](references/log-format.md).
- **Failures that have each cost a run**, with symptom, cause and fix: read
  [references/failures.md](references/failures.md) before diagnosing anything
  not explained by the log itself.
