# Reviewing a Newsletter for the Directories

Jamal sends one or more issues of an access technology newsletter, usually Top Tech Tidbits, saved as web pages in a temp.zip, and asks for candidate additions to the directories and BlindCreations.db. This is the procedure, learned from the first such review (Volumes 1094 to 1096, 7 December 2026). Give him a numbered plan at the start and a one-line note as each part finishes.

## 1. Screen

Unzip the issues into their own folder, then run:

    newsletterCandidates.cmd <folder>\*.html --pages C:\MyPages\pages

In this session the pages are the latest published copies: clone or update the directory repositories (BlindApps, BlindDevelopers, BlindPresenters, BlindCreators, BlindAuthors, BlindBooks, BlindSkills under JamalMazrui) and point `--pages` at a folder that holds them. The report beside the issues groups the items to look at. Read the whole report; the screen is generous on purpose, and a release by an unknown person shows up only if the item says blind or low vision.

What the groups mean, and what to do with each:

- **New works by listed creators.** Usually the richest group. A listed developer's new app goes into BlindApps even when their BlindDevelopers entry already shows three projects. A listed presenter's new episode needs nothing; a new series might.
- **Possible new creators.** Most are news about products by companies, events, or reviews by users; skip them on a glance. Keep only items where one named person made the work.
- **Software whose maker is not listed.** Nothing in the item says the maker is blind, which proves nothing either way: three of the four developers added from Volume 1100 were found here. Open the maker's own about page, readme and one interview before passing over an item.
- **Possible Blind Skills lessons.** Check the BlindSkills test: a general nonvisual technique, free, no sign-in, plays directly, length and year known.
- **Judged before.** Read the ledger line. A pending entry is a lead to finish, if the new item supplies what was missing.
- **Already listed.** Nothing to do, unless the item reports that a listed work was discontinued (Lumin shut down in November 2026): then the work fails "available today", so remove it, and say so.

## 2. Verify

Apply `inclusion-rules.md` to every kept candidate, by evidence you open yourself:

- **Blindness.** The person's own words, a bio they control, or reliable reporting. A newsletter calling someone "a blind developer" is a lead, not proof.
- **A product link.** A store page, a repository or a download page that opens. The Mastodon post or blog post the newsletter links is not enough. When web fetching is limited, `git ls-remote https://github.com/<owner>/<repo> HEAD` tests a guessed repository through the git proxy, and a shallow clone gives its README and last commit date.
- **Activity in 2020 or later**, from the repository's last commit, a release date or a store update.
- **For presenters**, a series or body of work of their own, not only a co-hosted show.

## 3. Record

Write each verdict into `candidate-ledger.md`: include, pending (say exactly what is missing) or excluded (say the disqualifying fact). Add any handle that stood for a listed person, such as `@TheQuinbox`, to its Aliases. These notes never go into the pages.

## 4. Write

Put the included additions in an `additions.inix` (the format is in `scripts/addEntries.py`): one `[app: Title]` section per app, with a one-sentence summary, its category from the existing list, platforms and tech; a `[developer: Name]` section for a new developer, or to show a further project for one with fewer than three; a `[presenter: Name]` section with up to three works, each with its Media by Type group. Then:

    addEntries.cmd C:\MyPages\pages additions.inix --dry
    addEntries.cmd C:\MyPages\pages additions.inix
    buildCreators.cmd --dir C:\MyPages\pages
    appStats.cmd C:\MyPages\pages\BlindApps\BlindApps.md --check
    checkDirectory.cmd C:\MyPages\pages\BlindDevelopers\BlindDevelopers.md

Then rebuild the database from the same folder with DbDo's `scripts\buildBlindCreations.cmd`, and add an entry to DbDo's help\History.md saying what joined and the new totals. A book goes into BlindAuthors and BlindBooks by hand for now, following `entry-formats.md`; a lesson goes into BlindSkills through DbDo's `scripts\makeBlindSkills`.

## 5. Deliver and report

files.zip holds MyPages.zip (only the changed pages, under `pages\<Name>\<Name>.md`), DbDo.zip (`templates\BlindCreations\BlindCreations.db` and `help\History.md`) and, when the ledger or these scripts changed, HomerDev.zip. In chat, list what was added and why, then every candidate not added with its reason, grouped as failed a test, waiting on a link, and not enough evidence.
