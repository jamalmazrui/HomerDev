---
title: "HomerDev History"
author: "Jamal Mazrui"
---

# History

Each version is a level-2 heading, newest first, so your screen reader's heading keys move from one version to the next.

## 1.470.21 -- 31 December 2026, evening

- **A changed tutorial speaks only its new sentences.** Changing one word used to mean speaking the whole tutorial again, about 16 minutes each. The kit now keeps every sentence it speaks and reuses it. The first build has nothing to reuse yet, so the saving starts with the build after it.

## 1.470.20 -- 31 December 2026, afternoon

- **A key said again must be pressed again.** The tutorial check now stops a step that says "Control plus F again" but never presses it. DbDo's Tutorial 3 had one, so its first live recording went out of step halfway through.

## 1.470.19 -- 31 December 2026

- **QuillPress has its manual back.** The publisher's site stopped linking the QuillPress manual, the GitHub Workbench reference, and QUILL's dictation and voice references, so QuillPress's guide fell from 52,000 words to 2,800. They are now gathered from the project's own repository, where they are kept current.
- **QUILL Tasks has a guide.** Its user guide and lessons had been sitting in QUILL's guide. Product pages, news and lessons about one app now go to that app's guide too, and Perspective Meetings' pages are out of QUILL's.
- **Tutorials are easy to find.** A category with one article used to fold into Miscellaneous, which hid the tutorials for QUILL Transcribe and QUILL Player, and several key cards. Tutorials, keyboard references and user guides now keep their own headings.
- **A guide that shrinks is reported.** When a rebuilt guide loses over a fifth of its words, the build says so, and its log names each article lost.
- **Forty more blind-made apps have help on the way.** They get guides of their own or join their maker's shared guide, among them AccessKit, Backtalk, BrailleR, Google Workspace for JAWS, PureLink and The Chat Place. An app that joins a shared guide gives up its old one.
- **The newsletter screen misses less.** Software whose maker is not listed is now shown in a group of its own, and an NVDA add-on is no longer mistaken for NVDA. Names with a Turkish dotless i sort where they belong.
- **Creators judged.** The ledger records the review of Top Tech Tidbits Volumes 1098, 1099 and 1100, which bring the directories up to the end of 2026.

## 1.470.18 -- 30 December 2026, night

- **A guide for Voice-O-Matic.** Jonathan Mosen's free Windows app for turning scripts into speech gets a help guide of its own, from his user guide and the app's page.
- **A guide for QuillVille.** The app that finds, installs and updates the QUILL family joins that family's gathering, and has its own guide.
- **Perspective Meetings stays out of the QUILL guide.** Its pages now sit on the same site as QUILL's, and the QUILL guide takes every page no other app claims. The app keeps the guide it already has.
- **Creators judged.** The candidate ledger records the verdicts from December's emails: four apps added to Blind Apps, and three candidates still waiting for evidence.

## 1.470.17 -- 30 December 2026

- **The library page counts from the databases.** DbDo Library said 8 databases have full-text search and that the databases carry 0 reports. The first count looked for the words "full text" in each summary; the second looked for report.inix, which gave way to Report-<Name>.md files on 11 December. Both now come from the databases themselves: 36 of the 43 have full-text search, and together they carry 68 reports. The library repository's own front page, made by the same code, lists each database's reports too.
- **Homer Suite in Jamal's words.** The Homer Suite page now carries the text he wrote by hand to announce the suite: its introduction, a paragraph on each app, and what the apps share.

## 1.470.16 -- 21 December 2026, late evening

- **Short federal pages are cut at their headings.** The first build with separate federal guides left FEMA, Mobile Passport Control, the NPS App, and VA: Health and Benefits without guides, though each page holds 491 to 1,449 words, because a page under 1,500 words was kept as one article. When an app would have fewer than three articles, its pages are now cut at their headings, first above 300 words and then above 150. Tested on that build's gathering, all six federal apps now have guides, all clean: BARD Mobile, FEMA, the IRS app, Mobile Passport Control, the NPS App, and VA: Health and Benefits.

## 1.470.15 -- 21 December 2026, evening

- **Separate guides, unless one maker's apps are small.** Since early December, the Blind Apps guide held about seventy apps by blind makers, and Federal Mobile Apps held six agencies' apps. Now each app gets its own guide, named for the app, such as PaperSecretary.md or BARDMobile.md. The one exception: a maker's apps whose help is small, under 3,000 words each, share one guide named for the maker, such as KellyFordApps.md, with each app a category. Nothing is gathered twice; each family is still built from its one gathering.
- **How an app's help is cut up.** A readme is cut at its main headings, or at its next headings too when that gives too few articles. A part under 25 words joins the article before it, keeping its heading. Parts only for people who build or support a program, such as its license or how to build it, are left out. An app's own web page is cut at its headings, and each later page, such as a privacy policy, is one article.
- **An app with too little help.** A guide needs three articles. An app with less gets no guide of its own, and the build says so on the console without counting it as a failure. A short app by a maker with other small apps still joins that maker's guide.
- **The test.** From the gatherings of 15 December, the blind apps made 26 guides: 17 for single apps and 9 for makers, such as Andre Louis's 22 small apps and Joseph Lee's 4. The federal apps made 2: BARD Mobile and the IRS app. DexedAccessible, Mobile Passport Control, the NPS App, and VA: Health and Benefits were too short for guides of their own. All 28 passed their checks.
- **The old guides are retired.** BlindApps.md and FederalMobileApps.md move to notes\retired once each app has its guide, shares its maker's, or is found too short, so the push drops them. An app not yet in the gathering does not hold this back; its guide comes with the gathering that brings it.

## 1.470.14 -- 21 December 2026

- **A later page is one article.** In Blind Apps, only an app's own page is cut at its headings. A later page, such as a privacy policy, is now one article under its own title. Paper Secretary's policy had come out as eleven small articles, two of them about its maker's other apps.

## 1.470.13 -- 21 December 2026

- **The Blind Apps guide is rebuilt.** The reader change in 1.470.12 was never listed as a change, so the guide, newer than its harvest, was left as it was, and Paper Secretary did not appear. It is listed now, so the guide is rebuilt once.

## 1.470.12 -- 21 December 2026

- **Blind Apps reads an app's own pages, not only its readme.** An app with no repository, such as one sold in the App Store, now joins the Blind Apps guide from its maker's own pages: each page is a row in blindApps.tsv, a page is read for its main text, and a .txt is read as a transcript. Paper Secretary, VaShaun Jones's iPhone app that reads paper mail aloud, is the first, from its product page, its demo video's transcript and its privacy policy. A maker is now counted once for each app rather than each page.

## 1.470.11 -- 21 December 2026

- **A quieter library step.** While publishing a library, the console gives each database's name, its size and what happened to it, no longer also the size of its zipped download. Both sizes stay in the log.

## 1.470.10 -- 21 December 2026

- **The words about a picture sit beside it.** The homer-db skill, its conventions and the Checklists add image's two optional companions: image_summary (TEXTLINE), the one-line alt text, and image_details (TEXTINIX), the long description, author, license and source as inix keys, read by the new Picture.imageDetailsText and imageDetailsMarkdown. image itself stays TEXTURL; Markdown or inix inside it was weighed and rejected, since every filter, export and outside tool would have to parse it.

## 1.470.9 -- 21 December 2026

- **A picture at a web address, described.** Picture.describeImageAt asks the publisher first (a Wikimedia Commons file's own description, through Commons' open API), then the picture file's description fields, and only then the best local vision model, and says whose words it returns. DbDo's Image Actions (Alt+I) is its first caller; the suite catalog and KeyDecisions record why I, not P.

## 1.470.8 -- 21 December 2026

- **One macro key, M for Macro.** Macro Actions (Alt+Shift+M) records, plays and saves a macro from one button dialog: R records in this view, A in any view, P plays, S saves. While a macro records or plays, the same key stops it. Control+Shift+F9 and Alt+Shift+F12 told nothing about macros and are free again; Record, Play and Save Macro stay on the menu, unbound. The suite catalog and KeyDecisions say why.

## 1.470.7 -- 21 December 2026

- The library page no longer says how a database is packed for download. Its headings are still direct downloads, its sizes are the databases' own, and Getting a Database speaks of downloading a database and picking the file. The library repository's own introduction drops the same detail.

## 1.470.6 -- 20 December 2026

- **image is not url.** The homer-db skill, its conventions and the Checklists now tell the two apart: url is the standard field, the web page most about a record, for reading; image is an optional field, the address of one picture of the record, for looking at, only in a table whose every record is one thing with such a picture, named image and never cover_url or photo, holding an address and never the picture's bytes, and only a picture its rights allow showing.

## 1.470.5 -- 20 December 2026

- **buildBooks reads any citation style Pandoc 3.15 accepts.** Blind Vibe Coding stopped building with "CiteprocXMLError: '--' is not allowed inside a comment": its citation style file has a double hyphen in a comment, which XML forbids and Pandoc's citation reader now refuses. The book's own .csl stays as it is; the build hands Pandoc a copy in the work folder with those hyphens spaced apart, which changes nothing about how citations look, and logs that it did.

## 1.470.4 -- 20 December 2026

- **build_release overnight.** The word sets HomerOvernight=1 for that cycle, so a project's build can give slow work, such as DbDo's transcripts, hours instead of minutes. Every other step runs as usual.

## 1.470.3 -- 20 December 2026

- **Whisper hears faster.** It used at most four threads; it now uses the computer's real cores (half its logical ones, from 4 to 16), and English for an English-only model such as base.en. A bulk job can also ask for greedy decoding by setting HomerWhisperFast=1, which is two to three times faster for a small cost in accuracy; DbDo's TechTraining build does.
- **Whisper's command and timings are logged.** A caller can set conversion.fnMediaLog to receive the media script's notes, including how long Whisper itself took.

## 1.470.2 -- 20 December 2026

- **A help guide for CodeRoad.** CodeRoad is a free Visual Studio Code extension that plays interactive coding tutorials in the editor, and freeCodeCamp uses it for some courses. The guide gathers its 16 documentation pages from coderoad.github.io and files each under the section of the site's own sidebar: Intro, Build, Development or More.

## 1.470.1 -- 20 December 2026

- **Skydive's help guide can be gathered again.** OpenAI renamed its help article to Using Skydive on Mac and Windows, and on 20 December the article answered an ordinary request instead of a check for a person. The harvester now looks for the new address and accepts any name after the article's number. If a check for a person answers again, the guide waits, as before; nothing works around it.

## 1.470.0 -- 20 December 2026

- **A search goes one way, and says "No match" when it is done.** In every Lbc list, the Alternate Menu and the Homer Player's queue included, Control+J, Control+K and F3 look from the item after the cursor to the last one, and Control+Shift+J, Control+Shift+K and Shift+F3 from the item before it to the first. They no longer go round to the other end. When nothing matches that way, the cursor stays put and you hear "No match", the same two words in every Homer program. The Python dialogs follow the same rule. Typing a letter to move in a list still goes round, as Windows lists always do.
- **For developers:** `Search.NoMatch`, `Search.sayNoMatch()` and `Search.directionalOrder()` give every app the same rule; the UI guide's "Searches go one way" says why.

## 1.469.53 -- 19 December 2026

- **A form feed now separates records when a copy keeps its values whole.** When a value holds a tab or a line break, Homer.Delimited writes the unit separator (character 31) between values and, new in this version, a form feed and a line break between records: the section break EdSharp moves by with Control+PageDown and Control+PageUp, so each copied record is a section there. A value that holds a form feed itself, as text from Word can for a page break, makes that copy use the record separator (character 30) instead, so nothing is split or changed. Reading takes all three forms.
- **Form feed is a choice for the record separator** wherever an app offers the setting, such as DbDo's Edit Settings.
- **Python programs have the same routines,** delimitedJoin and delimitedSplit in the kit's util.py, so HomerView and the kit's scripts write and read what DbDo does.
- **Why not the vertical tab between fields:** Word writes it for a manual line break, Shift+Enter, so text pasted from Word could split a field without a word said. The unit separator never appears in typed or pasted text.

## 1.469.52 -- 19 December 2026

- **The job email reader passes the C# 5 check.** Its patterns held "https?://", and the check, which sets comments aside before it scans, took the "//" for the start of one and misread the rest of the line as an interpolated string, so the build stopped. The patterns now write ":/{2}", which matches the same addresses. The reader itself passed all 46 of its tests in that build.

## 1.469.51 -- 19 December 2026

- **A job email saved as a web page reads as well as one saved as text.** Jamal saves his email as .htm when Outlook offers it. In a web page each header is one paragraph, so a subject is no longer run on into the line after it, which had put "Original Source" into the place of work; a link's words may wrap ("Original" and "Source" on two lines); and a list item, whether an HTML list or a line Word starts with its own bullet character, stays an item. testStructuredData proves an Outlook web page save of a forwarded listing beside the text one.

## 1.469.50 -- 19 December 2026

- **JobPostingReader.fromEmail reads a job from an email about it.** Many job leads arrive as emails, such as a match from Indeed or a listing forwarded from a mailing list, and they carry no JobPosting data. The title and employer come from the subject, in the shapes job emails use ("Title @ Employer", "Title; Employer; kind; place", "Title at Employer"), then the labeled facts in the text, the first range of pay, the job's own address behind its View job or Original Source link, with Outlook's Safe Links wrapper opened, and the description from its Overview or Job description section, its wrapped lines joined again. An email about no one job, such as "hired near you", gives nothing. testStructuredData proves it on a made-up Indeed email and a made-up forwarded listing, and logs any saved email in notes\pages.
- **A saved page or email is read in its own encoding.** Outlook saves an email as a web page in UTF-16 and as text in Windows-1252, and both came out as nonsense read as UTF-8. StructuredData.pageText now goes by the byte order mark, then by the bytes themselves.
- **The help guides' gate honors a heading's own id.** Indeed's job seeker guide failed 33 contents links because the gate turned only article titles into anchors, while the guides of July name each heading's id and link their categories.

## 1.469.49 -- 19 December 2026

- **Indeed's help guide is for job seekers.** The guide gathered in July held 116 articles for employers and 28 for job seekers. Indeed's Job Seeker Help Center is now gathered on its own, from its site map, and its employer help is left out.
- **Visual Studio Code is taken back out of 1.469.48.** A guide to it has been in the collection since July, so a second would only repeat it.

## 1.469.48 -- 19 December 2026

- **Two new help guides: GitHub Copilot and Visual Studio Code,** for the AI coding tools talked over on a mailing list for blind technology users: GitHub Copilot, from GitHub's own documentation with its accessibility guides beside it, and Visual Studio Code, from Microsoft's documentation. Claude Code already had one.
- **Each page sits under its section,** named as the site's own contents name it, such as How-tos for Copilot and AI in VS Code for the editor.

## 1.469.47 -- 19 December 2026

- **mediaSeconds tells a recording's length before it is heard.** The conversion module reads the length from the file's own header with ffprobe, or with ffmpeg when ffprobe is not beside it, in about a second. DbDo's TechTraining build began an hour-long recording with a minute and a half of its time left and said nothing for minutes, so it looked hung. A job that knows the length first can decide whether to begin, and say how long it will take.

## 1.469.46 -- 19 December 2026

- **HomePod's harvest can start.** Its fence refused its own first page, the guide's contents page, so the first run gathered nothing; the harvester stopped and said so, as it should. The contents page is now inside the fence.
- **Apple HomeView's harvest takes each page once.** Its first run took every page three times, plain, with a version number and as a language chooser: 155 pages for 51 articles. Only the plain address is taken now. Its guide, built from that run with 51 articles, stands.

## 1.469.45 -- 19 December 2026

- **A Whisper model asked for is fetched when missing.** DbDo's TechTraining build asked for Whisper's fast base model, but only the large and small models were installed, in Program Files, where adding one needs administrator rights. So the large model was used, four recordings were heard an hour, and 530 waited. When a job names a whole model, such as base.en, and none installed matches, the media script now fetches it once into the person's own app data (Homer\Whisper under LOCALAPPDATA), which needs no administrator rights, and every Homer tool finds models there too. When the fetch fails, the usual model is used, as before.
- **Three new help guides: Gemini for Home, HomePod and Apple HomeView,** Google's and Apple's answers to the Echo and Alexa. Gemini for Home covers Google's speakers and displays, from the Google Home Speaker of 2026 to the Nest Mini, Audio and Hub, and their voice assistant, which replaced Google Assistant; its harvest keeps to them with a subject gate, since Google's help centre also holds its cameras, thermostats and locks. HomePod covers HomePod and HomePod mini, and Apple HomeView covers Apple's smart display of November 2026, each from Apple's user guide, drawn by Edge.

## 1.469.44 -- 19 December 2026

- **An issue kept under a repository's old name joins its new one.** IssueReplies.inix still held HomerDescribe#1 beside HomerScribe#1, the same issue, from before the repository was renamed. replyIssues offered both, and posting to the old name failed with GitHub's "Moved Permanently", since gh follows a rename only when reading. replyIssues now asks GitHub each repository's current name first and folds the old entry into the new one, keeping any draft or approval; HomerReport does the same when it gathers issues.
- **recordWalk checks the window in front at the moment of each key.** DbDo's walk 9 of 19 December got an Alt+F4 the walk never sent, during a narration step. DbDo was still closing when step 6 began, so its Control+Shift+O went to Firefox, which opened its Library window. Now the window is checked again just before any key, and anything but the app stops the walk there.

## 1.469.43 -- 19 December 2026

- **replyIssues reviews each issue in a dialog.** Jamal finds replying on github.com with a screen reader stressful and tedious. With no argument, replyIssues now opens one dialog per issue waiting for his reply, oldest first, titled with its place in the queue: the whole discussion, read only, with each comment numbered ("Comment 2 of 3, by ..."); the draft reply, ready to edit; and a Close the issue after posting check box. Post (Alt+P) posts it, checking first that no one has commented since; Later (the default, so Enter never posts) keeps any edit; Ignore stops asking until someone comments again; Cancel stops. The old way, posting every reply marked approved=yes, is replyIssues --batch.
- **Drafts from a chat.** Claude in a chat cannot write notes\IssueReplies.inix, so it delivers notes\IssueDrafts-<date>.inix; replyIssues takes each draft for an issue with no approved, edited or posted one, then renames the file .merged. Every reply ends with the line saying AI helped draft it and Jamal reviewed it, added when missing.
- **This delivery carries drafts for six issues:** EdSharp 7 (fixed on 28 November) and 8 (Linux), HomerScribe 1, and PDF2TXT 1 to 3, which close the issues and point to BatCon and the Homer Suite, since PDF2TXT is retired.

## 1.469.42 -- 18 December 2026, night

- **TripIt's articles are read.** Its help centre uses Freshworks' newer theme: search headings come before the article's own title, which is an h1 marked fw-page-title, and the text sits in a division marked fw-content--single-article. readFreshdeskDesk now looks for both, reads each article once though it was saved under several addresses, and skips the thumbs-up and thumbs-down pages, which the TripIt harvest no longer fetches. On the saved harvest it gives 123 articles in 8 folders. The TripIt guide already on disk was kept by the build and is unchanged.
- **Arby's is drawn by Edge.** The page as served had 345 KB and no words in its main region and no FAQ data, so its questions come from a script.
- **The Homer Suite page describes HomerView as working with JAWS and NVDA alike,** as its ReadMe does, in place of "JAWS support in progress".
- **Suite walk 6 names Check Accessibility** in FileDir and HomerView, the same name for the same job.

## 1.469.41 -- 18 December 2026, evening

- **Help guides for TripIt and Belarc Advisor.** TripIt's help centre is a Freshdesk desk at help.tripit.com, read by readTripIt under its own folders; the Freshdesk reader Sword and Scale used is now readFreshdeskDesk, shared by both. Belarc has no help centre for the free Advisor, so its product page and FAQ are gathered and split at each question.
- **Tripadvisor is still refused.** Its help centre has its own host, www.tripadvisorsupport.com, and that host's robots.txt refuses other crawlers too.
- **Apple Music is fetched by Edge.** With /en-us/ added, Python was still answered 404 for every guide page but the first, while the same addresses read as articles elsewhere.
- **One FAQ page, split at its questions: readFaqPage.** Arby's second build still found 0 articles. 1.469.40 blamed the file's name, wrongly: the page was found, but its questions are buttons that open each answer, not headings. A question on a button, a summary, a dt or anything marked aria-expanded now becomes a heading first; failing that, a page's structured FAQ data is read; and the log says what the page held. Arby's and Belarc Advisor both use it.

## 1.469.40 -- 18 December 2026, afternoon

- **QualityCheck.reportMarkdown and canCheck, new.** Jamal asked that FileDir check marked files as extCheck does. extCheck's rules were already here; the report now is too: a summary, a heading for each file with problems, one list item to a problem with its fix, then the files with none and the files of a kind the rules do not read. Any Homer app can use it; FileDir's Check Accessibility is the first.
- **makeHarvester version 16: Apple's guides keep their locale.** Every page of Apple Music's guide answered 404 when asked for without /en-us/, though the guide links its pages that way; an address on support.apple.com/guide/ now gets en-us, and Apple Music's seed and fence follow. AppHelpGuides asks for Apple Music again.
- **Expedia, FlixBus and Virgin Atlantic are dropped, with the evidence.** Edge drew every Expedia help address as the same page, FlixBus's page held no help address, and Virgin Atlantic gave one article, below a guide's three, whose failed gate stopped the 18 December build. Their estates, readers and list entries are gone.
- **Arby's page is read by the manifest,** not by a file name ending in .html, which no harvester writes; that is why its build found "no article".

## 1.469.39 -- 18 December 2026, late morning

- **Reference databases from the library follow it.** Jamal still heard "BestBooks" after 1.469.36. The library had moved its own copy of the template, but DbDo reopens the person's working copy in its data folder, which nothing renamed; and a database the library downloads comes without the .inix that says FollowTemplate, so its working copy never took a newer download either. Library gains kindOf, isReference and newNameFor, which read the last good registry, and updateReferences, which installs every knowledgebase here with a newer version from a freshly read registry. A trail or a sample, and a database never installed, are left to the person. testLibrary proves each: the kind, the former name, a knowledgebase updated, a trail and an uninstalled database left alone, and nothing done from a registry not read fresh.
- **ComputerReport, new.** A report on the computer in use, as Markdown with one heading per subject: a summary, then accessibility (screen readers and magnifiers installed and running, high contrast, scaling), drives, hardware, network, printers, security (antivirus, User Account Control, every installed Windows update), software, startup programs, user accounts and Windows. It gathers what KeyLine's listDrives, listInstalledPrograms and listStartupCommands did and what Belarc Advisor's profile holds, reads installed programs from the uninstall lists rather than KeyLine's slow Win32_Product, and leaves out license keys and passwords. WMI is read by late binding, so an app needs no new reference. FileDir is the first app to offer it.
- **homer-db** says how the library's reference databases update themselves.

## 1.469.38 -- 18 December 2026, morning

- **Thirteen help guides for services that work with Alexa+.** Jamal asked for guides to the apps in his AlexaSkills directory, skipping hardware. Fourteen already had one (among them Alexa, Spotify, Uber and OpenTable). New in makeHarvester and buildGuide: Amazon Fresh and Whole Foods Market, Apple Music, Arby's, Cengage, Expedia, Fandango, FlixBus, Headspace, Ticketmaster, Vagaro, Virgin Atlantic, Yahoo Sports and Yelp. Each estate was seen answering that day. Expedia, Fandango, FlixBus and Virgin Atlantic draw their help by script, so Edge draws each page, a first try whose log will show what came through; Ticketmaster's many tour pages go under a heading of their own.
- **Refused, with the evidence:** Priceline (its help now leads to Penny, a chat assistant, with no articles), Tripadvisor and Viator (their robots.txt refuses other crawlers), Thumbtack (refused before: drawn by script), Atom Tickets and Brightline (no answer), Square (help for sellers), and Crystal Dynamics, Fodor's and Weekend (no product help).

## 1.469.37 -- 17 December 2026, late night

- **An audit of the Homer skills.** Jamal asked whether any of the 24 skills should be added, changed, merged or dropped. None is dropped or merged: each covers work the others do not, and the near pairs (convention-database and convention-walking-guide, homer-new-app and homer-migrate, homer-installer and homer-elevate) serve different moments. homer-db gains what had no home: auditing the templates, and publishing or renaming a database in DbDo's Library (Library.inix, publishLibrary, formerly=). homer-library-source now says it is about bookFido's libraries, not DbDo's Library. homer-tutorial, the longest at 365 lines, stays whole: its rules are read together when a tutorial is written.
- **auditTemplates, in homer-db.** It reads every template database and its .inix and notes a row of more than four shown fields, a table heard by one field, a first column that is not the sort, a repeated .inix section, and a full-text index that is missing by homerFts' rule, lacks notes or tags, or weighs every column alike. references/template-audit.md says how to weigh each note, and records the 17 December audit of DbDo's 36 templates.

## 1.469.36 -- 17 December 2026, night

- **A renamed library database leaves the registry, and its old path leads to the new one.** The 18:04 DbDo release still listed BestBooks beside BestBooks2026, because publishLibrary kept every entry ever published; an entry another names as formerly= now leaves the list, its releases kept. The new Library.renamedPath gives the new path of a database moved to its new name, so an app that remembers the old path follows it; testLibrary checks it.
- **Speech recognition may ask for a faster model.** Whisper's large turbo model took about a recording's own length to hear it; the media script, in conversion.py and ConversionMedia.cs alike, now takes HomerWhisperModel, a part of a model's file name (base, small), first when such a model is installed.

## 1.469.35 -- 17 December 2026, evening

- **addEntries adds books and authors, and developers to apps already listed.** A `[book:]` section adds a book to Blind Books and, while it is among its author's three newest, to Blind Authors; an `[author:]` section adds a new author; a `[developer:]` section may name an app Blind Apps already lists, as Ted Henter's names JAWS, and the developer joins that app's entry. The new bookPages module rewrites Blind Books whole from its entries, so its counts, statistics, appendixes and references always agree; reading and writing the page back changed only orderings and one book listed under two years. The skill now states the rule: up to three works on each person's page, every qualifying work on Blind Apps, Blind Books and BlindCreations.db.

## 1.469.34 -- 17 December 2026, evening

- **The candidate ledger records Abbie Johnson Taylor's further books,** two of which qualify for BlindBooks beside the three already listed.

## 1.469.33 -- 17 December 2026, evening

- **A renamed library database follows its new name.** BestBooks became BestBooks2026 on 16 December, but a copy the library had installed as BestBooks stayed under the old name, so DbDo still listed and spoke it. A registry entry may now name its former names (formerly=BestBooks), which publishLibrary writes from the app's Library.inix, and the library client moves an installed former copy, with its folder and record, to the new name when the app starts and whenever it reads a fresh registry. The moved record's version is 0, so the library offers Update. Nothing moves when the new name is already there, when the old copy is open or has a journal, or when the library did not install it. testLibrary proves the move, the Update after it, a refused unsafe former name, and that a second reading moves nothing.

## 1.469.32 -- 17 December 2026, afternoon

- **A guide whose reader changed is rebuilt by a record, not by its file time.** The Ink and The Binge were still left with one article each at 13:58 and 14:12, because the cycle that was running when their readers were fixed had written both guides again after the time listed for the fix, so each looked newer than its reader change. buildGuide now keeps readerRebuilt.txt beside the harvests, naming the reader change each guide was rebuilt for, and rebuilds a guide once whenever its listed change is not recorded, whatever its file time. Changes listed before 17 December keep the old test, so the guides they already fixed are not rebuilt again. Tested on the saved harvests: the first build gave The Ink 3 articles and The Binge 17, and the second left both as current.

## 1.469.31 -- 17 December 2026, late afternoon

- **The candidate ledger covers the boards of CNIB, RNIB, the World Blind Union, and the consumer organizations of the blind in Australia, New Zealand and India,** plus Kathy Martinez, Bonnie O'Day and Chris Danielsen. Jonathan Godfrey, president of Blind Citizens New Zealand, joins the directories as the developer of BrailleR.

## 1.469.30 -- 17 December 2026, afternoon

- **The candidate ledger records every current president** of an NFB state affiliate or division and of an ACB state or special-interest affiliate, 126 people: two already listed, six researched and pending, and the rest screened by name with no book, app or show of their own found.

## 1.469.29 -- 17 December 2026, evening, later

- **The candidate ledger records both national boards,** the 17 members of the NFB board and the 16 officers and directors of ACB: three already listed, and the rest pending for want of a book, an app or a show of their own. A note keeps a New York poet's podcast from being credited to ACB's Rachel Schroeder, who shares her name.

## 1.469.28 -- 17 December 2026, evening

- **The Ink and The Binge guides are rebuilt.** 1.469.27 fixed their readers, but the build left both guides as they were, since each was newer than its harvest, and the gate failed them again. Both are now listed with the time their reader changed, so the next build rebuilds them once without being asked, and a note in the list says a reader fix is not done until its guides are listed there.

## 1.469.27 -- 17 December 2026, late afternoon

- **The Ink's guide has three articles.** Its one harvested page, the About page, has only two headings, too few to split, so the guide was one article and failed the three-article gate. The page now splits at those headings: the welcome, what subscribers get, and the writer.
- **The Binge's guide reads Apple's data.** The text of its Apple Podcasts channel page pairs each show's description with only its genre, never its name, and the guide was one article of episode titles. The guide now reads the JSON Apple serves inside the page: what The Binge is, what The Binge+ costs with a link to Apple's subscription FAQs, and an article for each of the 15 shows on The Binge+ shelf, with its name, genre, description and a link.
- **The installer check knows a second model box.** The finish-page rule named a model box only when its check function was isModelInstall or isModelReinstall, so FileDir's new vision model, checked by isVisionModelInstall, failed push as a box without Install, Update or Reinstall. Any function named is...ModelInstall or is...ModelReinstall now counts.
- **The candidate ledger records the living people in Mastery in Nonvisual Accomplishment,** with Geerat Vermeij, David Paterson and Sabriye Tenberken qualifying as authors and Ted Henter as a developer.

## 1.469.26 -- 17 December 2026, afternoon

- **Three new guides from publishers with no help centre:** The Ink, Anand Giridharadas's newsletter on Substack, from its About page; Persuasion, Yascha Mounk's publication and community, from its About page, founding manifesto, convictions, events and donate pages; and The Binge, Sony Music's true crime podcast channel, from its Apple Podcasts channel page. Each preamble points to the Substack or Patreon guide in the collection for accounts and paying.
- **One reader for a Substack publication's own pages,** readSubstackPages, takes each page's body without the site's menus, subscribe forms and comments, so the next newsletter guide needs only its list of pages.
- **The candidate ledger records George Kerscher, Curtis Chong and David Andrews, Charles Hiser and Ron Miller of NFB's Accessibility Excellence team, Debbie Hazelton of ACB Radio, five more ACB leaders (Brian and Kim Charlson, Peter Altschul, Paul Edwards and Mitch Pomerantz), and the hosts of every ACB Media show.**

## 1.469.25 -- 17 December 2026, afternoon, latest

- **A name ending in a note sorts by its surname.** The blind-creators scripts read "Brandon Cole (d. 2024)" as having the surname "2024)", so a new presenter, Robin Christopherson, was placed after him. A parenthetical at the end of a name is now set aside before the surname is taken.
- **The Blind Creators check no longer counts its own headings.** checkDirectory counted the By the Numbers heading as a person, and read "2 people in all" from a sentence about creators in all three categories as a second total. Both false problems are gone.
- **Three blind apps join the Blind Apps help guide:** AccessTerm and AVM by Allison Meloy, and StreamSift by Andre "Onj" Louis, each from its own GitHub readme.
- **The candidate ledger records the creators found through NFB's Access On podcast,** with what is still needed for each pending one.

## 1.469.24 -- 17 December 2026, afternoon, later

- **Mushroom FM's guide reads each page once.** Its first harvest followed links to www.mushroomfm.com as well as mushroomfm.com, so the home and Mushroom Escape pages were saved twice and the run stopped at its page limit with addresses still waiting. The harvester now keeps to mushroomfm.com, and the reader skips a www copy of a page it already has, so the harvest already on disk reads correctly without being fetched again.

## 1.469.23 -- 17 December 2026, afternoon

- **Pictures can be described, with the words kept inside them.** A new class, Picture (exec\CSharp\Picture.cs), brings HomerScribe's picture descriptions into the kit. describeImage asks the best local vision model Ollama has for a short alternative text, at most 250 characters, and a longer description, with HomerScribe's rules: only what is visible, any words quoted, no person named from a face, and a person's own file name used where it fits. writeImageDescription writes both through ExifTool into the IPTC accessibility fields (AltTextAccessibility and ExtDescrAccessibility), XMP and IPTC title and caption, EXIF ImageDescription, and Windows' Title and Comments, and a PNG's own text chunks, keeping the file's date; a GIF gets a comment. readImageDescription reads back whatever any program wrote. FileDir's Describe Images is the first caller.
- **Say What Content speaks a picture's description** in any app that compiles Picture, through a partial method in Conversion, so an app without it, such as BatCon, builds as before.
- **Ollama chooses a vision model.** bestVisionModel takes the first installed of the media script's list (qwen2.5vl, gemma3, llama3.2-vision, llava, minicpm-v, moondream), and generateWithImage sends a prompt with a picture. Picture is a file of its own because it needs both Media and Ollama, and BatCon compiles Media without Ollama.
- The kit's conversion compile now includes Ollama and Picture, so Picture.cs is compiled on every kit build.

## 1.469.22 -- 17 December 2026, noon

- **Combining documents is shared.** Conversion.combineFiles joins several documents, in the order given, into one web page, Word document or Markdown file. Each becomes a section under its own title, a table of contents comes first, and the result keeps one level-one heading. FileDir's Export Type is the first to use it, bringing KeyLine's combine into the suite.

## 1.469.21 -- 17 December 2026

- **Two new app help guides.** insideSUPRA, Insidevision's Windows braille notetaker, is built from both editions of its English user guide, the standard one and the one with Home. Mushroom FM, the volunteer internet radio station, is built from its own pages on how to listen, Mushroom Escape, the schedule and the team, since it has no help centre.
- **Suno is gathered again.** Its help centre has new sections since September, such as Creating Visuals and Suno MCP.

## 1.469.20 -- 16 December 2026, evening

- **A build that retires files no longer builds twice.** DbDo's build moved the old BestBooks files aside after they were renamed. Push's check then saw those files as "gone", ran the whole build again, and stopped at its 15-minute limit, so nothing was pushed. Files no longer on disk are now left out when the cycle records its build and when push checks it, so the cycle's own build counts.

## 1.469.19 -- 16 December 2026, afternoon

- **A harvest with no article builds nothing.** Skydive's and Thunderbird's harvests hold only the sites' refusals, so each build wrote an empty guide, failed its gates, and moved it to notes\retired again. Such a harvest now writes no guide and is not counted as a failure; a guide already built is kept as it was.

## 1.469.18 -- 16 December 2026, afternoon

- **A guide whose harvest was deleted is gathered again by itself.** When a guide's reader changes after its harvest was deleted as clean and finished, the build used to say only that the guide needed asking for again, a step taken by hand; Dolphin GuideConnect had waited that way since 6 December. harvestQueue (version 13) now gathers such a guide again in the same cycle, and buildGuide rebuilds it from the fresh harvest.

- **An empty gathering keeps the old guide.** If a guide gathered again yields no article, as when a site starts refusing the harvester, the guide already built is kept as it was rather than replaced.

## 1.469.17 -- 16 December 2026, afternoon

- **The braille device guides pass their gates.** Their first build found addresses in angle brackets, a link to a bookmark inside an Orbit manual, and Pandoc's heading attributes in titles; Word manuals are now cleaned of all three. A manual is cut at the heading level that keeps articles to about 1,000 words or fewer, so the Dot Pad X manual's five parts became 22 articles.

- **More of Orbit Research's line, and all of the B2G.** Orbit's download pages for the Orbit Reader Q20 and Q40 and the Orbit Writer sit outside the devices' support pages, so the first gathering missed them; the Orbit Speak, Chat, Teacher and Teacher Remote join too. The B2G's Calculator page, which names only "The NBP Calculator", is no longer set aside.

- **A guide with no article is not published.** OpenAI's help answered Skydive's gathering with Cloudflare's check for a person, even in Edge, so Skydive.htm went out with no article. Such a guide now moves, with its page, to notes\retired, and the build says so. Skydive waits, like Thunderbird, and the check is not worked around.

## 1.469.16 -- 16 December 2026, afternoon

- **A help guide for OneCourt.** OneCourt's tactile broadcast device lets blind and low vision fans follow a pro game by touch. OneCourt has no help centre, so the guide gathers its pages on the at-home device, where to try it live and its preorder terms, with the questions the Detroit Pistons and Brooklyn Nets answer about the devices at their arenas.

- **Three candidates judged for the directories.** Dice World and BrailleDoodle are excluded, since nothing says their makers are blind; Blind Agent is pending until its source is found.

## 1.469.15 -- 16 December 2026, afternoon

- **A help guide for Skydive.** OpenAI's new interface in the ChatGPT Mac app that works in your apps from what you say or type, from its help article and OpenAI's announcement, both drawn by Edge.

## 1.469.14 -- 16 December 2026, afternoon

- **Help guides for six braille device lines.** The Monarch, from HumanWare's support page; HumanWare's other braille devices (the BrailleNote evolve and BrailleNote Touch Plus notetakers, the Brailliant BI 20X and 40X, and the Mantis Q40); Dot Inc.'s Dot Pad X and Dot Pad 320; Blazie Technologies' BT Speak and BT Braille; Orbit Research's braille devices; and National Braille Press's B2G, from the archive of its documents kept by BRLTTY. Each comes from its maker's user guides, and only the newest English edition of each model's guide is used when a site keeps older ones too.

- **Word manuals are gathered.** Most of these makers publish their user guides as Word files, so a harvested Word file is now kept as a .docx, as a PDF is kept as a .pdf, and the guide builder reads it through the kit's own conversion (makeHarvester version 15). Readers for other document-based guides can share the new helpers: documentMarkdownLines, newestDocuments, documentArticles and readDeviceManuals.

## 1.469.13 -- 16 December 2026, afternoon

- **Help guides for three AI devices.** Bee, Amazon's wearable that turns conversations into summaries and to-dos, from its help centre, a public Notion site drawn by Edge; Muse Charm, Meta's keychain-sized device for its Muse agent, from its topic in Meta's help centre, also drawn by Edge; and Plaud, whose devices record and transcribe conversations, from its Zendesk help centre, each article under its device and section. Plaud's reader uses the kit's shared Zendesk tree reader.

## 1.469.12 -- 16 December 2026, afternoon

- **Help guides for Motion and Notion.** Motion, an AI calendar, task and project tool, publishes its help centre with an llms.txt index and Markdown pages, so getLlmsGuide gathers and builds it in one run. Notion's help centre, its reference docs and its guides, is gathered by a new harvester, each article under the topic page that lists it.

## 1.469.11 -- 16 December 2026, midday

- **A harvest stopped by hand is resumed, not finished.** A harvester stopped from the keyboard caught the stop and ended normally, so its gathering was counted as finished: Canva's guide was built from 396 of its pages and the rest of the gathering was set aside. A keyboard stop now ends the harvester with code 130, which the queue leaves unfinished, so the next build carries on (makeHarvester version 14, harvestQueue version 12).

- **JAWS Inspect's guide is rebuilt with its fixed reader.** The build leaves a guide alone when it is newer than its harvest, so the reader fix in 1.469.10 never reached it; the guide's reader is now listed as changed, which rebuilds it once.

## 1.469.10 -- 16 December 2026, late morning

- **ARC's guide reads each page once.** Ten of TPGi's old ARC addresses now lead to Vispero's one ARC page, which the first build read ten times. Pages are now matched by their canonical address; JAWS Inspect's page, which has a guide of its own, and Vispero's general resources page are left out, and JAWS Connect, a free way to hear from JAWS users, is a category of its own.

- **JAWS Inspect's guide passes its gates.** Addresses that its PDF guides write as text, alone or in parentheses, are now links named by their site, and each PDF is one category, named for the guide.

- **Help pages sorted by their breadcrumbs.** Canva's first guide put all 382 articles under Other articles, since none of its pages looked like a topic list. A page's own breadcrumb trail, as structured data or as a marked trail, now names its topic first, and when nearly everything still lands in one catch-all, the log describes three sample pages so the reader can be taught.

## 1.469.9 -- 16 December 2026, morning

- **A site that rations pages ends the run instead of waiting.** Canva's help centre gives about 200 pages and then answers "too many requests", whatever the pace, and the rests of 2, 4 and 8 minutes only kept the run waiting quietly. A harvester may now name its own rests, or none: Canva's has none, so three refusals in a row end its run at once, the other guides are built, and the next build gathers about 200 more. This is makeHarvester version 13.

- **Guides for Canva and Mozilla Thunderbird can be built.** Each article goes under the topic page that lists it: Mozilla's ten Thunderbird topics, and Canva's topic pages, told from its articles by their many links. The build log names the topics found and how many articles each holds.

- **Arke's search page is kept.** It never names Arke, so the harvester had set it aside; any page with words is now kept.

## 1.469.8 -- 16 December 2026

- **Help guides for ARC and JAWS Inspect.** The app-help-guide skill can now gather TPGi's public help for JAWS Inspect, Vispero's tool for testing how JAWS reads a page: its download and support page, its release notes, its Quick Start Guide and license server guide, and the transcripts of its six video tutorials. It can also gather the public pages of the ARC Platform and the free ARC Toolkit, TPGi's tools for testing web accessibility; the ARC Platform's own user guide is open only to account holders. A shared page reader, first written for Federal Mobile Apps, now reads all three, and a reader for plain-text transcripts marks each speaker.

- **A help guide for Arke.** The app-help-guide skill can now gather the help for Arke, a free, open source file manager for Windows that says it works with screen readers, from the readme and documentation pages in its public repository, and build it into a guide: the readme's parts under About Arke, and each documentation page, such as its keyboard guide, as a category of its own.

- **One more verdict in the candidate ledger.** The blind-creators skill's ledger now holds Arke, a Windows file manager that says it works with screen readers, as pending: nothing found says its developer is blind, and the line says what would settle it.

## 1.469.7 -- 15 December 2026, afternoon

- **Federal Mobile Apps is built.** The app-help-guide skill's builder now reads it: each app's pages under the app's name, a long page cut at its sections and a short one kept whole. BARD Mobile's whole user guide is one of its pages. A section only for Android is left out.
- **Three harvesters corrected from their first runs.** Mozilla's support site answered every page with a check that only a browser passes, so Thunderbird's help is now drawn by Edge. Canva's help centre began refusing after 196 pages, so it is now asked for one page every six seconds. FEMA refused Python, so its page alone is drawn by Edge.
- **An address with an apostrophe.** A readme on a branch named with an apostrophe was refused as outside the Blind Apps estate, because the crawler reads %27 as the apostrophe itself. The fence and the builder now accept both spellings.

## 1.469.6 -- 15 December 2026

- **Three new help harvesters.** The app-help-guide skill can now gather Mozilla Thunderbird's help from Mozilla's support site, by its ten Thunderbird topics, and Canva's help centre, in US English only. A third harvester gathers one volume, Federal Mobile Apps: each agency's own page about its free app, listed in federalApps.tsv, since USA.gov no longer keeps a directory of them. The first six are BARD Mobile, FEMA, the IRS app, Mobile Passport Control, the NPS App and VA: Health and Benefits.
- **Every new blind app gets a help guide.** The blind-creators skill's workflow now ends by giving each app added to BlindApps a help guide, by the app-help-guide skill. Perspective Meetings for Windows, added today, joins blindApps.tsv by its user guide.

## 1.469.5 -- 15 December 2026

- **Tidy no longer changes a line that only names a GNU license.** Relicense turns the app's own GNU license claims into MIT. Away from a copyright line, it now changes a line only when that line says the work is by Jamal Mazrui and is released or licensed under GNU, as in "EdSharp by Jamal Mazrui is released under the GNU GPL". Before, any line naming him and a GNU license was changed, so a script that merely described the license of a document it reads was rewritten during tidy, and push then built again.

## 1.469.4 -- 15 December 2026

- **New repository files no longer make push build again.** This is the other side of 1.469.3's fix. When a project adds a new script or data file and names it in RepoFiles.txt, the build ran before tidy let that file into .gitignore, so the build's record left it out. Push then found the file added, ran the whole build again inside its acceptance check, and stopped at the 15-minute limit; DbDo's 72-minute build did so on 14 December. Now every file RepoFiles.txt names counts on both sides, whatever .gitignore says at the moment, so the build's record and push's check agree.

## 1.469.3 -- 14 December 2026

- **Local files no longer make push build again.** A folder newly named in LocalFiles.txt, such as a new database's templates, was counted in the build's fingerprint while git still saw it as new. Tidy then wrote it into .gitignore, so push found those files gone, ran the full build again inside its acceptance check, and stopped at the 15-minute limit. Files that LocalFiles.txt names are now left out of the fingerprint on both sides, so the build's record and push's check count the same files. The cycle that follows such a change no longer needs a second run.

## 1.469.2 -- 14 December 2026

- **A rewritten .gitignore no longer makes push build again.** The fingerprint of a cycle's build counted .gitignore, which tidy and push write again from RepoFiles.txt after the build. When its text changed, DbDo's push found a changed input, ran the full build again inside its acceptance check, and stopped at that check's 15-minute limit. .gitignore is now left out; RepoFiles.txt, from which it is made, still counts.

## 1.469.1 -- 13 December 2026

- **Words that reinforce.** A new checklist, Choosing words that reinforce, makes a rule of what the Homer Suite's own lines do: a description echoes the name it describes, so each teaches the other. The suite page, its guide and its overview walk again say navigate files and directories with FileDir and browse and view pages with HomerView, the wording that echoes Dir and View; 1.469.0 had softened them to organize files and read pages. The homer-docs and homer-ui skills carry the rule.
- **The build no longer moves the templates folder.** A blanket lower-casing had turned the kit's one-time rename of Templates to templates into a rename of templates to itself, done in two steps on every build. For that moment the folder was gone, and a second cycle, started with unlock force while the first was still releasing, packed the kit right then; Inno Setup stopped with "cannot find the file specified". Only a capital-T Templates folder is renamed now.
- **util.iLineLimit, without c_.** The line limit in util.py was named c_iLineLimit, the obsolete form; HomerView's tidy renamed it in its copy of util.py, which then differed from the kit's and failed HomerView's shared-code check. The kit's own name is now the plain form.
- **A missing filter file is reported, not a crash.** The build's check that homerInix.lua matches its copies in Conversion.cs and conversion.py now says the file is missing and which zip carries it, instead of stopping on a Python traceback.
- **Control+K for a link is a sanctioned key.** The menu letters check now knows the exception the suite commands already recorded: K for Insert Link, the link key of Word, Google Docs, Outlook and Markdown editors.

## 1.469.0 -- 13 December 2026

- **KeyLine's conversions are back, in every Homer app.** Jamal's KeyLine command-line toolkit read compiled help files (.chm) and Kindle and other e-books (.mobi, .azw, .azw3, .lit, .pdb), and made Kindle books; the kit now does too, through Calibre, a new optional component that installCalibre installs and Setup offers. Captions (.vtt and .srt) become a readable transcript, with no times or repeated lines, through the new transcript engine, the same in C# and Python. Jupyter notebooks and reStructuredText convert through Pandoc. The route table gains 59 conversions.
- **The build waits for an open Setup.** The first 1.469.0 build failed because HomerDev Setup was started while the new setup program was being compiled, and Setup holds its own file. When a HomerDev_setup process is running, the build now waits up to ten minutes, saying so each minute, and carries on once Setup is finished or cancelled.
- **Inix tables through Pandoc's own filter interface.** exec\homerInix.lua is a Pandoc Lua filter that makes a fenced inix block a table, by the same rule as the kit's pre-processor, so `pandoc -L homerInix.lua` alone gives the table Homer gives, in any format Pandoc writes. Every Pandoc run the kit starts now passes it; its text is held word for word in Conversion.cs and conversion.py, so no app copies another file, and the build checks the three are the same.
- **Pandoc's model as the common schema.** Conversions.md and the homer-convert skill now state the rule: every read, write, import and export follows Pandoc's document model, extended only in ways Pandoc supports, while each conversion still makes the best result Homer can, with Pandoc as the common denominator rather than the ceiling.
- **Summary on the line, details on Shift+F1.** A hint may now hold a summary and then details in Markdown: Shift+F1 says it all without the marks, and pressed twice shows it in a window with each heading, paragraph and list item on its own line (LbcHints.readableMarkdown). The Alternate Menu is the first to use it: each command's line takes the line pattern, "Bold Text (Control+B): Make the selection or the word at the cursor bold", and Shift+F1 adds the command's passage from the app's own guide, found by SuiteCommands.commandDetails, so the details are written once, in the manual.
- **One line per item: Name (details): description.** Util.itemLine, and util.itemLine in Python, make every list line the same way: the name first, the most useful details in parentheses, and any description after a colon. The name and its details keep within 80 characters, the limit of WCAG 1.4.8 and of an 80-cell braille display, by dropping the last details; the description may run on, since the next key cuts it off. The rule is in Checklists.md and the homer-ui skill.
- **Knowledgebases and trails.** The library page names its groups Knowledgebases and Trails, one word like database, and Library.kindWord says a database's kind that way. The registry still writes "knowledge base", which every DbDo already installed reads, and now reads "knowledgebase" too.
- **The Homer Suite in four lines.** The suite page, its guide and its overview walk say what each program is for in the same shape: manage and query data with DbDo, create and edit documents with EdSharp, navigate and organize files with FileDir, and browse and read pages with HomerView.
- **Conversion.routeNames** lists every conversion the table names, for BatCon's KeyLine-style commands.
- **Pandoc and GitHub heading names.** MarkdownEdit can name a heading as GitHub does, as well as Pandoc, for Internal Link and Table of Contents in a README; testMarkdownEdit checks both.

## 1.468.0 -- 13 December 2026

- **Markdown editing in one shared place.** MarkdownEdit gives any Homer app the commands a Markdown writer needs: bold and italic that wrap a selection or the word at the cursor and step past a closing mark, headings 1 to 6 that toggle back to a paragraph, bulleted and numbered lists, the relaxed block quote, links, images, internal links that use Pandoc's own heading identifiers, a table of contents it can refresh, endnotes, and citations from the keys of a bibliography. Each change says what it did. It also guesses a file's type from its content, so a new file is saved as Markdown unless it is plainly a web page, JSON or another format. EdSharp's new Write menu uses it. testMarkdownEdit checks it in the build.
- **Pandoc finds a document's pictures and citations.** A conversion from Markdown now runs in the document's folder with a resource path, so relative image paths work, and adds citeproc when the text cites a source or names a bibliography.
- **Copy Markdown as rich text.** Conversion.copyMarkdownAsRichText puts formatted text and plain text on the clipboard, for pasting into an email.
- **The suite records EdSharp's writing keys.** Save Bookmark is Alt+Shift+B in EdSharp, where Control+B is now bold; the reasons are in Key Decisions.
- **A tutorial step presses one key.** checkTutorial now flags a step with two Key lines, which lost DbDo's Control+F in Tutorial 9; keys pressed on the way belong in Before.

## 1.467.0 -- 13 December 2026

- **Every file can say what it is for, and one reader hears it.** Util.summaryOf gives the one sentence a report, script, macro or settings file says about itself: a report's description, a Description line near the top, or the first comment with the file's own name taken off. A pick list's Shift+F1 can say it for any Homer app. DbDo's 273 template scripts and reports all have one.
- **A macro keeps a description.** Macro files may hold Description in [Global], and save takes one.
- **Reports can have appendixes and links.** eachSorted repeats the records in another order: by title without a leading A, An or The, or by surname. anchor and headingId make the id a heading carries, so a table of contents and appendixes can link to it, in the Markdown and in the Word file Pandoc makes. testReportTemplate checks all three.

## 1.466.0 -- 13 December 2026

- **A walk's accessibility count separates what needs no change.** DbDo's new Database Overview read "38 errors". 36 were list items without the ScrollItem pattern, and 2 were text boxes without the Text pattern. That is how Windows Forms reports its own controls, and JAWS and NVDA read them anyway. Each step now says how many findings are of that kind and lists the others first, and the walk's headline does the same. The scan's advice now covers the Text pattern too.

## 1.465.0 -- 13 December 2026

- **A walk goes on past a page or file the app opened.** DbDo's Tutorial 7 shows an article with Browse HTML, which opens the browser, and its Wish List opens in the editor. The walk stopped at the next step with the browser in front, so the rest of the tutorial was never heard. Now, when a browser or editor window that was not there before the walk comes to the front, the app is brought back and the walk goes on. The page or file is left open, never closed, since it may be one of your own windows, and keys still go only to the app.
- **Exploring compares what a command says only on the same database.** Each build explores a different template, so DbDo's Say Invoke Script named one database's first script, then another's, and was flagged as needing a look though DbDo had not changed. A different answer on a different database is now noted in the log, not flagged.

## 1.464.0 -- 13 December 2026

- **A film you have moved away is not made again.** Each cycle you gather results and logs into temp.zip, which empties those folders. Kit 1.459.0 counted a film missing from results\films as due, ahead of the tutorials never filmed, so DbDo's queue held five films you already had. A film is now made when its tutorial is new, changed or 14 days old; one moved away afterwards is noted in the log and left alone.
- **The live-test log says why no test played.** DbDo's tidy logged "not played this build; the rotation plays one older test a build" for both its tests and played neither. That was right, since the oldest had played a day before and the rotation waits 3 days, but the line read as a fault. It now says the wait and when the oldest played.

## 1.463.0 -- 13 December 2026

- **A walk step may press keys first: Before=.** A tutorial's narration often does something on the way to its key: "Escape. What to read next is a saved script. Alt plus V". The step pressed only Alt+V, so DbDo's Inspect Record dialog stayed open, Alt+V beeped, and the rest of Tutorial 5's film was of the wrong window, with 12 of 19 expected lines unheard. Eleven steps across DbDo's tutorials narrate an Escape they never press. Before= names keys pressed in order, 0.8 seconds apart, before the step's Type and Key. The report and captions show them, and the tutorial tools ignore the field, so the narration stays as written.

## 1.462.0 -- 13 December 2026

- **The build's walks run in a sandbox.** DbDo's film of Tutorial 4 pressed Control+Shift+O and Enter to open JobTrail, got AmericanPlaces, the first template listed, and added a county row to the person's own copy, since every walk the build played used their real per-user folder. Now the kit's `Paths.localAppData()` returns the folder named by the `HomerLocalAppData` environment variable when it is set, and `Paths.userFolder`, Lbc's and Say's per-user paths go through it. recordWalk's new `--sandbox FOLDER` sets that variable for the app it starts and reads the app's logs and a walk's `Open=` path from there. runMacro's live tests and films, and exploreUi's tries, pass `work\<App>-sandbox`. After each walk everything but the sandbox's data and logs is removed, and each data file the walk changed is put back from the project's templates.
- **Type= chooses in a list box.** A list box has nothing to type into, so a walk's "I choose JobTrail" and Enter took whatever was first. Type= now chooses the first item that begins with the text, tells the list's owner as a click would, and skips the End and Shift+Home that make an edit box's new text heard.
- **Explore's scratch copy is in work, not logs.** logs is what gets uploaded, and the RadioTrail copy was 40 MB.

## 1.461.0 -- 13 December 2026

- **Films are framed in WinForms apps too.** recordWalk looked for the MDI client by the class name MDIClient, but WinForms names it WindowsForms10.MDICLIENT.app.0 and a number, so DbDo's first framed film found no table window and was kept whole, 1920 by 1040. The class is now matched by MDICLIENT anywhere in its name, in any case.
- **"The the" is gone.** exploreUi said "The the F2 key family answered as the Homer rules for keys expect."

## 1.460.0 -- 13 December 2026

- **exploreUi tries most of an app's commands, on a different database each build.** DbDo's exploring opened whatever database DbDo last had open, possibly the person's own, so every command that could change a record was never pressed: 203 of its 254 commands. An app may now list templates in `scripts\tests\explore.inix`. Each build copies the next one to `logs\<App>-scratch-explore`, opens that copy in every try, and puts the app's settings file back afterwards. On a copy, the app's own data rules and the settings rule are lifted. DbDo's allowed commands go from about 51 to 174.
- **Two of the kit's word rules were too broad.** "Record" counted as recording sound, which hid Edit Record and every other command naming a database record. "Move" counted as moving files, which hid every cursor move: Cell Up, Column Top, Cursor Grid End and the rest. The sound rule now needs sound, audio, voice, video or the screen after "record". The move rule needs files, folders, items or a selection nearby, so FileDir's Move to Folder is still never pressed.
- **Retired commands are not tried.** A command whose description says it is retired is hidden from the menus, so the Alternate Menu could not find it. DbDo's Say Tables was "not played" and held up the rest of the run.
- **Films are framed on the windows the walk used.** At each filmed step recordWalk notes the active window inside the app and every dialog or menu it opened, and crops the film to them, widened to 16 by 9 and never closer than 960 by 540. DbDo's films had been the whole 1920-by-1040 window, with the table window a small box in a field of gray. If the cropped join fails, the film is kept whole.
- **A walk may refuse filming.** `Film=no` in a walk's `[about]` section, with any reason after it, keeps it out of tidy's films. DbDo's Tutorial 2 narrates the installer, but its keys landed in the station list on film.
- **runMacro leaves explore.inix out of the live tests**, since it sits in `scripts\tests` beside them.

## 1.459.0 -- 13 December 2026

- **recordWalk no longer stops on an unfilmed walk.** The 1.458.0 change for filmed walks dropped the line that scores what a step heard, so every walk with an expected line stopped at its first one. DbDo's itemHints walk stopped with its Open View dialog in front and DbDo left open, so tidy skipped exploring and filming. The line is back.
- **The kit's check finds a name nothing defines.** That mistake compiled, built and released. The kit's build now reads every Python file's symbol tables and fails on any name a function uses that nothing in its file defines. It found one more, a guarded call in checkTutorial, now made plain.
- **A test that opened the app closes it.** When a live test's walk ends with the app still open, and the app was not open before it, runMacro asks the app to close, ends it after 15 seconds if it will not, and logs which window was in front.
- **Feature tests rotate.** A feature test played after every code change for three weeks, passed or not, so DbDo's itemHints walk played in every tidy. Now it plays until it passes once, then joins the rotation of older tests. After two failures in a row it waits in the rotation until its walk changes.
- **Tidy keeps an NVDA add-on's copy of keys.py.** packScreenReaderSupport copies the kit's keys.py into scripts\nvda\appModules\homer every build, and tidy moved it into notes every build. DbDo's notes\other held keys_218.py. It is now kept, and never pushed.
- **A missing film is named as missing.** When a tutorial's film file is gone from results\films, the log says so and when it was made, rather than "never filmed".

## 1.458.0 -- 13 December 2026

- **A filmed walk's report counts what was heard.** recordWalk writes down the screen reader's words after a filmed run, so the film has no pauses, but it scored each step before that, so DbDo's first two films reported 0 of 4 and 0 of 21 expected lines heard over loud, clear recordings. Each filmed step's Heard line and its expected lines are now filled in and scored once the words are written down, and the totals, the console and the release gate's walk check use those scores.

## 1.457.0 -- 12 December 2026

- **The build cycle films the tutorials.** Tidy's live tests now end by filming one tutorial a build with `recordWalk <n> --video`, while the app is closed and a screen reader runs: a tutorial never filmed first, then one whose walk changed, then the oldest film once it is 14 days old. The film is kept as `results\films\<App>-<walk>-live.mp4` with its captions. `logs\<App>-film-<stamp>.log` gives its streams, length and first captions, and four stills beside it show the picture, so the uploaded logs show whether the film worked. ffmpeg is installed when missing. `HomerFilm=0` leaves filming out. The record is `notes\<App>-films.inix`.

## 1.456.0 -- 12 December 2026

- **Control+F2 picks a setting's value in Edit Settings.** `LbcAsk.settingsDialog` takes a `SettingPicker` for each field, and a field that has one answers Control+F2, F4 and Alt+DownArrow with a pick list, as DbDo's record form does; its focus tip says "Control+F2 picks a value." Typing still works. `choicePicker` lists fixed values, each shown as "value (meaning)"; `yesNoPicker` writes Yes or No the way the field already does; `filePicker` opens the Windows Open dialog. EdSharp and FileDir use them.
- **recordWalk --video films a tutorial performed live,** for sighted viewers: the app's window recorded while the real screen reader speaks, the host's lines in real time, and captions naming each key and what was said, as `<walk>-live.mp4` with an .srt beside it for YouTube. HomerDev.md explains it under Spoken tutorials.
- **Control+F2 opens a pick box** made with `addComboBox`, beside F4 and Alt+DownArrow, so DbDo's Settings dialog picks with the same key.

## 1.455.0 -- 12 December 2026

- **The main content of a web page.** `PageHtml.mainContent` finds a page's article in .NET -- its main section, else its article, else the block holding most of its paragraph text -- without menus, banners, sidebars and footers. Speaking a web page through `toSpeech` now gives its title and main content, and `convertMain` saves the main content as a Homer page. It replaces Jamal's KeyLine utilities mainly and mainer, which needed Python's readability packages. Conversions.md explains how it chooses.
- **The suite manifest** lists FileDir's new Save Main Content and EdSharp's new Find Anagrams, both without keys and offered by the Context Menu.

## 1.454.0 -- 12 December 2026

- **Recent lists say the full path on Shift+F1.** A list that shows file or folder names but stands for paths, such as EdSharp's Recent Files and FileDir's recent shortcuts, now says the whole path first when you press Shift+F1, then the size or contents and the date it changed. Each app gets this when it is next built.
- **DbDo's record keys in the suite catalog.** Inspect Record is Control+I in DbDo, beside Control+E Edit Record, so DbDo inverts the marked records on Alt+Shift+I, an exception the catalog now records. FileDir keeps Control+I for Invert Marked. Record Properties is new on Alt+Enter, and Table Properties moves to Alt+Shift+Enter.

## 1.453.0 -- 12 December 2026

- **A Markdown file becomes a full workbook.** Converting Markdown to .xlsx wrote only the first table, every value as text, on one sheet. Now each table is its own worksheet, named by the heading above it. A plain number, such as 1200 or 4.50, is a number Excel can add up; one with a leading zero, such as a zip code, stays text. A cell starting with = is a formula, but only when the file's front matter says `formulas: yes`, so a table taken from someone else's PDF or web page cannot slip a formula into a workbook. The C# and Python versions are compared part by part at every kit build.
- **Homer Markdown is .md only.** The .mdx name is gone from the kit's conversions, inixVert and the conversion skill. Every Homer app makes inix tables in any .md file.
- Conversions.md has a new section, Office Files from Markdown.

## 1.452.0 -- 11 December 2026

From the reports Claude and ChatGPT wrote on Homer's extended Markdown:

- **Inix tables in any Markdown file.** A fenced `inix` block became a table only in a file named .mdx, through EdSharp's own conversions; in a .md file it reached Pandoc as a code block. Every conversion from Markdown, in C# and Python, now makes the tables first, so .md and .mdx convert alike in every Homer app. Conversions.md describes the format.
- **A block inside another fence is left alone.** A help page showing the format in a longer fence had its example turned into a table. Fences now open and close as CommonMark says. A block never closed is left as written and named in the log, where it used to be rendered to the end of the file.
- **The Python twin.** conversion.py has expandMarkdownText, rule for rule the same as Inix.cs, and testReportTemplate checks both against one list of expected outputs.
- **Report scripts that fail are counted.** A `{{js}}` expression that fails still writes nothing, but ReportTemplate's lsProblems now names it, so an app can say so.
- **Reports keep hard line breaks and code.** The tidying after a report no longer removes Markdown's two-space line break or changes anything inside a fenced code block.
- **Literal braces, measured.** testReportTemplate says whether Handlebars.Net prints `\{{name}}` as a literal `{{name}}`, before any document promises it.

## 1.451.1 -- 11 December 2026

- **The menu walk opens each menu afresh.** recordWalk menus went from one menu to the next with Escape and Right Arrow. After Escape, the menu bar stays open, so Right Arrow opened the next menu with its first item already chosen, and the walk's first Down Arrow skipped it. DbDo's walk heard every item after the File menu one step early: 84 of 223 lines were marked not heard, though every item was there. Each menu now opens as the menu reader opens it: Escape twice, F10, Right Arrow to the menu, then Down Arrow.
- **The menu walk tries Shift+F1.** On the first item of each menu, and in the Context Menu (Shift+F10), the walk presses Shift+F1 and records the description it hears, so each build checks the 1.451.0 menu help by ear.

## 1.451.0 -- 11 December 2026

- **Shift+F1 on a menu item.** MenuSpeech.watchHelp watches a menu bar or context menu, and every drop-down under it as it opens, through the ToolStrip's own KeyDown event: while a menu is open Windows Forms sends its keys to the open strip, and Shift+F1, which menus do not use, arrives there as an ordinary key. No hook or patch of the Windows API. Shift+F1 says the selected item's full description, from the app's MenuSpeech.fDescribeItem, else the item's own description, and never nothing. MdiFrame watches its menu bar and describes an item by its KeyMap command; the Context Menu (Shift+F10) watches itself, so every app that uses it gets Shift+F1 there with no change. DbDo, EdSharp and FileDir watch their own menu bars.

## 1.450.0 -- 11 December 2026

- **A report language: Markdown with Handlebars tags.** A new shared class, ReportTemplate.cs, renders a report written as one Markdown file: front matter naming its table, filter, sort and group, then Handlebars tags, with the helpers plural, sum, avg, min, max and js. A tag alone on its line leaves no line, blank lines are tidied, and nothing is HTML-escaped, so whitespace is never syntax. DbDo's Run Report is its first user.
- **getNuGet fetches a pinned package.** scripts\getNuGet downloads one NuGet package at a pinned version, unpacks it once under work\packages, and copies its .NET Framework assembly into exec, so no app writes its own download code. Run before getPdfPig, the assembly gets its binding redirect too.
- **The report language is proved in every kit build.** scripts\testReportTemplate fetches Handlebars.Net 2.1.4 through getNuGet, compiles ReportTemplate.cs with the Roslyn csc, and runs fifteen checks: front matter, standalone tags, plurals, totals, groups, scripts, dollar signs, indentation and escaping.
- **Developer.md's rule for a module needing a package** now follows Homer DRY: a module any app could use stays in the kit, its package pinned and fetched by the app's build, and proved by a test of its own.

## 1.449.0 -- 11 December 2026

- **Thirteen Quill guides.** Reading the second gathering page by page showed two more apps: Quill GitHub, the GitHub Workbench as an app of its own, and QuillPress, the WordPress Workbench as one. Each now has a guide holding its full manual -- the GitHub guide's chapters and the workbench reference, or the WordPress and forms guide -- which had sat in QUILL's guide, so QUILL falls to about 373,000 words. The Scan and Weather product pages now go to their own guides. Left out as well: the maintainers' and code-of-conduct pages, the dictation benchmark and evidence, a live-test log, the accessibility testing and progress notes, and the 0.x release notes. No page is claimed by two guides.
- **A book's chapters are its user guide.** Numbered chapters of the QUILL, GitHub and WordPress guides fell to Overview, or to Questions when a title said security; they now file under User guide.
- **The blind creators ledger** adds Quill GitHub and QuillPress, now in Blind Apps.

## 1.448.0 -- 10 December 2026, night

- **Eleven Quill guides, not six.** The gathering of quillforall.org showed five more apps with guides of their own -- QUILL Cast, QUILL Transcribe, QUILL Studio, the QUILL Media Player and Quill Inkwell -- so buildGuide now makes a guide of each. QUILL Lite's chapters, named lite-guide, now go to QUILL Lite rather than QUILL. Every guide leaves out the archived beta release notes, the appendix listing every emoji, the design notes for developers, the code of conduct and the QUILL Cast audio course's episode transcripts, an audio show rather than help; QUILL's guide falls from 1.16 million words to about 590,000. The GitHub and WordPress workbench guides stay in QUILL as its own features.
- **A setting is not a bare address.** TestRail's guide failed the bare-address gate on "TESTRAIL_HOST: https://yourcompany.testrail.io", an environment setting from the publisher's example. A line that only gives an upper-case setting an address is now read past like code.
- **The blind creators ledger** adds the five new Quill apps, now in Blind Apps.

## 1.447.0 -- 10 December 2026, late evening

- **A help guide for every Quill app.** Community Access publishes a user guide, lessons, a keyboard reference and release notes for each of its apps on quillforall.org. The Quill harvester now starts from every one of those pages, up to 600, and leaves out the EPUB copies, the downloads, the product requirements and the project's own pages. buildGuide makes six guides from the one gathering -- QUILL, QUILL Lite, Quill Radio, Quill Weather, QUILL Scan and Quill Converter -- each taking its own pages by name, with QUILL taking the rest, and each preamble naming its siblings. September's guide had held QUILL and Quill Radio together.

## 1.446.0 -- 10 December 2026, late evening

- **The blind creators ledger adds Quill Scan,** Jeff Bishop's free Windows scanning and reading app from BITS and Community Access, announced on 9 December.

## 1.445.0 -- 10 December 2026, night

- **The blind creators ledger records the Top Tech Tidbits issue of 10 December.** Sina Bahram is included as a developer with Anova Oven Bridge, and Quin Gillespie's MacDirStat is added; Scott Marshall, Marco Salsiccia's Trimatillo, Guest House, Tag Everything, Blind Harp Pro, Ryvo and WordBopper are pending, each with what would settle it. Two aliases are added so later screens match Marco Salsiccia and Sina Bahram.

## 1.444.0 -- 10 December 2026, night

- **The bare-address gate names the line it failed on.** AppHelpGuides published TestRail, Gusto, Linear, Alpha Anywhere and IntelliJ IDEA, 376 guides in all, but buildGuide said only that one line of TestRail's guide carried a bare address. It now logs the first five such lines, as getLlmsGuide does, so the next build shows which one to mend.

## 1.443.0 -- 10 December 2026, night

Every help key shown in the walks.

- **checkTutorial names a help key no walk presses.** Each Homer app binds the suite's help commands -- the guide, the quick start, the history of changes, About, What This Does, Where Am I, the Key Describer, the Alternate Menu, the Context Menu and Play Tutorials -- and a walk that only names a key teaches less than one that presses it. The check reads the app's own keys from its configs and gives a notice, never a problem, for each one no walk presses. DbDo, EdSharp and FileDir now press all of them, walk 9 doing so with the Key Describer on so that each key says what it does and opens nothing.

## 1.442.0 -- 10 December 2026, evening

Two pushes unblocked, a fuller DbDo Library page, and the AI walk brought up to date.

- **Shift+F1's description is the suite's again.** FileDir and EdSharp could not push because their What This Does command, now also describing the item you are on in a list, no longer matched the suite catalog. The catalog in data\SuiteCatalog.inix now reads "Say what the control with focus does, or what the item you are on in a list is", so all four apps agree.
- **A guide page built from its Markdown can be pushed.** The Alpha Anywhere and IntelliJ IDEA guides passed 10 MB as .htm pages, and push refused them as large files. push now lets an .htm through when the .md of the same name sits beside it, since the build wrote it from that source; GitHub's 100 MB limit still stops any file above it.
- **The DbDo Library page says what each database holds.** libraryPage gives every database a Holds line, such as "346 records in 6 tables, searched by full text; 7 views, 3 reports, 6 saved searches and scripts", from the same reader that writes the library's ReadMe, and By the Numbers totals the views, reports and saved searches.
- **Walk 8, Build with an AI Assistant,** now counts 24 Homer Skills, names Claude Code, Codex, Copilot and Gemini, turns on Claude Code's screen reader mode with connectAI --screen-reader, and opens the BlindVibeCoding database in DbDo to find a ready prompt before starting an app. connectAI now says "your Claude Code settings" rather than reading out the settings file's path, which goes to its log.
- **Three files restored** that an earlier delivery missed: the app help guide skill's refusal rules, getLlmsGuide 8, which shows a bracketed address that links nowhere as code, and Log.cs with its constants named in Camel Type.

## 1.441.0 -- 10 December 2026

Shift+F1 on more list items in every Homer app, and three guides.

- **A list that shows names but stands for paths is described by its paths.** When a pick list shows file names and answers with whole paths, as EdSharp's Recent Files, List Favorites and Go to Folder do, Shift+F1 on an item now says the file's size or the folder's contents and when it changed, with no code in the app.
- **A drive is described by its letter.** Shift+F1 on a drive in a list, whether "C", "C:\" or FileDir's "C, Fixed, Windows", says its kind, label, free space, size and file system. A letter that is no drive here says nothing, so another list's single letters are left alone.
- **New describers for every app:** LbcHints.verbHint says what an action on a file's Windows context menu does, such as Run as administrator; LbcHints.sendToHint says where a Send To choice sends the file; LbcHints.valuesHint describes any list of names standing for paths; and Conversion.targetHint says what a target format makes and the tools tried in order. FileDir and EdSharp use them in their own lists.
- **Three guides for AppHelpGuides.** Alpha Anywhere's reader keeps its User's Guide, How To, Troubleshooting and Getting Started, once each by the page's own address, and leaves out the programming reference: 2,175 articles. Gusto's reader keeps 754 articles, placed by the words of their titles, since Gusto's topic pages are drawn by script. TestRail passes its gate: a code block right after a list is now fenced, since an indented one only continued the list's last item, which also shows such examples correctly in every guide.

## 1.440.0 -- 10 December 2026, late night

A quieter UI test, a bounded Alpha Anywhere gathering, and Claude Code's screen reader mode.

- **connectAI --screen-reader** turns on Claude Code's screen reader mode and reduced motion in your own Claude Code settings, where you have not set them already, as blind developers on the BITS Development list recommended. connectAI --remove takes back out only what it added, and --check says whether the mode is on.
- **A short phrase misheard is not a problem.** exploreUi flagged Previous Window because DbDo's "Only this window!" was heard as "Windows window". Under four words the speech recognizer has too little to match, so a low share is noted but no longer flagged.
- **makeHarvester 12: the page cap counts pages already saved,** so a resumed gathering cannot fetch another full cap. Alpha Anywhere's cap is 3,200, just above the 3,050 pages saved before it was stopped, since its search address was leading into the programming reference.

## 1.439.0 -- 10 December 2026, night

Two fixes from DbDo's build of the afternoon.

- **Lone keys are tried together.** exploreUi had chosen the 8 key, whose only command is Shift+8, so the whole try was one command with nothing to judge it against. A key with only one command that may be pressed now joins a family called the lone keys, tried a few at a time like any other family.
- **A live test says truly what changed.** runMacro said every file but the test itself was "gone" when deciding whether an older test should play. It took the test file's own fingerprint last, which left the wrong file list behind; it now takes it first.

## 1.438.0 -- 10 December 2026, evening

The first gathering of the guides asked for at noon.

- **IntelliJ IDEA's section indexes worked:** 27 read, 1,276 pages gathered in 27 sections, 1.3 million words. One line stopped the build: the Code With Me page shows an invitation's shape as an address in brackets, cut short with dots, that links nowhere, and the gate counted it as a bare address. getLlmsGuide version 8 makes such an example inline code, as written. The pages are saved, so the next build only builds.
- **TestRail** was read from its Zendesk listings in eight requests, as its 579 articles fit in six pages of the listing.
- **SAP Concur is refused, with evidence,** in refusal-rules: the Help Portal and the Community refuse every crawler in robots.txt but named search engines and AI bots, the in-app help needs a company sign-in, and the rest is training or a missing page.
- **Alpha Anywhere is gathering** through its search addresses, as makeHarvester version 11 allows; its harvesters now say version 11 in their logs. Its reader comes after the harvest is seen.

## 1.437.0 -- 10 December 2026, late afternoon

UI testing redone, at Jamal's request: a few tests a build, new features first, one family of keys at a time, scrutinized.

- **Live tests: new features first, old tests now and then.** Every test in an app's `scripts\tests` played whenever its code changed, which is every build, so DbDo's JobTrail walk and Say basics took most of each tidy and taught nothing new. Now a test plays when it is itself new or changed; a feature test, with `New = yyyy-mm-dd` in its header, also plays after any code change for three weeks; and one older test a build plays as a guard, the one played longest ago, at most every three days. `notes\<App>-liveTests.inix` records each test's last play; the first tidy with this kit reads the old record from the fingerprint store, so it does not play everything at once.
- **exploreUi tries one family of keys a build.** A family is the commands whose first key shares a base key (J for Control+J, Control+Shift+J and Shift+J; F1 for Shift+F1 and Control+F1), the navigation keys together, or the commands with no key. A family holding a command new to the key file goes first; otherwise one is chosen at random among those not yet tried in this round, so none comes back until every family has had its turn. Three members are tried by default (`HomerExplore`), and only from that family.
- **The family is judged as a whole,** against the Homer key rules: a Shift+letter key says and never acts; a Say command speaks; keys that differ only by Shift answer alike; a member that goes silent or closes the app while the rest answer is named. Findings are said, logged, put in the ledger as needing a look (`finding=`), and listed first in the report.

## 1.436.0 -- 10 December 2026, afternoon

- **Shift+F1 on an item of a pick list says one sentence about that item, in every Homer app.** Jamal asked that Shift+F1, with focus on an item of a list such as Open View's, give a one-sentence summary of that item, to help decide whether to open it. Lbc already looked up a hint for the selected item, but only DbDo's Open Table and Open View filled one in. Now a list's item is described by, in turn: the hints the list was given; a describer the list was given (`LbcHints.setItemDescriber`), asked only when Shift+F1 is pressed, so a hint that costs a query or a look at the disk costs nothing until wanted; the app's own describer for all its lists (`LbcHints.appItemDescriber`); and, with no code at all, the item itself when it is the path of a file or folder that exists, which says what the folder holds or the file's size, and when it changed. ListBox, CheckedListBox, ComboBox and ListView are all read.
- **One sentence, not the list's keys after it.** An item's hint is now the whole answer; the keys that work in a list are still said by Shift+F1 when the list has no item hint.
- **pick, listDialog and pickValue take a describer** (`fHint`), so any app's pick list can describe its items. Special Folder says where each folder is and what it holds. Current Windows (F4) describes each window through `Mdi.windowHint` when an app sets it, and otherwise from a file or folder its title names.
- **homer-ui** now gives Shift+F1 as What This Does and Control+Shift+F1 as History, as the apps have had them since 7 November, and says how to give a list item hints.

## 1.435.0 -- 10 December 2026, afternoon

More help guides asked for: Gusto, Linear and Cursor.

- **Linear.** Its llms.txt has four sections, and every page on linear.app answers as Markdown. Documentation and Learn are gathered; the company's Website pages and its Developers pages, which are programming interfaces, are left out.
- **Gusto.** Its own help centre at support.gusto.com is gathered from its site map and its hubs. Hub pages link each article by number alone as well as by number and title, so only the titled form is inside the fence, and each article is saved once. Its reader is written once the first harvest is seen.
- **Cursor is Grok Build.** SpaceXSI renamed Cursor on 30 November 2026, and the GrokBuild guide, gathered on 9 December, says so in its first sentence, so nothing new is asked for.

## 1.434.0 -- 10 December 2026, noon

Help guides asked for: JetBrains, Alpha Five, Mercury, TestRail and Concur.

- **IntelliJ IDEA, for JetBrains.** IntelliJ IDEA is the base of JetBrains' other IDEs, and its llms.txt lists section indexes rather than every page: 28 pages and 27 indexes, each holding a section's pages. getLlmsGuide version 7 reads each section index ("sSubIndexPattern"), files its pages under the section's name, and saves the expanded index as llms.txt, so the build reads it like any other. Release notes are left out.
- **Alpha Anywhere, for Alpha Five.** Alpha Five became Alpha Anywhere. Its Getting Started, User's Guide, How To and Troubleshooting pages are gathered; the Reference (the Xbasic and JavaScript programming interfaces) and the Release Notes are not. Its reader is written once the first harvest is seen.
- **makeHarvester version 11.** Every path is percent-encoded as it is cleaned, since Alpha Anywhere's addresses have spaces, which Python refuses to request; an address already encoded comes out the same. An estate may name query fields to keep ("sKeepFields"); Alpha Anywhere keeps "search", because its guides list their children through the site's search address.
- **TestRail.** A Zendesk centre of 579 articles. The User Guide, Integrations and Test Automation are kept; the API Manual, the Server Guide and the Release Notes are left out, as its preamble says.
- **Mercury was already gathered,** on 20 November, so it is not asked again.
- **SAP Concur, probed first.** Its community's robots.txt refuses every crawler but named search engines and AI bots, SAP's Help Portal refused a fetch, and the help inside Concur needs a company sign-in. A getLlmsGuide probe records what six likely addresses give this computer, so the next step can gather from one or refuse with evidence.

## 1.433.0 -- 9 December 2026, after midnight

- **kdpSubmit stops pressing Publish on a book KDP already took (version 54).** Blind Vibe Coding's update was uploaded and Publish pressed four times on 9 December. Each time KDP stayed on the Pricing tab, and the Bookshelf listed the title with no status label the script could read, so each run called the outcome unknown and the next build_release submitted the book again. At 19:35 KDP sent the setup page back to the Bookshelf, its way of locking a title under review, and that too was called unknown because no status could be read. A redirect to a Bookshelf that lists the title is now a review lock, so the book's unanswered Publish is marked as taken and is not pressed again. When no status label is found, the page's own text after the title is read for a status word and logged, so the Bookshelf reader can be fixed from the next run.
- **PodcastDirectories pushed the 32 corrected pages,** LibriVoxAudiobooks.htm among them, through 1.432.0's rule for a large file already published.

## 1.432.0 -- 9 December 2026, midnight

- **A large file already published can change.** PodcastDirectories' push stopped on its 13 MB LibriVoxAudiobooks.htm when the duration repair rewrote it: the 10 MB guard, meant for a fetched or recorded file swept in by mistake, took the change for a new file and refused the whole commit of 32 pages. A file git reports as changed (status M) is already in the repository, published on purpose once, so push now lets it through and logs it; a new large file still needs its exact path in RepoFiles.txt, and GitHub's 100 MB limit still stops either. The collection's next build copies the new push.cmd into its scripts folder.

## 1.431.0 -- 9 December 2026, near midnight

Every agent skills.sh names can take every Homer skill as it is.

- **The standard, checked.** All 24 skills meet the Agent Skills specification that every one of those agents follows: a name of lower-case letters, digits and hyphens that matches its folder, a description of what the skill does and when to use it under 1,024 characters, a license, and metadata whose values are all text. `npx skills add JamalMazrui/HomerDev` finds them in .claude/skills and copies each SKILL.md unchanged into the folders of more than 40 agents, so one file must suit every agent's reader.
- **One-line descriptions.** 21 descriptions were folded YAML blocks (`description: >-`), which a reader that takes the front matter a line at a time would read as ">-". Each is now one line, quoted only when it must be, and with no escape a simple reader would leave in: quoted phrases inside a description use curly quotes, and homer-books names "the configs folder's books.inix" rather than a backslashed path.
- **A short description for each skill,** in `metadata.short-description`, which Grok Build shows beside the skill.
- **agents/openai.yaml for each skill,** as convention-walking-guide already had: a display name, a short description and a default prompt (the "Try asking" line from the book's Appendix E), which Codex and the ChatGPT desktop app show.
- **checkSkills keeps it so.** A folded description, a backslash escape in a quoted description, a missing short-description, or a missing or incomplete agents/openai.yaml is now a problem the build reports.
- **HomerReport's rename note names the right folder.** The duplicate issue is gone (11, not 12), but the note said "HomerScribe's remote, jamalmazrui/HomerScribe, now leads to jamalmazrui/HomerScribe", naming whichever folder was read second. It now names the folder whose remote still has the old name, HomerDescribe.
- **Line endings stay CRLF,** the Homer encoding. The two readers that matter most, the Agent Skills reference library and the skills.sh installer, both accept CRLF.

## 1.430.0 -- 9 December 2026, late night

- **TRAE's guide is in.** The arcosite mode's first real run gathered 86 TRAE articles from the page tree and passed every check.
- **GitHub's code tabs no longer leave blocks open.** GitHub's pages open each code-language tab with `<div class="ghd-codetab" ...>` and words after it on one line, and close it on a line of its own. 1.428.0 dropped the lone closing tag and kept the opening line, so newer Pandoc warned of blocks left open to the end of the Copilot guide. Such a line now keeps only its words, as a bold label ("**TypeScript**") when the tag called them a heading. Rebuilt here from this run's pages: the Copilot, Codex, Kilo Code and TRAE guides build with no Pandoc warning.

## 1.429.0 -- 9 December 2026, night

- **Durations read as clock times.** Feeds that give an episode's length in seconds left "Duration: 1629" on 32 podcast directories, among them On Purpose and The Global Story: Super Intelligence. buildDirectory now writes 27:09 (or 1:37:22 past an hour), and PodcastDirectories' build_release rewrites the pages already built, .md and .htm alike, logging each page it changes. A page holding no such number is left alone, so the repair runs once.
- **The Global Story's AI week is in.** The episode filter from 1.428.0 kept exactly the five Global Backstory episodes, 16 to 20 November, out of the daily feed.

## 1.428.0 -- 9 December 2026, late evening

What the second tries taught, and a way to pick one series out of a bigger podcast feed.

- **Kilo Code's guide is in.** It built from its own index file: 186 articles in 28 categories, all checks passed.
- **Trae gets a guide.** The second probe showed that each Trae article's text is inside its own page, as data in Lark's "delta" form, and that every page carries the whole page tree. getLlmsGuide's new "arcosite" mode reads the tree as an index, fetches each article and turns its text into Markdown: headings, numbered and bulleted lists, bold, code, links, tables, tabs and columns, with each button name filled in where the page shows it. Tested on the two saved pages: the converted text matches the publisher's word counts, and a full build from them passed every check. The Policies section, mostly a 45,000-word list of open-source licences, is left out.
- **Copilot's footnotes, properly this time.** 1.427.0 gave each article's notes labels of their own, but Pandoc's reading of each article then numbered them from 1 again. The labels are now given after Pandoc reads the article. Rebuilt here from this run's pages: no warning, and all 33 notes link.
- **Codex's demo blocks no longer swallow the guide.** Codex's pages hold interactive demos as `<div>` tags opened over several lines and never closed in the Markdown copy, so newer Pandoc read each as a block to the end of the guide. Lines that are only layout tags are dropped and the words between them kept.
- **A web page is not a robots file, with a byte-order mark too.** The check missed an answer that began with one.
- **A series inside a bigger podcast feed.** The kit's podcast harvester now reads three optional keys in a show's section of data\addShows.inix: episodes= (a pattern matched against each episode's title and summary), from= and to= (dates). It keeps only the matching episodes, logs each title it keeps, and writes nothing when none match. The Global Story's AI week, which has no feed of its own, is the first show to use them.

## 1.427.0 -- 9 December 2026, evening

What the first run of the coding-agent guides and the day's HomerReport taught.

- **Kilo Code's guide builds again.** All 186 pages failed on the first run: Kilo's index links each page to a Markdown address that now answers "not found". The same index file carries every page's full text after a "## Source:" line, so getLlmsGuide (version 6) takes the pages from there and fetches only what is missing. Tested on the index from this run: 186 articles in 28 categories, all gates passed, with no page fetched.
- **Markdoc tags become plain Markdown.** Kilo writes tabs, notes and pictures as `{% tab %}`, `{% callout %}` and `{% image %}` tags. A tab's label and a note's kind and title become a bold line, a picture becomes a Markdown picture, and other tags are dropped, so no tag reaches the guide.
- **Footnotes stay with their article.** Two GitHub Copilot pages each had a note [^9], so Pandoc warned of duplicate notes and sent both readers to one. Each article's note labels now start with its page's path.
- **Fenced blocks of four colons are read.** Two Codex pages opened blocks with four colons, which Pandoc read as a block left open to the end of the guide.
- **A web page is not a robots file.** docs.trae.ai answers every address, robots.txt included, with its 1.9 MB app page, which the log copied line by line into every guide's archive. Such an answer is now one log line.
- **Trae's second probe keeps what it finds.** The first probe showed that Trae's 85 English articles are listed as data inside its app page, without their text. The second asks for two articles and keeps each answer whole as a .txt ("bProbeSave"), so the next step can see where an article carries its text.
- **A program's window never just vanishes.** HomerScribe issue 1: a user pressed OK to transcribe an mp3 and the window closed without a word. Log.cs already wrote such a crash to the log; now a program with a window also says, in a Windows message box, that an error closed it and where its log is.
- **HomerReport says why a draft is missing.** Every reply draft failed with "Not logged in", because Claude Code is not signed in on this computer, yet the report said each issue had a draft. homerIssues now stops at the first such answer, and the report says how many issues have no draft and why, with the one step that fixes it.
- **A renamed repository's issues are listed once.** C:\HomerDescribe's remote still names HomerDescribe, which GitHub answers as HomerScribe, so one issue was listed twice and counted 12 for 11. Each issue now carries the repository its own address names, and the report keeps one copy and notes the rename.
- **A picture in an issue is named, not spelled out.** A screenshot came out as "!image(https://...png)"; it now reads "(a picture)".

## 1.426.0 -- 9 December 2026, afternoon

Learnings from the Community-Access accessibility-agents project's Markdown and desktop skills, read beside homer-quality and homer-gui-test. Most of what they check, the kit already did through extCheck's rules; these are what it lacked.

- **Five more Markdown checks,** in Quality.cs (so extCheck gains them) and in the Python checker alike, each a finding for a person:
  - EmojiInHeading, EmojiBullet and EmojiSequence: a screen reader speaks an emoji's whole name.
  - DiagramWithoutDescription: a Mermaid diagram with no paragraph before it saying what it shows.
  - TableWithoutIntroduction: a table with no sentence before it and no Pandoc caption after it.
  - BrokenAnchorLink: a link to an anchor no heading has, worked out as Pandoc makes identifiers, since a Homer page is the .htm Pandoc builds. Pandoc keeps periods and GitHub drops them, so the two disagree on headings like "Steps 1.2".
  - SameLinkTextDifferentTargets: the same link words for two different places.
- **More vague link words:** download, more info, open, see more, start, submit, that and view.
- **uiCheck takes Focus=,** checked after Escape, so a test can open a dialog, close it and confirm focus came back. It reads focus through recordWalk's own focusNow, so the two tools agree.
- **recordWalk's report names the screen reader running,** since JAWS and NVDA behave differently and a walk is run under both before a release.
- **A colors check in the shared check:** a warning when an app's own code sets a fixed back or fore color, which a Windows contrast theme cannot change.
- **The skills say so.** homer-quality lists the new rules and what was considered and not adopted (em dashes rewritten, scores and grades, a per-project emoji mode, guessing at ASCII art), with reasons. homer-gui-test documents Window= and Focus= in walks and gains "Focus, contrast and two readers".

## 1.425.0 -- 9 December 2026

- **Help guides for the coding agents skills.sh names.** getLlmsGuide (version 5) gains eleven products: Amp, Cline, Factory Droid, goose, Google Antigravity, Grok Build (Cursor until 30 November 2026), Kilo Code, OpenAI Codex, OpenCode, Windsurf and Zed, plus Claude Code's own documentation site (ClaudeCodeDocs) and GitHub Copilot. Trae is asked about first: its documentation address could not be verified, so a probe records what each address answers and builds nothing. Roo Code is left out, since its documentation now leads to a notice that the extension shut down on 15 May 2026.
- **More index shapes, as options rather than scripts.** A product may now say that its index links pages by relative address, that its headings go five levels deep, where its index ends, which other host serves its Markdown, that the page's own address is in a query value, that its Markdown is at the address as given, that the page itself is read when its Markdown copy does not answer, that its categories come from the heading under the section or from its path, and that a word is taken off the front of each section name. A page list served by an interface (GitHub's) is a mode of its own. The docstring lists every option, and the app-help-guide skill says when to reach for them.
- **The manifest names each page by its own address**, so a page whose Markdown came from somewhere else is still found by the address other pages link to.
- **A category that repeats its section's name** ("Getting started: Getting started") now gives the section's name once.

## 1.424.0 -- 8 December 2026, evening

- **/default finishes in one run.** An installer started with /default no longer tries to start itself again silently. On the author's computer Windows refused that every time -- Exec, the shell and a copy in the temporary folder all met "Access is denied" -- and the fallback did the whole job each time: every page skipped, the components checked before the last page, the last page finished with every box as marked by default, and the program started. So the fallback is now the way: one run, one approval, one log, and no lines in it saying something failed. homerStartForDefaults keeps the old code behind a two-line rollback. FinishPage.md says so.
- **The library's front page says what each database holds and does.** publishLibrary reads each database and adds a line under its entry: how many records in how many tables, whether it is searched by full text, and how many views, reports and saved searches and scripts it carries, with its statistics and graphics examples. The line comes from the database itself, so the page never disagrees with it.

## 1.423.0 -- 8 December 2026, afternoon

- **CopyFile, not FileCopy.** Inno Setup 6.5 renamed FileCopy, and every app's build showed the compiler's hint about it from HomerComponents.iss, where /default copies the setup file before starting it again.
- **DbDo's Clear Field and Undo in SuiteCommands.inix.** [DbDo clearField], Control+Backspace, sets the current field to its starting value with no question, as Control+Backspace erases a word in any text box. [DbDo undo], Control+Z, was Undo Delete; it now puts back whichever came last, a cleared field or a delete command's records, as Undo does in EdSharp.

## 1.422.0 -- 8 December 2026, late morning

- **One way to read source paths, in every launch app.** The new Sources class in Paths.cs, and the same functions in paths.py, read a Source paths box, a command line and a list file. 2htm, BatCon, extCheck, HomerScribe, urlCheck and urlFido each had a splitter of their own, and LaunchDialog.sourcePaths had another. The rules:
  - Semicolons and new lines separate sources, and spaces do not, so a path is typed as it is, with no quotes. Quotes are still accepted, and an older list separated by spaces still reads when every word is a source.
  - The file system decides what a source is: a folder (all its files, as if \* followed), a file, or a pattern. Then the shape decides: @ and a file is a list of sources, one a line; a scheme or a domain is a url.
  - A domain such as acb.org is read as https://acb.org, and reachableUrl tries https://www. and then http:// when it does not answer.
  - A name ending in a common file extension, such as notes.txt, is never taken for a web site.
  - A domain that moved is mended with a note: wbu.org, saved by older versions of urlCheck and urlFido, becomes wbu.ngo, the World Blind Union's domain now.
- **The launch dialog uses them.** sourcePaths reads the box by these rules, Browse local source writes its picks joined by semicolons without quotes, the start folder is the first source, and the standard Source paths tip says so. help\LaunchDialog.md has a new section, "How sources are read", and the homer-launch-dialog skill points to it.

## 1.421.0 -- 8 December 2026

- **Open View joins the suite's commands.** SuiteCommands.inix gains [DbDo openView], Control+Shift+T: a list of the database's views, read-only tables it computes, each opened in a window of its own. Open Table (Control+T) lists tables only. T stays the letter for a table, and Shift marks the read-only kind, as a view is a table you can read but not change.
- **SQL views in the homer-db skill.** references/conventions.md gains a section on views: named view_ plus snake_case words saying what one row is and how rows are grouped, ordered inside, joined across tables through maps, described in defs, plain SQLite only, opened read-only, and tested by the build. The retired views table is marked retired there, so the two are not confused.

## 1.420.0 -- 7 December 2026, evening

- **recordWalk hears "1 of 4" in "104".** The JobTrail walk failed again at its seventh step: the reader said "Record 1 of 4", DbDo's log had it, and the recognizer wrote "record 104". A heard three-digit number with 0 in the middle now also counts as its first digit, "of" and its last.

## 1.419.0 -- 7 December 2026, late afternoon

- **One build per cycle.** An app's accept.inix runs its build as a check, so push's gate built DbDo a second time with the same files: 8 minutes in the build step, 6 more inside push. build_release now runs `check --record-build` after its build passes, which records the fingerprint of every file git carries; the gate counts an accept check that runs the app's build.cmd as passed while that fingerprint still holds, and builds again when tidy or anything else changed a file, or with --fresh or --build. push run on its own still builds.
- **No more c_ constants in the kit's scripts.** recordWalk, runMacro, exploreUi and homerIssues used the obsolete c_ prefix, so every project's tidy renamed them in its copy, and the next build copied the kit's back: a change in every cycle, which alone would make push build again. The kit's copies now use the plain names, as do the blind-creators scripts of 1.418.0.
- **The Homer full-text index.** homerFts gains conform, conformPlan, describe, defaultRank, setRank and recommend. An index indexes the table's notes and tags, stores its rank (a title or name 10, tags 2, others 1, a builder's own weights kept), uses no prefix index -- the default is now none, as the knowledge-base checklist ruled and every shipped index had -- and keeps its three triggers. recommend says a table should have one when it has a long-text field of its own or 500 records averaging 200 characters of real text. Homer.Fts in C#, which DbDo's Search index uses, now makes the same index, with no prefix and its rank stored.
- **checkDb judges full-text indexes.** It warns when an index is not yet the Homer index, saying what differs, and when a table that should have one lacks it. Its maps-trigger findings now read "after an edit" and "after a deletion".
- **Indexes, written down.** homer-db's conventions now say which indexes DbDo keeps and which it retires, and why: DbDo reads a table whole, so an index serves a filter, a saved query's sort, a join or a trigger, never the grid.
- **HomerView's keys.** homer-ui records Jamal's ruling: the suite's keys are chosen for DbDo, EdSharp and FileDir, and HomerView, a layer on a browser, reaches the same command with the screen reader's key added where the browser owns the plain one (NVDA+F12).

## 1.418.0 -- 7 December 2026, afternoon

- **A newsletter review, written down so it can be repeated.** The blind-creators skill now covers the whole job Jamal gave by hand on 7 December: screening issues of an access technology newsletter for creators and works the directories should add, verifying them, and writing them into the pages and DbDo's BlindCreations.db. Its new references/newsletter-review.md is the procedure, and its SKILL.md names the work lists (Blind Apps, Blind Books, Blind Skills) and the MyPages layout beside the four people lists.
- **newsletterCandidates screens an issue.** It reads saved issues (a web page goes through the kit's conversion), splits them into items, matches each against the people and works the pages already hold and against the ledger, and writes a report of the items to look at: new works by listed creators, possible new creators, possible lessons, items judged before, and works already listed. Dated event listings and sponsor sections are skipped. On the three issues reviewed it set 66 of 198 items aside for a look, among them every candidate found by hand.
- **A ledger of verdicts.** references/candidate-ledger.md records every candidate's verdict (include, pending with what is missing, or excluded with the reason) and the handles that stand for listed people, such as @TheQuinbox for Quin Gillespie. The screen reads it, so next week's review picks up the pending leads instead of searching again.
- **addEntries writes an addition everywhere it belongs.** From a short additions.inix it adds an app to Blind Apps under its letter with its platform, category and developer appendix lines and link reference (a new developer gets a new appendix section), a developer or presenter with the table of contents and appendix lines, and then every count. Run on the published pages with the day's three additions, it reproduced the hand-made Blind Apps exactly.
- **appStats computes Blind Apps' numbers.** The whole By the Numbers section -- platforms, categories, AI, languages, other technology, sources and the most prolific developers -- now comes from the entries. It found that the hand edit had left Media and listening below a smaller category; the developer page's numbers, likewise computed, corrected "9 have five or more" to 10 and its Windows count to the 91 Blind Apps gives.
- **buildCreators matches the published page again.** It kept only three works per person, so Doug Lee's scripts were dropped and the page was being patched by hand; it now reproduces what each source shows. It no longer writes a level-one heading the front matter already gives, reads MyPages' pages\<Name>\<Name>.md layout as well as a flat folder, and ends a description cut before "see the full entry" with a period instead of a semicolon.

## 1.417.0 -- 7 December 2026, early afternoon

- **Soundalikes count as numbers in a walk.** At JAWS's rate the recognizer wrote "free rows" for "3 rows", and DbDo's JobTrail walk scored the line as missed though DbDo said it. recordWalk now reads won, too, free, for and fore as 1, 2, 3, 4 and 4, on both sides, so a walk whose own line has "for" still matches.

## 1.416.0 -- 7 December 2026, noon

- **TEXTTIME is a time of day; TEXTDATETIME is a date and time.** At Jamal's request, after research: SQLite stores dates and times as ISO text, and SQL, HTML's input types, .NET's DateOnly, TimeOnly and DateTime, Django and SQLAlchemy all say "time" for a time of day and "datetime" for both. TEXTTIME had meant a date and time, as added and edited hold. Now TEXTTIME is HH:MM or HH:MM:SS, for a meeting's start, and the new TEXTDATETIME is YYYY-MM-DD HH:MM:SS, for added, edited and any date with a time. All are TEXT, so renaming a field's type changes no stored value. ColumnTypes and its Python twin list both; the conversion scripts and the homer-db skill make added and edited TEXTDATETIME; checkDb passes TEXTDATETIME and warns on an older TEXTTIME added or edited; checkTypes logs what the database driver makes of TEXTDATETIME on every build.
- **effectiveType.** `ColumnTypes.effectiveType(declared, column, sample)` and its Python twin read an older TEXTTIME named added or edited, or holding a date, as TEXTDATETIME, so a database not yet retyped is read rightly.
- **TEXTFOLDER, and TEXTPATH a file.** TEXTPATH had meant a file or a folder. Now TEXTPATH is a file's path and the new TEXTFOLDER a folder's, so a program can offer the right picker.
- **pickFile and pickFolder.** `LbcAsk.pickFile(title, current)` picks a file in the Windows Open dialog. `LbcAsk.pickFolder(title, current)` picks a folder in the same dialog, whose file name box says "Choose this folder", rather than the older folder tree, which is slow and awkward with a screen reader. Both start where the current value points and return null when cancelled. `openFileDialog` now uses the title it is given.

## 1.415.0 -- 7 December 2026, late morning

- **pickValue: a list that opens on the field's own value.** `LbcAsk.pickValue(title, label, values, shown, current)` picks one value for a field, with an optional second list for what each value is shown and spoken as -- Yes and No for 1 and 0, say -- while the value itself is returned. It always opens on the current value, never on the pick remembered from another record, since the field's own value is the one being changed. Returns null when cancelled.
- **pickDateTime asks for a year, or a year and month, alone.** A new overload takes the number of date parts: 3 a whole date, 2 a year and month, 1 a year, 0 none. A catalog date such as 1952 or 1952-06, or a whole-number year field such as born, gets just the lists it needs, and the dialog is titled Pick Year for a year alone. The older overload still works.
- **Why list boxes, not the calendar.** Research for Jamal on 7 December 2026: WinForms' month calendar and date-time picker have had screen reader gaps (Narrator did not speak the date while arrowing the calendar until the control moved to UI Automation), and a U.S. government usability study found date pickers and combo boxes caused major friction for people using assistive technology. List boxes are the best-supported control there is, so every kit picker is made of them.

## 1.414.0 -- 7 December 2026, afternoon

- **A date and time picker for every app.** `LbcAsk.pickDateTime(title, date, time, current)` opens a dialog of list boxes -- Year, Month and Day for a date, Hour, Minute and Second for a time -- and returns the value in SQLite's text forms: yyyy-MM-dd, HH:mm:ss, or both with a space between. Years run newest first, from ten years ahead down to 1900 (wider when the current value lies outside that range); the other parts run from low to high, in two digits. Each list starts on the part of the current value, else of now, and Day holds only the days of the chosen month. Month keeps Alt+M; Minute has no access key beside it and takes Alt+M in a time alone. OK or Control+Enter returns the value; Cancel or Escape returns null. Each part is selected again after the lists are built, so a list's remembered last pick never overrides the value being edited. DbDo is the first user.
- **Number words count as digits in a walk.** The recognizer writes a small number sometimes as a digit and sometimes as a word: the JobTrail walk heard "three rows" for "3 rows" and "one to four" for "Record 1 of 4", and scored both as missed. recordWalk now reads zero through twenty as digits on both sides, so those two lines score 100% and 75%, both above the 60% a line needs.

## 1.413.0 -- 7 December 2026, morning

- **The check at launch always answers.** At Jamal's revision, an app now says "F11 to elevate" when a newer release is on the web, and "Latest version" when it is the newest, four seconds after its window opens; offline, it still says nothing. Since every launch now speaks, the kit's test scripts -- recordWalk, uiCheck, the Axe scans and testMacro -- set HomerLaunchCheck=0 for the apps they start, so no version answer lands in a walk's recording.

## 1.412.0 -- 7 December 2026

- **Shift+F5 runs what is at the cursor, in every Lbc text box.** As EdSharp's Run at Cursor always has, it takes the selection, or else the run of characters at the cursor between spaces, tidies it into a web address, an email address, a file or a folder, shows it in a box to confirm or change, and starts it. A new LbcRun class holds it, LbcForm runs it on Shift+F5 when a text box has focus, ahead of any app command, and EdSharp's Run at Cursor now calls it, so it is one piece of code everywhere.
- **EdSharp gets Go Back and Go Forward.** Its Next Chunk and Previous Chunk, never used, are retired, and Alt+RightArrow and Alt+LeftArrow go forward and back through the windows visited, as in DbDo and FileDir. The suite's command list records both changes.

## 1.411.0 -- 6 December 2026, afternoon

- **Every Homer app tells you when a newer version is out.** Elevate's configure now starts a check in the background. When a newer release is on GitHub, the app says "Press F11 to elevate version." four seconds after its window opens; when it is the newest, or the computer is offline, it says nothing, and a command-line run, which opens no window, stays silent. The answer is kept for an hour, so a build's many test launches do not use up GitHub's sixty unsigned questions an hour; F11 always asks afresh. Python's elevate does the same. Any app that configures Elevate gets this with no change of its own.
- **Back and forward through the windows visited, in every Homer MDI app.** A new WindowHistory class in Mdi.cs keeps the windows visited, as a browser keeps pages; Alt+LeftArrow goes back and Alt+RightArrow forward. A window counts as a visit only once it has stayed in front a third of a second, which fixes FileDir: Go to Quick Folder closes a window and opens Quick, Windows brought another window to the front for an instant in between, and Alt+LeftArrow went there instead of to the folder you left. MdiFrame offers Go Back and Go Forward to every app made with newHomerApp --mdi; FileDir and DbDo use the class from their own frames.
- **/default works by its backstop.** The 12:08 run of DbDo_setup -default could neither start a copy of setup (the setup file could not even be read for copying) nor the setup file itself, so the finish page finished itself, with no key pressed, as 1.410.0 arranged.
- **A walk leaves the app as it found it.** After the JobTrail walk, DbDo remembered the walk's scratch copy as its last database, and every later start, your own included, opened that copy in logs. runMacro now saves the app's settings file before a walk with a scratch copy and puts it back after.
- **A walk's first step is not other sound.** Every walk said other sound played at one step, always the first: the screen reader reading the window that had just opened. That sound is now logged, not counted or said.
- **Native libraries are named as such.** getPdfPig said it "could not read the version of" nvdaControllerClient.dll, sqlean.dll and SQLite.Interop.dll; they are native code, with no .NET version and no need of a redirect, and it now says so.

## 1.410.0 -- 6 December 2026, midday

- **/default finishes without a key, even when setup cannot start again.** "DbDo_setup.exe -default" skipped every screen up to the finish page, but Windows said "Access is denied" both times setup tried to start itself again silently, once directly and once through the shell, so the finish page waited for Enter and the run seemed unaffected by the switch. Two changes. Setup now copies its own file to the temporary folder and starts the copy, since the refusal was for the setup file that the first copy, the one that showed the UAC prompt, still holds; copies from earlier runs are deleted first. And if no copy can be started, the finish page finishes itself under /default, with every box as marked by default, as Enter would.

## 1.409.0 -- 6 December 2026, afternoon

- **GuideConnect's guide names its key card.** Dolphin's Quick Reference Guide came in, US and UK, but it is a four-page card of keys, not a manual with chapters, so the guide made it one article named "Part 1". It is now an article named "Keys for the keyboard, remote control and touch screen". The card has no address book chapter; Dolphin publishes none.
- **A PDF is named .pdf once.** An address that already ended .pdf was saved as .pdf.pdf. Pages saved under the old name are still found.
- **No pilcrows in headings.** DBeaver's pages end each heading with a permalink shown as a pilcrow, and its guide kept four of them. The page reader now drops the link, and tidy (version 4) removes a pilcrow that ends a heading in a guide already built.
- **harvestQueue says its own version.** Its log said version 7 since version 8; it now says 11.

## 1.408.0 -- 6 December 2026, noon

- **GuideConnect's guide gets its Quick Reference Guide.** With its form sent, Dolphin's manuals page offers GuideConnect a Quick Reference Guide, US_GuideConnect_QRG_V1.10-web.pdf, kept in Dolphin's QRGs folder rather than its manuals folder, so the harvester's fence turned it away. Both folders are now let in, and the guide's reader already prefers the US edition with the highest version.

## 1.407.0 -- 6 December 2026, late morning

- **A walk's typed path is heard.** Control+O worked in every play: the path went into the Open dialog and Enter opened JobTrail. But text put in through UI Automation makes no sound, so that step was 8 seconds of silence and sounded like a failure. recordWalk now selects the text from its end after putting it in, so the screen reader says it, and the step's recording holds the path.

## 1.406.0 -- 6 December 2026, morning

- **The Emacs gathering no longer looks hung, and stops asking a site that refuses.** gnu.org has not answered this computer since 3 December. Each page cost some 80 seconds: an instant "unreachable network" for gnu.org's IPv6 address, then a 21-second wait for its IPv4 address, three times a page, with nothing said. The harvester (makeHarvester version 10) now tries a page with no route only once, and says on the first unanswered page that it will try 2 more before stopping, so a refused run ends in about a minute and a quarter. harvestQueue (version 11) marks a gathering finished with the pages it has (partial=yes) when its site refuses two builds running and gives no new page, so the Emacs guide is built from its 481 pages and the build stops asking. A later asked= day tries again.

## 1.405.0 -- 6 December 2026

- **Three SQLite tools get help guides.** The harvester has estates for Letos (formerly SQLiteStudio) and DB Browser for SQLite, from their GitHub wikis, and for DBeaver, from dbeaver.com's current documentation only. A new reader, readSitePages, makes an article of each page, whether a GitHub wiki page or a documentation site's page; it leaves out pages on building, releasing and translating the app, a page's history, and pages under 40 words, and cuts a very long page at its sections. DBeaver's guide puts its Accessibility Guide and shortcuts first.

## 1.404.0 -- 5 December 2026, late night

- **exploreUi counts a menu as what a pick promised.** DbDo's Context Menu opened its menu, and the reader said "Edit, submenu", but the try was judged a miss because a menu is not a window. A command that promises a pick and opens a menu now passes.
- **A harvester can start from a sent search form.** Dolphin's manuals page lists no manual until its form is sent, as a plain GET. An address that says submitted now keeps the form's product, version and language, and a language given as a number, such as language=2, is no longer taken for a translation. The GuideConnect estate starts from the form sent for US and UK English, admits any PDF in Dolphin's manuals folder, and its reader prefers the US English manual.

## 1.403.0 -- 5 December 2026, late night

- **/default works when Windows refuses the restart.** "DbDo_setup -default" read the switch and started setup again silently, as designed. But Windows answered "Access is denied" to the elevated copy's Exec, so the run went on with every screen. The restart now asks Windows' shell (ShellExec) when Exec is refused, and both start in the setup file's own folder. Any spelling still works: default, defaults or d, with or without /, - or --.
- **The harvester keeps pid in an address.** Dolphin's manuals page is support/manuals?pid=16. Without its pid it fell outside the GuideConnect fence, and the first run gathered no manual.

## 1.402.0 -- 5 December 2026, night

- **The player plays a YouTube search as its top match.** An address such as https://www.youtube.com/results?search_query=The+Beatles+Yesterday is a good thing to keep in a record: it opens as a page of results in a browser, and it never goes stale the way one video's address can. yt-dlp, though, reads it as a list of every result. Mpv.playableTarget now turns it into mpv's own form for one answer, ytdl://ytsearch1:The Beatles Yesterday, so the player plays the top match. YouTube Music's search address works the same way. DbDo's Beatles and MichaelJackson databases use it.

## 1.401.0 -- 5 December 2026, night

- **Lbc's OK checks every pattern and shows one message.** Pressing OK, or Control+Enter, now checks every field's pattern, not just until the first failure. A message box names each field that does not fit and says why, one line a field. When it is closed, the first of those fields takes focus with its text selected. Before, only the first failure was spoken, and a spoken sentence can be cut off by the next one; a message box stays until it is closed. Every Homer app's dialogs get this. DbDo needs 1.401.0.

## 1.400.0 -- 5 December 2026, night

- **GuideConnect's guide gets the user manual.** The knowledge base says almost nothing about GuideConnect's address book, and the manual has a chapter on it. Dolphin's manuals page draws its list with script, so the harvester now lets an estate name the pages Edge should draw (sEdgePattern), while Python still fetches the files those pages link to. A PDF that the estate's fence names is now let in. The GuideConnect reader adds the newest English manual, each chapter a category beginning "Manual:".
- **One way to cut a manual into articles.** b.suite and GuideConnect now share pdfChapterArticles: each top-level chapter is a category and each section an article. A manual without usable headings is cut into parts of about 500 words.

## 1.399.0 -- 5 December 2026, late night

- **A walk stops when the Alternate Menu cannot find a command.** DbDo lists only the commands that can run at that moment, so Next Table or View is not there when one table is open. DbDo said "0 matches", and the next Enter ran Test Integrity, which happened to be selected. runMacro now marks the step that filters the menu with StopIf=0 matches, and recordWalk ends the walk there. exploreUi counts such a try as not played and tries the command again in a later build.
- **Help guides drop sponsor banners and invisible spaces.** Every build removes a line made only of linked pictures asking for money, and any zero-width space outside code. The Joplin guide had 141 banners and 950 such spaces.
- **Jutoh's guide is renamed Jutoh.md.** It had been saved as Juto.md.
- **Each Microsoft app's functions get their own category name.** Access's 147 expression functions had been filed under "Excel functions". They are now "Access functions" the next time Access is gathered.
- **Notepad++ is gathered again.** The July guide had lost almost all of its inline code, including 141 keyboard shortcuts. A new gatherer reads npp-user-manual.org, and a new reader keeps the code.
- **notes\HelpGuideLearnings.md** reviews 13 app help guides, how well each was made and what the Homer Suite can learn from each app.
- **Compare Database and Test Integrity are removed** from the suite's command list, at Jamal's ruling.

## 1.398.0 -- 5 December 2026, late night

- **Type puts text in whole.** Typing one letter at a time raced the Open dialog's autocomplete list, which took the J of "JobTrail.db" in six plays running. When an edit box has focus, a Type step now sets its text through UI Automation's Value pattern, falling back to WM_SETTEXT, and leaves the caret at the end. The app gets the same change notice as from typing. Where no edit box has focus, as in a list's type-ahead search, the keys are pressed. The text is still read back and checked.
- **Type keys presses each character.** A walk that tests typing itself, such as an autocomplete list, writes Type keys. The keys now go with a quarter-second pause after the first, when an autocomplete list opens, and 0.08 seconds between the rest.

## 1.397.0 -- 5 December 2026, night

- **Each macro play gets its own scratch copy.** The JobTrail walk opened its fresh copy of JobTrail.db, and DbDo said "actions, 1 row, filtered: job_id = 3". DbDo remembers each database's last filter by its path, and the new copy sat where the last play's copy had been. Each play's copy now has a path of its own, stamped with the time, and earlier copies are removed.
- **A command that opens a web page is not an interruption.** DbDo's License opened its page in Firefox, which was already running, so exploreUi called it an interruption and would have pressed License again every build. When the window that comes forward bears the command's name, or the command's description says it opens a web page, exploreUi learns not to press it again.

## 1.396.0 -- 5 December 2026, evening

- **HomerReport reads issues again.** On this computer gh is a .cmd file. Windows' command processor split "issues?state=open&per_page=100" at the "&", so gh failed for every repository and the report said 0 issues open, while EdSharp and extCheck each had one. homerIssues and repoStats now send these query values as gh's own -f fields, which hold no "&".
- **A window is reopened only when its own code changed.** The window scan reopened HomerDev because exploreUi.py, buildGuide.py and the version files had changed, though none of them draws a window. The window fingerprint now leaves out the scripts, tests and skill folders and the plugin manifest. It counts the kit's scanner files instead of the kit's version. Every app's window is scanned once more under the new fingerprint, then only when its own code changes.

## 1.395.0 -- 5 December 2026, late afternoon

- **Reference links in readmes become ordinary links.** Many readmes write [changelog][1] and put "[1]: address" at the end. In a guide, those addresses sat far from their links and failed the Blind Apps gate. Each link now carries its own address, and the list at the end goes.
- **TeamTalk pages share one category in the TTCom guide.** The TTCom User's Guide had landed under Miscellaneous, because its copy under /teamtalk/ was read first. Everything under /teamtalk/ and /ttcom/ is now under TeamTalk and TTCom.
- **exploreUi notices a wrong command.** Compare Database has no key, so exploreUi looked for it in the Alternate Menu. The filter said "0 matches", and Enter ran Field Statistics, which was selected. A try now needs a look when the menu cannot find the command, or when the app names another command as it runs.

## 1.394.0 -- 5 December 2026, evening

- **Typed text is read back.** After each Type step, recordWalk asks the focused edit box for its text. When a letter is missing, it puts the typed text in whole, the way a person retypes, and the report says so at the top. DbDo's JobTrail walk lost the J of "JobTrail.db" three times: the Open dialog's autocomplete list took the first key after the dialog changed folders.
- **Help guides label bare addresses in readmes.** The Blind Apps guide failed its gate with 66 lines holding a bare address, and 2htm, extCheck and urlCheck with one each. GitHub readmes and Homer guides now get the same host-named links as every other guide, leaving code and link definitions as written. The four guides rebuild on the next build.
- **A wrong turn stops the walk.** When a step expects a window and a message box comes up instead, the walk writes down the box's words, closes it and stops. Before, every later step went to the box, and its reports taught nothing. The report's top says where and why the walk stopped.

## 1.393.0 -- 5 December 2026, afternoon

- **kdpUpdate is retired.** A run meant to be kdpReport sent and published 17 books. It did nothing release does not: release runs kdpSubmit, which builds what changed and submits only the books whose manuscript, cover or answers changed, and kdpReport reads what KDP holds without changing it. Two tools that both publish, answering from different files, could undo each other. The kit's build moves its own kdpUpdate, kdpUpdate.cmd and testKdpUpdate to notes\retired; a book project's cycle does the same with them, its kdpUpdate help page and the KdpPlan that introduced it; kdpBooks.cmd and the cycle no longer copy them into a book project.
- **A closed Edge window and old receipts.** The fix that an upload receipt with no sources fingerprint records the sources and uploads nothing, as version 48 meant, stays in kdpSubmit (version 53), which release uses.

## 1.391.0 -- 5 December 2026, afternoon

- **No window is opened when no code changed.** Live tests, the command explorer and the accessibility scan of an app's main window now fingerprint the app's code and settings, and the kit's version, before anything starts. A program rebuilt with nothing edited no longer counts as changed, so a build with no code changes opens nothing to test.
- **The command explorer tries one family each build,** chosen at random and never the same family twice in a row: the Say commands, the finds, the moves, and so on. A family is heard together, so a member that answers unlike the others stands out.
- **Each try is judged against what the command promises.** A Say command must speak; a command described as listing, opening or choosing must open a window or ask; and the words the app logged must be the words the screen reader was heard saying. A try that does otherwise is marked as needing a look, with what was expected and what happened.
- **A walk writes down what a dialog says.** When a message box or error comes up, its words go into the report, so a test that stopped at one says why.

## 1.390.0 -- 5 December 2026, afternoon

- **The suite's command list matches HomerView again.** HomerView's History of Changes is on Control+Shift+F1, as in DbDo, not Shift+F1, and its Show Page Folder in FileDir is called Page Folder in FileDir, as its menu says.

## 1.389.0 -- 5 December 2026, afternoon

- **A live test can change things safely.** A macro's header may now name a file or folder to copy, such as `Scratch = templates\JobTrail`. runMacro copies it afresh to the app's logs folder before each play, and `{scratch}` in a step stands for the copy's path, so a test can open a database, add a record and leave nothing changed that a person keeps or the app ships.

## 1.388.0 -- 5 December 2026, afternoon

- **Help guides for the blind apps that had none.** A check of the 204 apps in BlindCreations found about seventy small ones by blind makers with no guide. They keep their help in the readmes of their GitHub repositories, so a new harvester, getBlindAppsHelp, gathers those readmes and buildGuide makes one guide, BlindApps.md, with each app an article under its maker's name. The list is blindApps.tsv beside the scripts; each row was read with git before it was written.
- **Guides for seven more Homer Tools.** 2htm, BatCon, bookFido, extCheck, HomerScribe, urlCheck and urlFido each get a guide from their own user guide, gathered by getHomerToolsHelp, as the Homer Suite's four are.
- **Doug Lee's guide reaches the rest of his pages.** The TTCom harvester now starts from his ham radio scripts, his NVDA add-ons and the script sets September's gathering missed, and stops at 500 pages instead of 300. buildGuide reads his pages again, with new categories for the ham radio scripts and the NVDA add-ons.

## 1.387.0 -- 5 December 2026, morning

- **LibreOffice Base's keys read right.** The help writes some passages once for each system, all hidden, and its script shows the one that fits. Read as text, every Control key came out as "CommandCtrl+F6". buildGuide now keeps the Windows version of each passage, or else the default, as LibreOffice shows them on Windows.
- **Its tables are lists.** Each row of a table, such as the shortcut keys and what they do, or the query functions and their SQL, is now a list item: "F6: Jump between the query design areas." A table of sentences names each cell by its column.
- **More buttons named.** The + and − buttons in the wizards are Add (+) and Remove (−).
- **Two pages with one title are told apart.** The Relations window and the Relations dialog were both "Relations". The second now has its first sentence after its title.

## 1.386.0 -- 4 December 2026, night

- **LibreOffice Base's arrow buttons have names.** The help's wizard pages head each arrow button with the arrow alone, so the guide said "v" and "^" as headings. buildGuide now names each one, with the arrow after it, such as Move down (v) and Move all fields (>>).

## 1.385.0 -- 4 December 2026, late night

- **homerFetch waits as long as a site asks.** When a site answers 429 or 503 with a Retry-After header, homerFetch now waits that long, up to five minutes, before asking again, and logs the wait. Wikidata's query service does this when it is asked too much, and asking sooner only lengthens its wait.

## 1.384.0 -- 4 December 2026, night

- **A table's url field is TEXTURL.** The standard url field that Import and the homer-db skill give a new table is declared TEXTURL, a single web address, as every other web address field is, rather than TEXTLINE. Both have SQLite's TEXT affinity, so nothing stored changes. DbDo's Open url (Control+Shift+U) now offers every such field of a record, as Browse HTML does Markdown fields.

## 1.383.0 -- 4 December 2026, late afternoon

- **homerWiki asks again only when its answer has aged.** fetchKept gives an address's body from the cache while the kept copy is younger than a given number of days, and sparqlKept does the same for a Wikidata query. RadioTrail had written this for itself; DbDo's new award databases wanted it too, so it lives here once and RadioTrail uses it from here.

## 1.382.0 -- 4 December 2026, mid-afternoon

- **b.suite's guide keeps its braille tables and menus.** The first build read b.suite's PDF files as running text, so a table of clefs and their dot numbers came out as one long paragraph, and a menu of twelve applications as one sentence. The PDF is now read line by line with its layout: a row of a table is one list item ("Treble clef, soprano: 345,34,123"), with its header said once per section; an indented line is a list item; and only a line that runs to the margin is joined to the next. Each chapter is a category, its sections the articles, and the music guide's chapters are marked Music. A table entry that starts like Markdown, such as "# - 3456", is kept as text. Tried on the two files gathered: 56 articles in 13 categories.
- **LibreOffice Base's guide reads all its pages.** On Jamal's computer, 69 pages gave 4 articles, while the same pages with their scripts trimmed gave 65 here. Scripts, styles, drawings and comments now come out before a page is read, and a page whose display area cannot be found is read from its title on.
- Both guides are gathered again, since their pages were cleared once the first guides were built.

## 1.381.0 -- 4 December 2026, afternoon

- **Guides for GuideConnect, LibreOffice Base and Eurobraille's b.suite.** Their help had been gathered but had no reader, so no guide was built. GuideConnect's guide holds Dolphin's knowledge-base articles under the knowledge base's own folders, then Dolphin's questions page, about 54 articles; articles on Dolphin's other products, SuperNova and EasyReader, are left out. LibreOffice Base's guide holds its how-to pages, its windows and dialogs, its wizards and its shortcut keys. b.suite's guide reads its manual and music guide, which are PDF files, through the kit's own PDF conversion, and splits each at its chapters.
- **A help harvest follows links written relative to a page's base address (makeHarvester version 9).** help.libreoffice.org writes every link relative to `<base href="../../../">`, so LibreOffice Base's harvest found 3 pages of about 150. That harvest is asked for again.
- **A file offered by a download page is gathered.** b.suite's download pages give their files at the page's own address plus `?wpdmdl=` and a number, which the harvester dropped, so it fetched the page again instead of the file. That field is kept now, and a file whose bytes begin `%PDF` is saved as a PDF.

## 1.380.0 -- 4 December 2026, early afternoon

- **A help harvest stops at once when its site refuses this computer (makeHarvester version 8).** The day after gnu.org stopped answering, it still refused Jamal's computer outright on every page, so the rests of version 7 waited 2, 4 and 8 minutes for nothing, over and over. Now, when no page has answered in a run, three pages in a row with no answer stop it within a minute or two, saying the site seems to be refusing this computer. The gathering stays unfinished, so a later build tries again. A run that ends with a page still unanswered, even its only seed, is also unfinished, so the queue never marks as done a gathering that got nothing.
- **Unfinished gatherings go to the back of the queue (harvestQueue version 10).** Emacs, resumed from the day before, was first in line, and while gnu.org refused, the Eurobraille b.suite, Homer Suite and LibreOffice Base guides behind it were never gathered.
- **An Emacspeak guide.** Its estate gathers T. V. Raman's user manual from the project's GitHub Pages site, which this computer reaches. Tried on the manual's 354 pages: 206 articles in 14 categories.
- **readTexinfo, a reader for any Texinfo manual, one node a page,** used by the Emacs and Emacspeak guides. It takes the chapter from each heading's number, removes Texinfo's navigation lines and heading links, and leaves out index pages, menu-only pages and what a guide names (licenses, notes for the manual's authors). Org mode keeps its own reader.

## 1.379.0 -- 4 December 2026, midday

- **checkDb reads every column named for people** -- author, writer, speaker, presenter, narrator, creator, host, performer, director, singular or plural -- in every database at every build. A value that is its own record's title, or that runs past ten words like a sentence, is counted and shown with examples. It is reported, not failed. Jamal had found titles in a magazine database's writer column and asked whether other databases needed better reading of names; these lines answer that at each build, for every database.

## 1.378.0 -- 4 December 2026, late morning

- **An app installed by the Homer Suite installer now says what it is doing.** Jamal heard long silent pauses while each app installed: the suite said "Installing DbDo", and then nothing until the Results box. homerSay, which speaks a short status through JAWS or else the Windows voice, returned at once in any silent run. Now it speaks whenever a person is watching (`homerResultsShown`: with screens, or `/silent /default`), and stays quiet in a plain `/silent` run and under `/verysilent`.
  - **Each component is announced as it starts:** "Installing whisper.cpp", "Updating pandoc", "Installing the JAWS scripts", and "Downloading the qwen2.5vl:7b model, which can take several minutes". The component Checks (homerIs, homerReaderIs and homerModelIs) are asked just before their entry runs in a silent install, so a true answer is that moment. Reinstall entries are not announced, since a silent run may ask their Check without running them.
  - The checks before them were already spoken every four seconds ("Checking which components are installed", "Checking DbDo's AI models").
  - homerDefaults, homerVerySilent and homerResultsShown now come before homerSay in HomerComponents.iss, which needs them.
- **The Homer Suite installer asks UAC once, not once per app.** Inno runs a finish-page entry as the person who started setup, not as administrator, unless the entry says runascurrentuser; so each app's setup asked UAC again. Each app's entry now says runascurrentuser. A setup started as administrator would start its app as administrator too, in another account's profile when an administrator approved UAC over the shoulder; so each app's setup runs with `/nolaunch` and waits for its Results box to be closed, and the suite then starts the app itself, as the person (launchApp, using the new homerAppExe, which reads the program from the app's uninstall key).

## 1.377.0 -- 4 December 2026, morning

- **`/default` is Enter on every screen, Results box included.** Jamal asked that each app run by the Homer Suite installer behave as pressing Enter on its screens would: its default boxes run, its Results box is shown, and when that box is closed the app starts. A silent run never showed the box, so `/default` took it as read, and the suite's `/nolaunch` kept every app from starting. Now:
  - **A new rule, `homerResultsShown`, in HomerComponents.iss:** the box shows with screens, and in a `/silent /default` run, which a person is watching through its progress window; only `/verysilent` still writes it to the log alone. The kit's own Results box has no owner in a silent run and comes to the front, so it cannot open behind the suite's window.
  - **The suite runs each app with `/silent /default`, no longer `/nolaunch`,** so each app shows its results and then starts.
  - **EdSharp, FileDir and HomerView now honor `/default` as DbDo did.** Their optional components were marked `skipifsilent`, so the suite's install of them skipped every one: none of their tools or models was installed or updated. Each finish-page entry now says `Check: homerFinishRuns`, the Launch entry `Check: homerLaunchWanted`, and each installer starts itself again silently for a plain `setup /default`. Their always-run JAWS steps for silent installs step aside in a `/default` run, so the scripts are not installed twice.
  - Elevate Version (F11) starts setup with no switches, so it is unchanged.
- help\FinishPage.md and the suite's section of help\HomerDev.md say so.

## 1.376.0 -- 3 December 2026, late night

- **Shift+F10 opens the Homer Context Menu in DbDo, EdSharp and FileDir:** every command that has no key, each with a letter to press. Jamal found FileDir's Initial Change and Extension Change useful after they lost Shift+I and Shift+X, and no key a Homer rule allows was left for them; now they are Shift+F10 then I, and Shift+F10 then E. The menu is the kit's SuiteCommands.showContextMenu, in exec\CSharp\Mdi.cs, so the three apps build it the same way:
  - When every command can have its own letter, the menu is flat. When not, each menu-bar menu becomes a group with its usual letter (File F, Edit E, Help H), and the commands inside get letters of their own. A command an app pins, such as Initial Change, stays at the top, and a group of one is not made.
  - A letter starts a word of the name, never a little word such as "to" or "or". Letters are chosen by maximum matching, so as many commands as possible get one and earlier menu items keep the ones they prefer; the Help menu's documents come last.
  - Tried on each app's list before it was written: FileDir's 27 commands and EdSharp's 14 all get letters; DbDo's sixty all but about 7, which the arrows reach.
  - Each item's description is said after a pause, as on the menu bar, and the chosen command runs after the menu closes, on the item you were on.
- **Windows Context Menu is a shared command,** what Shift+F10 opened before in EdSharp and FileDir: the actions Windows offers for the current file or item. It has no key; it is W in the Context Menu. The suite catalog gives Context Menu its new sentence, "Pick from a menu of the commands that have no key", and help\KeyDecisions.md says how to roll it back.
- **AlternateEntry knows its menu and whether it opens a dialog,** and runAlternateEntry also runs an Action, for a command an app offers without a menu item.
- **A help harvest rests when its site stops answering (makeHarvester version 7, harvestQueue version 9).** gnu.org gave 350 pages of the Emacs manual in eight minutes, then refused every connection, and the run crawled at a page a minute with nothing on the console until it was stopped. Now three pages in a row with no answer start a rest of 2, then 4, then 8 minutes, each said with the time it ends, and the unanswered pages are asked again after it. If the site is still silent after the third rest, the run stops and harvestQueue leaves it unfinished, so the next build resumes it. A minute with nothing on the console brings a line saying the pages saved and queued. A run stopped from the keyboard now reports the pages it saved; it said 0 though 475 were on disk. The Emacs estate goes at one page every 3 seconds.

## 1.375.0 -- 3 December 2026, nearly midnight

- **A long step is never silent.** After "Published HomerSuite_setup.exe", the build said nothing for a quarter of an hour while the suite's ten tutorials were spoken, so it sounded as if the installer had failed. The installer was fine: version 1.374.0 was built and published. The silence came from the next step. The build now says each line a kit script writes as it writes it. A script quiet for a minute is named, with how long it has run. The suite tutorials also say up front that a first run can take a quarter of an hour, and name each walk as it is spoken.

## 1.374.0 -- 3 December 2026, late night

- **Help guides for the programs Homer Suite is compared with.** A comparison of Homer Suite named Microsoft Access, LibreOffice Base, Dolphin's GuideConnect, GNU Emacs and Eurobraille's b.suite, which the app help guide collection did not have. makeHarvester now writes a harvester for each, and one for the Homer Suite's own four user guides, each fenced to its publisher's help and tested before it is written. Access is built by the reader that already builds Word and Excel, and the four Homer guides by a new reader, tested here on the user guides in their repositories: DbDo 84 articles, EdSharp 67, FileDir 30 and HomerView 21, every gate passed. Each guide's parts are its categories and its sections the articles, with its contents list, developer notes and build sections left out. The other four get their readers once their pages are gathered. The collection already had JAWS, NVDA, Narrator, Leasey, VS Code, Windows, QUILL and Freedom Scientific's OpenBook.
- **Emacspeak and WebbIE are not gathered.** The Emacspeak port for Windows is a proof of concept from the Emacs 24.5 days, and WebbIE's last Windows installers date from 2012, so neither is a current Windows program. The braille notetakers and phones in the comparison run outside Windows, the web, the iPhone and Alexa, which this collection covers.

## 1.373.0 -- 3 December 2026, night

- **An uploaded book is not a published one.** On 3 December, kdpSubmit sent nine revised books. Seven were published. Blind Vibe Coding's Publish got no answer, and Captivating Numbers stopped on its Content tab. Both new EPUBs had reached KDP, so the receipt counted them as sent, and the next run said nothing had changed. Now an upload counts only once Publish is confirmed. A book whose upload was never published is submitted again by the next build_release. If KDP is already reviewing it, the earlier Publish worked after all, and nothing is sent. The two books from 3 December are found from their logs the first time the new version runs.
- **Praise is not a refusal.** KDP's "Well done! Your manuscript does not have spelling errors" holds the word errors. Save and Continue read it as a refusal and stopped. It is now read as advice, as the upload check already did, so a confirmed save goes on to the Pricing tab.

## 1.372.0 -- 3 December 2026, evening

- **The Homer Suite has ten walks of its own.** help\SuiteTutorial_0_Overview.inix to SuiteTutorial_9_Conclusion.inix take the highlights of DbDo's, EdSharp's, FileDir's and HomerView's forty walks and join them into one course in the pattern of ten: the overview; what the four share; installing all four with HomerSuite_setup.exe; finding a letter in FileDir and finishing it in EdSharp; keeping and searching records in DbDo; reading the web in HomerView; converting, asking the AI and marking, playing and copying, each across the programs; and the conclusion with the suite's glossary. Their keys come from data\SuiteCatalog.inix and the apps' Hotkeys, and their reader lines from the apps' own walks; a line no walk held asks for a live run.
- **The new scripts\suiteTutorials speaks them.** It stages them as a small project in work\HomerSuite\walks with the kit's tutorial tools, speaks only what changed, and copies the audio, playlist, transcript and feed to the Homer Suite page's folder in MyPages, in tutorials. The kit's build runs it after suiteSetup; a failure is reported, never fatal.
- **The Homer Suite page gains two headings.** Install links HomerSuite_setup.exe from the table of contents, and Suite Tutorials lists the suite's own walks with their lengths, the transcript and the playlist. The installer is linked once it is known to be published: from suiteSetup's record, or, on a computer without one, from the release itself.

## 1.371.0 -- 3 December 2026, afternoon

- **Each build tries something new.** The new scripts\exploreUi runs after every app's live tests in tidy. It tries one or two commands never tried before (HomerExplore sets how many), each in a fresh copy of the build just made, and keeps what each did -- what the app said, what was heard, the window, whether Escape came back -- in notes\<App>-uiLedger.inix, so the next build tries others. When every safe command has been tried, it tries again the ones that need a second look, then the longest untried, and flags a command whose words changed. Commands that delete, move, save, quit, go online, run code, change files or replace the clipboard are never pressed; a toggle is pressed twice; a command that opened another program or closed the app is never pressed again. Its report is logs\<App>-exploreUi-<stamp>.md. HomerDev.md, "Exploring an app's commands", says more.
- **One app's live tests at a time.** Five build_release cycles started together, and their tidies pressed keys at the same moments, so one app's walk ran inside another's. A machine-wide lock now lets one app's live tests and exploring run at a time; the rest wait their turn, saying so each minute, for up to twenty minutes.
- **An interruption teaches nothing.** When a program that was already running, such as Edge, comes to the front during a try, the try is not counted and the command is tried again later; only a program the command itself started marks it never to press again. An app with no window of its own, such as HomerView, is noted once and not explored. A ledger written by the first version is put right once: DbDo's Next Window is let back in, and HomerView's two tries that were never played are uncounted.
- **recordWalk --results** writes each step's outcome as JSON, for exploreUi to learn from, and says why when it pressed nothing.
- **HomerReport summarizes GitHub issues, and drafts a reply to each.** For every Homer project on GitHub it reads the open issues and those active in the last 30 days, with their comments, through the gh command. Its new Issues section lists each one, the open ones waiting for your reply first, with how long each has waited, and Needs Attention counts them. Each issue gets a section in notes\IssueReplies.inix with a draft reply: written by Claude Code in print mode, with no tools and no saved session, when it is installed, or by Claude in chat. Every draft ends with a line saying it was drafted with AI help and reviewed by you. A draft older than the issue's newest comment is marked stale and its approval taken back. HomerIssues=0 leaves GitHub alone; HomerIssueDrafts=N drafts at most N a run.
- **replyIssues posts only the replies you approve.** Set approved=yes on a draft, and close=yes to close the issue after it, then run scripts\replyIssues; replyIssues --list says what it would post. It reads each issue's comments again first and posts nothing to a conversation that has moved on, records each posted reply, and never posts one twice.
- **HomerReport's page has one level-one heading.** Its own "# HomerReport" line made two, beside the title pandoc writes, and the kit's page check stopped the build on it.
- **HomerReport** shows how much of each app has been explored, and lists explored commands that need a look under Needs Attention. It leaves out copies of other projects -- EdSharp_backup_ folders, save_KeyLine and the like, known by a GitHub remote of another name -- and says which; lists the loose ends of projects quiet for 30 days apart from Needs Attention; and writes its .htm again, since its front matter no longer holds a backslash pandoc refused. The first report had put 20 of 42 folders under Needs Attention.
- **MenuSpeech.watchItem** says a menu item's description when the item is selected by arrow key as well as by mouse. DbDo had listened for the mouse alone, so its keyboard walk heard no description; it now uses this, as EdSharp and FileDir already worked.
- **"New" in the window check means new since the last check.** EdSharp's check said "4 errors, 4 new" while also saying its window was unchanged since 1 December. The check's one-window scan (axeWindow) never gave its report the last findings, so every finding read as new each time. It now keeps them in notes\<App>-main-a11yLast.txt and compares, as the full scan already did. The first check after this update still counts them as new, since nothing has been kept yet; from the second on, only a finding that was not there before counts.

## 1.370.0 -- 3 December 2026, afternoon

- **HomerSuite_setup.exe.** One installer for DbDo, EdSharp, FileDir and HomerView, worded Install, Update or Reinstall for each, as every Homer installer words its components. It carries no app code: each marked box downloads that app's own newest setup program and runs it with /silent /default /nolaunch. It lives in the kit -- scripts\HomerSuite_setup.iss, with the app list written from data\Projects.inix (suite=yes) by the new scripts\suiteSetup -- and the kit's build publishes it on the HomerDev repository's homersuite release, an address that never changes. HomerDev.md, "The Homer Suite's installer", says why it is the kit's.
- **HomerComponents.iss** finds a Homer app's installed version by its name (homerAppVersion, a component's 'app:<App>'), reads a GitHub release tag as its number in an Install label, and has homerLaunchWanted: an app's Launch entry is skipped when setup is given /nolaunch. The template's Launch entry uses it.
- **HomerReport.** The new scripts\homerReport writes results\HomerDev-HomerReport-<stamp>.md and .htm: a summary of every Homer project's recent activity, what needs attention, and each project's version, last cycle, release, check, commit and History. The build runs it when a project changed since the last report, or once a day.
- **suitePage** takes the suite's apps from Projects.inix, as the installer does, and links HomerSuite_setup.exe once it is published.
- HomerDev_setup.exe no longer ships the work and results folders.

## 1.369.0 -- 3 December 2026, afternoon

- **Mail File in the suite catalog.** EdSharp and FileDir renamed Mail to Mail File, with their other one-word commands, by Homer's rule of two words in a command's name, so SuiteCatalog.inix names the shared command Mail File.

## 1.368.0 -- 3 December 2026, afternoon

- **The Homer Suite page's subtitle begins "A Directory of 4"**, as MyPages' build requires of every page: "A Directory of 4 Free Windows Programs That Work Alike: DbDo, EdSharp, FileDir and HomerView". The first build of MyPages with the page stopped on it.

## 1.367.0 -- 3 December 2026, afternoon

- **FileDir's Forward Jump and Forward Keywords in the suite catalog.** FileDir renamed Jump and Keywords to match DbDo, so SuiteCatalog.inix now gives Forward Jump and Forward Keywords to both, with where each starts as the app's own word: DbDo's at the current record, FileDir's at the next item. The FileDir-only Jump and Keywords entries are gone.

## 1.366.0 -- 3 December 2026, noon

- **The Homer Suite page.** The new scripts\suitePage writes MyPages' Homer Suite page: DbDo, EdSharp, FileDir and HomerView, a few things they share, and under each a Tutorials heading linking to every spoken tutorial, with its length. It reads each app's walks with libraryPage's walks(), so its links are made exactly as DbDo Library's are, and counts the commands two or more of the four share from SuiteCatalog.inix. MyPages' post runs it before posting.
- **libraryPage knows each repository's branch.** walks() took every app's recordings from main; EdSharp and FileDir serve master. It now reads the branch from the app's git checkout, with master for those two when it cannot.

## 1.365.0 -- 3 December 2026, midday

- **The suite catalog knows DbDo's new names.** SuiteCatalog.inix gives DbDo Forward Jump (Control+J) and Forward Keywords (Control+K), and keeps Jump and Keywords for FileDir until it is renamed to match. DbDo's release had stopped at the suite commands check, which still expected Jump and Keywords from DbDo.

## 1.364.0 -- 3 December 2026, afternoon

- **Homer.MenuSpeech** says a menu item's description after a pause on it, queued behind the screen reader's own words for the item, through JAWS's or NVDA's speech, or a UI Automation notification for Narrator. Moving on or closing the menu cancels it. `Say.sayQueuedAs` queues text with its own tag in the log.
- **Homer.Delimited** writes and reads rows of values with chosen field and record separators, Tab and Newline by default, and falls back to the ASCII unit and record separators when a value holds one, so nothing is escaped or changed. HomerDev.md, "Separators: Homer.Delimited", gives the comparison behind the choice.
- **Menu rules, written down and checked.** HomerDev.md, "Building a menu item", gives five rules: the letter comes from the key, or none; a name has at least two words; one name and description everywhere; three dots only when the command will ask for something; the description is heard. check.py has a new **menu names** check: it fails on a name twice in one menu or a caption that differs from its command's name, and warns on a one-word name or dots after a command that only shows a window.
- **The menu readers read the code that runs.** check.py and recordWalk.py, through the new scripts\menuCode.py, leave out a branch a constant turns off and an item made invisible. DbDo's walk had expected Read Headed twice and a hidden Transfer Import, which put every later File menu step one item out.
- **recordWalk's menu audit** names keys as Homer does (Control+Apostrophe, not Control+OemQuotes), checks names as well as letters, and says what JAWS says for an item with no letter.
- **Command Echo** stays quiet for a command ending in Settings or Options, and for Alternate Menu, which show windows that name themselves, now that they carry no dots.

## 1.363.0 -- 3 December 2026

- **Search.literal** turns a value into a Homer pattern that finds it as written: its first line, at most 200 characters, in quotes when it holds a symbol of the syntax (& | ! * ? : % = ~). DbDo uses it to search for the current cell's value when Jump or Keywords has no text yet.
- **A Hints.inix section may name another.** A line "See = Filter Records" in a dialog's section makes Shift+F1 also look in that section, so a dialog that offers the same buttons under another title, such as DbDo's And Condition, finds its hints in one place.

## 1.362.0 -- 2 December 2026, evening

- **The DbDo Library page says how to get a database, and gives one size.** A new section, Getting a Database, gives the two ways: copy a heading's link from the browser's context menu (Shift+F10) and paste it into Get Database (Control+Shift+G), or download the zip and choose Browse local file there. Each database's Download field is gone, since its heading is the download; Size is the database unzipped.
- **By ear and by touch.** Where the kit's text mentions braille, it now says by touch as well as by ear, since braille is not read by ear: the Camel Type guide, and the DbDo Library page that libraryPage writes. The page no longer guesses at what the directory may list in future.
- **One double-press window for every Homer app.** Apps had three: Windows' double-click time in the key router, 1.2 seconds in Lbc's Shift+F1 and Control+Slash hints, and 2 seconds in DbDo's virtual-cell key. The new `Timing.multiPressMs` in Say.cs, and `say.multiPressMs` in Python, is the one window: the longest of half a second, Windows' double-click time and NVDA's "Multiple key press timeout" when set, up to 2 seconds. The hints now time a press from when Windows queued it, as the key router does.
- **Progress spoken at one pace.** `Timing.progressGapSeconds` and the new `ProgressPacer` (Python: `say.ProgressPacer`) speak every 5 seconds for the first half minute, then every 10 seconds, then every 30 seconds after two minutes. SpokenWait and LaunchProgress follow it by default; a LaunchProgress given its own speakGapSeconds keeps it. Apps had used 5, 10, 15, 20 and 25 seconds. `Timing.timeLeftWords` says ", 2 min left".
- **The research behind both** is written up in Say.cs and in HomerDev.md, under Timing: double presses and progress.

## 1.361.0 -- 2 December 2026

- **The DbDo Library page.** The new scripts\libraryPage makes a Homer directory page of a Homer app's database library: every database with a direct download, its sentence, size, license, source and version, grouped as knowledge bases, trails and samples, with the numbers and two appendixes, by title and by size, and the app's spoken tutorials, each heading opening its recording. It reads the library's list as published on GitHub, so a download always points at the current version, and the app's own walks. MyPages' post runs it before posting, as it runs skillsPage for Homer Skills.

## 1.360.0 -- 1 December 2026, late night

- **checkDb knows every column type the kit knows.** Its own list of DbDo's field types was written by hand and fell behind, so DbDo's build of 21:33 warned 161 times that marked, now INTEGERBOOL, and dates, now TEXTDATE, were "not one of DbDo's field types". It now adds every name and alias in the kit's columnTypes, read from the kit it ships in.

## 1.359.0 -- 1 December 2026, night

- **INTEGER names join TEXT and BLOB.** The column-type vocabulary gains a third storage prefix. INTEGERBOOL is a yes or no, stored as 1 or 0, and DbDo's marked field now uses it everywhere a table is made: the records engine (the same in Conversion.cs and conversion.py), the homer-db skill and its checker. INTEGERBOOLEAN and INTEGERLOGICAL are read as INTEGERBOOL.
- **Why not BOOLEAN.** SQLite would store BOOLEAN as a number too, but the SQLite ODBC driver DbDo reads through matches the start of a type's name, and reports a name starting with "bool" or "bit" to ADO as a bit, which reads back as True or False. A name starting with "int" reads back as an integer, and the driver knows no name starting with "number", so NUMBERINTEGER would read back as text. An id stays plain INTEGER, since only INTEGER PRIMARY KEY makes a column the row's own number.
- **TEXTDATE for a date alone.** YYYY-MM-DD, or a year and month, or a year, beside TEXTTIME for a date and time. Until now a TEXTDATE column, unknown to the vocabulary, was taken for multiline text.
- **checkTypes proves the new prefix and logs the de facto names.** It checks that each INTEGER name stores a number and turns the text '1' into one, and on Windows that ADO reads it as an integer. It also logs what ADO makes of BOOLEAN, BOOL, BIT, DATETIME, TIMESTAMP, DATE, NUMERIC and NUMBERINTEGER, as evidence; those are never failed.
- help\ColumnTypes.md explains the INTEGER names and the choice of INTEGERBOOL.
- **homerFetch unpacks compressed pages and can look afresh.** A page sent compressed, though the module asks for none, is unpacked before it is kept (gzip, deflate, or br when Python's brotli module is there; otherwise the fetch counts as failed), and a gzip copy kept earlier is unpacked when read. fetch(sUrl, bFresh=True) asks as if no copy were kept, so a script can replace a bad copy, such as a page that came back with only a site's menu.
- **defs in its settled order.** The records engine, the same in Conversion.cs and conversion.py, makes defs as tbl, fld, val, ordinal, descrip, pattern, src, as DbDo's templates have it, with pattern watched by the edited trigger, rather than src first and no pattern.

## 1.358.0 -- 1 December 2026, evening

- **Garbled text is refused as a document's body.** bestMarkdown.pick turned down nothing that converted, so DbDo's AccessICT build kept two .htm bodies of 116,201 and 64,921 words with not one word of four letters or more, scored -69 and -21, because their PDFs were not real PDFs. A copy of 200 words or more in which fewer than 1 word in 100 is a run of four or more letters is now refused, as a failed conversion is, and the log says why. Letters of any alphabet count, so a page in Russian or Chinese is still read. scripts\testBestMarkdown proves it without Pandoc, and the kit's build runs it when either file changes. Each collection built by docCollection is rebuilt once, since the kit module changed.

## 1.357.0 -- 1 December 2026, late night

- **A defs row with no table is the whole database's.** checkDb took the library's facts (license, source, version, notice), which publishLibrary writes with no table named, for values of a field in a table called None, and warned 85 times across 16 of DbDo's databases in the 14:28 build. It took data\defs.db's shared state and country choices, kept with an empty table for any table, the same way. A row with tbl empty, NULL or * now counts as database-wide and is not checked against the tables.

## 1.356.0 -- 1 December 2026, night

- **Say Percent says the number, then the percent.** SuiteCommands.sayPercent, Shift+5 in DbDo and FileDir, follows Jamal's pattern: "9 of 74", then "12%", two utterances with no say-word, since the first words already say what kind of answer it is. A second press spells the precise form, "9 of 74, 12.2%". An empty list says "0 records" or "0 items". The new SuiteCommands.sayPosition gives Alt+Delete the same answer, since the pattern holds everything Say Position said; the manifest marks both shared, and either key can be retired on its own later.
- **Say What Content on the question mark in DbDo.** The manifest records DbDo's Hear Text moving from Alt+Shift+H to ? under FileDir's name, Say What Content, by the rule that DbDo and FileDir put the same command on the same key. The question mark had been free since Show-Where was retired. Read Headed Marked has Alt+Shift+H again.
- **Wikipedia and Wikidata for any script.** scripts\homerWiki.py reads an English Wikipedia article as plain text, takes one section as Markdown, trims at a paragraph's end, and runs Wikidata queries, all through homerFetch's polite cache, so nothing is asked twice and a stopped run carries on. scripts\testWiki.py checks it. DbDo's RadioTrail histories are its first use. This and the next two entries were written as 1.348.0, 1.349.0 and 1.354.0 in deliveries that crossed another session's, which kept those numbers; they are recorded here instead.
- **Office 97 formats are no longer offered as targets.** Conversion.cs and conversion.py leave doc, ppt and xls out of every list of formats to convert or export to, so pressing d in such a list reaches docx. Every Homer app still reads them.
- **Contact cards, calendars, playlists and feed lists as records.** isRecordFile names the formats that hold records rather than a document: asx, ics, m3u, m3u8, opml, pls, vcf, vcs, wpl and xspf. recordFieldFor matches a format's columns to a table's own fields, such as a card's given name to first_name and its email to business_email, with each field taken once. The records script, the same in both languages, joins several emails or phones without letting a blank replace a value, builds an address from its parts, and reads a playlist entry's name when it has no title.

## 1.355.0 -- 1 December 2026, later evening

- **The first tidy, checked on GitHub.** After the push, the published pages were audited again against the morning's copy. Text shown as raw Markdown fell from 4,376 places to 2,464, empty headings from 281 to 67, skipped heading levels from 448 to 115, feedback-widget lines from 490 to 218 (most of what is left is Yes and No in real tables), and garbled characters from 2,456 to 1,919. The largest gain was one the audit had not predicted: in Excel, Word, Outlook, PowerPoint, Gmail, Google Sheets, Jira, Discord and others, a lone symbol line had turned the rest of the guide into nameless headings and plain text. Excel showed 187 of its 1,279 articles as headings and now shows them all. No page lost an article; CVS printed one menu block once instead of twice, and Peacock lost nine false headings made from the "Premium" column of a table.
- **Tidy version 2.** Bold whose closing marks were spaced off or doubled is mended, so VLC's 832 option names ("**dshow-config ** :") and Pandora's "****" headings stop reading their asterisks aloud; a run with a full stop in it is left alone, so footnote marks stay. The character repairs now reach preformatted text, where PDF-born manuals keep most of their words; quotes lost in pairs become curly quotes; a run of lost characters becomes one space; and a closing quote that lost its last byte is mended when its opening quote is on the same line. Every guide goes through version 2 once.

## 1.354.0 -- 1 December 2026, evening

- **A link means the href attribute, not one ending in href.** The first tidy run mended 207 guides, and fixPages then failed the build on Squarespace: two "site-relative links" that were not links at all, but Squarespace's editor's data-cke-saved-href attribute, left beside the real one. "\bhref" matched inside it, since a hyphen ends a word. fixPages and fixEncoding now count href only when no letter, digit or hyphen comes before it. The published Squarespace, Zoom and Shopify pages check clean with the change.

## 1.353.0 -- 1 December 2026, late afternoon

- **The guides are tidied.** An audit of all 336 published pages found no broken in-page link: fixPages already settles them, and the clean-up step's "broken internal link" lines were the gates misjudging older guides. It did find defects a screen reader user hears, and the build now mends them in the Markdown before the pages are made, each by a named rule: a publisher's symbol read as an empty heading or bullet (Gmail's Delete key "#", Word's "plus sign") is escaped so the symbol is read; a subheading printed as "#### Title" inside a paragraph gets the blank line it needs; a subheading more than one level below the one before it is raised; a paragraph printed twice in a row loses the copy; cleanFeedback's rules sweep the feedback widgets still left (816 lines in TripIt); and text that UTF-8 lost to Windows-1252 ("unitâ€™s", "90Â°") is turned back, with a lost character between letters made an apostrophe and one between spaces an en dash. Code, front matter, category and article headings are never changed.
- **Safe to run on 336 guides at once.** Each original is copied to notes\tidy\1 before it is changed. A tidied guide that fails a gate it had passed is put back as it was, with its time, and the log says why. data\tidied.inix records what each guide has been through, so a guide is tidied once per tidy version and again only when it changes. The step's own gate checks are quiet, so they add no error lines to the log. Left alone on purpose: the 1,178 double-escaped entities, since Bitwarden and Wikipedia show entities on purpose, and bare example addresses such as site-name.squarespace.com, which are not real links.

## 1.352.0 -- 1 December 2026, mid-afternoon

- **schema.org gathered whole.** With compressed answers unpacked, the regathering saved all 38 pages, none turned away. The reader now also finds the main text when schema.org marks it as an article rather than a div, which the data model, the style guide, Schemas, and Health and medical types do, and it leaves out the RDFa download page. SchemaOrg.md: 36 articles, all gates clean.
- **Code examples inside a list stay code.** The converter indented a code example by four spaces wherever it stood. Inside a list item, four spaces only continue the item's text, so Pandoc read schema.org's examples as prose, warned of an unclosed div, and the addresses in them were turned into links. A code block under a list item is now indented four spaces past the item. Code lines are marked while a page is converted, so labelAddresses leaves their addresses exactly as typed. The bare-address gate skips indented code as it skips fenced code. Guides gathered before today keep their old pages until they are rebuilt; the Echo Show guide rebuilt byte for byte the same.

## 1.351.0 -- 1 December 2026, later afternoon

- **Compressed answers are unpacked.** Python's urllib does not undo gzip or deflate, so a server that compressed its answer gave a harvester bytes, not a page. schema.org's gathering on 30 November turned away 17 of its 31 pages as "no title" pages of 87 to 1,079 "words", which is what compressed bytes look like when counted as text. Harvesters now ask for gzip or deflate only and unpack what comes, by its header or by gzip's own opening bytes. A page still turned away is logged with its first bytes, so the next cause shows itself.
- **A schema.org guide can be built.** The harvest had no reader, so no guide was ever made from it. readSchemaOrg takes each page's main content, files it under Documentation or Types, leaves out the pages on retired extensions, and turns each type's property table into headings ("Properties from CreativeWork") and one list item per property: name, expected types, meaning. From the 14 pages already gathered it built 13 articles, all gates clean; the regathering asked for on 1 December should bring all 31.

## 1.350.0 -- 1 December 2026, afternoon

- **A resumed harvest keeps its page count.** A harvester wrote its manifest from the pages it saved in that run alone, so Echo Show's resumed run, which had nothing new to fetch, emptied a manifest of 841 pages, and harvestQueue said "0 pages; no page was saved". The earlier lines are now read back first, keeping only those whose page is still on disk.
- **No more gate failures for guides that were not built.** After a build, the harvest clean-up re-checked every guide in the plan, though it only needs to decide about harvests that are still there. The 140 guides with no harvest wrote 287 GATE FAILED lines into each build's log, and the release check then reported buildGuide as FAILED. It now checks only guides whose harvest is still there. The broken internal links it found in about 50 older guides are real and remain a cleanup job of their own.

## 1.349.0 -- 1 December 2026, noon

- **A harvest no longer goes quiet at the end.** The Echo Show gathering saved about 840 of Amazon's pages and then said nothing for fourteen minutes while the harvester packed its own archive, until it was stopped. That archive was never needed under build_release, since harvestQueue writes the trimmed one to upload a moment later. harvestQueue 8 now tells each harvester so, and makeHarvester 6's harvesters leave the archive to it. Run by hand, a harvester still packs its own, and says how many files of how many are packed. harvestQueue says the same while it trims, and both log a line before and after closing an archive, so a stall names its step. Packing the same 834 pages took under five seconds in a test, so the stall was not the work itself; the new log lines will show where it was if it comes back.
- **Amazon pages read right.** The Amazon reader took the trail's next 3,000 characters, so a sentence from the article became the category and Echo Dot pages passed as Echo Show. It now reads the trail's own element, takes the article element rather than the frame around it (no more "Find more solutions", trail links and a repeated title at the top of each article), and drops Amazon's "Back to top" lines and an account link that carried another address inside it. The Echo Show guide also leaves out pages for the Echo Dot, Loop, Link and other speakers, pages filed under another model's support area, and Amazon's hub pages, which only list links. Built from the gathered pages: 85 articles, all gates clean.

## 1.348.0 -- 1 December 2026, late morning

- **An Echo Show guide is asked for.** makeHarvester has a block for the Echo Show: Amazon's one help tree, held to the Echo Show and the accessibility pages for Echo devices with a screen, VoiceView among them, from four seeds seen answering that day. buildGuide reads it into EchoShow.md, built around the Echo Show 11 (2025 release): a page written only for another Echo Show model, the Echo Spot, the Echo Hub or a Fire device is left out, since buttons and VoiceView gestures differ; a page for every Echo device with a screen is kept.
- **One reader for Amazon's help.** readAmazonHelp holds what readFireTv did -- the article block, the title, the last crumb of the trail as the category, the licence lists left out -- and each Amazon guide now says only what keeps a page and what leaves it out. Android-only pages go, as the collection's surfaces say.

## 1.347.0 -- 1 December 2026, morning

- **A checklist for defining a DbDo field.** Checklists.md gains its eleventh: name a field with a real word, let the declared type name the format, and keep Markdown for long or structured text so Browse HTML and Hear Text seldom have to ask which field. notes stays Markdown.

## 1.346.0 -- 1 December 2026, early morning

- **A job posting for a script.** JobPostingReader.fromHtml gives the first JobPosting in a page as name and value pairs, which a JScript script reads easily through reflection. A description whose HTML was escaped ("&lt;p&gt;") comes back as HTML. JobTrail's Add Job from Posting script uses it.
- **Pages saved as one file.** StructuredData.pageText reads a saved page, whether HTML or a single-file MHTML archive (.mht or .mhtml), whose quoted-printable text it decodes so its JSON-LD can be read.
- **testStructuredData** checks both: the pairs, an escaped description, a page with none, and an MHTML page. Pages in notes\pages may now be .mht or .mhtml too.

## 1.345.0 -- 1 December 2026

- **The schema.org reader.** StructuredData.cs finds a page's JSON-LD blocks, reads them with a small JSON reader of its own (forgiving of a raw line break, a trailing comma or a comment wrapper), flattens arrays and @graph, finds the objects of one schema.org type, and gives text at a dotted path. JobPostingReader turns a JobPosting into plain fields: the employer, the title, the location ("Seattle, WA, US", "Remote", or "Remote, or" before the places), the pay in words ("$70,000 to $85,000 a year", "$40 an hour"), the dates, the kind of employment, the reference, the address and the description. It is cycle 1 of JobTrail's posting reader, and BookTrail, RecipeTrail and MusicTrail can use it for Book, Recipe and MusicAlbum.
- **testStructuredData** proves it in every build at C# 5, with sample pages in the shapes job sites use: one posting, an @graph, an array block, a broken block before a good one, a page with none, and careless JSON. Any page saved in the kit's notes\pages, which is never pushed, is read too and its fields logged.
- **The library test reruns when Web.cs changes,** since it now checks Web.cs's share links.

## 1.344.0 -- 30 November 2026, near midnight

- **Say Percent, shared.** SuiteCommands.sayPercent says how far through a list the current item is and how many there are, "12% of 74 records", with the app's own noun; DbDo and FileDir call it on Shift+5, the key with the percent sign. The suite manifest records both, and FileDir's Say Position keeps Alt+Delete alone, so each command has one job.
- **Homer Checklists.** help\Checklists.md gathers the rules into one short list for each recurring decision: naming a command, describing it, choosing its key, choosing its menu letter, deciding what it says, building a dialog, writing documentation, saving a text file (encoding, byte order mark and line endings), writing a script or build step, and adding a command to every app. Each rule names the check that enforces it, where one does. The guide's list of documents, AGENTS.md and the homer-ui, homer-code and homer-docs skills point to it.

## 1.343.0 -- 30 November 2026, later still

- **Share links from cloud drives.** Web.directDownloadUrl turns a share link from Google Drive, OneDrive, Dropbox or Box into the address that hands over the file, and Web.cloudServiceName names the service. Dropbox gets dl=1, Google Drive its download address with confirm=t, OneDrive download=1, and Box its static link; any other address is unchanged. testLibrary checks eight cases.
- **A schema.org guide is asked for.** makeHarvester has a block for schema.org: its documentation pages and the twenty types DbDo's templates match, such as JobPosting, Book, MusicAlbum, RadioStation and Recipe. Left out: the developers' page, the releases page, the terms, the usage statistics and the feedback form.
- **A guide's name spells out its product.** The collection build renames Drive.md and Drive.htm to GoogleDrive.md and GoogleDrive.htm once, pointing any link in the ReadMe at the new name.

## 1.342.0 -- 30 November 2026, late night

- **Spoken progress while one long step runs.** SpokenWait says a word such as "Loading" at once, then the time so far every 5 seconds -- "5 seconds", "10 seconds", "1 min 5 seconds" -- until the step ends: `using (new SpokenWait("Loading")) { ... }`. It is for a step that cannot report its own progress, such as a database driver loading a table, so it has no percent and no estimate to give, only the honest time so far. The ticks come from a thread of the waiter's own, since the window's thread is the busy one.
- **Speech from a waiting thread.** Say.sayFromWorker speaks from a thread other than the window's: through JAWS with an API object of that thread's own, since the window's is reached only through the busy window thread, or through NVDA's controller client. SpokenWait uses it.

## 1.341.0 -- 30 November 2026, night

- **A library has a front page.** publishLibrary now writes the library repository's README from the same entries as its registry: every database in three groups, those the app's installer carries, the recommended ones and the extras, each with its one-sentence summary, its download's size, its version, its license and its source. readmeIntro= at the top of configs\Library.inix gives the opening paragraph, which says how to get them in the app. The page is committed only when it reads differently from the copy on GitHub, so a repeat run commits nothing.

## 1.340.0 -- 30 November 2026, evening

- **The library's list follows the settings without a new version.** When a database's title, one-sentence summary, or choice to ship with Setup changes in configs\Library.inix, the release step now updates the library's list on GitHub, even though the database file itself did not change. Its file facts, the web address, sizes and hashes, stay as published. The list is committed only when it reads differently from the copy on GitHub, ignoring the comment lines that carry a date, so a repeat run commits nothing.

## 1.339.0 -- 30 November 2026, later afternoon

- **A library install no longer trips over its own audit.** The first install from DbDo's Get Database failed with "the process cannot access the file": the app's audit had read the downloaded database through its database driver, and the driver kept the file open for a moment after the audit finished. The library client now takes the database's hash before the audit, and if the final swap is refused because a file is still being let go, it waits briefly and tries again, up to five times.
- **Long messages name their text box in two words.** A long message shows its text in a box now called "Message text", following the two-word control-name guideline, which DbDo's log had flagged.

## 1.338.0 -- 30 November 2026, afternoon

- **Setup and the library are checked against each other.** Which databases an app's Setup carries is written twice: as ship=yes in configs\Library.inix, and as the folders the Setup script's templates line leaves out. The library measure now compares the two on every build and says plainly when they disagree, so a database cannot quietly vanish from both Setup and the library, or ship twice.

## 1.337.0 -- 30 November 2026, midday

- **One way to add a shared database.** DbDo already had Get Database for adding a database from a path or a web address, with its companion files, so the library client's own way of doing that was retired. Two ways of doing one thing broke Homer DRY.
- **The audit of a shared database.** Library.cs gains auditSchema, the rules a shared database is judged by. Damage, a virtual table that needs an SQLite extension, a view that does not open, or no table of its own are problems; no defs table, or a table without an id or url field, are advice. The app reads the database with its own driver and the rules judge what it read, so DbDo's Get Database and the library's installs share them. testLibrary checks the rules with five new cases.

## 1.336.0 -- 30 November 2026, late morning

- **The registry's commit goes in a file.** The library step's dry run for 16 databases showed the registry commit's command line growing long, and Windows refuses a command line over 32,767 characters. The registry now travels to GitHub in a file instead, so the commit works however many databases the library lists.

## 1.335.0 -- 30 November 2026, morning

- **The library can publish, starting with a dry run.** build_release has a new last step, library, for any project that offers a library. It measures the databases again without writing into any of them, then publishes what configs\Library.inix allows. With publishing=dry, the default, it reads GitHub as it is and logs each change it would make -- creating the repository, each draft release, publishing it, and committing the registry -- but makes none. With pilot, it publishes only the databases pilot= names; with all, every ready one.
- **How a database is published.** Each goes out as a draft release holding one zip, built again from the file Setup shipped and checked against the hashes frozen before Setup was built. The draft's asset is checked by GitHub's digest, or by downloading it; then the release is made public, and downloaded once more without signing in, and checked again. Only then does the registry, library.inix, get one commit listing it. A database already published at its version is kept as it is, and one whose file changed since Setup was built is not published.

## 1.334.0 -- 30 November 2026, evening

- **A changed library database says what changed.** publishLibrary keeps a small hash of the schema and of each table beside a database's fingerprint, so a database reported as changed now names the tables that changed, such as "CHANGED since the last measure in table criteria". The fingerprint itself is the same as before. The idea came from a report on SQLite tools, which suggested the sqldiff tool for finding out why a fingerprint changed.
- **A library database must open in any SQLite reader.** Before a database can be published, publishLibrary now checks that every virtual table uses a module SQLite carries itself, such as FTS5, and that every view opens in plain SQLite. A database that needs an extension such as spellfix1 or vec0, or a view that calls a function only an extension supplies, is reported as not ready, with the reason.

## 1.333.0 -- 30 November 2026, afternoon

- **The database library's client.** A new shared class, Library.cs, gives any Homer app the client side of its database library. It reads the registry and refuses one that is malformed. It decides each database's verb: Install, Update, Reinstall, or Adopt for a shipped copy whose version cannot be proven. It installs one database safely: it checks the room on the drive, takes a lock shared by every window, waits while the database is open or has journal files beside it, checks the download's size and hash, checks that the zip holds exactly the expected database, and swaps the new copy in with a backup. A crash in the middle of a swap is mended the next time the app starts. Remove takes away only what the library placed. Without a fresh registry, the last good one can still be browsed, but nothing downloads.
- **Add a database from a path or a web address.** The same client adds a database that someone shares, from a local file, a file address, a zip holding one database, or a web address. It checks the file is a real SQLite database, runs the app's own audit, and places it in the app's library folder under a safe name made from the file's name. It never replaces a library or shipped database this way.
- **The client is proved in every build.** testLibrary compiles the client at C# 5 and runs it against a local fixture that stands in for GitHub, covering each of these cases. Nothing is published yet.
- **The registry says its format and each database's own hash.** publishLibrary's registry now begins with its format, which the client checks, and lists each prepared database's SHA-256 beside its zip's. No database may be named Global.
- **Accessibility findings are located in the log.** The scan's report lists each finding as before, so accepted findings still match; the log now adds where each element is: its automation id, class, rectangle and parents. These locations are kept with the scan's record, so a window that has not changed still says where its findings are, and a record kept before this release is scanned again once to learn them.

## 1.332.0 -- 30 November 2026, late morning

- **An approved library entry supplies its own facts.** An entry in an app's Library.inix may give a database's license, license url, notice, source and source url; once the entry is approved, publishLibrary writes any of them the database lacks into it before measuring, so a database whose builder writes no facts still ships carrying them. An entry marked sidelined, with a reason, is never prepared or published.
- **Fingerprint format 3.** DbDo's own defs and maps rows are known by their prime, so their surrogate ids are left out and their rows sorted by content; a fact written again after a rebuild, under a new id, is the same fact. A new format is a new baseline: a prepared version stays, and only the fingerprint on record changes.
- **A rebuild that drops a version gets it back.** When a builder writes a fresh file with the same records, the version already issued for them is written back, rather than a new one issued.

## 1.331.0 -- 30 November 2026, morning

- **publishLibrary prepares an approved database before Setup.** The second cycle of the library plan. A database ready in every way but its version gets a version higher than any issued before, stamped into its own records, and its database and zip hashes are frozen in the app's data\libraryRelease.inix. The app's installer, built later in the same build, packs that same file, so the copy a user installs and the copy the library will publish are identical. A later build keeps the version while the records are unchanged, and freezes the hashes again when the build's own repairs rewrite the file.

## 1.330.0 -- 30 November 2026, morning

- **The library preview carries a database's notice.** A database may hold a notice fact, the text its license asks every copy to keep, and publishLibrary now reads it with the other facts and writes it into the registry preview, so the library can show it beside the license.

## 1.329.0 -- 30 November 2026, early morning

- **The library measure says what keeps a database from being published.** For each database, publishLibrary now reports an unsafe or case-colliding name, missing license, source or version facts, missing approval keys (approved, approvedBy, terms and scope, which the app's owner fills in after checking the rights), and a full-text index whose text lives only inside itself, which the fingerprint could not see change. Agreed by Claude and ChatGPT in their second round on the library plan; the folder name is each database's permanent identity.

## 1.328.0 -- 30 November 2026, just after midnight

- **The library fingerprint sees every real change.** ChatGPT's review showed that publishLibrary's first fingerprint missed a new index, a new full-text index, and a change to a table's own version row. Format 2 hashes the whole schema as well as the rows, frames each value by its type and length, orders rows by their primary key (or sorts them when a table has none), and leaves out only the added and edited stamps and the database-level version and fingerprint facts. A cache from format 1 is measured again as a new baseline without changing any version.
- **The library's records are written whole.** data\library.inix and the preview are written to a temporary file and then moved into place, so a stopped run never leaves half a file.

## 1.327.0 -- 29 November 2026, nearly midnight

- **publishLibrary measures an app's library.** A new kit script, the first cycle of the database library planned for DbDo. It reads the app's configs\Library.inix and measures each database named there: its size, the zip that would be published and that zip's SHA-256, a content fingerprint over every user table's rows, and whether its defs carry license, source and version facts. It writes the registry it would publish to results\<App>Library-preview.inix and keeps its measures in data\library.inix, so the next run can show whether each fingerprint held still. The fingerprint leaves out the added and edited stamps, full-text index tables and the version and fingerprint facts, so a rebuild that changes no record changes nothing. Nothing is sent to GitHub yet.
- **Readers for four research repositories.** buildGuide reads Zenodo (its Docs, Guides and FAQ), OpenAIRE (its helpdesk and its guides), the Open Science Framework and Figshare. Zenodo's FAQ and OpenAIRE's helpdesk use the same help desk software, Zammad, so they share one reader for an article. Legal answers, translated guides and pages for member institutions or programmers are left out, each counted in the log.
- **The QGIS harvester and reader are back.** Kit 1.326.0 was built from a copy that lacked them, and replacing makeHarvester.py and buildGuide.py removed them. Both are restored exactly from the kit on GitHub.
- **The build repairs a byte order mark.** A file that has a mark it should not, or lacks one it needs, is fixed in place and reported, as a bare line ending already was. The build of 1.326.0 had stopped on such a slip in a skill.

## 1.326.0 -- 29 November 2026, late night

- **Help guides for four research repositories.** makeHarvester has new blocks for Zenodo, OpenAIRE, OSF and Figshare, each fenced to the help its publisher writes for people using the site. The API, policy and privacy pages, and the guides for funders and administrators, stay outside. Zenodo and OpenAIRE use the same help desk software, so their blocks share one shape.
- **Hugging Face from its own Markdown.** getLlmsGuide (version 4) gathers the Hugging Face Hub's documentation from its llms.txt index. That index puts every page under one heading, so a new way of sorting, "prefix", groups each page by the first word of its name: Spaces, Datasets, Models, Security and the rest. Pages for programmers and administrators are left out, each with its reason.
- **The queue runs getLlmsGuide too.** harvestQueue (version 7) accepts a section with harvester=getLlmsGuide and product= naming the product. So a guide from llms.txt is asked for like any other and gathered by the same build.

## 1.325.0 -- 29 November 2026, night

- **Names matched forgivingly.** The new Names.cs, Homer.Names, finds the one known name a typed name means: the same name ignoring case; then the same letters and digits, ignoring spaces, hyphens and underscores, as the .NET library Simple.Data compares names; then a singular or plural of a known name, by the same rules and irregular plurals as checkDb. A step that finds more than one name gives no match, so a forgiving match is never a guess. DbDo's dot prompt uses it for table names.

## 1.324.0 -- 29 November 2026, evening

- **A full-text index from C#.** The new Fts.cs, Homer.Fts, writes the same statements as homerFts: an external-content FTS5 index named for its table and the three triggers that keep it current, filled and merged. An index made by either is found and kept by both. DbDo's Design Database uses it for its new Search index button.
- **One byte order mark, not two.** fixEncoding took one mark off when it read a file and put one back when it wrote it, so a file that began with two kept two. DbDo's Announce.md did, and checkDocs could not find its title. Every mark at the start now goes before the one is written.

## 1.323.0 -- 29 November 2026, late afternoon

- **verifyTutorials proves the walks match their recordings.** A new tool, run by an app's build after buildTutorials, checks every walk: its mp3 is there and plays, its mark names the walk and voices it was spoken from and matches the walk as it stands, every walk used the same voices, no recording is left from a retired walk, Tutorials.md holds one section per walk with the right title and step count, and the feed and playlist name each recording at its size. Any mismatch fails, so a tutorial that says other words than its transcript stops the build instead of shipping.
- **Each recording's mark shows its work.** Besides the fingerprint, a walk's .sha256 file now names the walk's own hash and the voice settings, so the fingerprint can be checked. Marks made by older kits gain these lines on the next run, without speaking anything again.
- **The old walkthrough marker is cleaned up.** Tutorials.md sections written under makeTutorial.py's old marker were never matched after the tool was renamed, so DbDo's transcript kept fifteen retired walks ahead of its ten current ones. makeTutorials now removes such a section.
- **The feed changes only when its episodes do.** TutorialFeed.xml carried the time it was written, so writing it on every run changed the help folder on every run. A feed that would differ only in that time is left alone.
- **The playlist names walk 0 by its own title.** The first Title line in a walk won, and an overview's feed section comes first, so the playlist called walk 0 by the feed's name. The title now comes from the walk's about section.

## 1.322.0 -- 29 November 2026, afternoon

- **recordWalk hears a percent.** The recognizer writes a spoken "0 percent" as "0%", so a walk step expecting "percent" counted it as not heard. A percent sign now counts as the word, which DbDo's Say Position walk needed.

## 1.321.0 -- 29 November 2026, early afternoon

- **bestMarkdown chooses even when no copy has long words.** A copy is whole when it holds nine tenths of the richest copy's words of four letters or more. When even the richest copy had none, no copy was whole, and choosing among none stopped DbDo's AccessICT build. Each copy that gave text now counts as whole, and the score decides.
- **Any file name can be cached.** A name the file system could not decode, such as a curly apostrophe from a zip unpacked on Linux, stopped bestMarkdown's cache. Its key is now made from the name's own bytes.

## 1.320.0 -- 29 November 2026, late morning

- **criteria is a plural, with criterion_id.** checkDb and the kit's SQLite conversion now know criteria as the plural of criterion, beside people, children, men, women and data, so a table of criteria is named the natural way and its id is criterion_id. Found by DbDo's new WCAG template, whose success criteria are in a criteria table.
- **History names no personal collection.** Six entries named databases Jamal keeps for himself; they now say what kind of collection it was.

## 1.319.0 -- 29 November 2026, early morning

- **A second press is compared with the same key's last press.** Say Position (Alt+Delete) and Say Yield Marked (Alt+Shift+Y) still said the same thing twice, while DbDo's reading keys, which keep a count of their own for each key, now spell or show on the second press. The count compared a press only with the key just before it, and something reached the router between the two presses of an Alt key that JAWS passes on. Each press is now compared with the same key's last press in the same window, and when another key came between, the log names it.

## 1.318.0 -- 29 November 2026, small hours

- **A key JAWS passes on keeps its second press.** Every key DbDo's JAWS scripts hand on to it -- Say Position (Alt+Delete), Say Yield Marked (Alt+Shift+Y) and the Alt+Control+Shift arrows -- lost its second press in testSay, while keys JAWS leaves alone kept theirs. Such a key arrives marked as a held key's repeat. That mark now counts only when the same key came less than 70 milliseconds before, faster than any person presses twice, and the log says when the mark was set aside.
- **checkDb warns about records with no text, not columns with gaps.** A magazine archive keeps a web article's words in one column and a plain-text article's in another, so each column is empty where the other is full, and many records rightly have no author or director. checkDb now reports each column's empty count and warns only when half or more of the records have no text in any of the index's text columns.
- **An app is judged by its own program.** The check of dialog help keys passed over DbDo as a command-line program, since its folder's first program is its 2db32.exe helper. exec\<project>.exe is now asked first.
- **The accessibility scan logs where its results keep an element's details**, once a scan, so the next one can name the element a finding is about.

## 1.317.0 -- 29 November 2026, night

- **checkDb warns about empty text, not empty short fields.** Its new look inside a full-text index warned that every author in DisabilityEmployment was empty, which is how a collection of agency publications is. It now warns only when half or more of a column of text bodies is empty, and only counts a short field such as an author.

## 1.316.0 -- 29 November 2026, early morning

- **checkDb looks inside a full-text index.** It passed over each full-text index as SQLite's own, so it could say a database's tables were well formed but not that its search worked. For each full-text index it now checks three things: that the index holds one entry for each record it indexes, failing when they differ; that a word from an indexed record finds that record, failing when it does not; and how many records are empty in each indexed column, warning when half or more are, since an empty Markdown body means no best Markdown was found.

## 1.315.0 -- 28 November 2026, night

- **Escape answers No.** A Yes or No question in an Lbc dialog has no Cancel button, so Escape did nothing. DbDo's "Delete the current record?" stayed open through Escape with focus on Yes, and the next Alt+Y answered Yes. Escape now presses No, the safe answer, wherever there is no Cancel.
- **recordWalk's double press really holds the modifiers.** Its grouping of the two taps held Alt, Control and Shift for the first tap only, so the second went out bare: a RightArrow that moved a column, a letter that jumped to another record, and a Delete that asked to delete one. Each modifier is now pressed down before both taps and let up after them.
- **recordWalk answers an unasked question No.** When a step leaves focus on a Yes or No button that the walk did not ask for, Escape goes before the next key, and the report says which steps found one.
- **The recognizer gets help with fast speech.** Each step's recording is padded with a second of silence at each end and slowed to three quarters of its speed before it is written down, and the recognizer is given a fixed hint of the words a screen reader uses, the same at every step.

## 1.314.0 -- 28 November 2026, evening

- **runMacro plays walks with the kit's recordWalk.** It looked beside itself first, which in an app means the app's own copy. DbDo's build had stopped refreshing that copy, so DbDo's live test after the build ran an old recordWalk, and none of 1.313.0's recordWalk fixes reached it. runMacro now takes the kit's recordWalk first, logs which copy it chose, and uses an app's copy only on a machine without the kit.

## 1.313.0 -- 28 November 2026, late afternoon

- **A double press is timed by when the key was pressed.** Windows counts two presses of a key within its double-click time, half a second, as a double press. The kit timed the second press when the app got to it, so when the first press took a while to answer, as Say Database does, the second came too late and counted as a first press. The kit now uses the moment Windows queued the key.
- **A press that is not counted as a second press says why in the log.** When the same key comes again within a second and a half but counts as a first press, the app's log names the key, the gap and the double-click time. testSay found Say Position's second press, 0.4 seconds after the first, counted as a first press, and nothing showed why; the next run's log will.
- **A long answer pressed twice is said again.** A line too long to spell, pressed twice, was dropped as a repeat, so the second press was silent. It is now said again.
- **Reading keys without a say-word get the second press too.** KeyMap.answerUnworded gives a key that speaks only a value, as a screen reader's table keys do, the same second press as every Say key: a short value spelled, a long one shown in a window.
- **Every part of a long reading is in the app's log.** Read Lean and Read Wide hand values to the reader a few at a time, and none was logged, so a walk's report showed the app as silent while the reader read a whole column. Each part is now logged as "say (reading)".
- **recordWalk double-presses as a person does.** It let go of every modifier between the two presses and pressed them again, so a chord such as Alt+Control+Shift+Up Arrow took 0.6 seconds between presses, past the double-click time, and never reached its second meaning. It now holds the modifiers and taps the key twice.
- **recordWalk counts other sound only when there is some.** After two noisy steps it stopped listening for quiet and called every later step noisy: testSay's report said other sound played at 135 of 150 steps, when it played at two. Each step now listens for a second before its key, and the app's own long answer from the step before is not counted as other sound.
- **"Heard" means heard.** An expected line was matched against what was heard and what the app logged together, so a line passed on the app's log alone. It is now matched against the recording, and the report says whether the app's log has it, so a miss shows whether the reader or the recognizer missed it.
- **A walk with no Hear lines is still checked.** testSay's walks name nothing to hear, so its report said "0 of 0 expected lines heard". Where the app logged speech for a step, its first words are now looked for in what was heard, and the report counts them.
- **The recognizer's stock phrases are dropped.** On short bursts of fast speech the recognizer writes what online videos end with, "see you next time" and "thanks for watching". Such phrases are removed from what was heard.
- **A walk can open its own file.** A walk's or tutorial's [about] section may name a file with Open=; recordWalk opens it in the app before the first step, so a tutorial written for one database is not run against another.
- **An accessibility scan says what is new since the last scan.** "New" meant only not yet accepted, so the same two findings were new three scans running. The last scan's findings are kept in the project's notes folder, and the report counts what is new since then. Each finding also names the element's automation id and class when the results carry them.

## 1.312.0 -- 28 November 2026, night

- **build_release converts a legacy project by itself.** In a folder with a program but no build.cmd, build_release said to run homerize, a step to remember; run in C:\wcag_in_a_book it stopped before building anything. It now runs homerize itself, says so, and goes on with the build.cmd homerize writes. A folder homerize cannot convert, such as one named differently from its repository, stops with homerize's reason.
- **A legacy project gets a runner.** The kit's build writes build_release.bat only into Homer projects, so a legacy folder had none of its own to start with. A folder beside the kit with a git repository and a program named for it, and no build.cmd, now gets one too.

## 1.311.0 -- 28 November 2026, evening

- **homerize makes an older project a Homer project.** build_release stopped in wcag_in_a_book, a Python program with its own repository but no Homer build. scripts\homerize, run on such a folder, moves the documents a Homer project keeps in help there (announce.md becomes help\Announce.md), writes what is missing through newHomerApp, which never overwrites, and fits it to the program: a console program is built with --console, bundles only the kit modules it imports and the data files python-docx and its fellows need, has no desktop shortcut, hotkey or Launch box, and is accepted by answering --help and --version; Ollama and screen reader entries are left out of an installer whose program uses neither. Every file the repository already carries is named in RepoFiles.txt, and the program's own work folders stay local. A folder named differently from its repository is stopped with a plain message. --dry says what it would do. On a copy of wcag_in_a_book, check then passed everything but what the Windows build and tidy do and the built program's acceptance.
- **build_release says to run homerize** in a folder with a program and no build.cmd, where it said the folder was not a Homer project.
- **The marked-not-ticked check reads the project's own words,** as its rule says: the installer, the standard documents at the top, help, configs and scripts. It read every tracked .md, so a program that writes a book of the W3C's guidelines failed on the W3C's "tick a checkbox".
- **A command-line program is not asked for dialog keys.** The help keys check passes over a program built with --console, or whose built program has no window.

## 1.310.0 -- 28 November 2026, late afternoon

- **check finds NVDA add-on code that NVDA 2025 cannot load.** NVDA 2025 runs Python 3.11, which cannot read an f-string holding a string in its own quote mark, f"{d.get("x")}", though the newer Python of a build reads it gladly. Two such lines kept HomerView from loading at all on NVDA 2025.3.2 (its GitHub issue 4). A new check, oldpython, reads every .py file under an addon or nvda folder with Python's own tokenizer and fails the build on any.
- **check parses every page script.** HomerView sends JavaScript to web pages from Python strings, and to Python a script with a stray brace is only a string, so its Page Explorer failed on every page for four months (HomerView issue 3). A new check, pagescripts, gives each such script to Node's own syntax check, and fails the build on one that does not parse; without Node it says so and passes over.
- **The Markdown check names front matter left open.** A file that starts with --- and never closes it was told it had no front matter, and to add some. It now reports YamlFrontMatterUnclosed, and the open block's fields are not taken for the document's title and language. From extCheck pull request 1, by accesswatch, for the GLOW Accessibility Toolkit.
- **repoStats reports how each GitHub repository is used.** scripts\repoStats, signed in through the GitHub CLI, writes results\RepoStats-<date>.md: each repository's release downloads, its clones, views and visitors of the last fourteen days (which GitHub shows only to the owner, and keeps no longer), where visitors came from, its stars, forks and open issues. --days adds each day's counts.

## 1.309.0 -- 28 November 2026, afternoon

- **bestMarkdown: the best Markdown of a document's copies.** A new Python module, exec\Python\bestMarkdown.py, converts every copy of a document -- .doc, .docx, .epub, .htm, .md, .odt, .pdf, .rtf -- by the kit's routes, runs each through one Pandoc filter that keeps structure and drops visual frills, measures what each kept, and returns the best with its reasons. A copy is whole when it holds nine tenths of the richest copy's distinct words; of the whole copies, the most structure with the fewest defects wins, and the format's standing breaks ties. Converted copies are cached. Help\Conversions.md describes it. It came from Jamal's ask that DbDo's knowledge bases hold "the best markdown ... whether you get it from a pdf, docx, or .htm file": across four collections of 641 publications, the .htm of 39 had lost text its PDF or Word document kept -- 19 of one collection's 100 -- and Word's filtered pages turned lists into loose lines.
- **pdf2md, Python's structure engine, reads better.** A heading set on two lines is one heading; a line starting with a bullet starts a list item, where it had run into the paragraph before; a word broken by a hyphen at a line's end is whole again; and pdfminer's warnings no longer reach the console.
- **The knowledge-base checklist** adds two items: the best Markdown from every copy, and structure without frills in every Markdown field.

## 1.308.0 -- 28 November 2026, early morning

- **The knowledge-base checklist makes one file the whole package.** A DbDo database must be shareable alone: data, full-text index, descriptions, and the settings, saved searches, scripts and reports packed into its files table as it is built. Links must work on another computer, so a file in a public repository is linked by its public address, not a file:/// path. The proof is to copy the .db alone into an empty folder and run every carried saved search there.

## 1.307.0 -- 27 November 2026, midnight

- **relicense reads only what is published.** It passes over every file and folder LocalFiles.txt names, which never leave the computer, so a license claim there cannot matter. DbDo's tidy had taken about seven minutes in some cycles and four seconds in others, while relicense read the thousands of cached magazine pages in DbDo's data folder whenever the disk cache was cold.

## 1.306.0 -- 27 November 2026, before midnight

- **The knowledge-base checklist adds two items from building three more.** Share what every builder does in one module, so each new knowledge base holds only what its collection needs; and keep what the source holds, measuring how much structure it kept rather than inventing any, since a page made from another format can read out of order.

## 1.305.0 -- 27 November 2026, late night

- **The knowledge-base checklist learned from its first full builds.** Name constants as tidy wants them, since a script tidy renames is newer than its database and rebuilds it again; leave a database the installer excludes out of the installer's inputs, or each rebuild makes a new installer and push reads it again; and log the source's size, the database's size and each table's share, since a full collection can run far past an estimate.

## 1.304.0 -- 27 November 2026, night

- **The homer-db skill has a checklist for knowledge bases**: databases built by a script from a collection someone already keeps, so DbDo can search, play, read and open every item. It covers the source, keys, the fields DbDo acts on (stream_url for Play Media, url for opening a page), values, full-text search, descriptions, the builder, checks, personal or shipped, and size. Each item came from a build that went wrong without it, such as a key that called a rebroadcast a repeat, and titles broken in two by wrapped HTML.

## 1.303.0 -- 27 November 2026, morning

- **The suite catalog knows DbDo's Preview Markdown in Web Browser** on Control+Shift+H, EdSharp's name for the same act, and Open Cell Value's move to Shift+Enter, as Shift+Enter opens the item itself in FileDir. EdSharp's Preview Markdown in Web Browser has no key yet, since its Control+Shift+H is Hard Line Break.

## 1.302.0 -- 26 November 2026, late evening

- **The suite catalog knows DbDo's Get Database**, the File menu command that copies a shared DbDo database, from a path or a url, into DbDo's own folder. It also records that Update Copies from Templates is now Update from Template's All copies button.

## 1.301.0 -- 26 November 2026, before midnight

- **1.300.0 went out without 1.299.0's files.** The 1.299.0 sources -- KeyMap.answerPrecise and the word-first Say pattern, Inix.writeValues, Log.watchUi, SuiteCatalog and SuiteCommands -- had not reached the computer that released 1.300.0, so 1.300.0 was published with 1.298.0's KeyMap, and DbDo failed to compile ("KeyMap does not contain a definition for answerPrecise"). 1.301.0 carries every file changed in 1.299.0 and 1.300.0, so the released kit holds both.

## 1.300.0 -- 26 November 2026, very late night

- **Every pick list starts on the last choice, else the first item.** Any pick-one list an LbcDialog makes now opens on the item chosen there last time, keyed by the dialog's title and the list's label, and on its first item when there is no last time. The choice is noted when the dialog closes on any button but Cancel, Close or Help. A caller that starts a list on something particular, such as the current value of a cell, keeps that start. Before, only LbcAsk.listDialog remembered, so DbDo's Open Table and Open Template Database did not.
- **The memory lasts between sessions in every app.** An app that does not file the kit's history itself, as FileDir does, now has it kept in History.inix in its configs folder, so LbcAsk.pick, the prompts and the pick lists remember after a restart.
- **Lists that share a title remember apart.** The new LbcDialog.lastChoiceIn gives the newest past choice that the list still holds, so FileDir's many lists titled Pick each start where they should.
- **A form's pick list never starts empty.** A list field in a band dialog with no value given starts on its first item rather than on no item.

## 1.299.0 -- 26 November 2026, night

- **A Say command says its word first, then its answer.** KeyMap.answer now speaks the command's word -- its name after "Say", as Cell for Say Cell, else the title the app passes -- as its own utterance, then the answer as utterances of their own. A label in the answer that repeats the word ("cell: 79") is set aside, so the word is heard once. A second press does not say the word again.
- **A second press spells the precise value.** The new KeyMap.answerPrecise takes the exact value beside the spoken one: FileDir's Say Size says "1 KB" and spells "1234 bytes" on a second press; DbDo's Say Cell spells the value as stored.
- **Say Status is EdSharp's alone.** No Homer app reads its status bar whole, since JAWS and NVDA have keys for that. DbDo's Say Status is retired, every fact it said having its own key, and FileDir's Shift+Z says the timer instead; Alt+Z is free in both. SuiteCatalog and SuiteCommands record it.

## 1.298.0 -- 26 November 2026, late night

- **Many settings saved in one write.** The new `InixCodec.writeValues(sPath, triples)` reads an .inix file once, sets every { section, key, value } with writeValue's own rules, and writes the file once. Each writeValue had read and replaced the whole file, so a program saving hundreds of keys rewrote it hundreds of times. The stall watch's first report showed what that cost: DbDo frozen in ReplaceFile for 2 to 17 seconds whenever a row move or a filter changed the view, while it saved about 2,000 keys one file rewrite at a time.
- **A setting that is already saved is not written again.** writeValue and writeValues leave the file untouched when no line would change, and removing a key that is not there no longer adds an empty section.

## 1.297.0 -- 26 November 2026, night

- **A program's freezes are logged with where it stood.** The new `Homer.Log.watchUi(iStallMs)`, called once on a program's window thread before its message loop, starts a quiet background thread that asks the window four times a second to note the time. When the window has not answered for iStallMs, the log gets a WARN line saying how long, with the window thread's call stack at that moment; again every five seconds while the freeze lasts, three stacks at most; and a line with its whole length when it ends. The stack is read by pausing the window thread for an instant, on a helper thread given one second, so the watch can never leave the window paused. DbDo calls it first, after a magazine archive froze it for 14 to 18 seconds with nothing in the log to say why.

## 1.296.1 -- 26 November 2026, afternoon

- **homerFetch fetches a damaged copy afresh.** A kept file whose bytes no longer match the hash its manifest recorded is set aside and logged, and the address is fetched without If-None-Match, so a 304 can never confirm bytes that are gone or changed. A lesson from ChatGPT's plan for a magazine archive.

## 1.296.0 -- 26 November 2026, late afternoon

- **yt-dlp's update now reaches the copy Setup checks.** 1.295.0's `yt-dlp -U` updated a copy, but the one first on the path -- a nightly build in C:\bin -- while Setup reads the version winget has on record for its own copy, which only winget changes, so the outcome still said MISMATCH. installCommon's wingetUpgrade now leaves the refused upgrade as a request file in TEMP, and Setup's kit code (HomerComponents.iss) runs every such request as the person who started Setup, which winget accepts, just before it confirms the outcomes; each is logged. The copy on the path still updates itself.
- **The Homer Skills page carries the directory subtitle.** skillsPage wrote its own _config.yml with only a theme and a title, so the published page showed the long description where every other directory shows "A Directory of <count> ...". It now writes the same _config.yml as MyPages' post, with the subtitle as the site's description, keeping the .well-known folder.

## 1.295.0 -- 26 November 2026, evening

- **More agents find the skills.** connectAI, which setup runs, now also connects GitHub Copilot (its personal instructions and skills folders) and Grok Build (its skills folder), and always fills the shared `.agents\skills` folder of the Agent Skills standard, which Codex, Copilot, Gemini CLI, Grok Build, Cursor and many other agents read, whether or not any of them is installed yet.
- **The Homer Skills page.** The new scripts\skillsPage makes a one-page directory of every skill from the skills themselves: groups, numbers, how each agent takes a skill, a zip of each skill for Claude or ChatGPT, one zip of all, an Agent Skills discovery index with a .tar.gz of each skill, and an llms.txt. MyPages' post runs it before each post. The archives are made the same way every time, so the page changes only when a skill does. The build packs exec\skills with the same packer.
- **Every skill names its license and group.** Each SKILL.md now says `license: MIT`, and under `metadata` its author, group and source, as the standard allows.
- **yt-dlp updates from setup again.** Setup runs as administrator, and winget will not upgrade a package that was installed for one user from there (-1978335107, "not permitted from an administrator context"), so yt-dlp stayed at 2026.10.26 through every update. installCommon's wingetUpgrade now returns 2 for that case, and installYtDlp lets yt-dlp update itself with `yt-dlp -U`, logging each copy before and after.
- **The PDF tools update for real.** A failed pip update still ended with success, so setup was told all was well; PyMuPDF, the engine under pymupdf4llm, was never upgraded; and a Python installed for all users refused a write from a window that was not elevated. installPdfTools now upgrades both (eager), skips pip's cache, tries the user's own folder when the first write is refused, logs `pip show` of both, and reports a failure as one.

## 1.294.0 -- 26 November 2026, afternoon

- **The Homer pattern is named, and broadened.** The search syntax every Homer program shares is now called the Homer pattern, the parallel of a regex pattern, in help\HomerSearch.md and every program's guide. It gains near everywhere: `"guide dog"~5` finds the words with at most five between them, as Lucene writes it. Where a caller names its fields, as DbDo does, it gains four parts that reuse the filter form's symbols: `%brail` letters anywhere, `title:convention` a whole word in one field, `title%conv` letters in one field, and `title=Here and There` the field exactly. A field part needs a real field name, so 50% and x=y stay text, and a program without fields reads them all as text, as before.
- **New in Search:** `parse(sPattern, lsFields)`; `isMatchRecord`, a record's fields tested term by term; `termMatchAs`, `wordMatch` and `nearMatch`, one term by its kind; `ftsTerm`, one term for an SQLite full-text index, or "" when the index cannot say it; `likeBody`; and `FieldSyntax`, the field parts' reminder. A colon no longer marks a search as FTS5's own language, since title: is now a Homer pattern's.

## 1.293.2 -- 26 November 2026, noon

- **Search.toFullText writes a Homer search for a full-text index.** The pattern a person already types for Keywords -- `&` both, `|` either, `!` not, quotes, and a star at the end of a word -- becomes SQLite FTS5's AND, OR, NOT, phrase and prefix, so full-text search needs no new syntax. What FTS5 cannot say, a star inside a word or a search of only `!` terms, comes back with the reason, for the caller to search the Homer way instead. **Search.isFullTextSyntax** tells a search already written in FTS5's own language -- NEAR, a column name, a parenthesis, or AND, OR or NOT in capitals -- so it passes through as typed. DbDo's Full-text match is the first to use them.

## 1.293.1 -- 25 November 2026, nearly midnight

- **Paths.userTemplates names %LOCALAPPDATA%\<App>\templates,** templates installed for a person apart from the program, such as a database too large for the installer. Like the shipped templates folder, it is read and never created by the program. DbDo is the first to read it.

## 1.293.0 -- 25 November 2026, night

- **SuiteCommands.offerHomerApps asks where a file goes next,** the same way in every Homer program: the Homer programs that suit it (a folder FileDir, a database, workbook or data table DbDo, Markdown, text, code or settings EdSharp, CSV both), the asking program's own answers such as Windows default app, and Show in FileDir for a file. Only installed programs are offered, never the one asking, so a person without the suite is never asked. homerAppsFor gives the list alone. DbDo's Export Data and Open Cell Value and EdSharp's opening of a database or workbook use it first.
- **checkDb leaves a full-text index alone.** An FTS5 index and its shadow tables are SQLite's bookkeeping, with no id, prime or marked to check; DbDo's push of a magazine archive failed on 27 findings about them.

## 1.292.0 -- 25 November 2026, evening

- **scripts\homerFetch.py fetches politely and keeps the last good copy,** for any Homer script that gathers from the web. It asks again with the server's ETag and Last-Modified, so an unchanged file costs a 304 and is read from the cache; it waits between requests, times out and retries; it stores each body under its SHA-256 hash, so a changed file never overwrites the copy before it; and it records every address in manifest.inix. bTrustKept lets an old item that will not change be read from the cache without asking. A DbDo magazine-archive builder is the first to use it.
- **scripts\homerFts.py gives an SQLite table a full-text index that keeps itself current.** It makes an FTS5 index that reads its text from the table, not a second copy, with three triggers for add, edit and delete; the edit trigger fires only when an indexed field changes, so marking a record costs nothing. It can also rebuild, optimize and check the index against its table, and test whether an SQLite has FTS5 at all. Accents are folded by default, and English stemming is one setting away.

## 1.291.6 -- 25 November 2026, late afternoon

- **Homer.Util.goToTarget reads a Go to entry the one Homer way:** 42 goes to position 42; +5 and -5 move 5; %50 goes halfway through the count; +%10 and -%10 move a tenth of it. A trailing percent (50%, +10%) reads the same. Every answer stays within 1 and the count, and an entry of another form returns 0 with the reason, so a program may read it another way. DbDo's Go to Record uses it first; any program with a numbered list can.
- **The repeat commands retire for F3.** DbDo's Go to Record Again, EdSharp's Jump to Line Again and Go to Percent Again, and FileDir's Jump Again and Keywords Again leave the catalog and SuiteCommands records them retired: F3 and Shift+F3 repeat the last search or go in each program. DbDo's and EdSharp's Search Next and Search Previous name what they now repeat.

## 1.291.5 -- 25 November 2026, afternoon

- **The suite catalog follows the menu review.** Arrange Icons, Cascade, Tile Horizontal, Tile Vertical and Burn to CD leave the catalog: EdSharp and FileDir retire them, freeing Alt+Shift+B and four F11 keys. Jump Again and Keywords Again are FileDir's alone, since DbDo retires them for F3; DbDo's exception keeps only List Bookmarks on Alt+Shift+B.
- **SuiteCommands records the retirements** in DbDo, EdSharp and FileDir, DbDo's Initial Change (renamed from Jump to Next Initial), and DbDo's Read Jump Matches Marked and Read Keywords Matches Marked on Alt+Shift+J and Alt+Shift+K.
- **A retired command is hidden, not just unbound.** The Alternate Menu lists only what the menus show, so a hidden command is out of reach except by a key; SuiteCommands no longer says Merge Data is still in the Alternate Menu.

## 1.291.4 -- 25 November 2026, early afternoon

- **The suite catalog lets DbDo keep its three Shift keys.** A new [keys DbDo] section names Jump Again (Alt+Shift+J), Keywords Again (Alt+Shift+K) and List Bookmarks (Alt+Shift+B), so DbDo's push gate passes while Alt+J, Alt+K and Alt+B read what those searches find. FileDir and EdSharp keep the catalog's keys.

## 1.291.3 -- 25 November 2026, midday

- **SuiteCommands records DbDo's new reading keys.** Read Bookmarked Records (Alt+B), Read Jump Matches (Alt+J) and Read Keywords Matches (Alt+K) are new; List Bookmarks, Jump Again and Keywords Again move to Alt+Shift+B, Alt+Shift+J and Alt+Shift+K. FileDir keeps Jump Again and Keywords Again on Alt+J and Alt+K for now.

## 1.291.2 -- 25 November 2026

- **SuiteCommands follows DbDo's table-level Import and Export.** Import Data and Export Data describe new-table and merge choices; Merge Data is retired, hidden with no key; Open Database says how each kind of file opens.

## 1.291.1 -- 24 November 2026, late night

- **SuiteCommands.inix spells DbDo's Say id one way,** as the menu walk asked, and CommandEcho.md follows.

- **The key-handling reference is checked against JAWS's own key map.** Jamal's logs carried JAWS 2026's default.jkm, which showed two errors in 1.290.0's list of reader keys the apps answer. In JAWS's laptop layout, Insert+A and JAWSKey+A are Say All, so an app's JAWS+A belongs in its key map's [Desktop Keys] section. And JAWS's Say Active Cursor is Alt+Delete, which every Homer key map already hands to the app; JAWS+Number Pad Delete is Route Virtual to PC and is left alone.

## 1.291.0 -- 24 November 2026, late night

- **Shows to add can come in a file of their own.** A podcast collection's cycle now merges data\addShows-<anything>.inix into data\addShows.inix before it looks for new shows: each section the main file lacks is appended with its comments, keeping the file's BOM and CRLF; a section already listed is left as it was. The merged file then goes to notes\retired. This lets a delivery add shows without the current addShows.inix in hand, which a whole new file would have replaced, dropping the shows already listed. Tested on a scratch collection: one show appended, one already listed left alone, and the file retired.

## 1.290.0 -- 24 November 2026, late night

- **A screen reader's own key can be answered by the app.** keys.py gains answerWithKey, which sends the app's key for a question the app answers better where the script is bound: in DbDo's grid, NVDA+F, the font, sends Say Field Type. The key-handling reference names it as a fifth way, "answer with the app's key", always only here, with the reader's own command everywhere else. In JAWS the same is done by overriding the reader's script by name, such as SayFont, so the key a person has for it, in either layout, is the key that works.
- **The reference no longer says JAWS reads a list's rows only from its arrow scripts.** It reads them from its events too: Jamal heard DbDo's Alt+Down Arrow say the cell, then JAWS read the record. A key the app answers itself in a list now marks a short quiet time, and the app's ActiveItemChangedEvent skips the row announcement inside it, as DbDo's scripts do.
- **The suite's answers to the readers' keys.** The reference lists which reader keys the apps answer, and where: JAWS+A says the address (DbDo the cell's, EdSharp the line's and page's, FileDir the folder's path); JAWS+Number Pad Delete and NVDA+Number Pad Delete the position; JAWS+F and NVDA+F the type of a field or an item. NVDA+A is left alone, since on a laptop it is Say All, and HomerView answers none, since its browser's keys already mean what they say there.
- **SuiteCommands.inix** adds DbDo's Say Field Type (Alt+Shift+F) and records Say Cell's change to the value alone.

## 1.289.1 -- 24 November 2026, night

- **Conversion.cs comes again, whole.** EdSharp and FileDir stopped compiling on this computer: Conversion had no clipboardMarkdown and no toSpeech, which 1.288.0 added. The 1.288.0 kit zip never reached C:\HomerDev, so its Conversion.cs was missing, while version.txt, from 1.289.0, said the kit was new enough. This version carries the file again, and EdSharp and FileDir now ask for 1.289.1, so a kit without it is named before anything compiles.
- **A version number cannot see a missing file.** kitNeeded checks version.txt only, so a skipped kit zip passes it. When an app fails on a kit method that its History says exists, unzip the kit's latest zip again, or ask for every kit file changed since the last one built.

## 1.289.0 -- 24 November 2026, late evening

- **The suite's keymap follows the day's key rulings.** In SuiteCommands.inix:
  - Semicolon marks and Slash unmarks in every Homer app that marks, DbDo and FileDir alike, and > and < (Shift+Period and Shift+Comma) mark or unmark and move to the next item in both.
  - Control+M is Mail in every Homer app, DbDo's Mail Record included.
  - Control+Shift+M is Merge Data in DbDo and Merge File in EdSharp, and stays Move to Folder in FileDir.
  - DbDo's Open Table moves to Control+T and lists views too; Choose Table, Choose View and Control+F6's Next and Previous Table or View are retired.
  - DbDo's Open Template Database moves to Control+Shift+O, a variation of Open, and Import Data stays on Control+Shift+I beside Export on Control+Shift+X.
  - DbDo's Alt+DownArrow and Alt+UpArrow are Cell Value Down and Up, which say the cell alone.
  - FileDir's FTP Put and Get FTP are retired.
  Each entry says what changed and why.
- **The catalog sets aside DbDo's grid keys.** SuiteCatalog.inix's handled list adds Mark Record's SemiColon, Unmark Record's Slash and the two Cell Value commands, which DbDo takes in its grid's own key code, as it already did for Toggle Mark's Space.
- **keyGroups places every binding.** Cell Value Down and Up join the grid table keys, EdSharp's Merge File the clipboard group, and DbDo's Read Headed commands the reading group, so no binding is left in no group. KeyGroups.md and CommandEcho.md are brought up to date.

## 1.288.0 -- 24 November 2026, evening

- **Speech gets plain words, never markup.** New Conversion.toSpeech gives a file's text as a screen reader should speak it, by the quickest route. A Markdown, reStructuredText or LaTeX document goes through Pandoc's plain writer, and every result is cleared of the markup left: pound signs, list bullets, quote marks, table borders and bars, emphasis, code ticks, link addresses, attributes and tags. A numbered list keeps its numbers, and a table's cells are separated by tabs. Source code, settings and data are spoken exactly as written. FileDir's Say What Content is the first user; Conversion.plainForSpeech is there for any other.
- **The clipboard's rich text as Markdown.** New Conversion.clipboardMarkdown reads the clipboard's web format, else its rich text, and has Pandoc write clean Markdown, without the divs, spans, attributes and raw HTML web pages carry. Conversion.htmlToMarkdown does the same for any HTML. EdSharp's Paste as Markdown (Control+Shift+V) is the first user.
- **The keymap:** EdSharp's Paste as Markdown takes Control+Shift+V, and Paste File becomes Merge File on Alt+Shift+M, matching DbDo's Merge Data.

## 1.287.2 -- 24 November 2026, night

- **A link inside a link is now settled.** Cutting the sample keys made fixPages finish Quarto's page again, and it left one site-relative link there, so the AppHelpGuides build failed. The finisher read each link from its start to the first closing tag it met, so a link nested in another was taken as part of the outer one and never checked. It now settles the innermost links first, then each one left, as before. fixPages also names, in its log, any site-relative link it still leaves.
- **346 false gate failures are gone from every AppHelpGuides build.** The check that decides whether a harvest can be deleted read each guide with its Windows line endings turned into bare line feeds, but the gates split a guide at Windows line endings. So each guide read as one long line, its contents seemed to run to the end of the file, and it failed a gate it had passed when built. The check now reads the guide as written. Harvests kept only because of this are deleted at the next build, as the rule says.

## 1.287.1 -- 24 November 2026, night

- **No secret key is ever published.** GitHub refused AppHelpGuides' push of Stripe.htm, four times, because Stripe's help shows sample secret keys (sk_test_ and twenty-four letters and digits) and GitHub's push protection blocks any page holding one. buildGuide now cuts every string shaped like a secret key, token or access key to its prefix with "(key left out)": Stripe's secret, restricted and webhook keys, GitHub tokens, AWS access keys, Slack tokens and Google API keys. Five came out of Stripe.md. Since Stripe's harvest was already deleted, the build also mends every guide already in the collection, and fixPages makes its page again.
- **A refused commit no longer blocks every later push.** The commit GitHub refused stayed in the history, so every later push carried it and was refused too. push now folds commits that never reached GitHub into the next commit, made from the files as they are, with git reset --soft, which keeps every file. Nothing already on GitHub is rewritten.

## 1.287.0 -- 24 November 2026, night

- **Stripe and Link have readers.** Their harvests of 20 November were waiting in data\harvests with nothing to build them. One reader serves both, since both support sites are Stripe's own: the title is the page's heading, the text its article region, and the category the article's first topic, else the topic page that lists it, else the topic its title names. Stripe.md holds 1,125 articles in 55 of Stripe's topics; Link.md holds 88 in 11. Left out of Stripe, and counted in the log: 93 addresses that now answer "Page not found", 86 articles for programmers (the API and Webhooks topics, the move off the Sources API, and titles naming an API), the Legal topic and ten notices of new terms, two for Android alone, one in Portuguese, and 133 copies of articles Stripe serves under a second address.
- **Chatter is refused for now,** recorded in the skill's refusal rules: its knowledge base at support.chattersocial.io has never completed a connection, by Python, curl or Edge, in four tries, and its community guidelines, the one page that came, are a policy rather than help. OOrion stays refused, as recorded on 23 November.

## 1.286.0 -- 24 November 2026, evening

- **No id in a prime.** The homer-db skill now says it: a prime never holds an id -- the table's own, a source's or a link's -- since an id differs for every record or in another database, and a prime is what tells whether a record is already there. The one exception is a table whose records are only a pair of links. checkDb warns about a prime that holds one.
- **The standard fields after the main ones are now notes, tags, url, then look, prime and marked** (Jamal's ruling), where url came first. The homer-db skill, checkDb, contactPattern and the CSV-to-database conversion all follow it. A table still begins with its id, added and edited.
- **A database made from a CSV leaves id columns out of its prime,** when any other field is left.

## 1.285.0 -- 24 November 2026, afternoon

- **A line chart runs over a date column when one is given.** DataReport's line chart drew each number column across the records in their grid order; with the spec's x naming a date column, it now draws them across those dates, in time order, as pandas plots a table over its datetime index. The clock time is kept as written, a time zone after it set aside. The takeaway gives each line's average and its highest and lowest values with their dates, and the description names the span.
- **SuiteCommands.inix gains DbDo's Calculate Column and Rename Column,** both keyless in the Edit menu.

## 1.284.0 -- 24 November 2026

- **DataReport.whereThePointsFall** tells a scatter plot as a four by four grid of counts, from BrailleR's WhereXY: each column's range split into four equal parts, one line for each quarter of Y, highest first, counting across the quarters of X, lowest first, then the busiest part. Plain lines, for a text report; DbDo's Relation report ends with it.
- **The chart script describes each chart kind by kind,** from BrailleR's VI descriptions: the kind, each number axis with its label and the values marked on it, then what is drawn -- a bar chart's bars, a histogram's bars and their width, each box of a whisker plot with its middle, box, whiskers and outliers, a pie's slices, a scatter plot's points with a table of where they fall. The page puts it under "What the chart shows", before the numbers, and the script prints it as description= for the log.

## 1.283.0 -- 23 November 2026, late night

- **askTable.py is retired.** It answered a question about a table with the local AI model, for DbDo's Ask the Table, which was dropped before it was built: too narrow to be worth it. The build deletes the file where it finds it.
- **Typing echo is the user's.** The homer-screen-reader skill's key-handling reference now says so: a script never binds a letter, a digit or Shift with a letter to quiet the reader's typing echo, even where the app answers the key, because that would change the echo in every text box of the app too.

## 1.282.0 -- 23 November 2026, night

- **SuiteCommands.inix gains DbDo's Read Headed family and Say Header.** Read Headed Marked is on Alt+Shift+H and Read Headed from Current on Control+H, as Alt+Shift+W and Control+W; Say Header is on Shift+H. Read Headed and Read Headed Marked from Current have no key, since Alt+H is the Help menu and Control+Shift is not a reading key. KeyDecisions.md says why, beside the wide, lean and yield families.

## 1.281.0 -- 23 November 2026, evening

- **askTable.py answers a question about one table with the local AI model, without letting the model write SQL or say a number.** The model, through Ollama with JSON output and temperature 0, only fills in a plan: an action, a column, filters, grouping, order and limit. askTable checks every column and value against the table, builds read-only SQL with parameters, and says the answer first and then how it understood the question ("5,388 stations where country is Germany"). It declines, in a sentence, rather than guess. Column names are said with spaces for underscores, years without a thousands comma, and an exact match that is far narrower than the words found anywhere in the column is pointed out. Follow-ups are sent with the previous question and plan, and every turn is kept in an .inix history file through the inix module. It runs from the command line (--db, --table, --question, --history, --model, --app) or as a module; DbDo's scripts\testAsk uses it to measure reliability before any voice command is built.

## 1.280.0 -- 23 November 2026, afternoon

- **Harvests are deleted once their guides are built.** data\harvests held about 18,700 of AppHelpGuides' 20,100 files. After a guides build, buildGuide deletes a harvest when every guide read from it is built and passes its gates, and deletes every older copy set aside as <Folder>-before-<day>; each deletion is logged with its size, and the build says how much room it freed. A harvest still being gathered, or feeding a guide that failed or was never built (Chatter, OOrion, Glassdoor, Home Depot), is kept. A guide whose reader changes after its harvest is gone is named by the build, with how to gather it again.
- **harvestQueue version 6 keeps the record outside the harvest.** request.txt inside each harvest was the only record that a guide was gathered for its day, so a deleted harvest would have been gathered all over again. Every finished gathering is now also written to data\harvested.inix, the first run copies every request.txt there, and a run reads the record when the folder is gone.
- **makeHarvester is version 5 again in this copy,** rebuilt from the three harvesters version 5 wrote on 22 November, which it regenerates byte for byte: curl.exe for a host that refuses Python's TLS, and each way of running Edge tried when it prints nothing.
- **Chatter's fourth try goes through Edge.** Its knowledge base refused Python's and curl's TLS on every address; Edge brings Chromium's. A five-second wait and a ceiling of 150 pages suit a Help Scout base.

## 1.279.0 -- 23 November 2026, afternoon

- **The help guides gain PiccyBot.** buildGuide reads piccybot.com's one page, drawn by Edge: the publisher's level-two headings are the categories and each level-three heading an article, and a section whose items hold a sentence or two each (How PiccyBot Works, its features) is one article with the items as headings inside it, which is how the publisher presents them and what the build's gate for a median article asks. Left out as not help: the welcome, testimonials, the video showcase, honors, donations, the technology partner and the call to download. The page's questions are left out too, because it draws each answer only when its question is opened, and the harvest holds the questions alone; the preamble says so. Nine articles, about 1,200 words, every gate passed.
- **OOrion is refused, with the evidence,** in the skill's refusal rules: its English application page does not exist, and its English front page is 244 words.

## 1.278.0 -- 23 November 2026, afternoon

- **Lbc has choice buttons that say what they hold.** addChoiceButton puts a choice on a line of its own, as wide as the dialog allows, captioned with the choice and, in parentheses, what it holds, such as "Look columns (name, country)"; a long detail wraps inside the button. It closes the dialog and reports the plain choice, so a caller tests "Look columns" as before, and Shift+F1 finds the hint by that name. Alt and the letter still choose in one keystroke, which is why it is a stack of buttons rather than a list box with an activate button. DbDo's Show Columns and Order Records use it.

## 1.277.0 -- 23 November 2026

- **The suite manifest has DbDo's new keys and names:** Show Columns on Alt+S (once Select Columns), Say Shown Columns on Shift+S (once Say Select Columns), Merge Data on Alt+Shift+M (once Alt+M), and the new Design Database on Alt+Shift+D. Their entries now carry the identifiers the program's own names give them.
- **The hotkey template explains Say keys by the word after Say.** A Say command's letter was explained as "S for Say", which says nothing, since every Say key is Shift and a letter; now Say Shown Columns reads "S for Shown". Say Status reads that Z is the bottom of the alphabet, as the status bar is the bottom of the window, not that Z is a toggle.
- **The hotkey template warns of a hotkey on a menu's letter.** Alt and a letter bound to a command runs first, so the menu with that letter underlined cannot open from the keyboard that way. DbDo's Merge Data held Alt+M over the Misc menu. The warning goes to the console and the log, and does not stop a build.
- **The key groups know Show Columns and Design Database.**

## 1.276.0 -- 22 November 2026

- **Three harvesters for apps blind people use in travel, orientation and community,** each probed first. Chatter, the social app of live rooms where the AI for the Blind group meets, has a Help Scout Knowledge Base at support.chattersocial.io; its harvester takes the articles, categories, release notes and the community guidelines. OOrion, which finds objects and text through the camera, has no help centre, only an application page of about 800 words in French; its harvester takes that page and the English edition, drawn by Edge, so the build can judge whether it is too thin for a guide. PiccyBot, whose PiccyBot Live describes live through Meta's glasses, has a site drawn wholly by script, so Edge draws it and this first run is the probe. buildGuide's readers for all three wait for their first harvests.

## 1.275.0 -- 22 November 2026

- **The tutorials' screen reader voice is Phonon 31m's Russell,** reader 16 of auditionVoices, which Jamal chose by ear. buildTutorials speaks each reader line with ptts, Phonon's runtime, under Apache 2.0 terms, and speeds it by 1.3 as the audition did, so the walks sound as the audition sounded. The narrator, Kokoro's af_sarah, is unchanged. The kit's build fetches ptts once into exec, as auditionVoices already had; when it cannot be had, piper's john reads as before, and the log says so. The reader's engine and voice are part of each walk's fingerprint, so every app's walks are spoken again once, which takes a few hours of build time. `ReaderEngine=piper` in a walk's `[global]` goes back to john; `PhononReader` and `PhononTempo` change the voice and pace.
- **The tutorials say today's keys.** Every app's walks were checked against its key file. DbDo's said Shift+R for what a record leads to, a key that has said the Replace values since 9 November; they now use Shift+W, Say Whole Record, which ends with the related records. DbDo's conclusion named Shift+F1 for the history, which is Control+Shift+F1. HomerView's accessibility walk pressed Alt+Shift+E for IBM Equal Access, a key that is now Edit Settings; Check Accessibility, Alt+Shift+A, now asks which engine, and the walk chooses each in turn. The kit's own player walk named the old Record and Stop recording buttons, now one Capture stream button, and Record Playback.

## 1.274.0 -- 22 November 2026

- **A new key guideline: the more destructive of two similar commands takes the extra modifier.** It is weighed with the other rules, not above them, and it gives way to Windows' own conventions, such as Shift+Delete for a permanent delete. The homer-ui skill states it. A review of every key in DbDo, EdSharp, FileDir and HomerView that differs from another only by a modifier found one pair the wrong way round: FileDir's Zip is now Control+Z, and Zip then Delete is Control+Shift+Z, beside its other key, Control+Shift+Delete. The manifest records the change, and KeyDecisions.md the whole review.
- **An installer no longer checks for screen reader support its app does not ship.** BatCon's installer said "Checking the JAWS scripts" and "Checking the NVDA add-on" though it ships neither. With the kit's installScreenReaderSupport.cmd, a reader whose package (scripts\<App>_JAWS.zip or scripts\<App>.nvda-addon) is not installed is now left out of the checking, silently, with one line in the setup log. An app with its own reader script, as EdSharp and HomerView have, is asked as before.
- **bookFido's installer calls an update an update,** through homerPriorVersion, as the other launch apps' installers have since 18 November.

## 1.273.0 -- 22 November 2026

This also holds 1.272.0, which was tagged but never released when the network dropped during its release.

- **Elevate Version checks the download before it runs it.** GitHub lists each release file's size and, for newer releases, its SHA-256 digest. The setup program F11 fetches must match both, or it is deleted and not started, and the log says why. Before, any file that arrived was started. This is an idea from ScanMaster.
- **check tests the finish page's order.** Each installer's comments said its boxes are in alphabetical order, but nothing checked it: FileDir listed Whisper between ffmpeg and ImageMagick, BatCon listed ffmpeg after PDF tools, and DbDo listed the NVDA add-on before mpv. check now fails an installer whose Install, Update or Reinstall boxes are out of lowercase alphabetical order; an AI model, whose name varies, is left out. All three are fixed.
- **check fails PDF tools registered under winget's Python.** FileDir still did what HomerDev stopped doing on 3 November, so its PDF tools box offered an Update that installPdfTools could never make. FileDir now uses pip:pymupdf4llm, and FileDir and BatCon ask GitHub for Whisper's newest version.
- **Every Homer installer calls homerProbeAll.** BatCon, bookFido, extCheck, HomerScribe, urlCheck and urlFido did not yet, and check, since 1.270.0, would have stopped their next push.
- **A JAWS script that falls back to JAWS's own action keeps its key.** check's reader-keys step failed EdSharp's latex-access scripts on Alt+Control+PageUp and PageDown, though outside a math matrix they run JAWS's own voice-rate scripts. A key map line naming one of the app's scripts that ends in PerformScript is now logged as kept; a line that hands the key on with TypeCurrentScriptKey still fails.

## 1.271.0 -- 22 November 2026

- **Paths as people have them: Util.localPath.** A typed or pasted path loses its quotes, a file: url becomes the local path with its escapes decoded, %variables% are expanded and forward slashes count as backslashes. LbcAsk.directoryDialog uses it, so every Homer folder box does; a file's path there returns its folder, and LbcAsk.sTypedFile names the file so the program can land on it.
- **Checked in alphabetical order.** homerProbeAll asks every item -- components, the JAWS scripts, the NVDA add-on and the AI models -- in lowercase alphabetical order, a leading "the" set aside, so how far the names have got through the alphabet says how far the checking has got. DbDo's installer had said JAWS, NVDA, then mpv. When an app has already asked everything, it says nothing. check fails an installer whose own Checking lines are out of order.

## 1.270.0 -- 22 November 2026

- **Every verb before the checkboxes.** The installer template's new homerProbeAll asks the screen readers, every component and the AI models at the end of the file copy, with the progress bar's status line and the voice saying what is being checked, so the finish page appears with each Install, Update or Reinstall already decided. The second look after Finish, for the Results box, now says Confirming, not Checking. DbDo, FileDir, EdSharp, HomerView, HomerDev and the app template call it, and check fails an installer that does not.
- **No version in a title.** HomerDev's dialog was titled with its version, which the screen reader repeated every time the dialog took the focus; the title is now just HomerDev. A new Homer guideline in the homer-ui skill says so, and check's "version in title" step fails a window or dialog title that names the version. The version stays in the documents and Elevate Version (F11).
- **Marked or Current, one pattern.** The homer-ui skill now states the rule: a command that can act on several items or one asks Marked or Current whenever items are marked.
- **List keys kept unless a Homer goal needs them.** The homer-ui skill records the Space bar's meanings and why each is kept.
- **DbDo's Toggle Mark is in the handled list** of the suite catalog, since its Space lives in the grid's own key code.
- **Path to Clipboard is EdSharp's alone** in the suite catalog: FileDir's repeated its Copy, Control+C, which already puts the paths on the clipboard as text, and was retired.

## 1.269.0 -- 21 November 2026

- **Charts without Microsoft Office: DataReport.** exec\CSharp\DataReport.cs draws a chart of a table with Python -- pandas, matplotlib, seaborn and openpyxl, all free and MIT-compatible -- into four files: a PNG, an SVG, a web page with the takeaway sentence and the numbers as a table, and an .xlsx with a native Excel chart. Its colors are a validated palette that readers with a color vision difference can tell apart. scripts\installDataTools.cmd installs Python and the packages, and the script installs a missing one itself. The kit's build tests every kind of chart with scripts\testChart, and compiles DataReport with the conversion classes. DbDo's Generate Graphics is the first user.
- **One play and one record key.** The catalog gains Play Media (Control+P, in the Homer Player) and Record Playback (Control+Shift+P) for DbDo and FileDir. MediaPlayer.run takes bRecordAtStart, and the Capture stream button's help names it Record Playback.
- **The Space bar scheme, and a space bar key group.** help\KeyGroups.md has 52 groups, and help\KeyDecisions.md the fourth round: play, record, Space, statistics and graphics.
- **Alt says, Control changes.** Jamal's preference for choosing a modifier is now part of how a Homer key is chosen: a command that only speaks prefers Alt, one that changes data prefers Control, one that offers a pick list may take either, and a plain Alt and a letter should not open a box for typing. help\KeyDecisions.md records the rule, a review of all four suite apps against it, what moved and what was kept, with reasons.
- **No Window menu.** The kit's frame puts Current Windows, Next and Previous Window, Say Windows Open and the Close commands on the File menu, before the app's Exit, as DbDo, EdSharp and FileDir now do. Alt+W is free for an app's own command: DbDo reads the grid wide with it.
- **One Mail command.** The suite catalog's Mail Body and Mail Attachment become Mail, Control+M, in EdSharp and FileDir, which freed Control+Shift+M for FileDir's Move to Folder.
- **DbDo and FileDir share their L and Y keys** in the catalog: Read Lean (Alt+L), Read Lean Marked (Alt+Shift+L), Read Lean from Current (Control+L), Say Yield Marked (Alt+Shift+Y) and Say Yield from Current (Control+Y), with the marked-from-current forms keyless in both, since Control+Shift+Y stays Yield with Regex across the suite. Each app's words are in [words DbDo] and [words FileDir].
- **The Hotkeys template's rules** name the Alt and Control preference. HomerSuite.md says it in a line.
- **help\KeyGroups.md** names every key pattern group of the suite, with the number of keys each app has in it, and audits what each group should share. The fixes it led to are in the apps and in the catalog: the marking, search and Again keys of DbDo and FileDir are one set; Edit Script and New Copy are one name each; Close All but Current Window, with "but" in lower case, is shared by all three MDI apps, as the kit's frame now names it.
- DbDo, EdSharp and FileDir need this kit.

## 1.268.0 -- 20 November 2026

- **A page that moves to MyPages leaves its collection.** When MyPages holds pages\\<Name>\\<Name>.md, a podcast collection's own <Name>.md and <Name>.htm now go to notes\\retired during the build, each move logged, and push takes the .htm off GitHub. Two copies would drift apart, and the collection would keep publishing the older one. Described Tours is the first: it moved from PodcastDirectories to its own page at jamalmazrui.github.io/DescribedTours.

## 1.267.0 -- 20 November 2026

- **A link to a brand-new page stays a link.** fixPages turned a link into plain text when its page was not yet in the folder, even when the same run was about to make that page from its .md. A new directory listed in a ReadMe lost its link on the first build. The pages a run makes from .md files now count as present, so the link stays.
- **PodcastDirectories has Described Tours,** a guide to 96 free audio-described tours of museums, parks and landmarks, built by Claude and ChatGPT from the Audio Description Project's lists and ACB's convention tour podcast.

## 1.266.0 -- 20 November 2026

- **check fingerprints only what git would push.** A pass was fingerprinted over every file in the project, and push and release read each one in full (HomerVerify=1). AppHelpGuides holds gigabytes of harvested pages that are never pushed, and push's check sat 25 minutes on them, silent, until it was stopped. The pass now covers the files git tracks or would add, from git's own list, and the log gives the count; with no repository, the whole tree as before.
- **HubSpot has its guides, four of them.** Its knowledge base gave 1,909 articles and about 1.9 million words, split by HubSpot's own top categories: HubSpotAccount.md (478 articles), HubSpotCrm.md (552), HubSpotData.md (205) and HubSpotMarketing.md (553), every gate passed. Its /page/<n> listing pages, 1,906 copies of one list and half the harvest, are now fenced out.
- **Stripe and Link are drawn by Edge.** The plain runs saved 1,367 Stripe pages holding only their titles, since the article arrives by script. Both now use Edge, fifteen seconds a page, and are asked for again; their readers follow.

## 1.265.0 -- 20 November 2026

- **Shop and Shop Pay have their guides.** Shopify's help centre at help.shop.app gave 61 pages, which buildGuide splits by section: Shop.md (37 articles in 6 categories) and ShopPay.md (24 articles in 4), each section opening with Shopify's own overview of it.
- **Mercury built cleanly on its first run:** 384 articles in 39 categories, read from its Zendesk listing, Business and Personal kept apart.
- **Stripe and Link find their articles.** Both support sites write their question and topic links into the page's data rather than as links, so the first runs saved only the front page. Their harvesters now find every /questions/ and /topics/ address in a page's text, and Link starts from its four topics too. Both are asked for again; their readers follow their harvests.
- **HubSpot was on course when stopped:** 1,800 pages saved and 192 queued, the queue shrinking. The next build resumes it over its saved pages.

## 1.264.1 -- 20 November 2026

- **A held setup program is waited for.** The 19 November build compiled HomerDev_setup.exe cleanly, then stopped with "Access is denied" when swapping it in, because another program held the old one for a moment. The swap is now tried six times, five seconds apart, and if the file is still held the new program waits beside it and the message says so.
- **A guide whose reader changed is rebuilt by the ordinary build.** The six Claude guides were left as they were on 19 November, because their harvest was older than they were, so the duplicate-article and owners'-page fixes never reached them. buildGuide's dReaderChanged now lists when a reader last changed, and a listed guide older than that is rebuilt once, without a command-line name.
- **Twitch and Wyzant built cleanly from their new harvests:** Twitch 218 articles in 14 categories once Edge's crashes stopped costing pages (301 pages, against 157 before), and Wyzant 154 articles in 21 categories from its WordPress site.

## 1.264.0 -- 19 November 2026

- **Five more help centres can be gathered: HubSpot, Link, Mercury, Shop (with Shop Pay) and Stripe.** Each was probed before its block was written.
  - **Mercury** is Zendesk, so its listing is gathered and read by the existing Zendesk reader. Business and Personal head their own categories, since both have a Getting Started and a Send Money section.
  - **Stripe and Link** are Stripe's own support sites, articles at /questions and topics at /topics. Stripe's developer documentation is outside the fence.
  - **Shop and Shop Pay** share Shopify's centre at help.shop.app; one harvest will serve both guides, split by section.
  - **HubSpot**'s knowledge base is gathered in English only, its sixteen other languages fenced out. It runs to thousands of articles, so it is the last in the queue.
  - The readers for Stripe, Link, Shop and HubSpot are written once their first harvests are seen, as Twitch's was.
- **Shopify** already has a guide in the collection, so it was not gathered again.

## 1.263.0 -- 19 November 2026

- **Twitch has its guide.** The first gathering saved 157 pages, and the new Twitch reader turns them into 141 articles in 12 categories, read from each article's own component and the Breadcrumbs trail above it, with the "On this page" list left out because the headings follow.
- **A page Edge finished is kept even when Edge crashes on the way out.** Headless Edge exited 39 times in 196 with an access violation after printing the whole Twitch page, and those pages, and the links on them, were thrown away. A page that closes its html element is now kept, and the crash is logged. Twitch is asked for again, so the missing articles come in.
- **Wyzant is read as the WordPress site it now is.** Its help centre moved off Zendesk, so the old fence kept every page out and the guide failed its gates, which stopped the build. The new block starts from Wyzant's six audience sections and fences out the Spanish topic and the legal pages; the new reader takes each article's category from its section's and topic's own headings. Wyzant is asked for again.
- **Each Claude article is read once.** Anthropic keeps an article's number when it renames its address, and the old addresses answer with the same page, so 634 files held 433 articles. The number now decides.
- **The app-help-guide skill's SKILL.md has no byte order mark again.** The 1.262.0 edit wrote one, and the kit's own check refused the build, rightly: a skill file starts with its front matter.
- **Less administrator material in the Claude guides.** The Team and Enterprise subcollections written for an organization's owners (Admin management, Analytics and usage, Billing, Security and compliance) are left out, and so are titles about allowlists, enterprise configuration and settings for an organization. Data retention practices for Covered Models, which is about your data, is no longer mistaken for an administrator page.

## 1.262.0 -- 19 November 2026

- **Claude's help comes in six guides, one a surface.** The single Claude guide of September mixed the Windows app, the phone apps, Claude Code and administrator pages under 30 headings. makeHarvester has a new Claude block that gathers Anthropic's help centre at support.claude.com, fencing out the programming interface, Amazon Bedrock, identity management, and privacy and legal collections. buildGuide reads that one harvest into ClaudeWeb, ClaudeDesktop (Windows), ClaudeIos (iPhone and iPad), ClaudeCowork, ClaudeCode and ClaudeDuet, each article in one guide only, with Mac-only, Android-only and administrator pages left out and the reason given in every preamble.
- **A guide replaced by others retires itself.** Once all six Claude guides are built and pass their gates, the build moves Claude.md and Claude.htm to notes\retired and says so. Until then the old guide stays, so a failed harvest never leaves the collection without Claude help.
- **Twitch can be gathered.** Twitch's help centre is a Salesforce site that sends an empty shell to a plain request, so the new Twitch block fetches it with Microsoft Edge at thirty seconds a page, as Glassdoor's does. Its guide reader is written once the first harvest is uploaded, since no Salesforce page has been read here yet.

## 1.261.0 -- 18 November 2026

- **An update is called an update.** urlCheck 1.12.55 to 1.12.56 and urlFido 1.2.40 to 1.2.41 were each reported as "Installed" in the Results box, on the welcome page and on the ready page, because six installers looked for the version already installed under the AppId as written, {{GUID} with a doubled brace, while Inno names the registry key with one. The new homerPriorVersion undoes the doubled brace, looks in the 64-bit and 32-bit views and the user's own hive, and logs what it found. BatCon, bookFido, DbDo, extCheck, urlCheck and urlFido now use it. Only wording was wrong: no installer step depended on it.
- **Where Am I is Control+Slash in Python dialogs too.** The C# dialogs moved Where Am I from Alt+Shift+Slash to Control+Slash in 1.171.0, but the kit's Python copy, exec\Python\lbc.py, kept the old key, and HomerView's build copies it into its add-on. HomerView's dialogs, and any Python app's, now answer Control+Slash like the rest of Homer.

## 1.260.0 -- 18 November 2026

- **A saved setup log now shows which boxes were marked.** An audit of a day's setup logs could tell what each installer offered and which scripts ran, but not what the person chose in between. Every box on the finish page is now logged as "Box marked:" or "Box not marked:" with its wording.
- **A saved setup log now shows whether each marked action succeeded.** Since 1.232.0 the kit has logged an "Outcome" line for each marked component, comparing the version wanted, the version before and the version after. No saved log ever held one, because every installer copied its log into the app's logs folder just before building the Results box, which is when those lines are written. The Results box now logs its own text and saves the log again, over the copy made a moment earlier, so the saved log ends with the outcomes. No app's installer needs to change; each gets this the next time it is built.
- **A box that is not offered says why.** BatCon's log read "state jaws: 0 place(s), 0 with ours, 0 current; none" while JAWS was running, which looked as if JAWS was not found. BatCon ships no JAWS scripts, so nothing was looked for, and the line now says so. A program that ships scripts on a computer without the reader says that instead.
- **PDFs are finished with the Python that holds the PDF tools.** BatCon's acceptance PDF was made, but its title and language were not set: the kit looked for Python 3.13 before 3.14 and found a 3.13 with neither pymupdf nor pypdf, while installPdfTools.cmd had put them into the python on the PATH, 3.14. The kit now uses the PATH's python first, as installPdfTools does, then the known folders newest first.
- **A PDF that could not be finished is a warning.** The miss was logged as INFO beside "1 file converted, 0 failed", so nothing drew the eye to it. It is logged as WARN now. The conversion still counts, because the PDF itself was made.

## 1.259.0 -- 18 November 2026

- **The kit compiles again.** An edit of 1.257.0 dropped the opening quotation mark of one string in Say.cs's ReadAloud, so 1.258.0 built no C# at all: not Homer.dll, HomerDev.exe, the samples or the template app, and every C# app's build stopped at the same line. I had no compiler to try it on; every changed line of C# is now checked for an unbalanced quotation mark before it is delivered.
- **A failed compile leaves no stale Homer.dll.** The compiler left 1.257.0's Homer.dll in exec, and urlCheck, a Python app, bundled it and released, carrying a Homer.dll without LaunchDialog.confirmOutput. The kit's build now removes Homer.dll when it does not compile, so a Python app's build stops at "Homer.dll is missing" until the kit builds cleanly.
- **The reader's own keys stay the reader's, checked in every app's own files.** The suite's key gate reads only SuiteCommands.inix, so two hand-written lines in apps' JAWS key maps went unseen: DbDo's handed Alt+Control+PageUp and PageDown to DbDo, so JAWS's temporary voice rate did nothing there, and FileDir's handed on Control+Shift+F11, JAWS's system tray list, for a command that moved to Shift+F11. The new "reader keys" check reads an app's key file and its JAWS key map, and fails a key that Windows or a reader owns everywhere, unless it is approved, and any hand-written line that hands such a key on. KeyOwnership.inix now records both meanings of Alt+Control+PageUp and PageDown: JAWS's voice rate, and NVDA's first and last row of a column, which DbDo keeps for NVDA.
- **JAWS's scripts on the apps' own keys are handed on everywhere.** JAWS's default key maps of 2024 to 2027, which HomerView's installer keeps for review, show eight keys the apps bind that JAWS answers with a script of its own first: Alt+Enter, Control+A, Control+E, Control+F4, Control+P, Control+Space, F3 and Shift+F3. FileDir and EdSharp handed them on by hand and DbDo did not; KeyOwnership.inix now marks them passThrough, so tidy writes them into every app's key map that binds them. The four versions' maps differ only in one Magic key, so the list holds for all four.

## 1.258.0 -- 18 November 2026

- **Shift+F1 and Control+Slash work in every message.** The author's ruling: "Shift+F1 and Control+Slash should work in every dialog." A Windows message box answers neither, and the six launch apps showed forty-four of them, the kit itself fifteen more: F11's version question, Open in another app, the media player's notices, the conversion alert, and the HomerDev dialog's errors. All are now Lbc dialogs through LbcMessage, which runs on a thread of its own when it is called from one that cannot show a window, as bookFido's messages are, after an await.
- **Three shared ways to ask.** LbcMessage.showOnTop puts a message in front of every window, for a launch app waiting behind Edge while the person signs in; bookFido, urlCheck, urlFido and HomerScribe each built a hidden, topmost owner of their own. LaunchDialog.confirmOutput offers to make a missing output directory, which BatCon, extCheck, urlCheck and urlFido each did their own way, calling it a folder in one and a directory in another. lbcnet.message gives Python apps LbcMessage.
- **A dialog's letter comes first in a text box too.** In a launch app's Source paths box, Alt+C appended the line to the clipboard, and said so, before Choose output directory took the key. An Alt+letter that a control of the window shows as its access key now goes to that control alone; Alt+C, Alt+X and Alt+Y keep their text-box meaning where no control claims the letter.
- **Marked, not checked.** The Results line for kept results said "Check Force replacements"; it says Mark, as Homer says of every checkbox, and so do the kit's guides.
- **Three new checks.** "Lbc messages" fails an app whose own code calls MessageBox.Show. "help keys" fails an app whose Hotkeys page does not name Elevate Version, What This Does and Where Am I with their keys. "launch words" now also fails a launch app whose help words -f, -u, -v, -d or -h its own way: the 12 November alignment of extCheck, HomerScribe, urlCheck and urlFido never reached their repositories, and nothing failed.

## 1.257.0 -- 18 November 2026

- **ReadAloud takes its parts as it needs them.** DbDo's Say Column as List, on a table of 38,000 records, gathered every value before speaking, and Windows called DbDo Not Responding. Homer.ReadAloud.start now draws from the sequence it is given only while less than about fifteen seconds of speech are waiting, so an app can pass a lazy sequence and the first part is heard at once. A part that cannot be read ends the reading and is logged.
- **Wyzant's fourth try is gathered, not skipped.** harvestQueue, now version 5, compared the whole asked= text when a guide was queued twice, so "2026-11-17 fourth try" lost to "2026-11-17 third try", since f comes before t. Now only the day is compared, and on the same day the later queue file wins.

## 1.256.0 -- 17 November 2026

- **An expected line may name either of two things.** The first live tests of EdSharp and FileDir failed one step each though the apps spoke rightly: Say Position in a blank EdSharp document says "Top! | Blank", not a column, and in an empty FileDir folder "No items.", not a percent. A macro's Expect speech line may now list alternatives split by a bar, as in `Expect speech column | blank`, and the better match counts. help\Macro.md and runMacro's help say so.

## 1.255.0 -- 17 November 2026

- **Marked or Current asks whenever marked ones are in view.** The first version asked only when the current item was unmarked, so Jamal's Control+Z in FileDir, with folders marked and the cursor on one of them, went straight to the batch, as did every command after Mark All. LbcAsk.markedOrCurrent takes whether the current one is marked and says which: "The current item is one of the marked" or "is not marked". FileDir and DbDo skip the question only when the one marked item is the current one.
- **The marked-not-ticked check reads only what git tracks.** Its first version read every file in the folder and stopped the pushes of DbDo, EdSharp and FileDir over files git does not hold: DbDo's notes in help\self.md, and stray older copies of summarizeSetup.ps1 and Developer.md at the top of EdSharp and FileDir. Words a person reads in the program, its installer or its pages are all tracked.

## 1.254.0 -- 17 November 2026

- **tidy no longer seems to hang in AppHelpGuides.** Its folder survey read and hashed every file in data\harvests, every page of more than three hundred harvests, looking for strays and duplicates, and said nothing for many minutes after "surveying the folder". A folder named whole in RepoFiles.txt, LocalFiles.txt or the installer (data/harvests/, results/) belongs, all of it, so the survey now passes over it and logs that it did. Any long survey also says how far it has got every ten seconds, and tidy's console lines are written at once rather than held back.
- **harvestQueue's log names its version, 4,** which it had left at 3.

## 1.253.0 -- 17 November 2026

- **Wyzant's harvester recognizes its help centre.** The third run was turned away at the front page: my guessed Zendesk theme names were not on it, though it held 2,885 words, so it was kept out and nothing was followed. Any page that links to an article, a section or a category now counts, and the page reader falls back to the main region and a navigation trail when the theme's own names are missing.

## 1.252.0 -- 17 November 2026

- **Marked, not ticked, everywhere.** About two hundred lines in the installers, their finish pages, the guides, the tutorials, the skills and the messages still said a checkbox was ticked, six days after the rule; every one says marked now. check.py's new "marked, not ticked" check fails a project whose installer, ReadMe, help pages (History aside), configs or scripts say tick, untick or ticked as a word, so the word cannot return.
- **runMacro with no macro named no longer looks like a failure.** In EdSharp, HomerView and HomerDev it found no live tests, said so only on the console, wrote no log and ended with code 2. Now every run logs from its first line, an app with no tests is told so plainly and ends with code 0, and EdSharp has a live test of its own. DbDo and FileDir played theirs cleanly, four of four.
- **A status list of one is still a list.** Wyzant's second harvester stopped at its first page: "(200)" is a number, not a list. makeHarvester now writes every status list with a trailing comma, and all its harvesters compile and pass their fences.
- **An error with nothing saved is not finished.** harvestQueue marked that empty, failed Wyzant run finished, so the next build would have skipped it. Only a run that saved pages or ended cleanly is finished now.
- **auditMacros stays in DbDo, and says why:** it audits DbDo's wiring of the kit's macro recorder, and DbDo is the only app that records macros. The recorder itself is tested in the kit by testMacro. When a second app records macros, the audit moves into the kit.

## 1.251.0 -- 17 November 2026

- **Homer.ReadAloud reads a long list aloud and stops at a key.** Each part is its own utterance, so the screen reader pauses between them. It keeps about fifteen seconds of speech queued ahead rather than handing everything over at once, so nothing more reaches the reader once a key is pressed, and Control also silences JAWS or NVDA at once. A key is noticed from Windows' last-input time, once the keys that started the reading are up; moving the mouse does not stop it. DbDo's Read List commands use it first.
- **Say.sayQueued and Say.stopSpeech** are the two pieces under it: one part to the reader's queue, past the repeat guard and without a log line or braille flash each, and silence now, through JAWS's StopSpeech or NVDA's cancelSpeech.

## 1.250.0 -- 17 November 2026

- **Six app help guides built from their harvests:** Clubhouse (98 articles), Fiverr (303), GoFundMe (164), Kickstarter (308), Ko-fi (118) and Patreon (422), every gate clean, each page with one level-one heading.
- **Headed by section where the categories are audiences.** Patreon and Fiverr each file hundreds of articles under three audiences, so each heading is the audience and the subject, "Creators: Going Live"; Ko-fi files everything under "All Help Articles", so its sections are its headings.
- **A blank line after every list.** A paragraph after a list became part of the list's last item, as in Kickstarter's guide; every guide built from now on gets the gap.
- **Kickstarter's articles start with their text,** not their own title again and a date: the Intercom reader takes the article_body region first.
- **Wyzant gathered again from its pages.** Its Zendesk listings answer 404, so the first run gathered nothing; the second walks its categories and sections, and a new reader reads Zendesk's drawn pages.
- **A second try on the same day:** asked= may carry words after the day ("2026-11-17 second try"), so a corrected harvester gathers again rather than being skipped as done.
- **Home Depot refused:** its site gave Edge the customer service hub, only links, then an error page for every help page. refusal-rules.md records it.

## 1.249.0 -- 17 November 2026

- **A walk with other sound playing no longer looks hung.** A talk playing beside DbDo's and FileDir's live tests made each step wait ten seconds for quiet and listen fifteen, nearly a minute a step. Once two steps find other sound, recordWalk stops waiting for quiet and listens only for the step's own wait, and says so.
- **recordWalk says when the app closes.** DbDo's live test of 14:37 closed during Say Position and again after the Alternate Menu; the walk restarted it each time without saying so. Now the console names the step, the report says so at the top, and the log keeps the end of the app's own session log.
- **testSay says when the app is already open,** since the copy that is open is the one tested: FileDir's run of 13:30 tested a FileDir opened before its build, so Alt+Shift+Y ran the old command.
- **testSay leaves out HomerView, and says why:** its Say commands work in its browser window, which belongs to Edge, so both runs waited thirty seconds for a window that never comes. From HomerDev, the suite run tests DbDo, EdSharp and FileDir.

## 1.248.0 -- 17 November 2026

- **A help guide delivery no longer replaces the collection's queue.** harvestQueue reads data\addGuides.inix and then every data\addGuides-<anything>.inix, in name order, so a delivery adds its own file and the record of every guide gathered stays whole. Where two files name the same guide, the later asked= day wins.
- **Clubhouse joins the app help guides:** a Zendesk centre at support.clubhouse.com, 116 articles, gathered by the listing route. Its legal pages, policies, law enforcement pages, copyright notices and country notices are left out when the guide is built, and its community guidelines are kept.
- **Home Depot joins them:** its customer service pages -- the FAQ, delivery, returns and refunds, tracking and cancelling an order, the credit card, recalls, protection plans, subscriptions, gift cards, rentals and the military discount -- drawn by Edge, since the site refuses plain requests. The fence names those pages only, so the catalogue and the DIY project library stay out.
- **Six learning, service and funding sites join them:** Patreon, GoFundMe, Fiverr, Ko-fi and Wyzant, all Zendesk centres read by their listings, and Kickstarter, an Intercom centre crawled from its collections. One shared placer serves the five Zendesk guides: the publisher's own categories, with legal and developer pages left out and community guidelines kept.
- **Coursera waits:** its help centre is drawn in the browser and lists each article in 18 languages, a few thousand addresses, so gathering it with Edge would take many hours. Its site map is the way in when it is wanted.
- **Five more asked for, and settled without a harvest:** Stack Exchange is already covered by the StackOverflow guide, since every Stack Exchange site serves the same help centre. MakeUseOf, How-To Geek, Tom's Guide and Parade publish no help, only About, Contact, newsletter and subscription pages, and a how-to site's articles are its work, not help for using it. refusal-rules.md records why.

## 1.247.0 -- 17 November 2026

- **Marked or Current, one dialog for the suite.** LbcAsk.markedOrCurrent asks whether a command should act on the marked items, with their count on the default button, or the current one, titled with the command's name so the title confirms the key just pressed. FileDir and DbDo use it. A button can now carry its own Shift+F1 hint.
- **KeyMap.sRunningName** holds the name of the command running, so a dialog can be titled with it.
- **Say Time is retired from the suite,** and from Mdi: JAWS and NVDA say the time with Insert+F12 in every program.
- **testSay runs with no argument from HomerDev** and tests every Homer app beside the kit, one after another, saying first about how long it will take. It used to stop, saying no Say command matched.
- **runMacro with no macro named** plays the tests in the app's scripts\tests, or every app's from HomerDev.
- **testSay, runMacro and recordWalk ship in EdSharp and HomerView too.**
- **KeyDecisions.md records the day's choices:** what was retired, made keyless, combined and moved, and what was kept and why.

## 1.246.0 -- 17 November 2026

- **JAWS key maps are audited by tidy.** jawsKeys.audit reads every line of an app's JAWS key maps and reports these problems: a script that is not defined, a script name spelled differently from where it is defined, a line written backward, and a key the app binds that JAWS gives to a table or mouse script. Those scripts work only in a table or move the mouse, so the app never gets the key. It reads JAWS's own default.jkm on the computer to know JAWS's scripts. Its first run found FileDir's mpv.jkm written backward and two keys spelled TypecurrentScriptKey.
- **JAWS's laptop table keys are handed on** wherever an app binds them: Alt+Shift with Comma, M, N, Period or Y. DbDo's testSay heard JAWS answer "not in a table" for them. KeyOwnership.inix allowlists them, and tidy writes them into each app's key map.
- **check warns about command descriptions not worded as the suite's.** checkDescriptions flags a description that begins with "Says" rather than "Say", says "current" without "the", uses a slash for "or", has an exclamation mark, or is too long to hear in one breath.
- **recordWalk presses keys as keys.** Sent as a character, Apostrophe reached FileDir as Semicolon through JAWS, and testSay marked an item instead of saying its name.
- **The suite's promise is written down.** Homer Suite is a comprehensive, consistent and coherent keyboard interface, whether you are creating documents with EdSharp, navigating folders with FileDir, managing data with DbDo or viewing content with HomerView. HomerSuite.md, KeyDecisions.md and the homer-ui skill now say so.

## 1.245.0 -- 17 November 2026

- **A key map never names a script that does not exist.** An app's JAWS key map hands its suite keys on to the script TypeCurrentScriptKey, which FileDir and EdSharp define and DbDo did not. So JAWS spelled out "unknown script" for Alt+Delete, and DbDo never heard the key. DbDo's first live test caught it. jawsKeys, run by tidy, now adds a marked script that hands the key on quietly, whenever the app's .jss lacks one.
- **runMacro reads the running programs from Windows directly.** With five cycles running at once, tasklist took longer than the 30 seconds allowed, so FileDir's tidy found no screen reader while JAWS was running.
- **runMacro names JAWS's folders on the line that reads them,** so the check no longer takes the JAWS settings in the Roaming tree for the app's own files. That check had stopped DbDo's and FileDir's pushes.
- **runMacro's one constant is named as Camel Type names constants now,** without the old c_ prefix, so tidy no longer renames it in each app's copy.
- **recordWalk says when other sound is playing.** A talk playing elsewhere was written down as what JAWS said. The console now says so once, and the report marks each step it affected. The app's own log is the surer witness there.

## 1.244.0 -- 17 November 2026

- **Macro scripts:** plain lines in an .inix file with FileTask = macroScript, written in the words of an app's menus and the screen reader's commands, such as "Say Filter and Order", "Say Line" and "Expect speech filter". scripts\runMacro plays one in the real app. It presses each command's key, or runs it from the Alternate Menu when it has none, and takes a reader command's key from JAWS's own key map. It waits for the reader to finish, and checks what was heard, the window in front and the focus. No line says how long to wait. help\Macro.md explains every kind of line.
- **Live tests in tidy.** An app's scripts\tests holds a few macro scripts that tidy plays after a build, when the app is closed and a screen reader is running. A test is played again only when its fingerprint changes. A failure is reported and never fails tidy. HomerLive=0 leaves them out.
- **testSay for every app,** from DbDo's: every Say command in the app's key file, written as a macro script and played by runMacro.
- **recordWalk presses Homer's key names,** such as UpArrow, PageDown, Slash and NumPadStar, which it had typed as text. A walk step may now say Window=, Focus= and Pause=, and --exe names the build to start.
- **testRunMacro** proves on every kit build where they changed that runMacro turns each kind of line into the right keys and refuses what it does not understand, and that recordWalk presses Homer's key names as keys: 29 checks, with no key pressed.
- **DbDo takes the suite's names** for three commands: Forward Find with Regex and Reverse Find with Regex (Control+F3 and Control+Shift+F3, as in EdSharp and HomerView) and Say Filter and Order (Shift+8, as in FileDir). The manifest records each rename.
- **Hotkey Summary has no key in DbDo, EdSharp and FileDir,** as ruled on 9 November, and the manifest now says so, where it still gave Alt+Shift+H. HomerView's User Guide has no key either, and Key Describer is Control+F1, as ruled on 10 November.
- **Homer_Keys.md,** a list of every hotkey of the four apps by key, with each app's commands by name, came from this round. It found the spelling, naming and documentation differences fixed in the apps' entries for this date.

## 1.243.0 -- 17 November 2026

- **The keymap work is finished: no change in the suite manifest is still proposed.** Of the 21 that were, 13 HomerView renames and key changes had been built without the manifest saying so, and now it does. The other 8 are built: HomerView's Find and Yield say "with Regex", as EdSharp's do; HomerView has Choose Active Browsers in its command table, and two handoffs, Open Saved Page in EdSharp and Show Page Folder in FileDir, under NVDA and JAWS; EdSharp has Say Position (Alt+Delete) and Show in FileDir (Control+Shift+Backslash). The manifest's HomerView Hotkeys and Key Describer Toggle rows now give the keys Jamal ruled.
- **The suite catalog gains Show in FileDir** (DbDo and EdSharp, Control+Shift+Backslash) and EdSharp's Say Position, so the check holds them to one name, key and sentence.
- **openInHomerApp in the kit's Python** (exec\Python\conversion.py), the twin of SuiteCommands.openInHomerApp in C#: it starts another Homer app on a path and returns what to say, so HomerView hands over to EdSharp and FileDir the way DbDo and EdSharp do.
- **No byte order mark in .gitattributes or .gitignore.** fixEncoding had given each app's .gitattributes one, and git read it as part of the first line, so that comment became a pattern and every git command warned "CRLF, is not a valid attribute name". fixEncoding now writes both without one, taking off a mark already there, and check expects none.
- DbDo, EdSharp and HomerView need this kit.

## 1.242.0 -- 16 November 2026

- **Shift+letter only says or moves, in FileDir as in DbDo (Jamal's phase).** The suite catalog gains Say Filter (Shift+F), Say Marked (Shift+M) and Say Order (Shift+O) for DbDo and FileDir, word for word the same, so check holds the two apps together. The suite manifest records FileDir's 14 moved keys, its 5 commands left on the menu with no key, and its 3 new say commands, each with the key it replaced and why. help\KeyDecisions.md has the whole map.
- **FileDir needs this kit,** since its push checks its new say commands against the catalog.

## 1.241.0 -- 15 November 2026

- **Old names stay findable (the keyboard audit's A11).** KeyMap.addFormerName records what a renamed command used to be called, and the shared Alternate Menu ends its line with "Formerly <name>.", so Control+F or Control+J on the old name still finds it.
- **The agreed renames, in the catalog.** Copy Append now names DbDo's Alt+C too; Say Yield (Alt+Y) gains FileDir, whose Yield moved there from Control+Y; Say Yield Marked (Shift+Y) and Toggle Mark (Control+Space) are new shared commands for DbDo and FileDir, each with one sentence. The old manifest's FileDir entries follow, and its Timer and Say Timer are retired.
- **scripts\makeHotkeys** writes an app's help\Hotkeys.md from its key file, in FileDir's three orderings, so the page cannot drift from the program. EdSharp's build runs it; its page had claimed to be generated while being written by hand.
- **The command record, as decided (A1).** Each app's key file is the one authored record of its commands -- name, keys and sentence -- and every surface comes from it or is checked against it: FileDir's Hotkeys page and built-in table, EdSharp's Hotkeys page, DbDo's Hotkeys page from its menus, HomerView's key file and page from its command table; the catalog holds what is shared; and /exportkeys proves at every push that the program binds what the record shows. The old manifest, SuiteCommands.inix, is kept as the record of each key's history and as checkKeys' ownership data, which is the home its history needed. help\KeyDecisions.md records this.
- DbDo, EdSharp and FileDir need this kit.

## 1.240.0 -- 15 November 2026

- **A key shown but not bound now stops a push (the keyboard audit's A2, finished).** The exported keys check fails when the keys DbDo, EdSharp or FileDir binds differ from the keys its key file shows. It warned for one round while the first exports were read: EdSharp and FileDir came out clean at 1.239.0, and DbDo's first export, read now, listed 37 differences and no others. 33 are keys DbDo's grid keyboard model, Windows or the record form handles outside the kit's router -- the virtual cursor, the marking keys, the view keys, Context Menu and Null Value -- and are named, with where each is handled, in the catalog's new [handled DbDo] section. 4 were real: Delete Record also answers Delete, Enter Child Table Enter, Exit Child Table Backspace, and Say Order and Filter NumPadStar, and DbDo's key file did not say so. It does now. Replayed against the 19:14 exports, all three apps show no difference. A program that cannot export at all still only warns.
- testSuiteGate proves a handled command too: 13 cases.

## 1.239.0 -- 15 November 2026

- **DbDo's build stopped at the macro test, and the cause was the kit's.** DbDo's build found two kits at 1.238.0 -- the one installed in Program Files, named by the HomerDev variable, and C:\HomerDev -- and took the first. testMacro then tried to write its log in Program Files, which Windows refused, and the build failed with nothing wrong in DbDo. Two fixes: kind.writableLogDir gives testMacro, testSuiteGate and auditInstallers the kit's logs folder when it can be written and %LOCALAPPDATA%\HomerDev\logs when not; and the build templates, with DbDo's, EdSharp's, FileDir's, HomerView's and BatCon's builds, now consider C:\HomerDev first, so a tie goes to the kit being developed.
- **The first exports, read.** EdSharp's showed 12 differences and FileDir's 28. Most were two spellings of one key -- BackSpace and Backspace, Tilde and Shift+GraveAccent, Question and Shift+/ -- and suiteCatalog.normKey now brings each pair to one spelling. Commands handled outside the kit's router -- by the item under the cursor, by a text box's own keys, or in a JAWS script -- are named, with where each is handled, in the catalog's new [handled EdSharp] and [handled FileDir] sections, and are not differences. A desktop shortcut (Launch) and a key that holds the reader's own key are passed over too. Two findings were real and are fixed in the apps: EdSharp listed a stale Set on Favorite List on Control+L, which Set Favorite holds; and FileDir's Context Menu answers the Applications key but did not say so.
- **Replayed against tonight's exports, both apps now show no difference.** The check still warns rather than fails until DbDo's first export has been read the same way.

## 1.238.0 -- 15 November 2026

- **The suite's apps say what they really bind (the keyboard audit's Phase 1).** KeyMap.exportKeysPath and KeyMap.exportAndExit let DbDo, EdSharp and FileDir answer "/exportkeys <file>": each builds its main window without showing it, writes every command and key it declared, and ends -- before it becomes a single instance, so a copy already running is never handed the request. Until now only the frame's sample could do this.
- **check compares that file with the key file.** The new exported keys check runs the built program with /exportkeys and compares, command by command, the keys it binds with the keys configs\<App>.inix or configs\Hotkeys.inix shows: a key shown but not bound is a false alias, a key bound but not shown is hidden, and an empty export is reported. The comparison is suiteCatalog.exportBreaks, and testSuiteGate proves it with four more cases, twelve in all. **It warns this round** rather than failing, since the apps have never been compared with what they bind; once the first findings are read and settled it becomes a failure, as A2 asks.
- **Evaluate Expression keeps one key and three accurate sentences (A8).** The audit asked for one way of presenting the result, with Insert Result and Copy Result as separate commands, or else accurate sentences that name each app's effect. No key is free for Copy Result in all three apps, and splitting the command would add a keystroke to every use, so each app keeps its effect -- EdSharp inserts the result, FileDir copies it, DbDo says it -- and its sentence names it, as the catalog already does. help\KeyDecisions.md records why.
- DbDo, EdSharp and FileDir need this kit.

## 1.237.0 -- 15 November 2026

- **One entry to an app's settings (the keyboard audit's A4).** LbcAsk.settingsDialog is the Edit Settings dialog for every Homer app that edits its settings field by field: the fields, then a button for each settings file -- "Settings file", and in EdSharp the current compiler's file -- left of OK, Cancel and Help, so Enter still means OK. EdSharp and FileDir use it, and Edit Settings File (Alt+Shift+F2) retires from the catalog and the manifest. DbDo already lists its file among its Settings buttons, and HomerView opens its file directly.
- **scripts\auditionVoices** renders candidate screen reader voices for the tutorials side by side, after Jamal found the reader "too grumpy": the same short exchange with today's narrator and each of sixteen readers -- piper john as now and with its natural variation, piper norman, Kokoro's Michael and Adam, five male voices of Kokoro v1.0, and six of Phonon 31m -- one mp3 each and all joined, in results\voiceAudition. Every voice is free to publish beside MIT code; Phonon's non-commercial 40m models are never fetched. LocalFiles.txt keeps results on this disk, never pushed.
- buildTutorials' comments now say what it does: the reader is piper's john, kept even and quick, and ReaderOnKokoro, not KokoroReader, moves the reader to Kokoro.
- EdSharp and FileDir need this kit, for the settings dialog.

## 1.236.0 -- 15 November 2026

- **The keyboard audit's ten open questions are decided** in help\KeyDecisions.md, under the standing rule to decide, justify and keep a rollback. Two answers changed once the keys were checked against data\KeyOwnership.inix: Stop Timer takes Alt+F2, because Control+Shift+F11 is JAWS's system tray; and FileDir keeps Invert Marked on Control+I, because every I and D key Inquire Differences could move to is taken. HomerView keeps Alt+Shift+H for Hotkey Summary, under the 8 November ruling that approved it.
- **The catalog has the macro keys.** data\SuiteCatalog.inix gains Record Macro on Control+Shift+F9 and Play Macro on Alt+Shift+F12, for DbDo now and any app that gains the recorder. FileDir's Say Status sentence adds the timer, and its Invert Marked exception is now permanent, with the reason.
- **The old manifest follows.** In data\SuiteCommands.inix, FileDir's Timer Toggle is on Alt+Shift+Z, Stop Timer on Alt+F2, and Timer has no key. The three Extra Speech Toggle entries are marked retired, as they have been since 10 November; one still held Alt+Shift+Z, which made checkKeys report FileDir's new timer key as a clash.
- FileDir needs this kit, for its Say Status sentence.

## 1.235.0 -- 15 November 2026

- **The suite commands gate can no longer pass by leaving things out.** The keyboard audit Claude and ChatGPT agreed on 15 November (A2) found that check.py's suite commands check passed a key file that left shared commands out, and one that named none at all. The comparison now lives in scripts\suiteCatalog.py, which check.py imports. It fails a command the catalog gives an app (the new apps= line on every command in data\SuiteCatalog.inix) that the app's key file leaves out, and a key file naming no shared command. It accepts the suite's key among an app's aliases as well as its first key, so a working second route such as Alt+Z for Say Status counts.
- **scripts\testSuiteGate.py proves it on every build.** Eight small cases, from a matching key file to an empty one, each logged with what was expected and what happened. The kit's build runs it after the installer audit.
- **Recorded exceptions.** SuiteCatalog.inix's [keys FileDir] keeps Invert Marked on Control+I until Inquire Differences has a new key (A6), with its reason.
- **The old manifest follows the apps.** In data\SuiteCommands.inix, EdSharp's Next and Previous Section are on Control+F6 and Control+Shift+F6 (A7); FileDir's Beginning File lists Alt+B or Alt+Home, and Rename F2, Shift+R or Shift+F2; DbDo's Pick Value is current on Control+F2, now that it works.
- **help\KeyDecisions.md** gains two sections: the rulings since 19 October, each labeled "Summary, to confirm" with its date, since they come from Claude's notes rather than your own words; and the commands kept without a key by exception, with planned commands among them.
- DbDo and FileDir now need this kit, because their key files rely on the catalog's apps= lines and FileDir's recorded exception.

## 1.234.0 -- 15 November 2026

- **A trimmed harvest is not a new one.** AppHelpGuides' build at 12:12 set about rebuilding every guide whose harvest had been trimmed, because trimming rewrites request.txt and buildGuide dated a harvest by its newest file. It rebuilt Box and Egnyte, then spent more than a minute on Excel in silence, and was stopped (exit -1073741510, Control+C or a closed window). buildGuide now dates a harvest by request.txt's finished= time, when its pages were gathered, which trimming leaves alone; manifest.txt's date serves a harvest without one. Checking all 111 guides no longer walks every page of every harvest, which took 24 seconds.
- **Never silent for minutes.** buildGuide said nothing until every guide was built. It now says how many guides it is checking, names each guide as it starts, and gives each one's articles, words, gates and seconds as it ends.

## 1.233.0 -- 15 November 2026

- **Google's Docs editors, a guide each.** Google keeps the help for Docs, Sheets, Slides, Forms and Vids in one help centre, and one harvest of it now makes five guides: GoogleDocs (246 articles), GoogleSheets (672, with Google's whole function list), GoogleSlides (124), GoogleVids (40) and GoogleForms (27), which replaces September's, being fuller and current. docsEditorsPlacer files each article under the product whose topic lists it most, following each topic's ref_topic up to its product; Google's older topics, which hang from no product, are named in a table; an article no topic lists goes where the articles linking to it went, or to the product its title names. Articles every editor shares (sharing, Drive, offline work, accessibility, Gemini, getting help) are in the Docs, Sheets and Slides guides alike. Google Pics and Drawings are left out as too thin.
- **No more platform switchers.** Google heads each platform's part of an article with a row of links to every edition, Android's included, which a screen reader read as a line of links several times an article. readGoogleTopics drops those rows, so Calendar, Chat, Keep, Sites and Tasks were rebuilt too.
- **Guide, Learning Ally and LibriVox built** from their harvests with the readers written for them on 14 November: 38, 27 and 90 articles.
- **The plan prefers a harvest that is here.** When two plan entries make the same guide, the first whose harvest is present wins, so Google Forms is built from the Docs editors' harvest while September's entry stays for its record.

## 1.232.0 -- 15 November 2026

- **Pandoc updates.** Setup offered "Update Pandoc 3.13 to 3.14" on 12 and 15 November and ran installPandoc each time, which stopped at once because an old C:\bin\pandoc.exe, version 2.19.2, answered on the PATH, and exited with success. installPandoc now asks winget, by Pandoc's package id, whether Pandoc is installed, and runs winget upgrade when it is, as GitHub CLI's script has done since 1.69.1. Before and after, it logs every pandoc.exe on the PATH or in Pandoc's folders with its version, and says when an older copy comes first on the PATH. That copy is named, not deleted, since it is yours; the kit's own tools already choose the newest copy.
- **An audit of every component.** The same fault was in installTesseract, which also stopped when any tesseract answered. installExifTool ran winget install under one of ExifTool's two package ids, so a copy under the other would have been joined by a second copy, and it ignored Reinstall. Both now follow the shared pattern. And HomerDev's Reinstall boxes passed only noPause, so a winget component's Reinstall was an update that found nothing newer; they now pass reinstall, and installWhisper, which took any word as a model's name, takes reinstall as a word and fetches whisper.cpp again.
- **scripts\auditInstallers, in every build.** For each component Setup adds, it checks that the script its box runs can update an installed copy, does not end in success merely because a copy exists, looks under each of its winget ids and honours reinstall, and that each Reinstall box passes reinstall. The build fails on any break. With --setup it reads a Setup log: what each component was found at, what was offered, and what came of it. Run against the kit as it was, it names Pandoc, Tesseract, ExifTool and the Reinstall boxes; run against the Setup log of 15 November, it says Pandoc was offered as Update and installPandoc said it was already installed without updating anything.
- **Setup logs what came of each component.** The Results box said "Pandoc is still 3.13", but Setup's log did not. Each ticked component's outcome is now logged as an Outcome line, with the version wanted, the version before and the version after, and a MISMATCH when an Update or Install did not happen. installCommon gains copies, which lists every copy of a program with its version, for any script to use.

## 1.231.0 -- 15 November 2026

- **A macro recorder, first phase.** exec\CSharp\Macro.cs records an app's own commands, saves them as an .inix file (FileTask = macro, one [step] section per command, with both a CommandId to play by and the Command name a person reads) and plays them back. Only what the app saw succeed is recorded; anything else marks the recording Incomplete, and an incomplete macro does not play. A macro recorded for This View plays only in that view; one recorded for Any View plays anywhere. Fields a version 1 macro does not know are refused rather than ignored. Designed from Claude's plan and ChatGPT's second revision, whose tested engine this adopts. See Macro.md.
- **Expected against actual, at every step.** Before each step plays, the app says what the step should leave behind; after it, what it did leave. Both are logged with the state before, and a step whose outcome differs stops playback there. auditLines() gives a test the whole trail.
- **The build proves it.** scripts\testMacro compiles Macro.cs with the .NET Framework's C# 5 compiler, as DbDo, EdSharp and FileDir do, and runs 31 checks against a pretend 12-row view: a six-step recording saved, loaded and played with its audit trail compared line by line; a host that claims success without moving, stopped at its first step; and the refusals (wrong view, failing step, cancel, gap, unknown command, later version, unknown field, duplicate field, another app's macro, a Go To past the last row, an oversized file). Every check is logged in logs\HomerDev-testMacro-<time>.log with what was expected and what happened; the build runs it again only when the engine, Inix.cs or the test changed.

## 1.230.0 -- 15 November 2026

- **Trimming on demand.** The Google Docs editors' archive was over 500 MB, too large to upload, because no build with trimming had run on it yet. harvestQueue version 3 takes --trim: it trims the named harvests' archives at once (by folder, guide or harvester name), or every harvest's when none is named, whatever request.txt says, and reports each archive's new size. The skill's trimHarvest.cmd runs it for the current folder, and a collection keeps a small scripts\trimHarvest.cmd launcher that finds the kit. Keep's archive went from 162 MB of pages to 0.7 MB.

## 1.229.0 -- 15 November 2026

- **Google Chat, Keep, Sites and Tasks built** with readGoogleTopics, checked here from their harvests: 286, 73, 21 and 51 articles. readGoogleTopics now also leaves out Google's legal pages (cookie notices, policy exceptions, terms of service, privacy notices), as readMicrosoftSupport does Microsoft's.

## 1.228.0 -- 15 November 2026

- **The collection's surfaces, applied by the readers.** An app help guide covers Windows, the web, iPhone and iPad (iOS) and Alexa, without legal language or developers' references. readMicrosoftSupport now keeps iPhone and iPad articles and tabs and drops only Mac, Android, server and older versions; sMicrosoftNotHelp drops privacy statements, terms of service, transparency notes and programmers' references (Visual Basic for Applications, JavaScript libraries, APIs), narrowly enough that "Show the developer tab" and Word's legal blackline comparison stay. readGoogleTopics leaves out Google's Android edition of each article, and buildFromTree leaves out Android-only Zendesk articles. Rebuilt: the six Microsoft guides, Google Calendar, Box and Egnyte.

## 1.227.0 -- 15 November 2026

- **Six Microsoft 365 guides, one reader.** readMicrosoftSupport reads a support.microsoft.com harvest for any of Excel, OneDrive, Outlook, PowerPoint, SharePoint and Word. It keeps the latest versions only: an article whose Applies To list names only Mac, mobile, a server edition or a version from 2024 or before is left out, as is one whose title names only those, and the kept versions open each article. Administrators' pages are left out, and an article Microsoft serves under two spellings of its address is read once. An article in a folder of its own (functions, training, copilot, mail, calendar, accessibility) takes that folder's topic; the rest are placed by their titles, the app's own topics before those every app shares, and a topic with fewer than three articles joins Miscellaneous. OneDrive replaces August's crawled guide. An article written for several platforms shows them as tabs; microsoftLatestTabs keeps only the Windows and web panels, each under its platform's name, and drops the Mac, phone and tablet panels.

## 1.226.0 -- 15 November 2026

- **Box and Egnyte built,** through a shared helper, readZendeskTree, that places each Zendesk article under its outermost section, so a large centre's hundred small sections fold into its products. Both centres are written mostly for administrators and full of release notes, so each reader keeps what a person who uses the service needs and counts in the log what it leaves out and why. Box: 680 of 2,883 articles (1,729 release notes and announcements, the administrator's products and the business-system integrations left out). Egnyte: 436 of 1,511 (607 announcements, the administrators' half and the industry editions left out).
- **makeHarvester version 4 knows a check for a person.** Glassdoor's help answered every page Edge drew with Cloudflare's "Just a moment..." challenge, and the run saved four copies of it. Such a page is now never saved, and a run whose first five pages are all checks stops and says the site refuses this crawler. Glassdoor is refused for now.

## 1.225.0 -- 14 November 2026

- **The archive to upload is trimmed.** Google's help pages are almost all script and style: Calendar's 296 pages came to 476 MB and the Docs editors' to over 500 MB, too large to upload. harvestQueue version 2 writes each finished harvest's archive in results again from data\harvests with every web page's script, style, drawings and comments taken out, keeping any script that holds JSON data. Calendar's archive went from 140 MB to 2 MB, and the guide built from it is identical. The pages in data\harvests are never changed. Archives gathered before this version are trimmed at the next build, and request.txt records when.
- **Google help centres no longer show a trail above an article,** so readGoogleMeet filed 230 of Calendar's 291 articles under Miscellaneous. The new readGoogleTopics files each article under the topic its own centre lists it in: topic names come from the front page's headings and each topic page's heading, and every link to an article carries its topic (ref_topic=). Calendar: 4 articles left in Miscellaneous. Google Calendar is built (288 articles); Google Chat, Keep, Sites and Tasks are in the plan with the same reader and build where their harvests are.

## 1.224.0 -- 14 November 2026

- **A Zendesk harvest reads the article lists and nothing else.** Egnyte's first run also crawled the help centre's web pages, which Zendesk serves under two or three addresses each, with a stray subscription page beside every section: 1,200 pages saved and 800 more queued after 36 minutes, none of which readZendesk reads. zendeskEstate now fences to the article, section and category lists, about one fetch per hundred articles. A stopped run resumes as before; the pages it saved stay in its folder, unread.
- **Three guides from the first queued harvests,** each with its reader in buildGuide: Guide (38 articles: its support pages, each question on its front page, and its release posts), Learning Ally (27: each question on its help page under Learning Ally's own headings, and the school sign-in pages) and LibriVox (90 from its wiki, for listeners and for volunteers who record, edit and proof-listen, with 25 pages in other languages, 63 reading lists, archives and housekeeping pages, and 12 copies left out and counted).
- **isEnglishText tells a page's language from its words:** a page is another language when Chinese, Japanese or Korean characters are a fifth of its letters, or when another language's commonest words outnumber English's. LibriVox's wiki keeps its guides in nine languages under their own titles, which no address can tell apart.

## 1.223.0 -- 14 November 2026

- **Google Workspace estates.** makeHarvester gains googleEstate, the shape that gathered Gmail and Meet with a tighter fence: a centre's front page, topics and answers, never its community threads, which the older blocks' fences let in. Six blocks use it: the Docs Editors centre, one harvest for Docs, Sheets, Slides, Vids and Drawings, and Calendar, Chat, Keep, Sites and Tasks.

## 1.222.0 -- 14 November 2026

- **build_release gathers new help guides.** A collection of guides lists the guides it wants in data\addGuides.inix, one section each, naming its harvester and the day it was asked for. The build's first part, the skill's new harvestQueue, gathers each one not yet gathered for its day: makeHarvester writes and tests the harvester, the harvester runs, and its archive, the file to upload, waits in results with its log inside. Each harvest's request.txt records the day, the exit code and the page count; a stopped cycle resumes, an older gathering under the same name is moved aside whole rather than resumed over, and a later day gathers a guide again. A failed harvest is reported and the cycle goes on; a failing makeHarvester, a crash or Control+C stops it. Gathering had taken four steps by hand.
- **makeHarvester version 3 can fetch with Microsoft Edge.** A block marked "sFetch": "edge" has Edge draw each page headless, in a profile made for the run, waiting 30 seconds for the page's script -- what OpenTable's Salesforce help needed in September -- and refuses a page nine tenths the same as the first it saved, the scaffolding without its article. The other 141 blocks fetch as before.
- **Twelve new estates:** Excel, OneDrive, Outlook, PowerPoint, SharePoint and Word, each read from support.microsoft.com's own site maps with the accessibility articles about it, through one helper, microsoftEstate; Box and Egnyte, Zendesk centres by the listing route, through zendeskEstate; Glassdoor, the first by Edge; Guide, the Windows AI assistant for blind and low-vision people; Learning Ally; and LibriVox's wiki.
- **Two crawler fixes every new harvester carries.** A language named with an underscore in a query field (language=en_US) counts as English, as in a path; MediaWiki's title field is kept, so index.php?title=X is that page rather than the wiki's front page. A harvester also says on the console every 25 pages saved, so a long run is never silent.

## 1.221.0 -- 12 November 2026

- **One name, one sentence, one key in every launch app.** Browse local source, Choose output directory, Use configuration and View output directory now say the kit's sentence in extCheck, HomerScribe, urlCheck and urlFido, as they will in 2htm and BatCon; Browse local source's sentence is made from what it picks and where it opens. The standard switches -- -f, -u, -v, -d and -h -- have the same words on every app's command line, and -h is help everywhere (HomerScribe's was -?, still accepted). The words are LaunchDialog's constants: forceSwitch, useConfigSwitch, viewOutputSwitch, defaultSettingsSwitch, helpSwitch and the tips beside them.
- **The check holds them together:** "launch words" fails an app that gives its own wording to one of those four controls, so the apps cannot drift apart again.

## 1.220.0 -- 12 November 2026

- **Only valid conversions are offered.** Conversion.targetsForPaths, in C# and Python, gives the target formats every one of several sources can become -- one file of each type asked, a format kept only if every type reaches it -- for BatCon's Target format and any picker serving several files; Conversion.targetsFor still serves one file. The kit's check now fails an app that offers allTargets, the list of every format any route makes, so no Homer app can offer a format its sources cannot reach.
- **Launch apps answer Control+Slash with the job.** LbcDialog gains a purpose line and a summary hook; LaunchDialog fills both, so Control+Slash in 2htm, BatCon, extCheck, HomerScribe, urlCheck and urlFido says what the dialog is for, then how many sources, which choices are marked, the output directory and Force replacements. Shift+F1 already worked there, through LbcDialog.
- **The standard launch controls have standard tips,** the same sentence in every app unless an app has its own; and sourcePaths reads the Source paths box by the kit's convention -- spaces between paths, quotes around one with a space, folders, wildcards and web addresses.
- **Marked, not checked:** Force replacements' tip says "Unmarked".

## 1.219.0 -- 12 November 2026

- **Sound and video are the kit's own.** What HomerScribe did -- transcribing and describing -- is now a Python script every Homer app runs, held word for word in conversion.py and ConversionMedia.cs as sMediaScript, so BatCon and every app have it with no other Homer app installed. Sound to a document is its transcript, in paragraphs by pause, with a time heading every five minutes for a long recording. Video to a document is what is said and what is seen, in time order: each change of scene, and at least one moment every 30 seconds, described by Ollama's local vision model, a heading at each with its time. Video to sound -- mp4 to mp3 -- is the sound with each description spoken in a pause made for it, at the end of a sentence: extended audio description. Whisper now keeps its times, which the integration needs.
- **Every PDF gets what PDF/UA asks that needs no judgement.** A second shared script, sPdfScript, sets where missing the title, the setting that shows it in place of the file's name, the language, the flag that says the PDF is tagged, and a tab order following the structure on pages with links or form fields -- saved incrementally, so Edge's and Word's tags and outline stay as written. It uses PyMuPDF, which installPdfTools already installs, else pypdf.
- **The build checks the media and PDF scripts** are the same in both languages, as it checks the SQLite and records scripts.
- **Conversions.md lists what every target format is given** for accessibility, docx to xlsx.

## 1.218.0 -- 12 November 2026

Learnings from the documents getDocs fetched, for every Homer project:

- **An AI's reply is spoken once, finished** (help\\HomerDev.md, What to speak): never piece by piece as it streams; "Working" after five seconds without a reply, then the time so far about every ten seconds; the reply spoken the moment it is done; every turn kept, "You:" or "AI:", in a read-only text box that F6 reaches. From Eric Bailey's guidance on accessible AI chat, adapted to Homer's direct speech.
- **A PDF's check asks two more things** (Conversion.cs and conversion.py, from Vispero's guide to testing PDFs): whether viewers are asked to show its title in place of its file name, and whether every figure has alternative text. The DBT Producers' Manual passes both.
- **getDocs reads pages as a screen reader would:** what the publisher hides from screen readers stays out; pictures become "Picture: ..." lines when their text says something, and go when it does not; side panels inside the article -- About the Author, Email Newsletter, Related, Share -- go with what is under them; and a list of other addresses is tried when a page builds its content in the browser, as Freedom Scientific's What's New page does.

## 1.217.0 -- 12 November 2026

From getDocs' first run, which fetched the DBT Producers' Manual, fifth edition, as PDF and Word, and two pages of six and eight thousand words, but two pages too thin to be the documents:

- **The most substantial part of a page wins.** Vispero's PDF guide sits in a page whose only article elements are cards for related posts; the largest article now wins unless the main element holds half again as much, and cards of under 300 characters are dropped from what is kept.
- **A landing page can lead to the document.** A follow pattern in data\\getDocs.inix names the link to take first: What's New in JAWS 2027 follows "Latest JAWS Enhancements" to the notes themselves.
- **A thin result is said,** under 300 words, with what to check; headings never skip a level; and run from inside a project's logs or results folder, getDocs puts its documents and log in the project's own.

## 1.216.0 -- 12 November 2026

- **getDocs fetches documents worth keeping.** It reads the list in data\\getDocs.inix -- or another of the same form -- and, for each document, takes the newest PDF or Word file its page offers, or else turns the page into one structured, cleaned Markdown document with its .htm: the page's article or main content only, one level-one heading, its own headings below, tracking codes taken out of every address, and a note naming the source and the date. Everything goes into the current folder's results\\getDocs, and a log into its logs. The first list holds five documents from Top Tech Tidbits of 12 November 2026: the DBT Producers' Manual, What's New in JAWS 2027, making AI chat accessible, testing PDFs for accessibility, and braille displays on iOS.

## 1.215.0 -- 12 November 2026

- **tidy tidies MyBooks and MyPages.** Since 1.45.0 tidy stopped at once in a page project that is not a repository, so neither was ever tidied. It now runs its whole folder phase there -- files put in place, empty files and duplicates removed, strays moved to notes, logs at the top into logs, folder names in Homer case -- judged by the project's lists, and skips only the repository phase. MyBooks has a LocalFiles.txt that names what belongs.
- **The tools a build refreshes are never strays.** tidy reads projectCycle's own tool list from beside itself, so they stay in scripts even when the kit cannot be found; in a rehearsal of MyPages, tidy had moved the freshly refreshed tools, tidy and push among them, into notes.
- **Each folder for its purpose.** A page or book project's build moves an audit and its response from help to notes\\drafts, where working papers belong, and createDropboxFolder's guide and settings, whose script is in neither the project nor the kit, to notes\\retired, kept because the settings hold email addresses.
- **The kit's code names templates in lower case,** as the folder now is.

## 1.214.0 -- 12 November 2026

- **A cleared rejection is a change, so build_release submits it.** A book that is not ready is skipped before kdpSubmit records any baseline, so Legacy of Mazrui's first ready run took its fixed sources as the starting point and sent nothing. Now, when a book's last build was rejected (its .rejected.epub lies beside its EPUB, older than it) and KDP was never given this EPUB, the fix is the change: the book is submitted, with no argument, and once KDP holds it the rejected EPUB is removed, so a later rebuild from the same sources is never taken for another fix. A book recorded only as a baseline is named on its own console line rather than listed as unchanged.

## 1.213.0 -- 12 November 2026

- **Every directory's subtitle starts "A Directory of" and its number.** MyPages' build checks each page and stops, naming the page, when one does not, so a page that drifts is never posted. The subtitle tells a free directory from a commercial book on the same subject, such as the Blind Vibe Coding directory and the book.
- **The kit's History page has one level-one heading again.** An entry about bare heading tags in prose had one itself, so the kit's own build refused the page; such tags in the kit's help are written as code.

## 1.212.0 -- 12 November 2026

- **MyBooks and MyPages release by build_release.** In MyBooks the cycle builds with buildBooks and releases with kdpSubmit; in MyPages it has nothing to compile and releases with post; tidy and push leave both alone, since neither is a repository. kind.py now counts a project with a books catalog as a page project, so it stays unpushable without a page of its own.
- **MyBooks settles its tree in its build:** its stale copy of its directory page (MyBooks.md and .htm, _config.yml, configs\\post.inix) goes to notes\\retired when MyPages keeps and posts that page; a test moves into scripts beside its script, or to notes\\retired\\tests when its script is gone (test_createDropboxFolder.py); and the books build refreshes the kit's kdpUpdate test with its other tools.
- **Every collection or page build clears Python's cache** from scripts. auditTree asks for RepoFiles.txt only in a repository.

## 1.211.0 -- 12 November 2026

- **buildBooks takes only real pictures.** Legacy of Mazrui's Word file was made from the same failed downloads as its images folder, so twelve of its "pictures" were error pages, and taking them from the Word file stopped the build from ever trying each picture's own address. A Word file's picture, a picture found in another folder, and a download are now each kept only when their bytes are a picture; otherwise the next source is tried, and a site that answers with a web page leaves nothing behind. A picture still missing is named with the reason, and the advice says what restores it: the real picture saved under its name in the images folder, or allowMissingPictures = yes for an edition without it.

## 1.210.0 -- 12 November 2026

- **A guide from an add-on file.** buildGuide reads NVDA Coach's whole course from the newest .nvda-addon in data\\harvests\\NVDACoachHelp: an About category from the add-on's user guide and resources page, then a category per chapter in course order, an article per lesson (Lesson 1.01 to 6.04), and a heading per step, with the step's keys, success message, hints and practice text. The collection's scripts\\getNVDACoachHelp fetches the newest release from GitHub; each build_release after it rebuilds and publishes the guide.

## 1.209.0 -- 11 November 2026

- **PodcastDirectories keeps the Homer tree too.** Its build retires the old copies of the kit's podcast-directory scripts (harvestShows, buildDirectory), the one-page poster postPage, and the readme of the old harvester, to notes\\retired; then adds every show data\\addShows.inix lists without a page, through the collection's own scripts\\addShows; then finishes each changed page. A show Apple's search cannot match is logged and does not stop the cycle.
- **projectCycle names the kit for what it runs:** HomerDev is set in every command's environment to the kit the cycle found, so a project script that looks for the kit finds the same one, on any drive at any depth.
- **A collection's RepoFiles.txt from git names .gitignore** beside the pages.

## 1.208.0 -- 11 November 2026

From AppHelpGuides' first cycle under 1.206.0.

- **A collection's sources stay home.** RepoFiles.txt named only what git tracks, the .htm pages, and nothing named the .md sources as local, so tidy moved all 283 into notes\\drafts. A collection's LocalFiles.txt now names *.md, data/, scripts/ and the two lists; its build puts back each source from notes\\drafts whose page is at the top. Its RepoFiles.txt names only what the repository holds: AppHelpGuides' is the .htm pages and .gitignore.
- **Harvested pages keep their own encoding.** check and fixEncoding pass by data\\harvests, other people's web pages kept as fetched, which refused the push 111 times.
- **The guides build settles AppHelpGuides' scripts and drafts:** copies of the skill's own scripts and the finished one-off removeStrays go to notes\\retired, __pycache__ goes, and an announcement goes to notes\\drafts rather than out with the guides.
- **A heading tag named in prose stays text.** Seven guides built before the builder's 12 October fix kept a bare `<h1>` in sentences about headings, which Pandoc made real headings (Calibre had five). The build writes such a tag as `&lt;h1` outside code and indented code, and rebuilds the page.

## 1.207.0 -- 11 November 2026

From MyBooks' logs of 11 November.

- **kdpSubmit reads the status KDP already gave.** After Publish, the Bookshelf drew Blind Vibe Coding's title before its status labels, so the label read empty and the run said the status could not be read, though KDP's acknowledgement in the same run said "Live / Updates in review". When the label is not yet drawn, the status now comes from that acknowledgement, by the same rule: Updates in review is In Review.
- **kdpSubmit's setup log is one per run,** logs\\<Project>-kdpSubmit-setup-<stamp>.log, by the Homer rule; it was one fixed-name file that grew run after run.

## 1.206.0 -- 11 November 2026

From the first full audit: 22 projects, 308 findings.

- **Runners only in Homer projects.** The kit's build wrote build_release.bat into every folder beside it with a build.cmd, C:\\bin among them, and the audit then counted 218 findings there. A runner now goes only where an installer script or RepoFiles.txt sits beside build.cmd, or into MyBooks, MyPages, AppHelpGuides or PodcastDirectories; a runner the kit once wrote elsewhere is removed, logged.
- **The audit finds Homer projects by what they hold:** RepoFiles.txt, LocalFiles.txt, an installer script, a Projects.inix entry or a role name. It passes by Python's build and dist folders, as tidy does, and accepts each app's create<App>Repo maintainer script at the top.
- **tidy settles two drifts in every project:** a log at the top moves into logs (HomerView, PodcastDirectories), and a standard folder in the wrong case takes its lower-case name, told to git in two steps (DbDuo's Scripts).
- **A collection's build retires kit tools copied to its top** (fixPages at PodcastDirectories') into notes\\retired, since the build refreshes them into scripts. A collection's first RepoFiles.txt is drawn from what git already tracks, so writing it never changes what push sends.

## 1.205.0 -- 11 November 2026

- **Marked, not ticked.** A checkbox is marked or unmarked, the word Homer already uses for records and files: in the spoken hint for every checkbox and checked list box ("Space marks or unmarks it"), in every installer's finish-page wording and comments, in error messages that say which box to mark, in the install scripts, the book tools, the skills and the help.
- **auditTree no longer stops at a folder it may not read.** Its first run, from C:\\HomerDev at the top of drive C, ended on C:\\Config.Msi with "Access is denied". It now audits only Homer projects -- those Projects.inix names, the four known by role, and folders with build_release.bat, RepoFiles.txt or LocalFiles.txt -- skips and logs a folder it cannot read, and always writes its report. kind.py reads an unreadable folder as one with no documents.
- **connectAI lists two tools without a comma:** "Claude Code and Gemini CLI", as three or more keep theirs.

## 1.204.0 -- 11 November 2026

- **The Homer tree, defined.** help\\HomerTree.md names every folder and top-level file a Homer project may have, says what each is for, and gives the rules: one letter, one folder; no new folders unasked; subfolders free; de facto names win; one source. books, pages and work are standard folders now, with the agent folders .claude and .claude-plugin; kind.py holds the same lists, one base list for every kind.
- **auditTree** checks every Homer project beside the kit, or the folders named, against the tree, and changes nothing: a folder the tree does not name, a name in the wrong case, a temp folder, a log, archive or script loose at the top. Its report is results\\HomerDev-auditTree-<stamp>.md, one heading per project.
- **The kit settles its own drift in its build:** examples at the top, a leftover of help\\examples, goes; Templates becomes templates.

## 1.203.0 -- 11 November 2026

- **build_release works in every kind of Homer project.** Typed in MyBooks, MyPages, AppHelpGuides or PodcastDirectories -- on any drive, at any depth -- it runs build, tidy, push and release as it does in an app's folder. kind.py's new role, read from the folder's name or its contents, tells the kit's new projectCycle what the build and release steps do: MyBooks builds with buildBooks and releases with kdpSubmit; MyPages has nothing to compile and releases with its post; AppHelpGuides builds its changed guides with the app-help-guide skill; PodcastDirectories rebuilds its changed pages with fixPages. tidy and push are the kit's own. The build refreshes the kit's tools into the project's scripts folder, as an app's build does, and writes a collection's RepoFiles.txt and LocalFiles.txt when it has none. build_release finds the kit beside the project, beside any folder above it, at the top of any drive, or by the HomerDev variable.
- **Work, not temp.** T means templates and nothing else, in the installed tree and the per-user tree. The scratch folder is work: Paths.work, clearWork and workFile, in C# and Python, with the old names temp, clearTemp and tempFile kept as other names for the same three, so no app needs a change. clearWork also deletes the temp folder an older version left. kind.py counts work as a standard folder, tidy never pushes it, and projectCycle clears a project's work folder at the start of every build. buildBooks keeps its scratch in work.
- **Help guides keep the Homer layout.** makeHarvester version 2 writes each harvester and its .cmd into the collection's scripts folder; a harvester keeps its pages in data\\harvests, its archive in results, and a log in logs that also goes into the archive. buildGuide version 2, run by the collection's build, first settles an older collection's loose harvesters, harvest folders, archives and logs into those folders, then rebuilds only the guides whose harvests are newer, fails on a gate failure, and has fixPages version 5 (--changed) build each changed page. getLlmsGuide and cleanFeedback run from the kit on the current collection and log there. GoodMaps and AI Content Describer are new estates and readers.
- **Contents links land on their articles.** A guide's anchors now follow Pandoc's own rule (a leading digit goes, periods stay), and a heading inside an article that would take an article's anchor gets one of its own. The builder's plan builds each guide once; twenty entries had been listed twice.

## 1.202.0 -- 10 November 2026

- **HomerView is in the suite's catalog.** Its shared commands say the suite's sentences, with its own words: the line, the page. [keys HomerView] records the two keys it keeps for Microsoft Edge's sake -- Elevate Version on Control+F11, since F11 is Edge's full screen, and Copy Log on Alt+Shift+L, since Control+F12 opens Edge's developer tools -- and the check accepts them. The check reads Alt+SemiColon as Alt+;, treats a closing period as each app's style, and counts the commands that differ rather than their differences. Say Position says "the current position" in every app, so one sentence fits a record, an item and a line of a page.

## 1.201.0 -- 10 November 2026

- **The suite commands check runs.** It called a kind it had never imported, with the wrong argument, so it stopped every app's release with a traceback before checking anything; it now finds the kit as the other checks do.

## 1.200.0 -- 10 November 2026

- **No extra-speech switch.** Every message a Homer app speaks was chosen for the app, the screen reader and Windows together, and kept short, so Say no longer has a switch that silences them. Say.noteUnspoken writes a message an app chose not to speak -- its window not in front, say -- to the runtime log with the reason, so the log holds everything, where EdSharp and FileDir had kept a separate speech.log of what they did not speak. Extra Speech Toggle and Extra Speech Log leave the suite's catalog.

## 1.199.0 -- 10 November 2026

- **Homer Suite.** data\\SuiteCatalog.inix holds every command DbDo, EdSharp and FileDir share -- 91 of them -- with its one name, its suite key and one sentence, the same in every app but for the app's own words; check.py's new suite commands check fails a release whose key file says otherwise. help\\HomerSuite.md says what the suite is, and why some Homer projects are in it and others are not.
- **The accessibility line is written again.** Its count of findings to review had been joined on so that the line raised an error instead.

## 1.198.0 -- 10 November 2026

- **The check's accessibility line says how many findings are to review,** as the report does; axeWindow wrote its own line and had kept the old one.

## 1.197.0 -- 10 November 2026

- **An Axe report says how many findings are to review.** FileDir's opened with 734 errors, 732 of them how Windows Forms' list box reports its items, which needs no change; the two that did were lost in the count. Each report and the check's line now say how many of the findings listed need no change and how many are to review.
- **The menu bar has a name.** The kit's MDI frame names its menu bar for the program, as Axe.Windows asked; nothing else names a menu bar for the reader.

## 1.196.0 -- 10 November 2026

- **The menu gate counts submenus and the menu bar.** A submenu's own caption, made with new ToolStripMenuItem, and each menu on the menu bar share letters with the items beside them, and the gate had not counted them: DbDo's Query menu had Say and Show Schema both on S. They are counted now.
- **recordWalk menus walks the menus as the code builds them.** UI Automation found DbDo's seven menus but none of their items, twice, so the walk fell back to pressing Down Arrow 25 times, and short menus wrapped and repeated -- Window's Open Table three times over. The walk now reads each menu's items, submenus included and hidden items left out, from the app's own code, the reading the gate checks, and UI Automation only when that finds none. Its audit applies the gate's rules: an item with no letter is not a finding.

## 1.195.0 -- 10 November 2026

- **The menu letters check is a gate, with every rule.** It had missed three of Homer's rules: two items in one menu sharing a letter; an access letter that is not its key's letter when the key has Shift, as Alt+Shift+D's item carrying O; and a letter on an item whose key is a function key or symbol, such as F4 or Control+F4, which takes none. It now reads which menu each item is in, checks six rules -- shared letters, letters inside a word, letters that are not the key's, letters on function and symbol keys, key letters that start no word, and more than one letter marked in a caption -- and fails the release on any break. Tested on made-up items with each break; DbDo, EdSharp and FileDir pass.

## 1.194.0 -- 10 November 2026

- **HomerList is the kit's.** FileDir's list of strings -- find, keep or remove what matches, pad, trim, case, segments, stack and queue -- moved into Util.cs as Homer.HomerList, and FileDir uses it. EdSharp keeps its older copy, marked KEPT ON PURPOSE: its methods' upper-camel names are also string and list methods, so its calls need a compiler in the loop to move.

## 1.193.0 -- 10 November 2026

- **Homer's letter rules, checked in every app.** check.py's new menu letters check reads each app's menu items -- DbDo's addItem, EdSharp's CreateMenuItem, FileDir's menu_Helper -- and checks that a key's letter starts a word of the command's name and that an access letter starts a word. Only DbDo's own audit had checked this. Exceptions are the standing ones -- X for the ex sound, V for voke, Z for a toggle or status -- plus Windows' own clipboard and undo keys, Shift's relatives, and a letter a command family shares, as Proper Case keeps Upper Case's U. All 641 menu items in the three apps pass. A warning, not a failure, so it never stops a release.

## 1.192.0 -- 10 November 2026

- **One input.** LbcAsk had two ways to ask for one line of text, FileDir's inputDialog and EdSharp's input; input is now the one, with inputDialog's care: a prompt naming a password hides what is typed, and cancelling is said.

## 1.191.0 -- 10 November 2026

- **LbcAsk.input and multiInput.** One field or several, each with its own remembered history, a list of choices or a focus tip, from EdSharp's Dialog.Input and MultiInput. History is kept where it always was, through fReadSetting and fWriteSetting, so what a person typed before is still offered.

## 1.190.0 -- 10 November 2026

- **LbcAsk.choose and LbcAsk.message.** A question with a row of answers, and a message in a box, title first, join pick in the kit; EdSharp and FileDir both use them. EdSharp's own Choose had ignored the default button it was given.

## 1.189.0 -- 10 November 2026

- **LbcAsk.pick, one list for picking.** EdSharp and FileDir each had a Pick: EdSharp's labelled its list but answered by row, so a list narrowed with Control+F gave back the wrong item; FileDir's answered by the item but had no label. The kit's pick does both, a &Choices pick box answered through listSourceIndex, and both apps use it.

## 1.188.0 -- 10 November 2026

- **Script, not snippet, across Homer.** DbDo and EdSharp both invoke scripts of several kinds, so the suite's catalog of commands, the command echo and the kit's comments say script: EdSharp's Save Script, Invoke Script and View Script, DbDo's Edit Script beside its Invoke Script.

## 1.187.0 -- 10 November 2026

- **No app class repeats a kit class by accident.** The check named five: FileDir's MdiChild, EdSharp's MdiChild, MdiFrame and Util, and DbDo's KeyMap. Four shared nothing with the kit's but a name, so they are named for what they are -- FolderWindow, DocumentWindow and EdSharpFrame. Two keep the kit's name for a reason written above them, which the check now reads: a class whose comment says KEPT ON PURPOSE is reported, not warned about. EdSharp's Util is the interface its snippets call; DbDo's KeyMap maps keys to its menu items while the kit's KeyMap routes them.

## 1.186.0 -- 10 November 2026

- **LbcAsk: the standard dialogs, in the kit.** FileDir's Dialogs.cs kept its own layer over LbcDialog -- inputDialog, fieldDialog, listDialog, confirmDialog, buttonDialog, directoryDialog, openFileDialog, saveFileDialog, show and the rest -- as a class named Lbc. It now lives in Lbc.cs as Homer.LbcAsk, in Camel Type, for every app to ask with. An app sets oMainForm, fSay, fReadSetting, fWriteSetting and fRecentFolders at startup; left empty, each has a plain default.

## 1.185.0 -- 10 November 2026

- **recordWalk menus reads the items, and records.** It read DbDo's seven menus but none of their items, since Windows Forms menus do not open for UI Automation's expand; it now opens each menu with the keyboard, as a person does, and reads the window that appears, a submenu's too. The packages load before the app is brought forward again, so the recording no longer fails with "Error 0x100000001"; the menu reader keeps a log of its own; and a reading with no items falls back to the fixed walk.

## 1.184.0 -- 10 November 2026

- **recordWalk menus no longer hangs.** The menus are read in a process of their own, given 90 seconds, so UI Automation never shares COM with the recording, which had stopped at "Starting in 5 seconds". The menu bar is looked for among the window's own children, which is instant, where every descendant had been walked, all 49,186 rows of DbDo's grid, for 67 seconds.

## 1.183.0 -- 10 November 2026

- **recordWalk menus reads the menus before it walks them.** It had pressed Down Arrow 25 times in every menu, so short menus repeated, submenus were never opened, and nothing was checked. It now reads each menu's items through UI Automation, submenus included, with their access letters and keys; walks exactly those, Right Arrow into a submenu and Left Arrow out, listening for each item by name; and opens its report with a menu audit: items without an access letter, letters that start none of the item's words or differ from its key's letter, letters shared in one menu, and names used twice.

## 1.182.0 -- 10 November 2026

- **Shift+F1 in a main window.** A main window's title and its list's name change with what it shows, so Shift+F1 there said no hint was written. LbcHints now also looks in an app's [Main window] section for an MDI frame or child, and in every section for the control's accessibility role, as "role List".

## 1.181.0 -- 10 November 2026

- **recordWalk brings the app back from its own console.** A walk stopped whenever another window was in front, and testSay's run of 9 November stopped at step 97 of 106 because its own command prompt had come forward. When the window in front is a console, the app is brought back once and the walk goes on; any other window still stops it.

## 1.180.0 -- 9 November 2026

- **A kept Axe record is said in the log.** axeWindow logs each record it keeps, fingerprint and outcome, so a log shows that an unchanged window, such as DbDo's, whose scan does not finish, will be skipped next time.

## 1.179.0 -- 9 November 2026

- **Say compiles alone again.** 1.178.0's spelling of a repeated line made Say.cs use KeyMap, which the conversion classes, the template app and a sample compile without; the kit's build stopped. KeyMap now hands Say the press count as it counts each press, and Say spells with its own copy of the rule.

## 1.178.0 -- 9 November 2026

- **A second press spells what the first said, every time.** Say commands that speak their answer directly, such as "filter: none", said it again on a second press, and the guard against repeats dropped it, so the second press was silent. Say.say now spells the value instead when the same key is pressed twice.
- **recordWalk menus** walks every menu item and the Alternate Menu without a walk file; --menus and --items set how far.
- **check.py takes the kit's axeWindow first** and logs which one ran. An app's own scripts folder came first, so an old copy outranked the kit's, and DbDo's main window went on being scanned for 5 minutes in every check.

## 1.177.0 -- 9 November 2026

- **A second press reaches the command.** KeyMap.runCommand marks a command as run from a key while its fRun runs, as it did only around a menu click. DbDo runs its commands through fRun, so its menu handler took each press for a click by hand and counted it as a first; testSay heard every second Say key press as a first press, dropped as a repeat.

## 1.176.0 -- 9 November 2026

- **Say keys: two presses at most.** KeyMap.answer, which every Say command calls, says everything on the first press. On the second it spells a short value, the value alone without its label, and shows anything longer in the read-only window; there is no third press. DbDo's testSay heard the old second press spell whole long answers, such as a database's full path.

## 1.175.0 -- 9 November 2026

- **The Alternate Menu in an MDI child.** A child's menus move into its frame's menu bar, leaving its own empty, so DbDo's Alternate Menu said "0 commands". SuiteCommands.alternateEntries reads the frame's merged menus when a window's own bar is empty.
- **recordWalk hears what the app said.** It looked only for a file named for speech; a Homer app writes its say: lines in its session log, in %LOCALAPPDATA%\\<App>\\logs and in the project's logs folder, which it now reads too.
- **Tutorials teach Control+P for playing,** as the keys now are.

## 1.174.0 -- 9 November 2026

- **An unchanged window is not scanned again.** axeWindow's fingerprint now counts the captions of buttons and labels only; a folder window's title or a status bar's text, which change with what the program shows, had made FileDir's main window look new on every check. A scan that does not finish in its time is now kept too, so DbDo's main window, whose scan has never finished within 5 minutes, is not scanned again while it is unchanged; removing its section from axeScans.inix forces a scan.
- **recordWalk presses a key twice.** A walk step with Press=2 double-presses its key, as a person does for a Homer key's second meaning.

## 1.173.0 -- 9 November 2026

- **One Alternate Menu for every Homer app.** SuiteCommands.showAlternateMenu is the dialog, and SuiteCommands.alternateEntries gathers its commands from an app's menus. The list stands alone, with no filter box before it, and answers the suite's search keys: Control+F and Control+Shift+F filter and clear, Control+J and Control+Shift+J jump, F3 and Shift+F3 go to the next and previous match, all without regard to case. Menu order (the default), Name order and Key order buttons sort it, keeping any filter. LbcDialog.setListItemsKeepingFilter re-sorts a list that way.

## 1.172.0 -- 9 November 2026

- **Screen reader scripts say Update only when they changed.** The fingerprint installScreenReaderSupport compares leaves out the version line of an NVDA add-on's manifest.ini. An app whose build stamps its version there, as EdSharp's does, had every release offered as Update; now Update means the scripts changed and Reinstall that they are the same.

## 1.171.0 -- 9 November 2026

- **Three help keys, two presses at most.** Control+Slash is Where Am I in every window and dialog, in place of Alt+Shift+Slash. Its first press, like Shift+F1's, reads everything, and Control stops it; a second press shows the same in a read-only window, ending in a main window with every command and key. There is no third press. Hotkey Summary keeps its menu item without a key. LbcHints.allLevels and LbcHints.answer, and SuiteCommands.whereAmI for main windows, do it for every app.
- **JAWS+H in Homer apps.** The JAWS script template answers Hot Key Help by pressing Control+Slash twice.

## 1.170.0 -- 8 November 2026

- **Binding redirects cover every version.** getPdfPig.ps1 sent each library only versions up to the one shipped, so a library asking for a newer one, such as System.Memory asking for System.Runtime.CompilerServices.Unsafe 6.0.3.0, failed to load. Each redirect now sends every version to the copy on disk.

## 1.169.0 -- 8 November 2026

- **Control+Slash shows Hotkey Summary,** as well as Alt+Shift+H: the key Google Docs and Drive, Slack, ChatGPT and Claude Docs use to list their shortcuts. KeyDecisions.md gives the research and the rollback.

## 1.168.0 -- 8 November 2026

- **Menu keys are described.** In the Key Describer, Alt+F says "File menu", "Alt+F", then how many commands the menu holds, and the menu does not open. It had said nothing about the menu: the lookup checked one menu bar and skipped items Windows had not yet drawn. A key that opens no menu is noted in the log.

## 1.167.0 -- 7 November 2026

- **The help keys of every main window.** Shift+F1 says what the focused control does, and Alt+Shift+Slash says where you are, in the kit's frame as in every dialog. History of Changes moves from Shift+F1 to Control+Shift+F1. The Hotkeys document keeps its place in the Help menu without a key, since Alt+Shift+H lists every key, live. KeyDecisions.md gives the reasons and the rollback.

## 1.166.0 -- 7 November 2026

- **The Key Describer speaks in parts.** Name, key and one-sentence summary are separate utterances, through the new Say.sayForcedParts, so they are heard even with extra speech off. KeyMap.describeParts gives the parts; describe still gives one line for logs and exports.
- **Shorter answers.** A key with no command says the key, then "No DbDo command" with the app's own name. An Alt+letter that opens a menu names it, as in "Edit menu". A command that cannot run says "Unavailable now", with a reason only when the app knows one: an app returns KeyMap.sUnknownReason when it does not.
- **Nothing acts in the describer.** An Lbc text box's own keys, such as cut and delete line, are named instead of done.
- **The suite's toggle words.** The kit's frame and Alt+F4's way out now say "Key Describer On" and "No Key Describer", as DbDo, EdSharp and FileDir do and the tutorials teach.

## 1.165.0 -- 6 November 2026

- **Shift+F1 on any LbcForm.** Alt+Shift+Slash already worked on every form built on LbcForm, but Shift+F1 only in LbcDialog's own dialogs and text boxes, so an app's own dialog classes said nothing. LbcForm now answers Shift+F1 with the focused control's hint, from Hints.inix or its own description; LbcDialog keeps its own answer, with each control's tip.

## 1.164.0 -- 6 November 2026

- **The kit-classes check counts top-level classes only.** DbDo's KeyBinding and Result are helpers nested inside its own classes and only share a name with the kit's. Five classes remain to integrate: DbDo's KeyMap; EdSharp's MdiChild, MdiFrame and Util; FileDir's MdiChild. Each is a large working part of its app, to be moved into the kit and generalized one per build, as help\\SharedCore.md and the transition brief of this date describe.

## 1.163.0 -- 6 November 2026

- **kdpSubmit and buildBooks work for the project a caller names.** Run from C:\\HomerDev\\scripts, they took the kit as their project. A caller working for another project sets HOMER_PROJECT to its folder, and the scripts it starts inherit it; kdpFix does, for C:\\MyBooks. Run any other way, the project is the parent of scripts\\, as before.

## 1.162.0 -- 6 November 2026

- **%LOCALAPPDATA%\\HomerDev shrinks from 114 MB to about 7.** 107 MB of it was AxeWindowsCLI, fetched by every build and by the Axe.Windows component since 1.141.0 and unused since scans moved to the 3.3 MB Axe.Windows library. The build and the component now fetch only the library and remove the old tool's folder; the installer checks the library. Nothing a Homer app runs depends on this folder: no app's code refers to it, and it holds development tools and logs only.

## 1.161.0 -- 6 November 2026

- **HomerDev's own window, scanned at last.** The 12:26 push opened HomerDev, scanned its main window in 6.6 seconds -- 376 list items without the ScrollItem pattern, Windows Forms' list box, nothing to change -- and filed its fingerprint. It was filed under its title, HomerDev 1.159.0, since the window has a hidden owner; numbers like 1.159.0 are now left out of a window's key, so a new release is not a new window.
- **Whisper's refresh starts each program directly.** The 12:29 install ran 1.159.0's refresh, and the installed copy under Program Files again answered nothing while the downloaded one, in a folder without spaces, answered 1.9.5. Each is now started through .NET, its output and error output both read, its raw answer logged, so no quoting of a path with a space can lose it.

## 1.160.0 -- 6 November 2026

- **Whisper's Update is right, and now it updates.** At 12:02 the refresh asked the newest Windows build, b5454, its version and heard 1.9.5, so a Windows build of 1.9.5 exists; but the installed copy, asked through PowerShell with errors stopping, answered nothing -- 1.9.4 writes its version where errors go -- so the two could not be compared and 1.9.4 was kept. Each copy is now asked through cmd.exe, which joins the two, as the installer's own question does.
- **Fingerprints at work:** the 12:11 walk said Select Columns, Filter Records, Order Records and the Alternate Menu were unchanged since their scans, and scanned none of them; Current Windows, reached for the first time, was scanned: 0 errors.

## 1.159.0 -- 6 November 2026

- **The kit's gate scans HomerDev's own window.** check.py in the kit handed everything to checkHomerDev and stopped, so HomerDev.exe, the program that opens after installing the kit, was never scanned. It now gets the scan every app's program gets, with its five-minute limit, spoken progress and fingerprint; a warning never fails the kit's push.
- **Fingerprints at work:** DbDo's gate at 11:28 took the main window's first fingerprint (8 controls, none before), scanned, and saved it; FileDir's and EdSharp's gates reused their whole earlier result, so neither scanned.

## 1.158.0 -- 6 November 2026

- **Whisper's refresh reads each program's own version.** The 11:25 install fetched the newest Windows build, b5454, but whisper-cli.exe carries no version in its file properties, so neither copy could be compared and 1.9.4 was kept. It now asks each copy, as the installer does, with --version, and falls back to the file properties only when that fails.
- **The scan report explains BoundingRectangleNotNull:** rows of a virtual list off screen have no on-screen rectangle, Windows' own list control; DbDo's record list gave it 4,161 times, and there is nothing to change.

## 1.157.0 -- 6 November 2026

- **LbcMessage.native wraps the standard Windows message box,** owned by the window in front, for a question whose Yes and No must answer Y and N by Windows itself, Alt or not. FileDir's "Create it?" still lost Alt+Y to its Yield Files after 1.154.0; FileDir's confirmations use this now.

## 1.156.0 -- 6 November 2026

- **axeWindow keeps its fingerprints in axeScans.inix,** not axeScans.json: a file a Homer tool creates is .inix unless .inix cannot hold its data, and this data is a section a window with one line a value. A JSON copy left by 1.155.0 is removed the first time the .inix is written.

## 1.155.0 -- 6 November 2026

- **Every verb checked again, and one false Update found.** In the 10:43 and 10:58 installs, the new lookups confirmed Ace by DAISY 1.4.6, Axe.Windows 2.4.2 and EPUBCheck 5.4.0 current, every other component was rightly Reinstall, and Whisper was rightly offered as Update, 1.9.5 over 1.9.4 -- twice, since installWhisper with the program in place only checked the model. It now fetches the newest Windows CPU build, compares its whisper-cli.exe's own file version with the installed one, and replaces the program only when newer. whisper.cpp tags a version with its source alone and publishes Windows programs under nightly build tags, so when 1.9.5 has no Windows build yet the installed program is kept and the log says so.
- **A window unchanged since its last scan is not scanned again.** axeWindow fingerprints a window by its controls in order -- each one's kind, and the caption of each that is not a data control -- with the Axe.Windows version, and keeps the fingerprints in %LOCALAPPDATA%\HomerDev\axeScans.json, a dialog by its title and the main window as main. When nothing has changed, JAWS says so with the error count of the last scan, and that scan's findings stand.

## 1.154.0 -- 6 November 2026

- **A dialog's own access keys come first, in every Homer app.** FileDir binds Alt+Y to Yield Files, and LbcForm tried an app's command keys before the dialog's controls, so Alt+Y in Unarchive's "Create it?" ran Yield Files instead of pressing Yes. Now an Alt+letter or Alt+digit that a visible, enabled control of the dialog shows as its access key goes to that control first.
- **Yes is Y and No is N; OK, Cancel and Close have no letter.** Yes and No already took Y and N; Close now joins OK and Cancel without an access key, since Escape is its key. Four OK and Cancel buttons in Lbc and one in the media player's help, built directly with &OK or &Cancel, lose their letters.

## 1.153.0 -- 6 November 2026

- **Every component's verb, checked against its versions.** In the 10:01 install, every component whose newest version was known was current and rightly offered as Reinstall; DbDo's and EdSharp's screen reader scripts were right too, including EdSharp's NVDA add-on, offered as Update since 5.0.123 replaced 5.0.122. Ace by DAISY, Axe.Windows, EPUBCheck and Whisper were offered as Reinstall only because no newer version could be looked up: none is in winget.
- **Newest versions from where they are published.** A component's id may now be github:owner/repository, read from the project's latest release tag, or npm:package, read from npm, beside winget ids and pip:package. Ace by DAISY reads npm:@daisy/ace; Axe.Windows, github:microsoft/axe-windows; EPUBCheck, github:w3c/epubcheck; Whisper, github:ggml-org/whisper.cpp. A lookup that fails leaves Reinstall, as before.
- **recordWalk says it is downloading the recognizer only when it is.** Every run said the model is downloaded "the first time"; it is fetched once, by the faster-whisper component at install or the first walk, and loaded from its cache after.

## 1.152.0 -- 6 November 2026

- **Pick lists remember the last choice:** LbcDialog.lastChoice and noteChoice, on the same history that prompts keep, so a list starts on the item chosen last, across sessions in an app that files its history.
- **No console after installing.** HomerDev's installer, and the template every new Homer app's installer is made from, started the program through cmd.exe with its window shown; they start it directly now, as the person and in Documents.
- **Axe.Windows scans stop at five minutes; reports give each rule once,** with its count and up to three examples, and say plainly that the ScrollItem finding on Windows Forms list items is nothing to change; **walks scan only the dialogs they open,** since every push scans an app's main window.

## 1.151.0 -- 5 November 2026

- **axeWindow finds ScanOptions wherever the library keeps it.** The library loaded at last at 20:01, in 64-bit .NET Framework, but each scan stopped at once: ScanOptions is not in the Axe.Windows.Automation namespace, where Config and ScannerFactory are. The library is now asked for the type by name, and if its constructor does not take scanId and the window's handle in that order, it is built by reflection, its constructors logged.
- **Integration, step 1 begun:** FileDir's window commands run on the kit's MdiWindows (help\SharedCore.md says what remains).

## 1.150.0 -- 5 November 2026

- **The gate measures integration.** The shared check's new kit classes finding lists every class an app defines under a name the kit provides, so the integration still to do is named at every push: today EdSharp's MdiFrame, MdiChild and Util; FileDir's MdiChild; DbDo's KeyMap, KeyBinding and Result.
- **help\SharedCore.md** now records EdSharp as measured, and the order of the remaining steps, one to a build.

## 1.149.0 -- 5 November 2026

- **SuiteCommands.inix:** FileDir's Window Toggle is retired from Shift+W, as planned, so Shift+W means Say Whole Record across the suite.

## 1.148.0 -- 5 November 2026

- **axeWindow reads the Axe.Windows package's own folder name.** The listing logged at 17:51 showed it: lib/netstandard20, an older spelling of netstandard2.0, which was missed while framework names kept their dots, so Axe.Windows.Automation.dll was never taken. Names are compared without dots now. No command-line tool scans one window: AxeWindowsCLI takes only a process id or name, and Accessibility Insights for Windows has no command-line scanner; the library's scanRootWindowHandle is the way.

## 1.147.0 -- 5 November 2026

- **axeWindow finds Axe.Windows' own library.** The 13:07 fetch brought every dependency from NuGet but read the Axe.Windows package as having no lib folder, so Axe.Windows.Automation.dll never arrived and no scan ran; a package's entries are now read whether written with / or \, a fetch that ends without the library fails saying so, and the package's contents are logged when its library is not found.

## 1.146.0 -- 5 November 2026

- **axeWindow loads the Axe.Windows library in 64-bit .NET Framework.** It had borrowed AxeWindowsCLI's runtime, which is 32-bit: its hostfxr.dll would not load into 64-bit Python (error 0xC1), so no scan ran in the 12:51 push or either walk. It now fetches the Axe.Windows package and each package it depends on from NuGet, once, into %LOCALAPPDATA%\HomerDev\tools\AxeWindowsLib, and loads them with pythonnet into .NET Framework 4.8. The kit's build fetches it, and so does the Axe.Windows component.
- **A scan speaks before the library loads,** so a failure is heard, not silent.
- **A tutorial performed live does not press the app's own launch key.** Tutorial 1's Alt+Control+D, DbDo's desktop hotkey, went to Windows Explorer since DbDo was already open, and the walk stopped at step 3. recordWalk reads the key from #define HotKey in the app's installer script and keeps that step's narration only.

## 1.145.0 -- 5 November 2026

- **No arguments to remember.** recordWalk alone walks the pilot, scans each window once (spoken progress every 10 seconds), and then performs Tutorial 1 live, menus and all, when its recording is missing or older than the tutorial or the program. axeWindow alone scans the app of the folder it is run from, opening it when it is closed.
- **The gate does the routine checking.** The accessibility check runs at every push again, through axeWindow: it says why the program opens, speaks progress every 10 seconds, scans the main window by its handle, and gives up after two minutes, saying so; --noscan leaves it out. A new walk check reads the newest walk report and warns when it missed lines or is over two weeks old, so the gate says when to walk.
- **help\Learnings.md** records both guidelines: a script does the sensible whole with no arguments, and routine checking belongs in build, tidy, push and release.

## 1.144.0 -- 5 November 2026

- **axeWindow scans one window, saying how it goes.** The new scripts\axeWindow.py scans the window in front by its handle through the Axe.Windows library -- ScanOptions' scanRootWindowHandle, from Axe.Windows 2.4.1 -- so a dialog is scanned without the record list behind it. It loads the library from AxeWindowsCLI's own folder with pythonnet, so nothing else is fetched. JAWS is told directly when a scan starts, every 10 seconds while it runs, and when it ends, with a Windows voice when JAWS is not running, so a long scan never sounds like a hang. `axeWindow DbDo` scans DbDo's window in front by hand.
- **recordWalk --axe scans each window once,** the first time it is in front, through axeWindow, between recordings.
- **recordWalk 1 performs Tutorial 1 live,** menus and all; a number given first is a tutorial. Plain recordWalk still walks the pilot.
- **The pywinauto component installs pythonnet too,** which axeWindow needs.

## 1.143.0 -- 5 November 2026

- **Scans only when asked.** The accessibility check opened DbDo at every push for a minute and found nothing, and recordWalk's scans made its first step seem to hang: AxeWindowsCLI scans the whole program, and DbDo's record list of 49,186 rows is beyond it. The check scans now only with check --scan, and recordWalk only with --axe.
- **The way forward, from Axe.Windows' own documentation:** its library can scan one window's subtree by its handle -- ScanOptions(scanId, scanRootWindowHandle), added in 2.4.1 -- so a dialog can be scanned without the record list behind it; the command-line tool cannot. A kit helper using it is the next step.

## 1.142.0 -- 5 November 2026

- **help\Learnings.md:** no new top-level folder without approval asked in advance, and never a declaration in RepoFiles.txt to quiet the layout check, from a samples folder made in DbDo unasked.

## 1.141.0 -- 5 November 2026

- **Accessibility scans at every push.** The new scripts\axeScan.py runs Axe.Windows, the rule engine of Accessibility Insights for Windows, fetching its command-line tool once; the kit's build fetches it, so a push never waits on a download. The shared check's new accessibility check starts a windowed app's program, scans its window, closes it by WM_CLOSE with nothing pressed, and writes logs\<App>-a11yScan-<time>.md, grouping findings with Homer's advice for each. Its verdict is a warning at most, never a failure; check --noscan leaves it out. recordWalk --axe now uses the same module rather than its own copy.
- **The advice guards against double speech:** for a control with no accessible name, check first whether the label before it, its own caption, or the window's title already names it -- if so, change nothing, since a name with the same words would be said twice. Reviewed findings go in the app's a11yAccepted.txt and stop counting as new. The homer-gui-test skill says the same for agents.
- **recordWalk scans every step by default,** saying so at the start and the total at the end; --no-axe leaves it out.
- **recordWalk --tutorial performs a tutorial live:** the app driven through the tutorial's real keys, menus and all, the real screen reader recorded at each one, the host's lines in a Windows voice made into a file (never played, so they cannot spill into the reader's recording), joined into <tutorial>-live.mp3. --walk takes a tutorial's number, and a relative path is the project's.
- **A scan has a time limit, and a failed scan does not hang anything.** At the first try, Axe.Windows spent 2 minutes 44 seconds walking DbDo's record list of 49,186 RadioTrail rows, then failed inside itself, so push seemed to hang, and recordWalk, scanning every step, seemed to hang again. Now a scan not done in 60 seconds is stopped; a scan that cannot finish is reported as not checked, saying why, rather than a warning; and recordWalk stops scanning after the first such scan, and says so.
- **The testing tools are components of the kit installer,** each with its own script and its Install, Update or Reinstall box, worded by its state like every other: Axe.Windows (installAxeWindows; not in winget, so its fetch writes the release tag to version.txt, which the installer reads, and a copy present is replaced by the newest release), faster-whisper (pip:faster-whisper, with its small.en speech model fetched once) and pywinauto (pip:pywinauto, with soundcard and numpy).
- **scripts\axeScan.py carries its byte order mark,** whose lack stopped the 11:05 build.

## 1.140.0 -- 5 November 2026

- **TutorialLearnings.md learns from Brian Hartgen's database lessons** (Catching Up with Leasey, Series 2): how a transcript's two voices are told apart, twelve habits not yet recorded -- promise a route, not the manual; a picture before the keys; when another tool fits better; the ways out first; planning before building; the reason and the cost of the other choice; slowly once, then faster; a one-sentence summary after the first cycle; the whole list once; recalling the last lesson; speech the listener will not hear; practice material and permission -- and what was applied.
- **SuiteCommands.inix records DbDo's Replace as one dialog** (Replace, Replace with Regex), Extract with Regex on the suite's Control+Shift+E, Edit Snippet on Alt+Shift+S, Say Replace Values on Shift+V, and Say Regex Replace retired.

## 1.139.0 -- 5 November 2026

- **SuiteCommands.inix records DbDo's new keys:** Add Column to Order (Alt+A) and its descending twin (Alt+Shift+A), the suite's Alt+A family of ascending and descending sorts by what is under focus, as FileDir's Alpha Order and Reverse Alpha Order; and Say Whole Record (Shift+W). FileDir's Window Toggle on Shift+W is marked to retire when FileDir is next updated, since Control+Tab does the same and DbDo's Shift+W now says the whole record.

## 1.138.0 -- 5 November 2026

- **Homer.ColumnTypes replaces TextTypes,** in Schema.cs, with its twin scripts\columnTypes.py: forty declared column types that follow SQLite's storage rules and the web's de facto naming together. The first word states storage, TEXT or BLOB; the rest names the format by its usual file extension, as downloads do (TEXTJSON, TEXTSQL, BLOBPNG, BLOBPDF, BLOBZIP), with its MIME type for export and web headers; and value types name one value with its natural action, after HTML's input types (TEXTURL browsed, TEXTEMAIL mailed, TEXTPHONE called, TEXTPATH opened). Aliases take MIME-style names: BLOBJPEG as BLOBJPG, TEXTJS as TEXTJSCRIPT.
- **Proven, not assumed:** SQLite gives INTEGER affinity to any name containing INT, so TEXTPOINT stores the text 123 as a number; and TEXT affinity to any name containing CHAR, CLOB or TEXT, even after BLOB. No Homer type contains them. The build's new scripts\checkTypes.py proves on every build that the twins agree and that a real SQLite stores each name as it says; on Windows it logs how the SQLite ODBC driver reports each type to ADO, as DbDo reads it.
- **help\ColumnTypes.md** explains the vocabulary; the build retires the brief TextTypes files of 1.137.0.
- **The conversion's SQLite script is the same in both languages again.** Its type list was widened in Conversion.cs but not in conversion.py, and the build's twin check stopped the 21:35 build, as it should; both now list all forty types.

## 1.137.0 -- 5 November 2026

- **Homer.TextTypes, in Schema.cs, and its twin scripts\textTypes.py:** the vocabulary of declared text types, seventeen from TEXTCSV to TEXTXML, each with its file extension and meaning -- the SQLite convention that a type containing TEXT stores plain UTF-8 while its name says the format. The conversion to DbDo format seeds all of them into defs, and help\TextTypes.md explains them.
- **checkDb knows the files table's kind column.**

## 1.136.0 -- 5 November 2026

- **checkDb knows DbDo's third table, files,** the files a database carries -- scripts, report definitions, settings -- beside defs and maps.

## 1.135.0 -- 5 November 2026

- **A PDF read into Markdown gains a Contents list and citation links,** from "Improving the accessibility of scientific documents" (Allen Institute for AI), whose blind and low-vision readers valued headings, a table of contents and links between citations and references above all. A document with five or more second- and third-level headings gets a Contents list after its title, each entry linking to its heading. Where a References, Bibliography, Works Cited or Literature Cited section lists three or more numbered entries, each numbered citation in the text -- [12], [3, 4] -- links to its entry; a number with no entry, and every ordinary link, is left alone. Plain text keeps the words and drops the links.
- **recordWalk's report names what it walked:** the program's path, file version and build time, under its title.
- **help\Learnings.md** gains the night's lessons.

## 1.134.0 -- 5 November 2026

- **The kit's C# is all C# 5 again.** Two lambdas with parenthesized parameters, added to Lbc.cs on 5 November, matched the C# 5 check's pattern for an expression-bodied member and stopped the 18:51 build; both are anonymous delegates now, as elsewhere in the kit.
- **LbcMessage.show takes MessageBox.Show's forms without an owner too,** from text alone to text, title, buttons, icon and default button. DbDo's notice of recovered working copies, shown at startup, has no owner window, and failed to compile at 18:52.

## 1.133.0 -- 5 November 2026

- **The 18:38 build's three problems are fixed:** AGENTS.md and llms.txt list homer-gui-test, AGENTS.md says twenty-four skills, and help\SharedCore.md has its byte order mark.
- **help\Learnings.md** gains the evening's lessons: a version number can claim files that never arrived; redeliver every file changed since the last good build; trust the kit's gates; and what the Do No Harm Guide and the Accessibility Metadata Display Guide teach.

## 1.132.0 -- 5 November 2026

- **A new skill, homer-gui-test:** testing a running app the way a screen reader user meets it, with uiCheck (the accessibility tree), recordWalk (what JAWS or NVDA said, step by step, with an optional Axe.Windows scan) and whoOpens (the program behind a stray open-with prompt), and confirming tutorials' Hear lines with live runs.
- **recordWalk is the kit's,** in scripts beside uiCheck and whoOpens. Run from an app's folder, it takes that folder as the app's and its walks from the app's scripts\walks.
- **help\Learnings.md** keeps what building the apps has taught, newest first, from the 26 October transition brief and the work since.

## 1.131.0 -- 5 November 2026

- **help\\SharedCore.md lists, from the code, what the Homer apps share and what is left.** A first version, the same day, wrongly said stages 3 to 5 had not been done, from HomerSuite.md's stage list rather than the code; DbDo has been on the kit's router since 19 October and FileDir routes through it too. Left: the Key Describer in FileDir (DbDo's done), the window family, DbDo's older update class and settings reader, and five components the kit does not have yet.

## 1.130.0 -- 5 November 2026

- **The Key Describer's rules, for every Homer app** (HomerSuite.md, KeyDecisions.md): every key described even when its command cannot run, with the true reason after; no guessed reasons; the nameless key a screen reader sends ignored; descriptions from the app's own command table; and **Alt+F4 turns the describer off**, saying so, with a second Alt+F4 closing the app. KeyMap carries out Alt+F4 and the nameless key.
- **SuiteCommands.inix records DbDo's second key review:** Generate from Grid the one analysis key; Graphics Column, Statistics from Column, Count by Columns and the visited-table keys retired; Reverse Alpha Order, Say Header and Shift+W for Window Toggle withdrawn; Alpha Order kept on Alt+A.

## 1.129.0 -- 5 November 2026

- **SuiteCommands.inix records DbDo's key review of 5 November:** Frequency by Columns on Alt+Shift+F (was Count by Columns on Alt+Shift+B), Alpha Order on Alt+A and Reverse Alpha Order on Alt+Shift+A as in FileDir, Say Header on Shift+H, Window Toggle on Shift+W as in FileDir, and Open Table in New Window retired, freeing Control+Shift+T, since Query does the same.

## 1.128.0 -- 5 November 2026

- **Alt+Shift+Slash in every Lbc window.** LbcForm answers it before any control sees the key: through an LbcDialog's own, fuller Where Am I when the window belongs to one, and otherwise by itself -- once the window, the control with focus, its value and place; twice every control; three times the keys. Windows built on LbcForm directly, such as DbDo's list pickers, filter and command pickers and error window, could not answer it before.
- **LbcMessage.show** takes MessageBox.Show's arguments and gives its answers -- OK, OK and Cancel, Yes and No, Yes, No and Cancel, Retry, Abort and Ignore, with the default button -- as an Lbc dialog, so a message answers Alt+Shift+Slash, Shift+F1, Control+Enter and Escape like any Homer dialog. A short message is a line said as the dialog opens; a long one is a read-only box. Should the dialog fail, Windows's message box shows it.

## 1.127.0 -- 4 November 2026

- **Lbc can change a field's pattern while its dialog is open:** setPattern replaces it (an empty pattern removes it), and patternOf tells which one OK will check. DbDo's Alt+Shift+P uses it to edit the focused field's pattern in a record form.

## 1.126.0 -- 4 November 2026

- **The SQLite script is the same in both copies again.** Retiring the views table changed it in Conversion.cs but not in conversion.py, and the build's own check stopped at 13:22 saying they differ; conversion.py now matches, all 126 lines.

## 1.125.0 -- 4 November 2026

- **lookups is now defs, with def_id,** in the kit's database conventions, checkDb and the conversion to DbDo's form: DbDo's own table of descriptions, patterns and choices, every row of which is a definition, renamed by Jamal's choice so it no longer echoes the standard field look.
- **A DbDo system table is named with a plain English plural ending in s**, its key the singular plus _id (defs and def_id, maps and map_id); not an SQL keyword, not the start of a standard field name (added, edited, id, look, marked, notes, prime, tags, url), and where it can be, beginning with a letter no common table uses.

## 1.124.0 -- 4 November 2026

- **DbDo's own tables are lookups and maps; the views table is retired.** A table named views, which kept a table's shown columns, sort and filter inside the database, was never approved for DbDo's schema. checkDb no longer treats a table of that name as DbDo's, and the conversion to DbDo's form no longer creates one. A database may of course hold SQL views, which SQLite tells apart from tables.

## 1.123.0 -- 3 November 2026

- **kdpSubmit uploads a manuscript only when its book's sources changed (version 48).** On 3 November a bare run uploaded 17 manuscripts when one or two had changed. It compared each EPUB's own bytes with its receipt, and a rebuilt EPUB differs in its stamps even when not a word did: ten of the seventeen were the same size as their last upload, give or take eight bytes, and six grew by about the size of their cover image, a change in how books are built rather than in what was written. A manuscript is now new only when the files in books\<Book> are, by the sources fingerprint buildBooks and kdpUpdate already use; the upload step uses the same test, so a book due only for changed answers no longer sends its manuscript again; each upload records its sources; a book with no such record is recorded as it stands and nothing is uploaded for it, so --book <Book> --reupload is how to send one on purpose.
- **kdpSubmit --list** says which books a bare run would submit, and why, and stops without sending or writing anything.

## 1.122.0 -- 3 November 2026

- **whoOpens names the program behind Windows's "Select an app to open this file" prompt.** The prompt came again and again on 3 November, with no build running, and JAWS never read which file. It is OpenWith.exe, started with the file's full path on its command line, and its parent is whoever asked; whoOpens watches for it (ten minutes, or -minutes N), says each file and the program that asked, and logs the parent chain four levels up with each one's command line. It changes nothing on the machine.

## 1.121.0 -- 3 November 2026

- **recordWalk listens until JAWS stops, not for a fixed time.** The recordings of nine walks on 3 November showed JAWS still speaking when the four-second window closed -- Filter Records, every Escape back to the grid, and the Order Records steps -- with the rest spilling into the next step's recording, where it was taken for that step's words. Before each key it now waits for half a second of quiet (up to ten seconds), and after it records until JAWS has been quiet for 0.8 seconds (at most fifteen); Wait= is only how long to wait for speech to begin. Each step reports its seconds of speech and says when speech ran past the limit.

## 1.120.0 -- 3 November 2026

- **recordWalk --axe scans the app after each step with Axe.Windows,** the rules engine of Accessibility Insights for Windows: missing names, wrong roles, controls the keyboard cannot reach. AxeWindowsCLI is fetched once into %LOCALAPPDATA%\HomerDev\tools\AxeWindowsCLI from the newest microsoft/axe-windows release, by asking GitHub for the release's assets and taking the zip whose name holds CLI. Each step's scan is run with the switches its README documents -- --processId, --outputDirectory, --scanId, --verbosity, --alwaysSaveTestFile -- and the report gives the error count, the rules it names and the .a11ytest file, which opens in Accessibility Insights; the log keeps the tool's whole output. A scan that cannot run is said, and the walk goes on.

## 1.119.0 -- 3 November 2026

- **checkDb no longer takes a description for a choice.** DbDo's lookups now holds a data dictionary beside its choices: a row with a field but no value describes the field, one with no field describes its table, and one with tbl * and no field describes the database. checkDb counted those as choices for a field named None -- ten warnings in BlindCreations alone -- and now checks only rows that name a field.

## 1.118.0 -- 3 November 2026

- **A missing screen reader source is made again, not silently skipped.** DbDo's installer installed JAWS scripts and an NVDA add-on, but its scripts\jaws and scripts\nvda were not named in RepoFiles.txt, so tidy moved them to notes, every build after packed nothing, and Setup compiled an old package left in Program Files, which failed in every JAWS version. BatCon's repository was in the same state. packScreenReaderSupport now checks the app's own installer: when it runs installScreenReaderSupport and a reader's sources are missing, they are made from the kit's templates, _APP_ and _app_ replaced by the app's name, each file keeping its template's byte order mark, and named in RepoFiles.txt so tidy keeps them. Sources that are there are never touched, and an app whose installer installs no screen reader support is left alone. The log says what was made.

## 1.117.0 -- 3 November 2026

- **A pattern can make a field required.** Lbc's pattern check now tests an empty value too, so ^\s*\S refuses a blank and ^$| in front of a pattern lets a field stay blank. What is said on a failure opens with what is wrong -- "This field cannot be left blank" or "This value does not fit" -- and then the caller's sentence, such as what the field is for.

## 1.116.0 -- 3 November 2026

- **Patterns, checked only when OK is pressed, in every Lbc dialog.** addPattern(field, pattern, sentence) gives a field a .NET regular expression and what to say when a value does not fit. Nothing is checked while typing or moving; OK, or Control+Enter, checks each pattern in the order the fields were added, says the first failure, puts focus on that field with its text selected, and keeps the dialog open. An empty or read-only field passes; a pattern that is not a valid expression fails and says so. DbDo's record form did this for itself; the kit now does it for every app.
- **A hint for each item of a list.** LbcHints.setItemHints gives a list a sentence per item, which Shift+F1 says for the item selected, before the list's own tip; DbDo's table lists use it for each table's description.

## 1.115.0 -- 3 November 2026

- **PDF tools stop asking to be updated after every install.** HomerDev's and BatCon's installers registered PDF tools under winget's Python 3.13, so Setup compared Python's versions -- "3.13.15 found, 3.13.17 available; offered as Update" in both of 3 November's setup logs -- while installPdfTools updates pymupdf4llm, never Python; the box could never be satisfied. A component id may now be pip:<package>, read with "python -m pip index versions", whose INSTALLED and LATEST lines are compared; PDF tools is pip:pymupdf4llm.
- **recordWalk closes the app when it is done,** as Alt+F4 would, so its closing says the run is over; --keep leaves it open. Nothing is forced: an app still open after ten seconds is left so, and said.

## 1.114.0 -- 3 November 2026

- **recordWalk forgives the recognizer's near-misses.** At a fast JAWS rate it wrote "show now" for "shown now" and "rhymes" for "prime's", so exact matching scored 3 and 4 of 10 on runs where JAWS said every line. A word now counts when a heard word is at least 75% alike, in any order within the step; on the 14:09 run's own transcripts that credits Shown now, Shows look's columns and Prime columns button, and still refuses a line heard as "the false order".

## 1.113.0 -- 3 November 2026

- **An inline field is named by its own label.** addInlineInputBox registered each box through nameFromLabel, which looks for the band's current label, and this row never sets one; so every such field was named "field", and in DbDo's Edit View Where Am I said "On field edit, Sonic Radio, 1 of 38" for the name field. It now registers under its own label, and Where Am I also falls back to the label just before a control.

## 1.112.0 -- 3 November 2026

- **Where Am I and Shift+F1's levels in the Python Lbc too,** so the key is the same in every Homer app, whatever language it is written in. Alt+Shift+Slash: once the dialog, what it is for and the control with focus, with its value and place; twice every control and what it holds; three times the keys. Shift+F1: once a sentence, twice the whole tip, three times the control's keys. The rules match the C# Lbc's LbcHints: one press counter, 1.2 seconds between presses, up to three.

## 1.111.0 -- 3 November 2026

- **Installers compile again.** 1.108.0's spoken status called GetTickCount, which Inno Setup does not have, so every installer since stopped compiling with "Unknown identifier 'GetTickCount'": the kit's at 11:28 and 12:39, DbDo's at 11:50 and 12:41, and with them every change since, though the programs themselves compiled. It is now taken from Windows's kernel32.dll.
- **recordWalk writes speech down.** Its first full run drove DbDo through all eleven steps, with UI Automation reporting each focus correctly, but every transcription failed: faster-whisper opens a file through PyAV, and the PyAV pip installs is newer than it expects. It is now given the recorded sound itself. Each step's loudness is reported, and a silent one is flagged, since the default output -- on Jamal's machine a monitor's speakers -- may not be where JAWS speaks; --speaker chooses another, and the log names them all.

## 1.110.0 -- 3 November 2026

- **Where Am I on Alt+Shift+Slash, Alt and the question mark, in every Lbc dialog of every Homer app.** Pressed once it says the dialog, what it is for -- its first line of text, or the first sentence of its help -- and the control with focus: name, kind, value and place, such as "3 of 9". Twice, every control in Tab order with its kind and what it holds. Three times, the keys the whole dialog answers. The key was free everywhere: the F1 family is taken in main windows, Alt+Shift+Q is DbDo's Query History and Alt+Q HomerView's lookup, Alt+Slash is EdSharp's Say Styles, and the kit's key ownership data shows nothing in JAWS, NVDA or Windows on Alt+Shift+Slash.
- **Shift+F1 answers more when pressed again:** once, one sentence; twice, the control's whole description; three times, the keys that work in it. A press within 1.2 seconds of the last counts as the next, as with JAWS's own keys.
- **A dialog may add context of its own** through a summaryScript, which the app's evaluator runs at the moment of asking; Lbc itself takes no new reference. DbDo registers its JScript .NET evaluator, with $title, $focus, $value and $count bound.
- **recordWalk loads soundcard before pywinauto.** pywinauto starts COM as it loads, and soundcard took the "already started" answer for an error, stopping all three first runs with "Error 0x100000001".

## 1.109.0 -- 3 November 2026

- **recordWalk hears what uiCheck could not.** uiCheck drives a program through UI Automation and says plainly it does not hear speech. recordWalk drives an app through a walk -- the tutorials' [step] format, with Type= and Wait= added -- while the screen reader runs, records the computer's own sound, writes it down with faster-whisper, or HomerScribe's whisper.cpp when faster-whisper cannot install, and reports per step the expected Hear lines, what was heard, UI Automation's focused control and the app's own speech log. It stops the moment another window comes to the front, so switching away is the way to stop it. Packages install for the user alone; no administrator rights.

## 1.108.0 -- 3 November 2026

- **Setup says what it is checking.** Between the last file copied and the page with the Install button, every installer asks each component, screen reader and AI model what is installed, which took about thirty silent seconds in DbDo's setup on 3 November. HomerComponents.iss now says each check as it starts -- "Checking Ollama", "Checking the JAWS scripts" -- through JAWS when it is running and otherwise the Windows voice, no more often than every four seconds, and never in a silent install. NVDA hears the Windows voice: its controller library is 64-bit and Setup is a 32-bit program. Every status is in the setup log too. Every Homer installer gets this at its next build.

## 1.107.0 -- 3 November 2026

- **The JAWS template compiles again.** Its ScreenSensitiveHelp script, added on 2 November for JAWS+F1 pressed twice, declared `string sHelp, sPath`; JAWS wants a type before every name, and scompile stopped there in JAWS 2024, 2025 and 2026. DbDo's 3 November install reported its JAWS scripts NOT installed in all three. Every app built from the template since needs the fix, which is now `string sHelp, string sPath`.

## 1.106.0 -- 3 November 2026

- **Help guides for Shoutcast and Radio Browser.** The app-help-guide skill's generator has both: Shoutcast's help centre by its Zendesk listing, and Radio Browser's own pages for listeners, its questions page and how to add a station; its programming interface is left out, as the collection's rule asks. The builder knows Shoutcast's shape already; Radio Browser's reader follows its first harvest.

## 1.105.0 -- 2 November 2026

- **Shift+F1 in any Lbc dialog says what the control with focus does, in one sentence.** The new LbcHints looks for the sentence in the app's configs\Hints.inix, by the dialog's title and the control's name, with the kind in parentheses only where two names clash, and in an [All dialogs] section; the person's own copy in %LOCALAPPDATA%\<app>\configs wins. With no hint written, the first sentence of the control's description is said, and with no description, its name and kind. Text boxes, which already spoke their whole tip on Shift+F1, now give the same one sentence.
- **Names of one word are logged.** On trial in DbDo, a proposed guideline asks every control besides OK, Cancel, Help and Close to have a name of at least two words. Lbc logs each one-word name once per run, so an app's log lists what is left to rename; nothing is refused.

## 1.104.0 -- 2 November 2026

- **The Homer Player's Extra Info box is last of its fields again.** It sat in the Tracks band, so Tab went from the list straight into a long box of track details on every pass; Lbc's tab order is the order controls are added. It now follows Rate and Volume, before only the command bands. Alt+X still reaches it from anywhere.
- **The player's closing band follows Lbc.** Close and Help are now a band of their own, last, in Windows order: Close, this dialog's Cancel, then Help. Escape still closes and F1 still opens Help from any control.
- **One Capture stream button, with a letter.** Record and Stop recording were two buttons with no trigger letter, against the Lbc rule that every button but OK and Cancel has its own. One button, Alt+C, now starts a capture and, named Stop capture while it runs, stops it, as Alt+Shift+R always did.
- **The position says what is left.** Alt+Shift+A, and keypad 2, now add the time left in the track and, when the rate is not normal, how long that is to listen to: an hour left at 150 percent is 40 minutes. The idea is from Leasey's Media Player, chosen because people planning their listening ask it; its equalizer, audio notes and audio editing were not taken, being tunings few listeners use.

## 1.103.0 -- 2 November 2026

- **kdpSubmit version 47 waits out KDP's reviews.** KDP locks a book's setup pages while it reviews or publishes an earlier submission. The 12:44 runs met that lock on Blind Vibe Coding and Mastery in Popular Song, read both as Live, and stopped as blocked, so the revised Blind Vibe Coding EPUB was never sent. Now the lock is reported as a review, and a bare run tries each locked book again every hour for up to 72 hours, saying when the next try is, and submits it as soon as KDP allows. Control+C stops the waiting; configs\kdpSubmit.inix can change the hours, and --no-wait skips them once. The receipt notes when each lock was first met, and a lock older than 72 hours is reported as KDP most likely waiting on an email.
- **The Bookshelf reads In Review before Live.** A live book with an update pending shows both words; kdpBooks' shared reader took Live, and now logs the row's own words too.
- **A tutorial build stops waiting when nothing is left to speak.** DbDo's 11:41 cycle waited more than three hours for the voices, though by 12:57 every walk it needed was spoken. buildTutorials now tests the walks every five minutes while it waits, restoring from the tutorial cache, and leaves the line when all are current.
- **A cycle that stops at its first step says so.** build_release logged "steps passed before it:" with nothing after it; it now says the first step failed and names its log.
- **Doug Lee's scripted apps join the help guide generator.** Thirteen estates, from 3CX to Wireshark, are blocks in the app-help-guide skill's makeHarvester.py, replacing a one-off harvester written outside it. The skill now says so, and records what a browser road will need when one is built.

## 1.102.0 -- 2 November 2026

- **Spoken walks are kept in a cache.** buildTutorials now keeps every recording under %LOCALAPPDATA%\HomerDev\tutorialCache, named by its walk's fingerprint, which covers the walk's text and the voices. A recording that is missing or stale is copied back from the cache in seconds when the same walk was spoken before, instead of being spoken again. On 2 November each unzip of a DbDo.zip carrying old recordings cost about three hours of speech. Recordings unused for 90 days are removed.
- **A busy cycle keeps its lock.** build_release cleared any lock older than four hours, even when its holder was alive and still speaking tutorials, so two DbDo cycles ran at once and a third was refused. An old lock is now cleared only when the project's logs have been quiet for 30 minutes; a lock whose holder is gone is still cleared at once.
- **kdpSubmit version 46.** A tab is acted on only once KDP's address has stopped changing, so a late second Save and Continue that carries KDP past a tab no longer stops the run. And a title the Bookshelf page in view does not show is looked for on every page, through kdpBooks' shared reader, before its status is called unknown: Mastery in Popular Song, live with an update publishing, was not on the first page.

## 1.101.0 -- 2 November 2026

- **NVDA's own keys are in the key ownership data.** KeyOwnership.inix, which checkKeys reads, named JAWS's keys but none that NVDA takes without its NVDA key. From NVDA's user guide it now has the keypad keys of NVDA's desktop layout, Alt+Up and Down Arrow for sentences, and Alt+Control+Home for the first column. checkKeys now asks for five tests it did not: DbDo's Keypad Star, a right mouse click under both readers, and Next and Previous Sentence in EdSharp and HomerView, which share NVDA's sentence keys.
- **The Alternate Menu says how to find a command by any word.** Its tip now names Control+F, which shows only commands with that word in their name, keys or summary, as JAWS's Commands Search does.
- **Two conventions grow.** A command key is a rarely typed key that announces itself and types its own character when pressed twice; and an article that teaches keys ends with a short list of them, in the homer-docs skill.

## 1.100.0 -- 2 November 2026

- **The ReadMe opens with what HomerDev gives you,** in nine plain points: conversions, .inix, direct speech, dialog keys, the folder layout, app shapes, the installer, matching C# and Python, and the spoken tutorials.
- **Camel Type throughout the new screen reader code.** JAWS script and function names are lower camel case (passDbDoKey, nextDbDoRow), with one Var line per type; keys.py uses n, not f, for its real numbers; NVDA modules import in one line; Homer.Util's text statistics method is measureText, its result named textStatistics. The docs name the reader key JAWS, as Homer key names do, and their lists are alphabetical.

- **Conventions every Homer app's screen reader scripts share.** The key-handling reference adds them: keys in Common Keys, names prefixed by the app, JAWS+Q naming the scripts with the program's version, JAWS+F1 twice opening the guide, an Input Gestures category in NVDA with NVDA+Shift+V saying both versions, passing a key on when a script has nothing to do, a command key when commands outnumber free keys, and a caution about GetTickCount arithmetic. The JAWS and NVDA templates carry the entry points, and keys.py gains sayVersions.
- **A Credits section in the kit's guide** names, in one place, what Homer learned from QUILL and from Doug Lee's scripts and tools.

## 1.99.0 -- 2 November 2026

Lessons from the Quill family of accessible apps, whose guides, requirements and tutorials were studied for what fits Homer.

- **Homer.Util.measureText counts what a writer asks about.** Words, sentences, paragraphs and reading time, as Quill's Document Statistics reports, and the two measures Homer documents are held to: the Flesch-Kincaid reading grade and the sentences past 30 words, by the same rules as the books' build. EdSharp's Say Yield is the first user.
- **The tutorial skill takes three of Quill's tutorial patterns.** Task walks close with what you did not have to do, in two voices, after the recap; walk 0 says in one line that the walks teach the wants and F1 opens the full guide; walk 1 presents the keys that explain the keys as habits, the few things that make everything else easy.

## 1.98.0 -- 2 November 2026

- **JAWS scripts and NVDA add-ons are built, fingerprinted, installed and run the same way.** installScreenReaderSupport's PowerShell is one design for both readers, in four steps: discover every place the reader looks, fingerprint the shipped sources against each installed copy, install into every place found, and report how each reader picks the scripts up.
- **Every place the reader looks, without the reader running.** JAWS scripts went only into Settings\enu, and only for versions with user settings already; they now go into every language folder of every installed version, Settings\enu made for a version never started. The NVDA add-on went only into %APPDATA%\nvda, and failed when NVDA had never run; that folder is now made when NVDA is installed, and a running portable NVDA's userConfig is covered too.
- **One fingerprint for both.** JAWS compared the shipped sources with a record kept in %LOCALAPPDATA%\<App>\jawsScripts.inix, and NVDA compared versions. Both now compare the shipped sources with the installed copies themselves, file by file, so a copy that was changed or removed is seen as it is; the old record is removed at the next install.
- **packScreenReaderSupport packs both packages for an app's build,** sources only for JAWS, and for NVDA the add-on with the kit's keys.py copied in. DbDo's build calls it instead of a block of its own.

## 1.97.1 -- 2 November 2026

- **The installer notices an NVDA add-on whose code changed at the same version.** The finish page judged the add-on by manifest version alone, so an add-on with new code at the same version -- DbDo's, whose build copies the kit's keys.py in every time -- was offered as Reinstall, unmarked, and a stale add-on stayed installed. When the versions match, installScreenReaderSupport now compares the add-on's files with the installed ones, names and bytes, leaving out the Python caches NVDA writes, the same way it has always fingerprinted the JAWS sources. A difference is an Update, marked. The JAWS side needed no change: its fingerprint was already of the sources inside the zip, so repacking it on every build changes nothing.

## 1.97.0 -- 2 November 2026

- **One key-handling framework for every Homer app's screen reader scripts.** Each key has a way -- capture, pass quietly, pass then speak, speak then pass -- and a scope: everywhere, or only here with a stated fallback elsewhere. DbDo passes its grid's arrows quietly, only in the grid; HomerView captures its commands, only in its own browser. The homer-screen-reader skill's key-handling reference shows every combination in JAWS and NVDA.
- **The kit's exec\Python\keys.py is the NVDA half, shared code rather than copies.** passQuietly, passThenSpeak, speakThenPass, onlyHere, quietNextFocus and focusIsQuiet, and windowClassIs. Each app's build copies it into its add-on's homer package, as HomerView's already does with the kit's other modules, so DbDo's add-on and HomerView's run the same code. It sends a key by its six-pack name even when the number pad was pressed, the lesson DbDo's add-on learned. JAWS scripts, which use no Include, share the shapes in Templates\screenReader\jaws.

## 1.96.1 -- 2 November 2026

- **Five standard ways to handle a key, for JAWS and NVDA alike.** The homer-screen-reader skill's new references\key-handling.md shows each way in both languages: capture the key, pass it only in one control, pass it quietly, pass it then speak, or speak then pass it. The app speaks for itself through Say; a script only decides who gets the key. Templates\screenReader holds starting files for both readers, and the sources live in an app's scripts\jaws and scripts\nvda, packed by its build.
- **The key check accepts the number pad's navigation keys.** With NumLock off, number pad 1 to 9 are Home, the arrows and the page keys; Alt+Control with them is a navigation chord, allowed like Alt+Control with the arrows. DbDo's NVDA add-on binds them, and the check had reported each as a reserved desktop shortcut.
- **Say.sayNow is withdrawn.** It interrupted the screen reader from the app, a workaround for a missing script. The screen readers' own keyboard interrupt already cuts off speech when a key is pressed, and a quiet pass-through script keeps the reader from adding its own; DbDo's grid now works that way.

## 1.96.0 -- 2 November 2026

- **Say.sayNow speaks in place of what the reader was saying.** say() queues politely; sayNow flushes the screen reader's current speech first -- JAWS's SayString with flush, NVDA's cancelSpeech, the UIA notification for others -- so an app that moved the focus itself can say exactly what should be heard, with no JAWS or NVDA script. The Extra Speech gate still applies. DbDo's grid is the first user.

## 1.95.3 -- 1 November 2026

- **The tutorials' screen reader voice is a little slower,** to be easier to understand: its pace setting goes from 0.64 to 0.70, still faster than the narrator's 0.80 so the two stay apart. The Windows-voice and eSpeak fallbacks slow with it.
- **A change of voice respeaks the tutorials.** Whether a tutorial needed speaking again was decided by its text alone, so a slower voice would never have reached the tutorials already made. The voice settings are now part of each tutorial's fingerprint. The next build of each app speaks all its tutorials once more, which takes a while.

## 1.95.2 -- 1 November 2026

- **The key check reads navigation keys correctly.** It took the words "Alt+Control+Shift with an arrow" as a key named Shift, and Number Pad 5 as a letter key, so DbDo's push stopped on its own table keys. A modifier named in prose is skipped, and Number Pad 5 counts as a navigation key, as the arrows, Home, End, Page Up and Page Down already did. Every app's copy of check.py is the kit's.

## 1.95.1 -- 1 November 2026

- **A prompt's ampersand is a character.** The list Filter prompt said "with & or | or *", and its label took the ampersand as an access-key marker, so JAWS read "with  or" and "Alt+". Prompts now show their text as written.

## 1.95.0 -- 31 October 2026

- **One search syntax, Homer.Search, in Lbc.cs.** Every search that is not a regular expression reads a pattern the same way: a word anywhere, `*` and `?` as wildcards, `&` all, `|` any (with `&` read first), `!` not, and quotes for exact text. Searching a name, a wildcard term must match all of it (`*.md`); searching text, every term may match anywhere. HomerSearch.md describes it.
- **The kit's list dialogs use it** for Filter, Jump and Keywords; a line is a name, and a list's fuller item data is text. `keywordsMatch` calls it.
- **Why.** FileDir's folder filter took `|` but not `&`; the list filter matched anywhere where the folder filter matched whole names; `?` was promised and worked almost nowhere; any `|` silently overrode `&`; and an apostrophe could break a filter.

## 1.94.2 -- 30 October 2026

- **kdpSubmit keeps what it saw apart from why.** A setup page sent back to the Bookshelf was said to mean a review in progress, even when the Bookshelf did not show the title; then the cause is now said to be unknown (from ChatGPT's audit of the logs).
- **The plugin files carry the kit's version.** The 1.94.1 delivery carried 1.94.0 in plugin.json and marketplace.json; the build syncs them, but an unzip during a running build put the old numbers back, and the build rightly failed. The files now match the kit.

## 1.94.1 -- 30 October 2026

From an audit by another AI of twelve Homer repositories; each fix keeps the integrated design.

- **A converted file is finished, then swapped in.** Each way writes a staging file beside the target, with the target's extension, and is finished there; only a whole result replaces the target, through Util.replaceFileSafely in C# and one rename in Python. A failure while finishing used to leave a changed or partial file under the real name of a conversion that had failed.
- **A title comes from the name a file is made for.** intendFor tells documentTitle the final name of a staging file, following a chain, so neither the kit's staging name nor a caller's, such as BatCon's, becomes a document's title.
- **Workbooks are read in the workbook's own order.** Both languages follow xl/workbook.xml and its relationships to each sheet, where they took sheet1.xml or the first part name by sort. Every cell keeps its column, so a blank cell is not closed up; numbers and inline text are read. C# zipxml reads every sheet this way, where it read only the shared strings; and an empty cell written as `<c r="B1"/>` no longer swallows the next one.
- **An escaped pipe stays in its Markdown table cell,** in Table.cs and conversion.py, which split on every pipe; a round trip through Markdown is now exact. Python's sheet tables escape pipes too.
- **One Say a step.** A second Say after the reader's lines was neither spoken nor written into the transcript; the checker now refuses it, and eight steps of the kit's tutorials are split.
- **The book tools, from an audit of MyBooks.** kdpSubmit and kdpUpdate share one readiness check, kdpSubmit.auditProblem, which needs the audit's exact EPUB fingerprint; any changed file in a book's folder makes its EPUB stale. An upload is confirmed only by a success message that appears after it, naming its file when it names one. buildBooks publishes an EPUB only after every check passes, keeping a failed one as `<book>.rejected.epub`. Picture settings that differ from their defaults join the build fingerprint.
- **A field an upgrade added may follow marked.** The kit's Schema adds a field a newer template gained with ALTER TABLE, which can only put it at the end, after marked. The database check failed such a table, so a supported upgrade made a database the kit called broken. It is now a warning that names the field; anything else after marked still fails (from an audit by another AI).

## 1.94.0 -- 29 October 2026

- **Stored parts, in Util.cs and util.py.** A value built of parts -- DbDo's look and prime, made from a record's fields -- is stored with the parts joined by ASCII 31, the unit separator, which never occurs in real text, so the value always splits back into exact parts. Util.aPartsOf splits it, Util.sJoinParts joins it, Util.sScreenText shows it with a space and Util.sExportText writes it to a text export with a semicolon and a space. Speech says each part in its own call, Say.sayParts(Util.aPartsOf(sValue)), so the pause between calls marks each boundary with no punctuation word. A value with no separator passes through unchanged. Came from DbDo, which had its own copies; it now uses these.
- **Schema.cs and schema.py: upgrades without loss.** When a newer app installs a newer template that has gained a field, the person's own copy should gain the field too -- empty, at the end of the table -- without a record being added, changed or removed. Schema lists a table's fields (sColumnsSql, lParseColumns), finds the template's ordinary fields the copy lacks (lMissingColumns), writes the statement that adds each (sAddColumnSql), and writes the table's edited trigger again to watch the new fields (aEditedTriggerSql). The kit has no SQLite connection of its own, so it decides and writes the SQL and the app runs it on its connection -- DbDo through its driver, a Python app through sqlite3. Taking a template's records stays the person's choice, through the app's own merge. Came from DbDo's Update from Template, which now runs on it, and also runs by itself whenever DbDo opens a database it can edit.

## 1.93.9 -- 26 October 2026

From MyBooks' kdpSubmit run of 26 October: 8 of 20 books submitted, 3 rightly left while KDP reviewed an earlier submission, and 9 stopped on the Content tab.

- **Every accuracy box is marked** (kdpSubmit version 45). After a new upload KDP shows two "I confirm that my answers are accurate" boxes, and only the first was marked, so Save and Continue was refused with "Confirm your answers are accurate and check the box". confirmAnswers, written for this on 4 October, ticks every unmarked one, and had never been called; it now runs in the Content tab and again before Save and Continue there.
- **The keyboard focus stays in the page,** not Edge's address bar, where it sat through long waits; pressing F5 there reloaded KDP under the script.
- **A long upload is never silent:** a line every 30 seconds says the manuscript is still processing.
- **A window touched by hand is explained.** Pressing Save and Continue or F5 while the script works pulls the page out from under it; the run now says so plainly, notes the draft is saved, and asks the author, when Edge opens, to leave the window alone while a book runs.

## 1.93.8 -- 26 October 2026

From MyBooks' unattended kdpSubmit runs of 24 and 25 October: 0 of 21 books submitted.

- **Kept AI answers no longer stop the Content tab** (kdpSubmit version 44). Every answers file that keeps KDP's AI disclosure as it is -- used = Keep, the fourteen kdpSubmit made among them -- names no tools, and the Content tab's message, built even when nobody is asked, read the tools answer anyway: every book's run stopped there with KeyError 'tools', the draft untouched. Blind Vibe Coding, the only book submitted before, had full AI answers, so the keep path had never run.
- **A book that is not ready is neither listed nor submitted.** The run said so but did not check: it listed Legacy of Mazrui, whose pictures are still missing, and that book's own run went on to KDP's Content tab, since its EPUB was current and only a rebuild was checked. kdpSubmit now reads each book's audit (results\<book>-audit.md, "Ready to submit") when choosing books and again before opening KDP.
- **A silent Publish is checked on the Bookshelf.** When KDP's page shows neither acknowledgement nor error within two minutes, kdpSubmit reads the book's status on the Bookshelf: In Review or Publishing counts as submitted, anything else stays unknown. Blind Vibe Coding's run of 24 October uploaded its manuscript, pressed Publish and ended "outcome unknown" this way.

## 1.93.7 -- 25 October 2026

- **Target formats read "txt (plain text)",** extension first (the author's ruling): a list sorted by label then runs in extension order, so pressing t in BatCon's Target format list reaches txt. Conversion.targetLabel words every one -- in allTargets, which BatCon lists, and targetLabelsFor, which FileDir's conversion list uses -- keeping names' capitals ("docx (Word document)") and lowering only a generic first word ("txt (plain text)"). DbDo and EdSharp show no list of target formats.
- **An installer's long steps are never silent again.** The author noticed long stretches with nothing on the console. Tracing it: FinishPage.md asked only for a line before a long step ("Downloading Ollama ... takes a few minutes"), and under the console-versus-log rule every install script sent a long step's whole output to the log -- winget's installs and upgrades, ollama's pulls of several gigabytes, pip's installs -- so winget's and ollama's own progress, which used to reach the console, went to the log too, and after its first line the console said nothing for minutes. installCommon.cmd gains runLong: the console hears "Pandoc: still working, 2 min, 45%" first after 20 seconds and then every 30, while the log keeps the full output and a progress line each time. Its PowerShell sits at the end of installCommon.cmd, read from there, so every app that copies installCommon.cmd has it with no change to its build. Twenty long steps in sixteen install scripts use it; installWhisper's model download, a PowerShell loop of its own, does not yet. FinishPage.md gains the rule "Never silent during a long step."

## 1.93.6 -- 25 October 2026

- **The progress window keeps the focus.** It ran on the thread doing the work and was pumped only between steps, so during a long step it stopped answering Windows, which treated it as not responding: the author could not stay on its Status box, and the focus slipped between windows. LaunchProgress now runs its window on a thread of its own with its own message loop, passes every change across with BeginInvoke, and paces its speech under a lock shared by the two threads.
- **No "about" before a time:** "3 min left", not "about 3 min left" (the author's ruling); every estimate is understood to be rounded, and the word cost two syllables in every update. HomerScribe, which words its own estimates, follows: "12 min left".
- **checkDb requires every standard field, not only their order.** A table without url passed, since only the order of whichever of url, notes, tags, look, prime and marked a table had was checked; twenty-two DbDo template tables had no url, and Shift+U in RadioTrail said "no url field". A missing one now fails, except url in DbDo's own maps table, which by DbDo's conventions links two records and has none.

## 1.93.5 -- 25 October 2026

- **tidy clears extraneous kit files and folders, as it treats strays everywhere** (the author's request: "delete duplicates and move anything else to the notes subdirectory as usual"). Run in the kit, it now settles two places on each fixed drive. At the top of a drive holding the kit's marks, everything under the kit's own names; and any extra copy of the kit at a drive's top, a folder whose name begins HomerDev, such as HomerDev-main. In each, a file that is byte for byte the kit's, or that a git project on the drive vouches for, is deleted, and every other file is moved to the kit's notes folder, under a folder named for where it came from and keeping its path, so the drive is left clear and nothing is lost; emptied folders go. 1.93.4 left such files where they were. A copy that is a git repository of its own is left alone and named, since it may be a working clone. Tested: a proven file at a drive's top deleted and another moved to notes; an extra copy's two duplicates deleted, its own draft moved, and the folder gone; a cloned copy untouched.

## 1.93.4 -- 25 October 2026

- **check.py imports the newest kit's kind.py.** Its loadKind put the HomerDev variable's folder first, and that names the installed kit in Program Files, 1.77.6, whose kind.findKit took any folder with exec\CSharp\Lbc.cs for the kit. So every check of 25 October morning ran the old lookup, settled on the top of C:\, and could not find the skills' scripts there -- DbDo's checkDb and BatCon's checkLaunch "could not run", and both releases stopped -- although 1.93.3's lookup was right. Folders are now ranked as the build scripts, tidy and kind.findKit rank kits: a real kit before any copy, then the highest version, then a folder named HomerDev, then a git repository. The other scripts' loaders try their own refreshed copy first and were not affected.
- **tidy's drive-top cleanup knows more copies.** Its first run removed 42 files from C:\ and kept 41. Line endings hid some: the kit's repository stores text with a line feed alone, and a copy unarchived on Windows has CR LF, so each file's hash is now worked out both ways. And app zips had been unarchived there too, so every git project at the top of the drive -- 2htm, urlCheck and the rest -- now vouches for its own files, still only under the kit's names. Python's cache of a removed script goes with it. Tested: a CR LF copy of a kit file, an app's guide and a cache file were removed, and a file of the author's own was kept.

## 1.93.3 -- 25 October 2026

- **A tie goes to the real kit.** DbDo's check of 25 October still compared it with the kit copy at the top of C:\, because that copy came from a recent kit zip and its version equalled C:\HomerDev's, so the first found won. Of kits with equal versions, kind.findKit and buildBooks now take a folder named HomerDev, then one that is a git repository. 1.93.2's tidy removes the copy itself the first time the kit's build_release runs.

## 1.93.2 -- 25 October 2026

- **tidy removes a kit unarchived at the top of a drive** (the author's request, after unarchiving one into C:\ by accident). Run in the kit, as the kit's build_release runs it, tidy looks at the top of each fixed drive that holds the kit's marks, and removes a file only when its path is under a name the kit's RepoFiles.txt gives and its content is provably the kit's: byte for byte the kit's file, or a version once committed to the kit's git repository. Anything else is kept and named in the log, so a file of the author's that only shares a name stays; folders under those names go once empty; nothing outside them is looked at. Tested on a copy of the case: an exact copy, two old committed versions and an emptied folder were removed; a ReadMe of the author's own, a script of his in a kit folder and an unrelated folder were kept.

## 1.93.1 -- 25 October 2026

From DbDo's release of 24 October evening, stopped by three failures that came from two kit copies in the wrong places.

- **The newest kit found is the one the checks use.** kind.findKit, which every check uses to find the kit, took the first it met, and the top of C:\ holds a whole kit, HomerDev.cs and all, which the climb from an app's folder reaches before C:\HomerDev. Every check compared its app with that copy, and DbDo's could not find checkDb in it. Now every kit found -- above or beside the project, a HomerDev at a drive's top, the HomerDev variable -- is a candidate, and the highest version wins, as tidy and the build scripts already chose. buildBooks finds its kit the same way.
- **tidy restores a project's own file that a kit overwrote.** A kit unarchived into DbDo's folder left fifteen of its files there, which tidy rightly removed, and overwrote DbDo's ReadMe.md with the kit's, which tidy then removed too, as byte for byte the kit's; DbDo's installer could not be built without it. When the project's git history holds its own version of such a file, and that version is not the kit's, tidy now writes the project's version back instead of deleting it.

## 1.93.0 -- 25 October 2026

- **Records convert like any other type:** contact cards (.vcf), calendars (.ics, .vcs), playlists (.m3u, .m3u8, .pls, .xspf, .wpl, .asx), feed lists (.opml) and subtitles (.srt, .vtt), each to and from a table. A new engine, records, is one Python script both languages run, checked word for word by the build as the SQLite script is. The table is now the third hub, so each reaches every other type. From QUILL's playlist reader: a .m3u8 that is a streaming manifest is refused, not read as a playlist.
- **Audio and video were checked:** mp3, mp4, mkv, wav and the rest convert among themselves, to transcripts and from documents, as before; help\Conversions.md now lists them.
- **A new skill, homer-quality,** checks any document by extCheck's rules and the kit's finishing checks, with scripts\checkQuality.cmd, which lists what the kit would fix and what needs a person, through a copy so no file changes. The kit has twenty-three skills.
- **The skills were reviewed.** homer-convert described separate tools -- Pandoc, 2htm, inixVert -- and now describes the one Conversion every app shares, its hubs, PDF by Edge, SQLite, records and media, and the finishing step. homer-launch-dialog names its progress window and braille; homer-books names kdpSubmit's filling of missing metadata.
- **kdpSubmit fills missing metadata when it finds it** (version 42). A book KDP holds with no answers file gets one made from KDP's own record, keeping everything as KDP holds it but the manuscript; fourteen of 22 MyBooks books had none, so kdpSubmit had not followed them. kdpUpdate's receipts are adopted where kdpSubmit had none.
- **No MyBooks script asks anything or needs an argument** (kdpSubmit version 43, the author's ruling). kdpSubmit's question before submitting is gone: run bare, it builds what changed and submits every changed book, listing each with its reasons first. The pause after each book, which held an unattended run at its first book until Enter, now comes only with --inspect or --ask, and a browser holding the sign-in cookies is waited for, up to two minutes, rather than for a key. The other book scripts -- buildBooks, kdpBooks, kdpUpdate, kdpFetch, kdpReport -- never asked.
- **buildBooks fills a blank catalog field** -- ASIN, author or subtitle -- from KDP's record of the book, or from the KDP report's Bookshelf row, and writes it back into books.inix; Blind Vibe Coding's ASIN was blank.

## 1.92.6 -- 25 October 2026

From the builds of 24 October evening, whose checks each said they were built against the kit at C:\.

- **A kit is a folder with HomerDev.cs at its top,** in kind.py, which the checks use to find the kit, and in buildBooks. The kit's shared classes alone were taken for the kit, so the climb from an app's folder stopped at C:\, which holds kit files left by an unarchiving, before reaching C:\HomerDev. Every app's check then skipped four checks without failing, and DbDo's failed outright because checkDb could not be found there, which stopped its release. The build scripts already ask for HomerDev.cs (1.89.1); now the checks do too.
- **Edge's PDFs are tagged:** BatCon's acceptance PDF of 24 October, the first made by Edge since 1.92.5 stopped tidy from deleting the route table, carries a structure tree, its language, its title and bookmarks. 1.90.0 left that unconfirmed.

## 1.92.5 -- 25 October 2026

From BatCon's runtime log of 24 October, which showed its acceptance PDF made by Word although Edge comes first for a PDF.

- **tidy no longer deletes what a build puts in exec.** Its pass for stray kit files -- a file byte for byte the kit's at the same path, left by a kit unarchived into an app's folder -- deleted exec\conversions.inix, which every converting app's build copies from the kit, and would delete PdfPig's libraries the same way. BatCon then read the installed kit's 1.77.6 route table from Program Files, which has no Edge way to a PDF. A file directly in exec is never a stray now; exec\CSharp and other kit folders still are.
- **A way is judged by what each step is handed.** Whether a way could run was decided by asking each engine about the source file, so Word, in "pandoc:docx > officecom", was asked whether it opens Markdown, said no, and the way was skipped. Each step is now asked about the type the step before hands it.
- **A route table found away from the program is logged as a warning,** naming the folder and that it may be older than the program, so a stale table cannot again pass silently.

## 1.92.4 -- 24 October 2026

- **buildBooks checks more in a manuscript and reads one more kind of page.** From a run of the kit's newer rules over the 22 MyBooks manuscripts: vague link text, picture descriptions that are file names, begin "Photo of" or are too short, typed bullets, and bold paragraphs standing alone like headings, with labels, glossary terms and a title page's title left alone. Its column finder now finds a gutter under a centered heading, only at the middle of a page without a table or dot leaders; across both government documents that changes one page, the one it misread. The rules stamp is raised, so each book is judged again with its EPUB unchanged.
- **An EPUB's accessibility metadata claims alternative text only when every picture has some,** and otherwise says text alone is not enough, as buildBooks already did; 1.92.2 claimed it for any book with pictures.

## 1.92.3 -- 24 October 2026

Learnings from QUILL for All, Community Access's family of accessible apps, which turns each of its accessibility rules into a check the build runs.

- **What is spoken is also brailled.** Say flashes every message it speaks through NVDA on the braille display too, through NVDA's brailleMessage; through JAWS it calls JAWS's BrailleMessage function by the API's RunFunction, which is unconfirmed on every JAWS version, so a failure there is ignored and never stops the speech.
- **A build is asked to do its job.** QUILL's lesson: a library missing from its runtime left every installed copy opening Word files as plain text, while every build exited 0. BatCon's acceptance checks now convert its own guide to Word, EPUB and PDF with the built program.

## 1.92.2 -- 24 October 2026

Learnings from GLOW, the American Council of the Blind's Guided Layout & Output Workflow, whose 97 rules for Word, Excel, PowerPoint, Markdown, PDF and EPUB share their roots with extCheck's.

- **EPUB Accessibility 1.1 metadata** is added to every EPUB the kit makes that has none: access modes, sufficient access mode, features, hazards and a summary, each true of a book made from a document.
- **Faux headings in Word** are reported, FauxHeading, by GLOW's ten-signal score, less the three signals that need neighbouring paragraphs, with its threshold adjusted to match.
- **More than one H1 in Markdown** is reported, MultipleTopHeadings, in MarkdownCheck and the Python fallback.
- **PDF title and bookmarks** are checked with tags and language, in both languages.

## 1.92.1 -- 24 October 2026

- **extCheck's Word, Excel and PowerPoint rules are in the kit,** as OfficeCheck in Quality.cs, reading each file's XML rather than driving Office, with extCheck's rule names, wording and thresholds. Every Word, Excel and PowerPoint file the kit makes is now judged by them, as Markdown already was, through one door, QualityCheck. ColorUsedAlone and Word's own help text for a form field need Office and stay in extCheck for now. extCheck itself still uses Office for those files; moving it onto OfficeCheck waits until the two have been compared on the same files.
- The 1.92.0 build compiled the conversion classes with Quality.cs for the first time: the finishing code of 1.91.0 and 1.91.1 is sound.

## 1.92.0 -- 24 October 2026

- **An app's build uses the newest kit it finds.** Once the HomerDev variable was honoured (1.89.1), it named an installed kit in Program Files at 1.77.6, and BatCon's build stopped although C:\HomerDev held 1.91.0. Every build now considers the variable, C:\HomerDev and the folders above it, logs each kit it finds with its version, and uses the highest. Fixed in both build templates and in 2htm, BatCon, extCheck, HomerScribe, urlCheck and urlFido.
- **extCheck's Markdown rules live in the kit,** as MarkdownCheck in a new Quality.cs, moved word for word but for its two calls out. extCheck runs them from there, and Conversion runs them on every Markdown file it makes, finding them in the program at run time, so Quality.cs stands alone and an app without it still builds. The kit's check warns an app that compiles Conversion without Quality.
- **The conversion classes compile in the kit's build.** Nothing in the kit compiled Conversion.cs before: the C# 5 scan read it and the conversion test ran its Python twin. A compiler error in the shared C# now stops the kit's build instead of the next app's.
- **Every PDF made is checked for tags and a language,** from IsTagged in KeyLine: a structure tree, the marked-content flag and /Lang, reported as UntaggedPdf and MissingDocumentLanguage.

## 1.91.1 -- 24 October 2026

- **Workbooks laid out for reading, from xlFormat.vbs in KeyLine.** A workbook with no styles of its own -- one the kit's writer made -- gets columns as wide as their text up to 40 characters, longer text wrapped, a bold header row and every row set to the top. A formatted workbook is left alone. xlFormat deleted columns with blank headers; the kit keeps them and reports BlankOrGenericColumnHeader.
- **Word tables with header rows and header bookmarks, from docxIt in KeyLine.** A table whose first row is distinct text has it marked as the header row, its header-row style on, and a numbered ColumnTitle or Title bookmark for JAWS; docxIt's one ColumnTitle name for every table could hold only the last. A table without such a row is reported, TableMissingHeaderRow.
- Tested in Python: openpyxl and python-docx read the finished files, and finishing a file twice changes nothing the second time.

## 1.91.0 -- 24 October 2026

- **Every file a Homer app makes is finished for a screen reader, then checked.** Whatever engine wrote it, the kit opens it once more, in Conversion.cs and conversion.py alike, gives it a title, an author and a language where it has none, and logs what it cannot fix under extCheck's own rule names: a document without headings, a skipped heading level, a picture without alternative text, a slide without a title, merged cells. Markdown gets front matter; an EPUB gets a title from its first heading; Word's PDF export now asks for structure tags and heading bookmarks.
- **Header names in every workbook,** from the author's xlHeaders.vbs, now without Office and improved. JAWS and NVDA read column and row headers in a table whose top-left cell is named ColumnTitle, RowTitle or Title. The kit names every table region in every .xlsx it makes, recognizes a two-way table with an empty top-left corner (which xlHeaders missed), takes only text for headers, freezes the first table's headers, and names a lone default sheet for its file.
- **Databases in DbDo's form.** The sqlite engine makes a plural lower-case table with its singular id, added and edited, typed data fields, url, notes, tags, look, prime and marked, the edited and maps triggers, a unique prime index, and DbDo's lookups, maps and views. checkDb passes one with no warnings. checkDb now knows the irregular plurals the engine uses, so people has person_id.

## 1.90.0 -- 24 October 2026

- **Any two types convert, PDF included, with the same code in every app.** The author's rule: every Homer app converts between any pair of the types the kit knows, by their usual Windows extensions and .inix, with one shared conversion. The route table names 100 pairs; a pair it does not name, or whose every way fails, now goes in two of its own steps through Markdown, else a web page, in Conversion.cs and conversion.py alike. Of the 216 pairs from the 19 source types to BatCon's 12 targets, all but seven can be made; the seven are JSON to a table, EPUB or PowerPoint.
- **A PDF without Office.** A new engine, edge, has Microsoft Edge print a web page to a tagged PDF, headless and with a profile of its own. md2pdf and htm2pdf use it first; docx2pdf and odt2pdf keep Word first and use it when Word is missing. Every route that made a PDF used to need Office.
- **SQLite databases in and out.** A new engine, sqlite, makes a database of one table from a table, and turns a database into Markdown, each table under its heading. It is one Python script that both languages run, and the kit's build fails if the C# and Python copies ever differ. New routes: csv2db, inix2db, md2db, tsv2db, xlsx2db and db2md.
- **.htm, never .html, in Python too.** Python's typeOf now reads .html as .htm and .markdown as .md, as C# always did, so a Python app and a C# app take the same route for the same file. The four html2 sections, which could no longer be reached, are gone.
- **Every Homer app is held to the kit's conversion.** conversionsMoved now lists all eleven apps, so private conversion code fails any app's check rather than warning.
- **The kit's agent files have no byte order mark again,** and AGENTS.md counts 22 skills. The 1.89.1 build stopped on both.

## 1.89.1 -- 24 October 2026

- **The build scripts find the kit only where the kit is.** A new app's build climbed from its folder looking for any folder with exec\CSharp\Lbc.cs, and took C:\ itself for the kit when such a folder was there; BatCon's build then stopped with "kit 0.0.0 is older than 1.89.0". A kit is now a folder with HomerDev.cs at its top as well, C:\HomerDev is tried before any climbing, and the top of a drive is held as "C:" so no path doubles its backslash. Fixed in both build templates, build_APP_.cmd and build_APP_Py.cmd.
- **The HomerDev environment variable works.** Names in cmd ignore case, so the build's own `set "homerDev="` emptied it before it was read; it is now read first.

## 1.89.0 -- 23 October 2026

- **A field in a band is named again.** Lbc put a band field's label on the main stack, after the band, so the screen reader met the box with no name, then the band's button, then the stray label. That is why a launch app's Source paths box said nothing on Insert+Tab, its Browse button seemed to come first, and its Output directory box seemed to be missing. The label now goes into the band, just before its box, and the box is narrower so the row fits.
- **Bands wrap, and the dialog widens to fit them.** A band reads left to right; the dialog grows to its widest band, up to 900 pixels, and a wider band continues on the next line in the same order.
- **Help, F7 and Control+Home reach controls inside bands.** Three places still read only the top of the dialog.
- **One launch dialog for every launch app.** The new LaunchDialog class builds the source, output, operation and command bands, puts OK and Cancel alone at the bottom right, gives every standard control the same Alt letter in every app, presses OK with Control+Enter and Cancel with Escape from any control, and checks the version with F11 from anywhere. Its Help box says where the logs are, since logging is now automatic. Following Microsoft's dialog guidance, Help and Default settings sit in a band of their own rather than beside OK and Cancel. help\LaunchDialog.md explains each choice.
- **Every launch ends with one Results box,** LaunchDialog.showResults: titled with the app's name and Results, one focused OK button, and a long report cut to its first 15 lines with the rest in a file.
- **One progress window for every launch app,** LaunchProgress, from HomerScribe's rules, 2htm's and urlFido's windows and Microsoft's progress guidance: the title says "<App>, <status>"; a read-only Status box holds the focus; Cancel has no letter and Escape presses it; the status is spoken only while the app is the window in front, so work in another program is never talked over, and coming back speaks it once; the first three messages and every change of phase are spoken at once, later steps at most every five seconds with the newest winning; counts say work done, with the percentage done and, once it can be estimated honestly, the time left ("Budget.pdf, 2 of 5 done, 40%, about 3 min left"); the window has a real progress bar, as Microsoft asks, and the percentage is spoken too, because that is how a screen reader user receives a progress bar -- a deliberate, small departure from Microsoft's guidance, the author's ruling; times are said in HomerScribe's words, "11 min", now shared as LaunchProgress.spokenTime; every update pumps the message queue; every status is logged with whether it was spoken. The StatusBar-role labels it replaces were not reliably spoken.
- **Force replacements works one way in every launch app,** documented in LaunchDialog.md with why it sits first in the operation band: unchecked, a source whose result is there is skipped and kept, and the Results box says so with the kit's LaunchDialog.keptLine; checked, the work is redone and the old result kept aside until the new one is complete. Every app's tip is now the kit's LaunchDialog.forceTip.
- **Learnings from Microsoft's UWP guidelines** are in help\LaunchDialog.md.
- **A new skill, homer-launch-dialog,** with checkLaunch, which the kit's check runs on every app: a launch app fails when it does not use LaunchDialog, does not end with the Results box, or keeps a Guide button, a Log session checkbox, an Include subfolders checkbox or the old Browse source and Choose output captions; and when it does not use LaunchProgress, or still builds a StatusBar-role progress label.

## 1.88.7 -- 23 October 2026

- **Install with every default however it is typed.** An installer's default switch is now d, default or defaults, in any case, with or without leading slashes or hyphens: /default, -d, --default and plain default all work, where /d, --d and a bare word did not. The punctuation is stripped and the whole word compared, so none of Inno Setup's own switches, such as /dir=, can match.

## 1.88.6 -- 22 October 2026

- **The kit's Python starts no console windows.** Every tool conversion.py runs -- Pandoc, Whisper, ffmpeg, Tesseract, PowerShell -- now runs without one, so a windowed program converting through it, such as NVDA running HomerView, shows nothing over the user's work.
- **HomerView converts through the kit,** carrying conversion.py and conversions.inix in its add-on.

## 1.88.5 -- 22 October 2026

- **Two cycles of one project cannot corrupt each other's runner.** On 22 October a FileDir cycle spent over an hour speaking its tutorials; a second started beside it, and when the second failed it replaced build_release.bat under the first. Windows reads a running batch file a piece at a time, so the first went on from the middle of the new file: it ran its build again, wrote into the wrong log, and lost its timers -- the cause, too, of the earlier -33s and -36s step times. Now a cycle replaces build_release.bat, and removes the lock, only if it still holds the lock itself.
- **Unlock does not clear a cycle that is running.** build_release unlock clears a lock whose holder is gone; for a holder that is alive and older than the lock, it says a cycle is running and shows that cycle's latest log line, so a long step is seen to be working. build_release unlock force clears it regardless. A refusal shows the running cycle's latest line too.

## 1.88.4 -- 22 October 2026

- **The suite manifest lists DbDo's Count by Columns,** Alt+Shift+B, the first of the four DbDialog features accepted on 19 October.

## 1.88.3 -- 22 October 2026

- **The FruitBasket samples find the Build Tools' Roslyn.** Their compiler paths said Buildscripts for BuildTools, the remnant of a replace that turned Tools into scripts, so on a computer with only the Build Tools they fell back to the .NET Framework's C# 5 compiler. FileDir had the same fault, which is why it alone rejected ConversionPage.cs's newer syntax.
- **The kit's C# stays C# 5,** decided for the plan's Roslyn item and written in AGENTS.md: every build prefers Roslyn, and the kit's code still builds with the older compiler should a build fall back to it.

## 1.88.2 -- 22 October 2026

- **The PdfPig step runs the kit's own getPdfPig,** not the copy refreshed into an app's scripts: 2htm's and FileDir's builds refresh their kit scripts after compiling, so the step found nothing and stopped.
- **A cycle's step time is measured by PowerShell itself,** from a full timestamp, and both the stamp and the seconds go in the cycle log. Renaming the timers (1.87.6) did not cure the negative times: every step of a cycle still read -36s, so the values were not being renewed, and nothing showed why. A wrong time can now be traced; a time that cannot be measured says so.

## 1.88.1 -- 22 October 2026

- **getPdfPig keeps an app's own config.** -Base names a config the app authors (FileDir.exe.config): its settings are kept, and the binding redirects go into its runtime section; FileDir's build used to copy its config over the written one after compiling, which would have dropped PdfPig's redirects.
- **getPdfPig writes no redirect for a library without a strong name.** It wrote one for every library beside the program, and an unsigned one, such as FileDir's Ude or Tektosyne, would have given an empty public key token, a malformed config that can stop the program from starting.
- **2htm and FileDir read PDFs with the kit's PdfReader,** after BatCon proved the way on 22 October.

## 1.88.0 -- 22 October 2026

- **One PDF reader for every app: scripts\\getPdfPig.** PDFs were read two ways across the suite -- the kit's own PdfReader in bookFido and HomerScribe, PyMuPDF4LLM in the rest -- so a PDF could come out differently by app. getPdfPig, taken from HomerScribe where it was proven, fetches PdfPig 0.1.16 with every assembly its packages name into exec, and writes <App>.exe.config with the binding redirects they need; -App names the program, and packages unpack under work\\packages. BatCon is the first to use it, compiling ConversionPdf and PdfReader; DbDo, EdSharp, FileDir and 2htm follow once BatCon's build proves it.

## 1.87.7 -- 20 October 2026

- **KeyMap.bRunningCommand** is true while runCommand clicks a command's menu item for a key. An app whose menu items are its commands resets the press count to one on a click only when it is false, so a menu chosen by hand is one press while a routed key keeps its count of two or three. DbDo uses it as its Say keys move onto KeyMap.answer.

## 1.87.6 -- 20 October 2026

- **A cycle times its steps correctly.** build_release timed each step with variables named iStart and iEnd, in the same environment as the build it calls, and something the build runs set one of them, so DbDo's 50-minute build was logged as -33s. The runner's timers now have names of their own.

## 1.87.5 -- 20 October 2026

- **Every converting app compiles the whole conversion bundle:** Conversion with ConversionMedia, ConversionPage, Media, Table and Voice. EdSharp, bookFido and 2htm gain the media half, so a recording becomes a transcript and a document becomes speech in them as in every app. check.py's conversion check now fails an app whose build compiles Conversion without the rest of the bundle, and names what is missing; all six converting apps pass. The manifest lists all six as moved onto the kit's Conversion, 2htm, BatCon and bookFido among them.

## 1.87.4 -- 20 October 2026

- **2htm is a face over Conversion.convert,** the third and last step of its move onto the kit: its 3,338 lines of its own converters are retired into its notes\\retired, and Markdig is no longer fetched. Comma and tab separated tables reach a web page without Pandoc, through the table as Markdown and the markdown engine, as 2htm always did.

## 1.87.3 -- 20 October 2026

- **ConversionPage.cs is C# 5,** so DbDo, EdSharp and FileDir, which compile with the .NET Framework's own compiler, build again. Moved from 2htm, it used out var, patterns such as `is bool b`, the discard `out _` and expression-bodied members, which that compiler rejects; BatCon and bookFido, compiled with Roslyn, had accepted them. Each is rewritten with the same logic.
- **The kit's build checks that its C# is C# 5:** a scan of exec\\CSharp, comments and strings set aside, fails the build on any C# 6 or 7 form and names the file, since the kit's own Roslyn compile cannot notice what the older compiler rejects.
- **Python's table engine writes documents as C# does,** Word, web page, OpenDocument, rich text and EPUB, through Markdown and Pandoc; a new inix2txt route takes an inix table to text. The conversion test's sample table gains the marker row its workbook sample already had. Six table routes failed the test on the author's computer; all 54 routes this computer can test pass.

## 1.87.2 -- 20 October 2026

- **The convention-walking-guide skill learns from the host's own walkthrough.** The NFB of Virginia's own handout for its 2026 hotel, written by members who walked it, knew what the skill's map-based example did not: where the carpet starts and ends, that a key card calls the elevators, the building's one-floor shape, a central intersection described right, left and straight, doors by their order, steps and surface at relief, and volunteers as talking signs -- in 800 words. A new section tells the skill to ask for such a handout early, prefer it for route order and procedure, and adopt its strengths within a tasks-first guide; the template opens with the basics and names people who help; the handout is a method example; and the NFB example's worksheet lists the facts for its next revision.

## 1.87.1 -- 20 October 2026

- **Every web page the kit makes is in the Homer page form,** 2htm's: a page made by Pandoc, the markdown engine or any other way is finished with the base stylesheet, one H1, main labelled by it, headings moved under it, and images inlined or removed (images on the web are removed, as 2htm always has, so a page stands alone). The body's first H1 becomes the title first, so a Pandoc page titled by its file name still reads H1 the real title. In C# and Python alike; every converting app (BatCon, bookFido, DbDo, EdSharp, FileDir) now compiles ConversionPage.cs, so the same conversion makes the same page in every app.
- **Python has the page and json engines,** ported line for line. Tested here: Markdown through Pandoc came out with one H1, the real title, French kept; JSON became nested lists; a messy page lost its script, style, comment and web image, its German kept.

## 1.87.0 -- 20 October 2026

- **2htm's page form joins the kit,** the first step of 2htm becoming a face over Conversion.convert. ConversionPage.cs holds 2htm's page writer (the base stylesheet, a head with title and language, main labelled by the title, headings shifted under one H1, images inlined or removed, tables with headers), its clean-up of an existing web page, and its JSON converter, as two engines: page (htm to htm or txt) and json (json to htm or txt). An app that compiles the file has them; BatCon does from now on.
- **Routes 2htm needed:** htm2htm, json2htm and json2txt are new; text, OpenDocument, PowerPoint and Excel reach a web page without Pandoc through the markdown engine, a web page reaches text through the page engine, and Markdown reaches text by a copy.

## 1.86.0 -- 20 October 2026

- **Python converts as C# does.** conversion.py gains the table engine, reading and writing comma separated, tab separated, inix, Markdown tables and Excel workbooks in the same layouts as Table.cs, with the same formula guard and every workbook value kept as text; and the media half, with the same tools called the same way: Whisper for transcripts, HomerScribe for described video, Windows' own speech synthesis (through PowerShell) for audio and video from documents, and ffmpeg between media. canConvert answers for both halves. Tested here: a CSV with leading zeros, formula-like text and accented letters went to a workbook and back, to inix, Markdown and tab separated, and openpyxl read the workbook exactly; WAV became MP3 by ffmpeg; a missing Whisper was reported by name.
- **A missing tool is named.** A program the converter cannot start, or one that runs too long, is reported in words, not as Python's own error.

## 1.85.2 -- 20 October 2026

- **A video becomes a described document.** When HomerScribe is installed, the kit asks it for both halves of a video -- what is said and what can be seen -- and makes them one document, with headings for each, in any document format. HomerScribe is the kit's engine for description as Pandoc and Office are for documents, so the suite keeps one technique for it, in one program, rather than a copy here. Without HomerScribe, a video gets its transcript alone, and the log says why. A context file named after the video, beside it, still tells HomerScribe what it is watching.
- **Paths.homerProgram** finds another Homer app's program; SuiteCommands.homerProgram calls it, so media conversion can find HomerScribe without the window frame.

## 1.85.1 -- 20 October 2026

- **The kit build proves the app template.** It makes a throwaway app with newHomerApp in the temporary folder and compiles it as a new app's build would: its source, a Version.cs like the build's, and the kit modules the build template names. A template that would not compile now fails the kit's build, before anyone makes an app from it. It runs only when the template, newHomerApp or one of those modules has changed. BatCon, the first app made from the template in weeks, showed why: each of its first builds found one more thing the template had wrong.

## 1.85.0 -- 20 October 2026

- **/default installs as Enter on every screen would, with nothing to press,** in every Homer installer: `/default`, `/defaults`, `-d` or `--default`, in any case. Setup started with screens starts itself again silently with the same switches -- a progress window, every default taken, each default-marked finish-page entry run, the Results box logged -- closing a running copy of the program first, which is the likeliest reason the first such restart failed on DbDo on 13 October. The second copy writes its own log in %TEMP%, named in the first's. In HomerComponents.iss, so every installer gains it at its next build. FinishPage.md says how.
- **Correction:** the kit build does not compile an app made by newHomerApp; the logs that suggested it came from a test outside the build. A build self-test that does is queued.

## 1.84.1 -- 20 October 2026

- **The app template's dialog is 2htm's and extCheck's,** the pattern of every Homer launchpad app, after the author's audit found BatCon had drifted from it by following the template. Source files and Output directory share a band with Browse source and Choose output; a separator; the app's own options; Force replacements, View output, Log session and Use configuration; then OK, Guide, Default settings and Cancel, with Lbc's Help and its version check, and F11. Source files starts at Documents, and Output directory follows the source until the user chooses another. Settings are kept only when Use configuration is checked at OK. The AI note now says to convert only through Conversion.convert, and gives Camel Type's c_ prefix for constants, which it had denied.
- **A new app's build no longer stops on its tutorial fingerprints.** buildTutorials writes <walk>.sha256 beside each mp3 to know whether a walk changed; the build's check that every help file is installed now leaves those out. BatCon's first build that spoke its walks stopped on all ten.

## 1.84.0 -- 20 October 2026

- **Speech becomes text, and text becomes speech, through the one conversion technique.** An audio or video file converts to a transcript as plain text, Markdown, a web page, Word, PDF, OpenDocument, rich text, EPUB or Word 97: ffmpeg takes the sound, Whisper transcribes it on this computer (Voice.transcribe), and the route table takes the Markdown to the target. A document converts to MP3, M4A, WAV, Ogg, FLAC or Opus by Windows' speech synthesis and ffmpeg, or to MP4, Matroska, WebM or QuickTime video, the speech over a plain black picture. Describing what a video shows is still HomerScribe's own, to move into the kit next.
- **Conversion.canConvert** answers for the route table and the media half together, and **allTargets** now lists the media formats too, so a picker or a batch sees everything the kit can make.
- **An app that compiles ConversionMedia compiles Voice.cs too;** DbDo's and FileDir's builds do. Speech synthesis is reached by reflection, so no build needs a new reference.

## 1.83.0 -- 20 October 2026

- **Conversion.allTargets lists every type the kit can make,** with its readable name, alphabetically by name, for a picker that offers every target before any source is known. BatCon's Target format is filled from it, and asks hasRoute for each file at run time.

## 1.82.2 -- 20 October 2026

- **A new app's build stops when its tutorials cannot be spoken,** as DbDo's always has. The build template only said "Not every tutorial could be spoken" and went on, so BatCon's first release went out without its tutorials while the cycle reported that every step had passed. Now the build names the checker's log and stops before the installer.

## 1.82.1 -- 20 October 2026

- **Python converts as C# does, for web pages.** conversion.py has the markdown engine too, ported line for line from Conversion.cs, so a Python app without Pandoc also makes a web page from Markdown or a PDF. Tested on Markdown like PdfReader's: its page matches Pandoc's in structure, and adds a main landmark, column headers in tables, and the title from the first heading.

## 1.82.0 -- 20 October 2026

- **A new app's first push makes its repository.** A new kit script, createRepo, runs the app's own create<App>Repo.cmd, or first writes one from the kit's Templates\create_APP_Repo.cmd and .ps1, with the app's name in place, as newHomerApp does. Those templates stay local-only, by the author's rule, so createRepo holds no account details; where they are absent it says so and stops. push calls createRepo by itself when a folder is not yet a repository, so a new app's first build_release goes all the way through. BatCon, made from a zip rather than newHomerApp, showed the gap: its push could only say to run a script it did not have.
- **The app templates take createRepo with the other kit scripts,** and list the generated create<App>Repo.cmd and .ps1 as local files, never pushed.

## 1.81.1 -- 20 October 2026

- **A new app's installer ships its tutorial walks.** The installer template shipped the help pages, the spoken tutorials and their feed, but not the Tutorial_*.inix walks themselves, so the build's check that every app file is installed stopped BatCon's first build on all ten. FileDir already shipped them; the template now does too.

## 1.81.0 -- 20 October 2026

- **A PDF becomes a web page without Pandoc.** A new engine, markdown, writes the Markdown the kit makes as an accessible page: headings, paragraphs, lists, tables, quotes, code, links, images with their alt text, and the language and title from front matter, inside main. It is the second way for md2htm and pdf2htm, after Pandoc, so a computer with Pandoc keeps Pandoc's page. It let bookFido move its companion PDFs onto the kit's one conversion technique without needing Pandoc on every computer.
- **A PDF's language travels with its Markdown.** PdfReader.toFile writes it as front matter, which Pandoc and the markdown engine both put on the page, so a screen reader picks the right voice.

## 1.80.3 -- 19 October 2026

- **A new app's first build keeps its version.** Before any release there is no tag, and cmd turns a substitution on an undefined variable into literal text, so the build template set the version to "v=" and the compiler refused "v=.0.1" (the first BatCon's build). The template now strips the v only from a tag that exists and ignores a tag that is not a version number; DbDo's and EdSharp's builds carry the same fix.

## 1.80.2 -- 19 October 2026

- **One conversion technique, in every app.** Conversion had three entry points that did different things: convert used the route table alone (DbDo, EdSharp), convertAny tried media, then the table, then text through Pandoc (FileDir), and convertFile was Pandoc alone (BatCon's first build, a mistake the 1.80.0 documents repeated). Now convert does the whole sequence, and convertAny and convertFile are the same function under older names. AGENTS.md states the rule: an app converts only through the kit, and a missing or poor conversion is fixed in the kit.

## 1.80.1 -- 19 October 2026

Found while making BatCon with newHomerApp, the way the kit now tells every agent to.

- **A picker lists every format a file converts to.** Conversion.targetsFor gave only a fixed menu per kind of file, so routes in conversions.inix such as inix2xlsx and md2pptx never appeared; ChatGPT's BatCon read the table itself because of it. The menu still comes first, in FileDir's order; every other route for the file's type follows, by the kit's name for that type.
- **The app templates do what homer-new-app says.** _APP_.cs starts the log, Paths and Elevate first, keeps its settings through Paths, and reads switches through the new Util.switchName, documented as /switch; the acceptance checks use /help and /source. newHomerApp sets kitNeeded to the kit it was made from, not a version weeks old, and its closing hint names runJob().
- **A new app's build and installer agree.** The build template copies the scripts its installer runs (installCommon, installOllama, installScreenReaderSupport), and an app that compiles Conversion gets exec\conversions.inix copied by its build and shipped by its installer. A stray bare line feed in the installer template is gone.
- **Util.switchName** gives a switch's name in lowercase whatever its prefix, /, - or --, so every app follows the one convention through one copy.

## 1.80.0 -- 19 October 2026

Learned from BatCon, an app another AI (ChatGPT) built from the kit's documents alone. It did much right, and showed where the kit did not describe itself.

- **The kit says its most important rules first.** AGENTS.md opens with them: use the kit and never copy it; change the kit itself and deliver HomerDev.zip when it lacks something; read homer-new-app to make an app; ask whether the kit already does a thing before writing it; no new top-level folders; one switch convention. A stray carriage return in it is gone.
- **homer-new-app covers working without the kit on the machine,** listing what newHomerApp would have written, and gives the kit's answer to common needs: the format list, conversion, settings, dialogs, speech, the log, updates and the suite's shared commands.
- **Conversion.cs names the functions a dialog or a batch should call,** such as targetLabelsFor for a format picker. BatCon had parsed conversions.inix itself, for want of that list.
- **The shared check fails a project that copies the kit, or cannot find it** (the new kituse check). BatCon's copy had made five comparison checks skip unseen. A declared folder outside the Homer tree is now a warning rather than a quiet pass.
- **One command-line switch convention,** in homer-code: lowercase words documented as /switch, with /, - and -- all accepted in any case.
- **From BatCon's own kit changes, reviewed and adopted:** Table writes .xlsx, a minimal workbook keeping every value as text (it replaces an earlier file rather than failing); nine table routes among CSV, inix, Markdown, TSV and XLSX; and every text conversion ends in the Homer encoding, UTF-8 with a byte order mark and CRLF, in C# and Python alike. The new table routes are C# only for now, since Python has no table engine yet; its conversion test reports them as not tested.

## 1.79.2 -- 19 October 2026

- **Installer scripts write one log per run.** finish.cmd, installScreenReaderSupport.cmd and the installModels.cmd template appended every install to one <App>_setup.log; each now writes <App>-<script>-<yyyymmdd-hhmmss>.log, as installCommon.cmd and help\Logging.md already had it, so the logs folder sorts by time and zips whole.

## 1.79.1 -- 19 October 2026

- **Old PowerPoint and Excel files convert to Markdown and web pages:** ppt2md, ppt2htm, xls2md and xls2htm. Office makes the newer format, its last resort, then the kit reads that as its .pptx or .xlsx route does. They let EdSharp retire its last private converters.

## 1.79.0 -- 19 October 2026

- **One Homer app can hand a file to another.** SuiteCommands.homerProgram finds another Homer app's program, under its Program Files folder or in Windows' App Paths, and openInHomerApp starts it on a path; each app is a single instance, so a running copy is handed the path. When the app is not installed, a message says so and points to the HomerDev dialog. FileDir's Open in DbDo and DbDo's Show in FileDir use it, both on Control+Shift+Backslash.

## 1.78.2 -- 19 October 2026

- **An installer knows EPUBCheck's version.** It is a .jar, which cannot answer --version, so every install said "its version could not be read". HomerComponents now reads a version.txt beside a component's file first, which EPUBCheck's install script already writes, and asks only a program (.exe or .cmd) for --version.

## 1.78.1 -- 19 October 2026

- **The shared check catches an install script that can leave a console waiting.** A finish-page entry that runs an install script must pass noPause (or, for installJawsScripts, -bQuiet) and must not use nowait. Inno runs these entries after the wizard has closed, so a script that pauses at its end leaves a console waiting for a key with nothing behind it. DbDo's Ollama and model entries did exactly that.

## 1.78.0 -- 19 October 2026

- **A new skill, convention-walking-guide,** researches and writes a walking guide to a convention's hotel for blind white cane and guide dog users, with a separate organizer worksheet. It was developed with ChatGPT on two 2026 Virginia state conventions, whose guides and worksheets are its worked examples. Every main section of a guide is a task a traveler sets out to do; a sort by place is allowed only in an appendix that links back to the tasks.
- **The HomerDev dialog lists every Homer project.** Run setup installs or updates the one you are on from its newest release on GitHub, and Download saves its installer in your Downloads folder. The download runs in the background, so the dialog keeps answering, and the list comes from the new data\Projects.inix.
- **The skills list is complete:** convention-database and readable-text were missing from the skills ReadMe.

## 1.77.7 -- 19 October 2026

- **An installer says "current" when winget says so.** winget's list fills its Available column only when an upgrade exists, so a component it lists with that column empty is the newest it knows. HomerComponents.iss logged each such component as "no newer version could be looked up": 17 of 19 in Jamal's setup log of 19 October, though ImageMagick, offered as an Update the day before, showed the comparison works. They are now logged "found, current (version is the newest)". The boxes were already right: Reinstall, unmarked.

## 1.77.6 -- 19 October 2026

- **FileDir's suite names and keys are recorded as done** in the manifest: 51 entries, from Tag to Mark and Regular Expression to Regex, to the clipboard family, Edit Settings and Edit Settings File. Its F6 family, Play Tutorials and Open in DbDo are still to come.

## 1.77.5 -- 19 October 2026

- **PDFs keep their links, form answers and drop caps,** learned from FRAME PDF Studio (help\Conversions.md says what was taken and what was not). PdfReader makes a PDF's web and mail links into Markdown links on their words, lists a fillable form's fields with their values, and joins a large first letter back to its word instead of making it a heading. HomerScribe and Conversion's pdfstructure and ocr routes get all three; rebuild HomerScribe to take them up.

## 1.77.4 -- 19 October 2026

- **A command whose name ends in Properties is not echoed,** since its window names itself, as Alt+Enter's does throughout Windows. This closes the Window group's gap that DbDo's Table Properties showed.
- **The CommandEcho review is decided,** in help\CommandEcho.md: DbDo's copy commands and Delete Record tell you themselves, so they are Result; Table Properties is Window.

## 1.77.3 -- 19 October 2026

- **The build says when it starts packing HomerDev_setup.exe.** That last step runs quietly for minutes, and the console looked stuck after "Built exec\HomerDev.exe". It now says what it is doing, and that an app's build can start.

## 1.77.2 -- 19 October 2026

- **Python finds the same Pandoc as C#.** conversion.py asked the PATH first and could pick an old Pandoc (2.19.2 in c:\bin on Jamal's computer) over the machine-wide 3.12.1 that Conversion.cs uses. Both now look in the machine-wide folder first, then the PATH.
- **DbDo's suite commands are recorded as done** in the manifest: the clipboard family, Copy Log, Say Time, Say Path, Play Tutorials on Alt+F12, Export Data on Alt+Shift+X, the url and Go to names, and the second keys for Say Yield and Open Command Prompt.

## 1.77.1 -- 19 October 2026

- **DbDo converts through the kit.** It compiles Conversion.cs, ConversionMedia.cs and Table.cs and ships conversions.inix, and the shared check now fails it, as it does EdSharp and FileDir, on any private conversion code.
- **A tutorial build no longer hangs joining its pieces.** EdSharp's build of 18 October stopped for good after speaking a walk's 128 pieces, in the ffmpeg run that joins them into the mp3. Without -nostdin, ffmpeg watches its standard input for a keypress, and run from a script with no input given it can wait there forever. Every ffmpeg run in buildTutorials now passes -nostdin, and the log says when the join starts.

## 1.77.0 -- 19 October 2026

- **Every pending key decision is settled,** by best judgment under the Homer rules, in help\KeyDecisions.md: what was weighed, why each choice won, and how to take each one back. The suite manifest records each decision, with the key it replaced.
- **Web pages written by the kit carry math as MathML,** which screen readers read as math. A page without math is unchanged.
- **Proposed for DbDo and FileDir, to match EdSharp:** Play Tutorials on Alt+F12; and in FileDir, Extra Speech Log on Alt+Shift+F12, Edit Settings File on Alt+Shift+F2, and Tile Vertical on Shift+F11.

## 1.76.1 -- 19 October 2026

- **Text from Word is read correctly.** The new .doc routes were made, but reading them back failed: Word writes its text as UTF-16 from some documents and in the Windows code page from others, and the readers expected UTF-8. Word's text is now decoded by its byte order mark, then UTF-8, then the code page, and rewritten as UTF-8 with a byte order mark, in C# and Python alike. The conversion test, which failed five .doc routes on this, found it.

## 1.76.0 -- 19 October 2026

- **EdSharp converts through the kit.** It now compiles Conversion.cs and Table.cs and ships conversions.inix, and the shared check fails it, as it does FileDir, on any private conversion code.
- **Word's 1997 .doc format can be written,** as well as .rtf and .odt, by the officecom engine in C# and Python, and plain text can be opened by Word. New routes txt2doc, htm2doc, md2doc, rtf2doc, odt2doc and docx2doc serve an editor's Export. Only Word can write a .doc file, so each is Office alone, the last resort.
- **Office used for something other than converting can be marked.** A line ending in "// homer: not a conversion -- <why>" is logged with its reason by the shared check and not counted. EdSharp marks the two lines that start Word for its optional Word spelling, thesaurus and mail.

## 1.75.0 -- 19 October 2026

- **HomerScribe's PDF reader is now the kit's.** The new PdfReader.cs is the reader from HomerScribe's PdfRead.cs and the PDF half of HomerScribe.cs, moved whole into one shared class. It reads the PDF's own tags where they carry the document, otherwise the text layer in reading order with headings from type sizes, and reads scanned pages with Tesseract above a confidence floor. A picture model for pages and descriptions of figures are optional, supplied by the app. HomerScribe calls it, and so can any app.
- **It is Conversion's pdfstructure and ocr engine.** An app that compiles PdfReader.cs and the new ConversionPdf.cs, with PdfPig, gets it for pdf2md, pdf2docx and pdf2htm, and gets OCR in C# for the first time. An app that does not still uses pymupdf4llm, so nothing breaks.
- **Scanned documents get a second chance.** pdf2docx and pdf2htm now try OCR before Office. pdfstructure fails on a document of scans, so the OCR way is tried rather than an almost empty result.
- **Two faults fixed on the way.** The Markdown written was the version before its heading levels were closed; only the screen reader review saw the corrected one. Now the closed version is written. And a document read from its own tags no longer says its headings were worked out from the layout.

## 1.74.1 -- 19 October 2026

- **Command names are spoken if and only if they help.** The new KeyMap.shouldEcho decides, so every Homer app decides alike. A command that opens a dialog, opens a window that names itself, moves the focus, or speaks its own answer or state does not say its name. Every other command, such as Clear Filter, says its name at once, before its work. The kit's frame follows the rule; a frame command that speaks its own result, such as Clear Clipboard, carries bNoEcho. DbDo's Command Echo Toggle is retired.
- **help\\CommandEcho.md** lists where every menu command of DbDo, EdSharp, FileDir and the frame falls, for review.
- **Freed and restored keys in the manifest:** DbDo's Read Only Toggle takes Control+Shift+Z and its Say Status gains Alt+Z; FileDir's Zip then Delete has Control+Z again. Each is a recorded exception, since neither app has Undo or Redo there.

## 1.74.0 -- 19 October 2026

- **One copy of every file conversion.** The new Conversion.cs is the C# side of the kit's conversion code, which every app is to use. It began as FileDir's own Convert.cs, moved here and renamed so it cannot hide .NET's System.Convert. Table.cs moved with it and now reads .xlsx with .NET's own zip support. ConversionMedia.cs holds the audio, video and picture conversions, for apps that compile Media.cs.
- **Conversions are named source2target.** The routing table, exec\\conversions.inix, now has one section per conversion, such as pdf2txt or pdf2docx, each listing its ways best first with a note on why. Python's conversion.py and C#'s Conversion.cs read the same file.
- **Both the source and the target decide.** pdf2txt reads only the text layer, through PdfPig in-process when it is beside the program, else PyMuPDF's plain text. pdf2docx works out the structure first. A quick read never uses OCR.
- **New internal readers need no program at all:** docx2txt and odt2txt read the XML inside the file, and xlsx goes through the Table class.
- **Office is the last resort, and says so.** When a conversion needs Microsoft Office and it is missing, an Alert box explains it once per session and names the free way around it. A console program gets the same words as an error instead.
- **Every conversion is timed.** The log names the route and the milliseconds it took, so the order of the ways can be tuned from measurements.
- **The shared check has a conversion step.** It counts an app's private conversion code: its own Pandoc finder, a 2htm call, an Office COM object or pymupdf4llm. Apps listed as moved fail on it; FileDir is the first. The others are warned until they move.
- **Files are recognized by their bytes as well as their extension.** Conversion.recognize and Conversion.describe tell text from binary by magic numbers, byte order marks and zero bytes, and name the encoding through Ude when Ude.dll is beside the program. A .inix, a .m3u, or a file with an extension nobody listed is read as text when its bytes are text.
- **help\\Conversions.md** records the review of every app's conversions and the best engine for each.

- **The suite's shared commands are one piece of code.** The new SuiteCommands class in Mdi.cs holds Say Clipboard, Say Time, Copy Log, Save, Append and Clear Clipboard, and the Help openers for the guide, History, ReadMe and Hotkeys. The frame calls it, and so do EdSharp and FileDir from frames of their own, so the words and behavior match in every app.
- **The best of each app went in.**
  - Say Clipboard says how many files are copied and names them, as FileDir did.
  - Copy Log puts the log on the clipboard both as a file and as its path, as EdSharp and FileDir did.
- **The suite check holds apps to it.** A manifest command can carry a `shared=` line naming its SuiteCommands method. checkKeys fails when the method is missing, and, on an app's push, when the app's code does not call it. The shared check now passes the project folder for this. Ten commands in EdSharp and FileDir are marked so far.
- **A menu choice is always a first press.** A Say command picked from a menu no longer spells because the same key was pressed a moment before.
- **The kit's own program speaks to NVDA.** HomerDev's log said the NVDA controller client was missing. The kit now carries NV Access's 64-bit nvdaControllerClient.dll in exec, beside HomerDev.exe, and an app's build can copy it from there, as FileDir's now does.
- **Two documents corrected.** The suite contract and the framework guide both gave Alt+Shift+Apostrophe for Append Clipboard as well as Clear Clipboard. Append Clipboard is Control+Shift+Apostrophe, as the code always had it.

## 1.73.8 -- 19 October 2026

- **Repeat presses follow NVDA: one, two or three.** A Say command speaks its answer on one press, spells it on a quick second press, and shows it in a read-only window on a third. NVDA's Report Current Line spells on two presses and spells phonetically on three, and its Read Window Title copies on three. So EdSharp's and HomerView's spelling on a second press and DbDo's review window are both kept. The window lets the screen reader spell phonetically and copy.
- **Lbc's text-box keys belong to the text box in every MDI window.** In a text box that is not the app's editor, the keys Lbc's text boxes answer go to the control rather than to a frame command, so an Lbc field behaves as it does in an Lbc dialog. The keys are copy and cut the line, Alt+C and Alt+X to append, delete the line, the F8 family, Alt+Y, Alt+Apostrophe, Shift+F1, and the multi-line commands. KeyMap.cs lists Lbc's text, list and dialog keys in one place.
- **The fruit baskets add on Alt+Shift+A.** Control+Shift+A is Lbc's unselect in a text box, so it no longer reached Add Fruit from the fruit field. The starters' Add Item moved too. Enter still adds.
- **The suite contract records the principles and judgments of 19 October:** functionality is never lost to a key change, agreed changes are carried out, Lbc's patterns hold in the framework, Control+PageUp and PageDown have a purpose of their own or none, and one name, key and description means one piece of code. Each pending decision is settled there, with its stage.
- **FileDir's zip commands keep keys** in the manifest: Zip then Delete on Control+Shift+Delete, and Zip List keeping Control+Shift+Z as a recorded exception.

## 1.73.7 -- 18 October 2026

- **The suite check really runs in every app's push.** It found the kit through the kind.py already loaded, which can be the installed kit's in Program Files, older than the development kit and without checkKeys.py, so DbDo's, EdSharp's and FileDir's pushes all reported "the kit's checkKeys.py was not found" and skipped it. It now finds the kit with kind.findKit, which prefers the development kit, as tidy already did.
- **A top-level folder outside the Homer tree goes to notes, by tidy.** EdSharp's push stopped on a folder named "l;ogs", most likely "logs" mistyped. Tidy now applies check's own layout rule: a folder at the top that is neither standard for the project's kind, declared in RepoFiles.txt or LocalFiles.txt, nor in the kit's conformance backlog is moved whole into notes, under its own name. Nothing is deleted, the log names it, and the push that follows passes.
- **Confirmed on 18 October, from the first runs of 1.73.5 and 1.73.6:**
  - the Python fruit basket loaded the C# frame through pythonnet and exported the same 38 commands as its C# twin;
  - FileDir's tidy wrote its JAWS pass-through for Alt+Delete and named its bracket keys, and push committed them.

## 1.73.6 -- 18 October 2026

- **One frame for C# and Python.**
  - **The problem:** the Python MDI frame, exec\\Python\\mdi.py, was a wxPython copy of the C# one, and it had drifted. It still used the old keys (Alt+Shift+C for settings, Alt+Shift+S for scripts) and had none of the key router, managed lists, Say and clipboard commands, or double press.
  - **The cure:** exec\\Homer.dll now carries KeyMap, KeyName and Mdi, and mdi.py is a thin face over the C# Homer.MdiFrame, MdiChild and KeyMap, loaded through pythonnet as lbcnet.py already did for dialogs. Every fix to the C# frame reaches Python apps on their next build.
  - **Build order:** the kit builds Homer.dll before the samples, so the Python sample always bundles this build's frame.
- **The fruit basket twins are one program.**
  - FruitBasketMdiPy.py is rewritten to match FruitBasketMdiCs.cs command for command: two windows, typing, a managed list with Shift+letter commands, the Delete alias, unavailable commands, a modal dialog, the double press, Jump with Again and F3, F6 parts, refusing to close, settings, and the clipboard family.
  - Its build now finds Python 3.13 through the py launcher (pythonnet supports up to 3.13), installing it with winget if missing, and bundles Homer.dll with pythonnet instead of wxPython.
  - **Checked every build:** the kit's build exports both samples' commands and fails, naming each difference, if their identifiers, keys or contexts ever differ.
- **newHomerApp MyApp --mdi --python** makes a Python app on the same frame, from a new starter, Templates\\_APP_MdiPy.py, with its build set to bundle Homer.dll and pythonnet. The starter's AI NOTE gives an assistant the framework's rules.

## 1.73.5 -- 18 October 2026

- **JAWS hands Alt+Delete to the apps that use it, with nothing edited by hand.**
  - **Why:** JAWS takes Alt+Delete everywhere for Say Active Cursor, which in a list reports pixel coordinates. The suite's Say Position is the useful answer, by Jamal's ruling.
  - **How:** a new kit module, scripts\\jawsKeys.py, is run by the shared tidy after every build. It writes a marked block into an app's scripts\\jaws\\\<App\>.jkm that hands the allowed keys on with TypeCurrentScriptKey.
  - **Which keys:** the reviewed allowlist in data\\KeyOwnership.inix (passThrough=yes), never every key JAWS owns, and only when the app's own Hotkeys.md shows it binds the key. A key the app does not yet bind keeps its JAWS meaning, and a key the app maps itself is left alone.
  - **Checked:** the shared check confirms the block before every push.
  - **Who it affects today:** FileDir, whose Say Percent Through is on Alt+Delete; its next cycle writes the block and push commits it. EdSharp gets it once its own Say Position exists, and DbDo once it has a key map, in stage 3. HomerView is excepted in the data, since its key map is chained into the browsers'.
- **Bracket keys by name in JAWS key maps.** A key map line beginning "[" is read by JAWS as a new section. Tidy now renames a bare "[" or "]" key LeftBracket or RightBracket; FileDir.jkm had four such lines.
- **Stage 2 of the suite plan is complete.**

## 1.73.4 -- 18 October 2026

- **Settings files are safer, in every app that uses InixCodec.**
  - **Cached reads:** readValue keeps each file it has parsed and parses it again only when the file's time or length changes. An app reading forty settings at startup reads the file once, and an edit made outside the program is still seen at the next read.
  - **Atomic writes:** writeValue and writeAsConfig write a temporary file beside the real one and swap it into place, so a full disk or a power cut halfway leaves the old file whole rather than half written.
  - **Problems reported:** a file that cannot be read gives the defaults and is left untouched, as before, but is now reported once through InixCodec.onProblem instead of in silence. The Homer frame sends that report to the log; other apps can connect it the same way.
  
  Every member keeps its signature, and Inix.cs still depends on no other Homer class, so DbDo, EdSharp and FileDir compile it unchanged.

## 1.73.3 -- 18 October 2026

- **The clipboard family, in every app on the frame.**
  - **Control+Apostrophe, Save Clipboard,** proposes a new file in the results folder named for the date and time. It never replaces a file: a name already taken is refused and asked for again, and the file is opened in a way that cannot replace even by a race.
  - **Control+Shift+Apostrophe, Append Clipboard,** adds the text to the end of a text file you pick. It appends only to UTF-8, so a UTF-16 or older code-page file is refused with the reason, rather than mixing two encodings in one file. It never puts a byte order mark mid-file, starts a new line when the file does not end with one and says so, and writes through a temporary file swapped into place, so a failure leaves the original exactly as it was.
  - **Alt+Shift+Apostrophe, Clear Clipboard.**
  
  New text is UTF-8 with CRLF line endings.
- **One trigger letter per menu, enforced by the frame.** The first item on a menu to claim a letter keeps it; a later one that would repeat it loses its ampersand, and the log says which. An app's items and the frame's can no longer clash.
- **No more mid-word trigger letters.** Hotkeys and Close Window, which had them, now have none, since their menus have used those first letters already. The sample's Say Position, Jump Again and Exit now use the first letter of a word.

## 1.73.2 -- 18 October 2026

- **One table of key spellings, KeyName's.** KeyMap 1.73.0 had its own list of key names, which spelled two keys Accent and BackSlash, on the belief that those were the JAWS spellings. KeyName.cs, whose spellings were taken from JAWS 2026's own default.jkm, says GraveAccent and Backslash. KeyName is right, and a second list was the mistake the conventions forbid: conversion tables live in one shared class. KeyName gains fromWinFormsKeys, the reverse of toWinFormsKeys, read from the same table, and KeyMap names every key through it. Only keys KeyName has no name for, such as the number-pad digits, are spelled in KeyMap.
- **The suite data uses KeyName's spellings,** and checkKeys accepts the other spellings when comparing, as KeyName itself does: a forgiving reader, a strict writer.

## 1.73.1 -- 18 October 2026

- **The suite key check is a gate, in the kit's build and in every app's push.**
  - **The kit's build** fails when checkKeys finds a problem: a key bound twice with no reviewed reason, a key Windows or a screen reader takes everywhere, or a clash the program itself reported. Keys to test in their real control and first-letter misses are still reported, not failed.
  - **Every app's push** runs a new "suite" check in the shared check. An app on the Homer frame first exports its own keys, without a window, so the check reads what the program really declares; any other app in the suite manifest is checked against its entries there.
- **Shared keys carry their reason.** A command that shares a key on purpose has an exception= line in data\SuiteCommands.inix, and checkKeys counts it as reviewed rather than as a problem. The four shared keys found by the first gated run now say why: EdSharp's Open and Save dialog commands, and FileDir's parent-folder commands, which merge in stage 4. EdSharp's Set on Favorite List, a second name for Set Favorite, left the manifest.
- **checkKeys --app** checks one app.

## 1.73.0 -- 18 October 2026

- **One command and key mechanism for every Homer app.** KeyMap.cs now declares each command once: a stable identifier, the keys, the context they belong to, a summary, an "unavailable because" check, a checked state and a repeat behavior. One router decides where every key goes. A text box keeps its typing keys unless the app marks it as its editor, and a managed list keeps first-letter and typed-sequence navigation. Shift plus a letter in such a list runs its command or says that none is bound. A command that cannot run says why. The members EdSharp and FileDir use today are kept, so their builds compile unchanged.
- **Double presses, again, and search memory.** A quick second press of a Say command shows its answer in a window to review and copy; a held-down key never counts. Control plus a letter can remember its answer for each window, so Alt plus the letter repeats it, and F3 repeats whichever search ran last in that window. A closed window's memory goes with it.
- **The MDI frame gives every app the suite's shared commands.**
  - Window commands: F4, Shift+F4, Control+Tab, Control+F4 and Control+Shift+F4. Closing can be refused, and only the windows that really closed are counted.
  - Edit Settings on Alt+Shift+E, and Invoke Script on Control+Shift+I.
  - Say Clipboard and Say Time.
  - The Help family: Key Describer Toggle, Hotkeys, ReadMe, the Alternate Menu, Hotkey Summary, Elevate Version and Copy Log.
  - Play Tutorials in the Homer Player.
  
  Every key goes through the router; menu items show their keys without Windows' shortcut handling.
- **newHomerApp MyApp --mdi** starts a multi-window app from a new starter, Templates\_APP_Mdi.cs, whose AI NOTE gives an assistant the framework's rules. help\MdiFramework.md is the guide for anybody building an app on the frame.
- **The fruit basket sample is the stage 1 desktop proof.** It shows two windows, typing, a managed list, an alias, unavailable commands, a modal dialog, the double press, Again with F3, F6 parts, refusing to close, settings and the key export.
- **The Homer Suite contract.** help\HomerSuite.md holds the rulings and statuses, the key families, the AI attachment rules, the text-file and settings rules, HomerView's browser identity, the stages and the stage 1 test steps. Two new data files go with it:
  - data\SuiteCommands.inix: every command of DbDo, EdSharp, FileDir and HomerView.
  - data\KeyOwnership.inix: the keys Windows, the screen readers and the browsers own.
- **scripts\checkKeys** checks the manifest, the ownership file, KeyMap's own reserved list and any app's /exportkeys file. It reports for now; stage 2 makes it a gate.
- **The starter no longer suggests a c_ prefix for constants.**
- **The key checks run inside the build, with nothing to run by hand.** After building the samples, the build starts the MDI sample with /exportkeys, which now writes the export and ends before any window appears, so a build never takes focus. Then it runs checkKeys on the manifest and that export, and puts the summary in the build's output. An app's Main calls MdiFrame.runOrExport instead of Application.Run, which is what makes the export windowless.
- **llms.txt has no byte order mark again,** as KeepEncoding.txt requires; the first 1.73.0 build stopped on it.

## 1.72.58 -- 15 October 2026

- **Util.runResponsive does long work without "Not Responding."** It runs a job on a background thread while the window keeps answering Windows, disables the window so no second command starts halfway through, and returns focus where it was. A progress callback runs on the window's own thread, because screen reader calls do not belong on a background thread. An error in the job is thrown again to the caller. FileDir's Zip then Delete is the first user: zipping about 200 MB had left it "Not Responding" until it was closed by force.

## 1.72.57 -- 15 October 2026

- **Builds speak their tutorials in the order they arrived.** Only one build speaks at a time, so the others wait. But the lock went to whichever waiting build happened to check first, not the one that had waited longest. On 15 October, HomerScribe began waiting at 11:20 and spoke at 14:17, after eight builds that arrived later: 177 minutes of waiting for 32 minutes of speaking. Each waiting build now writes a ticket named for when it arrived, and only the oldest ticket waits on the lock. The console says how many builds are ahead. A ticket left by a build that has ended is removed, so it cannot hold up the line.

## 1.72.56 -- 15 October 2026

- **A component found outside winget has its version read.** winget lists only what it installed. DbDo's installer found mpv by its file under Program Files and stopped there, so its log said the version "could not be read," and its box could only ever say Reinstall. HomerComponents.iss now asks the program found for its version, compares that with the newest release winget offers, and offers Update, marked, when it is older. Two numbers that cannot be compared, such as a dated build against a numbered release, stay Reinstall, and the setup log says why.
- **Updating a copy winget did not install now works.** winget upgrade answers such a copy with "no installed package found." installCommon's wingetUpgrade then installs the newest release in its default machine-wide folder, and reports the result like any other.

## 1.72.55 -- 15 October 2026

- **check fails a Windows program whose Main has lost [STAThread].** In DbDo 1.0.287, a function added between the attribute and Main took the attribute for itself. The compiler accepted that, but Copy Cell then failed with a clipboard error, and the file dialogs were at the same risk. The new mainthread check fails any Windows Forms source where Main lacks the attribute, or where the attribute sits on something else. It found exactly those two lines in DbDo 1.0.287.
- **check fails an installer that runs a script it does not install.** DbDo 1.0.287's finish page had no JAWS box on a computer running JAWS. Its installer asked installScreenReaderSupport.cmd whether the scripts needed installing, but never installed that script. Its mpv box ran installMpv.cmd, which the build never copied. The new shipped check reads each installer's [Run] and [UninstallRun] lines. Any program under the app's folder must be installed by a Source: line, and any script it names must be in the project. It found both of DbDo's gaps, and it passes all 55 programs the kit's own installer runs.
- **The kit holds itself to both checks.** checkHomerDev runs the same two functions from check.py against the kit, rather than keeping a copy of them.

## 1.72.54 -- 15 October 2026

- **The build repairs stray line endings instead of stopping.** Every build since 14 October afternoon stopped on two bare LF endings in scripts\kdpUpdate.py, left by an edit made elsewhere. Turning a bare LF into CRLF changes nothing a reader or interpreter sees, so the build now repairs such a file in place, says so, and logs the count; push commits the repaired file. A file that also holds a lone CR is still reported, since what it meant cannot be judged.
- **push tries four times before failing.** extCheck's push of three tutorial MP3s timed out (HTTP 408) on both of its tries, on a day when a fetch elsewhere was also reset. After the large-upload retry, push now waits 30 seconds and tries again, then 60 seconds and tries once more, logging each try. The commit is kept either way, so the next push sends it.
- **Directory subtitles are counted.** The homer-page skill's directory-entries rules gain a Subtitle rule: every directory's subtitle begins "A Directory of" and a count that code supplies, and the subtitle is not repeated in `pagetitle`, where it goes stale.

## 1.72.53 -- 15 October 2026

- **Blind Creators has a description.** buildCreators.py now writes a one-sentence description into the front matter of BlindCreators.md, for search results and link previews; MyPages' post had noted it missing on every run.
- **checkDirectory no longer counts the front matter as text.** It reported a page's license_url as a bare address, though the kit's front-matter standard requires that line; only the text after the front matter is now scanned, and a real bare address in the text is still caught.

## 1.72.52 -- 15 October 2026

- **Every directory's entries follow one set of rules.** A new reference in the homer-page skill, references\directory-entries.md, gives each rule in alphabetical order with its reason: a one- or two-sentence description right after the heading, with no label; Source page and Transcript links in paragraphs of their own; the other fields in alphabetical order; Presenter singular, in the source's order; Length in whole minutes with no "about"; near-constant fields such as Medium dropped; required values read from the work itself, or the entry left out and named; and only a few notable observations in By the Numbers.
- **Podcast directories follow them.** The podcast-directory builder now puts the summary first, cut to two sentences and unlabeled, says Source page rather than Episode page, and gives Length in whole minutes in place of the feed's Duration.

## 1.72.51 -- 14 October 2026

- **setup /defaults takes the defaults, with one Enter.** Given alone, /defaults left the whole wizard showing, so "homerdev_setup /defaults" asked every question. Inno decides before any code runs whether a run is silent, so code cannot make it silent; but it can skip pages, and with /defaults every page Inno allows to be skipped now is, each keeping its default. The finish page stays, with its default boxes marked, and Enter finishes. For no screens at all, /verysilent /defaults, as before. This is in the shared HomerComponents.iss, so every Homer installer has it (from an audit by another AI, HomerDev-11).
- **help\AnnounceStandard.md announces the standardization:** ten apps on one tested foundation, written to be pasted unchanged into Facebook, LinkedIn and email lists, at grade 7.5 and under 2,300 characters, with one address.
- **help\AuditResponse.md answers the audit of 14 October midday:** HomerScribe-11, HomerDev-11 and MyBooks-07.


## 1.72.50 -- 14 October 2026

- **A build that builds nothing no longer sounds as if it builds.** The fingerprints were working -- Homer.dll, for one, was skipped in seven of ten builds on 13 and 14 October -- but every part found current was announced on its own: "exec\Homer.dll is unchanged since its last build; not built again", and five lines like it, every build. Each is now in the log, and one sentence says how many parts were current. (HomerDev.exe and the installer do build on every release: each carries the new version number.)
- **Finding the newest Pandoc no longer runs every copy each time.** newest.ps1 ran every copy it found for its version -- about four seconds on every build of every app. Each copy's version is now kept with its size and time in %LOCALAPPDATA%\HomerDev\newest-<name>.txt; an unchanged copy is not run, and a new or changed one is. Every copy is still found, so a newly installed one is noticed at once.
- **buildBooks keeps a book that is not ready, for a while.** Only a ready book's audit was kept, so Legacy of Mazrui was built and judged again on every run: its 14 missing pictures fetched and failed again, then EPUBCheck, Ace and Kindle Previewer, about 45 seconds for a known answer. A not-ready audit of the same build is now kept until it is toolRefreshDays old (7 days), when its pictures are tried again; a change to the book builds it at once. Tested on the real code: kept when unchanged and young, judged again when old or changed.
- **buildBooks says only what it does.** "Checking for EPUBCheck and Ace by DAISY" was said on every build, though the tools are usually taken from their record without checking; it is now logged, and a real check -- a record that is old, missing or broken -- is said. The 21 books kept as they were are counted in one sentence rather than named one by one.
- **The build date that stops needless resubmissions now takes effect.** It was written into MyBooks' own copy of buildBooks.py on 14 October, but buildBooks.cmd replaces that copy with the kit's on every run, so the fix never ran. It is now in the kit's copy, and was tested again there: an unchanged book keeps its date, an edited one gets a new one, and two builds under one date are byte-identical.


## 1.72.49 -- 14 October 2026

- **help\AuditResponse.md answers the audit of 14 October morning:** 2htm's undefined constant, HomerScribe's command-line source and its acceptance evidence, and HomerView's results file.


## 1.72.48 -- 14 October 2026

- **Replacing a file keeps two complete copies at every moment.** When File.Replace was refused, replaceFileSafely copied the new file over the old, so a full disk or an interrupted copy could leave it truncated, with no copy of the old content when no backup was asked for; and a backup that could not be rotated after the file was replaced made the call throw, so callers said "unchanged" of a changed file. Now the fallback is two renames, each atomic, putting the old file back if the second fails and naming both copies if even that fails; only a failed commit throws; a commit whose backup could not be rotated returns a warning naming where the previous content is; and the backup is swapped in atomically, so the earlier one stays until its successor exists. writeTextSafely keeps its staged copy when the target is missing, since it may then be the only complete one. Tested by a simulation of every combination of failures, 256 runs, before it was written here (from a second audit by another AI).
- **FileDir builds again.** Web.cs's new percent decoding called Convert.ToByte, which inside namespace Homer is FileDir's own Homer.Convert class, so FileDir's build failed; it now says System.Convert.
- **The KDP test suite runs in a clean checkout.** One test read the author's own catalog, which is not in the repository, so a fresh checkout stopped after 24 checks; it now says it skipped the catalog and goes on. That also showed kdpSubmit using its fallback reader where the kit was not at C:\HomerDev; it now looks first for the kit it is in. A checkout with no personal files and no HomerDev variable: 66 passed, 0 failed (from a second audit by another AI).


## 1.72.47 -- 14 October 2026

- **help\AuditResponse.md answers the coordinated audit, finding by finding.** For each of its 72 findings across the kit and ten apps it says what was changed, where, and how it was tested -- separating tests run on the real code, or a line-for-line prototype, from changes that still await a build or a run on Windows -- so the next audit can verify rather than rediscover. 57 are done, one of them with a check still open; 1 is partly done; 14 are open, each needing Windows, Office, a clean machine or a screen reader. The count was taken from the entries themselves, and every finding of the audit appears once.

## 1.72.46 -- 14 October 2026

- **A download's name is read from its header as the standard writes it.** Web.fileFromDisposition read the Content-Disposition header with patterns: a quoted name stopped at its first semicolon, filename* was decoded as UTF-8 whatever character set it named, and a backslash escape was kept as written. The header is now split into its parameters with quotes respected, a quoted value is unescaped, filename* is decoded by the character set it names, UTF-8 or ISO-8859-1, and a path in the name is cut to its last part, so a header cannot direct a file into another folder. Tested on twelve headers before it was written here (from an audit by another AI).
- **Web.sanitizeName keeps clear of Windows device names.** CON, PRN, AUX, NUL, COM1 to COM9 and LPT1 to LPT9 cannot be file names, with any extension, so a download called CON.pdf could not be saved; such a name now gets an underscore in front, while Console.pdf and COM10.txt keep theirs.


## 1.72.45 -- 14 October 2026

- **connectAI keeps your own instructions byte for byte.** It puts a short pointer to the kit in each AI tool's personal instruction file, between two marker lines. It read the file with errors replaced, trimmed the line breaks around its block, and wrote the file in place, so text that was not UTF-8 came back changed and an interruption could lose instructions that had nothing to do with the kit. Now a file that is not UTF-8 is left exactly as it is, and the reason given; markers that do not pair are reported, not guessed at; only the block changes, in the file's own kind of line break; a dated copy is kept before the first change; and each write goes to a temporary file that is swapped in. Tested as the audit asked: with and without a byte order mark, CRLF and LF, an empty file and a file whose last line had no line break, connecting and then removing gave the file back as it was -- the last only gaining that line break, which removing cannot tell from the person's own -- and connecting twice changed nothing the second time; text that was not UTF-8, three kinds of unpaired markers, and a failure during the write all left the file untouched (from an audit by another AI).
- **The chat says when an answer is incomplete.** A failed exit from Claude Code counted as an error only when nothing came out, so an answer cut off by a failure was shown as a whole one, with "Answered" spoken after it. Any failed exit is now an error: the text is kept, introduced as possibly incomplete with the error named, and the status and speech say "Incomplete answer, with an error". A failed first turn is still not taken for a session that can be resumed (from an audit by another AI).

## 1.72.44 -- 14 October 2026

- **Push and release read every file again.** The fingerprint cache trusts a file's remembered hash while its size and modification time are unchanged, which keeps build and tidy quick. But that is an optimization, not proof: a file replaced by different bytes of the same length, with its time put back, kept its old hash, and its work could be skipped. There is now a verifying mode that reads every file again and corrects the remembered hash. build_release turns it on before push and release, so nothing goes public on a stale hash; check --fresh uses it too, so "in full" means every file; and fingerprint.py takes --verify from a batch file. Tested as the audit asked: after a same-size, same-time swap the ordinary cache kept the old hash, and the verifying cache gave the true one (from an audit by another AI).

## 1.72.43 -- 14 October 2026

- **Homer.Util.fileSha256 gives any app a file's fingerprint by its content.** A file's size and time say only that nothing obvious changed: HomerScribe took a recording replaced by another of the same length, with its time kept, for the same file, and credited the old transcript to the new one. The kit had no shared way to fingerprint a file, so each app would have written its own; this one reads in one-megabyte blocks and shares the file for reading, so a file another program has open can still be fingerprinted (from an audit by another AI).


## 1.72.42 -- 14 October 2026

- **checkDocs measures a list fairly.** The reading grade ends a sentence at a full stop or a blank line, and list markers were removed before that, so a list with no full stops counted as one long sentence: urlFido's fourteen editing keys, one per line, scored grade 14.3. Each list item now ends the sentence before it, as readability tools treat bullets; the same list scores 5.5, and prose without lists measures exactly as before. With lists measured fairly, DbDo's and urlFido's guides meet the ninth-grade target without a word changed; EdSharp's, at 10.3, is genuinely dense.


## 1.72.41 -- 14 October 2026

- **New apps' help pages have a contents list.** The app template's build ran Pandoc without --toc, so a long guide made from it had no list of its sections, and checkDocs rightly reported it. It now builds with --toc --toc-depth=2, and a page without a contents list is rebuilt once to gain one, rather than waiting for its .md to change. Existing apps get the same change in their own builds.


## 1.72.40 -- 14 October 2026

- **makeTutorials proves its own output is settled.** After writing Tutorials.md it reads it back and applies the same walkthrough again in memory; if that would change anything, the build stops, and the log gives both fingerprints. Tested on DbDo's own files: the first run removed its 80 copies and wrote one, 3.7 MB to 70 KB, and a second run wrote the identical file; with the old duplicating splice put back on purpose, the build stopped as it should (from an audit by another AI, which asked for proof of two-run idempotence).


## 1.72.39 -- 14 October 2026

Learnings from the logs of 13 October evening.

- **No file is dated in the future.** Deliveries were zipped on a clock running on UTC, and a zip records local time with no zone, so files unzipped about seven hours in the future: a page rebuilt moments before was still reported older than its .md. fixEncoding, which every build runs, now sets any file dated more than two minutes ahead to now and logs each; deliveries are now stamped in Pacific time.
- **checkDocs reports fewer false findings.** An address in inline code, such as `https://example.com`, is an example, not a bare URL; fenced code was already left out. A long document whose .htm carries a contents list -- the `<nav id="TOC">` the page finisher writes -- has one, whatever its Markdown says; 25 such documents had been reported.
- **The log review lists warnings on their own.** A reused check's warning carries "(in the run reused here)", so it appeared among the skipped checks; warnings now have their own section, one line each.


## 1.72.38 -- 14 October 2026

- **A program that may hang can be given a deadline.** `Media.run` waited for a program with no limit, so a converter that hung held its caller with it. A new form takes a number of minutes: past it, the program and the processes it started are ended by their own id -- `Media.endProcessTree`, so no other copy of the program is touched -- and the call returns -2 with a plain message. The existing form is unchanged and has no limit, which is right for work that can take long, such as a download (from an audit by another AI).


## 1.72.37 -- 14 October 2026

- **A check no longer summarizes itself.** check runs the log summary over its own logs folder while its own log is still open, so the summary reported that very check as UNFINISHED. summarizeLogs takes `--skip=<file name>`, check names its own log, and the newest finished check is reported instead (from a follow-up audit by another AI).
- **The last `c_` in the kit's shared code is gone:** a comment in Elevate.cs still spoke of "the c_i outcomes" after its constants were renamed. Constants follow the variable rules and never carry `c_`.


## 1.72.36 -- 14 October 2026

From a follow-up audit by another AI, checked against the release logs.

- **Every app's Tutorials.md stops growing, and is repaired by its next build.** makeTutorials had two faults. It looked only at the first start and the first end marker, so one stray end marker ahead of the start made the markers seem absent, and every build inserted a whole new walkthrough above the old ones: DbDo's Tutorials.md held 80 copies, 3.7 MB, and its Tutorials.htm 6.3 MB, all shipped. And it removed only the contents entry for tutorial 0, so the entries for 1 to 9 were added again at every build: 16 to 78 copies of each in every app's contents list. Now every marked walkthrough and every stray marker is removed and exactly one is written, and every generated contents entry is removed before the current ones are added. Tested on DbDo's, 2htm's, HomerView's and urlFido's own files: DbDo's comes to 67 KB, every hand-written line is kept, and a second run changes nothing.
- **A check that finds something is no longer a pass.** checkDocs exited 1 with findings while its stage said PASS and the run ended "21 checks passed, 0 checks failed". A fourth verdict, warn, means a check ran and found things worth reading that do not block a release: the documents now have their own line, "docs", a warning when checkDocs has findings and a failure when it could not finish. The totals name checks with warnings, each is listed on the console and in the evidence report's new section, "What deserves a look", a reused check keeps its warnings, and the log summary lists them.


## 1.72.35 -- 14 October 2026

From a coordinated audit of every project by another AI (72 findings); the shared parts are here, each app's in its own History.

- **Safe replacement, one way for every app.** `Util.cs` gains `stagingPath`, `replaceFileSafely`, `recoveryPath` and `writeTextSafely`. Apps wrote straight over files, deleted a backup before its successor existed, or reused one fixed recovery name and so deleted the last recovery copy. A complete staged copy is now swapped in with `File.Replace`, the previous backup is kept until the new one exists, and every recovery name is new. 2htm, DbDo, EdSharp, FileDir, HomerScribe and urlFido use them.
- **The installer pattern requires starting the program as the person.** Eight apps' installers started the program with `Exec`, which, even through cmd, keeps the installer's elevated rights. The template had used `ExecAsOriginalUser` since 1.43.42 and the apps never took it up. All are corrected, and the check now fails an installer that starts its program with `Exec`, or leaves its launch marker without first creating the logs folder.
- **The skills' reference documents are published.** build copies twelve documents from help into the skills' references folders, and `.gitignore` kept the copies out of the repository, so the published skills had twelve broken links. They are published now; build still makes them at every build.
- **The number of skills AGENTS.md states is checked.** It said seventeen; there are twenty. build now compares a stated count with the skill folders. (The audit's other point, that AGENTS.md prescribes the `c_` prefix, did not hold for this version.)
- **The book test suite runs anywhere.** It read the author's own catalog and data files and stopped without them; where they are absent it now checks the same rules against an invented catalog and data file, in a temporary folder. In the kit: 66 passed, 0 failed.

## 1.72.34 -- 13 October 2026

- **A damaged found.inix is gathered again.** One book's found.inix held the text \\xef\\xbb\\xbf -- a byte order mark written out as characters -- before [found], so the section was invisible and the book lost its extra picture folders. The build gathered a book's sources only when found.inix was missing, so it would have stayed that way; a found.inix with no readable [found] section now counts as missing, and the log names the book.
- **The log summary reads kdpFetch and a book project's tidy by their results.** kdpFetch's first real run was summarized "no errors" though 14 items failed; it now reads "5 items fetched; 14 items could not be", marked failed. MyBooks' picture-placing tidy, which shares the tidy log name, was summarized "whitelist only"; it now gives its own result line.

## 1.72.33 -- 13 October 2026

- **kdpFetch, a new book tool.** It fetches what a book lacks through the same remembered Edge window the other KDP tools use: a missing cover from the book's Amazon page (the full-size original, found by its ASIN), and each picture a manuscript names by web address that the build cannot find, cannot read as a picture, or finds as YouTube's 120-by-90 "no thumbnail" placeholder. For YouTube the sizes are tried largest first. Sites refused buildBooks' plain downloads; a real browser is refused far less often. Nothing on KDP or Amazon is changed. `-metadata` runs `kdpBooks -export`; `-manuscripts` explains that KDP offers no download of a published manuscript; `-dry-run` lists what is missing and where it would come from, opening no browser. It looks for each picture exactly where buildBooks does, through buildBooks' own functions, so it never fetches a picture the build already has.
- **A picture saved from a Word file is found again after the Word files are retired.** The build saves a Word file's picture under the manuscript's name with the Word file's extension (Newcomb_s_problem.png for Newcomb_s_problem.svg), and found it only by exact name. While the Word files sat beside the manuscripts that did not matter; once 1.72.31 retired them, 24 pictures would have had to come from the web on every build, and any refused download would have made a ready book not ready. A file with the same name and another picture extension, whose bytes are a picture, is now that picture.
- **Legacy of Mazrui's two "good" pictures were placeholders.** Its regalia photo and documentary thumbnail were byte-identical, 1,097 bytes, 120 by 90 pixels: YouTube's grey image for a thumbnail size that does not exist. kdpFetch treats such a file as missing.
- Every book tool's wrapper now refreshes kdpFetch from the kit as well.

## 1.72.32 -- 13 October 2026

- **A reused kit check no longer claims a clean build.** 1.72.28's sentence decided from the samples it saw, and a check reused whole sees none, so it fell back to "built from a clean start" -- the claim it was written to stop. A reused check now says no sample was built and names the pass it reuses.
- **The log summary reads a reused check and the kit's check as what they are.** Both were listed UNFINISHED on every release: a reused check has no totals of its own, and the kit's check now reports checkHomerDev's exit code. They read "reused the pass at <time>" and "the kit: checkHomerDev exit code 0".
- **A book is judged again when the rules for ready change.** Each audit now records the rules it was judged by; an audit judged by earlier rules is not reused. When missing covers became errors, five books without covers kept their earlier "ready", because their build fingerprints had not changed -- and the fingerprint must not carry the rules, since kdpUpdate compares it and a change resends a book to KDP. The EPUBs are unchanged by this, so nothing is resent.

## 1.72.31 -- 13 October 2026

- **A book's manuscript is its Markdown, alone.** Compared paragraph by paragraph and fact by fact, the fifteen MyBooks titles that also had a Word file held the same content in their Markdown, revised and extended; one Word file carried an AI chat's "max length" message pasted mid-sentence, and one ".docx" was a downloaded web page. buildBooks now moves a Word file beside a manuscript to notes\\word\\<root>\\, never deleting it and still reading it to recover a named picture; gathering no longer copies a Word file for a book that has its manuscript; a Word file starts only a book with none; and the word-count comparison between the two is gone.
- **A book with a missing component is not ready.** A missing cover was only a warning; it is an error now, unless the book's KDP answers keep the cover already on KDP. A file in a book's images folder whose bytes are not a picture -- twelve web pages in Legacy of Mazrui, saved by failed downloads -- is moved to notes\\not-pictures\\<root>\\, and a picture that could not be read as one makes the book not ready.
- **kdpSubmit stops only for a failed build.** buildBooks exits 1 when any book is not ready, and that stopped every submission. Now only a failure (2 or more) stops it; each book is built again when submitted and must come back ready.

## 1.72.30 -- 13 October 2026

From ChatGPT's first audit of MyBooks.

- **kdpSubmit needs more than a page change to call a book submitted.** Leaving the pricing page counted as acceptance, and a sign-in page or any other page also leaves it. Now only a new acknowledgement counts at once; leaving the page sends the run to the Bookshelf, and it counts as submitted only when the book shows In review, Publishing or Live; a sign-in, or a status that cannot be read, is unknown (exit code 6), with the reason said.
- **buildBooks keeps the checkers' full reports with each edition.** Ace's report lived in a temporary folder until the next build. Ace's and EPUBCheck's reports now go to notes\\evidence\\<book>\\<first 12 of the EPUB's sha256>\\ with a record of the date, the checksum and the tool versions; the three newest editions of each book are kept, and the audit page points there.

## 1.72.29 -- 13 October 2026

From another round of ChatGPT's audit, four of whose findings were in the review's own list, unanswered.

- **Setup says "current" only when it compared.** mpv, Whisper, Ace by DAISY and EPUBCheck were logged "found, current; offered as Reinstall" with no version read. Reinstall, unmarked, is still the offer; the log now says the version could not be read and whether a newer one exists is unknown, or that no newer version could be looked up, and "current" only beside the newest version it was compared with.
- **The HomerDev dialog knows its version.** It was compiled without one, so its log began "version=0.0.0.0" while a later line said 1.72.27. The kit's version.txt is now compiled in, and part of what decides whether the dialog is built again.
- **The review leads with what matters, and catches three more kinds of finding.** Contradictions come first, skips next, the long caution list last. New rules flag a component called current with no version, a version of 0.0.0.0, and one app named at two versions in one batch, as a stale results file is. Run again on the same logs, it put all four findings at the top. The build-release skill adds: a narrow question does not excuse the review; answer it, then report the rest.

## 1.72.28 -- 13 October 2026

- **Every default, with no screens: /verysilent /defaults.** Inno Setup decides whether to show screens from the command line, before any installer code runs, so /defaults alone used to start setup again with /verysilent added. On 13 October 2026 that start failed on DbDo with no reason given, and HomerDev's and HomerScribe's installers never tried it, so all three showed every screen. The restart is gone, and with it any need to press buttons for the user. /defaults now goes beside a silent switch, which is the installer's own decision to show no screens: /verysilent /defaults installs, runs each finish-page entry marked by default, logs the Results box and launches the program; /silent /defaults shows a progress window. /defaults alone changes nothing, and the log says to add /verysilent. Switches are read in any case. HomerDev's own installer now honours /defaults: its 55 finish-page entries say Check: homerFinishRuns in place of skipifsilent. The guide's FinishPage.md says all this.

## 1.72.27 -- 13 October 2026

From comparing Claude's reading of a day's logs with ChatGPT's reading of the same files.

- **summarizeLogs --review finds what a keyword search misses.** It reads every text file, evidence reports and setup logs included, and lists each caution in any wording (skipped, unknown, possible, could not, flagged, partial, rate limits, compiler warnings, page messages), every skipped check, and every claim another file contradicts. Run on the day's logs, it found all that ChatGPT had and Claude had not, and more: all fourteen of the day's kit evidence reports, not one, claimed a clean build of reused samples. The homer-build-release skill now says to run it first, account for every line it lists, read each output whole, test claims against other files, verify a fix in every project it touches, and never filter a known warning unseen.
- **The kit's evidence report says whether the samples were built.** It said "The samples were built from a clean start" on every run, including runs that reused samples built the day before. It now says none, some or all were built, and when the reused ones last passed.
- **kdpSubmit keeps KDP's spelling list, not only its count.** KDP said "We found 16 possible spelling errors" for Blind Vibe Coding's new manuscript, and the log kept only that sentence. kdpSubmit now opens KDP's spelling review, logs each flagged line as KDP SPELLING, and closes it; it cannot stop a submission.

## 1.72.26 -- 13 October 2026

- **The book tools speak of the answers file, not of JSON.** The answers have been an .inix file for some time, yet kdpSubmit still said "as the JSON says", "Review of the answers the JSON asked for" and "the draft id in the JSON". Every such message now says the answers file. Reading an answers file or receipt saved in the older format still works.
- **buildBooks keeps its record of tools in toolCache.inix.** A Homer record is an .inix file, readable by a person and enough for what it holds; toolCache.json is read once, replaced, and removed by the next build. JSON written or read for other tools -- pandoc's metadata, EPUBCheck's and Ace's reports, GitHub's release data -- is their format and stays.

## 1.72.25 -- 13 October 2026

- **kdpSubmit no longer mistakes KDP's name for its acknowledgement.** After Publish was pressed, the test for success searched the page's messages and its title for words such as "publishing", and the title of every KDP page ends "Amazon Kindle Direct Publishing". So each publish was judged submitted five seconds after the press, on no evidence, and the run went at once to the Bookshelf, possibly before KDP had finished. Blind Vibe Coding's update of 13 October was reported submitted this way. Now only a specific phrase in a message that was not on the page before the press counts, or KDP leaving the pricing page; otherwise, after two minutes, the outcome is unknown (exit code 6), and a bare run does not record that book's answers as sent.

## 1.72.24 -- 13 October 2026

- **kdpSubmit's questions are heard.** Python's input() writes its question to the error stream when run in a console, and kdpSubmit.cmd sends that stream to logs\\<project>-kdpSubmit-errors.txt. So every question kdpSubmit asks -- whether to submit what changed, the yes-or-no questions of --ask, whether to publish, and the waits for Enter -- went into that file while the console stayed silent. A run waited 22 minutes on a question nobody heard, then stopped with nothing submitted, and the launcher reported a Python error that was only the question. Each question now goes to the console and the log, and only the answer is read.
- **A book without a receipt is described truly.** kdpSubmit said such books had never been submitted by it; they had been, before the receipt kept one record per book. It now says there is no receipt of what was last sent, and that --book submits the book once and starts its receipt.

## 1.72.23 -- 13 October 2026

From a ChatGPT audit of the kit, DbDo and HomerScribe, each finding checked against the code before it was acted on.

- **A reused check keeps what it did not check.** When nothing had changed, check and checkHomerDev reused the last pass but kept none of its findings, so the report said nothing went unchecked after a run that had skipped the build and smoke tests. The cache now keeps a pass's findings, and a reuse restores the skips, each marked "in the run reused here"; a pass recorded before this says its coverage is unknown.
- **installWhisper proves Whisper is usable, not only present.** The model downloads to a .part file renamed when whole; a model already there is measured against the server's size and fetched again if short; whisper-cli is started once to prove it runs; and each step is written to the log, which used to hold only its header. Program and model both present no longer skips these checks.
- **A contact known only by a first name has an identity.** The contact pattern's prime was empty for anyone with neither a last name nor a company, so the unique index let only one such person in; it is now first|middle| for them, and unchanged for everyone else.
- **The chat starts a Claude session only once Claude answers.** A first question that failed marked the session started, and every later question tried to resume a session that was never made.

## 1.72.22 -- 13 October 2026

- **kdpSubmit decides for itself which books to submit.** Version 39 made a run without --book do nothing when several books had answers files: it stopped the wrong book by stopping every book. Version 40 runs buildBooks first, which rebuilds only books whose sources changed, then compares each book's manuscript, cover (unless the answers keep KDP's) and answers file with that book's receipt, and submits only the books where something differs, each through the single-book path. A book kdpSubmit has never submitted has no receipt, so it is named, never submitted on a guess, and --book submits it the first time. Before anything is sent, the books and the reason for each are listed and Y submits them; --yes answers for an unattended run.
- **The receipt is kept per book.** It held one manuscript and one cover entry, so with several books each upload overwrote another book's record. Entries are now <Book>.manuscript, <Book>.cover and <Book>.answers; an older shared entry still counts for the book whose file it names.

## 1.72.21 -- 13 October 2026

- **A readable-text skill.** .claude/skills/readable-text guides an AI tool in editing machine text -- caption files, transcripts, OCR output, hard-wrapped or escaped text -- into readable, faithful prose: paragraphs joined at real boundaries, recognition errors corrected only on evidence, doubtful words marked rather than guessed, nothing summarized, and the source and its limits stated. It was written with ChatGPT, kept under its MIT license, and given a section on Homer: HomerScribe's provenance lines, Homer document rules, and preferring captions a person uploaded. connectAI links it into Claude Code and Gemini with the other skills.
- **Whisper large-v3 turbo by default.** installWhisper fetches ggml-large-v3-turbo-q5_0.bin, 547 MB and near large-v3's accuracy, unless a model is named.
- **A large push is tried again.** When git push fails -- DbDo's 60 files, with the walks' audio and the 67 MB RadioTrail.db, ended "HTTP 408 ... the remote end hung up" -- push tries once more with a 500 MB buffer over HTTP/1.1, the usual remedy for a large push to GitHub timing out.

## 1.72.20 -- 13 October 2026

- **Node.js was offered as Update on every install, and the update never happened.** Setup's comparison was right -- Node.js 25.9.0 installed, 26.8.1 the newest long-term release -- but installNode decided which winget package owned Node.js from winget list's exit code, which is 0 on some machines while it prints "No installed package found". It took the long-term package as installed, winget upgrade found nothing, and the script said Node.js was "already the newest winget offers" and succeeded. Nothing changed, so the next install offered Update again. Now a package counts as installed only when winget lists its id; Node.js installed outside winget is updated by installing the long-term package over it, as Node's installers allow; and the version before and after is logged.
- **No installer checks again what setup has decided.** Setup compares the installed version with the newest before the finish page and offers Install, Update or Reinstall accordingly, so the components no longer say "Checking for a newer version": an Update says "Updating <name> to the newest release".
- **A failed update is reported as a failure.** Every component installer said "already the newest winget offers" whenever winget upgrade returned anything but 0. Only winget's own "no newer version" counts as current now; anything else is a failure, said and logged. The detection and the update live once, in installCommon (wingetHas, wingetUpgrade), used by the Node.js, Git, GitHub CLI, Java, Python, ffmpeg, ImageMagick, mpv and yt-dlp installers.
- **The PDF tools no longer update Python.** They upgraded Python 3.13 by name, which on a machine with another Python found nothing; Python is its own component, installPython.

## 1.72.19 -- 13 October 2026

- **The contact pattern, from DbDialog, is a homer-db rule.** A table of people uses DbDialog's fields, named so that each has an Alt letter of its own -- title, first, middle and last name, job, enterprise, two address lines, city, state, zip, nation, office, home and wireless phone, business and personal email, date of birth, gender -- then url, notes and tags. The skill's new scripts/contactPattern.py holds the list and rebuilds a table into it, keeping every row, computed field, index and trigger. It writes each table's edited trigger from the table's own fields, since a copied trigger named only the old ones and a new field's change left edited stale. Convention.db gained Title and the pattern's order; the convention skill's vCard export writes the office phone, title, second address line and birthday.

## 1.72.18 -- 13 October 2026

- **Connecting the AI tools no longer reports links that are fine as failures.** On a reinstall, connectAI said 19 of Claude Code's skill links and 57 of Gemini's had failed. They were linked all along: it learned whether an entry was a link by following it, and treated any failure to do so as "nothing here", so it tried to make each junction again and Windows answered that it already existed. It now asks Windows whether an entry is a reparse point and reads its target without following it. A link already pointing to the kit's skill is counted and left alone; a dead link, unreadable or pointing where nothing is any more, is replaced; a folder or link of anyone else's is never touched. Tested by linking, relinking, breaking a link and adding a folder of one's own.
- **Logs stay in the logs folder.** buildCreators wrote its log beside itself, inside the blind-creators skill, so its runs left log files among the skill's files, and two were delivered with 1.72.17. It now logs to the kit's logs folder, and the kit's build removes any log left among a skill's files.

## 1.72.17 -- 13 October 2026

- **Blind Creators states its size in its subtitle, and its numbers.** buildCreators writes the subtitle as "A Directory of <count> People ...", computed from the people it lists, and a short By the Numbers section after the contents: the authors, developers and presenters, and how many people work in two or three of those ways. Both are computed each run, so neither can go stale the way a typed count did.

## 1.72.16 -- 13 October 2026

- **The development kit comes before the installed one, everywhere.** The installer sets the HomerDev variable to the installed kit, which lags the development kit until it is installed, and several finders looked at the variable first. So MyBooks' kdpSubmit.cmd copied in the installed kdpSubmit, version 38, over version 39, and kdpSubmit stopped at once, looking for the single answers file version 39 replaced with one per book. kdpSubmit, kdpBooks, kdpUpdate and buildBooks (their launchers and buildBooks.locateKit), kind.findKit, and the kind.py check.py imports now look beside and above the project, then at the top of each drive, and use the variable last. The book launchers write the kit they chose, and its version, to their setup log.

## 1.72.15 -- 12 October 2026

- **The kit's own build_release.bat was an old runner all day.** Every project's runner was replaced by the kit's build, but the kit's own cannot be -- the build runs inside it -- and a runner from before the cycle lock never replaces itself. So the kit's cycle ran without the lock, and two kit cycles started two minutes apart ran at once: the second failed on HomerDev_setup.building.exe, which the first was writing. HomerDev.zip now carries the current runner as build_release.bat, which from then on replaces itself at the end of each cycle, and the kit's build names an outdated one in the console.
- **The kit's release passes -SkipCheck,** as releaseHomerDev does: push's gate has just run checkHomerDev, and release.ps1's own check is the one for apps.

## 1.72.14 -- 12 October 2026

**Camel Type throughout: constants without c_.** Camel Type names a constant exactly like a variable, type prefix and all -- sFormat, iMaxRetries -- set apart only by being declared as a constant. The c_ prefix is obsolete, yet the C# and JAWS guides said so while the Python guide and the homer-code skill still prescribed it, and the kit's own code used it 308 times.

- **The kit's code is renamed:** 308 constants and 1,057 references in 66 files, Python, C#, PowerShell and JavaScript alike. Where a constant and a variable made from it shared a name, the constant now says what it holds: lAllSamples beside lSamples, dDefaultHeaders beside dHeaders, lAllShows, lBlockingNames, iRunsPlanned, dSourceFiles, sNotesName, sProjectName, sTextNamespace, lsTextExtensions, sHereFolder. Every Python file compiles, and the kit's self-tests pass: the 122 harvesters makeHarvester writes, tidy's, the KDP tests, fixPages and the fingerprint store.
- **tidy renames them in every project.** scripts\\camelType.py renames each constant written with the old prefix, and every reference to it -- through a module or a class too -- and leaves, and names in the log, any whose plain name is already used beside it, for a person to name. Library names such as ctypes.c_int are never touched, nor are documents. push's check builds an app before staging, so a rename that broke a build would stop there.
- **The guides agree.** A new CamelType.md gives the rules every language shares; guides for JavaScript, PowerShell and VBScript join those for C#, JAWS scripting and Python; the Python guide, HomerDev.md and the homer-code skill no longer prescribe c_. The build copies all of them into the homer-code skill, and the HomerDev dialog lists every one as a document.

**A rebuild names what changed.** A job that ran because its inputs changed said only that; bookFido's installer was rebuilt with nothing edited, and the log gave no clue why. The fingerprint store keeps each input's hash, and a job that runs now names up to eight files changed, added or gone.

**An app's kit tools are refreshed before the build decides.** The template refreshed them after deciding whether anything changed, so a kit update to them reached the installer one cycle late. DbDo's build already had the right order.

## 1.72.13 -- 12 October 2026

- **The installer pattern check knows the /DEFAULTS entries.** It found the JAWS Install box by the exact words Check: isInstallJaws, so after 1.72.12 made that Check: homerFinishRuns and isInstallJaws, DbDo's check said the installer offered no Install box, and push refused to stage anything. Both forms now count. DbDo and bookFido had already compiled their installers with the 1.72.12 changes and published.

## 1.72.12 -- 12 October 2026

- **Every Homer installer takes /DEFAULTS:** what pressing Enter at every step would do -- install, run each finish-page entry marked by default (Install and Update, not Reinstall, not the user guide), take the Results box as read, and launch the program when Launch is marked. Alone, it starts setup again very silently with the same parameters, so one switch is enough. The pieces are in Templates\\HomerComponents.iss: homerDefaults, homerFinishRuns, which each finish-page entry's Check now includes in place of skipifsilent, and homerStartForDefaults, called first in InitializeSetup. help\\FinishPage.md explains it.
- **A silent install no longer waits on a box nobody can see.** homerResultsBox drew the Results box with Windows' own MessageBox, which /SUPPRESSMSGBOXES does not reach, so a /VERYSILENT install of any app built from the template stopped at an invisible OK. Silent, the results now go to the setup log.

## 1.72.11 -- 12 October 2026

- **A project's runner can no longer be stranded behind a stale lock.** Each project's build_release.bat is a copy of the kit's runner, and it replaces itself with the newer one only on its last line. bookFido's and DbDo's copies came from before the stale-lock rules; the locks their own dead cycles had left refused them at the start, so they exited before that last line, never updated, and were refused for hours -- the fix could never arrive. Now the kit's build replaces any project runner without those rules, unless that project's lock is under 30 minutes old (a cycle may be running it); so one kit cycle repairs every project beside it.
- **The development kit's runner comes first.** A project took its runner from the HomerDev variable, which points to the installed kit and lags until it is installed; it now takes the kit beside the projects first.
- **build_release unlock** clears a project's lock and starts the cycle, for when you know nothing is running; a refusal now says so.

## 1.72.10 -- 12 October 2026

**Every push from 1.72.5 to here ended in a syntax error, and took its cycle with it.** push.cmd's size check held `echo ... RepoFiles.txt (under 100 MB).` inside an if block; Command Prompt reads a whole block before running it, so that bracket closed the block early and the line was a syntax error -- ". was unexpected at this time." -- whether or not anything was large. A syntax error in a called batch file ends every batch file above it, so push stopped right after its staged list, build_release stopped with it before releasing its lock, and neither log said why. The bracket is escaped; the kit's audit and every project's check now read each batch file for a bracket that closes its block early (one rule, in scripts\\fixEncoding.py); and a lock left by a runner older than this one, with no record of its holder, is stale once it is 30 minutes old, so the locks those cycles left no longer hold their projects back for four hours.

The Homer principle that nothing unchanged is rebuilt or downloaded again, carried through the whole cycle.

- **An app build that changed nothing builds nothing.** Every app build stepped its version and recompiled its program and installer, so a cycle with nothing to change still made a new release. The app build template (Templates\\build_APP_.cmd) now asks first, through the kit's fingerprint store, whether anything the app ships changed since its last success: what the program is made from -- its sources, resources, icon, manifest, build.cmd, version.txt, fetched libraries and the kit classes it compiles in -- and what the installer packs. If nothing did, the program, its number and its installer stay, and release finds the version already published. If anything did, even a help page, the build is the full one with a new number, so the change reaches users rather than going out as the same version again. `build fresh` builds regardless. Existing apps get this as their build.cmd is brought up to the template; bookFido and DbDo have it now.
- **A sample is built only when what it uses changed.** Its inputs were the whole of exec\\CSharp, and exec\\Python for a Python sample, so a change to any kit class rebuilt all four. They are now the classes its build script compiles and, for a Python sample, the kit modules its --hidden-import list imports, directly or in turn. HomerDev.exe likewise depends on its own fifteen classes, not the folder.
- **Homer.dll is built when its classes change.** It was compiled on every build.
- **Kit tools are refreshed into an app only when they differ,** so the log no longer says every tool was refreshed when none changed.
- **The fingerprint store accepts an input on another drive,** as an app's build names the kit's classes and the kit may sit elsewhere.
- **The build-release skill states the rule** for every new step: name its inputs and outputs, check before the work, record after success.
- **A convention-database skill,** for the convention or conference of any organization. It builds a DbDo database from the event's agenda -- sessions with their dates, times and rooms, speakers and sponsors, and the programs and products the sessions feature, linked so a screen reader user goes from a session to who presents it and where -- and ships an empty Convention.db with the schema and link kinds, the scripts that turn marked sessions into a calendar file, an accessible schedule and contact cards, the queries and reports, and the lessons of the 2026 convention database DbDo has retired.
- **A refused cycle points to the window that holds the lock.** A cycle still open in its own Command Prompt -- perhaps waiting at a sign-in window, or still uploading -- keeps its lock; the refusal now names that cycle's log and says that closing its window ends it, after which the next build_release starts at once.
- **SKILL.md files stay without a byte order mark,** as the kit's encoding rule says; the build-release skill's was written with one and stopped the 20:13 build.

## 1.72.9 -- 12 October 2026

- **tidy keeps every file the build compiles.** bookFido's build.cmd compiles PdfStructure.cs (its appSources line), but RepoFiles.txt did not name it, so tidy moved it into notes\\other as a stray, the repository never carried it, and the next build stopped: "Source file PdfStructure.cs could not be found". A file in appSources is now named whether or not RepoFiles.txt says so, pushed with the rest, and the omission is reported so the line gets added.
- **A lock whose cycle is gone is cleared at once.** A build_release window closed mid-cycle left its lock for four hours, refusing every cycle of that project. The lock now records the process running the cycle; when that process is gone, or its number belongs to a process started after the lock, the lock is stale whatever its age. A living holder only keeps the refusal, which now names the holding cycle's log, since a cycle stopped with Control+C leaves its Command Prompt running.
- **A semicolon comment ends a plain inix value.** An empty asin = in MyBooks' books.inix, followed by the comment lines describing the next book, read as a plain value holding those comments, and kdpReport printed them as Blind Vibe Coding's ASIN. inix.py and Inix.cs both end a plain value at a semicolon comment now, and help\\Inix.md says so. A line beginning with a number sign stays part of the value, since a Markdown heading begins that way; the writers fence every multi-line value, so nothing they wrote reads differently.

## 1.72.8 -- 12 October 2026

- **push says when a large upload is under way.** A 67 MB catalog takes minutes to commit and upload, and push said nothing in that time, so a log copied while it ran read like a hang to an auditor. When a large file named in RepoFiles.txt is going up, the console now says it can take several minutes, and the log stamps the start of the commit and of the upload, as it already stamped the finish.

## 1.72.7 -- 12 October 2026

- **kdpSubmit names the book, never guesses it.** With one answers file a bare run used it, so the run meant to republish two corrected music books opened Blind Vibe Coding, the only book on file (it changed nothing: every field was already right, and KDP would not open the Content tab of a book with an update in review). With more than one book on file, a run without --book now does nothing and lists the command for each.
- **A live book's manuscript can be replaced without touching anything else.** An answers file may keep, exactly as KDP holds them, the Details tab (keepDetails = Yes: the run starts at Content), the Pricing tab (keepPricing = Yes: nothing on it is clicked, since pressing All territories or the lending box would change a setting already right), the cover (coverFile = Keep KDP's cover) and the AI-generated content answers (aiContent used = Keep). The last matters for books whose text tools and image tool KDP holds separately: the single tools answer would have put the text tools in the image box. A kept book still needs its kdpTitleId and title, so the Bookshelf row is found and its status checked.

## 1.72.6 -- 12 October 2026

From audits of the help guides, the podcast directories and Tech Training, each finding checked against the published pages before any change.

- **Every finished page now declares its language, has a main landmark and a labeled contents list, and holds only links that go somewhere.** scripts\\fixEncoding.py gains finishPage beside the heading rule, so every Homer build applies it. Repeated IDs are made unique; a link to an anchor the page lacks is repaired when exactly one ID matches it but for punctuation or a numeric suffix, and otherwise becomes its own words; empty links are removed; a bare domain gains https://; Markdown inside an address yields the address inside; and an address relative to a publisher's site, which no reader of the page can reach, becomes its own words. A page is changed only where a rule applies, and a finished page comes back unchanged. On the published help guides it repaired 879 links, made 849 repeated IDs unique and removed 11,409 empty links; 8,810 links to anchors that never came with their articles became text.
- **scripts\\fixPages: one page finisher for every collection.** Version 3 lived in AppHelpGuides; the kit's version 4 rebuilds each page from its .md and finishes it, or with --pages finishes the published pages as they are, and logs to the collection's logs folder. A page with no title of its own takes its first line as its title -- version 3 titled the podcast announcement "Help guide". A collection's data\\linkFixes.inix holds verified corrections, so a fix survives the next build. AppHelpGuides and PodcastDirectories keep a small launcher, not a copy.
- **buildGuide resolves a publisher's relative links, and keeps text that names a tag as text.** A Zendesk article's own address now resolves its relative links exactly; without an address, a relative link keeps its words and drops the dead link. A publisher's sentence about heading tags had become real level-one headings on five guides (Calibre, Craigslist, HumanWare, Kindle Direct Publishing, Org Mode); text outside a code block now writes "<" as &lt;.

## 1.72.5 -- 12 October 2026

- **push publishes a large file that RepoFiles.txt names exactly.** Anything staged over 10 MB still stops the commit, since such a file was fetched, built or recorded, and the guard exists because 480 fetched voices were once swept in by a folder line. But a project may mean to publish one: DbDo ships its 67 MB RadioTrail catalog, and the repository now carries it too. A RepoFiles.txt line naming that one file, not a folder holding it, is the deliberate choice, and it passes up to GitHub's own limit of 100 MB. Over 100 MB, push stops rather than letting GitHub refuse the push.

## 1.72.4 -- 12 October 2026

The cache that lets a cycle skip unchanged work had three faults, found from the logs of the day's cycles, where the four sample programs were built four times with none of their sources changed.

- **A save no longer erases what others recorded.** fingerprint.py wrote back the whole store as it stood when it was opened, so a process opened earlier and saved later erased every record made in between. checkHomerDev opened the store, recorded each sample it built, then saved its own pass over them; the next build found four programs it had no record of and rebuilt them all. A save now rereads the store and writes only the entries it changed. Every script that uses the cache gains this, in every Homer project.
- **A pass is recorded for the files as the check left them.** check and checkHomerDev recorded the fingerprint taken before they ran, but a passing check runs builds that rewrite programs and generated files, so the next check, a minute later in release, found the files changed and ran in full: DbDo was compiled three times a cycle. Now release reuses push's pass.
- **A build product is not an input, and a check rebuilds only what changed.** FruitBasketPy rebuilt every cycle because version.py, which each Python sample's build writes naming itself, was counted as one of its sources; version.txt is the source. And checkHomerDev cleaned and rebuilt all four samples whenever it ran; it now builds only those the cache does not call current, and cleans only what it will build. --fresh and --deep still build everything from clean.

## 1.72.3 -- 12 October 2026

- **The chat no longer vanishes after a spoken question.** Two faults together. Lbc's runWithButtons replaced a dialog's own default button with its first footer button, so Enter in the question box pressed Close, not Send; and when the chat closed while Whisper was still writing down a question, the transcription thread reached for the closed dialog, and the error ended HomerDev on the spot. The log stopped right after Whisper's line, with no session end. Now a default the dialog sets is kept, for Enter and Control+Enter (Lbc, so every Homer app gains it on its next build); both chat workers are guarded and set aside anything that arrives after the chat closed; and closing the chat stops the listening and the recorder, and is logged.
- **A crash is always written down.** Log.start now records any error nothing caught, with its stack, before the program ends. Every Homer program that keeps a Log gains this.
- **connectAI takes away only its own links, and says when linking failed** (from an audit, both reproduced first). --remove removed any skill link of a kit skill's name, so another tool's link was disconnected too; it now removes only links into the kit, judged by whole folder names, so a folder such as HomerDevOld is not mistaken for the kit. And a tool was reported connected before a single link was tried; now a tool whose links failed is reported as not fully connected, with the count, and connectAI ends with code 3.

## 1.72.2 -- 12 October 2026

- **checkDb logs in the project's logs folder.** It wrote each database's log in a logs folder beside the database, so checking DbDo made a logs folder inside templates\\RadioTrail, twenty-four logs deep by 11 October, outside the project's logs and against the Homer pattern. A database inside a project now logs to that project's logs folder as `<Project>-checkDb-<Name>-<stamp>.log`; the project is the nearest folder above the database holding a build script or RepoFiles.txt. A database outside any project still logs beside itself. The log is opened for appending, so two checks in the same second no longer overwrite each other.
- **Four more help estates in makeHarvester:** edX (its learner and business help centres, one volume), Skillshare, MasterClass (each of its product sections) and The Great Courses Plus (its one FAQ page). Every seed was seen answering before it was written, and each fence is tested against addresses it must take and refuse, its own seeds included.
- **makeHarvester's chassis had every backslash doubled,** so each harvester it wrote found no links on any page and crashed writing its manifest: a pattern read `href\\s*=` and matched nothing, and a line ending read as the four characters backslash-r-backslash-n. The four learning-platform harvesters showed it on their first run. All seven lines are corrected, and makeHarvester now TESTS EVERY HARVESTER IT WRITES -- loading it, finding links in a sample page, and writing a manifest -- and refuses to call one written that fails. All 122 pass; today's broken ones fail it.
- **buildGuide's bare-address gate skipped the front matter.** It flagged each guide's own license address, which the builder itself writes, so every guide built here failed that gate.

## 1.72.1 -- 11 October 2026

- **The Results box's AI line reads as it should.** The first install to connect the AI tools said "Claude Code and Gemini CLI and Antigravity", the Gemini entry's own "and" running into the list's; it now says "Claude Code, and Gemini CLI with Antigravity".
- **createHomerDevRepo leaves RepoFiles.txt.** Both of its files were listed but in no folder and not in git, so every build warned about them since 1.70.1 began restoring listed files.

## 1.72.0 -- 11 October 2026

- **The setup program connects the AI tools; the dialog's button is gone.** Telling Claude Code, Codex, Gemini CLI and Antigravity where the kit is was a button in the HomerDev dialog; it is now a step of the install. connectAI runs hidden, as the person who started setup, since it writes into their own profile, and writes one line naming what it connected, which the Results box shows -- or says that none was found, or that Python is needed first. An earlier setup's line is cleared at the start, so it is never reported as this one's. Walks 2 and 8 and the guide say so.
- **The Results box reports every component.** Its list still named the first eight of 1.66.0's ten, so Ace by DAISY, EPUBCheck, Git, GitHub CLI, Java, Node.js, Python, Tesseract and Whisper never said what happened to them; all seventeen now do, and the model's line says it answers questions about the kit, not that it translates.

## 1.71.1 -- 11 October 2026

- **The leftover Samples folder is removed, as 1.69.2 meant.** Its removal failed with "cannot access local variable 'shutil'": an import of shutil further down the same function made the name local to all of it. That import is gone, since shutil is imported at the top. Tested: the folder is removed and logged.
- **The 60-minute build of 11 October was a one-time cost.** tidy's deletion took the help folder's spoken tutorials with it, which the kit's zip does not carry, since the build makes them; so all ten walks were spoken again, though only walk 2 had changed. The next build speaks only what changed.

## 1.71.0 -- 11 October 2026

- **A skill for adding a library: homer-library-source.** bookFido's five libraries were added the same way, and the NLS harvest, the newest, touches 26 functions. The skill writes that down: research where a library lives and how Windows can reach it, from a real sample, before any code; choose a browser, file or API source; build the ten touch points from the opening dialog to BookTrail; the rules every source keeps; and how to prove it. Apple Books is the worked example: its library lives in Apple's apps, so its candidate routes -- the Mac's library database copied across, Apple's purchase history in a browser -- are listed as unconfirmed until seen on the user's own devices.
- **Claude Code runs clean, after The Chat Place.** Kelly Ford's AIChat, the source of The Chat Place, strips the variables a host Claude Code session sets (some make a child wait for the host's login) and those that would move a turn off the subscription to per-use billing or another endpoint, such as ANTHROPIC_API_KEY. HomerDev's chat now does the same, by name and by family, and names its session "HomerDev questions" on every turn, so Claude's own session list shows it. Its question already went on standard input, never on the command line, which is the protection behind The Chat Place's refusal of the npm claude.cmd.

## 1.70.2 -- 11 October 2026

- **tidy no longer deletes the kit.** On 11 October, after HomerDev was installed, the HomerDev variable named the copy in Program Files. tidy, run in C:\\HomerDev, recognized the kit, but then compared it with that installed copy, found its files byte for byte the same, and deleted 235 of them as "stray kit files" -- the shared C# and Python classes, the skills and agents, the help, the templates, build.cmd, RepoFiles.txt and checkHomerDev.cmd -- so the cycle stopped with "checkHomerDev.cmd is not in this project". This is also the likeliest way exec\\conversions.inix went missing before. A folder that is a kit itself is now its own kit, so every test that skips the kit holds; and of several kits found, the newest is taken, so an older installed copy never feeds files into an app. Tested with the HomerDev variable naming a second kit: nothing in the kit removed, and a real stray in an app still removed. Unarchiving this kit's zip into C:\\HomerDev puts every deleted file back; the build restores exec\\conversions.inix from git, as it did at 16:27.
- **The new install scripts no longer print their comments.** installAce, installEpubCheck, installGit, installGitHubCli, installJava, installNode and installPython began with their rem lines and turned echo off only after them, so the finish page's windows showed every comment as a command.
- **Confirmed by a speech history and its log:** asked by voice, the chat wrote the question down, said "10 seconds" while waiting, answered in 16 seconds, and spoke the answer; Claude Code was found and offered.

## 1.70.1 -- 11 October 2026

- **The build restores what the repository carries.** exec\\conversions.inix, the conversion engine's route table, went missing from the kit's folder, and every build after it failed its conversion test; the error 1.69.2 began logging named it at once ("no conversions.inix beside exec\\Python"). Each single file RepoFiles.txt names that is not on disk is now taken back from the last commit, said and logged; one git lacks as well is logged as a warning. Tested in a scratch repository with the table force-added, as the kit's own is.
- **The fruit baskets stayed built.** The 16:16 build skipped all four samples as unchanged, the first build since 1.69.0 to do so.

## 1.70.0 -- 11 October 2026

- **Asked by voice, answered by voice.** An answer was written into the conversation but never spoken, even to a question asked aloud. Now a question sent as heard is answered aloud as well as in writing, and Speak answers speaks every answer. Send when heard is on by default, so a spoken question needs no key.
- **Claude Code can answer.** When it is installed (claude on the PATH, in .local\\bin, or from npm), Ask with offers it beside the local AI. It runs headless in the kit's folder, where CLAUDE.md and the skills describe the kit, in plan mode, so it reads and changes nothing; the question goes on its standard input, so no character in it can break the command; and the dialog is one conversation, named with --session-id and continued with --resume. The button is now Ask an AI.
- **Keys after The Chat Place**, Kelly Ford's accessible companion for Claude Code: Control+Period stops waiting (a late answer is set aside, and Claude Code is ended), Control+Shift+R says the last answer again, Control+Shift+C copies it.
- **Progress that leaves a trace.** Each ten-second update also sounds a soft tick and is logged by name, so a log shows whether it ran even if the speech was not heard. On 11 October the updates were reported unheard; the code was right, so the likeliest cause is an older installed copy, which the title's version now makes easy to check.

## 1.69.2 -- 11 October 2026

- **A failing conversion test now says why.** Two builds stopped with "the conversion test" failed and the log held only "testConversion exit 1": the test's standard error, where a crash writes its traceback, was captured and dropped. Every line of it is now in the log, and its last line is said.
- **The setup program ships no build leftovers.** A Samples folder at the kit's root, left from an older layout, held PyInstaller's work folders, and the setup program installed them. The build now retires that folder, and the setup program leaves out any root Samples folder and PyInstaller's work files.
- **Program output is quoted, not judged.** check.py logged a program's output at ERROR whenever it held the word FAIL, so extCheck's help, which lists its FAIL verdicts, put 123 ERROR lines into a check that passed. Output is now logged at INFO; the check decides pass or fail as before.

## 1.69.1 -- 11 October 2026

- **The developer's own tools are components too: Git, GitHub CLI, Node.js and Python.** HomerDev recommends all four -- push and release use Git and gh, the kit's scripts are Python, Ace by DAISY runs on Node.js -- so its setup program now offers them, seventeen components in all, alphabetically. Each script asks winget by every package id the tool is known by (Node.js as OpenJS.NodeJS.LTS or OpenJS.NodeJS, Python as 3.14 or 3.13) and upgrades the one found, so a copy registered under one id never gets a second beside it; Reinstall forces the same id. installAce now calls installNode rather than keeping its own copy of that logic. EdSharp's older installNode, installPython and installGitHub were the starting point; the kit's follow the shared pattern instead.
- **installModels.cmd is in the kit at last.** The setup program's model entry, for the chat's qwen2.5:7b, named it from 1.66.0 on, but it was never here, and the entry's "skip if it does not exist" flag hid that: it did nothing, in silence. It takes the models to fetch as arguments, defaults to the chat's, finds Ollama in its own folder when the PATH does not show it yet, and relies on ollama pull, which downloads only the layers that changed.
- **The kit's check names any script the setup program runs that the kit lacks**, so that cannot happen again. Tested both ways.

## 1.69.0 -- 11 October 2026

- **The fruit baskets are no longer rebuilt every cycle.** checkHomerDev, which push runs, builds every sample from clean, and a compiler stamps each program with the time, so the program it left differed byte for byte from the one the build had recorded; the next build saw "FruitBasketCs.exe changed since it was made" and rebuilt all four, with nothing changed. A sample the check builds is now recorded in the same cache, from the build's own list of what a sample is made from. Tested: build, a clean rebuild by the check, then a build that built nothing.
- **The book tools are machine-wide components, with version comparisons.** HomerDev's setup program now offers Ace by DAISY, EPUBCheck and Java alongside the other ten, each worded Install, Update or Reinstall by what is there. installJava asks winget for Microsoft's OpenJDK 21 by package id, not a java on the PATH, which an older Java 8 can answer for. installEpubCheck puts EPUBCheck, which has no installer, in %ProgramFiles%\\EPUBCheck, and downloads only a release newer than its version.txt. installAce installs Node.js if npm is missing, compares npm's latest Ace with the installed one, and installs only a newer one. buildBooks uses the machine-wide EPUBCheck when it is there, still compares it with GitHub's latest every toolRefreshDays, and says what updates it.
- **Kindle Previewer is left to buildBooks, on purpose.** winget's Amazon.KindlePreviewer is version 3, which Amazon no longer supports; version 4 installs as an app package winget does not list, and keeps itself current. A finish-page entry would have offered to install version 3 over version 4. buildBooks already finds version 4 first, installs with winget only when nothing is there, and runs version 3's own update weekly when it is all there is.

## 1.68.1 -- 11 October 2026

- **The HomerDev dialog says its version as it opens**, in its title. On 11 October its progress updates and Voice button seemed missing because Alt+Control+Shift+D opened the copy setup had installed, 1.66.0, while the kit had moved on to 1.68.0; both features were built, and the v1.68.0 setup program carries them. F11 in the dialog, or the latest setup program, brings an installed copy up to date.

## 1.68.0 -- 11 October 2026

- **Ask by voice, in the HomerDev dialog's chat.** Voice (Alt+V) records a spoken question and Whisper writes it into the Question box, all on this computer. It follows the convention of Windows+H voice typing: the same key starts and stops; silence after speech, about a second and a half, also stops; Escape throws the recording away and keeps the dialog open. Rising and falling tones, not speech, mark the start and the end, so the screen reader is not recorded into the question. The dialog then says what it heard, for the person to correct and send; Send when heard sends it at once.
- **Voice.cs, a new shared class**, so any Homer app can do the same: VoiceRecorder records 16 kHz mono through Windows' own waveIn, judges speech against the room's noise floor a tenth of a second at a time, and writes a WAV; Voice.transcribe runs whisper-cli on it, finding Whisper and its model where the Homer installers put them. Polled from a timer on the window's thread, so no callback thread touches the window; a final pass after the microphone is reset collects without requeuing, so no buffer is freed while Windows holds it.
- **Why a key, not a wake word (researched 11 October 2026).** Starting by a spoken word needs a wake-word model; the free one, openWakeWord, licenses its trained models CC BY-NC-SA 4.0, for non-commercial use only, which does not fit the kit's MIT license, and the strong alternatives are commercial. Whisper (MIT, via whisper.cpp) is already a Homer component.
- **The guide lists all seventeen C# classes.** It said "Twelve modules" and described ten; Elevate, Media, MediaPlayer, Mpv, Ollama, Paths and Voice are now listed, alphabetically, each checked against its own file.

## 1.67.0 -- 11 October 2026

- **Any project's AI assistant finds the kit: scripts\\connectAI, and Connect AI tools in the HomerDev dialog.** An assistant started in a person's own project knew nothing of the kit unless told each time. connectAI, run once, puts a short pointer to the kit -- where it is, and to read its AGENTS.md first -- in the personal instruction file of each AI tool on the computer (Claude Code's .claude\\CLAUDE.md, Codex's .codex\\AGENTS.md, Gemini CLI's and Antigravity's .gemini\\GEMINI.md), between marker lines it alone writes, and links each of the kit's skills, as a Windows junction, into each tool's personal skills folders (.claude\\skills; .agents\\skills and .codex\\skills; .gemini\\config\\skills and .gemini\\antigravity\\skills), so they are always the kit's own. Only tools whose profile folder exists are touched; a skill folder of the person's own is never replaced; --check reports, and --remove takes everything out and leaves each file exactly as it was. Tested both ways, including a person's own skill of the same name and their own instructions in the same file. The locations were checked against each tool's documentation and current reports on 11 October 2026.
- **The guide says what to tell an AI**, in a new chapter, "Telling your AI about HomerDev": connect once, or one sentence each session; examples of requests; and each tool's own way, including Claude Code's plugin. AGENTS.md says how to find the kit by itself, and llms.txt names connectAI.
- **The chat says it is still thinking.** Every ten seconds of waiting, it says how long, briefly, and the status line says the same; when the answer comes, how long it took. On 11 October a question met silence until "Answered", heard after its asker had moved on. The model is now asked for plain text, and any Markdown it writes anyway -- asterisks, pound signs, code ticks -- is removed before the answer is shown, since a screen reader read them aloud.
- **The tutorials cover the dialog and the AI connection.** Walk 2, Install and Launch, now installs with the setup program and its finish page, names C:\\HomerDev as the command-line choice, and opens the HomerDev dialog, searches it, runs the fruit basket from it and tours its buttons; it had said the kit is never installed in Program Files. Walk 8 connects the AI tools and says what to type, with and without connecting. Both stay under five minutes; reader lines not yet heard live carry the note asking for a live run.

## 1.66.1 -- 11 October 2026

From a follow-up audit by another AI, read against the logs of that day.

- **One cycle per project at a time.** Two cycles of the same project overlapped: an older cycle's release found an installer a newer, failed build had just written. build_release now takes a lock, a folder in %TEMP% named for the project, and a second cycle of that project refuses to start; different projects still run side by side. A lock older than four hours, left by a window that was closed, is cleared and logged. The lock is released on both exits.
- **An acceptance file that runs nothing fails.** FileDir's accept.inix stated its acceptance in prose, with no runnable check, and was reported as not checked release after release. A file present but holding no [check] with a Run line now fails the check; an app with no accept.inix is still reported as not checked. Every app's file was counted first: only FileDir's had none, and it is rewritten with sixteen runnable checks.
- **The setup program survives a failed build.** Inno removes its output before writing, so a failure left none. HomerDev_setup.building.exe now replaces HomerDev_setup.exe only when complete, and "EndUpdateResource" (error 110) is retried at most twice, ten seconds apart.

## 1.66.0 -- 11 October 2026

The kit gets a program, a setup program and a standard place: the kit now shows what it holds, and uses its own classes to do it.

- **The HomerDev dialog**, exec\\HomerDev.exe, opened by Alt+Control+Shift+D after setup. It lists everything the kit holds -- documents, the plugin, samples and their sources, scripts, shared code in both languages, skills, subagents, templates -- each with a line saying what it is, and opens the one chosen: a page in the browser, a sample program to run, any other file in a reading window. Its buttons play the kit's ten tutorials in the Homer Player; explain the inix format and show what the kit's own reader makes of an example; explain Layout by Code, then open the dialog that very code builds; and ask the local AI through Ollama, which is first given llms.txt, AGENTS.md and the list of the kit's files with their paths. F11 checks for a newer HomerDev. It is built only from kit classes: Lbc, MediaPlayer, HelpDialog, Ollama, InixCodec, Elevate, Paths and Log.
- **HomerDev_setup.exe** installs the kit to C:\\Program Files\\HomerDev, with the desktop hotkey, from HomerDev_setup.iss, which follows the shared installer pattern and passes its check. Its finish page offers every component any Homer app offers -- ExifTool, ffmpeg, ImageMagick, mpv, Ollama, Pandoc, PDF tools, Tesseract, Whisper and yt-dlp -- and the AI model the chat uses, each worded Install, Update or Reinstall by its state; there are no JAWS scripts or NVDA add-on, since the kit has none. It sets the machine-wide HomerDev variable only when none is set, so a developer's own copy, such as C:\\HomerDev, stays the kit every app builds against. Unzipping the kit anywhere still works the same.
- **The build makes both**, exec\\HomerDev.exe after Homer.dll and the setup program last, since it ships everything; each is skipped when nothing it is made from changed. Inno Setup is installed with winget when missing, as every app's build does.
- **The kit is still the kit** with a program and an installer of its own: kind.py now lets HomerDev.cs and HomerDev_setup.iss stand at the kit's top, while any other installer or program, such as DbDo's after a kit zip was unpacked into C:\\DbDo, still makes a folder that app. It also names a folder's own installer first. Tested on four layouts.
- **One copy of each component's install script, in the kit.** They lived only in the apps, and diverged: four versions of the Pandoc script, two of ExifTool's and two of PDF tools'. The kit's scripts folder now holds one of each, taken from the app whose copy was most complete, for HomerDev's setup and, next, for every app's. FileDir's PDF tools script, taken here, could not install anything: on a computer with no Python it said Python was installed and failed, and its install block sat under a label defined twice, which nothing reached. Its three paths -- install, update, reinstall -- are now each reached.
- **Tidy no longer crashes on an installer's excludes that hold a backslash.** Adding build leftovers to an installer's Excludes passed the new list to re.sub as a replacement pattern, so a path such as \\logs\\* read as an escape code and tidy stopped with "bad escape". The list is now inserted as plain text. Found by running tidy on the kit with its new installer.
- **Documents**: the guide's Install the kit gives both ways, setup or the zip, with C:\\HomerDev suggested for shorter paths at the command line, and a new chapter describes the HomerDev dialog; the ReadMe and Hotkeys say the same.

## 1.65.34 -- 11 October 2026

Work is done when what it depends on changed, and not otherwise. One cycle of the kit built the four samples three times -- in its build, in push's check and in release's check -- and ran the 42-second conversion test every build, with nothing changed.

- **One shared cache, scripts\\fingerprint.py.** A job's fingerprint is one SHA-256 over its input files (by relative path and content) and any extra text, such as a tool's version; it is current when that matches the fingerprint recorded after its last success, and its outputs still exist unaltered. A changed input, a missing or altered output, or no record runs the work, and only success is recorded, so a failure is always retried. Each file's hash is remembered with its size and date, so an unchanged tree is not read again. It also answers when a tool is due to be checked on the web. The store is exec\\fingerprints.json, beside the outputs and never in git; deleting exec makes everything run. Batch files use it as `python scripts\\fingerprint.py check|record <project> <key> --in ... --out ...`.
- **The samples build when they changed.** Each sample's inputs are its own source, its build script, the version files and the kit code it compiles in -- exec\\CSharp for every sample, exec\\Python too for the Python ones -- and its output is its program. Tested: an unchanged build built none; one edited source rebuilt one sample; a change to the kit's Python rebuilt the two Python samples; a deleted program rebuilt just that one.
- **The conversion test runs when a route could have changed:** the test, the kit's Python code, the routing table, or a converter on this computer, named by path and date so an upgrade counts. A failing result is never reused.
- **checkHomerDev and check reuse a pass for exactly the same inputs.** push and release both run the check; release now reuses push's pass when nothing changed between, and the evidence report says so, with when it passed and the fingerprint. `--fresh` runs every check anyway, as do checkHomerDev's --ui, --deep and --no-clean and check's --build; a failure clears the record.
- **buildBooks says what it knows about each tool.** It already kept each tool's path and version for seven days, in %LOCALAPPDATA%\\MyBooks\\data\\toolCache.json, but logged nothing when it had no record, so a first run and a lost record looked alike. It now says when it has no record, and when it writes one and for how long it holds. On 11 October Ace's check took 22 seconds (npm's folder, Ace's version, npm's newest); with a record, none of that runs.

## 1.65.33 -- 11 October 2026

- **Launch after setup works on a first install.** The installer template's Launch box wrote its marker into %LOCALAPPDATA%\\<App>\\logs before anything had made that folder -- setup makes it later, when it keeps its log -- so on a first install the marker failed (cmd exit 1, in bookFido's setup log) and the program did not start. The marker line now makes the folder first. Found by an audit of bookFido by another AI; Templates\\_APP__setup.iss and the six installers that copy it are fixed, and each still passes the installer pattern check.

## 1.65.32 -- 11 October 2026

Four high findings from an audit of the kit by another AI, each fixed with the audit's own closure test.

- **Tidy never commits or pushes.** With a tracked stray, tidy staged everything, committed and pushed before push had run the check, so a failing check could not stop what tidy had published, and a failed git step still let tidy succeed. Tidy now only untracks the stray (the file stays on disk), and a failed untrack fails tidy; push commits it after the check. Tested on a scratch repository: the remote stayed unchanged and no commit was made. Tidy also logs each phase, since a tidy that stopped after "Named by the project" on 11 October left no clue where.
- **The kit's check runs checkHomerDev.** scripts\\check said "run checkHomerDev instead" and returned 0, so release reported "The check passed" for the kit with no check run. It now runs checkHomerDev and returns its exit code; a missing checkHomerDev fails. Tested with a stub failing, passing and absent.
- **Required checks fail closed.** A build whose voices or tutorial audio failed said "The kit is complete"; it no longer does. The database check counted a failure only when its output matched a phrase, so a crash escaped it; it now trusts checkDb's exit code, treats a missing checker, timeout or crash as a failure, and checks every database rather than the first twenty. Tested with 21 databases and a malformed one.
- **A running build_release is never overwritten.** The kit's build rewrote every sibling project's build_release.bat that differed, even one running a cycle at that moment. It now only creates a missing one, and upgrades once a runner from before this version; every runner copies the kit's newest over itself on the line it exits by, which Windows reads whole before running.

## 1.65.31 -- 11 October 2026

- **The samples log in the kit's logs.** The four fruit-basket build scripts wrote their logs in Templates\\samples\\logs, outside the kit's logs folder, so a zip of logs left them out. They now write logs\\<Sample>-build-<stamp>.log at the top of the kit; a copy of a sample elsewhere logs beside itself. The kit's build moves any old sample logs into logs and removes the empty folder.
- **A sample that fails to compile says why again.** checkHomerDev read Templates\\samples\\build<Sample>.log for compiler errors, a name no build writes any more, so a failed sample build reported only its exit code. It now reads the newest <Sample>-build-<stamp>.log in logs.

## 1.65.30 -- 11 October 2026

- **Tidy keeps what the kit places.** Tidy took any file its project's lists did not name for a stray, including build_release.bat, which the kit writes at every project's top and which was running tidy at the time: DbDo's cycle ended in silence five times on 10 and 11 October, and scripts\\kind.cmd moved into notes on every run. build_release.bat and every kit tool in scripts now belong in the folder survey; git's whitelist is decided as before. `tidy --selftest` proves it in a scratch folder -- build_release.bat and a kit tool stay, a real stray still moves -- and fails the old behavior; the kit's build runs it as a gate.
- **Four scripts, gates inside.** build_release ran check as a fifth step. It now runs build, tidy, push and release only; push runs the project's check before it stages anything (checkHomerDev for the kit, scripts\\check for any other project) and commits nothing when it fails, and release runs it again before it tags. The build-release skill, AGENTS.md and the ReadMe say so.
- **Book scripts, from an audit of MyBooks by another AI.** buildBooks never replaces a manuscript with an older copy from a sources folder: an identical copy is removed, a different one is kept in notes and the conflict logged (the audit's reproduction now keeps the newer text). buildBooks refuses an unknown option or a --book with no name before doing anything. Its build fingerprint now reads the project's own templates where they are used. A failed build keeps the last EPUB: the new one is made as <name>.building.epub and replaces the old only when finished, tested with Pandoc succeeding, failing and succeeding again. kdpUpdate compares the build fingerprint, so a template fix with an unchanged manuscript is sent; builds only after its options pass, only the books named, and none for --list, --survey or --record. kdpSubmit reads each marketplace's price_vat_inclusive field alone, ending the false warnings that every price was blank.

## 1.65.29 -- 11 October 2026

- **The conversion table is published.** exec\\conversions.inix, the routing table conversion.py reads, was never pushed: .gitignore keeps all of exec out of git except its CSharp and Python folders. So the kit on GitHub had the conversion module without its table. RepoFiles.txt now names it, and tidy's whitelist puts it back, tested with git on a copy.
- **testConversion fetches pdfminer.six, and does not ask recognition for headings.** 1.65.28 began fetching pypdfium2, which made the text-recognition engine available. With pdfminer.six still missing, PDF to Markdown then fell past the structure route to recognition, which reads a picture of each page and so keeps no headings, and the build failed on "no heading". pdfminer.six is now fetched too, so the structure route runs, and the recognition route is held to the marker word alone.

## 1.65.28 -- 11 October 2026

- **One check and one push per cycle.** For the kit, build_release's release step was releaseHomerDev, which ran checkHomerDev and push again right after the cycle had run both; on 11 October each ran twice. The cycle now calls release directly, as for every project; releaseHomerDev remains the one command for releasing the kit by hand.
- **testConversion fetches its sample packages.** Without pypdfium2 it could not make the scanned-PDF sample, and said so. It now installs pypdfium2 and Pillow with its own Python when missing, each attempt logged.

## 1.65.27 -- 11 October 2026

- **releaseHomerDev passes -SkipCheck only when release takes it.** release.ps1 belongs to a separate project and is not in git. The copy in scripts on 11 October had no -SkipCheck, so PowerShell refused the parameter and kit 1.65.26 was pushed but never tagged. releaseHomerDev now asks release.ps1 first, passes -SkipCheck only when it is declared, and logs which.
- **releaseHomerDev writes in logs,** as `HomerDev-releaseHomerDev-<stamp>.log`, not beside itself.
- **Old logs move into logs.** The build moves checkHomerDev.log, releaseHomerDev.log, scripts\uiCheck.log and evidence-kit reports from their old places into logs, each move logged, rather than leaving them where a zip of logs misses them.

## 1.65.26 -- 11 October 2026

- **uiCheck runs only when asked.** build_release runs checkHomerDev as the kit's check, and checkHomerDev started every fruit-basket sample and pressed its keys, so windows opened in the middle of an unattended build and took the screen reader's focus. The programs check is now reported as not checked unless `checkHomerDev --ui` asks for it; nothing else runs uiCheck.
- **uiCheck finds each sample by its program, and closes every copy.** It held each sample by the process it launched. A one-file PyInstaller program starts a launcher, which starts the program as a second process, so the Python samples' windows were never seen and never closed; and a sample left open took each new launch by the one-copy rule. Windows are now found by the name of the program that owns them, looked up again at each step; every copy is ended before a test and after it, each logged; a failure inside UI Automation is named as one; and a list reporting lists of lists is flattened, which had failed with "expected str instance, list found".
- **checkHomerDev and uiCheck write in logs,** as `HomerDev-checkHomerDev-<stamp>.log`, `HomerDev-evidence-<stamp>.md`, `<Project>-uiCheck-<stamp>.log` and `<Project>-evidence-ui-<stamp>.md`. Written at the top of the kit, they were missing from a zip of the logs folder.
- **The kit's build no longer rewrites its own running build_release.** Windows reads a running batch file a piece at a time, so replacing it mid-run could make it execute garbage. The kit's copy now replaces itself on its last line, which Windows reads whole before running; projects' copies are written by the build as before.

## 1.65.25 -- 10 October 2026

- **A book build no longer pauses over tools it already has.** buildBooks searched the disk for Java and ran every Java it found, and searched for npm, started Node and searched for Ace, before reading the stamp that said Ace had been checked days ago. Each tool's path, version and check time are now kept in toolCache.json in the per-user data folder; while the record is younger than toolRefreshDays and its files exist, the tool is used at once, with no search and no process started. Only an old or broken record looks again and asks npm whether a newer Ace exists, installing only a newer one. A check is recorded even when npm or Kindle Previewer's -update fails, so a failure waits for the next period instead of costing every build. Tested: a fresh record is used, a record whose files are gone or that is eight days old is set aside, and no record means a search.
- **build_release is the kit's, and checks before it pushes.** Each project's build_release.bat was its own hand-made copy. scripts\build_release.cmd is now the one copy, and the kit's build writes it as build_release.bat at the top of the kit and of every project beside it, writing only when it differs, each logged; tidy and the kit's LocalFiles keep it local. It runs build, tidy, check, push and release, stopping at the first that fails: the acceptance checks used to run only inside release, after push had sent the code to GitHub. It writes logs\<Project>-build_release-<stamp>.log with the environment and each step's exit code and time, and ends with one line naming each step and its time. homer-build-release, AGENTS.md and the ReadMe describe the cycle.

## 1.65.24 -- 10 October 2026

- **Routes for AI agents.** The kit's skills reached only Claude Code working inside the kit's own folder. AGENTS.md now tells any agent -- Codex, GitHub Copilot, Gemini CLI, Claude -- what the kit is, how to use it from another project, where things are, which of the seventeen skills to read for which task, the two subagents, and the rules every agent follows; CLAUDE.md imports it, GEMINI.md and .github/copilot-instructions.md point to it, and llms.txt indexes the skills and documents.
- **The kit is a Claude Code plugin.** .claude-plugin/plugin.json makes the skills in .claude/skills and the agents in .claude/agents one plugin, homer-dev, and .claude-plugin/marketplace.json offers it from the repository: `/plugin marketplace add JamalMazrui/HomerDev`, then `/plugin install homer-dev@homer-dev-kit`. The skills stay in one place; the manifest points to them. Each build writes the kit's version into both files.
- **Two subagents, each for a review that would crowd a conversation.** homer-auditor audits projects against the kit -- installer pattern, tutorials, encoding, checks -- and reports, changing nothing; homer-listener reads tutorial walks against the app's real announcements and reports every reader line a screen reader would not say. No hooks or MCP servers: the builds already run every check, and nothing needs an outside service.
- **The check keeps the routes true:** every route present, both JSON files parse and carry the kit's version, every skill listed in AGENTS.md and llms.txt, every subagent's front matter naming it. The files other programs read keep UTF-8 without a byte order mark, listed in KeepEncoding.txt, which check now honours as fixEncoding does.

## 1.65.23 -- 10 October 2026

- **The reader speaks concrete words, and checkTutorial says so.** Many walks gave the reader a description in place of speech -- "(the current control, with its state and position)", "(the next record, its first column first)" -- which the template's walks began and every app copied; and the template's User Interface walk used one screen reader's name for a voice, "message voice". checkTutorial now fails a reader line in parentheses, the words "message voice", a template CHANGE ME left in a reader line, and an Overview that does not remind of Insert plus Up Arrow, Insert plus Tab and Insert plus T, each with a reader line, or that does not say Caps Lock serves in place of Insert. Tested both ways: it fails the old DbDo, EdSharp, FileDir and HomerView walks (37, 10, 9 and 24 problems) and passes every corrected project. The template's walks hold CHANGE ME lines for a new app's author; homer-tutorial states the rules.
- **HomerDev's own walks** follow them: the Overview's reminder of three keys with Caps Lock, the reader's typed words in place of "(each word echoed)", a named silence, and a long line in walk 7 split in two.

## 1.65.22 -- 10 October 2026

- **The installer pattern check reports as "pattern".** It shared the name "installer" with the older check that a function is not defined both in an app and in the kit, so a log line did not say which had run. That older check's failure no longer suggests defining the kit's guard to keep an app's own copy, which the pattern forbids; it says to remove the copy. Checked against the ten projects' latest logs: each passed the older check, and none had yet run the pattern check, which arrives with this kit.

## 1.65.21 -- 10 October 2026

- **One installer pattern, checked on every build.** Every Homer installer was meant to share one Finish page -- the verb (Install, Update, Reinstall) and tick of each box decided by the kit, so pressing Enter installs what is missing, updates what is stale and starts the app -- and to reuse the folder of an earlier install. The rule lived only in the homer-installer skill, and three apps kept code of their own: DbDo judged its JAWS scripts by DbDo's version, so every new installer said Update; EdSharp did not include HomerComponents.iss and asked for the folder on every reinstall; HomerView, like DbDo, kept its own wrappers behind HomerReaderWrappersInApp. check now has an installer check that fails any departure, naming each: no HomerComponents.iss, a folder not remembered (UsePreviousAppDir, DisableDirPage=auto, a fixed AppId), its own screen reader state, wrappers or version stamp, or no Install box for the JAWS scripts. Tested both ways: it fails the old DbDo, EdSharp and HomerView installers and passes the corrected ones, FileDir, HomerScribe, bookFido, 2htm, extCheck, urlCheck and urlFido.
- **An app's own screen reader script, asked the kit's way.** HomerComponents.iss asks the script HomerReaderScript names, by default installScreenReaderSupport.cmd; an app whose support needs more, as HomerView's chaining does, names its own, which answers the kit's question, "state jaws <file>". The verbs and marks come from the kit's one function in every installer.
- **homer-installer states the pattern and the check;** components.md says the kit supplies the screen reader wrappers and how HomerReaderScript works.

## 1.65.20 -- 10 October 2026

- **homer-ui states when a choice is buttons and when it is a list.** A dialog whose whole job is choosing among options built into the program shows them as buttons with runWithButtons, each letter beginning a word, H left for Help, none for OK and Cancel; a pick list is for choices from the data or the session. DbDo's dialogs were reviewed against it and five were changed.

## 1.65.19 -- 10 October 2026

- **buildBooks compares Ace's version before installing it.** Every few days it ran npm install @latest whatever was installed, and npm reinstalled Ace by DAISY and its own copy of Chromium -- minutes of downloading when 1.4.6, the latest, was already there. It now compares the installed version with npm's (npm view downloads nothing) and installs only a newer or missing one, recording the version it checked; between checks it runs nothing at all, not even ace --version, which took 8 seconds. A check that cannot reach npm is tried again at the next build. Tested in five cases: current, within the refresh period, newer, missing and unreachable. The tutorial voices already follow this rule -- taken from exec, never downloaded again, each walk spoken again only when its fingerprint changes -- and their step took 1 to 5 seconds in every app.

## 1.65.18 -- 10 October 2026

- **tidy gives every page one level-one heading.** FileDir's and HomerView's releases failed the headings check although their builds' encoding passes had repaired the pages: HomerView's build.ps1 makes hotkeys.htm after the pass, and FileDir's build runs the pass before refreshing the kit's scripts, so its first build after a kit update ran the old fixEncoding. tidy runs after every build and before every push, already refreshed, so it now applies fixEncoding's own rule to each .htm beside a .md, skipping a library's folders. Tested on HomerView's hotkeys page (17 level-one headings to 1) and a FileDir page (2 to 1), with a library's page and a page without Markdown left alone and a second run doing nothing.
- **push names only what actually leaves the repository.** The step that untracks local files announced every candidate as "no longer pushed", 29 of them kit sources that git add -A put straight back, because the whitelist includes them. The untracking now goes to the log, and push names only a file staged for removal that is still on the disk; HomerScribe's two notes and package files were the real ones.
- **The announcement names the apps HomerDev stands behind:** DbDo, EdSharp, FileDir and HomerScribe, each in a few words, within its single address and grade 8.8.

## 1.65.17 -- 10 October 2026

- **A new announcement.** help\\Announce.md, from September, described the kit as foundations for Windows programs; it now announces HomerDev for building apps nonvisually with AI, in about 300 words of plain paragraphs with no headings or lists in its body, so the same text can be pasted into Facebook, LinkedIn and email lists. It directs readers to one address, the archive of the repository, and says that an AI assistant can examine that archive, take what is relevant and adapt it under the MIT License. checkDocs grades it 8.7; it notes the written-out address, which is deliberate, so it survives a paste.

## 1.65.16 -- 10 October 2026

- **The headings check skips a library's pages.** The check added in 1.65.14 walked into a sample's .venv and failed the kit's own release on wxPython's README and CHANGELOG, which are not the kit's pages. Folders starting with a dot, venv and site-packages are skipped, in check and in the kit's own check.
- **push untracks a file once it is local.** Git goes on staging a file it already tracks even when the whitelist .gitignore leaves it out, so a file newly named in LocalFiles.txt -- DbDo's 77 MB RadioTrail catalog, tracked since its 14-station start -- was staged again and refused as too large. push now untracks each file LocalFiles.txt names that Git still tracks; it stays on disk, and nothing LocalFiles.txt does not name is untracked. Tested with Git: the file untracked and kept on disk, nothing large staged, the commit made, a second run doing nothing.

## 1.65.15 -- 10 October 2026

- **Book editions for other stores.** A Draft2Digital edition of Blind Vibe Coding had been made by editing a copy of the Kindle EPUB by hand, so it would fall behind at the manuscript's next change. buildBooks now builds every edition named in configs\\editions\\<book>-<Edition>.inix beside the Kindle EPUB, from the same manuscript: exact passages replaced, each required to match exactly once or the book is not ready, and every link to a named host made plain text throughout the finished EPUB, citations included. Each edition is checked with EPUBCheck, has its own working folder and audit line, joins the build fingerprint, and keeps a book from being kept when its file is missing. The rules sit outside the book's folder, so the Kindle book's content fingerprint does not change and kdpUpdate, which sends only the Kindle EPUB, does not send it again. Tested by building Blind Vibe Coding's two editions: the Draft2Digital one matches the edition submitted by hand, its copyright page exactly, with no links to Amazon, and the Kindle one is unchanged.

## 1.65.14 -- 9 October 2026

- **One level-one heading on every page built from Markdown.** Nearly every Homer page had two: Pandoc made the front matter's title into a level-one heading, and the document's own `# ` line made another; pages that used `# ` for sections had many, and fixPages version 2, which emptied every title, left two pages with none. One rule now puts each page right, oneTitleHeading in scripts\\fixEncoding.py: a repeated title keeps one copy, an author's single `# ` heading stays the page's heading, only the extra level-one headings move down a level with the headings beneath them, and a page with none gets its own title. Every app's build already runs fixEncoding after converting its documents, so every app gets it with no change of its own; EdSharp, whose build.ps1 converts after the encoding pass, now runs the pass again. The kit's convertDocs no longer replaces a document's title with its file name, and normalizeHomer, makeTutorials, homer-convert's toHomerEncoding (which named fixEncoding its authoritative home) and the blind-creators skill use the same rule; fixPages version 3, for AppHelpGuides and PodcastDirectories, does too. check and the kit's own check fail a page built from Markdown without exactly one level-one heading. Tested on every page in every project: 199 of 199 come out with one, their structure kept.

## 1.65.13 -- 9 October 2026

- **The book wrappers refresh one another.** buildBooks.cmd and kdpUpdate.cmd refreshed only the book tools' .py files from the kit, so the kit's kdpUpdate.cmd, which builds first since 1.65.7, never reached the book project: the old copy there sent books without building, and Blind Vibe Coding was refused as stale. Each of the four book wrappers now refreshes the other three from the kit, never itself, since cmd reads a running batch file as it goes.
- **kdpUpdate says "their"** when several books are unchanged since their last submission.

## 1.65.12 -- 9 October 2026

- **Tutorials.htm uses the newest Pandoc, with a page title.** makeTutorials took the first Pandoc on the PATH, which on the author's machine was an old 2.19.2 ahead of 3.12, and every app's tutorial log warned that the page had no title. It now asks each copy its version and uses the newest, as the kit's other tools do, and gives the page a title from the guide's own heading, as a page title only, so no second heading appears.

## 1.65.11 -- 9 October 2026

- **pptx to PDF works.** The conversion engine hands each route a target ending in .part and renames it on success. Word saves under exactly that name, but PowerPoint adds the extension of the format it saves, so it wrote sample.pdf.part.pdf, and the rename failed with "cannot find the file specified"; the kit's pptx > pdf test failed on every build for a day. Office now saves into a folder of its own under a name with the right extension, and the result is moved to the target. Reproduced with an Office stand-in that saves as Word and PowerPoint do: the old engine failed and left the stray file, the new one wrote the PDF for both.
- **The build names what failed.** A failing conversion route ended the build with "1 sample build failed", which named the wrong thing. The closing line now names each failing part, with the failing routes themselves, such as "the conversion test (FAIL pptx > pdf)".

## 1.65.10 -- 9 October 2026

- **The log summary says "still running"** for a check that has failed a finding but not yet finished, where it said "no totals", which read as if the check had broken. A crash, with its traceback, still says "no totals".

## 1.65.9 -- 9 October 2026

From a conformance audit of eleven projects' logs.

- **check finds the kit's kind.py, however a folder is written.** loadKind searched the app's own scripts folder first and compared folder names as text, so a difference of letter case (c:\\ against C:\\) put the app's stale kind.py ahead of the kit's, and the checks of EdSharp, FileDir and HomerScribe crashed on a kind function they lacked. Kit folders now come first, and a module already loaded from elsewhere is replaced. Reproduced with the 1.65.5 check, which crashed with the same message, and passed with this one.
- **Apps refresh kind.py with check.py.** Five apps name the kit's tools in a written-out list that named check.py but not kind.py; updateAppBuilds now adds kind.cmd and kind.py to such lists too, and DbDo, EdSharp, FileDir, HomerScribe and HomerView carry the change.
- **Tutorials wait for the voices only to speak.** buildTutorials took the machine-wide voice lock before asking whether any walk needed speaking, so HomerView's build, all ten walks current, waited 34 minutes behind HomerScribe's. It now asks first; and an acceptance build (HomerAcceptance set) speaks nothing in every app, as DbDo's and EdSharp's builds already arranged for themselves.
- **makeTutorials writes Tutorials.htm** with Pandoc, in the Homer encoding, so an app whose build converts documents before the tutorial step still has the page; check had failed HomerView for its absence.
- **check's time limit ends the whole command.** A timed-out acceptance build is stopped with every process it started; HomerView's "timed out after 900 seconds" had come thirty-five minutes in.
- **check ignores __pycache__,** Python's own cache, which failed HomerView's layout check.
- **The log summary reports a running check or release as unfinished,** not failed; a crash keeps its traceback and stays a failure.
- **help\\examples, not examples:** the folder of tested projects for blind vibe coders moved into help, since a top-level examples folder shares its first letter with exec.


- **help\\examples: tested projects for blind vibe coders.** A folder in help (moved there in 1.65.9; a top-level examples folder shared its first letter with exec) holds small projects that go with the tutorials in *Blind Vibe Coding*, one folder each, with a ReadMe giving the request each answers. The first is the talking timer of chapter 2, moved here from the book's directory page so the kit is the one home for the book's projects. It was tested with a controllable clock: it refuses blank and out-of-range entries, runs one countdown at a time, announces each minute and the end, and keeps time from the clock on a slowed page.

## 1.65.7 -- 9 October 2026

- **One command for the books: scripts\kdpUpdate.cmd.** It builds any book that changed, then opens on KDP only the books that changed since their last submission, with no options to remember. buildBooks now keeps a book whose last audit names the same build fingerprint -- its sources by content, its catalog entry, the kdp and proposed sections of its data file, the kit's book templates and the Pandoc version -- says ready and names its exact EPUB; --all builds every book. kdpUpdate.cmd runs buildBooks first, and --no-build skips it. Tested: an unchanged book is kept with its warnings; an edit, a change to its proposals or a new Pandoc rebuilds it; kdpUpdate's own review notes do not; a book not ready, or whose EPUB is not the audited one, is never kept. testKdpUpdate: 102 pass.


- **kdpUpdate visits only books that changed (version 11).** A book's EPUB changed fingerprint with every build -- its time stamp and generated identifier -- so after buildBooks rebuilt all the books, kdpUpdate counted every one as changed and opened all their pages on KDP. A book is now unchanged when its sources and its answers match its last submission: kdpSubmit's bookSourcesSha hashes every file in the book's folder by relative path and content -- manuscript, cover, pictures, bibliography, styles -- counting text by its text, so line endings and a byte order mark alone are no change, and leaving out the build's own found.inix. No file name or time is trusted. buildBooks records the sources fingerprint in each audit, and kdpUpdate judges an EPUB stale when its sources no longer match, with the old time test only for audits from before. --record writes the current fingerprints as what KDP holds, without opening KDP, and --except leaves books out the way --book picks them. testKdpUpdate has ten new tests; 102 pass.

## 1.65.5 -- 9 October 2026

From the build, tidy, push and release logs of every project, 9 October 2026.

- **check uses the kit's kind.py.** DbDo's, EdSharp's, FileDir's and HomerScribe's builds refreshed check.py from the kit but not kind.py, which it imports, so their checks ran against an old kind.py and skipped the layout and installer findings ("kind.py has no standard folders"). When the kit is on the computer, check now imports the kit's own kind.py; an app's copy is used only without a kit.
- **A [Code] line that begins with ; fails check.** In an installer's [Code] section, which is Pascal, a semicolon is not a comment, and Inno stops with "BEGIN expected": HomerView's installer failed so, from comment lines added on 8 October. kind.issCodeSemicolons finds such lines, and check's isscode finding fails on them.
- **A subtitle is not a heading.** Three Announce documents, the kit's among them, repeated their front matter's subtitle as a heading under the title, so the page said it twice; checkDocs now reports it, and the kit's Announce no longer does it.

## 1.65.4 -- 9 October 2026

- **A project of several GitHub Pages.** MyPages keeps a folder per page in pages\, each named for the repository that serves it, and posts only the pages whose folders have changed since they were last posted. kind.py has publishesPages beside publishesBooks: such a project is a page project, pages joins its standard folders, and check judges its documents page by page -- each folder holds one page; a page with no title is noted, since posting names it after its folder -- with the ReadMe and License, and their .htm, at the top.

## 1.65.3 -- 9 October 2026

**The conformance backlog is empty: every departure found on 9 October is settled.**

- **PdfRead.cs went home to HomerScribe.** It was HomerScribe's own partial class, kept here as if shared; no other program could use it. The build retires the kit's copy, the guide, ReadMe, License and skills no longer describe it as a kit class, and the License now names the packages the conversion engine fetches instead. A shared way to read a PDF belongs to the conversion engine.
- **FileDir uses the kit's MediaPlayer.cs.** Its own copy was the same player before the kit made it general. The kit's player now moves an older settings file, kept one folder up beside data, into data the first time, so no choice is lost.
- **lbc.py works flat or in a package.** Its imports of say and util try the package form first, so HomerView's NVDA add-on can carry the kit's modules exactly; its build now copies them in. Tested both ways where it was written.
- **A copy, or only a name in common, for classes too.** check's class test matched on name alone, and listed EdSharp's MdiFrame and MdiChild -- the editor itself, over 14,000 lines each, sharing no member with the kit's Mdi -- as copies. A class now counts as a drifted copy only when it shares at least half its public members with the kit's class of that name; otherwise the clash is logged. DbDo's KeyMap, which shares a purpose with the kit's but 3 of its 11 members, is logged the same way.
- **The ReadMe and the guide list all sixteen C# modules,** which they had undercounted.

## 1.65.2 -- 9 October 2026

- **A copy, or only a name in common.** check's shared finding called any app file with a kit module's name a duplicate. HomerView's own paths.py and elevate.py, and a 23-line lbc.py, share 9 to 16 percent of their lines with the kit's files of the same names: different modules, not copies. A same-named file now counts as a drifted copy only when at least half of its meaningful lines are the kit's; otherwise the log names the clash, and suggests a different name, without failing. HomerView's backlog entry now lists its five real copies, in its homer package, with a plan that first brings into the kit what HomerView needs inside NVDA.

## 1.65.1 -- 9 October 2026

- **Only approved components convert.** The routing table had routes through a converting program that was never approved, and the scanned-page route drew pages with another; both are gone from the table, the engine, the test and this guide, and pages are now drawn by pypdfium2, a PyPI package. The approved components are Pandoc, NuGet and PyPI packages, and Tesseract, with Office by COM as the last resort -- and the only way, for now, for .doc, .xls and .ppt. An Excel workbook's first sheet becomes a comma-separated file read straight from its XML. testConversion now makes its samples with Pandoc and Python alone, including a PDF with a larger-type heading and a scanned page; 46 routes passed where it was written, none failed, and 21 needing Office or a sample only Office can make were reported as not tested.

## 1.65.0 -- 9 October 2026

**One way to convert a file, and two checks that keep the projects alike.**

- **The shared conversion engine.** Seven projects converted files, each its own way, and five reached for Office by COM. `exec\conversions.inix` is now the one routing table -- for each source type, the ways to each target, free engines first, Office last -- and `exec\Python\conversion.py` follows it: `convert`, `toText` and `plan`. Plain text takes the quickest route with no work on structure (a PDF's text layer in milliseconds); Markdown, HTML and Word keep headings, lists and tables; a scanned PDF falls back to Tesseract. `scripts\testConversion` proves every route on sample files made at the time -- 70 of 70 passed where it was written -- and the kit's build runs it. C#'s Conversion.cs, reading the same table, comes next, and then the apps move onto it, 2htm first. The homer-convert skill now sends any conversion to the engine.
- **The Homer tree is checked.** kind.py holds the folders a project of each kind may have, and check's layout finding fails a top-level folder outside them that the project's lists do not declare; a declared one is logged for the author to confirm. A folder had been added to a Homer project unasked.
- **One copy of every shared class is checked.** check's shared finding fails an app source that duplicates a kit module or class, unless it is the build's byte-identical copy.
- **Known debt in view, new debt refused.** `scripts\conformanceBacklog.inix` lists what the two checks found on 9 October -- duplicates in DbDo, EdSharp, FileDir and HomerView, EdSharp's Convert and Samples folders, and the kit's own PdfRead.cs, which is HomerScribe's code, not a shared class -- each with its plan. A listed item is reported on every check; anything else fails.


- **The project's own lists decide what tidy keeps.** Tidy's standing names included broad fallbacks from before every project declared its files: any .py, .cs, .inix, .js or .lua file anywhere, and any build*, get* or install* script, belonged. Once projects had RepoFiles.txt and LocalFiles.txt, those fallbacks quietly overruled them: DbDo's top folder held twelve stray scripts and settings files that no list named -- seven build_*.py, conform_samples.py, migratePrm.py and three .inix files -- and tidy reported 0 files to move into notes. A project with a RepoFiles.txt is now judged by its lists, the installer's Source lines, and the true standing names (the standard documents, version.txt, the list files, logs, tutorial fingerprints); a project without one keeps the fallback. A dry run over the kit and seven apps found nothing else affected; DbDo's twelve go to notes, and nothing is deleted.

## 1.64.7 -- 9 October 2026

- **A failed build leaves no installer.** The app templates removed the previous <App>_setup.exe, if at all, only just before compiling the installer, so a build that stopped earlier -- DbDo's, on a compile error -- left the last build's installer in place, and installing it looked like installing this build. Both templates now remove it before anything is compiled or bundled. An app's own kitNeeded must also rise whenever its code uses something new in the kit: DbDo's still said 1.55.0 when it began to call MediaPlayer.playTutorials, which needs 1.64.5, so a 1.64.4 kit failed to compile instead of being named.

## 1.64.6 -- 8 October 2026

From the logs of the books' build and KDP run of 8 October.

- **Book tasks are Homer logs.** summarizeLogs took a task name to be lowercase, so MyBooks-buildBooks and MyBooks-kdpUpdate, named in Camel Type, were skipped as not Homer logs. It now reads them: buildBooks as how many books are ready to submit, kdpUpdate as how many were submitted and which were not -- a book KDP locks for review is waiting, not failing, and "no spelling errors" is not an error.
- **A browser message once, not a thousand times.** kdpSubmit, whose browser kdpUpdate shares, logged KDP's pages' every repeated message: one 404 was 1,187 of a 13,858-line log. Each distinct error or warning is now written its first three times, then counted at 10, 100 and 1,000.

## 1.64.5 -- 8 October 2026

- **The walks play in the Homer Player.** MediaPlayer.playTutorials(owner, app name, help folder) opens an app's spoken tutorials in the Homer Player: the .mp3 files of its help\\tutorials folder, in the order of their one-digit prefix, each named as its walk is ("0 - Overview"). The player opens paused with the cursor on the first walk, so Enter plays it and Down Arrow hears the next. DbDo's Play Tutorials had handed its playlist to Windows, which opened whatever player owned .m3u files. Without mpv, the playlist still goes to Windows; with no walks installed, it returns false so the app can say where they belong.

## 1.64.4 -- 8 October 2026

From the logs of 8 October's builds and releases.

- **The template's installer compiled into a duplicate.** _APP__setup.iss defined the eight screen-reader wrappers (labelJaws, isInstallJaws and the rest, and NVDA's) that HomerComponents.iss supplies, so every new app's installer would have failed as HomerView's did: Duplicate identifier LABELJAWS. The template's copies are gone. kind.issFunctionClashes finds such a clash from the scripts themselves, honouring the #define that keeps the kit's copies out; check runs it for every app as the installer check, and the kit's build runs it on the template.
- **A walk's length predicted from what is spoken.** checkTutorial estimated from words at 186 a minute, which ran 21% short on average and up to 33% on walks of many short two-voice steps. Fitted to twenty walks the build measured: the host speaks at about 225 words a minute, the reader voice at about 575, and each step adds about 3.6 seconds. Average error 1%, worst 13%; the kit's own walk 8, outside the fit, measured 182 seconds and is predicted 188. A notice comes below 2.75 or above 5.25 predicted minutes, and says how it was reached.
- **Unfinished is not failed.** summarizeLogs reported three builds FAILED that were waiting their turn for the voices. A build with no end line is now UNFINISHED, not a failure, and shows the last line of its tutorials log -- still waiting, 27 minutes; EdSharp is speaking walk 9 of 10.

## 1.64.3 -- 8 October 2026

**A page's title said once.** Pandoc's standalone page puts the title in a header block as a top-level heading, and a Markdown file that also opens with the same # heading gave the page two: a screen reader said the title twice before anything else. Found by an audit of the AppHelpGuides and PodcastDirectories collections, where 216 and 86 pages did it.

- **homer-convert's toHomerEncoding removes the repeat.** When a page's title-block heading says exactly what its first heading says -- tags, entities, spacing and case aside -- the title block's goes, and the header with it if nothing else is in it. A title that differs is left alone. It is the one home of the rule.
- **The app-help-guide and podcast-directory skills finish every page with it.** cleanFeedback's rebuild and buildDirectory call it -- beside them in the kit, or through the HomerDev variable or C:\HomerDev for a copy kept in a collection's folder -- and fall back to the encoding alone when it cannot be found. Each skill's instructions name it, and say the collection's ReadMe keeps its CC BY-SA 4.0 license sentence.
- **Not yet for the apps.** An app's documents have a title-block heading taken from the file name (History) above a body heading that differs (extCheck History), so the rule leaves them, and every app page still has two top-level headings. Using pagetitle instead of title in the build templates' Pandoc call would make the body's heading the only one; that is a change to every app's build, and waits for the author's word.

## 1.64.2 -- 8 October 2026

- **The skills check catches a failing database.** It looked for the word "fail" in checkDb's report, which says "1 failure", so a failing database passed. It now reads the failure count. Found on DbDo, where it named two real failures -- a table with columns after marked, and a key still called prm -- both since fixed in DbDo.
- **check.py's line endings** are all CRLF again, after the edit above mixed in bare line feeds.
- **Seven kit files put into the Homer encoding**, which fixEncoding had not yet been run over: the books templates' epub.css and tocEpub.lua, the samples' two .spec files and version.py, the page skill's default layout, and the tutorial playlist. A UTF-8 mark is safe in each: Lua's loader and Jekyll both skip one.

## 1.64.1 -- 8 October 2026

- **MediaPlayer.cs reads ExifTool's two streams at once.** Its output and error streams were read one after the other, the hang the kit fixed in Media.cs in 1.62.5; found while auditing FileDir, which had the same code.
- **FileDir now compiles the kit's Media.cs and Mpv.cs.** Its own copies had drifted, lacking the 1.62.5 fix, the machine-wide mpv search and recording. MediaPlayer.cs is still compiled from FileDir's own copy, in its own namespace; moving it to the kit's is the next step for one shared Homer Player.

## 1.64.0 -- 8 October 2026

**Two principles, and the kit eats its own cooking.**

- **Convention over configuration, and don't repeat yourself.** The author made both Homer principles; Developer.md opens with them, and the homer-code skill teaches them.
- **The skills' checks run on every project.** check, which build and release run, now has a skills check: checkDocs (homer-docs) on the documents, checkDb (homer-db) on each DbDo database a project holds, and summarizeLogs (homer-build-release) on its recent runs, from the kit's own skill folders. A failing database fails it; document and log findings are recorded and named. Three of the five checking skills had never been run by any step.
- **One set of encoding rules.** fixEncoding.py and the homer-convert skill's toHomerEncoding.py had drifted: only the skill knew SKILL.md takes no byte order mark, read UTF-16 and Windows-1252, and knew .css, .csv, .js and .tsv; only fixEncoding knew .lua, .m3u and .spec. fixEncoding.py is now the rules' authoritative home with all of it, and the kit's build fails, naming the difference, if the skill's copy ever says otherwise -- tested by removing one type from the copy.

## 1.63.3 -- 8 October 2026

**push stops on a stale whitelist.** When tidy could not rewrite the whitelist
.gitignore, push warned and went on, and a stale whitelist can publish files
never meant for it. It now stops, says so, and pushes nothing. From an audit of
HomerScribe by another AI, which found its copy of push lacked the 1.62.5 fix
too; an app's copies of the kit's tools are refreshed by its build.

## 1.63.2 -- 8 October 2026

**When an update is live.** kdpUpdate knew when it submitted a book, never
when the update went live. KDP's email, "your book is now live and available",
does not settle it: it adds that a republished book's changes follow later.
The Bookshelf does: plain Live, with no update in review or publishing. Each
run now reads that at the start and records, in the book's receipt, when a
submitted update is first seen live, with the hours it took at most.
Mastery in Men's Tennis, submitted at 11:36, was live by 12:57 -- though KDP
quotes 24 to 72 hours -- so the receipts now measure it, book by book.
kdpUpdate --survey records it without changing anything on KDP.

## 1.63.1 -- 8 October 2026

**Learned from a morning of logs.** Four apps' tutorials, six apps' builds and
releases, and a kdpUpdate run over 22 books:

- **Tutorials: no sentence lost to a quote.** Windows PowerShell does not
  escape a double quote inside an argument to a program, so a line holding
  "Processing 3 of 9" reached Kokoro as several arguments, it refused, and
  the sentence was left out of the walk without a word -- twice in
  HomerScribe. Straight quotes now become curly ones before Kokoro speaks;
  a piece that makes no audio is counted and logged; a walk with one is not
  marked spoken and is spoken again next build. A walk spoken before this,
  whose text holds a straight quote, is spoken once more, so HomerScribe's
  two walks mend themselves.
- **Tutorials: who is speaking.** Four builds started within three minutes,
  and three waited up to 108 minutes hearing only "Another Homer build is
  speaking". The build speaking now writes its project and walk to a status
  file, and a waiting build says, for example, "HomerDev is speaking walk 6
  of 10, since 8:13".
- **checkTutorial: words, not steps.** DbDo's walks had 12 to 14 steps,
  passed the step rule, and ran 1:26 to 1:55. The kit's own walks are spoken
  at about 186 words a minute, so the spoken words now give the estimate,
  and a task walk clearly under three minutes, under about 465 words, gets a
  notice before any minute is spent speaking it.
- **tidy: the kit's sample programs out of an app.** DbDo's installer
  shipped 30 files of the kit's samples -- six sample programs, PyInstaller's
  build and dist folders, their logs -- left in templates\\samples by an
  earlier unarchive. None is in the kit's RepoFiles, so none was a stray by
  that test. An app's templates\\samples holding nothing but such leftovers
  is now removed whole, and logged; one holding anything else is kept, with
  the reason logged.
- **kdpUpdate: KDP's manuscript check is reported.** KDP found possible
  spelling errors in nine books (14 in one) and could not check two others,
  yet the outcome list said only "submitted". Each book's line now adds what
  KDP's check said, and its data file keeps it under [review].

## 1.63.0 -- 8 October 2026

**Book publishing tools, in the kit.** The scripts that build, audit and
publish Kindle books, proven on 22 books in the MyBooks project, now originate
in the kit, generic and free of personal data:

- **scripts:** buildBooks, kdpBooks, kdpSubmit and kdpUpdate, with their .cmd
  wrappers and testKdpUpdate.py. Each wrapper copies the kit's current book
  tools into the project's scripts folder before running, as an app's build
  copies its kit tools, and logs each copy; without the kit, the project's
  copies run as they are.
- **Templates\\books:** starting settings files -- books.inix, the catalog;
  buildBooks.inix, the build settings; Book_KDP.inix, a new book's KDP
  answers, moved here from Templates -- and the shared epub.css and
  tocEpub.lua, which a project's own templates folder may override.
- **kind:** publishesBooks tells a book publishing project by one fact,
  configs\\books.inix. It is a capability, not a kind: a page, a collection
  or a project of one book keeps its own kind and also publishes books.
- **help\\BookPattern.md** describes book publishing projects: their
  folders, settings files, tools, where the code comes from, and why personal
  data stays in the project. Its manuscript conventions are unchanged.
- **The homer-books skill** teaches an AI assistant the same.

Generalized on the way in: whose books are the project's own is the author
setting in buildBooks.inix, or a book's publicDomain key, not a name in the
code; kdpSubmit takes a book's answers file by --book and rebuilds a book
publishing project's EPUB with buildBooks; a book's newer files in another
folder are brought over by the catalog's importFrom; logs are named for the
project; no author's name, title ID or folder is in any tool. The two folders
of a book publishing project, books and results, start with letters no other
Homer folder uses.

## 1.62.5 -- 8 October 2026

**An audit by another AI.** ChatGPT audited the kit and reported 39 findings.
Checked against the code, these held and are fixed:

- **INIX keeps every value.** A value that is itself a fence mark -- one
  backtick, three double quotes, or { -- is written in quotes, in Python and
  C#, since bare it read back as the start of a fence and swallowed the rest of
  the file. A value holding both fence marks as lines of their own is refused
  with a clear message, where C# wrote it and hoped. An unterminated fence is
  still read to the end of the file but named in the diagnostics. Python's
  inix.write goes to a temporary file and replaces the original in one step.
- **Dialogs (Python lbc).** getValue reads a field's value before any selection,
  so a text field with nothing selected no longer reads empty; a handler that
  fails leaves the dialog open with a message, rather than closing as if it
  succeeded; and Control+Enter accepts through the default button's own handler.
- **Updates (Python elevate).** The setup program downloads to a .part file and
  is started only when complete; a failed download no longer starts a partial
  installer.
- **Programs (C# Media.run).** The error stream is read on its own task while
  the output stream is read, so a program that fills one cannot hang both.
- **Web (Python web).** Every relative link is made absolute, entities in links
  and their text are decoded, and Windows device names such as CON are made
  safe as file names.
- **Ollama (C#).** hasModel matches a whole model name, so qwen2.5:7b is no
  longer found inside qwen2.5vl:7b; a name with no tag means its :latest.
- **Tables of contents (kdpEpub).** The check now follows every NCX entry, the
  guide's and landmarks' places in the contents page, and requires the contents
  page to list every entry of the logical one, in order. All 22 MyBooks books
  pass; a deliberately broken copy fails on each of three faults.
- **A check observes only.** build check no longer retires walks or edits the
  environment; those repairs run in a real build.
- **checkHomerDev** looks for uiCheck in scripts, where it moved, and fails
  rather than skips when it is missing.
- **push** asks git whether anything is staged: a failed commit is a failure,
  no longer "nothing to commit", and commits already made are pushed from a
  clean tree.
- **A fresh copy of the kit works.** The release scripts and the new-repository
  templates are local-only by the author's rule; build no longer requires them,
  and newHomerApp skips the templates with a note. newHomerApp checks every
  template before writing anything, so it never leaves a half-made project.
- **Documents.** The ReadMe's retired Tools folder and single walk, and
  Developer.md's retired installTools, are replaced by what the kit does now;
  History's hand-kept contents list, stopped at 1.50.2, gives way to heading
  navigation.

Left for later, as larger changes needing Windows testing: atomic and locked
settings writes in C#, unique temporary folders and logs for simultaneous
instances, a dedicated STA thread for Pythonnet, background work for network
calls, update digests, request-and-reply for mpv, namespace-aware EPUB editing,
structured migration, and a pinned release toolchain.

## 1.62.4 -- 8 October 2026

**Apps move to the pattern of ten cleanly.** buildTutorials, which every app's
build runs, now retires an app's old two-digit walks once its one-digit walks
are in place, so an app's zip can bring its new set without its old one being
spoken beside it. DbDo, EdSharp, FileDir, HomerScribe and HomerView now
follow the pattern of ten; DbDo and HomerView have spoken tutorials for the
first time.

## 1.62.3 -- 7 October 2026

**The kit's build passes again after the pattern of ten.** Its 21:10 build
reported 26 problems and release rightly refused: the list of files the build
expects still named the 24 two-digit walks and templates the same build had
just retired, the homer-tutorial skill had been saved with a byte order mark,
and tidy.py had one line ending not CRLF. The list now names the ten walks and
ten templates of the pattern of ten, and both files are in the Homer encoding.
The tutorials themselves were already right: all ten spoken, and kept on the
next build by their fingerprints.

## 1.62.2 -- 7 October 2026

**kdpEpub may run any number of times over the same EPUB.** MyBooks runs
Blind Vibe Coding's own build, which already gives its EPUB KDP's tables of
contents through kdpEpub, and then gives the copy them again. On that second
pass the contents page already held a nested list, and kdpEpub replaced it
only up to the first closing tag, an inner one, leaving stray closing tags:
EPUBCheck called the page fatal and Ace could not read the book. kdpEpub now
finds the whole list by counting its opening and closing tags. Run four times
over the book's EPUB, the page stays the same: 33 links, well-formed, every
requirement met.

## 1.62.1 -- 7 October 2026

**The pattern of ten is always ten: exactly seven tasks.** 1.62.0 read the
task walks as one to seven; the author's intent is seven, numbered 2 to 8, so
every set is the full ten. checkTutorial now gives a notice for each missing
task number. The kit gains its seventh task, 8_Build_with_an_AI_Assistant:
the skills that teach an assistant the rules, checked by checkSkills; the
three sentences that carry the kit into a chat; the method, specify first in
accept dot inix, build small, verify without sight; and a planned misstep
check catches, fixed by a caption, not a key table. 9_Conclusion now runs in
the author's order: the conclusion and summary, then the glossary, then more
information, with the help built into every program. The overview lists all
ten; the templates gain 8_Task_Six, so a new app's set is the full ten; the
skill, Tutorials.md and HomerDev.md say seven tasks.

## 1.62.0 -- 7 October 2026

**The pattern of ten: one digit sorts every program's tutorials.** The twelve
two-digit walks give way to ten numbered 0 to 9: 0_Overview; 1_User_Interface,
which now holds what were the interface-concepts and key-patterns walks; the
task walks from 2 (usually 2_Install_and_Launch) to 8 with no gap; and
9_Conclusion, always number nine and so always last, which holds the
glossary, the reminders to carry away, the help built into every program
(F1, Shift plus F1, Alt plus F1, Control plus F1, Hotkeys, Play Tutorials)
and where to learn more.

- **The kit's own set** is nine walks, 0 to 7 and 9. Walk 1 was written new
  from walks 02 and 03, the reader speaking in 26 of its 30 steps, kept to
  five minutes; walk 9 from 09, 10 and 11, with the fifteen most useful
  glossary terms. The task walks were renumbered and their cross-references
  corrected; the overview's contents list was rewritten.
- **checkTutorial** knows the pattern of ten: walk 1 is held to show, then
  tell; walk 0 is not measured; walk 9 is exempt from the step count, since
  its glossary is many short exchanges. A set still named with two digits is
  told, as notices, what each old walk becomes, and is still spoken, so apps
  convert in their own time.
- **buildTutorials** retires, on a full run, any audio and fingerprint that
  no current walk makes, so renamed walks leave no stale files in the folder
  or the playlist. **tidy** keeps one-digit fingerprints.
- **Templates** hold the nine skeletons of the pattern, the walk 1 skeleton
  in show-then-tell form so a new app passes the check, and **newHomerApp**
  now copies them into a new app's help folder, as walk 3 says it does.
- **The kit's build** removes the old two-digit walks from help and
  Templates once the one-digit set is there, since unarchiving deletes
  nothing.
- **Tutorials.md, the homer-tutorial skill and HomerDev.md** describe the
  pattern of ten.

## 1.61.0 -- 7 October 2026

**exec\Python\kdpEpub.py: KDP's tables of contents, for every book project.**
KDP's Navigation Guidelines ask a Kindle book for a logical table of contents
(a toc nav or an NCX), an HTML table of contents page near the start that is a
separate document from the toc nav, made of nested links, and guide items
(landmarks and the package <guide>) pointing at that page. kdpEpub gives an
EPUB all of it, made from its own toc nav so the two always agree, and keeps
the toc nav out of the reading order so readers meet the contents once;
tocProblems checks every requirement in a finished EPUB. It moved here from
MyBooks' buildBooks so Blind Vibe Coding's build uses the same code: that
book's earlier EPUBs used the navigation document itself as the contents
page, which KDP does not allow.

## 1.60.3 -- 7 October 2026

**Spoken tutorials ship, made before release.** Every installer and every
repository carries the tutorial audio, made by the build before the installer
is compiled, so no user waits for it; help\Tutorials.md now says so. Both
build templates now call buildTutorials on every build that has walks (an
acceptance build excepted), leaving the decision to its fingerprints: the
Python template had looked for Tutorial_00_...mp3, a name the audio never has,
and the C# template compared dates, which a zip can shift by hours. tidy keeps
each tutorial's fingerprint (04_Open_and_Move.sha256) as a standing file, so
it is never moved to notes and the repository carries it with the audio.
Run updateAppBuilds to bring an app's build up to the template.

## 1.60.2 -- 7 October 2026

**From a day of logs across DbDo, EdSharp, FileDir, HomerDev and MyBooks.**

- **No build leftovers in an installer.** DbDo's installer took in
  templates\samples\.venv and shipped it: 4,650 of its 4,805 files, 2,290 of
  them compiled Python. tidy now adds Excludes for .venv, venv, __pycache__,
  compiled Python and .git to every Source: line of an <App>_setup.iss that
  takes in a folder with recursesubdirs, extending any Excludes already there.
  Tidy runs before release builds the installer, so the next release is clean.
- **The stray ERRORLEVEL variable is removed by the build.** A variable named
  ERRORLEVEL hides every program's exit code from %ERRORLEVEL%; nineteen kit
  wrappers read it that way, so on the author's PC every one reported 0, even
  for a failure. build.py now removes it from the user environment, telling
  Windows so new windows see the change, and reports a system-wide one, which
  needs an administrator. build.cmd reads its own exit code with "if errorlevel"
  from the highest down, since its window still has the variable.
- **Exit codes in a .cmd file: test from the highest down, in one statement.**
  A successful SET resets the error level to 0 in a .cmd file, so a ladder that
  first sets a default and then tests "if errorlevel 1" always reads 0. The
  MyBooks and Blind Vibe Coding wrappers that did this are fixed.

## 1.60.1 -- 7 October 2026

**Tutorial audio is kept by its content, not its date.** The 14:08 build
re-spoke all twelve walks although none had changed. The cause: a zip stores
each file's time without a time zone, so the kit, zipped on a computer seven
hours ahead, unzipped with every walk dated seven hours in the future, newer
than its audio. buildTutorials now writes a fingerprint beside each mp3
(<name>.sha256, the SHA-256 of the walk it was spoken from) and speaks a walk
again only when its fingerprint changes. Audio from before this rule is
trusted once and fingerprinted. Every Homer app with tutorials gains this
through the kit. Walk 07 and help\Tutorials.md now say so, which makes walk
07 the one walk spoken again on the next build.

## 1.60.0 -- 7 October 2026

**checkSkills learns the official validator.** Anthropic's skills repository
was read for the kit (help\HomerSkills.md has the lessons). checkSkills now
also allows only the six frontmatter keys the standard permits, limits a
name to 64 characters with no hyphen at either end and none doubled, and
gives notices, not problems, for a body past 5,000 words or 500 lines: run
over Anthropic's own 17 skills, it showed the word count is advice, not a
rule. The kit's 16 skills pass.

## 1.59.0 -- 7 October 2026

**Skills checked like code.** Four guides on building skills and agents were
read for the kit, and their lessons are in help\HomerSkills.md. The skill
guide's exact rules are now checked by a new scripts\checkSkills, which runs
over every skill in a project's .claude\skills and exits 1 on a problem:
kebab-case folder names, SKILL.md named exactly, frontmatter delimiters, a
name equal to the folder and free of reserved words, a description of at most
1,024 characters, no angle brackets in the frontmatter, no README inside a
skill, and a body of at most 5,000 words; with notices for a description that
does not say when to use the skill, a long body, and a missing linked file.
Its first run found four kit skills with angle brackets in their
descriptions, which can make a skill fail to upload; homer-build-release,
homer-db, homer-installer and homer-screen-reader now use the kit's own
placeholder, _APP_, or plain words.

## 1.58.0 -- 7 October 2026

**Show, then tell.** The User Interface Concepts walk ran on with the narrator
alone. Each part it named is now shown by the screen reader straight after:
the window that comes forward by its title, the control that takes focus by
its name, role, value and state, then its hint in the message voice. The
walk has 29 steps, 26 with the reader, and never two host-only steps in a
row. The Key Patterns walk shows its rules the same way, with Control plus K,
Shift plus Z, F4, Insert plus T and Alt plus K.

- checkTutorial measures it: in walks 02 and 03, a problem after two
  host-only steps in a row or when the reader speaks in fewer than half the
  steps; in walks 01 and 04 to 10, a notice after three; and a notice for any
  narrator line over sixty words. The log gives each walk's share. Walks 07,
  08 and 10 draw notices, the Conclusion most, with twelve host-only steps in
  a row.
- The homer-tutorial skill, help\Tutorials.md and the starter
  Templates\Tutorial_02_User_Interface_Concepts.inix carry the rule, so a
  walk written for any Homer app starts in two voices.
- Reader lines written from the phrasing rules rather than from a recording
  carry a Note asking for a live run to confirm them.

## 1.57.0 -- 7 October 2026

**One .inix format, read the same way in C# and Python.** A value that spans
lines is written in one of three ways: plain, with nothing after the equals
sign, for a value with no equals sign in it; between a backtick fence, for a
value with an equals sign or whenever a writer wants the reliable form; or
between triple quotes, for the rare value with a backtick. A name line is
trimmed, so spaces around the equals sign mean nothing.

- exec\Python\inix.py now reads exactly as Inix.cs does: plain values end
  at the next name or section line, by the same test; [;Name] comments out a
  section and [] makes Record1, Record2; quotes around a one-line value are
  stripped once. Its writer chooses the fence as Inix.cs does. Comments,
  blank lines and order still survive a round trip. The brace form it wrote
  before is still read, never written; readInix, writeInix and inixList now
  sit on the same reader.
- Inix.cs keeps a fenced value verbatim (it had dropped a blank last line),
  drops only the blank layout lines after a plain value, and writes a value
  containing a backtick between triple quotes, in writeValue as well as
  writeAsConfig.
- help\Inix.md describes the three forms, and BookPattern.md gives KDP's
  current definitions of AI-generated and AI-assisted with model wording for
  a book's copyright page.

## 1.56.0 -- 7 October 2026

**The newest Pandoc, not the first one on the PATH.** Every Python and cmd script
in the kit found Pandoc by taking the first copy on the PATH. On the author's
machine that was C:\bin\pandoc.exe, version 2.19.2, ahead of a current Pandoc
in Program Files, so MyBooks' book build asked winget to upgrade, winget
truthfully said the installed copy was current, and the build gave up. Media.cs
had met the same folder with mpv and already searched the official folders
before the PATH; that rule had simply never reached Python or the cmd builds.

- New exec\Python\media.py, the finding half of Media.cs in Python: findTool,
  findInstalled and the same table of official folders, plus newestInstalled,
  which runs every copy it finds and chooses the newest at or above an optional
  minimum version, as exifToolProgram does. pandocProgram and javaProgram are
  the common cases, and shadowNote says when an older copy is first on the PATH.
- New scripts\newest.ps1, with newest.cmd, the same search for cmd builds that
  do not require Python. It prints only the chosen path, for for /f, and puts
  every copy and its version in the log.
- exec\Python\inix.py gains readInix, writeInix and inixList, the reader of
  the multi-line block form that help\Inix.md documents and every KDP answers
  file uses, ported with their names from kdpSubmit.py, which Inix.md had named
  as the reference. The module's read and write are unchanged. The kit still
  holds three multi-line forms -- blocks in the documentation, braces in
  inix.read, backtick fences in Inix.cs -- and Inix.md now says so plainly.
- The kit's build.py, both app build templates and the four FruitBasket sample
  builds now use them. checkHomerDev's environment line reports the Pandoc a
  build will really use, and names any older copy ahead of it on the PATH.

## 1.55.0 -- 7 October 2026

**The tutorial pattern is a recipe.** The homer-tutorial skill now carries the
whole method for applying the twelve walks to any Homer app -- gather the
truth, choose tasks as wants, the shape of each walk, every line for the ear,
measure and adjust, and what this week's mistakes teach -- so HomerScribe,
HomerView and the rest can take the pattern without its author in the room.
The kit's own short walks, and DbDo's, EdSharp's and FileDir's, were given
their substance: twelve parts that ran under three minutes now carry worked
cases, reverse guessing exchanges, missteps and the shape of what each
program is for and is not.

## 1.54.2 -- 7 October 2026

**An acceptance build speaks nothing.** check runs an app's build as an
acceptance check with HomerAcceptance in its environment, and a build that sees
it leaves the speaking of tutorials to the ordinary build, which already did it;
DbDo's acceptance build on 7 October spoke twelve walks and ran out the
fifteen-minute clock, failing a release whose audio was complete. The build
template, DbDo's and EdSharp's builds honour the mark.

## 1.54.1 -- 6 October 2026

**An app stays an app under the kit's strays.** With the kit's Templates and
exec folders lying in C:\DbDo, kind.py called the folder the kit, and tidy's new
stray removal, which declines to tidy the kit, did nothing; DbDo built and
released around seventeen walks. An installer script or a program named for the
folder now settles the kind as an app first, and tidy runs the stray removal
regardless of kind, declining only when the folder is the kit's own.

## 1.54.0 -- 6 October 2026

**The build repairs what one-off scripts used to.** Three things delivered as
separate scripts on 5 and 6 October are now steps of every app's ordinary
build, each logged. tidy removes the kit's stray files from an app's folder -- a
file at a kit path, byte for byte the kit's, not one the app may share -- along
with the one-off scripts themselves, and the folders left empty. The build
template sets version.txt back to the app's last published tag when it holds
another series' number. The same two guards are in DbDo's and EdSharp's builds.
One set of commands, every time: unzip, build, release.

## 1.53.4 -- 6 October 2026

**buildTutorials speaks again.** In 1.53.2 the helper that writes minutes and
seconds was moved up the file and cut in half on the way: its first line went
up, its last two lines stayed behind, and everything between -- the whole
speaking loop -- became the body of a function nobody called. Every build on
1.53.2 or 1.53.3 listed its voices and then stopped at the script's last line
with nothing spoken, in DbDo and FileDir alike. The helper is whole again, the
file's braces balance, and the defensive endings of 1.53.3 stay.

## 1.53.2 -- 6 October 2026

**One build speaks at a time, and the clock is on the progress line.** Four
builds spoke their tutorials at once on 6 October and each step took twenty
seconds instead of five, which looked like a hang. buildTutorials now holds a
machine-wide mutex while it speaks -- a second build waits and says so, each
minute -- and its progress line carries elapsed time and an estimate, with one
plain note when the pace says the computer is busy.

## 1.53.1 -- 6 October 2026

**A high step count is a notice.** The tool's measurement of the audio is the
fact; a walk of many short two-voice exchanges is brisk, not long, and is no
longer refused for its count.

## 1.53.0 -- 6 October 2026

**The kit has its own twelve walks**, in the pattern it prescribes: overview,
install and launch -- the kit's build and the fruit basket --, the interface
and the key rules heard in DbDo, EdSharp and FileDir, then five tasks --
starting an app from the kit, build and check and release, the installer's
finish page, spoken tutorials, shared code and the Homer Player heard in two
programs -- then a glossary of twenty-six terms, a conclusion and more
information. Where the kit has no screen of its own, an app built on it shows
what the kit's code makes a person hear. The one earlier walk is retired, and
checkTutorial holds the kit to the pattern like any app.

## 1.52.8 -- 6 October 2026

**HomerComponents.iss supplies the screen reader wrappers** -- isInstallJaws,
isUpdateJaws, isReinstallJaws, labelJaws, and the same four for NVDA -- that an
app's [Components] lines call. An app that defines its own writes
`#define HomerReaderWrappersInApp` before the include. FileDir's installer
failed on 6 October because a kit without these had been laid over one that
had them.

## 1.52.7 -- 6 October 2026

**Three to five minutes a walk.** Parts 01 to 10 are to run between three and
five minutes -- under three is too thin, over five too long; 00 and 11 may be
short. buildTutorials names any walk under three as well as over five;
checkTutorial notices a thin walk and exempts the glossary from the step
ceiling, since its steps are two short lines. Tutorials.md and the skill have
the rule.

## 1.52.6 -- 6 October 2026

**An incomplete set is a notice, not a silence.** checkTutorial reports the
twelve-walk pattern's gaps, and a first walk without the orientation key, as
notices: the clean walks are spoken and the program releases, and every build
says what the set still lacks. A problem is something wrong inside a walk; work
not yet done is not a reason to leave a program with no audio, which is what
EdSharp and FileDir had on 6 October.

## 1.52.5 -- 6 October 2026

**buildTutorials measures, retires and re-speaks on its own.** Each walk's
length is read with ffprobe, written into Tutorials.m3u, named in the log and
summed aloud; a walk over five minutes is called out. Audio under the old names
is retired by the tool, so no app's build has to know the naming changed. And a
walk whose audio is older than the walk is spoken again -- the tool had kept any
file that existed, so a changed walk kept its old voice until the folder was
deleted by hand.

## 1.52.4 -- 5 October 2026

**The build template speaks walks by chapter name.** Its tutorial gate looks
for 04_X.mp3 beside Tutorial_04_X.inix, retires audio under the old names, and
calls the tool when a walk's audio is missing or older than the walk; the tool
speaks only those. Every app's build takes this through updateAppBuilds.

## 1.52.3 -- 5 October 2026

**Five minutes a walk, and walk 00 has a shape.** A walk is under five
minutes -- about twenty-five steps -- and checkTutorial sends back one plainly
over; twelve such walks are "about an hour". Walk 00 is prose, then the two
reader keys, then the table of contents as a clean two-voice list. Walks 02
and 03 say where help is and name the keys that explain the keys. All of it
is in Tutorials.md and in the homer-tutorial skill.

## 1.52.2 -- 5 October 2026

**Tasks are wants, and later walks lean on earlier ones**: a task walk
states a plain want first and shows the features as the way to it; each walk
assumes those before it and names rather than reteaches what they taught.
Tutorials.md has the rule.

## 1.52.1 -- 5 October 2026

**Twelve walks, with a glossary.** 09 Glossary joins the pattern, after the
tasks and before 10 Conclusion and 11 More Information, which is always last.
Tasks are 04 to 08, at least one and at most five, numbered without a gap. The
glossary is two voices -- the host says the term, the reader says the meaning
-- and so is every recap: the host says the key, the reader says the command.
Tutorials.md has the pattern and the rule for the two voices: an exchange that
teaches, never a chat.

## 1.52.0 -- 5 October 2026

**Eleven walks for every program**, by name: 00 Overview and Table of Contents,
01 Install and Launch, 02 User Interface Concepts, 03 Key Patterns, 04 to 08
five tasks, 09 Conclusion, 10 More Information. The templates carry a skeleton
of each; checkTutorial requires the fixed six by name and the five task numbers;
and the audio is named like a chapter -- 04_Open_and_Move.mp3 from
Tutorial_04_Open_and_Move.inix -- so a folder or a player shows the number and
the title. Tutorials.md has the pattern.

## 1.51.5 -- 5 October 2026

**The Homer Player records: two buttons and one key.** Record and Stop
recording are buttons beside Stop playback, each available only when it
applies, so the reader says which state you are in; Alt+Shift+R does whichever
applies from anywhere in the dialog, as Scroll Lock does for playing. Where am
I, Alt+Shift+W, says "recording for N minutes" while one runs, and closing the
player finishes a recording rather than cutting it. The buttons carry no
trigger letter: R is the Rate slider's and S is Stop playback's.

**The player records** Alt+Shift+R writes the stream as it
arrives to Music\Homer Player, named for the track and the time, and says the
file; Alt+Shift+R again stops and says how long it ran. A copy of the stream,
no re-encoding, no settings: enough to keep a programme to hear later, which
is all a player should offer. Anyone making audio to publish has a studio
program for that.

## 1.51.4 -- 5 October 2026

**buildTutorials speaks only what is missing or stale.** A walk whose audio is
newer than the walk is skipped, so adding four walks to a set of fifteen costs
four walks' speaking, not nineteen.

## 1.51.3 -- 5 October 2026

**MediaPlayer.cs stands on its own.** Two dialogs it had borrowed from
FileDir's own Lbc class -- a message box and a Save As -- are private helpers
now, so the player compiles in any app that takes it from the kit.

## 1.51.2 -- 5 October 2026

**Mpv.cs looks for mpv machine-wide only**: under Program Files, where a Homer
installer puts it, and on the PATH; never in a user's own profile.

## 1.51.1 -- 5 October 2026

**The Homer Player is a shared class.** Media.cs, Mpv.cs and MediaPlayer.cs
move into the kit from FileDir, where they were written, with three lines
changed: the namespace, the data folder, and the one voice. Any Homer app can
hand the player a queue of tracks -- `Homer.MediaPlayer.run(owner, title,
source, tracks)` -- and mpv plays them. DbDo's Play Stream is the first second
user.

## 1.51.0 -- 5 October 2026

**What the JAWS trainers do, applied to the walks.** From 98 transcripts of
Freedom Scientific training, `help\TutorialLearnings.md` records eleven habits
and their evidence. Tutorials.md now asks for five of them: Insert Tab to
verify inside a dialog (Insert T for the window), a lone letter spelled with
its alphabet word, the tutor message shown once and then off, one planned
misstep with its Escape, and a closing step naming the keys taught. The
overview template teaches the repeat key and the orientation key in its first
steps and ends with a recap; checkTutorial requires the first script to teach
both keys.

## 1.50.2 -- 2 October 2026

**Every Homer app is MIT, and the kit keeps it so.** HomerView was the one
app under the GPL, version 2, on the understanding that an NVDA add-on should
share NVDA's license. NV Access's own submission guide checks no license, the
store's form only records one, and MIT is compatible with the GPL, so
HomerView is MIT like the rest.

- **scripts\relicense** makes an app MIT throughout: License.md becomes the
  kit's MIT text (a LICENSE.md is renamed to License.md through git mv, with
  RepoFiles.txt, LocalFiles.txt and the installer script following), and the
  app's own claims to another license become "MIT License" -- a line naming
  Jamal Mazrui with a GNU license, a bare license line just after his
  copyright line, and "<App> is free software under the GNU ...". Lines about
  other people's software are left alone, as are History.md and History.htm.
  Each change is logged in logs\<App>-relicense-<stamp>.log. "relicense all"
  covers every app beside the kit.
- **tidy runs it before each push**, with --if-needed, so it does nothing and
  writes no log when an app is already MIT throughout.
- **check's "license" now also fails a remaining claim,** naming each line in
  the log: on the apps' current copies it found EdSharp's source header and
  About box (still "GNU Lesser General Public License"), the ";Modified GPL
  License" header of the homer.jss JAWS scripts in EdSharp and FileDir, and
  HomerView's installer page and license file.
- HomerDev.md's licenses section says why an app with an NVDA add-on is MIT.

## 1.50.1 -- 2 October 2026

**The skills take the settled lessons from the accessibility skills.** These
were written as 1.43.60, which never reached GitHub; they are the parts of
HomerSkills.md that agree with the HomerDev guidelines as they stand:

- homer-build-release: a fix is shown to work by the check or symptom that
  failed now passing, not by a successful build.
- homer-code: fix a fault in the shared class it comes from, not the app; a
  change to what is heard or which keys act is tried with JAWS and NVDA.
- homer-docs: link text says where it goes and reads well out of context; an
  image or diagram says what it shows. checkDocs now reports vague link text
  ("click here", "read more") and images with no text alternative.
- homer-screen-reader: declare an NVDA script with every field a person meets
  (description, gesture, category, speakOnDemand for scripts that only
  report); ui.message only for what NVDA cannot know; prove a script by
  pressing its key in the reader.
- homer-ui: the words on screen are the spoken words, for voice control as
  for screen readers; a one-key command acts only where it belongs (WCAG
  2.1.4); and a new reference, uia.md, says what each Lbc control exposes
  through UI Automation and how to look at the tree.

**summarizeLogs reports the kit's own check as what it is.** In C:\HomerDev,
check recognizes the kit and hands over to checkHomerDev, with no totals; the
summary had called that "FAILED: no totals".

## 1.50.0 -- 2 October 2026

**Stages: from a build to a release version.** HomerDev.md sets out the
sequence every Homer resource follows, since nothing built is finished for
good: a build on the builder's computer; a development release, public and
labelled as such, for the testers who asked for new work; and, from time to
time, a release version for everybody, after a higher bar -- no known serious
problem, testers' real use, a full JAWS and NVDA test pass, current documents
with the license named, an installer tried on a fresh computer, and for the
kit checkHomerDev and evalSkills. A serious problem in a release version is
fixed through a development release first. The homer-build-release skill
starts from the stages.

**homer-db says exactly how DbDo follows foreign keys.** DbDo follows fields
named <singular>_id; declared REFERENCES are shown by Table Summary and read by
checkDb, and following a differently named declared key is planned in DbDo.

## 1.49.1 -- 2 October 2026

**homer-db: two ways to relate records, both first-class.** The skill now sets
out that DbDo supports traditional foreign keys, named <singular>_id as in the
Northwind and Chinook templates and best also declared with REFERENCES, and the
maps table, which links any record to any other with a kind from lookups, in the
same database or apart. It adds two triggers per table that keep maps links
whole: when a record's prime changes its links follow it, and when it is
deleted its links go too. checkDb now reads declared foreign keys and warns
when a table in a database with maps lacks those triggers. The reference notes
two gaps in DbDo itself: links are re-pointed only when a prime definition is
rebuilt, not when a record is edited, and DbDo's own tables are recognized by
name alone.

## 1.49.0 -- 2 October 2026

**homer-db, a skill for SQLite databases the DbDo way.** It sets out the
conventions DbDo's generator and its Trail templates follow: plural lower-case
tables with a singular id, the standard fields added, edited, url, notes, tags,
look, prime and marked in their order, DbDo's field types, the edited trigger
and unique prime index, the lookups, maps and views tables, pick lists in
alphabetical order, rows short enough to be heard, a first letter for each
table, and a database's own folder with its .inix settings, reports and
scripts. Its checkDb script reads a .db file, or every .db under a folder, and
reports each departure as a failure or a warning, with a log beside the
database. Run over DbDo's templates, it found most tables without the edited
trigger, lookups and maps without a unique prime index, and DbDo's generator
deriving an id by dropping a trailing s (storie_id), all recorded in the
skill's reference.

**Homer creates .inix, never .ini.** HomerDev.md and the homer-code skill now
say so: .ini is deprecated in Homer and used only where another program requires
it, such as an NVDA add-on's manifest.ini, or to read an old Homer .ini once.

## 1.48.0 -- 2 October 2026

**Every resource names its license, briefly, with a link.** An app and the kit
are MIT, in License.md; a page is Creative Commons Attribution-ShareAlike 4.0,
the license Wikipedia's text uses; a collection is CC BY-SA 4.0 for its own
selection, arrangement and wording, while what it gathers from others keeps
its owners' terms and the document says so in one sentence. kind.py holds the
table (licenseFor). check gains a license finding for every kind. post adds the
kind's license to a page's front matter when the source lacks it and logs a
reminder; the kit's page layout shows the license in its footer. newHomerApp's
ReadMe names the MIT License. The podcast-directory, app-help-guide and
blind-creators builders write the license lines and the one-sentence notice
themselves. HomerDev.md has a new section, "Licenses for each kind".

## 1.47.0 -- 2 October 2026

**evalSkills: measuring whether the skills help.** scripts\evalSkills.cmd and
evalSkills.py ask Claude Code, headless, for the same small program several
times without the Homer skills and several times with them and the three
sentences, build each with the kit's sample build script, and score them with
check and uiCheck. The runs happen in a fresh folder outside the kit, so the
plain runs cannot see the kit by accident; uiCheck tests only what the task
asked for, and check's findings that partly measure Homer conventions are
reported apart. The report and log go to the kit's logs folder. --dry-run
prepares everything without asking the AI. HomerDev.md explains it under
"Measuring the difference the skills make".

**The gathered accessibility skills are linked, not copied.** help\A11ySkills.md
and its .htm leave the kit; the kit's build removes them when it finds them.
They live in their own repository, which states each skill's license: 142 are
MIT and 33 are under the GNU Affero General Public License, whose full texts
inside an MIT-licensed kit could be mistaken for MIT. HomerSkills.md,
HomerDev.md and the skills index link to that repository.

**Fewer proposed skills, measurement first.** HomerSkills.md now folds the
proposed homer-ui-check into an extension of uiCheck, which already reads the
UI Automation tree; joins homer-test-pass to homer-audit as its last step;
requires homer-listen to label every report as a prediction and name what
still needs a real screen reader; and puts evalSkills first in the suggested
order, rerun after every change.

**Comments match 1.46.0.** The build templates' and sample builds' opening
notes no longer say the kit is looked for in C:\HomerDev.

## 1.46.0 -- 2 October 2026

**Any drive, any depth.** Only Windows and folder names are now assumed: the
kit is a folder named HomerDev, a project is a folder named for itself, and
either may be on any drive and at any level -- C:\HomerDev beside C:\EdSharp
and D:\Work\HomerDev beside D:\Work\EdSharp work alike. Nothing in a script
names drive C any more.

Every script and build finds the kit the same way: the HomerDev environment
variable; then the current folder and every folder above it, and the script's
own folder and every folder above it, each either the kit or holding a
HomerDev folder; then a HomerDev folder at the top of any fixed drive. This
replaces "C:\HomerDev" in the app build templates, the four sample builds,
push, post, buildTutorials, tidy and the kind loader in every Python script.
kind.py gains findKit, and "kind --kit" prints the kit it finds.

newHomerApp puts a new app beside the kit rather than at the top of drive C.
The installer template, compiled by hand, takes the HomerDev folder beside the
app instead of C:\HomerDev. The sample builds find the compiler under
%ProgramFiles% and %ProgramFiles(x86)%, wherever Windows put them.
HomerDev.md has a new section, "Where the kit and your projects live", and the
ReadMe and Developer.md say the same.

## 1.45.0 -- 2 October 2026

**Four kinds of Homer resource, and every script knows which it is in.** The
kit now serves apps, collections, the kit itself and pages, and they need
different things: a page has no build, a collection has no installer, the kit
checks itself. scripts\kind.py decides which a folder holds from one fact
each, checked in order -- the kit's own files, then an installer script or a
program source named for the folder (an app), then a document named for the
folder (a page), then many documents at the top (a collection) -- and kind.cmd
says it aloud with the reason.

Every kit script now asks first and acts accordingly. check runs every check
on an app, only the document checks on a page or a collection (with a new
check that a page has its title and .htm, and a collection its ReadMe and an
.htm for every .md), and sends the kit to checkHomerDev. post publishes an
app's, the kit's or a collection's page to gh-pages and a page to main.
push, tidy and unpushed tell a page that is not a repository that post
publishes it. uiCheck and the three tutorial scripts leave a page or a
collection alone. fixEncoding covers a page's documents, scripts and site files
without a RepoFiles.txt. renameBuild leaves a page or collection alone.
newHomerApp will not start an app on top of another kind. updateAppBuilds
touches apps only, finds the build under its current name, build.cmd, and adds
kind.cmd and kind.py to each app's kitTools, as the build templates now do.

A script declines only on positive evidence. Where kind.py is missing or
cannot place a folder, a script does what it did before, so nothing that
worked stops working. HomerDev.md has a new chapter, "Four kinds of Homer
resource", listing what each script does for each kind; homer-build-release
and homer-page start from it.

**Not yet changed: release.** scripts\release.cmd and release.ps1 are kept on
this disk only, so they were not part of this update. They should release an
app and the kit, and decline a page (post releases it) and a collection.

## 1.44.0 -- 2 October 2026

**Publish a page with post, and a skill to go with it.** scripts\post.cmd and
post.ps1 publish a project's document as a GitHub Page that meets WCAG 2.2 AA
and the Homer conventions. An app (a folder that is a git repository) has its
guide, help\<App>.md, published to a gh-pages branch, so push and release keep
main and the tags to themselves, and no release is made. A page project (a
folder that is not a repository) is the repository: post creates it, publishes
to main, keeps its description equal to the title and subtitle, and releases
the document's version. -DryRun stages everything and stops. The log is
logs\<App>-post-yyyyMMdd-HHmmss.log. An app opts in by naming post.cmd and
post.ps1 in kitTools.

post prepares the page the way the first ones taught: the byte order mark is
removed from everything Jekyll reads, every heading gets Pandoc's id so one
contents list works in the .htm and on the web, a body h1 that repeats the
title is dropped so the page has one h1, Liquid-looking text is wrapped in raw,
kramdown's hard wraps are turned off, the .htm files beside the document go up
with it, self.md never does, and staged text is CRLF under "* -text" with
images marked binary.

The new homer-page skill gives the steps, the front matter fields (title,
subtitle, description, version, lang, and logo, image and image_alt for
pictures), and two references: what makes a page meet WCAG and the Homer rules,
and what Jekyll and git need. Its templates folder holds the kit's page layout
and stylesheet, which post uses when a project has none: one h1, a skip link,
landmarks, underlined links, colors measured against WCAG with each ratio
noted, a visible focus outline, Atkinson Hyperlegible, and support for reduced
motion and Windows high contrast. GitHub's Cayman theme alone fails several of
these.

**Where to read more.** HomerDev.md and the ReadMe now point to Blind Vibe
Coding, a directory of resources on building apps nonvisually with AI, which
lists HomerDev and was itself published with post.

## 1.43.59 -- 1 October 2026

**Two documents about skills, in help.** A11ySkills.md gathers 175 published
accessibility skills from eight collections, each with its facts, license and
full text, as a reference for anyone writing a Homer skill. HomerSkills.md
reads them for what they teach the kit: learnings that fit the HomerDev
guidelines, questions that need a decision before any guideline changes, and
proposed new skills (homer-listen, homer-ui-check, homer-audit,
homer-bug-report, homer-test-pass) and improvements to existing ones.
HomerDev.md's chapter on Claude skills and the skills index point to both.

**Dollar signs stay text in every document.** The kit's build converts
Markdown with Pandoc's dollar-sign mathematics turned off, so a workflow's
${{ secrets }} or a price in a document is shown as written.

## 1.43.58 -- 1 October 2026

**The kit's build command is "build" too.** In C:\HomerDev, as in every app
folder, the command is now `build`: buildHomerDev.cmd and buildHomerDev.py
are build.cmd and build.py, and the documents, skills, templates and scripts
say "build". The kit's own build removes the old pair when it finds them
beside the new one, so unzipping the kit over an older copy leaves nothing
behind, and the push records it. check's "buildname" now holds the kit to
the same rule as the apps; tidy and renameBuild still leave the kit to its
own build. renameBuild, when it renames an app, also changes the app's
messages that said "run buildHomerDev" to "run build".

## 1.43.57 -- 1 October 2026

**The kit keeps buildHomerDev, and its own release goes through.** 1.43.55
said the kit's build script keeps its name, but check's new "buildname" did
not know the kit from an app, and failed the kit's own release; 1.43.56's
tidy would even have renamed it. check, tidy and renameBuild now recognize
the kit by its buildHomerDev.py and leave it alone.

## 1.43.56 -- 1 October 2026

**tidy gives the build script its short name by itself.** After 1.43.55,
every app's release stopped at check's "buildname", because no app had been
renamed yet. Tidy runs before every push and is refreshed from the kit at
every build, so it now runs the kit's renameBuild whenever build<App>.cmd or
build<App>.ps1 is still there -- git mv, every reference updated, its own
log -- and the push that follows records it. The usual build, tidy, push,
release sequence needs no extra step.

## 1.43.55 -- 1 October 2026

**An app's build script is build.cmd.** The folder already names the app, so
build<App>.cmd said it twice. newHomerApp now writes build.cmd (and build.ps1
where a build has a PowerShell half); the templates, release's messages, push,
the documents and the skills say "build". check gains "buildname", which fails
an app whose script still has the old name, and names the fix: the new
scripts\renameBuild, which renames build<App>.cmd and .ps1 through git mv,
changes every reference in the app's own files -- .htm pages and .gitignore
included -- except History.md and History.htm, and logs
each change to logs\<App>-renameBuild-<time>.log. renameBuild all does every
app beside the kit. check's build step and the kit's scan for stale app
builds accept either name. The kit's own buildHomerDev, and the samples, which
share one folder, keep their names.

## 1.43.54 -- 1 October 2026

**A build steps over every released number, as it always meant to.** Each
build takes the next version and skips any number already tagged on GitHub,
by searching git's list of tags with findstr /e. git writes that list with LF
line ends, and findstr /e matches only before CR LF, so nothing ever matched.
For most apps it did not matter; EdSharp has releases from long ago above its
current number, so its builds chose v5.0.32, then 33, 34, 35 and 36, each
already on GitHub, and each release rightly refused. The tag list is now
rewritten with CR LF before the search, and the build log says how many tags
it read. The build templates and the four samples carry the fix; release 1.43.53's
evidence lines showed it ("GitHub has a published release tagged v5.0.36",
among 43). homer-build-release's failures reference gains the case.

## 1.43.53 -- 1 October 2026

**release shows GitHub's answer when it decides a version is already out.**
EdSharp's releases said "already on GitHub" for 5.0.32 through 5.0.35, each
straight after a build that had chosen a new number, and the log showed
nothing of what GitHub had said. Now release prints how many releases GitHub
lists, the newest tags, and whether the one asked for is among them. The list
is read as one block of text, however gh splits its output into lines. When
the list cannot be read, GitHub's own record of that tag is fetched and read
-- a published release names the tag and is not a draft -- instead of trusting
the exit code of gh release view, which through gh.cmd has said "found" for
releases that did not exist.

## 1.43.52 -- 1 October 2026

**No Ollama window left open after an install.** Ollama's own installer
starts its desktop app when it finishes, and the app opens a chat window,
which confuses someone who never asked for it: Homer apps call Ollama behind
the scenes and never use its window. installOllama now closes that window
after installing, updating or reinstalling -- politely, as Alt+F4 would, so
the app and the Ollama service keep running -- waiting up to 20 seconds for it
to appear, and logs whether it closed one. Apps whose builds copy the kit's
installOllama (DbDo, FileDir, HomerScribe) take it at their next build.

## 1.43.51 -- 30 September 2026

**check enforces the finish page.** EdSharp's installer, called migrated, still
left its Git, Node.js, Ollama and model boxes unmarked, Install and Update
alike, and DbDo's left Ollama unmarked, offered its model with no verb, and
opened its NVDA add-on, which starts NVDA. The new "finish" check reads the
installer the build compiles and fails: an Install or Update box not marked, a
Reinstall box marked, an unmarked Launch box, a component box without Install,
Update or Reinstall, a box that starts NVDA, and a label saying NVDA must be
running. Run on the apps, it finds those two and passes the rest.

**The box decides, the script does.** installOllama announced "Checking for a
newer version" when the finish page had already compared versions and said
Update or Reinstall. It now takes `update` or `reinstall` from its box, says
"Updating Ollama to the newest version" or "Reinstalling Ollama", reinstalls
with winget install --force when asked, and reports what happened. The
template's Update and Reinstall boxes pass the word; FinishPage.md says so.

**check's "local" exemptions.** A JAWS settings path split over two lines,
and the one-time code that moves an earlier version's files out of Roaming,
no longer count as using the Roaming tree.

## 1.43.50 -- 30 September 2026

**Nothing of Homer's own in Roaming, JAWS's folders included.** The fingerprint
that tells Install, Update and Reinstall apart for the JAWS scripts was a file
written into each JAWS version's settings folder, under %APPDATA%. It is now a
line per JAWS version in %LOCALAPPDATA%\\<App>\\jawsScripts.inix, and an old
marker file is removed from the JAWS folder at the next install. The only files
a Homer installer puts under Roaming are the JAWS scripts and the NVDA add-on
themselves, where those readers read them. The same change is made in EdSharp's
and HomerView's own JAWS installers. HomerDev.md, homer-code and
homer-screen-reader say so.

## 1.43.49 -- 30 September 2026

**Only the local tree, never Roaming.** Every Homer app keeps everything of its
own under %LOCALAPPDATA%\\<App> and nothing under %APPDATA%\\<App>.

- Paths.moveFromRoaming (Python: paths.moveFromRoaming) moves what an earlier
  version left under the Roaming tree to the same place under the local one,
  keeps a Roaming file where a local one of that name already exists, removes
  the Roaming folder once it is empty, and returns a line per action for the
  log. An app calls it once, after the log starts.
- The JAWS settings record, jawsSettings.log, which Say's installer kept under
  %APPDATA%\\<App>, is now under %LOCALAPPDATA%\\<App>; an older record is moved
  there the first time it is looked for, so an uninstall still finds it.
- check gains "local": any use of the Roaming tree in a project's code,
  installer or scripts fails, except where it names JAWS's or NVDA's own
  folders, which live there. Run on the apps, it finds DbDo (now fixed),
  EdSharp, FileDir and HomerView.
- HomerDev.md, homer-code and homer-migrate say so.

## 1.43.48 -- 30 September 2026

**A running program's log cannot be deleted again.** 1.43.40 opened each
session log with delete sharing as well as read-write sharing, so that zipping
a logs folder would not stop on the log of a program still running. It also
let "Zip then delete" or the recycle bin remove that log while the program
went on writing to it -- into a file no one could see -- so a whole session's
record could vanish, as FileDir's did on 30 September. Read-write sharing
stays, so the live log can still be copied or zipped; deleting it is refused,
as it was before.

**Nowhere to write is not a reason to write nothing.** If a program's logs
folder cannot be made, its session is logged in the temporary folder, and the
log's first line says why.

## 1.43.47 -- 30 September 2026

**The skills learn from EdSharp's and HomerView's installers.** FinishPage.md
(which homer-installer carries) now says what the Results box holds -- the
install location first, the logs folder last, one line per marked box, an
Update that says whether it happened, one blank line at most -- and how Launch
works: marked, a marker, the app started as the person once the box is closed.
homer-installer's components reference gains "Failures that looked like
success": the winget update limited to machine scope that never updated, the
support folder that only grew until stale scripts reached every JAWS
settings folder, the check that passed on an old installer in exec, and NVDA
started over JAWS. homer-migrate's checklist gains the screen reader,
Results-box and cleared-folder items; homer-build-release's failures, the
release run twice.

## 1.43.46 -- 29 September 2026

**NVDA add-ons are installed without starting NVDA.** Starting nvda.exe
--install-add-on brought a second screen reader up talking over JAWS, and for
EdSharp on 29 September stopped on an invalid command line parameter with
nothing installed -- NVDA's own log recorded no add-on activity at all.
installScreenReaderSupport now does what NVDA's installAddonBundle does, to
the end NVDA's next start would reach: the add-on is unpacked, any installed
copy moved aside to <name>.delete (a suffix NVDA skips) and the new one moved
into %APPDATA%\\nvda\\addons\\<name>, with the old one put back if the move
fails. NVDA loads it at its next start. The log names the add-on, its version
and NVDA-version range, whether NVDA was running, every step, and an
installTasks.py whose install step this way does not run. homer-screen-
reader's notes say how.

## 1.43.45 -- 29 September 2026

**The screen reader state check shows its evidence.** For NVDA,
installScreenReaderSupport's state mode now logs the add-on's name, the
shipped version and the installed one (or "none"), and the lines about
add-ons from NVDA's own logs -- %TEMP%\\nvda.log and nvda-old.log for an
installed NVDA, read with sharing because NVDA holds them open -- so one setup
log shows what the installer offered and what NVDA did with the add-on.
homer-screen-reader's reference gains the rules learned with EdSharp: the
add-on carries the app's version, nvda.exe is started through the shell
(CreateProcess refuses it with code 740), an accepted add-on waits as
<name>.pendingInstall, and where NVDA keeps its log.

## 1.43.44 -- 29 September 2026

**An NVDA add-on waiting for NVDA's restart counts as installed.** NVDA keeps
an add-on it has just accepted as <name>.pendingInstall until it restarts, so
an install right after accepting it would still have offered "Install NVDA
add-on". The state check reads the pending copy's manifest too.

## 1.43.43 -- 29 September 2026

**The JAWS scripts and the NVDA add-on are components like any other.** Their
boxes say Install, Update or Reinstall by what is on the computer, marked for
Install and Update and unmarked for Reinstall, and they are no longer placed
first: each group -- Install, Update, Reinstall -- is in alphabetical order by
component name, ignoring case, with Launch and the user guide still last.

- installScreenReaderSupport gains a state mode, "state jaws <file>" and
  "state nvda <file>", which answers none, install, update or reinstall. For
  JAWS it compares a fingerprint of the script sources in <App>_JAWS.zip --
  their names and contents, since the zip's own bytes change with every build
  -- with the one it now writes into each JAWS version's settings folder when
  the scripts compile there (and removes with them on failure). A JAWS version
  installed since, or scripts from before fingerprints, read as Update. For
  NVDA it compares the add-on's manifest version with the installed one's.
- HomerComponents gains homerReaderState, homerReaderIs and homerReaderLabel,
  which ask once per reader, log the answer, and word the box.
- The template's finish page is rebuilt in the new order; FinishPage.md and
  homer-installer's components reference say how.

## 1.43.42 -- 29 September 2026

**The program the finish page launches runs as the person.** The template's
startIfAsked started it with Exec through cmd, which still runs it with the
installer's elevated rights; it now uses ExecAsOriginalUser, so the program
runs as it will every other time. Each app's installer gets the change when
it is next migrated; homer-migrate's checklist gains the item, with EdSharp's
case: its Launch box was unmarked, so pressing Enter on its finish page
installed EdSharp and never opened it.

## 1.43.41 -- 29 September 2026

**A compiled script can still reach an installer through a wildcard.** FileDir
5.0.122's JAWS zip carried sources only, but its installer's `scripts\jaws\*`
line still packed filedir.jsb and homer.jsb. The failures reference gains the
case: add Excludes: "*.jsb", and have the build delete any .jsb left in
scripts\jaws.

## 1.43.40 -- 29 September 2026

**A program's live log can be read, copied or deleted while it is written.**
Log.cs opened the session log with a plain StreamWriter, which lets another
program read it only if that program does not also ask to write, and never
delete it. On 29 September FileDir's Zip then delete, run on its own logs
folder, met "File In Use" on the log of the FileDir that was running. The log
is now opened with read, write and delete sharing, so a zipper, an editor or
the recycle bin can work with it; the running program keeps writing.

## 1.43.39 -- 29 September 2026

**JAWS scripts are compiled on the user's machine or not installed at all.**
No compiled .jsb is shipped any more: one built by another JAWS version may
not suit the user's.

- The kit's installScreenReaderSupport, for each JAWS version, unpacks the
  sources, compiles each with that version's own scompile.exe, and checks for
  the .jsb. If a version has no compiler, or any source fails, every file the
  run put in that settings folder is removed and any file it replaced is put
  back; the compiler's words go to the setup log. It reports each version, and
  NVDA, in <App>_screenReaders.txt beside the setup log.
- HomerComponents gains homerScreenReaderOutcome, which the Results box reads
  for those lines -- "JAWS 2026 scripts: installed and compiled", or "NOT
  installed -- they did not compile (FileDir.jss); nothing was left behind" --
  and clears the file when Finish is pressed. The template's Results box and
  FileDir's call it.
- HomerView's installer no longer ships a prebuilt HomerView.jsb or falls back
  to one; when any version does not compile, its own removal takes out
  everything the run placed, and its Results box says the scripts are not
  installed and why. EdSharp's does the same, and treats a missing compiler as
  a failure rather than leaving uncompiled scripts. Both installers exclude
  any .jsb from what they carry.

**Every kit document has one H1, its title, and a contents list.** HomerDev.md,
History.md, Developer.md, HomerDev_update.md, License.md and Hotkeys.md used H1
for their chapters, versions or parts; each chapter is now an H2 and every
heading below it one level down, with a linked contents list after the title.
ReadMe.md gains a contents list and Announce.md's first section its proper
level. A heading in HomerDev.md that followed a list with no blank line was
not a heading at all to Pandoc; every heading now has a blank line before it.
homer-ui's reference is taken from HomerDev.md's H2 chapters accordingly.
The kit's documents check reports 0 findings.

## 1.43.38 -- 29 September 2026

**Compiled JAWS scripts are never shipped or pushed.** A .jsb runs on the JAWS
version that built it and on later ones, so one built on the developer's
machine may not suit the user's. The installer compiles each .jss with every
installed version's own scompile.exe (1.43.37); now nothing else supplies a
.jsb. tidy's never-pushed list gains *.jsb, and FileDir's build, which packed
filedir.jsb and homer.jsb into FileDir_JAWS.zip, packs the sources only.

**homer-screen-reader carries the publishers' own guides.** Freedom
Scientific's JAWS scripting documentation and NV Access's and the add-on
team's NVDA guides, as gathered on 30 and 31 August, go into the skill's
references, to be searched for a function or API rather than read whole. What
they taught is in jaws-and-nvda.md: how JAWS resolves a call and what
"unknown function call" means, scripts against functions, overriding with
Default:: and why a user default.jss must Use default.jsb, AutoStartEvent and
AutoFinishEvent, the standard includes, scompile, the byte order mark as
JAWS's sign of UTF-8, JAWS 2026's new syntax that older versions cannot
compile; and for NVDA, which script wins a key (a global plugin over every app
module), never blocking NVDA, relative imports against sys.path, ui.message,
and testing.

## 1.43.37 -- 29 September 2026

**A skill for screen reader scripting: homer-screen-reader.** When a script is
needed at all (most speech goes through Say from the app), the rules on both
readers -- one set of commands, measured for parity; the keys of homer-ui;
keys scoped to their program, never default.jkm or MyExtensions; speech -- and
where JAWS scripts and NVDA add-ons live, ship and install. Its reference,
jaws-and-nvda.md, holds what HomerView's and EdSharp's scripts taught: which
files JAWS loads, layering over the factory scripts, key-map sections,
compiling for each JAWS version and why the compilers disagree, an add-on's
structure and gestures, carrying the kit's modules inside an add-on, and how
to diagnose a script that does not load or answers "Unknown script call". It
carries the JAWS script style guide from help.

**installScreenReaderSupport compiles the JAWS scripts it unpacks.** It
unpacked <App>_JAWS.zip into each JAWS version's settings folder and stopped
there, so a .jss shipped without its .jsb was never run. Each .jss in the zip
is now compiled in place by that version's own scompile.exe, as EdSharp's and
HomerView's installers do, with each exit code in the setup log.

## 1.43.36 -- 28 September 2026

From the builds and releases of 28 September at 21:40, when nine apps were
built on the kit's new layout and eight released:

- **HomerView's installer could not find the kit.** Its build took the kit's
  folder to be two levels above a C# source, true until the sources moved into
  exec\\CSharp; it told Inno Setup the kit was C:\\HomerDev\\exec, and the
  include of HomerComponents.iss failed. It now climbs to the nearest folder
  holding Templates\\HomerComponents.iss. The release that followed stopped, as
  it should, on the failed build. The failures reference gains the case.
- **HomerView's build log is in the Homer line format**, as EdSharp's became in
  1.43.22.
- **summarizeLogs reads more version lines**: "Version: 1.0.261 -> 1.0.262"
  and EdSharp's "Version: 5.0.18 (from version.txt ...)".

## 1.43.35 -- 28 September 2026

**homer-new-app asks first whether it should be a program at all.** When the
need is keeping and reporting on records, a DbDo database is usually the better
answer, and JobTrail -- JobTrail.db with its .inix, reports and scripts under
DbDo's templates -- is the example the skill now describes, with DbDo's other
Trails. Taken from DbDo as it is on GitHub, 28 September.

**Only a project under git counts as an app.** The kit build's stale-script
warning named C:\\Jobrise, and it was then treated as an app. There is no such
app: Jobrise was a name considered and rejected for what became JobTrail, a
DbDo database rather than a program, and the folder is left from that. The
warning, and updateAppBuilds when no app is named, now pass over a folder with
no .git: the kit's build notes it as a possible leftover, and updateAppBuilds
changes it only when it is named.

## 1.43.34 -- 28 September 2026

**summarizeLogs shows a build's warnings.** The kit's build of 21:26 succeeded
and warned that Jobrise's build script still looks for the kit's old layout,
but the summary said only "result=succeeded". A build's WARN lines now follow
its result, even when it succeeded.

## 1.43.33 -- 28 September 2026

From the logs of 28 September at 21:03, when the kit's new warning named nine
apps and every app build but urlCheck's stopped with "no kit found":

- **updateAppBuilds, a kit tool that brings app build scripts to the kit's
  layout.** Run from C:\\HomerDev, it finds each app beside the kit whose build
  script still names the old CSharp or homer paths and changes only those:
  \\CSharp\\ to \\exec\\CSharp\\, homer\\log.py to exec\\Python\\log.py, PyInstaller's
  --paths to exec\\Python and its hidden imports to plain names, and in a Python
  app's own source "from homer import" to "import". Each changed file is copied
  first into the app's notes folder. It serves an app with no current zip --
  Jobrise, which the warning named -- and anyone who would rather not unzip
  ten.
- **The warning finds HomerView too.** It looked for CSharp\\Lbc.cs, and
  HomerView's build asks for CSharp\\Inix.cs; any kit path not under exec now
  counts. Its message names updateAppBuilds.
- **A leading level word is the level.** "WARN: ..." was written as
  "WARN  WARN: ..."; the word now sets the level and is not repeated.

## 1.43.32 -- 28 September 2026

**The last planned skill: homer-migrate.** Bringing an existing app onto the
kit, or auditing one that has drifted: read the current files before changing
anything, work through a checklist by area -- the build script's kit contract,
layout, lists, installer, checks, version, Elevate, documents and logging --
each item with what it looked like when it was wrong in the migrations of 25
to 28 September, then deliver only the files that change and prove the result
through a build, a check and a confirmed release.

**buildHomerDev names apps whose build script is stale.** On 28 September
urlFido's build stopped twice with "no kit found": its build script was still
the copy that looked for the kit's old layout, since its newest urlFido.zip
had not been unzipped. The kit's build now looks at each app folder beside
it and warns, by name, of any build script that still names the old CSharp or
homer paths.

## 1.43.31 -- 28 September 2026

**A skill for starting an app: homer-new-app.** Choosing the shape (a single
tool, a multiple-document app, an NVDA add-on) and the language, the fruit
basket to start from, newHomerApp, the starters to fill in -- source,
installer, build settings, acceptance checks, lists and documents -- and the
first build, repository and release, with a checklist.

**newHomerApp brought up to the kit.** Writing the skill showed it was behind:

- On a kit cloned from GitHub it stopped at once with "Template missing:
  self.md" -- git never carries a file named self.md -- and after that it
  would have wanted installOllama.cmd, installScreenReaderSupport.cmd and
  finish.cmd from Templates, where they no longer are. It no longer copies
  them: the first build puts the kit's scripts in scripts, where the Homer
  layout keeps them.
- It now writes RepoFiles.txt, LocalFiles.txt, .gitattributes, ReadMe.md,
  License.md (the MIT license) and starters in help for the guide, Announce,
  Developer and History, with the notebook self.md written from its own text.
- Its log goes to the kit's logs folder as
  HomerDev-newHomerApp-<stamp>.log, not beside the script.

**The template's acceptance checks run exec\\<App>.exe.** They ran a bare
<App>.exe, which is not found from the project folder, where the program
is built into exec.

**The kit check no longer asks for Templates\\self.md**, which git never
carries, so a fresh clone of the kit checks clean.

## 1.43.30 -- 28 September 2026

From the kit build of 28 September at 20:17:

- **buildHomerDev no longer rewrites old names inside a skill.** Its rename
  pass, which turns checkHomerApp into check and gitPush into push across the
  kit, rewrote homer-build-release's failures.md, whose point was to list the
  old names an old build script calls. It now passes over .claude.
- **No .htm beside a skill's files.** The document conversion made an .htm
  for every SKILL.md and reference -- 30 of them -- which then sat in git and
  in every packed skill. It now converts only the skills index,
  .claude\\skills\\ReadMe.md; the build deletes the ones earlier builds wrote,
  and the packer leaves any .htm out.
- **One line per command in the scripts' logs.** "RUN: ..." and then
  "EXIT: 0" on a separate line become `run start cmd="..."` and
  `run exit=0 ms=304 cmd="..."`, so a single line says what ran, how it ended
  and how long it took; a command that cannot start is an ERROR line naming
  both. In check, tidy, unpushed and buildHomerDev.

## 1.43.29 -- 28 September 2026

From the logs of 28 September, when HomerScribe's and urlFido's builds failed
and urlFido was released anyway:

- **release stops after a failed build.** urlFido's build stopped at once --
  its build script was still the copy that looked for the kit's old layout --
  and the release that followed republished the day-before installer as if new,
  since version.txt still matched it. release now reads the newest build log
  and goes on only when it says the build succeeded; -Force overrides.
- **release could not tell a published version from a new one** in Windows
  PowerShell 5.1, whose ConvertFrom-Json writes a JSON array as a single
  object: the check asked -not of the whole array, which is false, so every
  tag read as unreleased. The list is now assigned and then enumerated.
- **A failed build takes no number.** The templates' builds step version.txt
  when they begin; now, when one fails, the number goes back. HomerScribe's
  failed build had left 1.0.260 in version.txt beside a 1.0.259 installer, and
  its release refused. All eight app build scripts made from the templates
  carry the same, and require this kit.
- **HomerScribe's build ends its log on every failure.** Its "kit not found"
  and "kit too old" paths left with exit /b and wrote no build end line; they
  go through :failed. And its yt-dlp update ran twice; it runs once.
- **homer-build-release's failures reference** gains all four.

## 1.43.28 -- 28 September 2026

**A skill for documents: homer-docs.** The document set every app ships and
what each holds (document-set.md), the ninth-grade reading level, saying the
word a key comes from, key names, counts, lists rather than tables, verified
links with readable text, page breaks, the heading structure of a guide, and
how a History entry is written. Its script, checkDocs, reports documents
missing from the set, a .md without its .htm or with an older one, a document
without exactly one H1, a skipped heading level, bare URLs, a long document
with no contents list, and each document's reading grade, flagging one a user
reads that is above grade 9.

Run on the kit itself, it found two bare URLs, now links, in Announce.md and
Tutorials.md. It also finds that the kit's longest documents -- HomerDev.md,
History.md, Developer.md and the migration briefing -- use H1 for their
chapters and have no contents list, which the Homer heading rule asks of a
guide.

## 1.43.27 -- 28 September 2026

**A skill for the interface: homer-ui.** Lbc dialogs and their focus order,
labels and accessible names, access and trigger letters, flat menus, hotkeys
and their exceptions, the Alt+Control rule, the selection and navigation keys,
the function-key families, the grave accent, key names, the command table,
speech, and the three shapes of app -- the rules a screen reader user relies
on, in one place.

**A skill can carry chapters of a kit document.** homer-ui's reference,
ui-guide.md, is made at each build from four chapters of HomerDev.md -- Lbc,
keys and key names, direct speech, and the three kinds of app -- with a
contents list, so the skill never holds a second copy that drifts.

**HomerDev.md: two sections back where they belong.** "Claude skills" and
"Finish page wording" had been added inside the chapter on keys; the first is
now a chapter of its own, and the second sits with the installer's log.

## 1.43.26 -- 28 September 2026

**A skill for converting files: homer-convert.** It picks the tool by what is
converted: Pandoc for a Homer document's Markdown to .htm, with a title, a
contents list for a long document, and the pagebreak filter; 2htm for Word,
Excel, PowerPoint, PDF, CSV, JSON, HTML, Markdown and text to accessible .htm
or .txt, with its options; inixVert for tables among .inix, .csv, .tsv,
Markdown and .xlsx; and Pandoc for the rest. Its reference, conversions.md,
lists the 120 format pairs in EdSharp's Import and Export tables with the
command for each, noting that EdSharp reads GitHub's Markdown where a Homer
document uses Pandoc's. Its script, toHomerEncoding, puts converted files into
the Homer encoding -- UTF-8 with a byte order mark and CRLF, none for .cmd,
.bat and SKILL.md -- since Pandoc and most converters write neither.

## 1.43.25 -- 28 September 2026

**Two more skills, and the tutorial skill carries the kit's guide.**

- **homer-elevate**: the Elevate Version feature. F11 checks GitHub for a newer
  release and offers to fetch and run its installer: an item on a multiple-
  document app's Help menu, or the version section and Yes/No buttons of a
  single-dialog app's Help box, through the kit's Elevate class in C# or
  Python.
- **homer-installer**: the Inno Setup installer -- machine-wide installs, the
  folders things go to, which optional components to offer, install scripts,
  and the finish page. Its references are FinishPage.md, copied from help, and
  components.md, the kit's calls for declaring a component, its three [Run]
  entries, labels, outcomes, Ollama models and detection.
- **homer-tutorial** now carries the kit's Tutorials.md, copied from help at
  each build: the conventions for spoken walks refined over many tutorials.

**FinishPage.md is the one account of the finish page.** It now holds the
wording rules that were in HomerDev.md -- the verb first, a short use in
parentheses, a box each for JAWS and NVDA, JAWS first, no word the tick
already says -- with two more: offer only the app's own components, and
install shared ones machine-wide. HomerDev.md points to it. It also names the
Results box's title and the logged verdicts.

**One order for the boxes: Install, Update, Reinstall.** FinishPage.md said so
in one section and "Install, Reinstall, Update" in another, and homerGroup
followed the second. The marked boxes now come first everywhere, then the
unmarked ones, so homerOrder, which the Results box lists by, matches the page.

## 1.43.24 -- 28 September 2026

**A skill for writing Homer code: homer-code.** The second development skill.
Its SKILL.md holds the Camel Type rules that matter most -- Hungarian
prefixes, c_ constants, lower camel case, functions rather than subroutines,
one-line ifs, for-each loops, sorted declarations and imports, a detailed log
from every script -- with the encoding rule and the instruction to build on
the kit's classes. Its references are kit-libraries.md, what each C# class
and Python module offers and how an app compiles or imports it, and the kit's
own style guides.

**A skill carries the kit's documents, copied at each build.** A skill
uploaded to claude.ai cannot read C:\\HomerDev, so homer-code carries the style
guides for C#, Python and JAWS script and the logging convention. buildHomerDev
copies them from help into the skill's references before packing, so they are
always the kit's current rules; LocalFiles.txt keeps the copies out of git,
which carries the originals. Anthropic's guidance asks a reference longer than
100 lines to open with a contents list, so the three long style guides now
have one.

## 1.43.23 -- 28 September 2026

**A skill for the build and release cycle: homer-build-release.** The first of
the Homer development skills. It teaches Claude the cycle -- buildHomerDev,
build, a quick test, tidy, push, release -- and how to read what the steps
leave. Its three references hold what is not obvious from the logs: the
lists and git rules (RepoFiles.txt, LocalFiles.txt, KeepEncoding.txt, what
stays tracked, the whitelist, the folder layout), the Homer log line, and the
failures that have each cost a run, with symptom, cause and fix. Its script,
summarizeLogs, turns a folder or zip of uploaded logs into one report: per app,
the newest build's result and version, the check's counts and failures, the
release's outcome with its version and whether GitHub confirmed it as latest,
tidy's changes and push's outcome. It reads the kit's own build as well as an
app's, and skips files that are not Homer logs. Tested on the uploads of 26 to
28 September, where it found each failure this chat found by hand.

## 1.43.22 -- 27 September 2026

From the first run of all ten apps on 1.43.21, whose program and script logs
came out in the new format:

- **An abbreviation is a word in a key.** Log.cs made "CLR" into cLR; it and
  log.py now write clr, as they write nvdaClient for "NVDA client".
- **The scripts name Windows as the programs do**: "Windows 11 25H2
  (10.0.26200.9550)" in tidy's, check's and every kit script's log, where they
  wrote Python's "Windows-11-10.0.26200-SP0".
- **The build templates' ISO start and end lines reach the apps.** An app's
  build script is its own copy of the template, made when the app was, so
  1.43.21's change to the template reached no existing app: 2htm's log still
  began "2htm build started Sun 09/27/2026 17:06:47.56". All ten apps' build
  scripts now start and end with `build start app=...` and `build end
  result=...`, EdSharp's build engine stamps every line in the Homer format,
  and DbDo's no longer writes "(Pacific time, Seattle)" after a time with no
  offset.

**An empty log no longer stops a release.** The kit's release on 28 September
was refused over three zero-byte files in logs. check now passes over logs --
a run's record is not part of the project -- and tidy deletes a zero-byte log
as it does any other empty file.

**The libraries live in exec, each named for its platform.** exec holds the
code an app's core work runs on, in any form -- native, .NET, or source for an
interpreter -- and scripts the tools that maintain the code base or extend an
app beyond its core. So the kit's C# classes are now exec\\CSharp and its Python
modules exec\\Python, beside exec\\Homer.dll. C# and Python are equal platforms,
so neither goes by the name Homer on the Python side: each module is imported
by its own name -- `import log`, `import inix, paths` -- as each C# class is a
class of its own, and the homer package and its __init__.py are gone. This also
ends homer sharing its first letter with help at the top of the kit. Every
build template, sample and app build script finds the kit by
exec\\CSharp\\Lbc.cs or exec\\Python\\log.py; a Python app's build puts
exec\\Python on PyInstaller's path and names each module plainly with
--hidden-import. buildHomerDev removes the old copies from CSharp, homer and
exec\\homer once the new ones are in place, and the old folders once empty.
exec stays off every repository, but tidy now honours a RepoFiles.txt line
inside a folder kept off it: the kit's .gitignore ignores exec's contents
("/exec/*") and puts exec/CSharp and exec/Python back after, since git never
looks inside a folder it ignores whole. fixEncoding no longer passes over exec,
touching there, as everywhere, only what RepoFiles.txt names.

**The skills have a home: .claude\\skills.** Claude Code finds a project's
skills there and nowhere else -- `.claude\skills\<name>\SKILL.md`, one folder
deep -- and the leading dot gives the folder a first letter of its own beside
scripts. homer-tutorial moves there from Templates\\skills, since a skill is not
something an app is made from, and three join it: app-help-guide,
blind-creators and podcast-directory, their descriptions put in the third
person as Anthropic's guidance asks. An index, ReadMe.md, sits beside them.
buildHomerDev packs each into exec\\skills\\<name>.zip for claude.ai. A new
KeepEncoding.txt keeps SKILL.md free of a byte order mark, which would hide its
front matter, and HomerDev.md gains "Claude skills", the rules for writing one.

## 1.43.21 -- 27 September 2026

**One log line format, for machines and for people.** From the session logs
of 2htm, EdSharp, FileDir, urlCheck and urlFido, run on 27 September:

- **Every line is stamped** with an ISO 8601 time, milliseconds and UTC offset.
  Before, the header said "Started 2026-09-27 16:16:40" and each line after it
  only "16:16:40", with no date and no offset, and blank lines, headings and
  settings carried no stamp at all.
- **Facts are key=value.** "    Log file                 = C:\..." is now
  `env logFile=C:\...`; "Ran: pandoc   exit code 1" is `run exit=1 cmd=pandoc`,
  with `ms=` when timed; "Session ended ... after 0 seconds" is
  `session end seconds=0.214`.
- **Windows is reported truly.** 2htm and urlFido logged "Microsoft Windows NT
  6.2.9200.0" -- Windows 8 -- on Windows 11: Environment.OSVersion answers that
  to any program whose manifest does not name Windows 10. The version now comes
  from the registry: "Windows 11 25H2 (10.0.26200.7462)".
- **The screen reader facts are facts.** The header's "Screen reader = Speech
  pipeline diagnostic" line, followed by the diagnostic's lines unindented and
  unstamped, is four facts: jawsRunning, nvdaClient, nvdaRunning,
  screenReaderFlag. Say.speechDiagnostic, the text shown to a person, no longer
  tells 2htm's and urlFido's users to put a DLL beside EdSharp.exe.
- **Python programs log what C# programs do**: the same keys, the true Windows
  version, and the screen reader facts, where urlCheck's header had none.
- **A fact is written once**: FileDir's header repeated Version and Program,
  and DbDo's the command line.
- **The kit's Python scripts** -- check, tidy, fixEncoding, unpushed,
  checkTutorial, uiCheck, buildHomerDev, checkHomerDev and newHomerApp --
  stamp every line the same way, with ERROR on a line that says ERROR, FAIL or
  FAILED, and WARN on one that says WARN.

And from the build, tidy, push, check and release logs of the same day:

- **Each kit script opens and closes the same way.** "tidy started 2026-09-27
  16:20:06", "Script: ...", "Python: 3.14.3 (tags/v3.14.3:323c59a, Feb ...)",
  "Platform: ...", "Command line: ..." and "Finished ..." are now
  `tidy start pid=...`, `env script=...`, `env python=3.14.3`,
  `env windows=...`, `env project=...`, `env arguments=...`, `settings ...`
  and `tidy end`, in every script. tidy no longer logs do-it, which it has not
  had since 1.43.9.
- **The build templates, push and the release launcher** start and end with
  an ISO 8601 line -- `build start app=2htm`, `build end result=succeeded` or
  `result=failed`, `release launch end exit=0` -- instead of "%DATE% %TIME%",
  which Windows writes as "Sun 09/27/2026 16:18:38.77" and whose form changes
  with the regional settings. The lines between still carry no stamp: a
  command's own output, from csc or Inno Setup, is appended as it comes.

The format is set out in HomerDev.md, "How a log line is written".

## 1.43.20 -- 27 September 2026

From reinstalling all ten apps:

- **installScreenReaderSupport named the app "scripts".** Installers put it in
  scripts, and it climbed out of exec only, so FileDir's finish page looked for
  scripts_JAWS.zip, logged to %LOCALAPPDATA%\scripts\logs, and installed no
  JAWS scripts. It now climbs out of scripts too. It also takes "jaws" or
  "nvda" to install one reader's support, so each has its own box.
- **JAWS and NVDA have a box each, JAWS first**, in the template: "Install JAWS
  scripts" and "Install NVDA add-on", and the same with Update.
- **The Results box is titled "<App> Setup Results".** Inno's MsgBox has no
  caption of its own, so the box was announced as the wizard's. homerResultsBox
  shows the same OK box through Windows' MessageBox, with the title.
- **Every component verdict is logged**: what was found and whether its box
  offers Install, Update or Reinstall. Before, only EdSharp and DbDo, with
  their own probes, recorded why a box was marked.
- **Finish page wording** is written down in HomerDev.md, and the template's
  Launch and guide boxes follow it.

## 1.43.19 -- 26 September 2026

**The grave accent family is a kit convention.** HomerDev.md's "Choosing a
key" now sets out EdSharp's arrangement: Alt+Grave and Alt+Shift+Grave for
volume, Control+Grave and Control+Shift+Grave for rate, and the screen reader
key plus Grave for toggling punctuation, so punctuation never shares a key with
the other four. HomerView had given Toggle Punctuation Control+Shift+Grave,
Voice Slower's key.

**The templates need this kit.** build_APP_.cmd and build_APP_Py.cmd name
1.43.19 as kitNeeded, so a new app starts with every tidy, check and release
fix of the day.

## 1.43.18 -- 26 September 2026

**check reads a key combination whole, and in Python reads the gestures.** It
matched "Alt+Control" plus one more word, so Alt+Control+Shift+H was read as
Alt+Control+Shift, with Shift taken for the key. It also counted every mention
of a key in a Python file -- HomerView tells its user "Press
Alt+Control+Shift+H" in eight places, and one docstring still named a key the
add-on no longer binds -- 15 "reserved" findings, none of them a binding.
Now a combination is read with its Shift and its key; in a .py file only the
gestures NVDA binds ("kb:alt+control+shift+h") are keys; and the app's own
desktop shortcut is compared whole, modifiers and all, with the HotKey its
installer gives the desktop icon. Proved: HomerView and FileDir pass, and a
C# Alt+Control+S and a Python kb:alt+control+t are still caught.

## 1.43.17 -- 26 September 2026

**check never waits for a key.** Each acceptance command now runs with empty
input, so a "pause" or a prompt in it returns at once. HomerView's quality
check ended with "Press any key to close this window"; check captured its
output, so nothing was shown, and the release sat silent until it was stopped
by hand. The console now also names each acceptance command as it starts, so
a long one -- HomerView's accept list rebuilds the whole program -- is seen to
be running.

## 1.43.16 -- 26 September 2026

**version.py is kept out of git at the top of a project only.** tidy never
pushes the version.py a Python app's build generates beside its source, but a
bare name matched anywhere: HomerView's NVDA add-on carries its own
homer\version.py, which the add-on imports, and tidy would have untracked it.
The name is now /version.py, and a leading / anchors any name in tidy's lists
to the top of the project, as it does in .gitignore. Proved on HomerView's
repository: the add-on's version.py stays tracked.

## 1.43.15 -- 26 September 2026

**release publishes a draft and proves the release is the latest.** EdSharp's
v5.0.15 already existed on GitHub as a draft, left by an earlier run: invisible
to the public, so the list of releases rightly said it was not released, while
"gh release view" found it. release uploaded the installer to the draft and
reported success, because the download link answers for any earlier release
with an installer of the same name. Now an existing release is edited with
--draft=false --latest, and a failure is shown; and before calling a release
published, release asks GitHub which release it calls latest and stops unless
it is this one.

**check reads only the .inix files the project names**, as it does its
sources. FileDir's pre-kit Hotkeys.inix at the top, superseded by
configs\Hotkeys.inix, still named keys the program no longer has.

## 1.43.14 -- 26 September 2026

**check's key test no longer cries wolf on an app with a menu bar.** Run on
FileDir it reported 47 key problems, 40 of them false, from three blind spots:

- A method declared with no modifier -- FileDir's "void menuEditRename_Click(
  object sender, EventArgs e) {" at the left margin -- did not start a new
  owner, so every caption after it was counted as one earlier method's.
- A caption tested again in code -- ButtonDialog(..., {"&No", "&Yes"}) and then
  case "&No" -- counted as a second claim on its letter. Only two DIFFERENT
  captions with one letter compete now.
- A whole menu bar built in one constructor was one owner. A caption assigned
  to menuEdit... or miEdit... now belongs to the Edit menu, and one assigned to
  menuEdit itself to the menu bar.

The app's own desktop shortcut letter, read from its installer's HotKey, is no
longer reported as a reserved Alt+Control key: FileDir's Hotkeys.inix lists
Alt+Control+F because that is how FileDir is opened. What remains for FileDir
are its three real Alt+Control timer keys.

**buildHomerDev stops trying the 1.42.1 patch to release.ps1**, which release
no longer needs; every kit build logged that it could not apply it.

## 1.43.13 -- 26 September 2026

**release reads GitHub's list of releases rather than trusting an exit code.**
Even asking GitHub alone (1.43.12), it said EdSharp 5.0.15 was already
released minutes after the build, which steps over every tagged number, had
chosen 5.0.15. On that machine gh is gh.cmd, and the exit code of a batch file
passed back through cmd is not a reliable yes or no. release now asks gh for
the tag names of the repository's releases as JSON and looks for the tag among
them, ignoring drafts; only if that list cannot be read does it fall back to
"gh release view".

## 1.43.12 -- 26 September 2026

**release asks GitHub whether a version is released, and no one else.** It
also counted a tag on this machine as a release, so a tag left by an earlier run
that stopped before publishing made EdSharp 5.0.14 "already released" when
nothing was on GitHub -- its build, which steps over every number tagged on
origin, had just used 5.0.14. Now a release exists only when gh finds it; a tag
on this machine alone is pushed and published by the tag step. Without gh, a
local tag is still the answer, as there is nothing else to ask.

## 1.43.11 -- 26 September 2026

**tidy leaves a file where the project says it lives.** EdSharp keeps the two
libraries its repository carries, and the ones its build fetches, at the top of
the project, and its installer ships them from exec, where the build copies
them. Seeing the installer's exec\ names, tidy "put them in place", found exec
already held a copy, and moved every one into notes -- and git recorded
Tektosyne.dll and nvdaControllerClient.dll as deleted. A file RepoFiles.txt or
LocalFiles.txt names where it is now stays. Proved: with the installer naming
exec\Tektosyne.dll, tidy moved neither Tektosyne.dll nor Markdig.dll.

**KeepEncoding.txt: other people's files keep their encoding.** A project may
carry third-party tools, dictionaries, or files that show another encoding; a
byte order mark on a Lua filter or a tool's config is read as part of its first
line. KeepEncoding.txt, beside RepoFiles.txt and in the same form, names what
fixEncoding and check leave exactly as they are. tidy treats it as a project
file, and the whitelist always keeps it. Proved: a .lua file under a kept
folder stayed without a mark while the project's own .inix was fixed.

**check looks only at the project's own sources**, the files RepoFiles.txt
names, as its encoding test already did. EdSharp's release was refused over a
fruitBasket.cs in its pre-kit Samples folder, still on disk but no longer part
of the project.

## 1.43.10 -- 26 September 2026

**A name in RepoFiles.txt outranks a pattern in LocalFiles.txt**, in tidy's
choice of what stays tracked and in the whitelist .gitignore. EdSharp carries
Tektosyne.dll, which cannot be fetched, while its LocalFiles.txt says *.dll for
the libraries the build fetches; 1.43.9 would have untracked it. A file named
exactly in RepoFiles.txt now stays tracked and is put back after the
LocalFiles.txt patterns. Anything the kit never pushes -- the release scripts,
Version.cs, any .exe -- is untracked wherever it is. Proved on an
EdSharp-shaped repository: Tektosyne.dll and nvdaControllerClient.dll stayed;
Markdig.dll, the release script, Version.cs, version.txt and a stale Lbc.cs
were untracked; a new .dll stayed ignored.

**The whitelist puts back .gitattributes** as it does .gitignore, so the file
that keeps the Homer CRLF line endings is never left out of a repository.

## 1.43.9 -- 26 September 2026

**tidy just does it.** It no longer prints a plan and waits for --do-it: one
run carries the plan out. Nothing is lost -- a stray goes into notes, which is
on this disk and never in git, and the log names every move; the only
deletions are zero-byte files and things the build fetches again. --do-it is
still accepted and changes nothing, so an old habit does no harm.

**tidy untracks what RepoFiles.txt leaves out.** Its repository survey used
the folder's test of belonging, which also accepts what LocalFiles.txt, the
installer and the standing names allow -- version.txt and any .cs among them.
So on DbDo it reported "0 files tracked that the project does not name" while
version.txt, Version.cs, release.cmd and release.ps1 were all tracked. A
tracked file now stays only when RepoFiles.txt names it and LocalFiles.txt does
not; the files themselves stay on disk. Proved on a DbDo-shaped repository:
those four and a stray temp.txt were untracked, the rest kept.

**release parses again.** 1.43.8's message "version.txt says $sFileVersion: the
last build" is a drive-qualified variable to PowerShell, and the whole script
failed to parse; the launcher log caught it. Written ${sFileVersion} now, and
no other string has the pattern.

## 1.43.8 -- 26 September 2026

**The renamed scripts called their neighbours by the old names.** After 1.42
renamed homerTidy to tidy and the rest, tidy.cmd still ran "%~dp0homerTidy.py",
check.cmd "%~dp0checkHomerApp.py", unpushed.cmd "%~dp0gitUnpushed.py",
installOllama.cmd "%~dp0homerInstall.cmd", and push.cmd asked whether
"%~dp0homerTidy.cmd" existed before rewriting the whitelist. The build's rename
step was meant to fix such lines, but its pattern would not match a name with a
digit before it, and every one of these follows the 0 of %~dp0. So in every
app that refreshed them, tidy and check stopped at once, and push skipped the
whitelist without a word -- DbDo's push that day committed version.txt,
Version.cs and the release scripts, which its RepoFiles.txt leaves out.

- The five scripts call tidy.py, check.py, unpushed.py and installCommon.cmd.
- The rename pattern allows a digit before a name.
- buildHomerDev reports any script in scripts that calls a neighbour which is
  not there, unless the same line first asks whether it exists. Proved by
  putting homerTidy.py back into a copy of tidy.cmd: the check named it.

**release asks git and gh through System.Diagnostics.Process**, with both
streams captured, instead of through cmd /c. The 1.43.7 edition built cmd
lines that Windows PowerShell 5.1 quotes its own way, and the first release
with it stopped on "The syntax of the command is incorrect".

**release.cmd keeps a launcher log**, logs\<App>-release-launch-<stamp>.log,
with the command line, PowerShell's error stream and the exit code, so a
failure before release.ps1's own transcript starts still leaves a record.

## 1.43.7 -- 26 September 2026

**release, the script that used to be tagRelease, fixed from the day's logs.**
It is not in the kit's repository -- by standing rule the release scripts never
are -- but it lives in C:\HomerDev\scripts and every app's build refreshes it
from there, so this zip carries it. Of six releases on 26 September, three
stopped and the three that published looked as if they had failed:

- **Where the installer is.** DbDo, EdSharp and FileDir stopped with "<App>_setup.exe
  not found". It looks at the top of the project, where every Homer build
  writes it, and now also in exec, where DbDo wrote it before 1.0.200, saying
  so. The message names both places and the build to run.
- **An older installer is not published.** HomerView was published as 1.48.53
  while its version.txt said 1.48.63: its builds had stepped the number without
  finishing a new installer, and the release tagged the old one with only a
  note. It now stops and says to build; -Force publishes the older one anyway.
- **No false alarms.** Every "is this tag here yet?" question printed red
  NativeCommandError blocks, because Windows PowerShell 5.1 records each line a
  native program writes to stderr as an error, even with 2>$null. Those
  questions now go through cmd, which discards stderr first.
- **The check runs first.** The documents said release runs scripts\check before
  publishing; only HomerScribe's own copy did. Now every copy does, and stops
  when the check fails. -NoCheck skips it.

## 1.43.6 -- 26 September 2026

**Python apps build their WinForms dialogs with the C# LbcDialog.** A Python
app with a WinForms interface had to write its dialogs by hand, since the
kit's homer\lbc.py is Lbc for wxPython, which NVDA code needs. Rather than a
second Lbc written in Python and kept in step by hand, the C# one is now
reachable from Python:

- **buildHomerDev compiles exec\Homer.dll** from CSharp\Elevate, Inix, Lbc,
  Log, Paths, Say, Util and Web, after the samples (whose C# build installs
  the Build Tools where needed). A failure is reported with the samples'.
- **homer\lbcnet.py** loads it through pythonnet from the program's bundle,
  beside the program, or the kit's exec folder; sets the thread to a
  single-threaded apartment; and returns the Homer namespace. strings() and
  keyHandler() give runWithButtons its string[] and commandKey its
  Func<Keys, bool>.
- **build_APP_Py.cmd** has a homerDll setting: 1 bundles
  C:\HomerDev\exec\Homer.dll into the program, and the build stops with a
  plain message when buildHomerDev has not made it yet.

The focus order, keys, Help box and version check are therefore the same in
both languages by construction. urlCheck 1.12.3 is the first user.

## 1.43.5 -- 26 September 2026

**seedVersion is a floor in both build templates.** It was only a starting
point, used when version.txt was missing, although its comment said "nothing
lower than this". 2htm showed the gap: its machine already had a version.txt
holding 1.18.4, so its first kit build stepped to 1.18.5 while its documents
named 1.19.0. Now a version.txt below seedVersion is raised to it, logged,
and taken as it is for that build, the same as a newly made one. A number
already at or above the floor is stepped as before.

## 1.43.4 -- 26 September 2026

**check no longer starts a windowed program.** Its smoke test ran the program
with --help, which a console program answers and exits; a windowed one --
bookFido, and every MDI app -- opens its window and waits for a person, so the
check sat for its whole fifteen-minute timeout and then called that a failure.
The PE header now says which kind a program is, and a windowed one is reported
as started by hand. Proved on the real executables: bookFido.exe reads as
windowed, urlFido.exe as console.

## 1.43.3 -- 26 September 2026

**Templates\build_APP_.cmd lost half a Python template.** 1.43.2's C# template
was assembled from the Python one, and the piece meant to be its version
subroutines was cut from the first ":seedVersion" in the file -- the one in
"call :seedVersion" -- so 278 lines of the Python template followed the C#
subroutines: a second :seedVersion, a second :failed, and the Python build
steps. cmd takes the first label it meets, so "call :seedVersion" landed in the
pasted copy, found no version.txt, and the build stopped with "Build FAILED"
written twice and nothing else. urlFido's first build did exactly that. The
pasted copy is gone.

**buildHomerDev checks every .cmd in Templates, Templates\samples and scripts
for a label defined twice, and for a goto or call to a label that does not
exist.** Neither is ever an error to cmd; both are now problems the kit build
reports. Proved by adding a second :failed and a jump to a missing label to a
copy of the template: the check named both.

## 1.43.2 -- 26 September 2026

**Templates\build_APP_.cmd keeps the same contract as the Python template,
clause for clause.** It had fallen behind: the program went to the top of the
project, no kit version was checked, a missing version.txt became 1.0.0, kit
tools were refreshed only if present and without a word when not, and any
running copy of the program -- the installed one included -- stopped the
build. Now: kitNeeded with a trimmed comparison; version.txt seeded from the
app's number or one past its newest release tag, written into Version.cs;
Roslyn found with vswhere or installed with winget as the Build Tools, never
the Framework's C# 5 csc; the kit classes named in homerModules compiled from
the kit, and an app's stale copies of them deleted; NuGet packages and NVDA's
controller client fetched (the client from NV Access's published
controllerClient.zip, 2025.3, beside the program or embedded); the program
built into exec\; only a copy running from the project's own exec reported,
never closed; the kit tools refreshed by name and retired ones deleted; every
.md given its .htm; fixEncoding; every help\ file checked against the
installer; /DHomerDev= to ISCC; one log per run in logs\. urlFido's
buildUrlFido.cmd is the worked example.

buildHomerDev no longer notes a missing retired loop in the C# template: the
list is a retiredTools= variable now, as in the Python template, and the
renaming leaves that line alone.

## 1.43.1 -- 26 September 2026

**buildHomerDev no longer rewrites the Python template's retired list.** Its
first 1.43.0 run did: "REWROTE old script names in Templates\build_APP_Py.cmd"
turned checkHomerApp, gitPush, homerTidy and tagRelease into check, push, tidy
and release, so an app made from the template would have deleted, on every
build, the tools it had just refreshed. The renaming skipped only the C#
template's retired loop; it now skips the retiredTools= line too, and this kit
ships the template whole again.

**The installer template takes the program from exec when it is there**, and
ships every document in help\. A build in the Homer layout -- the Python
template's, HomerScribe's, HomerView's -- leaves the program in exec\, and the
template named it only at the top of the project. An older build that leaves
it at the top still works. A new define, AppLaunchParams, is what the program
is started with after the Results box, as its desktop shortcut starts it.

**urlCheck's installer follows the template's pattern whole**: the component
table included from the kit the build names, the marked boxes noted when Finish
is pressed, the Results box, then the launch -- with no components registered,
since urlCheck needs none.

## 1.43.0 -- 26 September 2026

**The Python side brought level with the C# side**, from moving urlCheck, the
first Python app, to the kit.

**homer\elevate.py**, the Python Elevate: configure, check, isNewer, describe,
update and offer, with the same outcome numbers as Elevate.cs. Its boxes are
Windows message boxes through ctypes, so it serves a wx program, a WinForms
program through pythonnet, or one with no window. It takes over the version
comparison of **homer\version.py, which is retired**: every build writes a
version.py of its own, so .gitignore and the checks treat the name as
generated, the module was never pushed, and the kit's check reported it
missing on every build.

**homer\say.py speaks outside NVDA.** Inside NVDA it still uses ui.message;
outside, it tries JAWS by COM (pywin32 or pythonnet, whichever is there), then
the NVDA controller client DLL through ctypes. say("Column 3", "Row 12",
"Paid") sends three utterances with nothing between them, as Say.cs does; a
trailing True is still the interrupt flag.

**Templates\build_APP_Py.cmd keeps the whole contract**: kitNeeded with a
trimmed comparison; version.txt seeded from the app's own number or one past
its newest release tag, never from 1.0.0 over a released app; version.py
written every build; Python found or installed by winget and a .venv rebuilt
when its Python differs; the program built into exec\ with PyInstaller's
scratch in work\ and the kit's modules named by --hidden-import; a copy running
from the project's own exec reported, never closed; the kit tools the app
names refreshed and retired ones deleted; every .md given its .htm when newer;
fixEncoding; every file in help\ and every scripts\install*.cmd checked
against the installer's Source: lines; /DHomerDev= passed to ISCC; one log per
run in logs\.

**scripts\check.py**: the smoke test looks in exec\ first -- before, it looked
only at the top of the project and found nothing for any app moved to the
layout; the key check reads a Python function as a window's builder, and does
not count an HTML entity such as &amp; as a trigger letter.

**Templates\_APP__setup.iss**: the previous install is read once, in
InitializeSetup. Read lazily, a fresh install cached nothing and the finish
page's Check: functions then found the install that had just been made,
offering "Update the JAWS scripts" where "Install" belonged. The component
table is included from the kit named by /DHomerDev.

**scripts\tidy.py puts back files named one by one in a subfolder.** The
whitelist began "/*", which ignores the folder help itself, and git never
looks inside an ignored folder, so "!/help/Announce.md" put back nothing:
every file named individually in help\ or scripts\ -- as the rules for
RepoFiles.txt ask -- was silently left out of the repository. The folder is
now put back and its contents ignored again ("!/help/" then "/help/*") before
the named files. Proved with git on urlCheck's list: before the fix 15 files
were staged and 19 left out; after it, all 34. **Run scripts\tidy --gitignore
in every app whose RepoFiles.txt names files inside a folder** (HomerView's
scripts, for one) and push: those files may never have gone up.

**help\CamelType_Python.md** joins the C# and JAWS script documents, moved
from urlCheck and updated for the c_ constant prefix and the kit's imports.
buildHomerDev now empties the old Python\ and Samples\ folders, whose last
files no move pair reached. HomerDev.md and paths.py no longer say to put
C:\HomerDev\Python on the path, or that a development folder stays flat.

## 1.42.1 -- 26 September 2026

release no longer shows two red error blocks on a release that
succeeded: asking git whether a tag exists, and gh whether a release
exists, normally gets the answer no, and that answer is no longer
recorded as an error. push now notices when GitHub says a repository
has moved, and points origin at the new address once, so the notice
stops. Both are patched into the scripts in place by buildHomerDev,
keeping everything else in them.

## 1.42.0 -- 26 September 2026

The scripts have shorter names: tidy (was homerTidy), push (gitPush),
unpushed (gitUnpushed), release (tagRelease), check (checkHomerApp),
finish (homerFinish) and installCommon (homerInstall). buildHomerDev
renames them in place, keeping their content, rewrites the old names
in the kit's files, and adds them to the template's retired list so each
app's build removes its old copies. Each app's own build script names
the new ones and needs kit 1.42.0. The renaming and retiring now run
whether or not pandoc is present. help\HomerDev_update.md now holds
everything HomerView's migration taught, as rules.

## 1.41.3 -- 26 September 2026

Three fixes to the installer template, all found by building FileDir's
installer from it -- the first app to do so on this machine.

**isOlderInstalled no longer uses PackVersionString**, which this Inno Setup 6
does not have: the compile stopped at the Code section with "Unknown identifier".
The comparison is written out in plain Pascal -- each dotted part read as a
number and compared in turn -- so an installer's version check does not depend
on the compiler's version.

**CopyFile in place of FileCopy**, which Inno has renamed and reports as a hint
on every build. The line keeps the setup log with the program's own logs.

**UsedUserAreasWarning=no.** The template writes the setup log and the launch
marker to the profile of whoever answered the elevation prompt, on purpose and
with a comment saying so. A warning read past on every build teaches people to
read past warnings.

## 1.41.2 -- 26 September 2026

`commandKey` is settable on the dialog, not only on its form. 1.41.1 put the
hook on LbcForm, where ProcessCmdKey runs, and forgot the property on
LbcDialog that hands it through -- so an app holding a dialog had no way to
reach it. The dialog wraps its form; the app sets `dlg.commandKey` and never has
to know which class holds the override.

## 1.41.1 -- 26 September 2026

**Lbc.cs takes in FileDir's work on it**, so that FileDir can stop carrying a
copy and every app gets what FileDir paid for. The two files had drifted 40 per
cent apart in both directions -- FileDir had thirty-eight methods the kit lacked
and the kit had forty-nine FileDir lacked -- so this is a merge rather than a
replacement, and nothing the kit already did was given up. The same merge
shipped as 1.40.0 and 1.40.1, was compiled clean by the kit's own samples, and
was then overwritten by the 1.41.0 update; it is recorded here so it is not lost
again.

**No control names itself after its own caption or its label.** Thirty-two
AccessibleName assignments are gone: a screen reader reads the caption or the
Label before the control AND the accessible name, so a name repeating either is
heard twice. Four remain, all empty, and for the opposite reason: a layout panel
with no name is reported under the WINDOW's name, so focus arriving through two
nested panels made a screen reader say the dialog's title three times. Help and
the F7 control list now work a control's name out from its Label through
fieldName and nameFromLabel.

**Finding in a list, rebuilt.** Control+J jumps by the line the list shows;
Control+K searches everything known about each item with the keyword syntax --
`red & blue` for both, `red | blue` for either, `chap*` for anything starting
that way; Control+F filters by the same syntax and Control+Shift+F clears it;
F3 and Shift+F3 repeat whichever search was last. Each prompt keeps its own last
ten answers through the historyRead and historyWrite hooks. setListItems,
listSourceIndex and listIsFiltered let an app rebuild a list and still know
which item a visible row is.

**Control+Home and Control+End belong to the control that has them** -- first
and last item in a list, top and bottom in a multiline box -- and move between
fields only where the control has no use for them. **A multiline box starts at
its beginning**, and a read-only one keeps Enter for the default button.

**The status line carries status.** setStatusExtra puts a standing note there,
read with the screen reader's own key and never announced; where a dialog has a
note the note is the whole line. appendStatus keeps a transcript of what a
command said.

**New to the toolkit:** LbcTrackBar and addSlider, a slider that reports its
value in words; commandKey and dialogKey on LbcForm, claimed in ProcessCmdKey
before any control and before the screen reader; focusedControl; runPlain and
close, for a dialog whose buttons are commands; stackFields, which flattens
bands; and an addButton overload with no tip.

**System.Convert is written in full.** Two lines said `Convert.ToString`, which
inside the Homer namespace binds to any app's own `Homer.Convert` class before
it reaches the framework's -- and FileDir has one. A shared class cannot assume
what an app does not define.

Util.cs gains looksLikeText and readSample: whether a file is text at all, and
the sample of bytes that decides it.

## 1.39.1 -- 25 September 2026

help\HomerDev_update.md: the briefing for bringing another Homer app up to
the current kit -- what the kit is, the contract between an app and it
(finding the kit, kitNeeded, compiling against its sources, refreshing its
scripts, the folder layout and why the first letters differ, the two lists,
the four scripts, versions, machine-wide components, the fetching build,
logs and encoding, the finish page, F11, the walks, the check), the lessons
paid for with their dates, the migration in ten steps, and what DbDo and
EdSharp each still need -- and, from 1.39.1, FileDir: its two-branch
repository, copied classes with a per-project namespace, binaries in git,
and earlier editions of the tools. The first release of HomerScribe through the whole
chain -- build, check, push, tag, installer asset -- went through today.

## 1.38.3 -- 25 September 2026

HomerScribe's first release through tagRelease's built-in check was refused
on three counts, two of them the check's own fault and one half mine. The
check demanded FAQ.md, which the default document set never included;
Announce and FAQ are welcome now, never required, and Tutorials is required
only where tutorial scripts exist. It accepted only the kit's Log.start as
evidence of logging; a program that opens its own file under a logs folder
counts. And it judged the encoding of every text file in the folder, strays
included; it judges the files RepoFiles.txt names, the project's own. The
half mine: eighteen delivered .htm files had never been put into the Homer
encoding. scripts\fixEncoding, new, puts every file RepoFiles.txt names into
UTF-8 with a mark and CRLF (.cmd and .bat without the mark), logs to
logs\<App>-encoding-<stamp>.log, and every app's build runs it before the
compile, so the check that follows has nothing to find. tagRelease's probe
for an existing release no longer logs "release not found" as an error.

## 1.38.2 -- 25 September 2026

The tutorial log is readable again: PowerShell's five-line wrapper around a
native program's first standard-error line, and piper's "[info]" progress,
are dropped -- a seven-walk run had logged 186 KB of them, and the "Error"
in "FullyQualifiedErrorId" had slipped through the earlier filter. The
loudness pass logs its setting once per walk and only a failure per piece.
The build log records the tutorial tool's exit code and the time beside its
outcome line.

## 1.38.1 -- 25 September 2026

One rule for where a tool is run: the project is the current folder, or its
parent when the current folder is the project's scripts or exec folder.
homerTidy and checkTutorial already worked that way; gitPush, tagRelease,
checkHomerApp and gitUnpushed now do too -- a push run from scripts had
logged to scripts\logs and looked for RepoFiles.txt there, and a release run
from scripts handed the checks the scripts folder to judge. checkHomerApp
runs build<App>.cmd, the script named after the folder, never another
build*.cmd: it had run buildTutorials.cmd with "nobump" as a script name,
which is where every stray "nobump.inix is not here" came from. Its log and
its evidence report go in logs, named like the rest. And the kit's build
removes the copies of kit tools it finds in C:\bin -- only files bearing a
kit tool's name, each removal logged -- since a push and a release ran from
those stale copies today.

## 1.38.0 -- 25 September 2026

One tool per job, and the names that sounded alike are gone. cleanDir and
tidyRepo, with homerPolicy that only tidyRepo read, are homerTidy; gitRelease
is tagRelease, which now runs the app's checks itself before touching a tag
(-SkipCheck when a caller has just run them, as releaseHomerDev does);
sayTutorial is buildTutorials; installTools, which copied tools into C:\bin
where they went stale, is gone, since every app refreshes its scripts from
the kit on each build. The build deletes a retired file when it finds one and
says so; checkHomerDev reports any kit tool found on the PATH outside the kit
as a copy to delete; buildHomerDev warns once when C:\bin holds one.

A move-pair bug: Windows does not tell Scripts from scripts, so the pair
that had once moved Scripts\homerInstall.cmd into Templates saw the newly
delivered scripts\homerInstall.cmd as the old copy and deleted it. The pair
is gone and the move list skips any pair whose two sides are the same file.
LocalFiles.txt names the sample programs' build products.

## 1.37.0 -- 25 September 2026

Two folders that broke the first-letter rule, and the kit's copies of shared
scripts. Samples shared its letter with scripts: the four fruit-basket
programs and their build scripts are under Templates\samples, and the
build's move list carries them over and removes the old folder. The shared
install scripts -- homerInstall, installOllama, installScreenReaderSupport,
homerFinish -- were starters in Templates that every app carried under
scripts and let drift; they are kit scripts now, refreshed into each app's
scripts folder by its build, and the newer installOllama from HomerScribe
(which updates through winget rather than saying "already installed") is
the kit's. installModels.cmd stays a template: it names an app's own
models. The template installer ships and runs them from scripts, as
HomerScribe does.

The tutorial tool: the reader speaks through piper even when Kokoro is
here, which halves the minutes; long text is cut at sentences and commas
before Kokoro sees it (a spelled-out web address took 71 seconds whole);
Kokoro runs on two threads, measured faster than all of them; every piece
is brought to one loudness, and ReaderGain scales the reader's; and a
"step N of M" line every four steps says the minutes are speaking.

## 1.36.2 -- 25 September 2026

A build was stopped by hand because its screen said one sentence and then
nothing for three minutes, and the silence read as a second download of
the voices. It was Kokoro speaking walk 01. Now the tutorial tool says once
which voices it has and where from ("Voices: Kokoro, from C:\HomerDev\exec.
Nothing is downloaded."), says "Creating <name>.mp3, N steps" as each walk
starts and "Created <name>.mp3 in N minutes" as it finishes, and both the
kit's build and an app's let those lines reach the screen instead of
capturing them into the build log. Kokoro runs on every processor core
rather than two, and its configuration and progress chatter -- which
PowerShell had been logging as a "NativeCommandError" -- is kept out of
the log except for its timings.

## 1.36.1 -- 25 September 2026

Three faults from the first full run of 1.35 and 1.36, and two more lines
of reader grammar. Kokoro was fetched and unpacked and then not recognised:
the int8 bundle names its model model.int8.onnx, and only model.onnx was
looked for; both are now. "nobump" arrived in the tutorial tool as a script
name, because cmd's %* is not reset by a bare "call": a build now passes
-build, an argument of its own, and the tool ignores any dash-argument it
does not know and names the scripts present when one is asked for by a
wrong name. cleanDir, which judged the folder it was run in and logged
beside itself, forwards to homerTidy with the same arguments. Tutorials.md
and the skill gain the reader's phrasing of a slider with a value, a numeric
edit, a tabbed dialog, a list view item, and a program's loading message.

## 1.36.0 -- 25 September 2026

The screen reader's speech in a tutorial is now checked by code and written
by a skill. scripts\checkTutorial reads every Tutorial_*.inix against the
format and the reader's grammar and names the script and step for each
problem; buildTutorials runs it first and speaks nothing while a problem
stands. It found twelve in HomerScribe's seven walks on its first run and
seven in the kit's own. Templates\skills\homer-tutorial\SKILL.md is a
skill for an AI writing these: the four beats, the grammar of every control
and of an edit box, where a Hear line's truth comes from, and the commands.

## 1.35.1 -- 25 September 2026

gitPush, in the form Jamal has used by hand -- clear the screen, add
everything, commit "Fix." or the message given, push, show the status --
with the guard the day taught: it stops when there is no RepoFiles.txt,
rewrites the whitelist .gitignore from RepoFiles.txt before staging, and
refuses a commit that stages anything over 10 MB, naming the file. Developer.md
gains "The five scripts, and the order they run in": build, gitPush,
homerTidy, tagRelease, gitUnpushed, and what RepoFiles.txt and
LocalFiles.txt each decide.

## 1.35.0 -- 25 September 2026

Four things learnt from one afternoon's logs.

ONLY THE KIT FETCHES THE VOICES. buildHomerDev runs scripts\buildTutorials
with -fetch, which is the one way the tool downloads engines and models; an
app's build finds them in C:\HomerDev\exec or says "Run buildHomerDev" and
speaks nothing. The sherpa-onnx package taken is the shared one, which
carries the executable; the static "lib" package it took before -- hundreds
of megabytes of link libraries and no executable -- is removed when found.

FETCHED THINGS ARE DELETED, NEVER ARCHIVED. A tidy found the old per-app
voices, called all 486 files strays, moved them into notes\other, and
committed them. homerTidy now recognises what a build fetches -- engines,
models, packages -- and deletes it, including anything an earlier tidy put
into notes.

NOTHING IS STAGED WITHOUT A WHITELIST. With no RepoFiles.txt, homerTidy's
"git add -A" swept those 480 files into a commit. Without RepoFiles.txt the
repository is now left exactly as it was, and the console says why.

scripts\gitUnpushed undoes the commits not yet pushed and keeps every file,
so a commit like that one is put right by one command and the next tidy.
gitRelease and gitPush log to logs\ like everything else. Every app's build
refreshes the whole tool set from the kit into its scripts folder --
buildTutorials, makeTutorials, homerTidy, checkHomerApp, tagRelease,
gitRelease, gitPush, gitUnpushed -- so scripts\tagRelease is the release
command in every Homer app, and the copy in C:\bin is retired.

help\Tutorials.md gains the reader's grammar inside an edit box, from a
class on reading and editing text: typing echo, Backspace, Blank, Top and
Bottom of file, the three ways of selecting and their words.

## 1.34.0 -- 25 September 2026

The kit follows the layout it asks of every app. Tools is now scripts:
every build script, every document and RepoFiles.txt say scripts, the
build's move list carries each of the 22 files over and removes the empty
Tools folder, and homerTidy is at C:\HomerDev\scripts\homerTidy.cmd. The
standard folders -- configs, data, exec, help, logs, results, scripts,
templates -- were chosen with distinct first letters so a list of them can
be walked by initial letter, and "tools" collided with "templates".

The tutorial voices live in C:\HomerDev\exec, not a new voices folder: exec
is the Homer folder for binaries that are not in git, and a fetched engine
with the model files beside it is exactly that. Piper's models sit in
exec\piper beside piper.exe, so exec holds one folder per engine.
LocalFiles.txt names exec as never pushed. (1.33.0's voices folder was
never released.)

## 1.33.0 -- 25 September 2026

The tutorial voices live in one place, C:\HomerDev\voices, fetched once and
found by every app's build; they are no longer fetched into each app's
scripts\voices. Neither piper nor sherpa-onnx has an installer, so the kit
names the place, as the one folder every Homer app already relies on.
HOMER_VOICES overrides it. The kit gains LocalFiles.txt, naming voices\ and
logs\ as local and never pushed, and its build skips the voices folder.

## 1.32.0 -- 25 September 2026

The spoken tutorials change shape, and the tools that make them move with
them. Tools\buildTutorials.ps1 writes one .mp3 per walk into help\tutorials
with Tutorials.m3u beside them, and no Tutorials.mkv; makeTutorials.py looks
for the audio there. The reader is a bit slower (ReaderScale 0.64, was 0.56),
at a beta tester's request. Kokoro-82M, run through sherpa-onnx, is the voice
when it can be fetched -- Apache 2.0 throughout, so the audio can be published
under MIT -- with piper's kristin and john as before when it cannot; the
licence findings are in help\Tutorials.md. Templates\build_APP_.cmd and
Templates\_APP__setup.iss carry the new step and ship the audio: the tools
are refreshed from the kit into the app's scripts\ on every build, because
the kit's copy run in place takes the kit for the project.

help\Tutorials.md gains "How a reader phrases a control", the grammar of a
screen reader's speech for every control, taken from two training classes and
naming no reader; and the tutorial scripts are to name none either.

## 1.31.1 -- 25 September 2026

Two build failures from 1.31.0, both fixed. homerNoteTicked was declared a
function with no return type, which Pascal refuses ("colon expected"); it is
a procedure. The two C# sample builds and Templates\build_APP_.cmd compiled
Lbc.cs without the Elevate.cs it now depends on; each lists it.

help\Tutorials.md gains "How a screen reader trainer narrates": nine beats
taken from a professional JAWS training recording -- key, press, hear, then
translate; letters with their phonetic word; the reader quoted word for word
and then paraphrased; silence named; focus verified after every change; the
repeat key taught first; counts used as orientation; controls named as the
reader names them; a breath before each key. Templates\Tutorial_00_Overview.inix
carries the short form.

## 1.31.0 -- 25 September 2026

Two patterns every Homer app is to follow, asked for on this date.

THE ORDER OF THE FINISH-PAGE BOXES: Install (screen reader scripts first,
then components alphabetically), marked; Update, marked, alphabetical;
Reinstall, unmarked, alphabetical; Launch, marked; Open the user guide,
unmarked. Done with three [Run] entries per component, one per verb, using
the new homerIs(i, state) and homerModelIs(model, present) checks; Inno's
script order and Check: do the grouping. FinishPage.md states the rule.
Templates\_APP__setup.iss is rewritten to it -- it includes
HomerComponents.iss, registers Ollama with homerAdd, keeps the screen reader
script entries, reports the Results box from homerOutcomeLine, starts the
program after that box through the launch marker, and its [UninstallDelete]
names only logs and settings, never the whole app-data folder. homerFinish.cmd
is no longer shipped by the template.

THE HELP BOX CHECKS THE WEB FOR A NEWER VERSION. New shared class
CSharp\Elevate.cs: an app calls Elevate.configure(owner, repo, version) once
at startup; the Lbc Help box then ends with "This is version X. Version Y is
on the web." and its buttons become Yes and No -- Yes the default when a newer
version exists, No when this is the newest, OK alone when the web could not be
checked (eight-second timeout, so an offline machine never hangs the box).
Yes fetches <repo>_setup.exe from the latest GitHub release and starts it.
Elevate.offer(owner) does the same conversation in a message box for an F11
handler. LBC NOW REQUIRES ELEVATE.CS: add CSharp\Elevate.cs to every build
that compiles Lbc.cs.

Util.spokenLength(seconds) says a LENGTH in words -- "19 minutes", "1 hour
and 6 minutes", "45 seconds" -- because a screen reader reads "19:00" as
nineteen hundred hours and "1:06:06" as a time of day. HomerScribe reported a
nineteen-minute run as "Took 19:00". A clock reading is only for a POSITION:
where in a film or recording something is.

Lbc.runWithButtons gains a third argument naming the default button, so a
Yes/No box can keep Yes-then-No order with No as the default. The first
label is the default when the argument is absent -- so list OK first: with
Help first, Enter in HomerScribe's source paths field opened Help.

## 1.30.0 -- 25 September 2026

The Results box after an install reports only the boxes that were marked,
from a probe made after the scripts ran: homerNoteTicked records the marked
captions when Finish is pressed (from NextButtonClick at wpFinished);
homerOutcomeLine and homerModelOutcomeLine each return a past-tense line for
a marked box and nothing for one that was not. Until now the box recited
every component from the probe made when the wizard opened -- so a minute
after Whisper was installed and Ollama updated, it said neither had
happened, and it listed three components nobody had asked about.

FinishPage.md gains the Results-box rule and the "Downloading" rule for
install-script console messages.

## 1.29.0 -- 25 September 2026

Four files delivered the day before had landed in folders the kit never had:
Docs, Inno and Scripts. They now sit where RepoFiles.txt says kit files go --
FinishPage.md and Logging.md in help; HomerComponents.iss and homerInstall.cmd
in Templates, beside _APP__setup.iss and installOllama.cmd. The build's move
list removes the old copies once the new ones are in place, and the emptied
folders after them, so nobody deletes anything by hand.

The build's log moves to logs\HomerDev-build-yyyyMMdd-HHmmss.log, one file
per run, and each sample build's log to logs\<App>-build-yyyyMMdd-HHmmss.log
beside its script -- the convention every Homer build follows. The fixed
buildHomerDev.log and build<App>.log at the old places go the same way.

version.txt carries no byte order mark. cmd's set /p, which the app build
scripts use to read it, cannot strip one, and a build refused a kit of
exactly the version it asked for when one was present. normalizeHomer
already knew this; the file had been saved wrongly.

## 1.28.0 -- 24 September 2026

HomerComponents.iss gained a sixth homerAdd argument, the registry Uninstall
key name, checked under HKLM, HKCU and WOW6432Node. An installer runs
elevated, where winget is often unreachable and a per-user tool is not on
the PATH, so Ollama read as absent on a machine that runs it daily. It also
gained Ollama model detection (homerModelPresent, homerModelWanted,
homerModelLabel) from one ollama list call, and Install-Reinstall-Update
grouping with case-insensitive alpha sorting within each group.

homerInstall.cmd resolves the app name with ~f first, so a path ending in
".." cannot yield ".." as the name, and takes a noPause argument in place of
an environment variable. It and the build scripts stamp their logs with
PowerShell's Get-Date; WMIC is gone from Windows 11 and every log had been
named with zeros.

homerTidy.py writes logs\<App>-tidy-yyyyMMdd-HHmmss.log in the project the
script belongs to, worked out by climbing out of scripts, tools or exec,
rather than surveying whatever the current directory was.

Two documents: FinishPage.md, the rule for what a finish-page checkbox says
and whether it starts marked; Logging.md, where logs go and what they open
with.

## 1.27.0 -- 23 September 2026

**Repeated speech is handled in the kit, not app by app.** `Say.say` drops a
line that repeats the last one within a second and a half, or that matches the
title of the window in front or the name of the control with focus -- the three
shapes of duplicate announcement that have been reported for years. `sayForced`
is never guarded, so a toggle can answer twice. Anything dropped is logged with
the reason.

The other mechanism, an accessible name repeating a caption, cannot be fixed at
run time and is now audited instead: every accessible name is compared against
every caption in the same source, and a match fails the check. A new section in
the guide, **Not twice: speech that repeats**, says which is which.

## 1.26.0 -- 22 September 2026

**The published repository was missing most of itself.** The whitelist in
.gitignore still named the documents at the top level, where they were before
they moved into `help`, and named neither `help`, `Tools`, `version.txt` nor the
check and release scripts. So a clone or a downloaded zip had no guide, no
history, no tools and no checker -- which is what an outside audit of the
published archive found. The whitelist is generated from RepoFiles.txt again,
and createHomerDevRepo is in RepoFiles.

**The lesson worth keeping:** the checker runs on the working folder, so it
passed while the thing people actually download was missing sixteen paths. Check
the archive, not the folder it came from.

## 1.25.0 -- 21 September 2026

Runtime logs record the conversation. **Say.onSpoken** sends every utterance to
the app's log, including those withheld because extra speech was off, so a
runtime log holds what the program said beside what the user pressed. A new
**Evidence for the AI** section in the guide sets out the four records of a
session -- build, release, runtime and the screen reader's speech history -- and
how to gather each.

**_APP_.cmd**, a template: with programs built into exec, typing the program's
name at the top of the project would find nothing. This wrapper runs the fresh
build from there.

## 1.24.0 -- 21 September 2026

**LbcMenuItem**, in Lbc.cs: a menu item that tells the screen reader both its
shortcut and its access letter. A stock item's name leaves out the shortcut;
replacing the name to put it in hides the letter, and the reader falls back to
announcing a first letter that may not work. LbcMenuItem answers both itself.
Use it for every item that runs a command; submenus keep the stock item.

**The tutorial narrator** gains a NarratorPitch setting, in semitones, applied
with ffmpeg after piper speaks so the length does not change. The default is -2
with NarratorScale 0.80: a beta tester with the high-frequency loss that comes
with age found the narrator hard to follow at 0.72 and full pitch.

## 1.23.0 -- 21 September 2026

homerTidy learns the Homer layout, and apps stop writing their own clean-up
scripts. It moves a file the installer takes from exec or help into that folder,
sends stray logs to logs, and never surveys exec or logs. A project's
**LocalFiles.txt** names what belongs on this disk but not in the repository --
the per-app customization that a separate cleanDir used to carry -- and every
line of it is written into .gitignore as never pushed.

Also fixed: two identical files the project names, such as the same script in
two sample folders, are no longer treated as duplicates to remove.

## 1.22.1 -- 21 September 2026

tagRelease joins the logs folder: each run writes
`logs\<App>-release-<date>-<time>.log` instead of overwriting `tagRelease.log` at
the top of the project. Install it with `Tools\installTools`, which copies the
kit's tools to C:\bin.

## 1.22.0 -- 21 September 2026

Development logs join the tree. Every build, clean, tidy, tutorial and audit run
writes its own file in the project's `logs` folder, named as the program names
its runtime logs: `<App>-<task>-yyyyMMdd-HHmmss.log`. One session per file, an
alphabetical sort is a chronological one, and one zip gathers them all. The build
template, homerTidy, buildTutorials, makeTutorials and makeHotkeys all follow it.

## 1.21.0 -- 21 September 2026

The development folder takes the installed shape. Sources and build files stay at
the top with ReadMe and License; programs are built into `exec`, documents live
in `help`, tooling in `scripts`. A clean-up script that predates the layout moved
DbDo's `scripts` folder as obsolete, since Windows treats Scripts and scripts as
one name -- the guide now says so.

Also recorded: why Homer menus are long and flat, when a submenu earns its place,
the function-key families, the two rules for letters with the X, Un- and Z
exceptions, and the Hotkeys.md format.

## 1.20.0 -- 20 September 2026

A demo script declares its own terms.

The tutorial .inix gains a `[global]` first section: the voices, their speeds,
the screen reader's flatness, the silence before the first word and between
passages, and where the engines are when they are somewhere unusual. Script 00
sets the series defaults and any later script can override them for itself.

That also gives the file kind a name. An .inix whose sections are speech
passages is a **demo script**, and it says so: `FileTask = demo`, the way report
and accept files declare themselves.

## 1.19.0 -- 20 September 2026

Spoken tutorials become a kit capability.

DbDo grew a set of simulated walkthroughs -- a narrator and a screen reader,
built from text files -- and the tooling was app-specific by accident rather
than by design. It is in the kit now: `buildTutorials` and `makeTutorials` in
Tools, a starter script in Templates, and a section in the guide covering the
format, the tools, the voices and what may be published.

Two things in that section are worth stating on their own.

**The voices are chosen by licence first.** Most of piper's best-known English
voices cannot be redistributed -- lessac is Blizzard 2013, research only; ryan
and the hfc pair are CC BY-NC-SA; libritts_r is fine-tuned from lessac. The kit
installs kristin and john, both trained on public domain recordings, so the
audio an app publishes is free of restrictions.

**Say the word the key comes from.** Now a universal guideline rather than a
tutorial habit: wherever a key is introduced, name the word its letter comes
from. A key whose mnemonic goes unsaid is one somebody has to memorise rather
than understand, and the association is why that key was chosen.

The same rule governs HEADINGS, which is where it is easiest to miss. A section
called "Sorting" teaches the wrong letter, because the command is Order and the
key is O. The test is simple: if the heading were the only thing somebody
remembered, which key would they press?

sayTutorial, which spoke a single script in two SAPI voices, is replaced by
buildTutorials, which does that and everything after it.


## 1.18.0 -- 19 September 2026

A script that shells out to an installer says where the window went.

`buildTutorials` in DbDo appeared to hang while fetching a voice. It was not
hung: a User Account Control prompt had opened behind everything, without taking
focus, and was waiting for an answer nobody knew it had asked for. A sighted
user gets a taskbar flash; a screen reader user gets silence.

So the kit's installer scripts now say, before they start, that Windows may ask
for permission in a window behind this one, and that Alt+Tab finds it. Where the
wait can be watched -- `consent.exe` is the prompt itself -- a script can say
"Windows is asking for permission now" the moment it appears, and give the wait
a time limit so an answer that never comes ends in a sentence rather than a
hang. The guide says all three.


## 1.17.0 -- 19 September 2026

Everything DbDo's installer taught this week, folded back in.

### The destination page

`DisableDirPage=auto` with `UsePreviousAppDir=yes`. A reinstall or an update now
asks nothing and goes where the last one went; a first install still chooses.
HomerScribe already did this and the template did not.

### Probe quoting, which cost three releases

`cmd /c` strips the first and last quote of what follows it, so a probe
beginning with a quoted path -- `"C:\...\ollama.exe" --version` -- lost its
opening quote and ran nothing. Empty output read as "not installed", and an
installer kept offering to install a tool that was already there. The whole
command is now wrapped in one more pair of quotes.

### Detect by looking, not by running

The file and the uninstall registry key are checked first: no process, no
quoting, no PATH, and an elevated installer still sees them. The tool is run
only to learn its version, never to learn whether it exists. Ollama installs per
user, into a profile an elevated installer's PATH cannot reach, which is what
made this the failure it was.

### Three entries per component, with versions in the label

One entry per state -- install, update, already current -- grouped so the ones
that do something come first, only one ever shown. The label carries the
versions and nothing else:

    Install Ollama 0.34.1
    Update Ollama from 0.33.0 to 0.34.1
    Reinstall Ollama 0.34.1 (current version)

A purpose clause belongs only in the fallback, where no version is known. The
launch and guide entries keep the words the other apps use, name and key
substituted and nothing more.

### The Results box is not a checkbox

It always runs and it must run last, so it is started from code in
`DeinitializeSetup` rather than listed on the finish page. A launch checkbox
leaves a marker instead of starting the program, and the summary starts it once
the box has been closed.

### Every probe is logged

Command, exit code, output. Three rounds went into finding a fault that one
logged probe would have shown at once.


## 1.16.0 -- 19 September 2026

Finish-page checkboxes that look before they offer.

DbDo's installer offered to install Ollama on a machine that already had it.
The guideline said what the finish page should contain and not that a checkbox
must first ask the machine, so the template did not either.

Both now do. `ollamaState` asks winget, then looks for the per-user copy at
`%LOCALAPPDATA%\Programs\Ollama\ollama.exe`, and caches the answer: 0 not
installed, 1 out of date, 2 current. `ollamaNeedsInstall` and `ollamaIsPresent`
gate the entries, and `descOllama` writes the label -- install, update, or
reinstall -- so the checkbox says what it would actually do. The pattern is
EdSharp's `devToolState`, at the scale a smaller app needs.

The guide also now states what was previously only in the template: the last
checkbox runs `homerFinish.cmd` rather than the program, because Inno runs the
entries in order and a program started last puts its window over whatever the
other entries were still saying. And it says what the Results box should hold:
the program and where it is, one line per marked checkbox, and the log's
location. Nothing about a step that did not run.


## 1.15.0 -- 19 September 2026

`jobs` became `scripts`, and `samples` folded into `templates`.

The folder layout is now, in the installed tree: `configs`, `data`, `exec`,
`help`, `scripts`, `templates`. In the per-user tree: `configs`, `data`, `logs`,
`results`, `scripts`, `temp`. Every initial is still distinct in each listing,
and `temp` and `templates` still never appear together.

**`jobs` became `scripts`** because the word arrived from mainframe batch
processing and everybody now says scripts. Same letter, better word. `Paths.jobs`
is `Paths.scripts`, `shippedJobs` is `shippedScripts`, and the MDI frame's
command is **Run a Script on Alt+Shift+S**, where it used to be Run a Job on
Alt+Shift+J.

**`samples` folded into `templates`.** A template that shows what is possible is
a sample with a purpose. The alternatives collided: `examples` wants e, which is
`exec`, and `demos` wants d, which is `data`. The installer template ships one
folder now, with a comment saying why.

DbDo needs no change for this: it already keeps its scripts in `Scripts\`.


## 1.14.1 -- 19 September 2026

The build template fetches what it needs.

Reviewing DbDo's build against the kit's own showed that the kit was not
following its own rule in two places. A build script asks the web for what it
needs rather than asking the person, and the template said "Inno Setup was not
found. To produce the installer, open the .iss and click Compile" -- which is a
manual step -- and left pandoc to the same fate.

Both are now installed with winget when they are missing. A missing Inno Setup
after that attempt fails the build rather than quietly skipping the installer,
because the installer is part of a release. And an ISCC that returns 0 without
writing the .exe now fails too.


## 1.14.0 -- 19 September 2026

A module can need an assembly, and now it says so.

DbDo's first build against the kit failed with four copies of

    error CS0246: The type or namespace name 'ZipArchive' could not be found

in `Inix.cs`. Nothing was wrong with `Inix.cs`: reading and writing .xlsx means
reading and writing a zip archive, csc does not resolve `System.IO.Compression`
from csc.rsp, and DbDo's build script did not pass it. The kit's own template
always had, which is why the samples never showed it.

That is the same class of fault as `Mdi.cs` needing `KeyMap.cs`, one level
lower, and nastier: a missing module reports a missing NAME and points at the
build script, while a missing assembly reports a missing TYPE and points at the
module.

So a module now declares both:

    // REQUIRES: KeyMap.cs, Lbc.cs, Log.cs, Paths.cs, Say.cs, Util.cs.
    // ASSEMBLIES: System.IO.Compression.dll, System.IO.Compression.FileSystem.dll.

`Inix.cs`, `Say.cs` and `Web.cs` carry ASSEMBLIES lines, and `checkHomerDev`
reads every build script -- the samples', the templates', and any other it is
pointed at -- for one that compiles a module without the references it names.


## 1.13.5 -- 19 September 2026

`Announce.md` carries the facts a reader asks for first.

Jamal's own explanation of the project, written after the first posting, added
what the draft had left out: that the project consolidates decades of screen
reader oriented development under Windows; that the classes come in equivalent
C# and Python versions, the C# for .NET Framework 4.8 which builds on any modern
Windows and the Python for any recent version; that the functionality covers
layout by code, standard dialogs, and components that help a screen reader user
work with AI assistance or by hand; and that template files help with a build
script and an Inno Setup installer.

All of that is now in the announcement, in the places where a reader would look
for it, and the piece is still one posting at about 2,800 characters.


## 1.13.4 -- 19 September 2026

`Announce.md` leads with what somebody gets.

The previous version listed what the kit contains and left the reader to work out
why that mattered. It now opens with the benefit -- building a small Windows tool
of your own should not require first discovering, by trial and error, what makes
a program work well with a screen reader -- and the features appear underneath as
what makes that possible.

It also follows the form of the other Homer announcements: a title and subtitle,
the date, the licence, the link, and plain paragraphs. One piece of content, 2,581
characters, which fits a LinkedIn post, a Facebook post, or an email as it
stands.


## 1.13.3 -- 19 September 2026

`Announce.md` is one announcement.

It held three versions and a page of notes about character limits and editorial
intent. None of that belongs in a document whose job is to be posted. The file is
now a single piece of content, 2,241 characters of body, which fits LinkedIn's
3,000-character cap, fits Facebook, and reads as an email.

It opens with what the kit is, then says what it is built on, then the features,
then the checks, then the samples, the licence and the link. No headings about
where to paste it and no commentary about itself.


## 1.13.2 -- 19 September 2026

The announcements say what this actually is.

### All four programs built at 1.13.1

FruitBasketCs, FruitBasketMdiCs, FruitBasketMdiPy and FruitBasketPy each
produced their executable, and the kit audit found 0 problems.

### Announce.md, rewritten around the honest claim

The three posts now say the true thing rather than the impressive one: this is
about twenty years of learning consolidated into one place, with AI making the
consolidation practical, so that somebody else can start from foundations that
work rather than from a blank file.

Both halves of that are stated plainly. The knowledge is not new and the posts
do not pretend it is. The consolidation is what is new -- gathering decisions
scattered across a dozen programs, writing down why each is what it is, and
checking that they still hold is work that was always worth doing and never
quite got done -- and it is honest to say that AI is what made it affordable.

The posts also say that the kit covers both shapes these tools take: a graphical
window, or a command line with the same settings and the same log.

The file now opens with what the announcements deliberately avoid: no claim to be
first, no promise about what somebody will build, no number that cannot be
checked.

Lengths are measured rather than estimated: the short post is about 1,600
characters, the standard post about 2,500, and the email version longer because
email has no limit.


## 1.13.1 -- 19 September 2026

One command for the whole release.

### All four samples built at 1.13.0

`buildHomerDev` converted the documents, built FruitBasketCs, FruitBasketMdiCs,
FruitBasketMdiPy and FruitBasketPy, and found 0 problems.

### releaseHomerDev

    releaseHomerDev "What changed."

Four steps, stopping at the first failure: `installTools` puts the kit's current
tools on the PATH so an old `tagRelease` cannot refuse the release;
`checkHomerDev` records the environment, builds everything from clean, checks the
dependency rule and the tools on the PATH, and drives every program through its
keys with uiCheck; `gitPush` commits and pushes what the whitelist allows; and
`gitRelease` tags and publishes.

Nothing in it is a test somebody has to remember. What it cannot do is read the
third list of its own evidence report -- what remains uncertain -- and that is
the one thing to do before announcing.

`gitRelease` now prefers `checkHomerDev` when the folder has one, so releasing
the kit runs the kit's own check rather than the per-app one.


## 1.13.0 -- 19 September 2026

The keys are now pressed by a script.

### uiCheck

    uiCheck                    every uiTest.inix beside the script
    uiCheck --path C:\JobDo    an app's own tests

It starts a real program, sends keystrokes, and reads back the Windows UI
Automation tree -- the same interface a screen reader uses to find out what is
on the screen. A control with no accessible name is invisible to both, so a
check that finds nothing has found something real.

Tests live beside the program in `uiTest.inix`: `Run` names the program, then
each `[step]` has `Keys` to send, `Wants` for a string that must appear in the
tree, `Title` for a window that must exist, and `Escape` to close what the step
opened. pywinauto does the driving and installs itself on first run.

`Samples\uiTest.inix` drives all four samples, including every key an MDI app
gets free: Control+N for a second window, F4 for the window list, Alt+Shift+J
for the job list, Alt+Shift+C for the settings list, Alt+F1 for about.

This replaces the last instruction in this project that said "open it and press
the keys". A check a person has to remember is a check that stops happening in
the week it matters.

### checkHomerDev checks the machine too

Two additions, both from faults that actually happened:

- **The environment is recorded** -- which Python and which pandoc the run
  actually used -- so a report says what it was produced with.
- **Every tool on your PATH is compared with the kit's copy.** A release failed
  on a `tagRelease` from before source-only releases were supported, and nothing
  could see it, because the kit only inspected itself. When the check reports a
  stale tool, `Tools\installTools` fixes it.

`checkHomerDev` now runs uiCheck as its last step, so one command builds
everything from clean and then drives it.

### What is still not automated

Speech. UI Automation reports that a control exists and what it is called, not
what JAWS said. NVDA can log what it speaks at debug level, so a future check
could run a scripted session and read that log back. It is written down as the
next step rather than claimed as done, and every report says so.


## 1.12.1 -- 19 September 2026

Everything builds; the release itself needed one more script.

### All four samples built, and the kit audited clean

`buildHomerDev` converted the documents, built FruitBasketCs, FruitBasketMdiCs,
FruitBasketMdiPy and FruitBasketPy, and found 0 problems. That is the first run
where the whole kit -- three shapes, two languages, one command -- came through
in one pass.

### tagRelease failed, and it was not tagRelease

    Could not find HomerDev_setup.iss in C:\HomerDev

That is a `tagRelease` from before source-only releases were supported. The kit
has carried the fixed one since 1.1, in `Tools`, but the copy that runs is the
one on the PATH, and nothing had ever updated it.

`Tools\installTools.cmd` does that now. It copies checkHomerApp, gitPush,
gitRelease, homerTidy, sayTutorial and tagRelease to a folder on the PATH --
`C:\bin` unless another is named -- and says plainly if that folder is not on
the PATH. Run it after updating the kit.

The lesson generalizes: a tool that acts on the current directory is meant to
have one copy, and one copy means one copy that can go stale. `Developer.md` now
opens with the release sequence, `installTools` included.

### Smaller things

- The migration list covers the MDI sample's rename, so the old
  `FruitBasketMdi.exe` and its log go on the next build.
- The tutorial playlist no longer implies the two planned episodes are written.
  They are not.


## 1.12.0 -- 19 September 2026

The MDI shape in both languages, two lists that matter, and an FAQ.

### FruitBasketMdiCs and FruitBasketMdiPy

The MDI sample is now a pair, like the single-dialog one. `homer\mdi.py` is the
Python side of `Mdi.cs`: same command names, same keys, same title rule, same
menus. So the claim the kit makes -- one behaviour, either language -- now holds
for all three shapes rather than two.

One honest note, which is in the file as well: `lbc.Dialog` builds a dialog, and
a wx dialog cannot be an MDI child, so the band layout in `mdi.py` is written
again rather than reused. Everything that makes a control accessible IS reused.
Lifting lbc's building methods into a mixin that a dialog and a panel can share
is the next refactor, and it has not been done.

### One command builds everything

`buildHomerDev` now converts the documents, **builds all four samples**, and
audits the kit. Somebody who changes a shared class should not have to remember
four build scripts; a problem anywhere surfaces from the one thing they already
run. Each sample still writes its own log beside itself, and a failure is named
on screen with the log that holds the compiler output.

`checkHomerDev` is unchanged in purpose and now covers all four: it cleans
first, checks the module dependency rule, and writes the evidence report.

### Run a Job, and Change a Setting

Every MDI app now gets two more commands free:

    Alt+Shift+J    run a job: a list of the scripts in the jobs folder
    Alt+Shift+C    change a setting: a list of what this program lets you change

Both are lists, and `HomerDev.md` says at length why. Briefly: without sight, a
folder is a sequence to be heard and a typed path is a spelling test, while a
list is reached by one key and narrowed by first letter. The job list is read
fresh every time, so dropping a script into the folder makes it available with
nothing to register. The user's own jobs live in the per-user tree, where an
update cannot overwrite them, and appear above the shipped ones.

Settings are declared by the app with `addSetting`, changed through one field,
saved the moment they are answered, and handed back to the app through
`onSettingChanged` so they take effect at once. No file to edit by hand, no
twenty-control preferences dialog, no restart.

### FAQ.md

A new standard document, in `help` with the others. It answers the question that
comes first from outside the Windows world -- why not Mac -- plainly: this kit
is built on decades of Windows screen reader experience and exists to make that
experience as good as it can be; that depth is missing for other platforms, and
writing conventions I had not lived with would produce confident guidance that
turned out to be wrong. The code is MIT licensed and developers on those
platforms are welcome to it.

The full document set is now `ReadMe.md` and `License.md` at the top, and in
`help`: `<App>.md`, `Announce.md`, `Developer.md`, `FAQ.md`, `History.md`,
`Hotkeys.md` and `Tutorials.md`.


## 1.11.0 -- 19 September 2026

Ready for a first public release.

### The documents now say what the kit does

A full pass over every document against the actual contents of the folder. What
had drifted:

- The kit has **twelve** C# modules, not nine. Inix, KeyMap, KeyName, Lbc, Log,
  Mdi, Paths, PdfRead, Say, Util, Web and inixVert.
- The Python side has **seven** modules -- inix, lbc, log, paths, say, util and
  web -- plus the package file and the version file the build writes.
- There are **three** samples, not two.
- `Style\` no longer exists; its files are in `help`. Three documents still
  pointed at the old path.
- `Developer.md` carried the folder tree from three layouts ago.
- `Hotkeys.md` had no section for the MDI frame's keys, which every
  multiple-document app gets for free.

### Announce.md is now three announcements, each already the right length

The Word document made from `Announce.md` was always far too long to paste into
a post, which is the wrong way round: the document should hold posts that are
ready to use.

It now holds three, with their character counts measured rather than estimated:

- **the short post, about 1,700 characters** -- fits anywhere, including a
  mailing list digest or a forum with a tight limit
- **the standard post, about 2,200 characters** -- for LinkedIn and Facebook
- **the email version** -- longer, plain text, with a subject line

LinkedIn caps a post at 3,000 characters including spaces, which its own help
page states, and that is the only limit that rejects a post outright. Facebook's
is far larger. The limit that decides whether anybody reads it is smaller than
either: roughly the first 140 to 210 characters are shown before a "see more"
link, so both posts are written to carry their point in the first two sentences.

The file also says what the announcements deliberately avoid: no claim to be the
first anything, no promise about what somebody will be able to build, and no
number that cannot be checked.


## 1.10.1 -- 19 September 2026

The build now clears up after a move.

### All three samples built at 1.10.0

FruitBasketCs, FruitBasketMdi and FruitBasketPy each produced their program
again, so moving the documents disturbed nothing that compiles.

### Twenty documents, when there are twelve

The 1.10.0 run converted 20 documents instead of 12. Unarchiving over an
existing folder adds and replaces; it never deletes. So every document that
moved into `help` was still sitting at the old path as well, and `Style` was
still there beside it. Two files with the same name and different contents is
worse than either alone.

The previous release answered that with a sentence telling the user to delete
the old copies. That was the wrong kind of answer, and it broke a standing rule
of this kit: ship a script that makes the change, not a step for somebody to
carry out.

`buildHomerDev` now does it. It carries a list of pairs -- where a file used to
be, and where it is now -- and removes the old copy when, and only when, the new
one is already in place. The same list clears the folders an earlier layout
left empty: `Style`, `Python\homer`, and the three per-sample folders from
before the samples were flattened. It is logged file by file and summarized in
one line on screen.

Every move the kit has made is in that list, back to `Keys.cs` becoming
`KeyName.cs`, so a machine carrying any earlier version tidies itself on the
next build.


## 1.10.0 -- 19 September 2026

A place for the documents, and two scripts for releasing.

### help, the tenth folder

`help` joins the layout, at the same level as configs, data, exec, jobs, logs,
results, samples, temp and templates. Its letter, h, was free, and it holds every
document -- the guide, `Tutorials.md`, `History.md`, `Hotkeys.md`, `Announce.md`,
`Developer.md`, the style guides and the tutorial scripts -- in both `.md` and
`.htm`.

`ReadMe` and `License` stay at the top of the project. That is not sentiment: it
is what GitHub recognizes, and it is where a person opening the folder for the
first time looks.

**Why not `docs`, which is the GitHub convention?** Because `d` is `data` here,
and the letters are the point of the layout. What that costs is one feature:
GitHub Pages published from a `/docs` folder. Homer apps are listed from the
separate HomerTools site instead, so nothing is actually given up. README
recognition is unaffected, since the ReadMe stays at the root. Community health
files, if a project ever wants them, go in `.github`, which GitHub also
recognizes and which leaves the letters alone.

### Tutorials.md and Announce.md join the standard set

The full documentation set is now: `ReadMe.md` and `License.md` at the top, and
in `help`: `<App>.md`, `Announce.md`, `Developer.md`, `History.md`,
`Hotkeys.md` and `Tutorials.md`. Every one has a matching `.htm`, and
`checkHomerApp` checks for all of them in their right place.

`Tutorials.md` holds nine worked scenarios -- starting an app, adding a field,
finding out what a key does, turning one window into many, reading a log,
writing acceptance criteria, changing a shared class, releasing, and asking an
AI for a Homer app -- plus the audio tutorial playlist and how to record more.

### gitPush and gitRelease

Both from the versions in daily use, with three changes. `gitPush` takes the
commit message as an argument instead of always saying "Fix.", refuses to run
outside a git repository rather than creating one by accident, and writes a log.
`gitRelease` runs `checkHomerApp --build` first and stops if anything failed,
because a release is the one moment where a fault costs somebody else time
rather than you. `--skip-check` is there for when you already know.

Both stage only what the whitelist allows, so `git add -A` means "everything the
project has named" rather than "everything in the folder".

### Every file, listed

`HomerDev.md` gained a manifest: every file in the kit with one line saying why
it is there, grouped by folder. A file you have not seen before can now be
looked up rather than guessed at.


## 1.9.0 -- 19 September 2026

The kit can now check itself with a compiler.

### All three samples built at 1.8.1

FruitBasketCs, FruitBasketMdi and FruitBasketPy each produced their program.
The MDI one is the news: it is the first real exercise of the adopting
constructor added to `LbcDialog`, so an MDI child laid out by the same builder
as a dialog now has a compiler's word for it.

### checkHomerDev

    checkHomerDev
    checkHomerDev --deep
    checkHomerDev --no-clean

It runs the kit audit, checks the module dependency rule, deletes what previous
builds wrote, builds all three samples with their own scripts, and writes
`evidence-kit-<yyyymmdd-hhmmss>.md` beside itself. Exit code 1 when anything
failed, so a release script can act on it.

The cleaning is the part that makes the answer mean something. A build that is
not run still leaves yesterday's executable in the folder, and an existence
check would call that a pass.

**The dependency check is new and general.** Every module may declare what it
needs in a `// REQUIRES:` line, and the check reads every build script -- the
samples' and the templates' -- for a script that includes a module without one
of its requirements, ignoring commented lines, since a commented module is one
deliberately left out. Today `Mdi.cs` is the only module with a REQUIRES line.
The check exists because that was not true a release ago.

**Why it exists, in three failures.** 1.5.0 shipped a class-name collision that
stopped `Lbc.cs` compiling. 1.6.0 shipped a build script that treated a missing
`version.txt` as fatal after the samples' were removed. 1.8.0 shipped `Mdi.cs`
without `KeyMap.cs` beside it. Every check in the kit read files; none compiled
anything; a user found all three. A compiler is the only instrument that answers
"does this still work."

**What it does not do**, and says so in every report: it does not run the
programs. All three samples are windowed, and a check that needs a person to
close a window is not a check. What a screen reader says is still for a person
to hear, and the report's uncertain list names that first.


## 1.8.1 -- 19 September 2026

Three faults from the first run of 1.8.0, and one of them is a new kind.

### The MDI sample would not compile

    Mdi.cs(137,13): error CS0103: The name 'KeyMap' does not exist in the current context

Nine times over. `Mdi.cs` registers every command with `KeyMap` as it is added,
and `KeyMap.cs` was commented out in the build script, as it has been in every
Homer build script since the switches were written.

This is a kind of fault the kit had not had before: **a shared module that needs
another shared module**. The module list was written as though every file were
independent, and until MDI arrived every file was. Three changes:

- `Mdi.cs` now states what it requires at the top, where a reader looks.
- The build template pairs KeyMap and Mdi under one comment, since turning on one
  without the other cannot work.
- The MDI sample's build script switches both on.

`Mdi.cs` and `KeyMap.cs` are the only pair in the kit. Everything else is
independent, and the comment in the template says so, so nobody hunts for
dependencies that are not there.

### The C# and Python samples both built and ran

FruitBasketCs and FruitBasketPy each produced their program on the first try at
1.8.0, which means the adopting-constructor change to `LbcDialog` did not disturb
ordinary dialogs. The MDI sample is still the real test of that seam.

### The kit check audited files the build had written

`Version.cs` and `version.py` are generated on every build and are already in the
never-pushed list, so their encoding says nothing about the kit. Both the kit
check and `checkHomerApp` now skip them.


## 1.8.0 -- 19 September 2026

MDI, and the three shapes named.

### Mdi.cs

`MdiFrame` and `MdiChild` carry the frame of a multiple-document app, so
EdSharp, FileDir and DbDo can share one implementation instead of three that
drift. Free with the frame: the window picker on F4, the spoken window list on
Shift+F4, next and previous, close and close-others, the alternate menu on
Alt+F10, the key describer on Control+F1, about on Alt+F1 and the guide on F1.
Commands are named sentences rather than control ids, registered with KeyMap as
they are added, so the menu, the alternate menu, the key describer and the
hotkey document cannot disagree.

The design is the Homer.NET MDI fruit basket of 2010 -- LbcMdiApp, LbcMdiFrame,
LbcMdiChild, a menu declared by name and key, focus tips, a window picker, an
alternate menu, a key describer. That program was right about the shape; this is
the same shape with today's classes under it.

The title rule is enforced rather than documented: the frame carries the app
name, a child carries its subject, and `setTitle` is the only way to set one.

### LbcDialog can adopt a form

A dialog and an MDI child differ in how they are shown, not in how they are laid
out. `LbcDialog` now takes an optional existing form and builds into it, so a
child gets add-order focus, the status line, the list search, the line chords
and the access keys from the same code a dialog uses. An adopted form is
finished with `layoutIntoForm`, which sizes it and sets the opening focus
without showing anything, because the frame shows the child.

### FruitBasketMdi.cs

The third sample. It does not repeat the nine decisions -- FruitBasketCs still
carries those -- and marks only what changes when a program holds several things
at once: the title rule, commands as sentences, what the frame gives free, state
per window, and closing the last window closing the program.

### The guide names the three shapes

A single tool with a command line and a dialog; a desktop-only program whose
dependencies decided that; and a multiple-document program. The consistent flags
for the first are written down -- `--help`, `--gui`, `--version`, `--log`, and an
unknown switch refused rather than ignored -- and so is the list of everything
all three share, which is nearly all of it.


## 1.7.0 -- 19 September 2026

The kit learnt to produce evidence.

### checkHomerApp

    checkHomerApp
    checkHomerApp --build
    checkHomerApp --path C:\JobDo

Eleven checks, each recorded with the command that ran it and the exit code it
returned: the document set and its HTML, encodings, zero-byte files, the
version's single source of truth, the publishing whitelist, whether the program
opens a log, accessible names that repeat a caption, reserved key combinations
and access keys claimed twice, the build, a smoke run of `--help`, and the app's
own acceptance criteria. It writes `evidence-<yyyymmdd-hhmmss>.md` and exits 1
when something failed, so a script can act on it.

The report says three things, and the third is the point: what was verified,
what was not checked, and what remains uncertain. A skip is never counted as a
pass. The uncertain list is printed every time, because a report claiming
everything is fine is worth nothing.

Two rules are built in, both learned on its first run. It ignores the kit's own
modules, since a shared class sets accessible names and names key combinations
on purpose, and it ignores comment lines, since a comment explaining that
Alt+Control is reserved is the rule rather than a breach of it. A checker that
cries wolf teaches people to ignore it.

On that first run it found a real fault: both fruit basket samples had given the
access key S to two controls at once. Fixed -- the speaking check is now
"Spea&k each change".

### accept.inix

What "done" means, written before the code is:

    [check]
    Name   = the help text names every switch
    Run    = JobDo.exe --help
    Expect = 0
    Wants  = --source

Four fields and no more, because the point is that criteria get written.
`Templates\accept.inix` starts a new app off; `Samples\accept.inix` checks that
both fruit baskets build and produce their programs.

### The guide gained two parts

"Evidence, and checking without sight" explains the instrument and the three
lists. The AI-assisted coding part gained "the method, in four moves" --
specify, build in small recoverable steps, verify, package and defend -- with
what in the kit carries each.


## 1.6.1 -- 19 September 2026

Two faults from the first run of 1.6.0, both mine.

### A missing version.txt stopped the build

Flattening the samples in 1.5.0 removed their `version.txt` files, on the
grounds that a sample is never released and so has no number to step. The build
script still treated a missing one as fatal, and both samples failed at the
first line that mattered:

    ERROR: version.txt not found.

A build needs a number whatever else is true -- the program reports it, the
installer carries it, the release tag is it. So a missing `version.txt` is now
created holding 1.0.0 and the build carries on, in both templates and both
samples. Stopping there left a manual step, which no Homer build does.

### The kit check walked into a virtual environment

`buildHomerDev` audits every text file in the kit. The Python sample's build had
left a `.venv` beside it holding the whole of PyInstaller, so the check dutifully
audited several thousand files that belong to somebody else and wrote 611 KB of
complaints about their line endings.

Two changes. The check and `homerTidy` now skip the folders a build makes --
`.git`, `.venv`, `__pycache__`, `build`, `dist`, `notes`, `venv` -- and those
folders join the never-pushed list. And the console now shows the first twenty
problems and says how many more there are, with every one of them in the log. A
console that scrolls for a minute tells a screen reader user nothing at all.

### Also

The Homer module list in the C# build template is now in lowercase alphabetical
order, which it had drifted out of when KeyName was renamed.


## 1.6.0 -- 19 September 2026

A folder layout whose initials are all different.

### The nine folders

`configs`, `data`, `exec`, `jobs`, `logs`, `results`, `samples`, `temp`,
`templates`. Nine folders, nine different first letters, because a screen reader
user reaches a folder by typing its initial and duplicated initials turn one
keystroke into several.

`temp` and `templates` both begin with t and never appear together: `temp`
exists only in the per-user tree, `templates` only in the installed tree. That
is where each belongs anyway -- a temp folder under Program Files cannot be
written to, and templates are shipped and read-only -- so no folder needed an
unobvious name, and the rule that makes it hold is simply that temp always lives
in the per-user tree, portable copies included.

### Paths.cs and homer/paths.py

New, and parallel: the two trees, the nine folders, and three things every app
was writing for itself.

- `configFile` hands back the user's copy of a settings file, making it from the
  shipped one the first time it is asked, so an update never overwrites a
  change somebody made.
- `clearTemp` empties the temp folder at startup. Whatever it finds is what a
  previous run could not clean up after itself.
- `tempFile` names a scratch file nothing else is using.

`Log` now asks `Paths` for its folder, so one class decides the layout.

### The installer lays the tree down

`[Dirs]` creates the six shipped folders, and the files go where they belong:
the executable and the DLLs in `exec`, the shipped `.inix` in `configs`, seed
data in `data`, scripts and the screen reader packages in `jobs`, and `samples`
and `templates` as shipped. The documents stay at the root of the installed
tree, where somebody looking for the ReadMe expects them.

One consequence to plan for: `{app}\<App>.exe` became `{app}\exec\<App>.exe`.
Shortcuts, the uninstall icon and the finish helper were all updated, but an app
adopting this layout should be reinstalled rather than updated in place the
first time.


## 1.5.0 -- 18 September 2026

A failed build, a flatter tree, and a tutorial.

### The C# build failed, and the cause was a name

The first real build of FruitBasketCs against the kit stopped with

    Lbc.cs(368,60): error CS0721: 'Keys': static types cannot be used as parameters
    Lbc.cs(368,29): error CS0115: 'LbcForm.ProcessCmdKey(ref Message, Keys)':
                    no suitable method found to override

Homer's key-name class was called `Keys`, and so is the WinForms enum that
`ProcessCmdKey` takes. In one namespace the static class wins the lookup, the
override no longer matches, and an app writing `Keys.Delete` gets an ambiguity
error as well. The class is now **KeyName**, in `CSharp\KeyName.cs`, and the
file says at the top what the old name cost. Nothing else calls it yet, so
nothing else breaks.

The Python build succeeded on the first try and produced FruitBasketPy.exe.

### A flatter tree

Two folder levels went, because navigating them by screen reader is slower than
reading a longer list:

- `Python\homer\` became `homer\`. A Python app now puts the kit itself on the
  path rather than a subfolder of it.
- `Samples\FruitBasketCs\` and `Samples\FruitBasketPy\` became a flat
  `Samples\` holding four files. The samples' `version.txt` files went with
  them: a sample is never released, so it never had a version to step.

Nothing is deeper than two levels now. Every build script, document and check
was repointed.

### The tutorial

`Tutorial_HomerDev.inix` is a spoken walkthrough in the step format the existing
makeTutorial.py already reads: `Say` for the narration, `Key` for the keystroke,
`Hear` for what the screen reader answers, `Note` for the written version. It
covers what the kit is, unarchiving it into `C:\HomerDev`, running
`buildHomerDev`, building and running both fruit baskets, and the point the
whole thing exists to make -- that the two behave the same because the behaviour
lives in the components rather than in either program.

`Tools\sayTutorial.cmd` and `.py` render it to audio in **two voices**: the
narration in one, the screen reader's answers in another, because a listener who
cannot see the screen has no other way to tell the teacher from the machine.
Windows' own voices do the speaking through System.Speech, so nothing is
installed and nothing is uploaded. One .wav per line, kept, and one .mp3 when
ffmpeg is present.


## 1.4.0 -- 18 September 2026

Logging, publishing, and a notebook.

### Every program and every installer keeps a log

`CSharp\Log.cs` and `homer\log.py` are the same class in two languages:
same file name, same folder, same header block, same method names -- start,
close, line, info, warn, error, section, keyValue, command, exception, prune,
show. Both were taken from the two implementations that already worked and had
converged separately, HomerScribe's C# session log and HomerView's Python
logger.

    %LOCALAPPDATA%\<App>\logs\<App>-<yyyymmdd-hhmmss>.log        one per run
    %LOCALAPPDATA%\<App>\logs\<App>-setup-<yyyymmdd-hhmmss>.log  one per install

One file per session, named for when the session began, with the most recent
thirty kept. The header block records the version, the program, the working
directory, the command line, the Windows build, the user, the machine and, in
C#, which screen reader Say can reach.

The installer template now sets `SetupLogging=yes` and copies Inno's own log
into the same folder at ssDone, after the final-page checkboxes have run. The
one caveat -- an elevated installer writes to the elevating account's profile --
is documented where it happens rather than left to be discovered.

Logging is deliberately not optional. When it becomes so, the switch goes inside
the class rather than into every caller.

### .gitignore became a whitelist

`RepoFiles.txt` names what the repository carries, and `homerTidy --gitignore`
turns it into a `.gitignore` that ignores everything and puts back exactly what
was named. A file dropped into the folder is invisible to git until somebody
names it.

This replaces a habit rather than codifying one, so it is worth saying why: a
list of exclusions is only ever as complete as the last time somebody remembered
to add a line, and the tidy scripts existed because things got pushed that should
not have. A blacklist cannot fix that class of problem.

A never-pushed list overrides the whitelist for private and generated files:
self.md, self.htm, tagRelease, create<App>Repo, every .log, notes\, Version.cs,
version.py, __pycache__\ and the build products.

### self.md

A new Homer convention: a dated, headed notebook in every project, never
published. It holds decisions with their rejected alternatives, findings, and
honest open items -- the things History.md cannot hold because History.md is
public and is about releases.

The kit's own `self.md` opens with a report on what a full reading of DbDo,
EdSharp, FileDir, HomerScribe, HomerView, 2htm, extCheck and urlCheck found:
what the apps had already converged on, what they disagreed about, what they got
wrong, and a review of every one of the kit's inclusion decisions against that
evidence. `newHomerApp` writes a starter into each new app.

### Smaller things

- Both samples now open a log first and record what they do, and their headers
  list the keys that arrive free with an Lbc text box and list box: Control+C
  with nothing selected, Control+J to search a list, F3 to repeat, Alt+F8 to
  read all, F8 and Shift+F8 to mark, Control+Enter to accept from anywhere.
- Hotkeys.md gained a list box section; the list-search keys had been missing.
- ReadMe.md's quick start now walks the whole path: install the kit, build and
  run both fruit baskets, try the free keys, read the two side by side, look at
  the log, start an app, publish it.


## 1.3.0 -- 18 September 2026

The two samples were rewritten to be read side by side.

### Twelve blocks, the same in both

Each sample now carries twelve markers of the form `---- BLOCK n: <title> ----`,
with the same numbers and the same titles in each file, and the same function
names throughout: addFruit, basketState, handleButton, saveBasket, settingsPath,
showReport, showState, sortBasket. Somebody with both files open can move
between them by block rather than by searching.

They deliberately do not track line for line. C# needs a class where Python
needs none, and pretending otherwise would teach padding rather than design. The
rule kept instead: nothing appears in one file without a counterpart in the
other, and the counterpart carries the same name.

Three places where the two genuinely differ are commented where they happen: how
each library keeps a dialog open while a button does work, the different shapes
of stringPlural, and the status line that C# has and wx does not.

### More of Lbc, on purpose

The samples now use a combo pick box for the sort order, a check box to turn the
speaking off, a read-only report window, a status line in C# and the window
title in Python, tips on every control, and the list search and line-editing
chords that come free with a list box and a field. More than a fruit basket
needs, which is the point of a sample; the guide now says so plainly, so nobody
reads the sample as a minimum.

### A wart found by making them parallel

`Util.stringPlural` in C# returns the count and the noun together, "3 fruits";
`util.stringPlural` in Python returns only the noun, "fruits". Two functions,
one name, two shapes. Neither was changed here, because the Python one has
callers in HomerView, but both samples now say so where they use it, and the
Python one should take the C# shape the next time that add-on is touched.


## 1.2.0 -- 18 September 2026

The kit became a teaching kit.

### The fruit basket came back

`Samples\FruitBasketCs.cs` and `Samples\FruitBasketPy.py` hold the same program twice:
once on the C# classes, once on the Python package, with `buildFruitBasketCs.cmd`
and `buildFruitBasketPy.cmd` producing `FruitBasketCs.exe` and
`FruitBasketPy.exe`. The Python one is a single file with Python and every
dependency inside it, built with PyInstaller in a virtual environment beside the
script, so it installs on the same terms as a C# program.

The specification is the one from 2005, and the legacy collection of thirty-six
implementations is what it comes from. That collection answered "what does this
language look like". These two answer "what does a program look like when it is
built out of components that already know the conventions", which is the
question a builder working with an AI actually has.

Nine numbered comments in each sample mark the nine decisions a working program
has to get right and an AI will not make unless it is asked: which library, add
order as focus order, bands, access keys, what the screen reader already says,
where the focus goes, counts that match their nouns, saving as the answer is
given, and the escape hatch. The two files number them identically so they can
be read side by side.

### AI-assisted coding, written down

A new part of HomerDev.md explains why the kit prefers that name to vibe coding,
gives the three sentences that carry most of the kit into an AI session, and
sets out a five-step teaching sequence around the samples: ask for the program
cold, read the sample, ask again with the conventions, read the other language,
then change one thing and watch which decisions it touches.

### The build scripts look in three places

Both build templates now find the kit in this order, first hit wins: the
`HomerDev` environment variable, then `C:\HomerDev`, then the current directory.
The third is what lets a sample, a demonstration, or a machine with no kit
installed still build, by carrying its own copy of the folder.

### The templates became opinionated

Every component any Homer app has ever needed is now listed in both build
templates as a switch. The ones used by more than one app are switched on --
configuration file, documentation through pandoc, icon, installer, manifest,
NuGet fetching, screen reader scripts, version stepping -- because that is the
evidence the next app will want them too. The ones used by a single app are
commented out with the app named, so turning one on is one character: exiftool,
ffmpeg, Markdig, NPOI, PdfPig, SQLite, Tesseract, Ude and Whisper on the C# side;
beautifulsoup4, pillow, playwright, pythonnet and requests on the Python side.

A single `:getNuGet` subroutine now does every package fetch, so Markdig, NPOI,
PdfPig, SQLite and Ude are one line each rather than five variations on the same
PowerShell.

### Smaller things

- `newHomerApp <App> --python` writes a Python app: the Python build script in
  place of the C# one, with the rest of the set unchanged.
- Alphabetical order is now a stated convention for every list in Homer code and
  documentation, unless another order is clearly more logical. The module lists,
  the component switches and the option catalogues in this release all follow it.


## 1.1.0 -- 18 September 2026

Everything in this release came from running 1.0.0 for a day and from the logs
of apps the kit had not yet been tried on.

### tagRelease could not release a source-only project

The log said it plainly: "Could not find HomerDev_setup.iss in C:\HomerDev".
The kit ships source and has no installer, and the script treated a missing
setup script as a fatal error rather than as an answer. It now recognizes two
kinds of project. One with an installer is released exactly as before, from the
version stamped into <App>_setup.exe with that installer attached. One without
is released from version.txt, with no asset and no URL check. Nothing on the
installer path changed, so EdSharp, FileDir, DbDo, HomerView and HomerScribe
behave as they always have.

Two smaller changes came with it. A -Path argument aims the script at a repo
without a cd first, and the header now says outright that the script acts on the
current directory, so one copy at C:\bin serves everything. The edition line in
the banner names the kit, so a log says which copy ran.

The version of tagRelease that the kit shipped in 1.0.0 was the older copy from
the EdSharp folder. The base is now the newer one, the copy actually in daily
use.

### cleanDir and tidyRepo became homerTidy

They asked the same question -- does this file belong to the project? -- of two
places, the folder and the repository, which meant two surveys, two plans, and
two chances to disagree. homerTidy asks it once and fixes both in one pass:
empty files deleted, duplicates and unnamed files moved into notes\ under
subfolders named for what they are, tracked files that do not belong untracked
and added to .gitignore under a dated comment, and anything large in the history
reported with the command that would remove it. History is never rewritten
automatically.

What belongs is still decided by the project's own <App>_setup.iss and
RepoFiles.txt, so the script needs no editing. homerPolicy.py is gone: it is
inside homerTidy now.

### The installer template learnt what is already installed

The [Code] section reads the version of any previous install from the app's own
uninstall key. The welcome page says "Install", "Update from X to Y" or
"Reinstall" accordingly, and each component checkbox is now a pair of [Run]
lines gated by a Check: function, so the wording matches the situation instead
of always saying "Install".

Three conventions were settled at the same time:

- A checkbox that installs SCREEN READER scripts or add-ons is CHECKED by
  default. A blind user installing a Homer tool wants them, and a cleared box
  they have to notice is the friction the whole suite exists to remove.
- The last two checkboxes are always documentation, unchecked, then launch,
  checked.
- The launch does not start the program. It runs homerFinish.cmd, which reads
  the setup log, shows one Results box describing what this install actually
  did, and starts the program only once that box is dismissed. Being last, it
  runs after every other checkbox, so the box can report all of them.

installScreenReaderSupport.cmd is new and generic: it unpacks <App>_JAWS.zip
into every JAWS settings folder it finds and hands <App>.nvda-addon to NVDA,
skipping without complaint whichever is absent.

### Smaller things

- version.txt is written without a byte order mark. A batch file's "set /p" and
  Inno's FileRead both take a mark as part of the number, which would have made
  every version wrong by one invisible character.
- The kit carries its own RepoFiles.txt, so homerTidy can tidy the kit.
- homerTidy leaves a project's own script logs where the scripts that write them
  expect to find them, rather than filing them into notes\logs.


## 1.0.0 -- 18 September 2026

First release. The kit was assembled by comparing every duplicated shared file
across DbDo, EdSharp, FileDir, HomerScribe and HomerView, and taking the better
version of each. What that comparison found is recorded here, because the
differences explain why the kit exists.

### Which version won, and why

- **Say.cs** -- byte for byte identical in DbDo, EdSharp and HomerScribe once
  line endings are normalized. The CRLF copy was taken.
- **Web.cs** -- identical in all four apps that carry it. The CRLF copy was
  taken.
- **Inix.cs** -- three generations were in circulation. DbDo and HomerScribe
  carried the original 29 KB codec. EdSharp carried the version that added
  `InixTable`, the converter between .inix, .csv, .tsv, Markdown and .xlsx.
  HomerView carried that plus `InixCodec.readValue`, the single-setting reader
  whose absence had every caller reading the whole file and walking the
  sections itself. HomerView's is a strict superset and was taken, which also
  means DbDo and HomerScribe had been two generations behind.
- **Lbc.cs** -- neither of the two newest copies was a superset of the other, so
  they were merged. EdSharp's is the base: it holds `LbcBandLayout`,
  `LbcBandDialog` and `LbcInixForm`, better access-key handling in the button
  row, the rule that Enter presses the button meaning accept wherever it sits,
  and `sortedIgnoringCase`. HomerScribe's contributed the horizontal band API --
  `addBand`, `endBand`, `bandTarget` and `addButton` -- with all thirteen `add`
  methods rerouted through `bandTarget()` and `addSeparator` closing an open
  band. Without that merge, HomerScribe would not compile against the kit and
  EdSharp would lose its form work.
- **KeyMap.cs, Keys.cs, Util.cs, inixVert.cs, PdfRead.cs** -- one copy each, no
  contest. Keys.cs came from HomerView, the rest from EdSharp and HomerScribe.
- **The Python homer package** -- only HomerView carries it, and it was already
  written to know nothing about HomerView.
- **tagRelease, cleanDir, tidyRepo, homerPolicy** -- these four say in their own
  headers that they are app-independent, and they are: tagRelease takes the app
  name from the directory, and cleanDir and tidyRepo decide what belongs by
  reading the project's own `<App>_setup.iss` and `RepoFiles.txt`. tidyRepo
  still named one app in five strings, and those were replaced with a name taken
  from the folder.
- **The install scripts for Pandoc, the GitHub CLI, Python, Node and Ollama** --
  these read as generic but each writes to its own app's folder and its own
  app's log, so they are not portable files. The pattern is documented in
  HomerDev.md instead, and the kit ships fresh generic `installOllama.cmd` and
  `installModels.cmd` for the local AI case.
- **The build script and the installer script** -- HomerScribe's are the newest
  and most refined of each, and became the templates.

### One behavior deliberately changed in the merge

HomerScribe's Lbc selects the text of the field that opens with the focus, and
extends that to the first focusable control rather than only an explicitly set
one. That was taken, with one change: a **multi-line** box now gets the caret at
position 0 instead of a full selection, because its value is a document rather
than a field and the Homer rule is that the caret opens on the first line. This
is the only place in the kit where the merged file is not simply the union of
what already existed.

### What is new rather than merged

- `buildHomerDev.cmd` and `.py` -- convert the documents and audit the kit:
  components present, encodings right, templates still holding their
  placeholder, no empty files.
- `newHomerApp.cmd` and `.py` -- write a new app folder from the templates.
- `Templates\_APP_.cs` -- a working launchpad app with the standard controls,
  the two message boxes, the matching command line, and settings saved as they
  are answered.
- `Templates\installOllama.cmd` and `installModels.cmd` -- local AI as an
  installer checkbox, now that more than one Homer app uses a model.
- The documentation set.
