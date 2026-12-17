#!/usr/bin/env python3
"""build.py -- the build step for the Homer Development Kit.

The kit has no executable of its own, so "building" it means two things:

  1. Convert every .md in the kit to a matching .htm with pandoc, because a
     Homer project ships both forms of every document. When pandoc is missing,
     this script fetches it with winget and tries again.
  2. Check the kit over: every component present, every text file in the Homer
     encoding, every template still carrying its _APP_ token, and no zero-byte
     file anywhere. Anything wrong is reported plainly and fails the build.

Usage (through build.cmd, which is how it is meant to be run):

    build                      convert the documents and check the kit
    build check                check only, convert nothing

A detailed log is written to logs\\HomerDev-build-yyyyMMdd-HHmmss.log,
one file per run, so the log of a run that went wrong is never overwritten
by the run that followed it.
"""

import datetime
import fnmatch
import glob
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
import traceback

lsExpected = [
    "exec/CSharp/Elevate.cs", "exec/CSharp/Inix.cs", "exec/CSharp/KeyName.cs", "exec/CSharp/KeyMap.cs", "exec/CSharp/Lbc.cs",
    "exec/CSharp/Log.cs", "exec/CSharp/Mdi.cs", "exec/CSharp/Media.cs", "exec/CSharp/MediaPlayer.cs", "exec/CSharp/Mpv.cs", "exec/CSharp/Paths.cs",
    "exec/CSharp/Say.cs", "exec/CSharp/Util.cs", "exec/CSharp/Web.cs",
    "exec/CSharp/ConversionPdf.cs", "exec/CSharp/PdfReader.cs",
    "exec/CSharp/inixVert.cs", "exec/CSharp/Macro.cs", "exec/CSharp/DataReport.cs", "scripts/installDataTools.cmd", "scripts/testChart.cmd", "scripts/testChart.py", "scripts/testMacro.cmd", "scripts/testMacro.cs", "scripts/testMacro.py", "exec/CSharp/Library.cs", "scripts/testLibrary.cmd", "scripts/testLibrary.cs", "scripts/testLibrary.py", "exec/CSharp/ReportTemplate.cs", "scripts/getNuGet.cmd", "scripts/getNuGet.ps1", "scripts/testReportTemplate.cmd", "scripts/testReportTemplate.cs", "scripts/testReportTemplate.py", "exec/CSharp/MarkdownEdit.cs", "scripts/testMarkdownEdit.cmd", "scripts/testMarkdownEdit.cs", "scripts/testMarkdownEdit.py", "exec/CSharp/StructuredData.cs", "scripts/testStructuredData.cmd", "scripts/testStructuredData.cs", "scripts/testStructuredData.py", "scripts/homerWiki.py", "scripts/testWiki.py", "scripts/testBestMarkdown.py", "help/Checklists.md", "scripts/runMacro.cmd", "scripts/runMacro.py", "scripts/testRunMacro.py", "scripts/testSay.cmd", "scripts/testSay.py", "scripts/auditInstallers.cmd", "scripts/auditInstallers.py", "scripts/suiteCatalog.py", "scripts/testSuiteGate.py",
    "exec/Python/inix.py", "exec/Python/kdpEpub.py", "scripts/buildBooks.cmd", "scripts/buildBooks.py", "scripts/kdpBooks.cmd", "scripts/kdpBooks.py", "scripts/kdpSubmit.cmd", "scripts/kdpSubmit.py", "templates/books/Book_KDP.inix", "templates/books/books.inix", "templates/books/buildBooks.inix", "templates/books/epub.css", "templates/books/tocEpub.lua", ".claude/skills/homer-books/SKILL.md", "exec/Python/lbc.py", "exec/Python/lbcnet.py", "exec/Python/log.py", "exec/Python/media.py",
    "exec/Python/mdi.py", "exec/Python/elevate.py", "exec/Python/paths.py", "exec/Python/say.py", "exec/Python/util.py", "exec/Python/web.py",
    "templates/build_APP_.cmd", "templates/build_APP_Py.cmd",
    "templates/_APP__setup.iss", "templates/_APP_.cs",
    "templates/installModels.cmd",
    "scripts/installOllama.cmd", "scripts/installScreenReaderSupport.cmd", "scripts/finish.cmd",
    "scripts/checkSkills.cmd", "scripts/checkSkills.py", "scripts/newest.cmd", "scripts/newest.ps1",
    "templates/HomerComponents.iss", "scripts/installCommon.cmd",
    "templates/accept.inix", "templates/gitignore.txt", "templates/version.txt",
    "RepoFiles.txt", "LocalFiles.txt",
    "templates/samples/FruitBasketCs.cs", "templates/samples/FruitBasketMdiCs.cs",
    "templates/samples/FruitBasketMdiPy.py", "templates/samples/FruitBasketPy.py",
    "templates/samples/accept.inix", "templates/samples/uiTest.inix",
    "templates/samples/buildFruitBasketCs.cmd", "templates/samples/buildFruitBasketMdiCs.cmd",
    "templates/samples/buildFruitBasketMdiPy.cmd", "templates/samples/buildFruitBasketPy.cmd", "templates/samples/version.txt",
    "checkHomerDev.cmd", "checkHomerDev.py", "releaseHomerDev.cmd",
    "scripts/evalSkills.cmd", "scripts/evalSkills.py", "scripts/kind.cmd", "scripts/kind.py", "scripts/post.cmd", "scripts/post.ps1", "scripts/push.cmd", "scripts/unpushed.cmd", "scripts/unpushed.py",
    "scripts/check.cmd", "scripts/check.py", "scripts/uiCheck.cmd", "scripts/uiCheck.py",
    "scripts/tidy.cmd", "scripts/tidy.py",
    "scripts/buildTutorials.cmd", "scripts/buildTutorials.ps1", "scripts/checkTutorial.cmd", "scripts/checkTutorial.py",
    "scripts/fixEncoding.cmd", "scripts/fixEncoding.py",
    "scripts/makeTutorials.cmd", "scripts/makeTutorials.py",
    "help/Tutorial_0_Overview.inix", "help/Tutorial_1_User_Interface.inix", "help/Tutorial_2_Install_and_Launch.inix", "help/Tutorial_3_Start_an_App_from_the_Kit.inix", "help/Tutorial_4_Build_Check_and_Release.inix", "help/Tutorial_5_The_Installer_and_Its_Finish_Page.inix", "help/Tutorial_6_Spoken_Tutorials.inix", "help/Tutorial_7_Shared_Code_and_the_Homer_Player.inix", "help/Tutorial_8_Build_with_an_AI_Assistant.inix", "help/Tutorial_9_Conclusion.inix", "templates/Tutorial_0_Overview.inix", "templates/Tutorial_1_User_Interface.inix", "templates/Tutorial_2_Install_and_Launch.inix", "templates/Tutorial_3_Task_One.inix", "templates/Tutorial_4_Task_Two.inix", "templates/Tutorial_5_Task_Three.inix", "templates/Tutorial_6_Task_Four.inix", "templates/Tutorial_7_Task_Five.inix", "templates/Tutorial_8_Task_Six.inix", "templates/Tutorial_9_Conclusion.inix", ".claude/skills/ReadMe.md", ".claude/skills/app-help-guide/SKILL.md", ".claude/skills/blind-creators/SKILL.md",
    ".claude/skills/homer-build-release/SKILL.md", ".claude/skills/homer-code/SKILL.md",
    ".claude/skills/homer-convert/SKILL.md", ".claude/skills/homer-docs/SKILL.md", ".claude/skills/homer-ui/SKILL.md",
    ".claude/skills/homer-elevate/SKILL.md", ".claude/skills/homer-installer/SKILL.md", ".claude/skills/homer-migrate/SKILL.md", ".claude/skills/homer-new-app/SKILL.md",
    ".claude/skills/homer-db/SKILL.md", ".claude/skills/homer-page/SKILL.md", ".claude/skills/homer-page/templates/_layouts/default.html",
    ".claude/skills/homer-page/templates/assets/css/style.scss", ".claude/skills/homer-screen-reader/SKILL.md",
    ".claude/skills/homer-installer/references/components.md",
    ".claude/skills/homer-tutorial/SKILL.md", ".claude/skills/podcast-directory/SKILL.md",
    ".claude/skills/convention-walking-guide/SKILL.md",
    ".claude/skills/homer-launch-dialog/SKILL.md", "exec/CSharp/Quality.cs", "exec/CSharp/Picture.cs", ".claude/skills/homer-launch-dialog/scripts/checkLaunch.cmd",
    ".claude/skills/homer-launch-dialog/scripts/checkLaunch.py", "help/LaunchDialog.md", "help/Macro.md",
    ".claude/skills/homer-quality/SKILL.md", ".claude/skills/homer-quality/scripts/checkQuality.cmd", ".claude/skills/homer-quality/scripts/checkQuality.py",
    "templates/makeHotkeys.py",
    "templates/LocalFiles.txt",
    "templates/_APP_.cmd",
    "help/CamelType.md", "help/CamelType_CSharp.md", "help/CamelType_CSharp_Reference.md",
    "help/CamelType_JAWSScript.md", "help/CamelType_JavaScript.md", "help/CamelType_PowerShell.md",
    "help/CamelType_Python.md", "help/CamelType_VBScript.md",
    "ReadMe.md", "License.md",
    "help/Announce.md", "help/Developer.md", "help/History.md", "help/HomerDev.md",
    "help/FAQ.md", "help/FinishPage.md", "help/HomerDev_update.md", "help/Hotkeys.md", "help/Logging.md", "help/TutorialLearnings.md", "help/Tutorials.md",
    "License.md", "version.txt",
]

sLogName = "HomerDev-build-%s.log" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S")

# Folders a build makes, which are none of the kit's business. Walking into one
# means auditing thousands of somebody else's files: a virtual environment alone
# holds the whole of PyInstaller. Lowercase alphabetical, as every list in Homer
# code is.
lsSkipFolders = [".git", ".venv", "__pycache__", "build", "dist", "exec", "notes", "venv"]

# How many problems to print before saying how many more there are. The log
# always holds every one of them.
iShowProblems = 20

# Files a build writes. They are generated on every build, they are in the
# never-pushed list, and auditing their encoding says nothing about the kit.
lsGeneratedFiles = ["version.py", "version.cs"]

# Reports a check writes; they are dated, disposable and not part of the kit.
sEvidencePrefix = "evidence-"

# The standard document set. ReadMe and License sit at the top of the project;
# every other document lives in help, which is where the Homer layout puts them.
lsDocumentsTop = ["License", "ReadMe"]

# The samples, and the script that builds each. One command builds everything,
# so a problem anywhere is found by running one thing rather than four.
lsSampleScripts = [
    "buildFruitBasketCs.cmd",
    "buildFruitBasketMdiCs.cmd",
    "buildFruitBasketMdiPy.cmd",
    "buildFruitBasketPy.cmd",
]

# WHERE FILES USED TO BE, AND WHERE THEY ARE NOW.
#
# A zip unarchived over an existing folder adds and replaces; it never deletes.
# So when the kit moves a file, the old copy stays on every machine that had the
# earlier version, and the result is two HomerDev.md files with different
# contents -- which is worse than either.
#
# Telling somebody to delete the old ones by hand is not an answer. A script
# that makes the change is, and this is it: for each pair below, when BOTH the
# old and the new file exist, the old one is removed. Both must exist, so
# nothing is ever deleted without its replacement already in place.
#
# Add a pair here whenever a file moves. Old entries can be dropped once nobody
# could still be carrying that version.
lMoved = [
    # PYTHON IS NAMED FOR ITS PLATFORM, AS C# IS (1.43.22): exec\\Python beside
    # exec\\CSharp, its modules imported by their own names ("import log"), not
    # through a homer package.
    ("exec/homer/__pycache__", "exec/Python/__pycache__"),
    ("exec/homer/elevate.py", "exec/Python/elevate.py"),
    ("exec/homer/inix.py", "exec/Python/inix.py"),
    ("exec/homer/lbc.py", "exec/Python/lbc.py"),
    ("exec/homer/lbcnet.py", "exec/Python/lbcnet.py"),
    ("exec/homer/log.py", "exec/Python/log.py"),
    ("exec/homer/mdi.py", "exec/Python/mdi.py"),
    ("exec/homer/paths.py", "exec/Python/paths.py"),
    ("exec/homer/say.py", "exec/Python/say.py"),
    ("exec/homer/util.py", "exec/Python/util.py"),
    ("exec/homer/web.py", "exec/Python/web.py"),
    # THE LIBRARIES ARE CODE THAT RUNS, SO THEY LIVE IN exec (1.43.22): the C#
    # classes in exec\\CSharp and the Python package in exec\\homer, beside the
    # Homer.dll compiled from them. At the top, homer shared its first letter
    # with help. And the skills moved from a skills folder, which shared its
    # first letter with scripts, to .claude\\skills, where Claude Code looks.
    ("CSharp/Elevate.cs", "exec/CSharp/Elevate.cs"),
    ("CSharp/Inix.cs", "exec/CSharp/Inix.cs"),
    ("CSharp/KeyMap.cs", "exec/CSharp/KeyMap.cs"),
    ("CSharp/KeyName.cs", "exec/CSharp/KeyName.cs"),
    ("CSharp/Lbc.cs", "exec/CSharp/Lbc.cs"),
    ("CSharp/Log.cs", "exec/CSharp/Log.cs"),
    ("CSharp/Mdi.cs", "exec/CSharp/Mdi.cs"),
    ("CSharp/Media.cs", "exec/CSharp/Media.cs"),
    ("CSharp/MediaPlayer.cs", "exec/CSharp/MediaPlayer.cs"),
    ("CSharp/Mpv.cs", "exec/CSharp/Mpv.cs"),
    ("CSharp/Ollama.cs", "exec/CSharp/Ollama.cs"),
    ("CSharp/Paths.cs", "exec/CSharp/Paths.cs"),
    ("CSharp/Say.cs", "exec/CSharp/Say.cs"),
    ("CSharp/Util.cs", "exec/CSharp/Util.cs"),
    ("CSharp/Web.cs", "exec/CSharp/Web.cs"),
    ("CSharp/inixVert.cs", "exec/CSharp/inixVert.cs"),
    ("homer/__init__.py", "exec/Python/__init__.py"),
    ("homer/elevate.py", "exec/Python/elevate.py"),
    ("homer/inix.py", "exec/Python/inix.py"),
    ("homer/lbc.py", "exec/Python/lbc.py"),
    ("homer/lbcnet.py", "exec/Python/lbcnet.py"),
    ("homer/log.py", "exec/Python/log.py"),
    ("homer/mdi.py", "exec/Python/mdi.py"),
    ("homer/paths.py", "exec/Python/paths.py"),
    ("homer/say.py", "exec/Python/say.py"),
    ("homer/util.py", "exec/Python/util.py"),
    ("homer/web.py", "exec/Python/web.py"),
    ("skills/ReadMe.htm", ".claude/skills/ReadMe.htm"),
    ("skills/ReadMe.md", ".claude/skills/ReadMe.md"),
    ("skills/app-help-guide/SKILL.md", ".claude/skills/app-help-guide/SKILL.md"),
    ("skills/app-help-guide/references/fence-faults.md", ".claude/skills/app-help-guide/references/fence-faults.md"),
    ("skills/app-help-guide/references/guide-format.md", ".claude/skills/app-help-guide/references/guide-format.md"),
    ("skills/app-help-guide/references/refusal-rules.md", ".claude/skills/app-help-guide/references/refusal-rules.md"),
    ("skills/app-help-guide/scripts/buildGuide.cmd", ".claude/skills/app-help-guide/scripts/buildGuide.cmd"),
    ("skills/app-help-guide/scripts/buildGuide.py", ".claude/skills/app-help-guide/scripts/buildGuide.py"),
    ("skills/app-help-guide/scripts/cleanFeedback.cmd", ".claude/skills/app-help-guide/scripts/cleanFeedback.cmd"),
    ("skills/app-help-guide/scripts/cleanFeedback.py", ".claude/skills/app-help-guide/scripts/cleanFeedback.py"),
    ("skills/app-help-guide/scripts/makeHarvester.cmd", ".claude/skills/app-help-guide/scripts/makeHarvester.cmd"),
    ("skills/app-help-guide/scripts/makeHarvester.py", ".claude/skills/app-help-guide/scripts/makeHarvester.py"),
    ("skills/blind-creators/SKILL.md", ".claude/skills/blind-creators/SKILL.md"),
    ("skills/blind-creators/references/entry-formats.md", ".claude/skills/blind-creators/references/entry-formats.md"),
    ("skills/blind-creators/references/inclusion-rules.md", ".claude/skills/blind-creators/references/inclusion-rules.md"),
    ("skills/blind-creators/scripts/buildCreators.cmd", ".claude/skills/blind-creators/scripts/buildCreators.cmd"),
    ("skills/blind-creators/scripts/buildCreators.py", ".claude/skills/blind-creators/scripts/buildCreators.py"),
    ("skills/blind-creators/scripts/checkDirectory.cmd", ".claude/skills/blind-creators/scripts/checkDirectory.cmd"),
    ("skills/blind-creators/scripts/checkDirectory.py", ".claude/skills/blind-creators/scripts/checkDirectory.py"),
    ("skills/homer-tutorial/SKILL.md", ".claude/skills/homer-tutorial/SKILL.md"),
    ("skills/podcast-directory/SKILL.md", ".claude/skills/podcast-directory/SKILL.md"),
    ("skills/podcast-directory/scripts/buildDirectory.cmd", ".claude/skills/podcast-directory/scripts/buildDirectory.cmd"),
    ("skills/podcast-directory/scripts/buildDirectory.py", ".claude/skills/podcast-directory/scripts/buildDirectory.py"),
    ("skills/podcast-directory/scripts/harvestShows.cmd", ".claude/skills/podcast-directory/scripts/harvestShows.cmd"),
    ("skills/podcast-directory/scripts/harvestShows.py", ".claude/skills/podcast-directory/scripts/harvestShows.py"),
    ("templates/skills/homer-tutorial/SKILL.md", ".claude/skills/homer-tutorial/SKILL.md"),
    ("Announce.md", "help/Announce.md"),
    ("Announce.htm", "help/Announce.htm"),
    ("Developer.md", "help/Developer.md"),
    ("Developer.htm", "help/Developer.htm"),
    ("History.md", "help/History.md"),
    ("History.htm", "help/History.htm"),
    ("HomerDev.md", "help/HomerDev.md"),
    ("HomerDev.htm", "help/HomerDev.htm"),
    ("Hotkeys.md", "help/Hotkeys.md"),
    ("Hotkeys.htm", "help/Hotkeys.htm"),
    ("Style/CamelType_CSharp.md", "help/CamelType_CSharp.md"),
    ("Style/CamelType_CSharp.htm", "help/CamelType_CSharp.htm"),
    ("Style/CamelType_CSharp_Reference.md", "help/CamelType_CSharp_Reference.md"),
    ("Style/CamelType_CSharp_Reference.htm", "help/CamelType_CSharp_Reference.htm"),
    ("Style/CamelType_JAWSScript.md", "help/CamelType_JAWSScript.md"),
    ("Style/CamelType_JAWSScript.htm", "help/CamelType_JAWSScript.htm"),
    ("Samples/FruitBasketMdi.cs", "templates/samples/FruitBasketMdiCs.cs"),
    ("Samples/FruitBasketMdi.exe", "templates/samples/FruitBasketMdiCs.exe"),
    ("Samples/buildFruitBasketMdi.log", "templates/samples/buildFruitBasketMdiCs.log"),
    ("Samples/buildFruitBasketMdi.cmd", "Samples/buildFruitBasketMdiCs.cmd"),
    ("Tutorials.md", "help/Tutorials.md"),
    ("Tutorials.htm", "help/Tutorials.htm"),
    ("self.md", "help/self.md"),
    ("self.htm", "help/self.htm"),
    ("Samples/FruitBasketCs/FruitBasketCs.cs", "templates/samples/FruitBasketCs.cs"),
    ("Samples/FruitBasketMdi/FruitBasketMdi.cs", "templates/samples/FruitBasketMdi.cs"),
    ("Samples/FruitBasketPy/FruitBasketPy.py", "templates/samples/FruitBasketPy.py"),
    ("Python/homer/inix.py", "exec/Python/inix.py"),
    ("Python/homer/lbc.py", "exec/Python/lbc.py"),
    ("Python/homer/say.py", "exec/Python/say.py"),
    ("Python/homer/util.py", "exec/Python/util.py"),
    ("Python/homer/web.py", "exec/Python/web.py"),
    # 1.43.0: the last two files of the old Python folder. __init__.py was
    # already at homer\; version.py is retired below, its work now in
    # homer\elevate.py.
    ("Python/homer/__init__.py", "exec/Python/__init__.py"),
    # 1.43.0: the per-sample folders of the old Samples layout, which the
    # 1.37.0 pairs did not reach, so Samples never emptied.
    ("Samples/FruitBasketCs/buildFruitBasketCs.cmd", "templates/samples/buildFruitBasketCs.cmd"),
    ("Samples/FruitBasketCs/version.txt", "templates/samples/version.txt"),
    ("Samples/FruitBasketPy/buildFruitBasketPy.cmd", "templates/samples/buildFruitBasketPy.cmd"),
    ("Samples/FruitBasketPy/version.txt", "templates/samples/version.txt"),
    ("exec/CSharp/Keys.cs", "exec/CSharp/KeyName.cs"),
    # 1.29.0: four files delivered on 24 Sep 2026 under folders the kit never
    # had (Docs, Inno, Scripts) now sit where RepoFiles.txt says kit files go.
    ("Docs/FinishPage.md", "help/FinishPage.md"),
    ("Docs/FinishPage.htm", "help/FinishPage.htm"),
    ("Docs/Logging.md", "help/Logging.md"),
    ("Docs/Logging.htm", "help/Logging.htm"),
    ("Inno/HomerComponents.iss", "templates/HomerComponents.iss"),
    ("buildHomerDev.log", "build.py"),
    # 1.43.58: the kit's build script is build.cmd, as every app's is; the old
    # pair, left behind when the kit is unzipped over it, is removed.
    ("buildHomerDev.cmd", "build.cmd"),
    ("buildHomerDev.py", "build.py"),
    ("Samples/buildFruitBasketCs.log", "templates/samples/buildFruitBasketCs.cmd"),
    ("Samples/buildFruitBasketMdiCs.log", "templates/samples/buildFruitBasketMdiCs.cmd"),
    ("Samples/buildFruitBasketMdiPy.log", "templates/samples/buildFruitBasketMdiPy.cmd"),
    ("Samples/buildFruitBasketPy.log", "templates/samples/buildFruitBasketPy.cmd"),
    # 1.37.0: Samples shared its first letter with scripts, so the sample programs
    # live under Templates, the folder for what an app starts from.
    ("Samples/FruitBasketCs.cs", "templates/samples/FruitBasketCs.cs"),
    ("Samples/FruitBasketMdiCs.cs", "templates/samples/FruitBasketMdiCs.cs"),
    ("Samples/FruitBasketMdiPy.py", "templates/samples/FruitBasketMdiPy.py"),
    ("Samples/FruitBasketMdiPy.spec", "templates/samples/FruitBasketMdiPy.spec"),
    ("Samples/FruitBasketPy.py", "templates/samples/FruitBasketPy.py"),
    ("Samples/FruitBasketPy.spec", "templates/samples/FruitBasketPy.spec"),
    ("Samples/accept.inix", "templates/samples/accept.inix"),
    ("Samples/buildFruitBasketCs.cmd", "templates/samples/buildFruitBasketCs.cmd"),
    ("Samples/buildFruitBasketMdiCs.cmd", "templates/samples/buildFruitBasketMdiCs.cmd"),
    ("Samples/buildFruitBasketMdiPy.cmd", "templates/samples/buildFruitBasketMdiPy.cmd"),
    ("Samples/buildFruitBasketPy.cmd", "templates/samples/buildFruitBasketPy.cmd"),
    ("Samples/uiTest.inix", "templates/samples/uiTest.inix"),
    ("Samples/version.txt", "templates/samples/version.txt"),
    # 1.37.0: the shared install scripts are scripts, refreshed into every app,
    # not starters; only installModels.cmd stays a template, naming an app's models.
    ("templates/installOllama.cmd", "scripts/installOllama.cmd"),
    ("templates/homerInstall.cmd", "scripts/installCommon.cmd"),
    ("templates/installScreenReaderSupport.cmd", "scripts/installScreenReaderSupport.cmd"),
    ("templates/homerFinish.cmd", "scripts/finish.cmd"),
    # 1.34.0: the kit follows the layout it asks of every app. Tools is scripts.
    ("Tools/buildTutorials.cmd", "scripts/buildTutorials.cmd"),
    ("Tools/buildTutorials.ps1", "scripts/buildTutorials.ps1"),
    ("Tools/checkHomerApp.cmd", "scripts/check.cmd"),
    ("Tools/checkHomerApp.py", "scripts/check.py"),
    ("Tools/gitPush.cmd", "scripts/push.cmd"),
    ("Tools/homerTidy.cmd", "scripts/tidy.cmd"),
    ("Tools/homerTidy.py", "scripts/tidy.py"),
    ("Tools/makeTutorials.cmd", "scripts/makeTutorials.cmd"),
    ("Tools/makeTutorials.py", "scripts/makeTutorials.py"),
    ("Tools/tagRelease.cmd", "scripts/release.cmd"),
    ("Tools/tagRelease.ps1", "scripts/release.ps1"),
    ("Tools/uiCheck.cmd", "scripts/uiCheck.cmd"),
    ("Tools/uiCheck.py", "scripts/uiCheck.py"),
]

# SCRIPTS RETIRED (25 Sep 2026) because their names sounded like another's and
# the other does the job: cleanDir and tidyRepo (with homerPolicy, which only
# tidyRepo read) are homerTidy; gitRelease is tagRelease, which runs the
# checks itself; sayTutorial is buildTutorials; installTools copied tools into
# C:\bin, where they went stale, and every app refreshes its scripts from the
# kit on each build instead. A retired file is deleted when the build finds
# it, and the log says so. One tool per job.
lsRetired = [
    # 1.47.0: the gathered accessibility skills live in their own repository,
    # A11ySkills, linked from the kit's documents rather than copied into it.
    # 33 of the 175 are under the GNU Affero GPL, which a copy inside an MIT
    # kit could be mistaken for; one current copy, kept where its licenses are
    # stated skill by skill, is also simply easier to keep current.
    "help/A11ySkills.htm", "help/A11ySkills.md",
    "homer/__init__.py", "exec/homer/__init__.py",
    "templates/skills/homer-tutorial/SKILL.htm", "skills/homer-tutorial/SKILL.htm", "skills/ReadMe.md", "skills/ReadMe.htm",
    "scripts/cleanDir.cmd", "scripts/cleanDir.py", "scripts/gitRelease.cmd", "scripts/homerPolicy.py",
    "scripts/installTools.cmd", "scripts/sayTutorial.cmd", "scripts/sayTutorial.py",
    "scripts/tidyRepo.cmd", "scripts/tidyRepo.py",
    # fixKit140 put back what kit 1.40.0 lost; every machine has long since
    # passed that version, so the repair has nothing left to repair.
    "scripts/fixKit140.cmd", "scripts/fixKit140.py",
    "Tools/cleanDir.cmd", "Tools/cleanDir.py", "Tools/gitRelease.cmd", "Tools/homerPolicy.py",
    "Tools/installTools.cmd", "Tools/sayTutorial.cmd", "Tools/sayTutorial.py",
    "Tools/tidyRepo.cmd", "Tools/tidyRepo.py",
    # 1.43.0: homer\version.py could never be pushed -- every Homer build writes
    # a version.py of its own, so .gitignore and the checks treat the name as
    # generated -- and the kit's check reported it missing on every build. Its
    # version comparison is now part of homer\elevate.py, as it is of Elevate.cs.
    "Python/homer/version.py", "exec/Python/version.py",
    # 1.65.3: PdfRead.cs was HomerScribe's own partial class, kept here as if
    # it were shared; no other program could use it. It went home to
    # HomerScribe, and a shared way of reading a PDF is the conversion engine's.
    "exec/CSharp/PdfRead.cs", "CSharp/PdfRead.cs",
    # 1.284.0: askTable.py answered a question about a table with the local AI model, for DbDo's Ask the Table.
    # Jamal dropped the feature before it was built (23 November 2026): too narrow to be worth it.
    "exec/Python/askTable.py",
]

# Folders that existed in an earlier layout and hold nothing the kit wants now.
# Removed only when empty, which they are once the pairs above have been applied.
lsOldFolders = ["skills/app-help-guide/references", "skills/app-help-guide/scripts", "skills/app-help-guide",
                  "skills/blind-creators/references", "skills/blind-creators/scripts", "skills/blind-creators",
                  "skills/homer-tutorial", "skills/podcast-directory/scripts", "skills/podcast-directory", "skills",
                  "templates/skills/homer-tutorial", "templates/skills", "CSharp", "exec/homer", "homer", "Docs", "Inno", "Python/homer", "Python", "Samples/FruitBasketCs", "Samples/FruitBasketPy",
                  "templates/samples/FruitBasketCs",
                  "templates/samples/FruitBasketMdi", "templates/samples/FruitBasketPy", "Samples", "Style", "Tools"]
sScriptDir = os.path.dirname(os.path.abspath(__file__))
sLogPath = os.path.join(sScriptDir, "logs", sLogName)
oLog = None


def logLine(sText):
    """One event in the Homer log format (1.43.21), as log.py and Log.cs write:
    an ISO 8601 time with milliseconds and UTC offset, a five-character level,
    then the text; a line continuing the one above starts "| ", and no line is
    blank or unstamped. The level is ERROR or WARN when the text says so."""
    if oLog is None: return True
    import datetime as _datetime
    sText = (sText or "").replace("\r\n", "\n").rstrip("\n")
    if not sText.strip(): return True
    import re as _re
    sLevel = ("ERROR" if _re.search(r"\b(ERROR|FAIL|FAILED)\b", sText)
              else "WARN" if _re.search(r"\bWARN(ING)?\b", sText) else "INFO")
    # A LEADING LEVEL WORD IS THE LEVEL (1.43.33): "WARN: x" is written
    # "WARN  x", not "WARN  WARN: x".
    oLead = _re.match(r"(ERROR|WARN|WARNING)\b:?\s*", sText)
    if oLead: sText = sText[oLead.end():] or sText
    sPrefix = "%s %-5s " % (_datetime.datetime.now().astimezone().isoformat(timespec="milliseconds"), sLevel)
    lsOut = []
    for iAt, sOne in enumerate(sText.split("\n")):
        if iAt and not sOne.strip(): continue
        lsOut.append(sPrefix + ("| " if iAt else "") + sOne.rstrip())
    oLog.write("\n".join(lsOut) + "\n")
    oLog.flush()
    return True

def logValue(sValue):
    """A value as the Homer log format writes it: bare when it can be, quoted
    when it holds a space, a quote or an equals sign."""
    import re as _re
    s = "" if sValue is None else str(sValue)
    if s and not _re.search(r'[\s"=]', s): return s
    s = s.replace('"', '\\"')
    if s.endswith("\\"): s += "\\"
    return '"' + s + '"'


def logFact(sKey, sValue):
    """One environment fact: env key=value."""
    return logLine("env %s=%s" % (sKey, logValue(sValue)))

def logWindows():
    """The Windows actually running, worded as Log.cs and log.py word it:
    "Windows 11 25H2 (10.0.26200.9550)"."""
    try:
        import winreg as _winreg
        with _winreg.OpenKey(_winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as oKey:
            def read(sName):
                try: return str(_winreg.QueryValueEx(oKey, sName)[0])
                except OSError: return ""
            sBuild, sUbr, sDisplay = read("CurrentBuild"), read("UBR"), read("DisplayVersion")
        sName = "Windows 11" if sBuild.isdigit() and int(sBuild) >= 22000 else "Windows 10"
        return ("%s %s" % (sName, sDisplay)).strip() + " (10.0.%s%s)" % (sBuild, "." + sUbr if sUbr else "")
    except Exception:
        import platform as _platform
        return _platform.platform()




def sayLine(sText):
    print(sText)
    logLine("CONSOLE: " + sText)
    return True


# ONE LINE FOR EVERYTHING NOT BUILT AGAIN (14 October 2026). Each part the fingerprints found current was announced on
# its own -- "exec\Homer.dll is unchanged since its last build; not built again", and five more -- so a build that built
# nothing sounded as though it were building DLLs. Each is now logged, and their count said once, after the build steps.
lsUnchanged = []


def unchangedLine(sName, sWhy="is unchanged since its last build; not built again."):
    lsUnchanged.append(sName)
    logLine(sName + " " + sWhy)
    return True


def sayUnchanged():
    if lsUnchanged:
        sayLine("%d part%s unchanged since the last build, so not built again; the log names them." % (len(lsUnchanged), "" if len(lsUnchanged) == 1 else "s"))
    del lsUnchanged[:]
    return True


def runCommand(lsArgs):
    """Run a command, log its exit code and output, return (iCode, sOutput)."""
    sCmd = " ".join(lsArgs)
    nStarted = time.time()
    logLine("run start cmd=" + logValue(sCmd))
    try:
        oResult = subprocess.run(lsArgs, capture_output=True, text=True)
    except Exception as oError:
        logLine("ERROR run failed message=%s cmd=%s" % (logValue(str(oError)), logValue(sCmd)))
        return (1, str(oError))
    logLine("run exit=%d ms=%d cmd=%s" % (oResult.returncode, (time.time() - nStarted) * 1000, logValue(sCmd)))
    if oResult.stdout: logLine("STDOUT:\n" + oResult.stdout.rstrip())
    if oResult.stderr: logLine("STDERR:\n" + oResult.stderr.rstrip())
    return (oResult.returncode, (oResult.stdout or "") + (oResult.stderr or ""))


def findPandoc():
    """The path to the newest Pandoc on the machine, fetching it with winget if there is none.

    NOT THE FIRST ON THE PATH (1.56.0). An old C:\\bin\\pandoc.exe, version
    2.19.2, hid a current Pandoc in Program Files on the author's machine. The
    kit's exec\\Python\\media.py runs every copy it can find and returns the
    newest, as Media.cs's exifToolProgram does, and its search goes to the log.
    """
    sPython = os.path.join(sScriptDir, "exec", "Python")
    if sPython not in sys.path: sys.path.insert(0, sPython)
    import media
    for iTry in range(2):
        sPandoc = media.pandocProgram()
        for sLine in media.searchLog().splitlines(): logLine(sLine)
        if sPandoc:
            if media.shadowNote(): sayLine(media.shadowNote())
            return sPandoc
        if iTry == 1: break
        if os.name != "nt":
            logLine("No pandoc and no winget (not Windows), so no conversion.")
            return ""
        sayLine("Pandoc is not here yet. Fetching it.")
        runCommand(["winget", "install", "--id", "JohnMacFarlane.Pandoc",
                    "--architecture", "x64", "--scope", "machine",
                    "--accept-source-agreements", "--accept-package-agreements",
                    "--silent"])
    logLine("Pandoc is still not found after the install attempt.")
    return ""


def normalizeHomer(sPath):
    """Put a file into the Homer encoding: UTF-8 with a BOM and CRLF.

    Pandoc writes UTF-8 with no BOM and bare newlines, so its output is fixed
    here rather than left for the check to complain about.
    """
    try:
        sText = open(sPath, "rb").read().decode("utf-8-sig")
    except Exception as oError:
        logLine("NORMALIZE FAILED: %s: %s" % (sPath, oError))
        return False
    sText = sText.replace("\r\n", "\n").replace("\r", "\n")
    # One level-one heading on a page built from Markdown, by fixEncoding's own rule, so the kit's pages and every
    # app's come out the same way (9 October 2026).
    if sPath.lower().endswith(".htm") and os.path.isfile(sPath[:-4] + ".md"):
        try:
            sys.path.insert(0, os.path.join(sScriptDir, "scripts"))
            import fixEncoding
            sText = fixEncoding.oneTitleHeading(sText)
        except Exception as oError:
            logLine("HEADINGS NOT CHECKED: %s: %s" % (sPath, oError))
    sText = sText.replace("\n", "\r\n")
    bBom = not sPath.lower().endswith((".cmd", ".bat", "version.txt"))
    open(sPath, "wb").write((("\ufeff" + sText) if bBom else sText).encode("utf-8"))
    logLine("NORMALIZED: %s" % sPath)
    return True


def sampleInputs(sName, sScript):
    """What a sample's program is made from, relative to the kit: its own source, its build script, the shared version
    files and the kit's code it compiles in. Its program is not an input, so a build never changes its own print."""
    # A C# sample compiles in the kit's C# code only; a Python sample bundles the kit's Python and loads Homer.dll,
    # which is built from the C# code, so it depends on both.
    # NOT version.py (12 October 2026): each Python sample's build writes it, naming its own build script on the first
    # line, and checkHomerDev's clean deletes it -- so it held whichever sample built last, and FruitBasketPy rebuilt
    # every cycle with nothing changed. version.txt is what it is made from, and that is the input.
    # ONLY WHAT IT IS MADE FROM (12 October 2026). The inputs were the whole of exec\\CSharp, and of exec\\Python for a
    # Python sample, so any change to any kit class -- one no sample compiles -- rebuilt all four. Now they are what
    # the sample's own build script names: a C# sample's homerSources lines (a line turned into a rem is not
    # compiled), and a Python sample's --hidden-import modules with every kit module those import in turn, plus the
    # classes of Homer.dll when that chain loads it. A script that names nothing readable keeps the whole folders, so a
    # sample is never checked against less than it uses.
    lsInputs = ["templates/samples/" + sScript, "templates/samples/version.txt"]
    for sExt in (".cs", ".py", ".spec"):
        if os.path.isfile(os.path.join(sScriptDir, "templates", "samples", sName + sExt)): lsInputs.append("templates/samples/" + sName + sExt)
    sText = ""
    try: sText = open(os.path.join(sScriptDir, "templates", "samples", sScript), "rb").read().decode("utf-8-sig", errors="replace")
    except Exception: pass
    lsClasses = [m.group(1) for m in re.finditer(r'(?im)^\s*set\s+"homerSources=[^\n]*?exec\\CSharp\\(\w+)\.cs', sText)]
    lsModules = re.findall(r"--hidden-import\s+(\w+)", sText)
    if sName.endswith("Py"):
        if not lsModules: return lsInputs + ["exec/CSharp", "exec/Python"]
        lsChain = kitPythonChain(lsModules + [sName])
        lsInputs += ["exec/Python/" + sModule + ".py" for sModule in lsChain]
        if "lbcnet" in lsChain or any("Homer.dll" in open(os.path.join(sScriptDir, "exec", "Python", sModule + ".py"), encoding="utf-8-sig", errors="replace").read() for sModule in lsChain):
            lsInputs += ["exec/CSharp/" + sClass + ".cs" for sClass in lsHomerDllClasses]
        return lsInputs
    if not lsClasses: return lsInputs + ["exec/CSharp"]
    return lsInputs + ["exec/CSharp/" + sClass + ".cs" for sClass in lsClasses]


def kitPythonChain(lsStart):
    """The kit's Python modules the named modules import, directly or through each other: the names of files in
    exec\\Python, found by following import and from lines. A start name that is not a kit module (a sample's own
    script) is read from Templates\\samples instead, and is not itself in the answer."""
    sKitPython = os.path.join(sScriptDir, "exec", "Python")
    setKit = set(os.path.splitext(s)[0] for s in os.listdir(sKitPython) if s.endswith(".py")) if os.path.isdir(sKitPython) else set()
    lsQueue, setSeen = list(lsStart), set()
    while lsQueue:
        sModule = lsQueue.pop()
        if sModule in setSeen: continue
        setSeen.add(sModule)
        sPath = os.path.join(sKitPython, sModule + ".py")
        if not os.path.isfile(sPath): sPath = os.path.join(sScriptDir, "templates", "samples", sModule + ".py")
        if not os.path.isfile(sPath): continue
        sCode = open(sPath, encoding="utf-8-sig", errors="replace").read()
        for sName in re.findall(r"(?m)^\s*(?:from\s+(\w+)|import\s+([\w, ]+))", sCode):
            for sPart in (sName[0] or sName[1]).split(","):
                sPart = sPart.strip().split(" ")[0]
                if sPart in setKit and sPart not in setSeen: lsQueue.append(sPart)
    return sorted(s for s in setSeen if s in setKit)


def kitCache():
    """The kit's fingerprint store, exec\\fingerprints.json, logging each decision (1.65.34)."""
    sys.path.insert(0, os.path.join(sScriptDir, "scripts"))
    import fingerprint
    return fingerprint.Cache(sScriptDir, logLine)


def buildSamples():
    """Build every sample, and report each one.

    build is the single command. Somebody who changes a shared class
    should not have to remember four build scripts and the order to run them in,
    and a problem in any of them should surface from the one thing they already
    run. Each script writes its own log beside itself; the failures are named
    here and the detail is there.
    """
    sSamples = os.path.join(sScriptDir, "templates", "samples")
    if not os.path.isdir(sSamples): return 0
    iFailed = 0
    for sScript in lsSampleScripts:
        if not os.path.isfile(os.path.join(sSamples, sScript)): continue
        sName = sScript[5:-4] if sScript.lower().startswith("build") else sScript
        # A SAMPLE IS BUILT WHEN IT CHANGED (1.65.34): its source, its build script, the version files or the kit's
        # code it compiles in -- or when its program is missing or not the one last built. Otherwise it stays.
        oCache = kitCache()
        sOutput = "templates/samples/" + sName + ".exe"
        sPrint = oCache.fingerprint(sampleInputs(sName, sScript))
        if oCache.isCurrent("sample " + sName, sPrint, [sOutput]):
            unchangedLine(sName)
            continue
        logLine("RUN: %s in %s" % (sScript, sSamples))
        try:
            oResult = subprocess.run('"%s" nobump' % sScript, shell=True, cwd=sSamples,
                                     capture_output=True, text=True, timeout=1800)
            iCode = oResult.returncode
            if oResult.stdout: logLine("STDOUT:\n" + oResult.stdout[-3000:])
            if oResult.stderr: logLine("STDERR:\n" + oResult.stderr[-3000:])
        except Exception as oError:
            logLine("RUN FAILED: %s" % oError)
            iCode = 1
        logLine("EXIT: %d" % iCode)
        if iCode == 0:
            oCache.record("sample " + sName, sPrint, [sOutput])
            sayLine("Built %s." % sName)
        else:
            iFailed += 1
            sayLine("%s FAILED. Its own log, build%s.log, has the compiler output."
                    % (sName, sName))
    return iFailed


def readExport(sPath):
    """An /exportkeys file as {identifier: (keys, context)}."""
    dCommands = {}
    sId = ""
    for sLine in open(sPath, "rb").read().decode("utf-8-sig", "replace").splitlines():
        sLine = sLine.strip()
        if sLine.startswith("[Command ") and sLine.endswith("]"):
            sId = sLine[9:-1]
            dCommands[sId] = ["", ""]
        elif sLine.startswith("["):
            sId = ""
        elif sId and sLine.startswith("keys="):
            dCommands[sId][0] = sLine[5:]
        elif sId and sLine.startswith("context="):
            dCommands[sId][1] = sLine[8:]
    return {k: tuple(v) for k, v in dCommands.items()}


def compareExports(sOne, sOther):
    """Every difference between two exports, in words."""
    dOne, dOther = readExport(sOne), readExport(sOther)
    lsDiffer = []
    for sId in sorted(set(dOne) | set(dOther)):
        if sId not in dOther: lsDiffer.append("%s is only in the C# sample" % sId)
        elif sId not in dOne: lsDiffer.append("%s is only in the Python sample" % sId)
        elif dOne[sId] != dOther[sId]:
            lsDiffer.append("%s: C# %s (%s), Python %s (%s)" % (sId, dOne[sId][0] or "no key", dOne[sId][1], dOther[sId][0] or "no key", dOther[sId][1]))
    return lsDiffer


def checkSuiteKeys():
    """Check the suite's commands and keys on every build (1.73.0).

    The MDI sample is started with /exportkeys, which writes every command and
    key the program actually declares and ends before any window appears; then
    scripts\\checkKeys.py reads that export with the suite manifest and the key
    ownership file. It is a GATE from 1.73.1: a problem -- a key bound twice
    with no reviewed exception, a key Windows or a screen reader takes, a clash
    the program itself reported -- fails the build, and returns 1. Keys to test
    and first-letter misses are reported, not failed. Nobody runs it by hand.
    """
    sChecker = os.path.join(sScriptDir, "scripts", "checkKeys.py")
    if not os.path.isfile(sChecker):
        logLine("checkKeys: scripts\\checkKeys.py is missing, so the suite keys were not checked")
        return 0
    lsExports = []
    dExports = {}
    sStamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    for sName in ("FruitBasketMdiCs", "FruitBasketMdiPy"):
        sSample = os.path.join(sScriptDir, "templates", "samples", sName + ".exe")
        if not os.path.isfile(sSample):
            logLine("checkKeys: no %s.exe yet, so no export of it to check" % sName)
            continue
        sExport = os.path.join(sScriptDir, "logs", "%s-keys-%s.inix" % (sName, sStamp))
        logLine("RUN: %s /exportkeys %s" % (sSample, sExport))
        try:
            oResult = subprocess.run([sSample, "/exportkeys", sExport], cwd=os.path.dirname(sSample),
                                     capture_output=True, text=True, timeout=180)
            logLine("EXIT: %d" % oResult.returncode)
            if oResult.returncode == 0 and os.path.isfile(sExport):
                lsExports.append(sExport)
                dExports[sName] = sExport
            else:
                sayLine("%s did not export its keys (exit %d); the log has why." % (sName, oResult.returncode))
                return 1
        except Exception as oError:
            logLine("EXPORT FAILED: %s" % oError)
            sayLine("%s could not export its keys; the log has why." % sName)
            return 1
    # THE TWINS ARE ONE PROGRAM (1.73.6): the C# and Python MDI samples build the same frame, so their commands --
    # identifier, keys and context -- must be identical. Any difference fails the build, naming each.
    if len(dExports) == 2:
        lsDiffer = compareExports(dExports["FruitBasketMdiCs"], dExports["FruitBasketMdiPy"])
        for sLine in lsDiffer: logLine("TWINS DIFFER: " + sLine)
        if lsDiffer:
            sayLine("The C# and Python MDI samples differ in %d command%s; the log names each." % (len(lsDiffer), "" if len(lsDiffer) == 1 else "s"))
            return 1
        sayLine("The C# and Python MDI samples declare the same commands and keys.")
    logLine("RUN: %s %s" % (sChecker, " ".join(lsExports)))
    try:
        oResult = subprocess.run([sys.executable, sChecker, "--gate"] + lsExports, cwd=sScriptDir,
                                 capture_output=True, text=True, timeout=300)
        if oResult.stdout: logLine("STDOUT:\n" + oResult.stdout[-3000:])
        if oResult.stderr: logLine("STDERR:\n" + oResult.stderr[-3000:])
        logLine("EXIT: %d" % oResult.returncode)
        for sLine in oResult.stdout.splitlines():
            if sLine.startswith("checkKeys:"):
                sayLine(sLine)
        if oResult.returncode != 0:
            sayLine("The suite keys have problems; the checkKeys log in logs names each one.")
            return 1
    except Exception as oError:
        logLine("CHECKKEYS FAILED: %s" % oError)
        sayLine("checkKeys could not run; the log has why.")
        return 1
    return 0


# THE KIT'S C# CLASSES AS ONE LIBRARY, FOR PYTHON (1.43.6). A Python app with
# a WinForms interface loads exec\Homer.dll through pythonnet (exec\Python\lbcnet.py)
# and builds its dialogs with the very LbcDialog the C# apps use, so a Python
# dialog gets the same focus order, keys, Help box and F11 by construction
# rather than by a second implementation kept in step by hand. The list is
# what LbcDialog needs, the set every C# app with a dialog compiles.
#
# THE FRAME TOO (1.73.6): KeyMap, KeyName and Mdi joined, so a Python MDI app builds the very Homer.MdiFrame, key
# router and commands a C# app does (exec\\Python\\mdi.py), instead of a wxPython copy that drifted from it.
lsHomerDllClasses = ["Elevate", "Inix", "KeyMap", "KeyName", "Lbc", "Log", "Mdi", "Paths", "Say", "Util", "Web"]


def findRoslyn():
    """The Roslyn csc.exe of any Visual Studio or Build Tools, via vswhere."""
    sVsWhere = os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                            "Microsoft Visual Studio", "Installer", "vswhere.exe")
    if not os.path.isfile(sVsWhere):
        logLine("No vswhere.exe at %s" % sVsWhere)
        return ""
    iCode, sOut = runCommand([sVsWhere, "-latest", "-products", "*", "-find",
                              "MSBuild\\**\\Bin\\Roslyn\\csc.exe"])
    for sLine in sOut.splitlines():
        sLine = sLine.strip()
        if sLine.lower().endswith("csc.exe") and os.path.isfile(sLine): return sLine
    return ""


def findReference(sName):
    """A .NET Framework reference assembly by full path, as the C# template finds it."""
    sRefBase = os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                            "Reference Assemblies", "Microsoft", "Framework", ".NETFramework")
    for sVersion in ("v4.8.1", "v4.8", "v4.7.2", "v4.7.1", "v4.7", "v4.6.2"):
        sPath = os.path.join(sRefBase, sVersion, sName)
        if os.path.isfile(sPath): return sPath
    sWindows = os.environ.get("SystemRoot", r"C:\Windows")
    for sPath in (os.path.join(sWindows, "Microsoft.NET", "assembly", "GAC_MSIL", "System.Speech",
                               "v4.0_4.0.0.0__31bf3856ad364e35", sName),
                  os.path.join(sWindows, "Microsoft.NET", "Framework64", "v4.0.30319", "WPF", sName)):
        if os.path.isfile(sPath): return sPath
    return ""


def buildHomerDll():
    """Compile exec\\Homer.dll from the kit's C# classes. Returns a problem or ""."""
    if os.name != "nt": return ""
    sCsc = findRoslyn()
    if sCsc == "":
        return ("exec\\Homer.dll was not built: no Roslyn C# compiler. The C# samples "
                "install the Build Tools; build them, then build again.")
    lsRefs = []
    for sName in ("System.Speech.dll", "UIAutomationProvider.dll", "UIAutomationTypes.dll"):
        sPath = findReference(sName)
        if sPath == "": return "exec\\Homer.dll was not built: %s was not found" % sName
        lsRefs.append("/reference:" + sPath)
    for sName in ("System.dll", "System.Core.dll", "System.Data.dll", "System.Drawing.dll",
                  "System.Windows.Forms.dll", "System.Web.dll", "System.Web.Extensions.dll",
                  "System.Net.Http.dll", "System.Xml.dll", "System.IO.Compression.dll",
                  "System.IO.Compression.FileSystem.dll", "Microsoft.VisualBasic.dll"):
        lsRefs.append("/reference:" + sName)
    sExec = os.path.join(sScriptDir, "exec")
    if not os.path.isdir(sExec): os.makedirs(sExec)
    sOut = os.path.join(sExec, "Homer.dll")
    lsSources = [os.path.join(sScriptDir, "exec", "CSharp", sClass + ".cs") for sClass in lsHomerDllClasses]
    for sSource in lsSources:
        if not os.path.isfile(sSource): return "exec\\Homer.dll was not built: %s is missing" % sSource
    # BUILT WHEN ITS CLASSES CHANGED (12 October 2026): it was compiled on every build.
    oCache = kitCache()
    sPrint = oCache.fingerprint(["exec/CSharp/" + sClass + ".cs" for sClass in lsHomerDllClasses])
    if oCache.isCurrent("Homer.dll", sPrint, ["exec/Homer.dll"]):
        unchangedLine("exec\\Homer.dll")
        return ""
    iCode, sOutput = runCommand([sCsc, "/nologo", "/target:library", "/platform:x64", "/optimize+",
                                 "/out:" + sOut] + lsRefs + lsSources)
    if iCode != 0 or not os.path.isfile(sOut):
        # NO STALE HOMER.DLL (1.259.0, 18 November 2026). Kit 1.258.0's Say.cs did not compile, the compiler left the
        # old Homer.dll in place, and urlCheck's build bundled it and released: its dialog would have called a
        # LaunchDialog.confirmOutput that old copy lacks. A failed compile now removes it, so a Python app's build
        # stops at "Homer.dll is missing" until the kit builds cleanly.
        try:
            if os.path.isfile(sOut):
                os.remove(sOut)
                logLine("Removed exec\\Homer.dll, which no longer matches the kit's C#, so no Python app bundles it")
        except OSError as oError:
            logLine("Could not remove the stale exec\\Homer.dll: " + str(oError))
        return "exec\\Homer.dll did not compile, so the old one was removed; the log has the compiler's messages"
    oCache.record("Homer.dll", sPrint, ["exec/Homer.dll"])
    sayLine("Built exec\\Homer.dll for Python apps (%s)." % ", ".join(lsHomerDllClasses))
    return ""


# THE CONVERSION CLASSES COMPILE IN THE KIT (1.92.0). No kit step compiled Conversion.cs: the C# 5 scan read it
# and the conversion test ran the Python twin, so an error in the shared C# surfaced only in the next app's build.
# They are now compiled as a library, as BatCon compiles them, with Quality, from exec\\CSharp; the PDF reader's
# two files join when PdfPig is in exec. Nothing is kept: the library is written to the temporary folder.
# Ollama and Picture join them (1.469.23), so Picture.cs, which FileDir compiles for Describe Images, is compiled here too.
lsConversionClasses = ["Conversion", "ConversionMedia", "ConversionPage", "DataReport", "Elevate", "Inix", "KeyName", "Lbc", "Log", "Media", "Ollama", "Picture",
                       "Paths", "Quality", "Say", "Table", "Util", "Voice", "Web"]


def compileConversion(sCsc):
    """Compile the conversion classes as a library. Returns "" when they compile, else the problem."""
    if not sCsc: return ""
    oCache = kitCache()
    lsNames = list(lsConversionClasses)
    lsPdfPig = sorted(glob.glob(os.path.join(sScriptDir, "exec", "UglyToad.PdfPig*.dll")))
    if lsPdfPig: lsNames += ["ConversionPdf", "PdfReader"]
    sPrint = oCache.fingerprint(["exec/CSharp/" + s + ".cs" for s in lsNames])
    if oCache.isCurrent("conversion classes", sPrint, []):
        unchangedLine("the conversion classes")
        return ""
    lsRefs = []
    for sName in ("System.Speech.dll", "UIAutomationProvider.dll", "UIAutomationTypes.dll"):
        sPath = findReference(sName)
        if sPath: lsRefs.append("/reference:" + sPath)
    for sName in ("System.dll", "System.Core.dll", "System.Data.dll", "System.Drawing.dll", "System.Windows.Forms.dll",
                  "System.Web.dll", "System.Web.Extensions.dll", "System.Net.Http.dll", "System.Xml.dll",
                  "System.IO.Compression.dll", "System.IO.Compression.FileSystem.dll", "Microsoft.VisualBasic.dll"):
        lsRefs.append("/reference:" + sName)
    lsRefs += ["/reference:" + s for s in lsPdfPig]
    sOut = os.path.join(tempfile.gettempdir(), "HomerConversionCheck.dll")
    iCode, sOutput = runCommand([sCsc, "/nologo", "/target:library", "/platform:x64", "/out:" + sOut] + lsRefs
                                + [os.path.join(sScriptDir, "exec", "CSharp", s + ".cs") for s in lsNames])
    try:
        if os.path.isfile(sOut): os.remove(sOut)
    except OSError: pass
    if iCode != 0: return "the conversion classes did not compile (%s); the log has the compiler's messages" % ", ".join(lsNames)
    oCache.record("conversion classes", sPrint, [])
    sayLine("The conversion classes compile: %s." % ", ".join(lsNames))
    return ""


# A MARKDOWN WORKBOOK IS THE SAME IN BOTH LANGUAGES (1.453.0, 12 December 2026). Table.markdownWorkbook in C# and
# markdownWorkbook in conversion.py turn a Markdown file into a workbook, a sheet per table, numbers as numbers,
# formulas when the front matter allows them. This compiles the conversion classes with scripts\testWorkbook.cs into
# a program, has both twins make a workbook from the same Markdown (scripts\testWorkbook.md), and compares every
# part of the two workbooks. Checked again only when one of them changed.

def checkWorkbookTwins(sCsc):
    """Returns "" when the C# and Python workbooks match, or when no compiler is here, else the problem."""
    if not sCsc or os.name != "nt": return ""
    oCache = kitCache()
    lsNames = list(lsConversionClasses)
    lsPrintFiles = ["exec/CSharp/" + s + ".cs" for s in lsNames] + ["exec/Python/conversion.py", "scripts/testWorkbook.cs", "scripts/testWorkbook.md"]
    sPrint = oCache.fingerprint(lsPrintFiles)
    if oCache.isCurrent("markdown workbook twins", sPrint, []):
        unchangedLine("the Markdown workbook check")
        return ""
    lsRefs = []
    for sName in ("System.Speech.dll", "UIAutomationProvider.dll", "UIAutomationTypes.dll"):
        sPath = findReference(sName)
        if sPath: lsRefs.append("/reference:" + sPath)
    for sName in ("System.dll", "System.Core.dll", "System.Data.dll", "System.Drawing.dll", "System.Windows.Forms.dll",
                  "System.Web.dll", "System.Web.Extensions.dll", "System.Net.Http.dll", "System.Xml.dll",
                  "System.IO.Compression.dll", "System.IO.Compression.FileSystem.dll", "Microsoft.VisualBasic.dll"):
        lsRefs.append("/reference:" + sName)
    sDir = tempfile.mkdtemp(prefix="HomerWorkbook_")
    try:
        sExe = os.path.join(sDir, "testWorkbook.exe")
        iCode, sOutput = runCommand([sCsc, "/nologo", "/target:exe", "/platform:x64", "/out:" + sExe] + lsRefs
                                    + [os.path.join(sScriptDir, "exec", "CSharp", s + ".cs") for s in lsNames]
                                    + [os.path.join(sScriptDir, "scripts", "testWorkbook.cs")])
        if iCode != 0: return "the Markdown workbook check did not compile; the log has the compiler's messages"
        sSource = os.path.join(sScriptDir, "scripts", "testWorkbook.md")
        sCs, sPy = os.path.join(sDir, "csharp.xlsx"), os.path.join(sDir, "python.xlsx")
        iCode, sOutput = runCommand([sExe, sSource, sCs])
        if iCode != 0 or not os.path.isfile(sCs): return "the C# Markdown workbook was not made: " + sOutput.strip()[:300]
        sPython = os.path.join(sScriptDir, "exec", "Python")
        if sPython not in sys.path: sys.path.insert(0, sPython)
        import conversion
        conversion.markdownWorkbook(sSource, sPy)
        import zipfile
        with zipfile.ZipFile(sCs) as oCs, zipfile.ZipFile(sPy) as oPy:
            lsCs, lsPy = sorted(oCs.namelist()), sorted(oPy.namelist())
            if lsCs != lsPy: return "the Markdown workbooks differ in their parts: C# %s, Python %s" % (", ".join(lsCs), ", ".join(lsPy))
            for sPart in lsCs:
                if oCs.read(sPart) != oPy.read(sPart):
                    logLine("workbook part %s, C#: %s" % (sPart, oCs.read(sPart)[:2000]))
                    logLine("workbook part %s, Python: %s" % (sPart, oPy.read(sPart)[:2000]))
                    return "the Markdown workbooks differ in %s between C# and Python; the log has both" % sPart
            iSheets = len([s for s in lsCs if s.startswith("xl/worksheets/")])
    finally:
        shutil.rmtree(sDir, ignore_errors=True)
    oCache.record("markdown workbook twins", sPrint, [])
    sayLine("A Markdown workbook is the same in C# and Python: %d %s." % (iSheets, "sheet" if iSheets == 1 else "sheets"))
    return ""


# THE HOMERDEV DIALOG (1.66.0): exec\\HomerDev.exe, opened by Alt+Control+Shift+D after setup, compiled from
# HomerDev.cs and the kit's own classes -- the ones an app with a player and the local AI compiles, as DbDo does.
lsHomerDevAppClasses = ["Elevate", "Inix", "KeyMap", "KeyName", "Lbc", "Log", "Media", "MediaPlayer", "Mpv", "Ollama", "Paths", "Say", "Util", "Voice", "Web"]


def buildHomerDevApp():
    """Compile exec\\HomerDev.exe, when HomerDev.cs, the icon or the kit's C# code changed or the program is missing.
    Returns a problem or ""."""
    if os.name != "nt": return ""
    sSource = os.path.join(sScriptDir, "HomerDev.cs")
    if not os.path.isfile(sSource): return ""
    oCache = kitCache()
    # Its own classes, not the whole of exec\\CSharp (12 October 2026), so a change to a class it does not compile
    # leaves it alone.
    sPrint = oCache.fingerprint(["HomerDev.cs", "HomerDev.ico", "version.txt"] + ["exec/CSharp/" + sClass + ".cs" for sClass in lsHomerDevAppClasses])
    if oCache.isCurrent("HomerDev.exe", sPrint, ["exec/HomerDev.exe"]):
        unchangedLine("exec\\HomerDev.exe")
        return ""
    sCsc = findRoslyn()
    if sCsc == "": return "exec\\HomerDev.exe was not built: no Roslyn C# compiler; the C# samples install the Build Tools"
    lsRefs = []
    for sName in ("System.Speech.dll", "UIAutomationProvider.dll", "UIAutomationTypes.dll"):
        sPath = findReference(sName)
        if sPath == "": return "exec\\HomerDev.exe was not built: %s was not found" % sName
        lsRefs.append("/reference:" + sPath)
    for sName in ("System.dll", "System.Core.dll", "System.Data.dll", "System.Drawing.dll", "System.Windows.Forms.dll",
                  "System.Web.dll", "System.Web.Extensions.dll", "System.Net.Http.dll", "System.Xml.dll",
                  "System.IO.Compression.dll", "System.IO.Compression.FileSystem.dll", "Microsoft.VisualBasic.dll"):
        lsRefs.append("/reference:" + sName)
    # THE DIALOG KNOWS ITS VERSION (13 October 2026, from an audit): it was compiled without one, so its log began
    # "version=0.0.0.0" and a later line said 1.72.27. The kit's version.txt is compiled in, as every app's is, and is
    # part of the fingerprint above, so a new version builds the dialog again and the two can never disagree.
    sKitVersion = open(os.path.join(sScriptDir, "version.txt"), encoding="utf-8-sig").read().strip()
    sVersionCs = os.path.join(tempfile.gettempdir(), "HomerDevVersion.cs")
    with open(sVersionCs, "w", encoding="utf-8") as fVersion:
        fVersion.write('[assembly: System.Reflection.AssemblyVersion("%s.0")]\n[assembly: System.Reflection.AssemblyFileVersion("%s.0")]\n'
                       '[assembly: System.Reflection.AssemblyInformationalVersion("%s")]\n' % (sKitVersion, sKitVersion, sKitVersion))
    lsSources = [sSource, sVersionCs] + [os.path.join(sScriptDir, "exec", "CSharp", sClass + ".cs") for sClass in lsHomerDevAppClasses]
    for sPath in lsSources:
        if not os.path.isfile(sPath): return "exec\\HomerDev.exe was not built: %s is missing" % sPath
    sOut = os.path.join(sScriptDir, "exec", "HomerDev.exe")
    lsIcon = ["/win32icon:" + os.path.join(sScriptDir, "HomerDev.ico")] if os.path.isfile(os.path.join(sScriptDir, "HomerDev.ico")) else []
    iCode, sOutput = runCommand([sCsc, "/nologo", "/target:winexe", "/platform:x64", "/optimize+", "/out:" + sOut] + lsIcon + lsRefs + lsSources)
    if iCode != 0 or not os.path.isfile(sOut):
        return "exec\\HomerDev.exe did not compile; the log has the compiler's messages"
    oCache.record("HomerDev.exe", sPrint, ["exec/HomerDev.exe"])
    sayLine("Built exec\\HomerDev.exe, the HomerDev dialog.")
    return ""


def checkSqliteSame():
    """THE SAME SQLITE SCRIPT IN BOTH LANGUAGES (1.90.0). Conversion.cs and conversion.py each hold the SQLite
    engine's Python script, so a database converts the same way in a C# app and a Python app. Returns "" when
    the two are word for word the same, else the problem; the build fails on it, as on C# 5."""
    import re as reLocal
    sCs = open(os.path.join(sScriptDir, "exec", "CSharp", "Conversion.cs"), encoding="utf-8-sig").read()
    sPy = open(os.path.join(sScriptDir, "exec", "Python", "conversion.py"), encoding="utf-8-sig").read()
    # THE RECORDS SCRIPT TOO (1.93.0): every script both languages run is checked the same way.
    # THE MEDIA AND PDF SCRIPTS TOO (1.219.0); the media script lives in ConversionMedia.cs.
    sCs += open(os.path.join(sScriptDir, "exec", "CSharp", "ConversionMedia.cs"), encoding="utf-8-sig").read()
    for sName, sLabel in (("sSqliteScript", "SQLite"), ("sRecordsScript", "records"), ("sMediaScript", "media"), ("sPdfScript", "PDF")):
        oCs = reLocal.search(sName + r'\s*=\s*@"((?:[^"]|"")*)";', sCs)
        oPy = reLocal.search(sName + r" = r'''(.*?)'''", sPy, reLocal.S)
        if not oCs or not oPy: return "the %s script was not found in %s" % (sLabel, "Conversion.cs" if not oCs else "conversion.py")
        sOne = oCs.group(1).replace('""', '"').replace("\r\n", "\n")
        sTwo = oPy.group(1).replace("\r\n", "\n")
        if sOne != sTwo: return "the %s script differs between Conversion.cs and conversion.py; make them the same" % sLabel
        sayLine("The %s script is the same in Conversion.cs and conversion.py." % sLabel)
    # THE INIX FILTER (1.469.0): the Lua text in both languages is exec\\homerInix.lua, word for word.
    oCs = reLocal.search(r'sInixFilterLua\s*=\s*@"((?:[^"]|"")*)";', sCs)
    oPy = reLocal.search(r"sInixFilterLua = r'''(.*?)'''", sPy, reLocal.S)
    # A MISSING FILE IS A PROBLEM, NOT A CRASH (1.469.1): the first 1.469.1 build stopped on a traceback because the
    # delivery that brought homerInix.lua had not been unzipped.
    sLuaPath = os.path.join(sScriptDir, "exec", "homerInix.lua")
    if not os.path.isfile(sLuaPath): return "exec\\homerInix.lua is missing; unzip the HomerDev.zip that carries it into the kit"
    sFile = open(sLuaPath, encoding="utf-8-sig").read().replace("\r\n", "\n")
    if not oCs or not oPy: return "the inix filter was not found in %s" % ("Conversion.cs" if not oCs else "conversion.py")
    if oCs.group(1).replace('""', '"').replace("\r\n", "\n") != sFile or oPy.group(1).replace("\r\n", "\n") != sFile:
        return "the inix filter differs between exec\\homerInix.lua, Conversion.cs and conversion.py; make them the same"
    sayLine("The inix filter is the same in homerInix.lua, Conversion.cs and conversion.py.")
    return ""


def checkPythonNames():
    """EVERY NAME A KIT SCRIPT USES IS DEFINED (kit 1.459.0, 13 December 2026). An edit to recordWalk.py dropped the line
    that set nShare; the file still compiled, so the kit built and released, and the first unfilmed walk in DbDo's tidy
    stopped on a NameError with DbDo open and a dialog in front. Python's own symbol tables find such a name without
    running anything: a name a function reads as global that no line at the top of its file assigns, imports or
    defines, and that is not built in. Returns a problem or "".
    """
    import builtins, symtable
    lsFound = []
    lsPaths = sorted(glob.glob(os.path.join(sScriptDir, "scripts", "*.py")) + glob.glob(os.path.join(sScriptDir, "exec", "Python", "*.py")) + [os.path.join(sScriptDir, "build.py")])
    for sPath in lsPaths:
        try:
            sText = open(sPath, encoding="utf-8-sig", errors="replace").read()
            oTop = symtable.symtable(sText, sPath, "exec")
        except SyntaxError as oError:
            lsFound.append("%s does not compile: %s" % (os.path.relpath(sPath, sScriptDir), oError)); continue
        setTop = set(o.get_name() for o in oTop.get_symbols() if o.is_assigned() or o.is_imported() or o.is_namespace())
        lStack = [oTop]
        while lStack:
            oTable = lStack.pop()
            lStack.extend(oTable.get_children())
            for o in oTable.get_symbols():
                # A name declared global and assigned in some function counts as defined at the top.
                if o.is_declared_global() and o.is_assigned(): setTop.add(o.get_name())
        lStack = [oTop]
        while lStack:
            oTable = lStack.pop()
            lStack.extend(oTable.get_children())
            if oTable is oTop: continue
            for o in oTable.get_symbols():
                sName = o.get_name()
                if o.is_global() and o.is_referenced() and not o.is_assigned() and sName not in setTop and not hasattr(builtins, sName) and sName not in ("__file__", "__builtins__"):
                    lsFound.append("%s: %s uses %s, which nothing defines" % (os.path.relpath(sPath, sScriptDir), oTable.get_name(), sName))
    for sLine in lsFound: logLine("Python names: " + sLine)
    if lsFound: return "a kit script uses a name nothing defines, which stops it when that line runs: " + "; ".join(lsFound[:10])
    sayLine("Every name the kit's %d Python files use is defined." % len(lsPaths))
    return ""


def checkCSharp5():
    """THE KIT'S C# IS C# 5 (kit 1.87.3). DbDo, EdSharp and FileDir compile with the .NET Framework's own csc, which
    knows C# 5 only; the kit's build compiles with Roslyn, which accepts later syntax, so it cannot notice what that
    compiler rejects. ConversionPage.cs, moved from 2htm, broke FileDir's build on 20 October 2026 with out var and
    patterns. This scan of exec\\CSharp, comments and strings set aside, fails the build on any C# 6 or 7 form.
    Returns a problem or "".
    """
    dForms = {"out var": r"\bout var \w", "the discard out _": r"\bout _\b",
              "a pattern (is Type name)": r"\bis (?:[A-Z][\w<>, \[\]]*|bool|int|long|double|string|char|object) [a-z]\w*\)",
              "an expression-bodied member": r"\)\s*=>\s*[^{\s]", "string interpolation": r"\$\"",
              "the null-conditional ?.": r"\w\?\.\w", "nameof": r"\bnameof\(", "a throw expression": r"\?\?\s*throw\b"}
    lsFound = []
    for sPath in sorted(glob.glob(os.path.join(sScriptDir, "exec", "CSharp", "*.cs"))):
        sText = open(sPath, encoding="utf-8-sig", errors="replace").read()
        sText = re.sub(r"//[^\n]*", "", sText)
        sText = re.sub(r'@"(?:[^"]|"")*"|"(?:[^"\\\n]|\\.)*"', '""', sText)
        for sForm, sPattern in dForms.items():
            if re.search(sPattern, sText): lsFound.append("%s uses %s" % (os.path.basename(sPath), sForm))
    for sLine in lsFound: logLine("C# 5: " + sLine)
    if lsFound: return "the kit's C# is not all C# 5, which DbDo, EdSharp and FileDir compile with: " + "; ".join(lsFound)
    sayLine("The kit's C# is all C# 5, so every app's compiler accepts it.")
    return ""


def checkTemplateApp():
    """THE TEMPLATE IS PROVED BY USE (kit 1.85.1). newHomerApp makes a throwaway app in the temporary folder, and it
    is compiled exactly as a new app's build compiles it: its <App>.cs, a Version.cs like the build's, and the kit
    modules its build.cmd names, with the build template's references. BatCon was the first app made from the
    template in weeks, and each of its first builds found one more thing the template had wrong; this finds a
    template that does not compile before an app is made from it. Run when the template, newHomerApp or a module it
    names has changed. Returns a problem or "".
    """
    if os.name != "nt": return ""
    sTemplates = os.path.join(sScriptDir, "templates")
    sBuildTemplate = os.path.join(sTemplates, "build_APP_.cmd")
    if not os.path.isfile(os.path.join(sTemplates, "_APP_.cs")) or not os.path.isfile(sBuildTemplate): return ""
    oModules = re.search(r'set "homerModules=([^"\r\n]*)"', open(sBuildTemplate, encoding="utf-8", errors="replace").read())
    lsModules = oModules.group(1).split() if oModules else []
    oCache = kitCache()
    sPrint = oCache.fingerprint(["templates/_APP_.cs", "templates/build_APP_.cmd", "newHomerApp.py", "version.txt"]
                                + ["exec/CSharp/" + sModule + ".cs" for sModule in lsModules])
    if oCache.isCurrent("template app", sPrint, []):
        unchangedLine("the template app")
        return ""
    sCsc = findRoslyn()
    if sCsc == "": return "the template app was not compiled: no Roslyn C# compiler"
    sDir = tempfile.mkdtemp(prefix="HomerTemplateApp-")
    sApp = "SelfTestApp"
    sAppDir = os.path.join(sDir, sApp)
    iCode, sOutput = runCommand([sys.executable, os.path.join(sScriptDir, "newHomerApp.py"), sApp, sAppDir])
    sSource = os.path.join(sAppDir, sApp + ".cs")
    if iCode != 0 or not os.path.isfile(sSource):
        return "newHomerApp could not make the template app; the log has its output"
    sVersionCs = os.path.join(sAppDir, "Version.cs")
    with open(sVersionCs, "w", encoding="utf-8") as fVersion:
        fVersion.write('public static class BuildVersion\n{\n    public const string Version = "1.0.0";\n}\n')
    lsRefs = []
    for sName in ("System.Speech.dll", "UIAutomationProvider.dll", "UIAutomationTypes.dll"):
        sPath = findReference(sName)
        if sPath: lsRefs.append("/reference:" + sPath)
    for sName in ("System.dll", "System.Core.dll", "System.Data.dll", "System.Drawing.dll", "System.Windows.Forms.dll",
                  "System.Web.dll", "System.Web.Extensions.dll", "System.Net.Http.dll", "System.Xml.dll",
                  "System.IO.Compression.dll", "System.IO.Compression.FileSystem.dll", "Microsoft.VisualBasic.dll"):
        lsRefs.append("/reference:" + sName)
    lsSources = [sSource, sVersionCs] + [os.path.join(sScriptDir, "exec", "CSharp", sModule + ".cs") for sModule in lsModules]
    sOut = os.path.join(sAppDir, sApp + ".exe")
    iCode, sOutput = runCommand([sCsc, "/nologo", "/target:winexe", "/platform:x64", "/out:" + sOut] + lsRefs + lsSources)
    if iCode != 0 or not os.path.isfile(sOut):
        return "the template app did not compile: an app made by newHomerApp would not build; the log has the compiler's messages"
    oCache.record("template app", sPrint, [])
    sayLine("Made and compiled an app from the template, as newHomerApp makes them.")
    try: shutil.rmtree(sDir, ignore_errors=True)
    except Exception: pass
    return ""


def findIscc():
    """Inno Setup's compiler, installed with winget when missing, as every app's build does. "" when unavailable."""
    def look():
        for sBase in (os.environ.get("ProgramFiles(x86)", ""), os.environ.get("ProgramFiles", ""), os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs")):
            sPath = os.path.join(sBase, "Inno Setup 6", "ISCC.exe") if sBase else ""
            if sPath and os.path.isfile(sPath): return sPath
        return shutil.which("iscc") or ""
    sIscc = look()
    if sIscc: return sIscc
    sayLine("Installing Inno Setup, which builds HomerDev_setup.exe ...")
    runCommand(["winget", "install", "--id", "JRSoftware.InnoSetup", "--exact", "--silent", "--accept-source-agreements", "--accept-package-agreements"])
    return look()


def runKitScript(sName, lsArgs, iTimeout=3600):
    """Runs one of the kit's scripts with this Python: its console lines said AS THEY COME, its errors logged. Its exit code.

    AS THEY COME (1.375.0, 3 December 2026). The lines were collected and said when the script ended, so on 3 December
    the suite's tutorials, which take many minutes to speak, left the build silent for a quarter of an hour after "Published
    HomerSuite_setup.exe", and it seemed to have failed there. Each line is now said when the script writes it, and a
    script quiet for a minute is named, with how long it has run, so a long step is never mistaken for a hung one."""
    import threading, time as _time
    try:
        oProcess = subprocess.Popen([sys.executable, "-u", os.path.join(sScriptDir, "scripts", sName)] + lsArgs, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    except Exception as oError:
        sayLine("%s could not run: %s" % (sName, oError))
        return 1
    lsErrors, dLast = [], {"n": _time.time()}
    def readErrors():
        for sLine in oProcess.stderr: lsErrors.append(sLine.rstrip())
    def readOutput():
        for sLine in oProcess.stdout:
            dLast["n"] = _time.time()
            if sLine.strip(): sayLine(sLine.rstrip())
    lThreads = [threading.Thread(target=readErrors, daemon=True), threading.Thread(target=readOutput, daemon=True)]
    for oThread in lThreads: oThread.start()
    nStart = _time.time()
    while oProcess.poll() is None:
        _time.sleep(1)
        if _time.time() - dLast["n"] >= 60:
            iMinutes = int((_time.time() - nStart) // 60)
            sayLine("%s is still working, %d minute%s so far." % (os.path.splitext(sName)[0], iMinutes, "" if iMinutes == 1 else "s"))
            dLast["n"] = _time.time()
        if _time.time() - nStart > iTimeout:
            oProcess.kill()
            sayLine("%s ran longer than %d minutes and was stopped; its log says how far it got." % (sName, iTimeout // 60))
            break
    for oThread in lThreads: oThread.join(10)
    for sLine in lsErrors:
        if sLine.strip(): logLine("%s stderr: %s" % (sName, sLine))
    iCode = oProcess.wait()
    logLine("%s exit %d" % (sName, iCode))
    return iCode


def setupRunning():
    """True when a HomerDev_setup process -- the setup program or the .tmp it unpacks and runs -- is running (1.469.0)."""
    if os.name != "nt": return False
    try:
        sList = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=30).stdout
    except Exception as oError:
        logLine("tasklist failed: %s" % oError)
        return False
    lsFound = sorted(set(m.group(1) for m in re.finditer(r'^"(HomerDev_setup[^"]*)"', sList, re.I | re.M)))
    logLine("setup processes running: %s" % (", ".join(lsFound) or "none"))
    return bool(lsFound)


def buildHomerDevSetup():
    """Compile HomerDev_setup.exe at the top of the kit, when anything it ships or the script itself changed, or the
    setup program is missing. It is built last, since it ships everything the build made. Returns a problem or ""."""
    if os.name != "nt": return ""
    sScript = os.path.join(sScriptDir, "HomerDev_setup.iss")
    if not os.path.isfile(sScript): return ""
    oCache = kitCache()
    # NOT WORK OR RESULTS (1.370.0): HomerSuite_setup.exe and HomerReport are made there by this build, and setup ships neither.
    lsInputs = [s for s in sorted(os.listdir(sScriptDir)) if s.lower() not in ("homerdev_setup.exe", "homerdev_setup.building.exe", "build_release.bat", "logs", "notes", ".git", "work", "results")]
    sPrint = oCache.fingerprint(lsInputs)
    if oCache.isCurrent("HomerDev_setup.exe", sPrint, ["HomerDev_setup.exe"]):
        unchangedLine("HomerDev_setup.exe")
        return ""
    sIscc = findIscc()
    if sIscc == "": return "HomerDev_setup.exe was not built: Inno Setup could not be installed"
    # STAGED, AND ERROR 110 RETRIED (1.66.1, from an audit): Inno removes its output before writing, so a failure left
    # no setup program. It writes HomerDev_setup.building.exe, which replaces HomerDev_setup.exe only when complete;
    # "EndUpdateResource" (error 110, a file held by another program while Inno writes into it) is tried again, at
    # most twice, ten seconds apart. Any other failure stops at once, and the last setup program is kept.
    sBuilding = os.path.join(sScriptDir, "HomerDev_setup.building.exe")
    # SAY SO BEFORE A QUIET WAIT (1.77.2): Inno Setup runs with /Q and packs the whole kit, voices and tutorial
    # audio included, so the console said nothing for minutes after "Built exec\\HomerDev.exe" and looked stuck.
    sayLine("Building HomerDev_setup.exe, which packs the whole kit; this is quiet and takes a few minutes. "
            "An app's build can start now: the kit's code, conversions and tutorials are done.")
    for iTry in range(1, 4):
        if os.path.exists(sBuilding): os.remove(sBuilding)
        iCode, sOutput = runCommand([sIscc, "/Q", "/DHomerDev=" + sScriptDir, "/FHomerDev_setup.building", sScript])
        logLine("ISCC attempt %d exit %d" % (iTry, iCode))
        if iCode == 0 or "EndUpdateResource" not in (sOutput or "") or iTry == 3: break
        sayLine("Inno Setup could not finish writing the setup program, error 110; trying again in ten seconds.")
        time.sleep(10)
    if iCode != 0 or not os.path.isfile(sBuilding):
        if os.path.exists(sBuilding): os.remove(sBuilding)
        return "HomerDev_setup.exe did not compile; the log has Inno Setup's messages, and the last one is kept"
    # A HELD SETUP PROGRAM IS WAITED FOR (1.264.1, 19 November 2026): the swap failed with "Access is denied" once,
    # after a good compile, because another program -- most likely the virus scanner reading the new file, or an open
    # Properties window on the old one -- held HomerDev_setup.exe. The swap is now tried six times, five seconds apart,
    # each try logged; if the file is still held, the new program is kept beside it and the message names both.
    # SETUP ITSELF RUNNING IS WAITED OUT (1.469.0, 13 December 2026): the 1.469.0 build failed when the old
    # HomerDev_setup.exe was started at 14:38 while Inno Setup compiled the new one; Setup holds its own file until it
    # closes, so thirty seconds could not be enough. When a HomerDev_setup process is running, the wait goes on for
    # up to ten minutes, saying so each minute, and the build carries on once Setup is finished or cancelled.
    sSetup = os.path.join(sScriptDir, "HomerDev_setup.exe")
    iSwap, iLastMinute = 0, -1
    oStart = time.time()
    while True:
        iSwap += 1
        try:
            os.replace(sBuilding, sSetup)
            logLine("HomerDev_setup.exe swapped in on try %d" % iSwap)
            break
        except PermissionError as oError:
            logLine("HomerDev_setup.exe swap try %d refused: %s" % (iSwap, oError))
            bSetupOpen = setupRunning()
            nWaited = time.time() - oStart
            if (not bSetupOpen and iSwap >= 6) or nWaited >= 600:
                return ("HomerDev_setup.exe is held by " + ("Setup, which is still open" if bSetupOpen else "another program")
                        + ", so the new one waits beside it as HomerDev_setup.building.exe; close it and build again")
            if bSetupOpen:
                iMinute = int(nWaited // 60)
                if iMinute != iLastMinute:
                    sayLine("HomerDev Setup is open and holds HomerDev_setup.exe; finish or cancel it, and the build carries on (waiting up to ten minutes).")
                    iLastMinute = iMinute
            elif iSwap == 1: sayLine("HomerDev_setup.exe is in use by another program; waiting up to thirty seconds for it to be let go.")
            time.sleep(5)
    oCache.record("HomerDev_setup.exe", oCache.fingerprint(lsInputs), ["HomerDev_setup.exe"])
    sayLine("Built HomerDev_setup.exe, which installs the kit to Program Files.")
    return ""


# THE KIT'S DOCUMENTS A SKILL CARRIES (1.43.24). A skill uploaded to claude.ai
# cannot read C:\\HomerDev, so it carries its own references; copying these from
# help at every build keeps one source of truth -- the kit's own documents --
# instead of hand copies that drift. The copies are named in LocalFiles.txt:
# git carries the originals, and a build makes the copies again.
dSkillDocuments = {
    "homer-installer": ["help/FinishPage.md"],
    "homer-screen-reader": ["help/CamelType_JAWSScript.md"],
    "homer-tutorial": ["help/Tutorials.md"],
    "homer-code": ["help/CamelType.md", "help/CamelType_CSharp.md", "help/CamelType_CSharp_Reference.md",
                   "help/CamelType_JAWSScript.md", "help/CamelType_JavaScript.md", "help/CamelType_PowerShell.md",
                   "help/CamelType_Python.md", "help/CamelType_VBScript.md", "help/Logging.md"],
}


# PARTS OF A KIT DOCUMENT A SKILL CARRIES (1.43.27). HomerDev.md is two
# thousand lines; a skill needs a few of its chapters. Each entry names the
# document, its chapters (## headings) to take, in the order given, and the
# reference file they make, which opens with a contents list, as Anthropic's
# guidance asks of any reference over a hundred lines.
lSkillSections = [
    ("homer-ui", "help/HomerDev.md",
     ["Lbc: building a dialog", "Keys and key names", "Direct speech across screen readers",
      "Three kinds of Homer app"],
     "ui-guide.md", "The Homer interface, from HomerDev.md"),
]


def extractSkillSections():
    """Write each skill's reference made of chapters of a kit document. Returns
    the number written."""
    import re
    iWritten = 0
    for sSkill, sDocument, lsChapters, sTarget, sTitle in lSkillSections:
        sSkillDir = os.path.join(sScriptDir, ".claude", "skills", sSkill)
        sSource = os.path.join(sScriptDir, sDocument.replace("/", os.sep))
        if not (os.path.isdir(sSkillDir) and os.path.isfile(sSource)):
            logLine("ERROR skill section source missing skill=%s document=%s" % (sSkill, sDocument))
            continue
        sText = open(sSource, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
        dChapters = {}
        # A chapter is an H2 (1.43.39): the kit's documents have one H1, their
        # title, as every Homer document does.
        for oMatch in re.finditer(r"(?ms)^## (.+?)\n(.*?)(?=^## |\Z)", sText):
            dChapters[oMatch.group(1).strip()] = oMatch.group(2)
        lsOut = ["# " + sTitle, "", "Copied by the kit's build from %s; edit that, not this." % sDocument, "",
                 "## Contents", ""]
        lsOut += ["- " + s for s in lsChapters if s in dChapters]
        lsOut.append("")
        for sChapter in lsChapters:
            if sChapter not in dChapters:
                logLine("ERROR skill section missing skill=%s chapter=%s" % (sSkill, logValue(sChapter)))
                continue
            # A chapter stays a ## section, its own headings as they are.
            sBody = dChapters[sChapter]
            lsOut += ["## " + sChapter, sBody.rstrip("\n"), ""]
        sPath = os.path.join(sSkillDir, "references", sTarget)
        os.makedirs(os.path.dirname(sPath), exist_ok=True)
        open(sPath, "wb").write(("\ufeff" + "\r\n".join("\n".join(lsOut).split("\n")) + "\r\n").encode("utf-8"))
        logLine("skill sections written skill=%s file=%s chapters=%d" % (sSkill, sTarget, len(lsChapters)))
        iWritten += 1
    return iWritten


def copySkillDocuments():
    """Copy each skill's kit documents into its references folder. Returns
    the number copied."""
    import shutil
    iCopied = 0
    for sSkill, lsDocuments in sorted(dSkillDocuments.items()):
        sReferences = os.path.join(sScriptDir, ".claude", "skills", sSkill, "references")
        if not os.path.isdir(os.path.dirname(sReferences)): continue
        os.makedirs(sReferences, exist_ok=True)
        for sDocument in lsDocuments:
            sSource = os.path.join(sScriptDir, sDocument.replace("/", os.sep))
            if not os.path.isfile(sSource):
                logLine("ERROR skill document missing skill=%s document=%s" % (sSkill, sDocument))
                continue
            shutil.copyfile(sSource, os.path.join(sReferences, os.path.basename(sSource)))
            logLine("skill document copied skill=%s document=%s" % (sSkill, sDocument))
            iCopied += 1
    return iCopied


def findStaleAppBuilds():
    """Name the apps beside the kit whose build script still looks for the
    kit's old layout (1.43.32).

    The kit's libraries moved into exec\\CSharp and exec\\Python on 28 September
    2026. An app's build script is its own copy, updated only when its newest
    <App>.zip is unzipped; until then it stops with "no kit found", and on 28
    September urlFido's did so twice after its new build script had been
    delivered. So the kit's build looks at each folder beside it for a
    build.cmd (or an older build<App>.cmd) that still names the old paths,
    and says which to unzip.
    Returns the names found."""
    import glob
    lsStale = []
    sParent = os.path.dirname(sScriptDir)
    for sBuild in sorted(glob.glob(os.path.join(sParent, "*", "build*.cmd")), key=str.lower):
        sFolder = os.path.basename(os.path.dirname(sBuild))
        if os.path.normcase(os.path.dirname(sBuild)) == os.path.normcase(sScriptDir): continue
        if os.path.basename(sBuild).lower() not in ("build.cmd", ("build" + sFolder + ".cmd").lower()): continue
        try:
            sText = open(sBuild, "rb").read().decode("utf-8", "replace")
        except Exception:
            continue
        # Any kit path not under exec: HomerView's looked for CSharp\\Inix.cs,
        # not Lbc.cs, and the first version of this test missed it.
        bOld = bool(re.search(r"(?<!exec)\\CSharp\\\w+\.cs", sText) or
                    re.search(r"(?<!exec)\\homer\\\w+\.py", sText))
        # ONLY A PROJECT UNDER GIT IS AN APP (1.43.35). On 28 September the scan
        # named C:\\Jobrise, a folder left from a name considered and rejected
        # for what became JobTrail -- not an app at all -- and it was reported
        # as one. A folder without .git is named as a possible leftover instead.
        if bOld and not os.path.isdir(os.path.join(os.path.dirname(sBuild), ".git")):
            logLine("WARN: folder with a stale build script is not a git repository, possibly a leftover folder=%s"
                    % logValue(os.path.dirname(sBuild)))
            sayLine("NOTE: %s holds a build script but is not a git repository, so it is not counted as an app. "
                    "If it is left over, delete it." % os.path.dirname(sBuild))
            continue
        if bOld:
            lsStale.append(sFolder)
            logLine("WARN: app build script looks for the old kit layout app=%s script=%s" % (sFolder, logValue(sBuild)))
    if lsStale:
        sayLine("WARNING: %s still look%s for the kit's old layout and will stop with \"no kit found\". "
                "Unzip each app's newest zip into its folder, or run updateAppBuilds here to update the paths."
                % (", ".join(lsStale), "s" if len(lsStale) == 1 else ""))
    return lsStale


def removeSkillHtm():
    """Delete the .htm copies earlier builds wrote beside skill files (1.43.30).
    Returns the number removed."""
    iRemoved = 0
    sSkills = os.path.join(sScriptDir, ".claude", "skills")
    if not os.path.isdir(sSkills): return 0
    for sName in os.listdir(sSkills):
        sFolder = os.path.join(sSkills, sName)
        if not os.path.isdir(sFolder): continue
        for sDir, lsDirs, lsFiles in os.walk(sFolder):
            for sFile in lsFiles:
                if not sFile.lower().endswith(".htm"): continue
                try:
                    os.remove(os.path.join(sDir, sFile))
                    logLine("removed generated skill htm file=%s" % logValue(os.path.join(sDir, sFile)))
                    iRemoved += 1
                except Exception as oError:
                    logLine("ERROR could not remove file=%s message=%s" % (logValue(os.path.join(sDir, sFile)), logValue(str(oError))))
    return iRemoved


def packSkills():
    """Pack each skill into exec\\skills\\<name>.zip, ready to upload.

    THE SKILLS LIVE IN .claude\\skills\\<name>\\ (1.43.22), where Claude Code
    finds a project's skills by itself when it works in C:\\HomerDev -- only
    there, one folder deep -- and where the folder name, starting with a dot,
    shares its first letter with no other folder at the top of the kit. Each is
    in the shape Claude reads: SKILL.md at the top, references\\ to read before
    acting, scripts\\ with a .cmd beside every script. claude.ai takes a skill
    as a zip holding that one folder, so the build makes one per skill.
    Returns the number packed."""
    sSkills = os.path.join(sScriptDir, ".claude", "skills")
    sOut = os.path.join(sScriptDir, "exec", "skills")
    if not os.path.isdir(sSkills): return 0
    os.makedirs(sOut, exist_ok=True)
    iPacked = 0
    for sName in sorted(os.listdir(sSkills)):
        sFolder = os.path.join(sSkills, sName)
        if not os.path.isfile(os.path.join(sFolder, "SKILL.md")): continue
        sZip = os.path.join(sOut, sName + ".zip")
        # ONE WAY TO PACK A SKILL (26 November 2026): scripts\skillsPage.py packs the same zips for the Homer Skills
        # page, with fixed dates so the same skill gives the same bytes; the build uses it rather than a second packer.
        sys.path.insert(0, os.path.join(sScriptDir, "scripts"))
        import skillsPage
        skillsPage.packSkill(sSkills, sName, sZip)
        logLine("skill packed name=%s zip=%s" % (sName, logValue(sZip)))
        iPacked += 1
    return iPacked


def removeStaleBinCopies():
    """Kit tools once copied into C:\\bin go stale there and run in place of an
    app's own; on 25 Sep 2026 a push and a release ran from such copies. Only
    files bearing a kit tool's name are touched, and each removal is logged."""
    sBin = "C:\\bin"
    if not os.path.isdir(sBin): return True
    lsNames = ["checkHomerApp.cmd", "checkHomerApp.py", "cleanDir.cmd", "cleanDir.py", "gitPush.cmd",
               "gitRelease.cmd", "gitUnpushed.cmd", "gitUnpushed.py", "homerPolicy.py", "homerTidy.cmd",
               "homerTidy.py", "installTools.cmd", "sayTutorial.cmd", "sayTutorial.py", "tagRelease.cmd",
               "tagRelease.ps1", "tidyRepo.cmd", "tidyRepo.py"]
    lsGone = []
    for sName in lsNames:
        sPath = os.path.join(sBin, sName)
        if not os.path.isfile(sPath): continue
        try:
            os.remove(sPath)
            lsGone.append(sName)
            logLine("REMOVED FROM C:\\bin: %s (every app carries its own copy in scripts)" % sName)
        except Exception as oError:
            logLine("COULD NOT REMOVE %s: %s" % (sPath, oError))
            sayLine("C:\\bin\\%s could not be removed: %s" % (sName, oError))
    if lsGone:
        sayLine("Removed from C:\\bin: " + ", ".join(lsGone) + ". Every app carries its own copy in scripts.")
    return True


def buildTutorials():
    """Fetch the shared voices and speak the kit's own tutorials.

    THE KIT'S BUILD IS THE ONE THING THAT DOWNLOADS THE VOICES (25 Sep 2026).
    They live in exec, shared by every Homer app's build, so this is where
    they are fetched -- once -- with -fetch, which an app's build never passes.
    Then any kit tutorial without audio is spoken. The tool logs to
    logs\\HomerDev-tutorials-<stamp>.log; only the outcome is repeated here.
    """
    sTool = os.path.join(sScriptDir, "scripts", "buildTutorials.cmd")
    if not os.path.isfile(sTool):
        logLine("no scripts/buildTutorials.cmd; voices not fetched")
        return False
    # THE TOOL'S OWN LINES REACH THE SCREEN. It names each tutorial as it
    # starts and finishes, and the minutes between are speaking, not a
    # download; capturing them left seven silent minutes on 25 Sep 2026. It
    # keeps its own log in logs, so only the exit code is recorded here.
    sayLine("Fetching any voices not yet in exec, and speaking any tutorial without audio ...")
    logLine("RUN: %s -fetch -build (output on the console; its log is in logs)" % sTool)
    try:
        iCode = subprocess.call(["cmd.exe", "/c", sTool, "-fetch", "-build"])
    except Exception as oError:
        logLine("RUN FAILED: %s" % oError)
        iCode = 1
    logLine("EXIT: %d" % iCode)
    if iCode == 0:
        sayLine("Voices are in exec; tutorials are spoken.")
    else:
        sayLine("The voices or tutorials could not be completed; the tutorials log in logs says why.")
    return iCode == 0


# THE SCRIPTS WERE RENAMED ON 26 SEPTEMBER 2026, to names a person can type.
# The prefixes said nothing the folder did not: every script here is Homer's,
# and git is how push and release work, not what they are. So homerTidy is
# tidy, gitPush is push, tagRelease is release. homerInstall is installCommon
# rather than install, because it is called by other install scripts and never
# run, and a bare install.cmd in a scripts folder looks like something to run.
#
# RENAMED IN PLACE, NOT SHIPPED UNDER THE NEW NAME. The kit on a working
# machine can be newer than any archive of it -- on 26 September the machine
# was at 1.41.3 and the GitHub archive at 1.41.0 -- and tagRelease is not in
# git at all, by standing rule. Shipping renamed copies would have replaced the
# newer content with the older and then deleted the newer original. So each
# file is renamed where it lies, keeping whatever it holds, and the old names
# are rewritten in the kit's own text files. Both steps do nothing on a second
# run, so this can stay in the build indefinitely.
lRenamedScripts = [
    ("checkHomerApp.cmd", "check.cmd"), ("checkHomerApp.py", "check.py"),
    ("gitPush.cmd", "push.cmd"),
    ("gitUnpushed.cmd", "unpushed.cmd"), ("gitUnpushed.py", "unpushed.py"),
    ("homerFinish.cmd", "finish.cmd"),
    ("homerInstall.cmd", "installCommon.cmd"),
    ("homerTidy.cmd", "tidy.cmd"), ("homerTidy.py", "tidy.py"),
    ("tagRelease.cmd", "release.cmd"), ("tagRelease.ps1", "release.ps1"),
]

# The same renames as words, for rewriting references. A name is replaced only
# as a whole word, so tagRelease_README, which names a file of the separate
# tagRelease project, is left alone.
lRenamedWords = [
    ("checkHomerApp", "check"), ("gitUnpushed", "unpushed"), ("gitPush", "push"),
    ("homerFinish", "finish"), ("homerInstall", "installCommon"),
    ("homerTidy", "tidy"), ("tagRelease", "release"),
]

# Files whose old names are history, not instructions: a dated record says
# what was true that day, and the briefing names the old scripts on purpose so
# a reader can recognise them in an old log. This file is here too -- it holds
# the old names as data.
lsKeepOldNames = ["build.py", "History.md", "History.htm",
                    "HomerDev_update.md", "HomerDev_update.htm"]
sKeepOldPrefixes = ("Kit-Findings-", "Rulings-")

lsRewriteExtensions = (".bat", ".cmd", ".cs", ".htm", ".inix", ".iss", ".jss", ".md",
                         ".ps1", ".py", ".txt", ".gitignore")


def renameScripts():
    """Rename the kit's scripts in place and rewrite their old names.

    A file is renamed only when its new name is not already taken; when both
    exist, the new one is the kit's and the old one is removed. Text files are
    rewritten only where an old name appears, and keep their own byte order
    mark and line endings, so a file with nothing to change is not touched.
    """
    sScripts = os.path.join(sScriptDir, "scripts")
    iRenamed = iRemoved = iRewritten = 0
    for sOld, sNew in lRenamedScripts:
        sOldPath = os.path.join(sScripts, sOld)
        sNewPath = os.path.join(sScripts, sNew)
        if not os.path.isfile(sOldPath): continue
        try:
            if os.path.isfile(sNewPath):
                os.remove(sOldPath)
                iRemoved += 1
                logLine("RENAMED EARLIER: scripts/%s is scripts/%s; removed the old copy" % (sOld, sNew))
            else:
                os.rename(sOldPath, sNewPath)
                iRenamed += 1
                logLine("RENAMED: scripts/%s to scripts/%s, keeping its content" % (sOld, sNew))
        except Exception as oError:
            logLine("COULD NOT RENAME scripts/%s: %s" % (sOld, oError))

    # LOGS FROM THEIR OLD PLACES GO INTO logs (1.65.27). checkHomerDev, releaseHomerDev and uiCheck wrote beside
    # themselves before 1.65.26 and 1.65.27; a log is evidence, so it is moved, not deleted, each move logged.
    import shutil
    sLogs = os.path.join(sScriptDir, "logs")
    lsOldLogs = [os.path.join(sScriptDir, s) for s in ("checkHomerDev.log", "releaseHomerDev.log")]
    lsOldLogs += [os.path.join(sScripts, "uiCheck.log")]
    lsOldLogs += [os.path.join(sScriptDir, s) for s in os.listdir(sScriptDir) if s.lower().startswith("evidence-kit-") and s.lower().endswith(".md")]
    # The samples logged in Templates\\samples\\logs until 1.65.31; those logs join the kit's, under their own names.
    sSampleLogs = os.path.join(sScriptDir, "templates", "samples", "logs")
    if os.path.isdir(sSampleLogs):
        for sName in sorted(os.listdir(sSampleLogs)):
            sFrom = os.path.join(sSampleLogs, sName)
            if not os.path.isfile(sFrom): continue
            try:
                os.makedirs(sLogs, exist_ok=True)
                sTo = os.path.join(sLogs, sName)
                if os.path.exists(sTo): sTo = os.path.join(sLogs, os.path.splitext(sName)[0] + "-moved" + os.path.splitext(sName)[1])
                shutil.move(sFrom, sTo); iRemoved += 1
                logLine("MOVED OLD LOG: Templates/samples/logs/%s into logs" % sName)
            except Exception as oError:
                logLine("COULD NOT MOVE Templates/samples/logs/%s: %s" % (sName, oError))
        try:
            os.rmdir(sSampleLogs); logLine("REMOVED: Templates/samples/logs, now empty")
        except OSError as oError:
            logLine("templates/samples/logs kept: %s" % oError)
    for sOldLog in lsOldLogs:
        if not os.path.isfile(sOldLog): continue
        try:
            os.makedirs(sLogs, exist_ok=True)
            sStamp = datetime.datetime.fromtimestamp(os.path.getmtime(sOldLog)).strftime("%Y%m%d-%H%M%S")
            sBase = os.path.basename(sOldLog)
            sNewName = sBase if sBase.lower().startswith("evidence-") else "HomerDev-%s-%s.log" % (os.path.splitext(sBase)[0], sStamp)
            shutil.move(sOldLog, os.path.join(sLogs, "HomerDev-" + sNewName if sBase.lower().startswith("evidence-") else sNewName))
            iRemoved += 1
            logLine("MOVED OLD LOG: %s into logs" % os.path.relpath(sOldLog, sScriptDir))
        except Exception as oError:
            logLine("COULD NOT MOVE %s: %s" % (sOldLog, oError))

    # Reports check used to write beside itself. It writes them in logs now,
    # and the ones left here were committed by accident.
    if os.path.isdir(sScripts):
        for sName in os.listdir(sScripts):
            if sName.lower().startswith(sEvidencePrefix):
                try:
                    os.remove(os.path.join(sScripts, sName))
                    iRemoved += 1
                    logLine("REMOVED STRAY REPORT: scripts/%s" % sName)
                except Exception as oError:
                    logLine("COULD NOT REMOVE scripts/%s: %s" % (sName, oError))

    # A digit may come before a name: %~dp0homerTidy.cmd is how a script calls
    # its neighbour, and the 0 of %~dp0 kept every such call from being
    # rewritten until 1.43.8 -- tidy.cmd went on running homerTidy.py, push
    # skipped the whitelist, and check ran a file that was no longer there.
    lPatterns = [(re.compile(r"(?<![A-Za-z_])%s(?![A-Za-z0-9_])" % re.escape(sOld)), sNew)
                 for sOld, sNew in lRenamedWords]
    for sRoot, lsDirs, lsFiles in os.walk(sScriptDir):
        # NOT .claude (1.43.30): a skill that names the old script names does
        # so on purpose -- homer-build-release's failures.md lists them as what
        # an old build script calls -- and rewriting them there emptied the
        # sentence of its meaning.
        lsDirs[:] = [s for s in lsDirs if s.lower() not in lsSkipFolders and s.lower() not in ("logs", ".claude")]
        for sName in lsFiles:
            if sName in lsKeepOldNames or sName.startswith(sKeepOldPrefixes): continue
            if not sName.lower().endswith(lsRewriteExtensions) and sName != ".gitignore": continue
            sPath = os.path.join(sRoot, sName)
            try:
                yRaw = open(sPath, "rb").read()
            except Exception:
                continue
            bBom = yRaw.startswith(b"\xef\xbb\xbf")
            try:
                sText = yRaw[3:].decode("utf-8") if bBom else yRaw.decode("utf-8")
            except UnicodeDecodeError:
                continue
            # LINE BY LINE, SO THE RETIRED LIST KEEPS ITS OLD NAMES. That list
            # exists to name the old scripts, and rewriting it turned them into
            # the new names -- which an app would then delete. A second run
            # caught it: it should change nothing, and it changed that line.
            lsLines = sText.split("\n")
            for iLine, sLine in enumerate(lsLines):
                if "for %%F in (cleanDir.cmd" in sLine: continue
                # The Python template's retired list is a variable, not a loop
                # (1.43.1): rewritten by 1.43.0's first run, it named check,
                # push, tidy and release as retired, and an app built from it
                # would have deleted the tools it had just refreshed.
                if "retiredTools=" in sLine: continue
                for oPattern, sNew in lPatterns:
                    sLine = oPattern.sub(sNew, sLine)
                lsLines[iLine] = sLine
            sNewText = "\n".join(lsLines)
            if sNewText == sText: continue
            yOut = (b"\xef\xbb\xbf" if bBom else b"") + sNewText.encode("utf-8")
            try:
                open(sPath, "wb").write(yOut)
                iRewritten += 1
                logLine("REWROTE old script names in %s" % os.path.relpath(sPath, sScriptDir))
            except Exception as oError:
                logLine("COULD NOT REWRITE %s: %s" % (sPath, oError))

    # Apps delete what the template lists as retired, so the old names join
    # that list: an app that carried homerTidy loses it on its next build
    # instead of keeping a copy that no longer refreshes.
    sTemplate = os.path.join(sScriptDir, "templates", "build_APP_.cmd")
    if os.path.isfile(sTemplate):
        yRaw = open(sTemplate, "rb").read()
        sText = yRaw.decode("utf-8", errors="replace")
        sLoop = "for %%F in (cleanDir.cmd "
        iAt = sText.find(sLoop)
        if iAt >= 0:
            iEnd = sText.find(")", iAt)
            sList = sText[iAt + len("for %%F in ("):iEnd]
            lsHave = sList.split()
            lsAdd = [sOld for sOld, sNew in lRenamedScripts if sOld not in lsHave]
            if lsAdd:
                sText = sText[:iAt] + "for %%F in (" + " ".join(lsHave + lsAdd) + sText[iEnd:]
                open(sTemplate, "wb").write(sText.encode("utf-8"))
                logLine("ADDED to the template's retired list: %s" % " ".join(lsAdd))
        elif "retiredTools=" in sText:
            # 1.43.2: the C# template names its retired scripts in a
            # retiredTools= variable, as the Python one does, and already
            # lists every renamed name.
            pass
        else:
            logLine("NOTE: the template's retired-scripts loop was not found, so the old names were not added to it")

    # AND THE KIT'S HISTORY SAYS SO, ONCE. History.md is not shipped with this
    # change, because the copy on a working machine may be newer than the
    # archive; the entry is added in place, under the first heading, and a
    # second run finds it and adds nothing.
    sHistory = os.path.join(sScriptDir, "help", "History.md")
    sMarker = "# 1.42.0 -- 26 September 2026"
    if os.path.isfile(sHistory):
        yRaw = open(sHistory, "rb").read()
        bBom = yRaw.startswith(b"\xef\xbb\xbf")
        sText = (yRaw[3:] if bBom else yRaw).decode("utf-8", errors="replace")
        if sMarker not in sText:
            sEntry = (sMarker + "\r\n\r\n"
                "The scripts have shorter names: tidy (was homerTidy), push (gitPush),\r\n"
                "unpushed (gitUnpushed), release (tagRelease), check (checkHomerApp),\r\n"
                "finish (homerFinish) and installCommon (homerInstall). buildHomerDev\r\n"
                "renames them in place, keeping their content, rewrites the old names\r\n"
                "in the kit's files, and adds them to the template's retired list so each\r\n"
                "app's build removes its old copies. Each app's own build script names\r\n"
                "the new ones and needs kit 1.42.0. The renaming and retiring now run\r\n"
                "whether or not pandoc is present. help\\HomerDev_update.md now holds\r\n"
                "everything HomerView's migration taught, as rules.\r\n\r\n")
            iAt = sText.find("\n# ", sText.find("# History"))
            if iAt >= 0:
                sText = sText[:iAt + 1] + sEntry + sText[iAt + 1:]
                open(sHistory, "wb").write((b"\xef\xbb\xbf" if bBom else b"") + sText.encode("utf-8"))
                iRewritten += 1
                logLine("ADDED the 1.42.0 entry to help/History.md")

    if iRenamed or iRemoved or iRewritten:
        sayLine("Renamed %d script%s, removed %d old file%s, rewrote names in %d file%s." %
                (iRenamed, "" if iRenamed == 1 else "s", iRemoved, "" if iRemoved == 1 else "s",
                 iRewritten, "" if iRewritten == 1 else "s"))
    return iRenamed + iRemoved + iRewritten


# PATCHES MADE IN PLACE, for the same reason the renaming is: the kit's
# scripts on a working machine can be newer than any archive, and release.ps1
# is not in git at all. Each patch finds ONE exact line, inserts after or in
# place of it, and marks what it did, so a second run sees the mark and does
# nothing. A line not found is logged, never guessed at.
#
# QUIET PROBES (1.42.1). release asks git whether a tag exists and gh whether
# a release exists. The normal answer is "no", which both print to stderr, and
# Windows PowerShell 5.1 records that as a red NativeCommandError in the
# transcript even with 2>$null -- so a clean release showed two error blocks.
# Silencing the error stream around the probe keeps the exit code, which is
# what the script reads.
#
# ORIGIN FOLLOWS A MOVE (1.42.1). GitHub answered every push with "This
# repository moved. Please use the new location" -- the remote said
# JamalMazrui and the account is jamalmazrui. A redirect works until it does
# not. push now reads that message from its own log and points origin at the
# new location, once; after that GitHub has nothing to say.
# The 1.42.1 QUIET PROBE patch to release.ps1 is gone (1.43.14): release.ps1
# has asked its questions through System.Diagnostics.Process since 1.43.8, so
# the line the patch looked for no longer exists, and every kit build logged
# that it could not apply it.
lPatches = [
    # AFTER THE FAILURE CHECK, NOT AFTER THE PUSH. The line after `git push`
    # is `if errorlevel 1`, and anything run between them resets errorlevel:
    # the first version of this patch sat there and would have reported every
    # failed push as a success. The anchor is the end of that check, in the
    # words the renaming has just written ("push finished").
    ("scripts/push.cmd", "ORIGIN FOLLOWS A MOVE (1.42.1)",
     ')\r\ngit status --short --branch\r\n>> "%log%" echo push finished',
     ')\r\n'
     'rem ORIGIN FOLLOWS A MOVE (1.42.1): when GitHub says the repository moved,\r\n'
     'rem point origin at the new location once, so it stops saying so. Placed\r\n'
     'rem after the push failure check, which must see git push\'s own errorlevel.\r\n'
     'powershell -NoProfile -Command "$l = @(Get-Content -LiteralPath \'%log%\'); for ($i = 0; $i -lt $l.Count - 1; $i++) { if ($l[$i] -match \'This repository moved\') { $u = ($l[$i + 1] -replace \'^remote:\\s*\', \'\').Trim(); if ($u -match \'^https://\') { git remote set-url origin $u; \'Origin now points at \' + $u }; break } }" >> "%log%" 2>&1\r\n'
     'git status --short --branch\r\n>> "%log%" echo push finished',
     "replace"),
]


def patchScripts():
    """Apply each patch once, in place, keeping everything else in the file."""
    iApplied = 0
    for sRelative, sMarker, sFind, sNew, sMode in lPatches:
        sPath = os.path.join(sScriptDir, sRelative.replace("/", os.sep))
        if not os.path.isfile(sPath): continue
        yRaw = open(sPath, "rb").read()
        bBom = yRaw.startswith(b"\xef\xbb\xbf")
        sText = (yRaw[3:] if bBom else yRaw).decode("utf-8", errors="replace")
        if sMarker in sText: continue
        sNewline = "\r\n" if "\r\n" in sText else "\n"
        sFindHere = sFind.replace("\r\n", sNewline)
        if sFindHere not in sText:
            logLine("NOTE: %s was not patched (%s); the line it expects is not there" % (sRelative, sMarker))
            continue
        sText = sText.replace(sFindHere, sNew.replace("\r\n", sNewline), 1)
        open(sPath, "wb").write((b"\xef\xbb\xbf" if bBom else b"") + sText.encode("utf-8"))
        iApplied += 1
        logLine("PATCHED %s: %s" % (sRelative, sMarker))
    # The 1.42.1 History entry, added once in place like the 1.42.0 one.
    sHistory = os.path.join(sScriptDir, "help", "History.md")
    sMarker = "# 1.42.1 -- 26 September 2026"
    if os.path.isfile(sHistory):
        yRaw = open(sHistory, "rb").read()
        bBom = yRaw.startswith(b"\xef\xbb\xbf")
        sText = (yRaw[3:] if bBom else yRaw).decode("utf-8", errors="replace")
        if sMarker not in sText:
            sEntry = (sMarker + "\r\n\r\n"
                "release no longer shows two red error blocks on a release that\r\n"
                "succeeded: asking git whether a tag exists, and gh whether a release\r\n"
                "exists, normally gets the answer no, and that answer is no longer\r\n"
                "recorded as an error. push now notices when GitHub says a repository\r\n"
                "has moved, and points origin at the new address once, so the notice\r\n"
                "stops. Both are patched into the scripts in place by buildHomerDev,\r\n"
                "keeping everything else in them.\r\n\r\n")
            iAt = sText.find("\n# ", sText.find("# History"))
            if iAt >= 0:
                sText = sText[:iAt + 1] + sEntry + sText[iAt + 1:]
                open(sHistory, "wb").write((b"\xef\xbb\xbf" if bBom else b"") + sText.encode("utf-8"))
                logLine("ADDED the 1.42.1 entry to help/History.md")
    if iApplied:
        sayLine("Patched %d script%s in place." % (iApplied, "" if iApplied == 1 else "s"))
    return iApplied


def removeMoved():
    """Delete a file the kit has moved, once its replacement is in place.

    Unarchiving over an existing folder never deletes, so without this a machine
    that had an earlier kit keeps both copies of every document that moved. Two
    files with the same name and different contents is worse than either alone,
    and working out which is which is not the user's job.

    Both the old and the new file must exist before anything is removed, so a
    file is never deleted without its replacement already in place.
    """
    iRemoved = 0
    for sOld, sNew in lMoved:
        sOldPath = os.path.join(sScriptDir, sOld.replace("/", os.sep))
        sNewPath = os.path.join(sScriptDir, sNew.replace("/", os.sep))
        # NEVER WHEN BOTH SIDES ARE THE SAME FILE. Windows does not tell
        # "Scripts" from "scripts": on 25 Sep 2026 a pair that had once moved
        # Scripts/homerInstall.cmd to Templates saw the newly delivered
        # scripts/homerInstall.cmd as the old copy and deleted it.
        if os.path.normcase(os.path.abspath(sOldPath)) == os.path.normcase(os.path.abspath(sNewPath)): continue
        if not (os.path.isfile(sOldPath) and os.path.isfile(sNewPath)): continue
        try:
            os.remove(sOldPath)
            iRemoved += 1
            logLine("MOVED: %s is now %s; removed the old copy" % (sOld, sNew))
        except Exception as oError:
            logLine("COULD NOT REMOVE %s: %s" % (sOldPath, oError))

    # A FILE THE REPOSITORY CARRIES, MISSING FROM THE FOLDER, IS RESTORED FROM GIT (1.70.1). exec\\conversions.inix,
    # the conversion engine's route table, went missing on 11 October, and every build after failed its conversion
    # test with "no conversions.inix beside exec\\Python". Each single file named in RepoFiles.txt that is not on disk
    # is taken back from the last commit, and the log names it; one git does not have either is named as missing.
    sRepoList = os.path.join(sScriptDir, "RepoFiles.txt")
    if os.path.isfile(sRepoList) and os.path.isdir(os.path.join(sScriptDir, ".git")):
        for sLine in open(sRepoList, encoding="utf-8-sig").read().splitlines():
            sRel = sLine.strip()
            if not sRel or sRel[0] in "#;" or sRel.endswith("/") or any(c in sRel for c in "*?"): continue
            sPath = os.path.join(sScriptDir, sRel.replace("/", os.sep))
            if os.path.exists(sPath): continue
            try:
                oDone = subprocess.run(["git", "-C", sScriptDir, "checkout", "HEAD", "--", sRel], capture_output=True, text=True, timeout=120)
                if oDone.returncode == 0 and os.path.exists(sPath):
                    logLine("RESTORED FROM GIT: %s was missing from the folder" % sRel)
                    sayLine("Restored %s, which was missing, from the repository." % sRel)
                else:
                    logLine("WARN: missing, and not in git either: %s (%s)" % (sRel, (oDone.stderr or "").strip()))
            except Exception as oError:
                logLine("COULD NOT RESTORE %s: %s" % (sRel, oError))

    # RETIRED FOLDERS (1.69.2): a Samples folder at the kit's root, left from an older layout -- the samples live in
    # Templates\\samples -- held PyInstaller's work folders, and the setup program installed them into Program Files.
    for sFolder in ("Samples",):
        sPath = os.path.join(sScriptDir, sFolder)
        if os.path.isdir(sPath) and not os.path.samefile(sPath, os.path.join(sScriptDir, "templates", "samples")):
            try:
                shutil.rmtree(sPath)
                iRemoved += 1
                logLine("RETIRED FOLDER: %s removed; the samples live in Templates\\samples" % sFolder)
            except Exception as oError:
                logLine("COULD NOT REMOVE %s: %s" % (sPath, oError))

    for sRetired in lsRetired:
        sPath = os.path.join(sScriptDir, sRetired.replace("/", os.sep))
        if not os.path.isfile(sPath): continue
        try:
            os.remove(sPath)
            iRemoved += 1
            logLine("RETIRED: %s removed; its job belongs to another script now" % sRetired)
        except Exception as oError:
            logLine("COULD NOT REMOVE %s: %s" % (sPath, oError))

    for sFolder in lsOldFolders:
        sPath = os.path.join(sScriptDir, sFolder.replace("/", os.sep))
        try:
            # A folder Python ran from keeps __pycache__, which would keep it
            # from ever being empty; its compiled copies go with it.
            sCache = os.path.join(sPath, "__pycache__")
            if os.path.isdir(sCache):
                # shutil is imported at the top: an import here made the name local to the whole function, so the
                # Samples clean-up above failed with "cannot access local variable 'shutil'" (1.71.1).
                shutil.rmtree(sCache, ignore_errors=True)
            if os.path.isdir(sPath) and not os.listdir(sPath):
                os.rmdir(sPath)
                iRemoved += 1
                logLine("REMOVED EMPTY FOLDER: %s" % sPath)
        except Exception as oError:
            logLine("COULD NOT REMOVE FOLDER %s: %s" % (sPath, oError))

    if iRemoved:
        sayLine("Removed %d file%s left by an earlier layout." %
                (iRemoved, "" if iRemoved == 1 else "s"))
    return iRemoved


def convertDocs(sPandoc):
    """Write a .htm beside every .md in the kit. Returns the number converted."""
    iDone = 0
    for sRoot, lsDirs, lsFiles in os.walk(sScriptDir):
        lsDirs[:] = [s for s in lsDirs if s.lower() not in lsSkipFolders]
        # Templates are not documents: a template is a starter for a new
        # app, and converting it would leave a stray .htm in the kit.
        if os.path.basename(sRoot).lower() == "templates": continue
        # A SKILL IS NOT A DOCUMENT SET (1.43.30). Its SKILL.md and references
        # are read by Claude as Markdown; an .htm beside each was noise in the
        # folder, in git and in every packed zip. Only the index,
        # .claude\\skills\\ReadMe.md, is a document a person reads.
        sRelRoot = os.path.relpath(sRoot, sScriptDir).replace(os.sep, "/").lower()
        bSkillsIndex = sRelRoot == ".claude/skills"
        if sRelRoot.startswith(".claude") and not bSkillsIndex: continue
        for sName in sorted(lsFiles):
            if not sName.lower().endswith(".md"): continue
            if bSkillsIndex and sName.lower() != "readme.md": continue
            sMd = os.path.join(sRoot, sName)
            sHtm = os.path.join(sRoot, sName[:-3] + ".htm")
            # Dollar signs are text, not mathematics (1.43.59): a skill quoting a
            # GitHub workflow's ${{ secrets }} or a price is not a formula.
            # THE FRONT MATTER'S TITLE, NOT THE FILE NAME (9 October 2026): "title=" + the file name replaced
            # "HomerDev ReadMe" with "ReadMe" and gave the page a second level-one heading. Only the window title is
            # passed now, for files with no title of their own; fixEncoding then leaves one level-one heading.
            iCode, sOut = runCommand([sPandoc, "-f", "markdown-tex_math_dollars", "-t", "html5",
                                      "--standalone", "--metadata",
                                      "pagetitle=" + sName[:-3], "-o", sHtm, sMd])
            if iCode == 0:
                normalizeHomer(sHtm)
                iDone += 1
            else: sayLine("Pandoc could not convert %s." % sName)
    return iDone


# THE ROUTES FOR AI AGENTS (1.65.24): AGENTS.md is what any agent reads, CLAUDE.md, GEMINI.md and Copilot's file point
# to it, llms.txt indexes the documents, and .claude-plugin makes the kit a Claude Code plugin whose skills are the
# ones in .claude/skills. The build keeps the plugin's version the kit's; the check keeps every route true.
lsAgentRoutes = ["AGENTS.md", "CLAUDE.md", "GEMINI.md", "llms.txt", ".github/copilot-instructions.md",
                   ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
                   ".claude/agents/homer-auditor.md", ".claude/agents/homer-listener.md"]


def keepEncodingPatterns():
    """The paths KeepEncoding.txt names, which keep their own encoding: fixEncoding leaves them, and check does not
    ask them for a byte order mark."""
    sPath = os.path.join(sScriptDir, "KeepEncoding.txt")
    if not os.path.isfile(sPath): return []
    return [s.strip().replace("\\", "/") for s in open(sPath, "rb").read().decode("utf-8-sig").splitlines()
            if s.strip() and not s.strip().startswith((";", "#"))]


def syncPluginVersion(sVersion):
    """Write the kit's version into the plugin manifest and the marketplace entry, so the plugin a person installs
    says which kit it is. Logged; a file that cannot be read as JSON is left for the check to report."""
    import json
    for sRelative in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
        sPath = os.path.join(sScriptDir, sRelative.replace("/", os.sep))
        if not os.path.isfile(sPath): continue
        try:
            dData = json.loads(open(sPath, "rb").read().decode("utf-8-sig"))
            if "plugins" in dData:
                for dPlugin in dData["plugins"]:
                    if dPlugin.get("name") == "homer-dev": dPlugin["version"] = sVersion
            else:
                dData["version"] = sVersion
            sText = json.dumps(dData, indent=2) + "\n"
            sOld = open(sPath, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
            if sOld != sText:
                open(sPath, "wb").write(sText.replace("\n", "\r\n").encode("utf-8"))
                logLine("Plugin version: %s now says %s" % (sRelative, sVersion))
        except Exception as oError:
            logLine("Plugin version: could not update %s: %s" % (sRelative, oError))


def refreshBuildRelease():
    """THE KIT'S ONE build_release (1.65.25): write scripts/build_release.cmd as build_release.bat at the top of the kit
    and of every project beside it -- each folder with a build.cmd -- when the copy there differs. It acts on the
    current folder, so one file serves every project, and no project keeps a hand-made copy that drifts. Returns the
    number of copies written; each is logged."""
    sSource = os.path.join(sScriptDir, "scripts", "build_release.cmd")
    if not os.path.isfile(sSource):
        logLine("build_release: scripts/build_release.cmd is missing; nothing refreshed")
        return 0
    binNew = open(sSource, "rb").read()
    sParent = os.path.dirname(os.path.abspath(sScriptDir))
    # NOT THE KIT'S OWN COPY (1.65.26): this build usually runs inside the kit's build_release.bat, and Windows reads a
    # running batch file a piece at a time, so replacing it here could make the running copy execute garbage. The
    # kit's build_release replaces itself on its last line instead.
    lsTargets = []
    try:
        for sName in sorted(os.listdir(sParent)):
            sDir = os.path.join(sParent, sName)
            if os.path.normcase(sDir) == os.path.normcase(sScriptDir) or not os.path.isdir(sDir): continue
            # ONLY HOMER PROJECTS GET A RUNNER (1.206.0). A build.cmd alone made C:\\bin, a folder of personal batch
            # files, a target, and the audit then counted 218 findings there. A Homer project has an installer
            # script or a RepoFiles.txt beside its build.cmd, or is one of the four projects known by name.
            bHomer = bool(glob.glob(os.path.join(sDir, "*_setup.iss"))) or os.path.isfile(os.path.join(sDir, "RepoFiles.txt"))
            bNamed = sName.lower() in ("apphelpguides", "mybooks", "mypages", "podcastdirectories")
            sRunner = os.path.join(sDir, "build_release.bat")
            # A LEGACY PROGRAM GETS A RUNNER TOO (1.312.0): a folder with a git repository and a program named for it,
            # but no build.cmd, so that build_release there runs homerize first and then its cycle.
            bLegacy = (not os.path.isfile(os.path.join(sDir, "build.cmd")) and os.path.isdir(os.path.join(sDir, ".git"))
                       and any(os.path.isfile(os.path.join(sDir, sName + sExt)) for sExt in (".py", ".cs")))
            if (os.path.isfile(os.path.join(sDir, "build.cmd")) and bHomer) or bNamed or bLegacy: lsTargets.append(sDir)
            elif os.path.isfile(sRunner) and b"sRunner" in open(sRunner, "rb").read():
                os.remove(sRunner)
                logLine("build_release: removed the runner an earlier build wrote into %s, which is not a Homer project" % sDir)
    except OSError as oError:
        logLine("build_release: could not list %s: %s" % (sParent, oError))
    # LOGS INSIDE A SKILL'S FOLDER ARE REMOVED (13 October 2026). buildCreators once wrote its log beside itself, in
    # .claude\\skills\\blind-creators\\scripts, and two such logs were delivered with the kit. Its log now goes to the
    # kit's logs folder; any left among a skill's files are removed here, each one logged.
    for sSkillRoot, lsDirs, lsFiles in os.walk(os.path.join(sScriptDir, ".claude", "skills")):
        for sName in lsFiles:
            if sName.lower().endswith(".log"):
                try: os.remove(os.path.join(sSkillRoot, sName)); logLine("removed a stray log among a skill's files: " + os.path.join(sSkillRoot, sName))
                except OSError as oError: logLine("could not remove " + os.path.join(sSkillRoot, sName) + ": " + str(oError))
    # THE KIT'S OWN RUNNER IS CHECKED, NOT WRITTEN (12 October 2026). The kit's build runs inside it, so it cannot be
    # replaced here; and a runner from before the cycle lock never replaces itself. The kit's own copy stayed that old
    # all day, so two kit cycles ran at once and the second failed on the installer the first was writing. An
    # outdated copy is now named in the console every build; HomerDev.zip carries the current one.
    sOwn = os.path.join(sScriptDir, "build_release.bat")
    if os.path.isfile(sOwn) and b"pid.txt" not in open(sOwn, "rb").read():
        sayLine("C:\\HomerDev\\build_release.bat is an old runner without the one-cycle lock. Replace it with scripts\\build_release.cmd while no cycle is running.")
        logLine("build_release: the kit's own %s predates the cycle lock" % sOwn)
    # ONLY A MISSING RUNNER IS WRITTEN (1.65.32, from an audit): a differing copy may be running a cycle this moment,
    # and overwriting a running batch file can make it execute garbage. Each runner replaces itself from the kit on
    # the line it exits by, so an existing copy catches up at the end of its next cycle.
    iWritten = 0
    for sDir in lsTargets:
        sTarget = os.path.join(sDir, "build_release.bat")
        try:
            # ONE UPGRADE: a runner from before 1.65.32 cannot replace itself, so it is replaced here, once.
            if os.path.isfile(sTarget) and b"sRunner" not in open(sTarget, "rb").read():
                open(sTarget, "wb").write(binNew); iWritten += 1
                logLine("build_release: upgraded %s, which could not replace itself (one time)" % sTarget); continue
            # A RUNNER THAT CANNOT GET PAST A STALE LOCK IS REPLACED HERE (12 October 2026). A copy replaces itself only on
            # its last line, and a copy from before the stale-lock rules was refused by the locks its own dead cycles
            # left, exited before that line, and so never updated: bookFido and DbDo were refused for hours. A copy
            # without those rules (no pid.txt in it) is replaced now, unless its project has a lock under 30 minutes
            # old, which may mean a cycle is running it this moment.
            if os.path.isfile(sTarget) and b"pid.txt" not in open(sTarget, "rb").read():
                sLock = os.path.join(os.environ.get("TEMP", os.environ.get("TMP", "")), "Homer-%s-cycle.lock" % os.path.basename(sDir))
                fAge = (time.time() - os.path.getmtime(sLock)) / 60 if os.path.isdir(sLock) else None
                if fAge is not None and fAge < 30:
                    logLine("build_release: %s lacks the stale-lock rules, but its project's lock is %.0f minutes old; left for now" % (sTarget, fAge)); continue
                open(sTarget, "wb").write(binNew); iWritten += 1
                logLine("build_release: upgraded %s, which could not clear a stale lock%s" % (sTarget, "" if fAge is None else " (its lock is %.0f minutes old)" % fAge)); continue
            if os.path.isfile(sTarget):
                logLine("build_release: %s is %s; it replaces itself at the end of its next cycle" % (sTarget, "current" if open(sTarget, "rb").read() == binNew else "older")); continue
            open(sTarget, "wb").write(binNew); iWritten += 1
            logLine("build_release: wrote %s, which was missing" % sTarget)
        except OSError as oError:
            logLine("build_release: could not write %s: %s" % (sTarget, oError))
    return iWritten


def checkAgentRoutes(lsProblems):
    """Every route for AI agents present and true: the JSON parses and carries the kit's version, every skill is in
    AGENTS.md and llms.txt, and every subagent's front matter names it."""
    import json
    sVersion = open(os.path.join(sScriptDir, "version.txt"), "rb").read().decode("utf-8-sig").strip()
    for sRelative in lsAgentRoutes:
        if not os.path.isfile(os.path.join(sScriptDir, sRelative.replace("/", os.sep))): lsProblems.append("missing: " + sRelative)
    for sRelative, bMarket in ((".claude-plugin/plugin.json", False), (".claude-plugin/marketplace.json", True)):
        sPath = os.path.join(sScriptDir, sRelative.replace("/", os.sep))
        if not os.path.isfile(sPath): continue
        try:
            dData = json.loads(open(sPath, "rb").read().decode("utf-8"))
        except Exception as oError:
            lsProblems.append("%s does not parse as JSON (a byte order mark is refused): %s" % (sRelative, oError)); continue
        sHas = ([d.get("version", "") for d in dData.get("plugins", []) if d.get("name") == "homer-dev"] or [""])[0] if bMarket else dData.get("version", "")
        if sHas != sVersion: lsProblems.append("%s says version %s; the kit is %s" % (sRelative, sHas or "none", sVersion))
    sSkills = os.path.join(sScriptDir, ".claude", "skills")
    lsSkills = sorted(s for s in os.listdir(sSkills) if os.path.isfile(os.path.join(sSkills, s, "SKILL.md"))) if os.path.isdir(sSkills) else []
    for sRoute in ("AGENTS.md", "llms.txt"):
        sPath = os.path.join(sScriptDir, sRoute)
        if not os.path.isfile(sPath): continue
        sText = open(sPath, "rb").read().decode("utf-8-sig")
        for sSkill in lsSkills:
            if ".claude/skills/%s/SKILL.md" % sSkill not in sText: lsProblems.append("%s does not list the skill %s" % (sRoute, sSkill))
        # THE NUMBER OF SKILLS IT STATES IS COUNTED (1.72.35, from an audit by another AI): AGENTS.md said seventeen
        # skills while twenty were there; a number typed by hand drifts as skills are added. A stated count, in words
        # or digits, must match the skill folders.
        dWords = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                  "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
                  "eighteen": 18, "nineteen": 19, "twenty": 20, "twenty-one": 21, "twenty-two": 22, "twenty-three": 23,
                  "twenty-four": 24, "twenty-five": 25, "twenty-six": 26, "twenty-seven": 27, "twenty-eight": 28,
                  "twenty-nine": 29, "thirty": 30}
        for oCount in re.finditer(r"(?i)\b([a-z]+(?:-[a-z]+)?|\d+) skills that\b", sText):
            sSaid = oCount.group(1).lower()
            iSaid = int(sSaid) if sSaid.isdigit() else dWords.get(sSaid, -1)
            if iSaid >= 0 and iSaid != len(lsSkills):
                lsProblems.append("%s says %s skills; the kit has %d" % (sRoute, oCount.group(1), len(lsSkills)))
    sAgents = os.path.join(sScriptDir, ".claude", "agents")
    for sName in (sorted(os.listdir(sAgents)) if os.path.isdir(sAgents) else []):
        if not sName.endswith(".md"): continue
        sText = open(os.path.join(sAgents, sName), "rb").read().decode("utf-8")
        mName = re.search(r"(?m)^name:\s*(\S+)", sText)
        if not sText.startswith("---") or not mName or mName.group(1) != sName[:-3]:
            lsProblems.append(".claude/agents/%s: front matter must open the file and name %s" % (sName, sName[:-3]))


def checkKit():
    """Report anything wrong with the kit. Returns a list of problems."""
    lsProblems = []
    checkAgentRoutes(lsProblems)
    # EVERY SCRIPT THE SETUP PROGRAM NAMES IS IN THE KIT (1.69.1). HomerDev_setup.iss named scripts\\installModels.cmd
    # from 1.66.0 on, which was never here, and its "skip if it does not exist" flag hid that: the model entry did
    # nothing, in silence, for four versions.
    sIss = os.path.join(sScriptDir, "HomerDev_setup.iss")
    if os.path.isfile(sIss):
        sIssText = open(sIss, "rb").read().decode("utf-8-sig", "replace")
        for sName in sorted(set(re.findall(r"\{app\}\\scripts\\([\w.-]+\.cmd)", sIssText))):
            if not os.path.isfile(os.path.join(sScriptDir, "scripts", sName)):
                lsProblems.append("HomerDev_setup.iss runs scripts\\%s, which is not in the kit" % sName)

    for sRelative in lsExpected:
        sPath = os.path.join(sScriptDir, sRelative.replace("/", os.sep))
        if not os.path.exists(sPath):
            lsProblems.append("missing: " + sRelative)
            continue
        if os.path.getsize(sPath) == 0:
            lsProblems.append("empty: " + sRelative)

    # ONE LEVEL-ONE HEADING on every page the kit builds from Markdown (1.65.14), as check requires of every project.
    for sDir, lsDirs, lsNames in os.walk(sScriptDir):
        # A library's own pages are not the project's (10 October 2026): a sample's .venv held wxPython's README and
        # CHANGELOG, which failed the kit's release; folders starting with a dot, venv and site-packages are skipped.
        lsDirs[:] = [s for s in lsDirs if not s.startswith(".") and s.lower() not in ("logs", "notes", "node_modules", "packages", "work", "__pycache__", "venv", "site-packages")]
        for sName in lsNames:
            sPath = os.path.join(sDir, sName)
            if not sName.lower().endswith(".htm") or not os.path.isfile(sPath[:-4] + ".md"): continue
            iCount = len(re.findall(r"(?i)<h1\b", open(sPath, encoding="utf-8-sig", errors="replace").read()))
            if iCount != 1: lsProblems.append("%d level-one headings, not one: %s" % (iCount, os.path.relpath(sPath, sScriptDir)))

    # Encoding: every text file UTF-8 with a BOM and CRLF, except .cmd and .bat,
    # which take CRLF and no BOM.
    lsTextExt = (".cs", ".py", ".ps1", ".md", ".htm", ".inix", ".txt", ".iss", ".cmd")
    lsKeepEncoding = keepEncodingPatterns()
    sExecDir = os.path.join(sScriptDir, "exec")
    for sRoot, lsDirs, lsFiles in os.walk(sScriptDir):
        # exec holds built files too, but its CSharp and Python folders are the
        # kit's own source, and are checked like any other.
        if os.path.normcase(sRoot) == os.path.normcase(sExecDir):
            lsDirs[:] = [s for s in lsDirs if s in ("CSharp", "Python")]
            continue
        lsDirs[:] = [s for s in lsDirs if s.lower() not in lsSkipFolders or
                     (os.path.normcase(sRoot) == os.path.normcase(sScriptDir) and s.lower() == "exec")]
        for sName in sorted(lsFiles):
            if sName.lower() in lsGeneratedFiles: continue
            if sName.lower().startswith(sEvidencePrefix): continue
            if not sName.lower().endswith(lsTextExt): continue
            sPath = os.path.join(sRoot, sName)
            sShown = os.path.relpath(sPath, sScriptDir).replace(os.sep, "/")
            if os.path.getsize(sPath) == 0:
                lsProblems.append("empty: " + sShown)
                continue
            binData = open(sPath, "rb").read()
            bBom = binData.startswith(b"\xef\xbb\xbf")
            # A skill's SKILL.md opens with front matter, which a byte order
            # mark would hide; KeepEncoding.txt says so, and the check agrees.
            bWantBom = not (sName.lower().endswith((".cmd", ".bat", "version.txt")) or sName == "SKILL.md"
                            or any(fnmatch.fnmatch(sShown, s) for s in lsKeepEncoding))
            # A BYTE ORDER MARK IS REPAIRED, NOT REPORTED (1.327.0, 29 November 2026). The kit's build of that evening
            # stopped on app-help-guide's SKILL.md, which had gained a mark in an edit. Adding or removing the mark
            # changes no character a reader sees, so the build fixes the file in place and says so, as it does a bare
            # LF; push then commits the repaired file.
            if bBom != bWantBom:
                binData = binData[3:] if bBom else b"\xef\xbb\xbf" + binData
                with open(sPath, "wb") as oFile: oFile.write(binData)
                logLine("encoding repaired: %s %s a byte order mark" % (sShown, "lost" if bBom else "gained"))
                sayLine("Repaired %s: byte order mark %s." % (sShown, "removed" if bBom else "added"))
            iLf = binData.count(b"\n")
            iCrLf = binData.count(b"\r\n")
            # A STRAY LINE ENDING IS REPAIRED, NOT REPORTED (15 October 2026). Every build from 14 October afternoon
            # stopped on two bare LF endings in scripts/kdpUpdate.py, after an edit made elsewhere. Turning a bare LF
            # into CRLF changes nothing a reader or interpreter sees, so the build repairs the file in place, says so,
            # and logs the count; push then commits the repaired file. A file that also holds a lone CR is not
            # touched, since what it meant cannot be judged; it is reported as before.
            if iLf != iCrLf and binData.count(b"\r") == iCrLf:
                binFixed = re.sub(rb"(?<!\r)\n", b"\r\n", binData)
                with open(sPath, "wb") as oFile: oFile.write(binFixed)
                logLine("encoding repaired: %s had %d of %d line endings as bare LF; now all CRLF" % (sShown, iLf - iCrLf, iLf))
                sayLine("Repaired %s: %s now CRLF." % (sShown, "1 line ending" if iLf - iCrLf == 1 else "%d line endings" % (iLf - iCrLf)))
            elif iLf != iCrLf:
                lsProblems.append("%s: %d of %d line endings are not CRLF" %
                                  (sShown, iLf - iCrLf, iLf))

    # EVERY LABEL ONCE, AND EVERY JUMP TO A LABEL THAT EXISTS (1.43.3). The C#
    # template of 1.43.2 was assembled with half of the Python template pasted
    # after its own subroutines: two :seedVersion labels, two :failed, and a
    # "call :seedVersion" that landed in the pasted copy, which found no
    # version.txt and failed twice without a word. cmd takes the first label
    # it meets, so a duplicate is never an error there -- only here.
    for sFolder in ("templates", os.path.join("templates", "samples"), "scripts"):
        sDir = os.path.join(sScriptDir, sFolder)
        if not os.path.isdir(sDir): continue
        for sName in sorted(os.listdir(sDir)):
            if not sName.lower().endswith((".cmd", ".bat")): continue
            sText = open(os.path.join(sDir, sName), "rb").read().decode("utf-8", errors="replace")
            lsLabels = [m.lower() for m in re.findall(r"(?im)^:(\w+)", sText)]
            for sLabel in sorted(set(lsLabels)):
                if lsLabels.count(sLabel) > 1:
                    lsProblems.append("%s/%s: the label :%s is defined %d times" %
                                      (sFolder.replace(os.sep, "/"), sName, sLabel, lsLabels.count(sLabel)))
            for sTarget in sorted(set(m.lower() for m in re.findall(r"(?i)\b(?:goto|call)\s+:(\w+)", sText))):
                if sTarget != "eof" and sTarget not in lsLabels:
                    lsProblems.append("%s/%s: jumps to :%s, which is not defined" %
                                      (sFolder.replace(os.sep, "/"), sName, sTarget))
            # A BRACKET IN AN ECHO THAT CLOSES ITS BLOCK (12 October 2026): push.cmd's "(under 100 MB)." inside an if
            # block was a syntax error that ended every push, and the cycle around it, from 1.72.5 to 1.72.10.
            try:
                sys.path.insert(0, os.path.join(sScriptDir, "scripts"))
                from fixEncoding import blockBreakers
                for iLine, sLine in blockBreakers(os.path.join(sDir, sName)):
                    lsProblems.append("%s/%s line %d: a bracket in an echo closes its block early (escape it as ^( ^)): %s" %
                                      (sFolder.replace(os.sep, "/"), sName, iLine, sLine))
            except ImportError:
                pass

    # EVERY SCRIPT CALLS NEIGHBOURS THAT EXIST (1.43.8). After the renames of
    # 1.42, tidy.cmd still ran "%~dp0homerTidy.py", check.cmd
    # "%~dp0checkHomerApp.py" and push.cmd tested for "%~dp0homerTidy.cmd"
    # -- files no longer there -- so tidy and check failed and push skipped the
    # whitelist without a word, in every app that refreshed them. A call to a
    # neighbour is a problem unless the file is in scripts, or the same line
    # first asks whether it exists.
    sScriptsDir = os.path.join(sScriptDir, "scripts")
    if os.path.isdir(sScriptsDir):
        lsHere = [sName.lower() for sName in os.listdir(sScriptsDir)]
        for sName in sorted(os.listdir(sScriptsDir)):
            if not sName.lower().endswith(".cmd"): continue
            sText = open(os.path.join(sScriptsDir, sName), "rb").read().decode("utf-8", errors="replace")
            for sLine in sText.splitlines():
                if sLine.lstrip().lower().startswith("rem"): continue
                for sCalled in re.findall(r"%~dp0([\w.]+\.(?:cmd|py|ps1))", sLine, re.I):
                    if sCalled.lower() in lsHere: continue
                    if re.search(r"if\s+exist\s+\"?%~dp0" + re.escape(sCalled), sLine, re.I): continue
                    lsProblems.append("scripts/%s calls %s, which is not in scripts" % (sName, sCalled))

    # ONE SET OF ENCODING RULES (1.64.0, don't repeat yourself): scripts\\fixEncoding.py
    # is their home, and the homer-convert skill's copy must say the same.
    try:
        import ast as astModule
        def ruleSets(sPath, dNames):
            dFound = {}
            for oNode in astModule.parse(open(sPath, "rb").read().decode("utf-8-sig")).body:
                if isinstance(oNode, astModule.Assign) and isinstance(oNode.targets[0], astModule.Name) and oNode.targets[0].id in dNames:
                    dFound[dNames[oNode.targets[0].id]] = set(s.lower() for s in astModule.literal_eval(oNode.value))
            return dFound
        dKit = ruleSets(os.path.join(sScriptDir, "scripts", "fixEncoding.py"), {"lsTextExtensions": "text types", "lsNoBom": "no-mark types"})
        dSkill = ruleSets(os.path.join(sScriptDir, ".claude", "skills", "homer-convert", "scripts", "toHomerEncoding.py"), {"lsTextExtensions": "text types", "lsNoMark": "no-mark types"})
        for sRule in dKit:
            if dKit[sRule] != dSkill.get(sRule, set()):
                lsProblems.append("toHomerEncoding.py and fixEncoding.py differ in %s: %s" % (sRule, ", ".join(sorted(dKit[sRule] ^ dSkill.get(sRule, set())))))
    except Exception as oError:
        lsProblems.append("the encoding rules could not be compared: %s" % oError)

    # THE TEMPLATE'S INSTALLER COMPILES WITH THE KIT'S COMPONENTS (1.64.4): no function in
    # both, which Inno refuses -- the template had eight, so every new app would have failed.
    try:
        if os.path.join(sScriptDir, "scripts") not in sys.path: sys.path.insert(0, os.path.join(sScriptDir, "scripts"))
        import kind as kindModule
        def issText(sName): return open(os.path.join(sScriptDir, "templates", sName), "rb").read().decode("utf-8-sig")
        lsClash = kindModule.issFunctionClashes(issText("_APP__setup.iss"), issText("HomerComponents.iss"))
        if lsClash: lsProblems.append("Templates\\_APP__setup.iss defines what HomerComponents.iss does: " + ", ".join(lsClash))
    except Exception as oError:
        lsProblems.append("the template's installer could not be compared with the components: %s" % oError)

    # A template that has lost its token would silently produce a broken app.
    for sName in ["build_APP_.cmd", "build_APP_Py.cmd", "_APP__setup.iss", "_APP_.cs",
                  "create_APP_Repo.cmd", "create_APP_Repo.ps1"]:
        sPath = os.path.join(sScriptDir, "templates", sName)
        if not os.path.exists(sPath): continue
        if "_APP_" not in open(sPath, "rb").read().decode("utf-8-sig"):
            lsProblems.append("templates/%s no longer carries the _APP_ token" % sName)

    return lsProblems


def retireOldWalk():
    """The kit's one earlier walk, Tutorial_HomerDev.inix, gave way to the
    twelve on 6 October 2026; a copy left from an older unarchive goes, with
    its audio, so the set the checker sees is the set."""
    # KDPUPDATE RETIRED (5 December 2026): release's kdpSubmit sends the books that changed and kdpReport reads KDP, so
    # the second publisher goes to notes\retired here too, where an unarchive left it (see projectCycle).
    import shutil as oShutil
    for sOld in ("scripts/kdpUpdate.cmd", "scripts/kdpUpdate.py", "scripts/testKdpUpdate.py"):
        sPath = os.path.join(sScriptDir, sOld)
        if not os.path.isfile(sPath): continue
        sFolder = os.path.join(sScriptDir, "notes", "retired")
        try:
            os.makedirs(sFolder, exist_ok=True)
            sTo = os.path.join(sFolder, os.path.basename(sOld))
            if os.path.exists(sTo): os.remove(sTo)
            oShutil.move(sPath, sTo)
            print("Retired " + sOld.replace("/", "\\") + " to notes\\retired: kdpSubmit in release and kdpReport do its work")
        except OSError as oError:
            print("Could not retire " + sOld + ": " + str(oError))
    for sOld in ("help/Tutorial_HomerDev.inix", "help/tutorials/Tutorial_HomerDev.mp3"):
        sPath = os.path.join(sScriptDir, sOld)
        if os.path.isfile(sPath):
            try: os.remove(sPath); print("Removed the retired walk " + sOld)
            except OSError: pass
    # THE PATTERN OF TEN (1.62.0) replaced the twelve two-digit walks with one-
    # digit ones. Unarchiving a kit adds files but deletes none, so the old walks
    # in help and the old skeletons in Templates would be built and checked
    # beside the new. Once a folder holds its one-digit set, its two-digit walks
    # go; their audio goes on the next tutorial build, as audio no walk makes.
    import glob as oGlob
    for sFolder in ("help", "templates"):
        sDir = os.path.join(sScriptDir, sFolder)
        if not oGlob.glob(os.path.join(sDir, "Tutorial_[0-9]_*.inix")): continue
        for sPath in sorted(oGlob.glob(os.path.join(sDir, "Tutorial_[0-9][0-9]_*.inix"))):
            try: os.remove(sPath); print("Removed " + sFolder + "\\" + os.path.basename(sPath) + ", a walk of the old two-digit pattern")
            except OSError: pass

def removeStrayErrorLevel():
    """Removes an environment variable named ERRORLEVEL from the user's environment, and reports one set system-wide.

    WHY (1.60.2, 7 October 2026): such a variable hides every program's real exit code from %ERRORLEVEL% in every
    script, so a wrapper reading it gets nothing, and exit /b with nothing returns 0: on the author's PC a failing check
    or build anywhere in the Homer tools reported success. Nothing legitimate sets it; cmd keeps the real value itself.
    The user variable is removed with .NET's call, which tells Windows so that new windows see the change; a system-wide
    one needs an administrator, so it is reported. Returns True when one was found."""
    if os.name != "nt": return False
    bFound = False
    try:
        import winreg
        for oHive, sKey, sWhere in [(winreg.HKEY_CURRENT_USER, r"Environment", "user"), (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment", "system")]:
            try:
                with winreg.OpenKey(oHive, sKey) as oKey: sValue, iType = winreg.QueryValueEx(oKey, "ERRORLEVEL")
            except FileNotFoundError:
                continue
            bFound = True
            logLine("Found an environment variable ERRORLEVEL in the %s environment, value %r" % (sWhere, sValue))
            if sWhere == "user":
                iCode = subprocess.call(["powershell.exe", "-NoProfile", "-Command", "[Environment]::SetEnvironmentVariable('ERRORLEVEL', $null, 'User')"])
                logLine("Removed it from the user environment (exit %d)" % iCode)
                sayLine("Removed a stray user environment variable named ERRORLEVEL, which hid every program's exit code from scripts. Windows opened from now on are free of it.")
            else:
                sayLine("NOTE: a system-wide environment variable named ERRORLEVEL hides every program's exit code from scripts. Remove it as an administrator: Start, type environment variables, Edit the system environment variables, Environment Variables, then delete ERRORLEVEL under System variables.")
    except Exception as oError:
        logLine("Could not check for an ERRORLEVEL variable: %s" % oError)
    return bFound


def settleTree():
    """THE KIT KEEPS THE HOMER TREE (1.204.0, help\\HomerTree.md). Two drifts are settled here, once, logged:
    examples at the top, a leftover of help\\examples (the place the book and its directory name), is deleted file by
    file where help\\examples holds the same file, and anything else in it goes to notes\\retired\\examples; and
    Templates becomes templates, since every Homer folder name is lower case. Windows ignores the case, so nothing that
    names Templates stops working; git is told in two steps, as it needs for a change of case only."""
    import filecmp, shutil
    sKit = os.path.dirname(os.path.abspath(__file__))
    sTop, sHelp = os.path.join(sKit, "examples"), os.path.join(sKit, "help", "examples")
    if os.path.isdir(sTop) and os.path.isdir(sHelp):
        for sDir, lsDirs, lsFiles in os.walk(sTop, topdown=False):
            for sName in lsFiles:
                sPath = os.path.join(sDir, sName)
                sTwin = os.path.join(sHelp, os.path.relpath(sPath, sTop))
                if os.path.isfile(sTwin) and filecmp.cmp(sPath, sTwin, shallow=False):
                    os.remove(sPath)
                    logLine("TREE: deleted %s, the same as %s" % (sPath, sTwin))
                else:
                    sTarget = os.path.join(sKit, "notes", "retired", "examples", os.path.relpath(sPath, sTop))
                    os.makedirs(os.path.dirname(sTarget), exist_ok=True)
                    shutil.move(sPath, sTarget)
                    logLine("TREE: moved %s to %s" % (sPath, sTarget))
            try: os.rmdir(sDir)
            except OSError: pass
    # ONLY A CAPITAL T IS RENAMED (1.469.1): a blanket lower-casing of this file had turned both names below into
    # "templates", so every build moved the lower-case folder away and back. For a moment there was no templates folder,
    # and a second cycle's Inno Setup, packing the kit at that moment, stopped with "cannot find the file" (13 December).
    if "Templates" in os.listdir(sKit):
        sOld, sMid, sNew = (os.path.join(sKit, s) for s in ("Templates", "templates.renaming", "templates"))
        bGit = os.path.isdir(os.path.join(sKit, ".git"))
        for sFrom, sTo in ((sOld, sMid), (sMid, sNew)):
            if bGit:
                iCode = subprocess.run(["git", "mv", os.path.basename(sFrom), os.path.basename(sTo)], cwd=sKit).returncode
                logLine("TREE: git mv %s %s: exit %d" % (os.path.basename(sFrom), os.path.basename(sTo), iCode))
                if iCode != 0: os.rename(sFrom, sTo)
            else:
                os.rename(sFrom, sTo)
        logLine("TREE: Templates is now templates")
        sRepo = os.path.join(sKit, "RepoFiles.txt")
        if os.path.isfile(sRepo):
            binText = open(sRepo, "rb").read()
            if b"\nTemplates/" in binText:
                open(sRepo, "wb").write(binText.replace(b"\nTemplates/", b"\ntemplates/"))
                logLine("TREE: RepoFiles.txt names templates/")
    return True


def main():
    global oLog
    if not os.path.isdir(os.path.dirname(sLogPath)): os.makedirs(os.path.dirname(sLogPath))
    oLog = open(sLogPath, "w", encoding="utf-8")
    logLine("build start pid=%d" % os.getpid())
    logFact("script", os.path.abspath(__file__))
    logFact("python", platform.python_version())
    logFact("windows", logWindows())
    logLine("Working directory: %s" % os.getcwd())
    logFact("arguments", " ".join(sys.argv[1:]))
    try: settleTree()
    except Exception as oError: logLine("TREE: could not settle the tree: %s" % oError)

    bCheckOnly = len(sys.argv) > 1 and sys.argv[1].lower() == "check"
    logLine("Check only: %s" % bCheckOnly)
    # A CHECK OBSERVES ONLY (kit 1.62.5, from an audit by another AI): the repairs -- retiring old walks, removing a
    # stray ERRORLEVEL variable -- run in a real build, which is where the author's rule puts them, never in a check.
    if not bCheckOnly:
        retireOldWalk()
        removeStrayErrorLevel()

    sVersion = "unknown"
    sVersionPath = os.path.join(sScriptDir, "version.txt")
    if os.path.exists(sVersionPath):
        sVersion = open(sVersionPath, "rb").read().decode("utf-8-sig").strip()
    sayLine("Homer Development Kit %s in %s" % (sVersion, sScriptDir))
    if not bCheckOnly and sVersion != "unknown": syncPluginVersion(sVersion)
    if not bCheckOnly:
        iRefreshed = refreshBuildRelease()
        if iRefreshed: sayLine("build_release.bat refreshed in %d %s." % (iRefreshed, "folder" if iRefreshed == 1 else "folders"))

    iSamplesFailed = 0
    lsFailedParts = []
    if not bCheckOnly:
        # FIRST, AND WHETHER OR NOT PANDOC IS HERE. Renaming and retiring used
        # to run only inside the pandoc branch, so a machine without pandoc
        # kept every old file. Neither has anything to do with documents.
        renameScripts()
        patchScripts()
        removeMoved()
        sPandoc = findPandoc()
        if sPandoc == "":
            sayLine("Pandoc is not available, so the .htm files were left as they are.")
        else:
            iDone = convertDocs(sPandoc)
            sayLine("%d document%s converted to HTML." % (iDone, "" if iDone == 1 else "s"))
        # HOMER.DLL BEFORE THE SAMPLES (1.73.6): the Python MDI sample bundles it, so it must already hold this
        # build's classes. When no compiler is found yet -- a new machine, whose C# samples install the Build
        # Tools -- the call after the samples builds it; the cache makes the second call free otherwise.
        sEarlyDll = buildHomerDll()
        if sEarlyDll: logLine("Homer.dll before the samples: " + sEarlyDll)
        iSamplesFailed = buildSamples()
        # WHAT FAILED, BY NAME (9 October 2026): a failing conversion route ended the build with "1 sample build
        # failed", which named the wrong thing, so the pptx > pdf failure went unexamined for a day. Each failing
        # part is now named in the closing line, with the failing routes themselves.
        lsFailedParts = ["%d sample build%s" % (iSamplesFailed, "" if iSamplesFailed == 1 else "s")] if iSamplesFailed else []
        if checkSuiteKeys():
            iSamplesFailed += 1
            lsFailedParts.append("suite keys")
        # After the samples, whose C# build installs the Build Tools if needed.
        sDllProblem = buildHomerDll()
        if sDllProblem != "":
            sayLine(sDllProblem)
            iSamplesFailed += 1
            lsFailedParts.append("Homer.dll")
        sAppProblem = buildHomerDevApp()
        if sAppProblem != "":
            sayLine(sAppProblem)
            iSamplesFailed += 1
            lsFailedParts.append("HomerDev.exe")
        # THE TEMPLATE IS PROVED HERE (1.85.1): an app made by newHomerApp must compile.
        sCSharpProblem = checkCSharp5()
        if sCSharpProblem != "":
            sayLine(sCSharpProblem)
            iSamplesFailed += 1
            lsFailedParts.append("C# 5")
        sNamesProblem = checkPythonNames()
        if sNamesProblem != "":
            sayLine(sNamesProblem)
            iSamplesFailed += 1
            lsFailedParts.append("Python names")
        sConversionProblem = compileConversion(findRoslyn())
        if sConversionProblem != "":
            sayLine(sConversionProblem)
            iSamplesFailed += 1
            lsFailedParts.append("conversion classes")
        sWorkbookProblem = checkWorkbookTwins(findRoslyn()) if sConversionProblem == "" else ""
        if sWorkbookProblem != "":
            sayLine(sWorkbookProblem)
            iSamplesFailed += 1
            lsFailedParts.append("Markdown workbook")
        sSqliteProblem = checkSqliteSame()
        if sSqliteProblem != "":
            sayLine(sSqliteProblem)
            iSamplesFailed += 1
            lsFailedParts.append("SQLite script")
        # THE CHART ENGINE IS PROVED HERE (1.269.0, 21 November 2026): scripts\testChart takes the Python out of
        # DataReport.cs and draws every kind of chart from a made-up table, installing a missing package with pip as a
        # user's computer would. Tested again only when DataReport.cs, the test or this Python changed.
        oCache = kitCache()
        sPrint = oCache.fingerprint(["exec/CSharp/DataReport.cs", "scripts/testChart.py"], [sys.version.split()[0]])
        try:
            if oCache.isCurrent("chart test", sPrint, []):
                unchangedLine("The chart engine", "is unchanged since it last passed; not tested again.")
            else:
                oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testChart.py")], capture_output=True, text=True, timeout=1800)
                for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
                for sLine in (oDone.stderr or "").strip().splitlines(): logLine("testChart stderr: " + sLine)
                logLine("testChart exit %d" % oDone.returncode)
                if oDone.returncode == 0: oCache.record("chart test", sPrint, [])
                else:
                    iSamplesFailed += 1
                    lsFailedParts.append("the chart test")
        except Exception as oError:
            sayLine("The chart engine could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the chart test, which could not run")
        sTemplateProblem = checkTemplateApp()
        if sTemplateProblem != "":
            sayLine(sTemplateProblem)
            iSamplesFailed += 1
            lsFailedParts.append("the template app")
        # THE SHARED CONVERSION ROUTES ARE PROVED HERE (1.65.0), on sample files made
        # at the time, before any app relies on them: a failing route fails the kit's
        # build; a route whose engine is not on this computer is reported, not passed.
        # THE ROUTES ARE TESTED WHEN SOMETHING THEY USE CHANGED (1.65.34): the test, the kit's Python code, the
        # routing table, or a converter on this computer (named by path and date, so an upgrade counts). A passing
        # result is reused until then; a failing one is never reused.
        oCache = kitCache()
        lsTools = []
        for sTool in ("pandoc", "tesseract", "soffice", "java"):
            sFound = shutil.which(sTool) or ""
            lsTools.append("%s=%s@%s" % (sTool, sFound, int(os.path.getmtime(sFound)) if sFound else 0))
        sPrint = oCache.fingerprint(["scripts/testConversion.py", "exec/Python", "exec/conversions.inix"], lsTools + [sys.version.split()[0]])
        try:
            if oCache.isCurrent("conversion test", sPrint, []):
                unchangedLine("The conversion routes", "are unchanged since they last passed; not tested again.")
                oDone = None
            else:
                oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testConversion.py")],
                                       capture_output=True, text=True, timeout=1800)
                for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
                # ITS ERRORS TOO (1.69.2): a test that crashed wrote its traceback to stderr, which was captured and
                # dropped, so two failing builds on 11 October said only "exit 1". Every line goes to the log, and
                # the last -- the error itself -- is said.
                lsErr = (oDone.stderr or "").strip().splitlines()
                for sLine in lsErr: logLine("testConversion stderr: " + sLine)
                if oDone.returncode != 0 and lsErr: sayLine("The conversion test stopped with: " + lsErr[-1])
                logLine("testConversion exit %d" % oDone.returncode)
                if oDone.returncode == 0: oCache.record("conversion test", sPrint, [])
            if oDone is not None and oDone.returncode != 0:
                iSamplesFailed += 1
                lsRoutes = [re.sub(r":.*$", "", s.strip()) for s in (oDone.stdout or "").splitlines() if s.strip().startswith("FAIL ")]
                lsFailedParts.append("the conversion test" + (" (" + "; ".join(lsRoutes) + ")" if lsRoutes else ""))
        except Exception as oError:
            sayLine("The conversion routes could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the conversion test, which could not run")
        # COLUMN TYPES (1.138.0): the kit's two twins agree, and SQLite gives each declared type the affinity its name
        # says; on Windows, how the SQLite ODBC driver reports each type to ADO, as DbDo reads it, is logged. The brief
        # TextTypes files of 1.137.0, which ColumnTypes replaced, are removed here, where repairs belong.
        for sRetired in (os.path.join("scripts", "textTypes.py"), os.path.join("help", "TextTypes.md")):
            sPath = os.path.join(sScriptDir, sRetired)
            if os.path.isfile(sPath):
                try: os.remove(sPath); logLine("Retired %s, replaced by ColumnTypes" % sRetired)
                except Exception as oError: logLine("Could not retire %s: %s" % (sRetired, oError))
        try:
            oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "checkTypes.py")], capture_output=True, text=True, timeout=300)
            for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
            for sLine in (oDone.stderr or "").strip().splitlines(): logLine("checkTypes stderr: " + sLine)
            logLine("checkTypes exit %d" % oDone.returncode)
            if oDone.returncode != 0:
                iSamplesFailed += 1
                lsFailedParts.append("the column-type check")
        except Exception as oError:
            sayLine("The column types could not be checked: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the column-type check, which could not run")
        # THE MACRO ENGINE IS PROVED HERE (1.231.0): scripts\\testMacro compiles exec\\CSharp\\Macro.cs at C# 5 with a test
        # that records, saves, loads and plays six steps and compares expected and actual rows at every step, then
        # proves that a host claiming success without doing the work is stopped. Its own log is
        # logs\\HomerDev-testMacro-<time>.log. Tested again when the engine, Inix.cs or the test changed.
        oCache = kitCache()
        sPrint = oCache.fingerprint(["exec/CSharp/Inix.cs", "exec/CSharp/Macro.cs", "scripts/testMacro.cs", "scripts/testMacro.py"], [sys.version.split()[0]])
        try:
            if oCache.isCurrent("macro test", sPrint, []):
                unchangedLine("The macro engine", "is unchanged since it last passed; not tested again.")
            else:
                oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testMacro.py")], capture_output=True, text=True, timeout=600)
                for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
                for sLine in (oDone.stderr or "").strip().splitlines(): logLine("testMacro stderr: " + sLine)
                logLine("testMacro exit %d" % oDone.returncode)
                if oDone.returncode == 0: oCache.record("macro test", sPrint, [])
                else:
                    iSamplesFailed += 1
                    lsFailedParts.append("the macro engine test")
        except Exception as oError:
            sayLine("The macro engine could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the macro engine test, which could not run")
        # THE DATABASE LIBRARY'S CLIENT IS PROVED HERE (1.333.0, cycle 3 of the library plan): scripts\\testLibrary compiles
        # exec\\CSharp\\Library.cs at C# 5 with a test that installs, updates, refuses, defers, cancels, recovers, adds
        # and removes databases against a local fixture standing in for GitHub. Its own log is
        # logs\\HomerDev-testLibrary-<time>.log. Tested again when the client, Inix.cs or the test changed.
        sPrint = oCache.fingerprint(["exec/CSharp/Inix.cs", "exec/CSharp/Library.cs", "exec/CSharp/Web.cs", "scripts/testLibrary.cs", "scripts/testLibrary.py"], [sys.version.split()[0]])
        try:
            if oCache.isCurrent("library test", sPrint, []):
                unchangedLine("The library client", "is unchanged since it last passed; not tested again.")
            else:
                oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testLibrary.py")], capture_output=True, text=True, timeout=600)
                for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
                for sLine in (oDone.stderr or "").strip().splitlines(): logLine("testLibrary stderr: " + sLine)
                logLine("testLibrary exit %d" % oDone.returncode)
                if oDone.returncode == 0: oCache.record("library test", sPrint, [])
                else:
                    iSamplesFailed += 1
                    lsFailedParts.append("the library client test")
        except Exception as oError:
            sayLine("The library client could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the library client test, which could not run")
        # THE REPORT LANGUAGE IS PROVED HERE (1.450.0, 11 December 2026, Jamal: a report language "that integrates
        # Markdown and Handlebars", never whitespace-dependent): scripts\\testReportTemplate fetches Handlebars.Net, pinned,
        # through scripts\\getNuGet as an app's build does, compiles exec\\CSharp\\ReportTemplate.cs with the Roslyn csc,
        # and checks front matter, standalone tags, plurals, totals, groups, scripts, dollar signs and indentation. Its
        # own log is logs\\HomerDev-testReportTemplate-<time>.log. Tested again when the module, the fetch or the test changed.
        # Since 1.452.0 it also proves inix tables in Markdown, in C# (Inix.cs) and in Python (conversion.py, inix.py),
        # case by case against one list of expected outputs, so the two twins cannot drift apart.
        sPrint = oCache.fingerprint(["exec/CSharp/Inix.cs", "exec/CSharp/ReportTemplate.cs", "exec/Python/conversion.py", "exec/Python/inix.py",
                                     "scripts/getNuGet.ps1", "scripts/testReportTemplate.cs", "scripts/testReportTemplate.py"], [sys.version.split()[0]])
        try:
            if oCache.isCurrent("report language test", sPrint, []):
                unchangedLine("The report language", "is unchanged since it last passed; not tested again.")
            else:
                oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testReportTemplate.py")], capture_output=True, text=True, timeout=900)
                for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
                for sLine in (oDone.stderr or "").strip().splitlines(): logLine("testReportTemplate stderr: " + sLine)
                logLine("testReportTemplate exit %d" % oDone.returncode)
                if oDone.returncode == 0: oCache.record("report language test", sPrint, [])
                else:
                    iSamplesFailed += 1
                    lsFailedParts.append("the report language test")
        except Exception as oError:
            sayLine("The report language could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the report language test, which could not run")
        # MARKDOWN WRITTEN BY KEYSTROKE IS PROVED HERE (1.468.0, 13 December 2026, Jamal: Markdown is EdSharp's native format,
        # with keys for bold, italic, headings, lists, quotes, links, images, endnotes, citations and a table of contents).
        # scripts\\testMarkdownEdit compiles exec\\CSharp\\MarkdownEdit.cs at C# 5 and checks each change, the Pandoc
        # identifiers and the format new text is saved in. Its own log is logs\\HomerDev-testMarkdownEdit-<time>.log.
        sPrint = oCache.fingerprint(["exec/CSharp/MarkdownEdit.cs", "scripts/testMarkdownEdit.cs", "scripts/testMarkdownEdit.py"], [sys.version.split()[0]])
        try:
            if oCache.isCurrent("Markdown editing test", sPrint, []):
                unchangedLine("The Markdown editing", "is unchanged since it last passed; not tested again.")
            else:
                oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testMarkdownEdit.py")], capture_output=True, text=True, timeout=600)
                for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
                for sLine in (oDone.stderr or "").strip().splitlines(): logLine("testMarkdownEdit stderr: " + sLine)
                logLine("testMarkdownEdit exit %d" % oDone.returncode)
                if oDone.returncode == 0: oCache.record("Markdown editing test", sPrint, [])
                else:
                    iSamplesFailed += 1
                    lsFailedParts.append("the Markdown editing test")
        except Exception as oError:
            sayLine("The Markdown editing could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the Markdown editing test, which could not run")
        # THE SCHEMA.ORG READER IS PROVED HERE (1.345.0, cycle 1 of JobTrail's posting reader): scripts\\testStructuredData
        # compiles exec\\CSharp\\StructuredData.cs at C# 5 with sample job pages in the shapes job sites use, and logs the
        # fields of any page saved in notes\\pages. Its own log is logs\\HomerDev-testStructuredData-<time>.log. Tested again
        # when the reader, the test or a saved page changed.
        lsPages = sorted(glob.glob(os.path.join(sScriptDir, "notes", "pages", "*.htm*")))
        sPrint = oCache.fingerprint(["exec/CSharp/StructuredData.cs", "scripts/testStructuredData.cs", "scripts/testStructuredData.py"]
                                    + [os.path.relpath(s, sScriptDir).replace("\\", "/") for s in lsPages], [sys.version.split()[0]])
        try:
            if oCache.isCurrent("structured data test", sPrint, []):
                unchangedLine("The schema.org reader", "is unchanged since it last passed; not tested again.")
            else:
                oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testStructuredData.py")], capture_output=True, text=True, timeout=600)
                for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
                for sLine in (oDone.stderr or "").strip().splitlines(): logLine("testStructuredData stderr: " + sLine)
                logLine("testStructuredData exit %d" % oDone.returncode)
                if oDone.returncode == 0: oCache.record("structured data test", sPrint, [])
                else:
                    iSamplesFailed += 1
                    lsFailedParts.append("the schema.org reader test")
        except Exception as oError:
            sayLine("The schema.org reader could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the schema.org reader test, which could not run")
        # THE WIKIPEDIA AND WIKIDATA READER IS PROVED HERE (1.348.0, for RadioTrail's station histories): scripts\\testWiki
        # checks homerWiki's sections, trimming, addresses and titles on fixed text, with no network. Its own log is
        # logs\\HomerDev-testWiki-<time>.log. Tested again when homerWiki or the test changed.
        sPrint = oCache.fingerprint(["scripts/homerWiki.py", "scripts/testWiki.py"], [sys.version.split()[0]])
        try:
            if oCache.isCurrent("wiki reader test", sPrint, []):
                unchangedLine("The Wikipedia and Wikidata reader", "is unchanged since it last passed; not tested again.")
            else:
                oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testWiki.py")], capture_output=True, text=True, timeout=120)
                for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
                for sLine in (oDone.stderr or "").strip().splitlines(): logLine("testWiki stderr: " + sLine)
                logLine("testWiki exit %d" % oDone.returncode)
                if oDone.returncode == 0: oCache.record("wiki reader test", sPrint, [])
                else:
                    iSamplesFailed += 1
                    lsFailedParts.append("the Wikipedia and Wikidata reader test")
        except Exception as oError:
            sayLine("The Wikipedia and Wikidata reader could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the Wikipedia and Wikidata reader test, which could not run")
        # THE BEST-MARKDOWN PICKER REFUSES GARBLED TEXT (1.357.0): scripts\\testBestMarkdown checks, without Pandoc, that a
        # copy broken into lone letters is refused while English, a short note and another alphabet are kept, since
        # DbDo's AccessICT build kept two such bodies on 1 December 2026. Its own log is
        # logs\\HomerDev-testBestMarkdown-<time>.log. Tested again when bestMarkdown or the test changed.
        sPrint = oCache.fingerprint(["exec/Python/bestMarkdown.py", "scripts/testBestMarkdown.py"], [sys.version.split()[0]])
        try:
            if oCache.isCurrent("best markdown test", sPrint, []):
                unchangedLine("The best-Markdown picker", "is unchanged since it last passed; not tested again.")
            else:
                oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testBestMarkdown.py")], capture_output=True, text=True, timeout=120)
                for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
                for sLine in (oDone.stderr or "").strip().splitlines(): logLine("testBestMarkdown stderr: " + sLine)
                logLine("testBestMarkdown exit %d" % oDone.returncode)
                if oDone.returncode == 0: oCache.record("best markdown test", sPrint, [])
                else:
                    iSamplesFailed += 1
                    lsFailedParts.append("the best-Markdown picker test")
        except Exception as oError:
            sayLine("The best-Markdown picker could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the best-Markdown picker test, which could not run")
        # THE MACRO SCRIPT PLAYER IS PROVED HERE (1.244.0): scripts\\testRunMacro checks, without pressing a key, that
        # runMacro turns each kind of plain line into the right keys, refuses what it does not understand, and that
        # recordWalk presses Homer's key names as keys. Tested again when runMacro, recordWalk or the test changed.
        sPrint = oCache.fingerprint(["scripts/runMacro.py", "scripts/recordWalk.py", "scripts/testRunMacro.py"], [sys.version.split()[0]])
        try:
            if oCache.isCurrent("macro script test", sPrint, []):
                unchangedLine("The macro script player", "is unchanged since it last passed; not tested again.")
            else:
                oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testRunMacro.py")], capture_output=True, text=True, timeout=300)
                for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
                for sLine in (oDone.stderr or "").strip().splitlines(): logLine("testRunMacro stderr: " + sLine)
                logLine("testRunMacro exit %d" % oDone.returncode)
                if oDone.returncode == 0: oCache.record("macro script test", sPrint, [])
                else:
                    iSamplesFailed += 1
                    lsFailedParts.append("the macro script player test")
        except Exception as oError:
            sayLine("The macro script player could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the macro script player test, which could not run")
        # THE INSTALLER'S COMPONENTS ARE AUDITED HERE (1.232.0). Setup offered "Update Pandoc 3.13 to 3.14" three times
        # and ran installPandoc, which stopped because an old pandoc answered on the PATH; nothing said so. Every
        # component Setup adds must have a script that can update an installed copy, does not end in success merely
        # because a copy exists, looks under each of its winget ids, and honours the reinstall its Reinstall box passes.
        # Its own log is logs\\HomerDev-auditInstallers-<time>.log; "scripts\\auditInstallers --setup" reads a Setup run.
        try:
            oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "auditInstallers.py")], capture_output=True, text=True, timeout=300)
            for sLine in (oDone.stdout or "").strip().splitlines():
                if sLine.startswith(("PASS ", "FAIL ", "auditInstallers:")): sayLine(sLine)
                else: logLine("auditInstallers: " + sLine)
            for sLine in (oDone.stderr or "").strip().splitlines(): logLine("auditInstallers stderr: " + sLine)
            logLine("auditInstallers exit %d" % oDone.returncode)
            if oDone.returncode != 0:
                iSamplesFailed += 1
                lsFailedParts.append("the installer component audit")
        except Exception as oError:
            sayLine("The installer's components could not be audited: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the installer component audit, which could not run")
        # THE SUITE GATE IS PROVED HERE (1.235.0): scripts\\testSuiteGate feeds scripts\\suiteCatalog small key files that
        # must pass or fail -- an alias carrying the suite's key, a wrong key, a different sentence, a command left out, a
        # key file naming none -- and reads the kit's own catalog. The suite commands check every app runs relies on it.
        try:
            oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "testSuiteGate.py")], capture_output=True, text=True, timeout=120)
            for sLine in (oDone.stdout or "").strip().splitlines():
                if sLine.startswith(("FAIL ", "testSuiteGate")): sayLine(sLine)
                else: logLine("testSuiteGate: " + sLine)
            for sLine in (oDone.stderr or "").strip().splitlines(): logLine("testSuiteGate stderr: " + sLine)
            logLine("testSuiteGate exit %d" % oDone.returncode)
            if oDone.returncode != 0:
                iSamplesFailed += 1
                lsFailedParts.append("the suite gate test")
        except Exception as oError:
            sayLine("The suite gate could not be tested: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the suite gate test, which could not run")
        # THE AXE.WINDOWS LIBRARY ONLY (6 November 2026). axeWindow scans one window through the 3.3 MB library; the
        # 107 MB AxeWindowsCLI, fetched here since 1.141.0, has had no use since, and filled %LOCALAPPDATA%\\HomerDev.
        # It is no longer fetched, and a copy left there is removed. Nothing a Homer app runs depends on this folder:
        # it holds development tools and logs only.
        try:
            oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "axeWindow.py"), "--fetch"], capture_output=True, text=True, timeout=600, cwd=sScriptDir)
            for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
            logLine("axeWindow --fetch exit %d; stderr %s" % (oDone.returncode, (oDone.stderr or "").strip()[:2000]))
        except Exception as oError:
            sayLine("The Axe.Windows library could not be fetched: %s" % oError)
        try:
            sOldCli = os.path.join(os.environ.get("LOCALAPPDATA", ""), "HomerDev", "tools", "AxeWindowsCLI")
            if os.environ.get("LOCALAPPDATA") and os.path.isdir(sOldCli):
                shutil.rmtree(sOldCli, ignore_errors=True)
                logLine("removed " + sOldCli + (" (some of it is still there)" if os.path.isdir(sOldCli) else ""))
                sayLine("Removed the unused AxeWindowsCLI, about 107 MB, from %LOCALAPPDATA%\\HomerDev\\tools.")
        except Exception as oError:
            logLine("AxeWindowsCLI not removed: %s" % oError)
        # TIDY KEEPS WHAT THE KIT PLACES (1.65.30): proved here in a scratch folder before any project's tidy relies
        # on it, since tidy once moved the running build_release.bat into notes and ended DbDo's cycle in silence.
        try:
            oDone = subprocess.run([sys.executable, os.path.join(sScriptDir, "scripts", "tidy.py"), "--selftest", "--path", sScriptDir],
                                   capture_output=True, text=True, timeout=300)
            for sLine in (oDone.stdout or "").strip().splitlines(): sayLine(sLine)
            logLine("tidy self-test exit %d" % oDone.returncode)
            if oDone.returncode != 0:
                iSamplesFailed += 1
                lsFailedParts.append("the tidy self-test")
        except Exception as oError:
            sayLine("The tidy self-test could not run: %s" % oError)
            iSamplesFailed += 1
            lsFailedParts.append("the tidy self-test, which could not run")
        # THE TUTORIALS COUNT (1.65.32, from an audit): their result was ignored, so a build whose voices or tutorial
        # audio failed still said "The kit is complete".
        if not buildTutorials():
            iSamplesFailed += 1
            lsFailedParts.append("the voices or tutorial audio")
        removeSkillHtm()
        findStaleAppBuilds()
        copySkillDocuments()
        extractSkillSections()
        iSkills = packSkills()
        sayLine("%d skill%s packed into exec\\skills, ready to upload to claude.ai." % (iSkills, "" if iSkills == 1 else "s"))
        removeStaleBinCopies()
        # LAST, since setup ships everything above: the program, the samples, the documents, the tutorials, the skills.
        sSetupProblem = buildHomerDevSetup()
        if sSetupProblem != "":
            sayLine(sSetupProblem)
            iSamplesFailed += 1
            lsFailedParts.append("HomerDev_setup.exe")
        # THE HOMER SUITE'S INSTALLER (1.370.0, 3 December 2026): scripts\suiteSetup builds HomerSuite_setup.exe from
        # data\Projects.inix when anything it is made from changed, and publishes it on the homersuite release.
        if runKitScript("suiteSetup.py", []) != 0:
            iSamplesFailed += 1
            lsFailedParts.append("HomerSuite_setup.exe")
        # THE SUITE'S OWN WALKS (1.372.0, 3 December 2026): scripts\suiteTutorials speaks help\SuiteTutorial_*.inix with the
        # tutorial voices, again only where a walk changed, and puts the audio and transcript beside the Homer Suite page
        # in MyPages, whose post publishes them and whose suitePage lists them. Its failure is reported, never fatal.
        if runKitScript("suiteTutorials.py", []) != 0: sayLine("The suite's tutorials were not all spoken; the log named HomerDev-suiteTutorials says why.")
        # HOMERREPORT (1.370.0, 3 December 2026): recent activity in every Homer project, in results, written when a
        # project changed since the last report or a day has passed. A report that cannot be written fails nothing.
        if runKitScript("homerReport.py", []) != 0: sayLine("HomerReport could not be written; its log says why.")

    sayUnchanged()
    lsProblems = checkKit()
    if len(lsProblems) == 0 and iSamplesFailed == 0:
        sayLine("0 problems found. The kit is complete.")
        logLine("build end")
        return 0
    if len(lsProblems) == 0:
        sayLine("The kit itself is complete, but this failed: " + "; ".join(lsFailedParts) + ". The log has the details."
                if lsFailedParts else "The kit itself is complete, but %d part%s failed." % (iSamplesFailed, "" if iSamplesFailed == 1 else "s"))
        logLine("build end")
        return 1

    sayLine("%d problem%s found:" % (len(lsProblems), "" if len(lsProblems) == 1 else "s"))
    # The console gets the first few; the log gets all of them. A console that
    # scrolls for a minute tells a screen reader user nothing at all.
    for sProblem in lsProblems[:iShowProblems]:
        sayLine("  " + sProblem)
    for sProblem in lsProblems[iShowProblems:]:
        logLine("PROBLEM: " + sProblem)
    if len(lsProblems) > iShowProblems:
        sayLine("  and %d more, all of them in %s." %
                (len(lsProblems) - iShowProblems, sLogName))
    logLine("build end result=problems")
    return 1


if __name__ == "__main__":
    iCode = 1
    try:
        iCode = main()
    except Exception:
        try:
            logLine("TRACEBACK:\n" + traceback.format_exc())
        except Exception:
            pass
        print("Something went wrong. The details are in %s." % sLogPath)
    finally:
        if oLog is not None: oLog.close()
    sys.exit(iCode)
