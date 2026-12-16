r"""getLlmsGuide.py version 8

Gathers a product's help from the publisher's own llms.txt index and builds the guide in one run.

WHY A NEW KIND OF HARVESTER. Some publishers now publish their documentation for machine reading: an index file
named llms.txt that lists every page by section, and a plain Markdown copy of each page (or of the whole manual in
one file, llms-full.txt). That is the publisher's own text, already free of menus, banners and scripts, with the
publisher's own sections. A crawler and a page reader would only throw that structure away, so this script reads
the index, fetches the Markdown, and builds the guide and its .htm pair directly.

WHAT IT KEEPS AND LEAVES OUT. Each product below names what it leaves out and why: developer material (programming
interfaces, writing plugins or modules, the program's own internals) and administrator material, as the collection's
ReadMe says. Every page left out is logged with its reason, and the guide's preamble counts them.

IT OBEYS ROBOTS.TXT. Before fetching from a host it reads that host's robots.txt and checks every address against the
rules for all agents. A refused address is logged and not fetched; if the index itself is refused, that product
stops and says so.

RUN IT with no arguments to gather and build every product, or name products by the keys in lProducts below (amp,
antigravity, claudecode, cline, codex, concur, copilot, droid, expo, goose, grokbuild, hermes, huggingface, intellij,
kilo, kiro, linear, opencode, trae, windsurf, zed). Switches, in any case: /gather (gather only), /build (build from what was gathered
before), /fresh (fetch every page again rather than reuse the copy saved last time).

THE CODING AGENTS (version 5, 9 December 2026). Jamal asked for a guide to every coding agent the Agent Skills Directory
(skills.sh) names. Their publishers lay out their indexes in more ways than the first four products did, so a product
may now also say:
- "bRelativeLinks": the index links its pages by relative address (goose), read against the index's own address.
- "iHeadingDepth": how deep the index's headings go (Claude Code's reach five levels); the category is the section and
  the deepest heading above the page. "lExcludeSubsections" leaves out pages under a heading at any of those depths.
- "sStopAt": a line where the index ends and something else begins (Kilo's file is an index followed by every page).
- "sMode": "arcosite" (version 6): an Arcosite documentation site (TRAE's), whose app page carries the page tree and
  each article's text as data; "sPageBase" is the address an article's path follows, "sLang" its language.
- "bProbeSave" (version 6): a probe also keeps each answer whole, as probe-<n>.txt in the harvest folder.
- "sEmbeddedMarker" (version 6, 9 December 2026): a pattern for the line that starts each page's full text inside the
  index file itself, its group 1 the page's path. Kilo's llms.txt carries every page after "## Source: /path" lines,
  while the raw-markdown addresses its index links to began answering 404 (all 186 pages failed on 9 December). A page
  found there is saved from the index without a request; a page not found there is fetched as before.
- "lHosts": further hosts the index's pages may be fetched from (Kilo serves its Markdown from another host).
- "sKeyQuery" and "sCanonicalBase": the page's own address is in a query value (Kilo's ?path=), so the page is known by
  that address, which links in other pages use, while the copy is fetched from the index's address.
- "sMarkdownSuffix": what to add to a page's address for its Markdown copy; "" when the address already gives Markdown
  (Amp's /docs/markdown/ pages). The default is ".md".
- "bHtmlFallback": when the Markdown copy does not answer, or answers with a web page, the page itself is read instead,
  as the sitemap mode reads Kiro's. Antigravity and OpenCode list pages whose Markdown copies I could not see answer.
- "sCategoryMode": "subsections" (the heading under the section, for an index whose one section holds every page) and
  "path" (the longest key of "dPrefixCategory" that the page's path, after "sPathPrefix", begins with).
- "sSectionStrip": words to take off the front of every section name ("Grok Build — ").
- "sMode": "pagelist" (GitHub's docs, which list their pages through an interface and give each one as Markdown through
  another: "sPagePattern" picks the pages and "sFetchTemplate" makes each page's Markdown address) and "probe" (only
  asks the addresses in "lProbeUrls" and records what each answered in probe.txt, for a publisher whose documentation
  address I could not verify; it builds nothing, and the next delivery reads its log).
- "sSubIndexPattern" (version 7, 10 December 2026): the index lists section indexes as well as pages. JetBrains' llms.txt
  for IntelliJ IDEA names 28 pages and 27 section indexes (llms-<section>.txt, "Debug code (all pages)"), each listing that
  section's pages. An entry whose address matches the pattern is read as an index, to three levels, and its pages are
  filed under the section's own name (the entry's title without "(all pages)"); the section's front page goes under the
  same name. The expanded index is saved as llms.txt, the publisher's own as llms-top.txt and each section's as
  sub-<n>.txt, so the build reads it like any other.
Cursor is now Grok Build (SpaceXSI renamed it on 30 November 2026), so its guide is GrokBuild. Roo Code is not here: its
documentation address now leads to a notice that the extension was shut down on 15 May 2026.

CATEGORIES BY PAGE NAME (version 4, 29 November 2026). Hugging Face's Hub index lists all its 277 pages under one
heading, "Docs", so its own sections would make one category of everything. Its page names carry the subject in their
first word instead (spaces-gpus, datasets-viewer, security-tokens), so a product whose "sCategoryMode" is "prefix" is
grouped by that first word, read through its "dPrefixCategory"; a word not listed goes to "sPrefixDefault".

THE HOMER LAYOUT (version 3, 11 November 2026). Run it from the collection's folder (C:\AppHelpGuides), where the
collection's scripts\getLlmsGuide.cmd runs it from the kit; it is never copied into the collection. Harvests go in
data\harvests\<Name>Help, kept for the next build; the guides are written as <Name>.md and <Name>.htm at the
collection's top; the log is logs\<Collection>-getLlmsGuide-yyyyMMdd-HHmmss.log, in UTF-8 with a byte order mark and
Windows line endings. Version 2 wrote all three beside itself, so run from the kit it would have written guides into
the kit. The .htm is built by the kit's fixPages.py, so it has one level-one heading and the Homer encoding.
"""

import datetime, hashlib, html, importlib.util, io, logging, os, platform, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request

iMinimumWords, iRetries, iTimeoutSeconds = 15, 3, 60
nPauseSeconds = 1.0
sAccept = "text/markdown, text/plain;q=0.9, */*;q=0.1"
sLicense = ("The help text belongs to its publisher and is gathered here unchanged for accessible reading. "
              "This guide's own arrangement and wording are available under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).")
sMiscellaneous = "Miscellaneous"
sNewLine = "\r\n"
sPlaceholder = "\u0001"
sUserAgent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
sVersion = "8"
lPageFurniture = ["copy as markdown", "copy page", "edit on github", "edit this page", "next", "on this page", "previous",
                  "view as markdown", "was this page helpful?"]
# A code fence, as CommonMark defines one: a run of three or more backticks with no backtick after it on the line (so
# ``` [details].tsx``matches``` is inline code, not a fence), or three or more tildes.
reFence = re.compile(r"^\s*(`{3,}(?=[^`]*$)|~{3,})")

# Each product: where its index lives, how its sections become categories, and what is left out and why. A pattern
# is matched against the page's path (lower case, without .md); a section is matched against the index's own heading.
lProducts = [
    # THE CODING AGENTS SKILLS.SH NAMES (version 5, 9 December 2026). Each index was read on 9 December 2026 to choose
    # what is left out; a section or path not named here is kept, and the log names every page left out and why.
    {
        "sKey": "amp", "sName": "Amp", "sTitle": "Amp help", "sProduct": "Amp",
        "sIndexUrl": "https://ampcode.com/llms.txt", "sMode": "pages", "sCategoryMode": "headings",
        "sMarkdownSuffix": "", "bHtmlFallback": True,
        "lExcludeSections": [("Enterprise", "administrator material for organisations"),
                             ("Product", "product and news pages rather than help")],
        "lExcludePatterns": [(r"^(?!/docs/markdown(/|$))", "product and news pages rather than help"),
                             (r"(^|/)sdk(/|$)", "the Amp SDK, for calling Amp from programs"),
                             (r"(^|/)egress-ips$", "administrator material for organisations")],
        "sIntro": ("This guide holds the documentation Amp publishes for its coding agent, which works in the terminal, in "
                   "editors and in cloud machines it calls Orbs, gathered on {date} from the Markdown copies Amp publishes of "
                   "each page: {count} articles, in the publisher's own sections."),
        "sCaution": ("By default Amp does not ask before it runs a tool, so read the permission settings before you point it at "
                     "files you care about; its smart mode is billed by use."),
        "sSiblings": "The Claude, OpenAI Codex and Grok Build guides in this collection cover three other coding agents.",
    },
    {
        "sKey": "antigravity", "sName": "GoogleAntigravity", "sTitle": "Google Antigravity help", "sProduct": "Google Antigravity",
        "sIndexUrl": "https://antigravity.google/llms.txt", "sMode": "pages", "sCategoryMode": "subsections", "bHtmlFallback": True,
        "lExcludeSections": [("Core pages", "product and news pages rather than help"),
                             ("Machine-readable APIs", "files written for programs rather than people"),
                             ("Products", "product and news pages rather than help"),
                             ("Use cases", "product and news pages rather than help")],
        "lExcludeSubsections": [("Antigravity SDK", "the Antigravity SDK, for building agents in Python"),
                                ("Changelog", "release notes, which are history rather than help"),
                                ("Enterprise", "administrator material for organisations")],
        "lExcludePatterns": [(r"^(?!/docs(/|$))", "product and news pages rather than help"),
                             (r"^/docs/sdk(/|$)", "the Antigravity SDK, for building agents in Python"),
                             (r"^/docs/build-plugins$", "pages about writing plugins for other people"),
                             (r"^/docs/changelog(/|$)", "release notes, which are history rather than help"),
                             (r"^/docs/enterprise(/|$)", "administrator material for organisations")],
        "sIntro": ("This guide holds the documentation Google publishes for Antigravity, its coding agent for the desktop "
                   "(Antigravity 2.0), the terminal (the Antigravity CLI) and other editors, gathered on {date} from the pages "
                   "its llms.txt index lists: {count} articles, in the publisher's own sections. Google is moving Gemini CLI to "
                   "the Antigravity CLI, so this guide covers that change too."),
        "sCaution": "Antigravity's agents can run commands and browse for you, so read Permissions and Sandbox before giving one a large task.",
        "sSiblings": "The Gemini guide in this collection covers the Gemini app, and the Visual Studio Code guide covers the editor Antigravity's IDE is built on.",
    },
    {
        "sKey": "claudecode", "sName": "ClaudeCodeDocs", "sTitle": "Claude Code documentation", "sProduct": "Claude Code",
        "sIndexUrl": "https://code.claude.com/docs/llms.txt", "sMode": "pages", "sCategoryMode": "headings", "iHeadingDepth": 5,
        "lExcludeSections": [("Administration", "administrator material for organisations"),
                             ("Agent SDK", "the Agent SDK, for building agents in code"),
                             ("Indexes", "the same documentation translated into other languages")],
        "lExcludeSubsections": [("Create plugins", "pages about writing plugins for other people"),
                                ("Manage plugins for your organization", "administrator material for organisations"),
                                ("Mods", "pages about writing plugins for other people"),
                                ("Run a marketplace", "pages about writing plugins for other people")],
        "lExcludePatterns": [(r"^/docs/(?!en(/|$))", "the same documentation translated into other languages"),
                             (r"^/docs/en/agent-sdk(/|$)", "the Agent SDK, for building agents in code"),
                             (r"^/docs/en/(changelog|whats-new)(/|$)", "release notes, which are history rather than help")],
        "sIntro": ("This guide holds the documentation Anthropic publishes for Claude Code at code.claude.com, gathered on {date} "
                   "from the Markdown copies Anthropic publishes of each page: {count} articles, in the publisher's own sections. "
                   "The ClaudeCode guide in this collection holds the shorter help-centre articles about plans and limits."),
        "sCaution": "Claude Code edits files and runs commands, so read the permissions and sandboxing articles before you change its defaults.",
        "sSiblings": "The OpenAI Codex, Grok Build and Google Antigravity guides in this collection cover three other coding agents.",
    },
    {
        "sKey": "cline", "sName": "Cline", "sTitle": "Cline help", "sProduct": "Cline",
        "sIndexUrl": "https://docs.cline.bot/llms.txt", "sMode": "pages", "sCategoryMode": "path", "sPathPrefix": "/",
        "sPrefixDefault": "Getting started",
        "dPrefixCategory": {"best-practices": "Best practices", "cli": "The Cline CLI", "core-workflows": "Core workflows",
                            "customization": "Customization", "features": "Features", "getting-started": "Getting started",
                            "kanban": "Kanban", "mcp": "MCP servers", "provider-config": "Model providers",
                            "running-models-locally": "Model providers", "tools-reference": "Features",
                            "troubleshooting": "Troubleshooting", "usage": "Using Cline"},
        "lExcludeSections": [],
        "lExcludePatterns": [(r"^/(api|sdk)(/|$)", "the Cline API and SDK, for calling Cline from programs"),
                             (r"^/contributing(/|$)", "pages about changing Cline itself"),
                             (r"^/enterprise-solutions(/|$)", "administrator material for organisations")],
        "sIntro": ("This guide holds the documentation Cline publishes for its coding agent in Visual Studio Code, JetBrains "
                   "editors, the terminal and its desktop app, gathered on {date} from the Markdown copies Cline publishes of "
                   "each page: {count} articles, grouped by the part of the documentation each page is in."),
        "sCaution": "Cline asks before each action unless you turn on auto-approve; read that article before you do, and the billing articles before you buy credits.",
        "sSiblings": "The Visual Studio Code guide in this collection covers the editor Cline most often runs in.",
    },
    {
        "sKey": "codex", "sName": "OpenAICodex", "sTitle": "OpenAI Codex help", "sProduct": "OpenAI Codex",
        "sIndexUrl": "https://learn.chatgpt.com/docs/llms.txt", "sMode": "pages", "sCategoryMode": "headings",
        "lExcludeSections": [("Administration", "administrator material for organisations"),
                             ("Amazon Bedrock", "administrator material for organisations"),
                             ("App Server", "pages about building Codex into other programs"),
                             ("Build Plugins", "pages about writing plugins for other people"),
                             ("Codex Sdk", "the Codex SDK, for calling Codex from programs"),
                             ("Developers", "pages about building Codex into other programs"),
                             ("Documentation sets", "files written for programs rather than people"),
                             ("Enterprise", "administrator material for organisations"),
                             ("Mcp Server", "pages about building Codex into other programs"),
                             ("Open Source", "pages about changing Codex itself"),
                             ("Security Administration", "administrator material for organisations"),
                             ("Whats New", "release notes, which are history rather than help")],
        "lExcludePatterns": [(r"^/docs/enterprise(/|$)", "administrator material for organisations"),
                             (r"\.(json|txt|xml)$", "files written for programs rather than people"),
                             (r"^/videos$", "a list of videos")],
        "sIntro": ("This guide holds the documentation OpenAI publishes for Codex, its coding agent for the terminal, editors, "
                   "the Codex app and the cloud, gathered on {date} from the Markdown copies OpenAI publishes of each page: "
                   "{count} articles, in the publisher's own sections."),
        "sCaution": "Codex runs commands in a sandbox whose limits you set, so read Sandboxing and Permission modes before you widen them.",
        "sSiblings": "The ChatGPT guide in this collection covers the ChatGPT app and plans, which Codex shares.",
    },
    {
        "sKey": "copilot", "sName": "GitHubCopilot", "sTitle": "GitHub Copilot help", "sProduct": "GitHub Copilot",
        "sIndexUrl": "https://docs.github.com/api/pagelist/en/free-pro-team@latest", "sMode": "pagelist",
        "sPagePattern": r"^/en/copilot(/|$)", "sFetchTemplate": "https://docs.github.com/api/article/body?pathname={path}",
        "sCategoryMode": "path", "sPathPrefix": "/en/copilot/", "sPrefixDefault": "Getting started",
        "dPrefixCategory": {"concepts": "Concepts", "get-started": "Getting started", "how-tos": "How-to articles",
                            "reference": "Reference", "responsible-use": "Responsible use", "tutorials": "Tutorials"},
        "lExcludeSections": [],
        "lExcludePatterns": [(r"(enterprise|organization|organisation|administer|admin|policies|policy|allowlist|metrics|audit-log"
                              r"|seat|licens|azure|ghe-com|network-settings|content-exclusion|rolling-out|roll-out|spending|byok)",
                              "administrator material for organisations"),
                             (r"/(copilot-extensions|build-copilot-extensions|copilot-sdk|rest-api)(/|$)",
                              "pages about building on Copilot in code")],
        "sIntro": ("This guide holds the documentation GitHub publishes for GitHub Copilot on github.com, in the Copilot CLI and in "
                   "editors, gathered on {date} from the Markdown GitHub gives of each page: {count} articles, grouped by the kind of "
                   "page GitHub files each under."),
        "sCaution": "Copilot plans include a monthly allowance of AI credits, so read the plans and billing articles before you turn on paid models.",
        "sSiblings": ("The Visual Studio Code guide in this collection covers Copilot inside that editor at length, and the Copilot "
                      "guide covers Microsoft Copilot, a different product."),
    },
    {
        "sKey": "droid", "sName": "FactoryDroid", "sTitle": "Factory Droid help", "sProduct": "Factory Droid",
        "sIndexUrl": "https://docs.factory.com/llms.txt", "sMode": "pages", "sCategoryMode": "path", "sPathPrefix": "/",
        "sPrefixDefault": "Getting started",
        "dPrefixCategory": {"agent-effectiveness": "Agent readiness", "agent-readiness": "Agent readiness",
                            "automations": "Automations", "autonomy-and-safety": "Autonomy and safety",
                            "delegations": "Delegations", "droid-cli": "The Droid CLI", "droid-computers": "Droid Computers",
                            "droid-exec": "Droid Exec (headless)", "environments": "Environments", "factory-app": "The Factory app",
                            "harness": "Customizing Droid", "missions": "Missions", "model-independence": "Models",
                            "models": "Models", "opencompute": "Environments", "pricing": "Plans and pricing",
                            "welcome": "Getting started", "workstreams": "Workstreams"},
        "lExcludeSections": [("API Reference", "the Factory API, for calling Factory from programs"),
                             ("Changelog", "release notes, which are history rather than help"),
                             ("Developer resources", "files written for programs rather than people"),
                             ("Factory App settings changes", "release notes, which are history rather than help")],
        "lExcludePatterns": [(r"^/(api-reference|sdk)(/|$)", "the Factory API and SDK, for calling Factory from programs"),
                             (r"^/(benchmarks|changelog|preview)(/|$)", "release notes, which are history rather than help"),
                             (r"^/enterprise(/|$)", "administrator material for organisations")],
        "sIntro": ("This guide holds the documentation Factory publishes for Droid, its coding agent for the terminal, the Factory "
                   "app and cloud computers, gathered on {date} from the Markdown copies Factory publishes of each page: {count} "
                   "articles, grouped by the part of the documentation each page is in."),
        "sCaution": "Droid's autonomy level decides what it does without asking, so read Autonomy and safety before you raise it.",
        "sSiblings": "The Claude, OpenAI Codex and Grok Build guides in this collection cover three other coding agents.",
    },
    {
        "sKey": "expo", "sName": "Expo", "sTitle": "Expo help", "sProduct": "Expo",
        "sIndexUrl": "https://docs.expo.dev/llms.txt", "sMode": "pages", "sCategoryMode": "headings",
        "lExcludeSections": [("Expo SDK", "the Expo SDK and library reference, written for programmers calling it from code"),
                             ("Third-party libraries", "the Expo SDK and library reference, written for programmers calling it from code"),
                             ("Expo UI", "the Expo SDK and library reference, written for programmers calling it from code"),
                             ("Expo Modules API", "the Expo Modules API, for writing native modules"),
                             ("Technical specs", "Expo's protocol specifications")],
        "lExcludePatterns": [(r"^/versions/latest/sdk(/|$)", "the Expo SDK and library reference, written for programmers calling it from code"),
                             (r"^/modules(/|$)", "the Expo Modules API, for writing native modules"),
                             (r"^/technical-specs(/|$)", "Expo's protocol specifications"),
                             (r"^/more/create-expo-module$", "the Expo Modules API, for writing native modules"),
                             (r"^/eas/workflows/rest-api$", "programming interfaces"),
                             (r"^/debugging/create-devtools-plugins$", "pages about writing plugins for other developers"),
                             (r"^/config-plugins/development-for-libraries$", "pages about writing plugins for other developers"),
                             (r"^/accounts/(sso|audit-logs)$", "administrator material for organisations"),
                             (r"^/llms$", "the page about these machine-readable files")],
        "sIntro": ("This guide holds the documentation Expo publishes for building, testing and publishing apps with Expo and its "
                   "cloud services (EAS), gathered on {date} from the Markdown copies Expo publishes of each page: {count} articles, "
                   "in the publisher's own sections."),
        "sCaution": ("To make an app by directing an AI coding agent, start with the Build with AI tutorial; Expo's cloud builds "
                     "are billed by use beyond the free plan, so read the billing articles before running many builds."),
        "sSiblings": "The Android Studio and Visual Studio Code guides in this collection cover two tools Expo projects are often opened in.",
    },
    {
        # goose's llms.txt lists only eleven pages; its documentation map lists every guide, by relative address.
        "sKey": "goose", "sName": "Goose", "sTitle": "goose help", "sProduct": "goose",
        "sIndexUrl": "https://goose-docs.ai/goose-docs-map.md", "sMode": "pages", "sCategoryMode": "path",
        "bRelativeLinks": True, "sPathPrefix": "/docs/", "sPrefixDefault": "Guides",
        "dPrefixCategory": {"getting-started": "Getting started", "guides": "Guides",
                            "guides/context-engineering": "Context engineering", "guides/interactive-chat": "Interactive chat",
                            "guides/managing-tools": "Managing tools", "guides/recipes": "Recipes",
                            "guides/security": "Security", "guides/sessions": "Sessions"},
        "lExcludeSections": [("oi-kit", "oi-kit, a kit for building goose into other programs")],
        "lExcludePatterns": [(r"^/docs/oi-kit(/|$)", "oi-kit, a kit for building goose into other programs")],
        "sIntro": ("This guide holds the documentation the goose project publishes for goose, an open-source agent for the "
                   "desktop and the terminal, gathered on {date} from the Markdown copies listed in its documentation map: "
                   "{count} articles, grouped by the part of the guides each page is in. goose began at Block and is now run "
                   "by the Agentic AI Foundation at the Linux Foundation."),
        "sCaution": "goose works with the model provider you choose and bills nothing itself; read Permissions before letting it act without asking.",
        "sSiblings": "The Ollama guide in this collection covers running a model on your own computer, which goose can use.",
    },
    # JETBRAINS (10 December 2026, Jamal: "Jet Brains"). JetBrains makes a dozen IDEs; IntelliJ IDEA is the one the others
    # are built from, and since 2025.3 a single product for Java, Kotlin and the web, so its documentation is the guide.
    # Its llms.txt lists section indexes (version 7, "sSubIndexPattern"); each page's Markdown is at its .html.md address.
    {
        "sKey": "intellij", "sName": "IntelliJIDEA", "sTitle": "IntelliJ IDEA help", "sProduct": "IntelliJ IDEA",
        "sIndexUrl": "https://www.jetbrains.com/help/idea/llms.txt", "sMode": "pages", "sCategoryMode": "headings",
        "sSubIndexPattern": r"/help/idea/llms-[^/]+\.txt$", "sMarkdownSuffix": "", "bHtmlFallback": True,
        "lExcludeSections": [],
        "lExcludePatterns": [(r"/new-in-this-release\.html$", "release notes, which are history rather than help"),
                             (r"^(?!/help/idea/)", "pages of other JetBrains products, which have documentation of their own")],
        "sIntro": ("This guide holds the documentation JetBrains publishes for IntelliJ IDEA, its integrated development "
                   "environment and the base of its other IDEs (PyCharm, WebStorm, Rider and the rest share most of what is "
                   "here), gathered on {date} from the Markdown copy of each page its llms.txt index lists: {count} articles, "
                   "in the publisher's own sections. Its Accessibility page and its Shortcuts section are the places to start "
                   "with a screen reader."),
        "sCaution": "IntelliJ IDEA's AI features send code to JetBrains' service or another provider you choose; read AI before turning them on.",
        "sSiblings": "The Visual Studio Code guide in this collection covers another editor, and the coding agent guides (Claude, OpenAI Codex, Grok Build) cover agents that work inside JetBrains IDEs.",
    },
    # LINEAR (10 December 2026): issue tracking and project planning. Its llms.txt has four sections, and every page on
    # linear.app answers as Markdown with .md added. Documentation and Learn are help; Website is the company's own pages
    # and Developers its programming interfaces, so both are left out.
    {
        "sKey": "linear", "sName": "Linear", "sTitle": "Linear help", "sProduct": "Linear",
        "sIndexUrl": "https://linear.app/llms.txt", "sMode": "pages", "sCategoryMode": "headings", "bHtmlFallback": True,
        "lExcludeSections": [("Website", "the company's own pages rather than help"),
                             ("Developers", "Linear's programming interfaces, for programmers")],
        "lExcludePatterns": [(r"^(?!/(docs|learn)(/|$))", "the company's own pages rather than help"),
                             (r"^/developers(/|$)", "Linear's programming interfaces, for programmers")],
        "sIntro": ("This guide holds the documentation Linear publishes for its issue tracker and project planning tool, "
                   "gathered on {date} from the Markdown copy of each page its llms.txt index lists: {count} articles, in "
                   "the publisher's own sections, Documentation and Learn."),
        "sCaution": "Linear is driven by keyboard shortcuts; its Documentation lists them, and Control+K (Command+K on a Mac) opens its command menu.",
        "sSiblings": "The Jira and Confluence guides in this collection cover Atlassian's tools for the same kind of work.",
    },
    # MOTION (16 December 2026, Jamal: "something called Motion or Notion"; both are gathered). Motion's AI calendar,
    # task and project tool publishes its help centre with GitBook, which gives an llms.txt index at
    # usemotion.com/help/llms.txt and a Markdown copy of every page with .md added. Saved revisions of a page
    # (/help/~/revisions/...) are left out, since the current page is the one to read.
    {
        "sKey": "motion", "sName": "Motion", "sTitle": "Motion help", "sProduct": "Motion",
        "sIndexUrl": "https://www.usemotion.com/help/llms.txt", "sMode": "pages", "sCategoryMode": "headings", "bHtmlFallback": True,
        "lExcludeSections": [],
        "lExcludePatterns": [(r"/~/", "saved revisions and GitBook's own pages, not the current help")],
        "sIntro": ("This guide holds the help centre Motion publishes for its AI calendar, task and project tool, gathered on "
                   "{date} from the Markdown copy of each page its llms.txt index lists: {count} articles, in the publisher's "
                   "own sections."),
        "sCaution": "Motion's AI Chat opens with Alt+Space in its Windows desktop app and Control+Space in a browser, per its quick start article.",
        "sSiblings": "The Notion guide in this collection covers another workspace for notes, tasks and projects.",
    },
    # SAP CONCUR (10 December 2026, Jamal: "Concur (for receipts)"). A probe only: its community's robots.txt refuses
    # every crawler but named search engines and AI bots, SAP's Help Portal refused a fetch, and the help inside Concur
    # needs a company sign-in. The probe records what each likely address gives this computer, so the next step can
    # write a gatherer or refuse with evidence.
    {
        "sKey": "concur", "sName": "Concur", "sTitle": "SAP Concur help", "sProduct": "SAP Concur",
        "sIndexUrl": "https://help.sap.com/docs/concur-expense", "sMode": "probe", "bProbeSave": True,
        "lProbeUrls": ["https://help.sap.com/docs/concur-expense",
                       "https://help.sap.com/docs/concur-expense?locale=en-US",
                       "https://help.sap.com/doc/f33c7832099044af81f8844f9415d676/2022_02/en-US/index.html",
                       "https://www.concurtraining.com/toolkit/en/getting-started/end-user",
                       "https://www.concur.com/resources/concur-expense-end-user-resources",
                       "https://community.concur.com/t5/Support-and-FAQs/How-Do-I-Email-Receipts-to-SAP-Concur/ba-p/16749"],
        "lExcludeSections": [], "lExcludePatterns": [],
        "sIntro": "", "sCaution": "", "sSiblings": "",
    },
    {
        "sKey": "grokbuild", "sName": "GrokBuild", "sTitle": "Grok Build help", "sProduct": "Grok Build",
        "sIndexUrl": "https://docs.grok.com/llms.txt", "sMode": "pages", "sCategoryMode": "headings",
        "sSectionStrip": "Grok Build — ",
        "lExcludeSections": [("Agent SDK", "the Agent SDK, for building agents in code"),
                             ("API", "the SpaceXSI API, for programmers"), ("API Reference", "the SpaceXSI API, for programmers"),
                             ("Cookbook", "the SpaceXSI API, for programmers"),
                             ("Grok", "Grok and Grok Bot, which have guides of their own"),
                             ("Grok Bot", "Grok and Grok Bot, which have guides of their own"),
                             ("Grok Build — SDK and API", "the Agent SDK, for building agents in code"),
                             ("Grok Build — Teams & Enterprise", "administrator material for organisations"),
                             ("Machine-readable resources", "files written for programs rather than people"),
                             ("Optional", "files written for programs rather than people")],
        "lExcludePatterns": [(r"^/(cookbook|developers)(/|$)", "the SpaceXSI API, for programmers"),
                             (r"^/(grok|grok-bot)(/|$)", "Grok and Grok Bot, which have guides of their own"),
                             (r"\.(json|txt|xml)$", "files written for programs rather than people")],
        "sIntro": ("This guide holds the documentation SpaceXSI publishes for Grok Build, the coding agent known as Cursor until "
                   "30 November 2026, for its desktop app, its terminal app and cloud agents, gathered on {date} from the Markdown "
                   "copies SpaceXSI publishes of each page: {count} articles, in the publisher's own sections. The X Subscription "
                   "section is kept because it answers account and billing questions for Grok Build users, such as having more "
                   "than one Cursor account."),
        "sCaution": "Grok Build still uses models from several companies, billed by use beyond a plan's allowance, so read Models and pricing before you choose one.",
        "sSiblings": "The Grok and Grok Bot guides in this collection cover SpaceXSI's assistant and its agent for everyday work.",
    },
    {
        "sKey": "hermes", "sName": "HermesAgent", "sTitle": "Hermes Agent help", "sProduct": "Hermes Agent",
        "sIndexUrl": "https://hermes-agent.nousresearch.com/docs/llms.txt",
        "sFullUrl": "https://hermes-agent.nousresearch.com/docs/llms-full.txt",
        "sMode": "full", "sCategoryMode": "headings", "sSourcePrefix": "website/docs/", "sPathPrefix": "/docs/",
        "dPrefixCategory": {"getting-started": "Getting Started", "user-guide": "Using Hermes", "guides": "Guides & Tutorials",
                            "integrations": "Integrations", "reference": "Reference"},
        "lExcludeSections": [("Developer Guide", "the Developer Guide, about changing Hermes itself"),
                             ("More", "the community stories page, which quotes other people's posts")],
        "lExcludePatterns": [(r"^/docs/developer-guide(/|$)", "the Developer Guide, about changing Hermes itself"),
                             (r"^/docs/user-stories$", "the community stories page, which quotes other people's posts"),
                             (r"^/docs/guides/python-library$", "pages about building Hermes into other programs"),
                             (r"^/docs/user-guide/features/extending-the-dashboard$", "pages about building Hermes into other programs"),
                             (r"(^|/)(zh-hans|i18n)(/|$)", "translated editions")],
        "sIntro": ("This guide holds the documentation Nous Research publishes for Hermes Agent, gathered on {date} from the "
                   "single Markdown file Nous Research publishes for this purpose: {count} articles, in the publisher's own sections."),
        "sCaution": ("Hermes changes quickly, so treat this as a snapshot; it runs commands and can act through your accounts, "
                     "so read Security before connecting it to anything."),
        "sSiblings": ("The OpenClaw and Claude guides in this collection cover two of the agents Hermes can import its setup from, "
                      "and the Ollama guide covers running a model on your own computer."),
    },
    {
        "sKey": "huggingface", "sName": "HuggingFace", "sTitle": "Hugging Face help", "sProduct": "Hugging Face",
        "sIndexUrl": "https://huggingface.co/docs/hub/llms.txt", "sMode": "pages", "sCategoryMode": "prefix",
        "sPathPrefix": "/docs/hub/", "sPrefixDefault": "Using the Hub",
        "dPrefixCategory": {"billing": "Plans and billing", "data": "Datasets", "datasets": "Datasets", "hardware": "Plans and billing",
                            "model": "Models", "models": "Models", "organizations": "Organizations", "pro": "Plans and billing",
                            "rate": "Plans and billing", "repositories": "Repositories", "security": "Security", "spaces": "Spaces",
                            "storage": "Storage", "xet": "Storage"},
        # WHAT IS LEFT OUT, by the collection's rules (29 November 2026, read from the index that day). The Hub's
        # documentation mixes three readers: people using the web site, programmers, and administrators. Kept: the web
        # site's own work -- accounts, repositories, model and dataset cards, the dataset viewer, Spaces settings and
        # hardware, organizations, security, storage, plans. Left out: each library's integration page and the data
        # tools read from code; the programming interfaces, webhooks, Jobs and agents; building a Space with an SDK;
        # single sign-on and other Enterprise administration; and the model card research write-ups, which study cards
        # rather than help anyone write one.
        "lExcludeSections": [],
        "lExcludePatterns": [
            (r"^/docs/hub/(adapters|allennlp|asteroid|bertopic|diffusers|espnet|fastai|flair|keras|tf-keras|mlx|mlx-image|ml-agents"
             r"|open_clip|paddlenlp|peft|rl-baselines3-zoo|sample-factory|sentence-transformers|setfit|span_marker|spacy|speechbrain"
             r"|stable-baselines3|stanza|timm|transformers|transformers-js|unity-sentis|tensorboard|dduf|gguf(-[a-z0-9-]+)?"
             r"|[a-z]+-libraries|models-adding-libraries)$", "pages about using the Hub from one programming library"),
            (r"^/docs/hub/datasets-(pandas|polars(-[a-z-]+)?|duckdb(-[a-z-]+)?|dask|spark|pyarrow|daft|fiftyone|argilla|distilabel"
             r"|lance|webdataset|fenic|embedding-atlas|data-designer|streaming)$", "pages about reading datasets from code"),
            (r"^/docs/hub/(api|spaces-api-endpoints|programmatic-user-access-control|oauth|spaces-oauth|webhooks(-[a-z-]+)?"
             r"|jobs(-[a-z-]+)?|agents(-[a-z-]+)?|agent-traces|session-traces-format|repositories-github-actions)$",
             "programming interfaces, automation and agents, written for programmers"),
            (r"^/docs/hub/(spaces-sdks-[a-z0-9-]+|spaces-github-actions|spaces-circleci|spaces-run-with-docker|spaces-dependencies"
             r"|spaces-config-reference|spaces-handle-url-parameters|spaces-using-opencv|spaces-dev-mode|spaces-get-user-plan"
             r"|spaces-mcp-servers|container-images|trusted-publishers)$", "pages about writing the code of a Space"),
            (r"^/docs/hub/(enterprise(-[a-z-]+)?|security-sso(-[a-z0-9-]+)?|audit-logs|security-resource-groups|advanced-compute-options)$",
             "administrator material for organisations"),
            (r"^/docs/hub/(storage-buckets-(s3|integrations|access)|models-inference|models-widgets(-[a-z-]+)?|eval-results"
             r"|leaderboard-data-guide|local-cache|xet/telemetry)$", "pages about reaching the Hub from code"),
            (r"^/docs/hub/(blog-articles|enterprise-blog-articles)$", "lists of blog posts"),
            (r"^/docs/hub/model-cards?-(guidebook|landscape-analysis|user-studies|appendix|annotated)$",
             "research write-ups about model cards"),
        ],
        "sIntro": ("This guide holds the documentation Hugging Face publishes for the Hugging Face Hub, its web site for sharing AI "
                   "models, datasets and demonstration apps (Spaces), gathered on {date} from the Markdown copies Hugging Face "
                   "publishes of each page: {count} articles, grouped by the subject each page's name begins with."),
        "sCaution": ("A model, dataset or Space is public unless you make it private, and a Space on paid hardware is billed while "
                     "it runs, so read the settings and billing articles before you upload or upgrade."),
        "sSiblings": ("The Zenodo, OSF and Figshare guides in this collection cover three other places to share research data, and "
                      "the OpenAIRE guide covers the European service that gathers them."),
    },
    {
        # Kilo's llms.txt is an index followed by the text of every page; the index ends at the first "## Source:" line,
        # and each page's Markdown comes from Kilo's raw-markdown address on another host.
        "sKey": "kilo", "sName": "KiloCode", "sTitle": "Kilo Code help", "sProduct": "Kilo Code",
        "sIndexUrl": "https://kilo.ai/docs/llms.txt", "sMode": "pages", "sCategoryMode": "headings",
        "sStopAt": r"^## Source:", "lHosts": ["kilocode-docs.vercel.app"], "sKeyQuery": "path",
        "sEmbeddedMarker": r"^## Source:[ \t]*(\S+)[ \t]*$",
        "sCanonicalBase": "https://kilo.ai/docs",
        "lExcludeSections": [("Contributing", "pages about changing Kilo Code itself"),
                             ("Gateway", "the Kilo Gateway, a service programs call")],
        "lExcludePatterns": [(r"^/docs/(contributing|gateway)(/|$)", "pages about changing Kilo Code itself or calling it from programs")],
        "sIntro": ("This guide holds the documentation Kilo publishes for Kilo Code, its open-source coding agent for Visual Studio "
                   "Code, JetBrains editors, the terminal and the web, gathered on {date} from the Markdown file Kilo publishes of "
                   "its whole documentation: {count} articles, in the publisher's own sections."),
        "sCaution": "Kilo Code reaches hundreds of models with their own prices, so read the provider and billing articles before choosing one.",
        "sSiblings": "The Cline guide in this collection covers the agent Kilo Code began from, and the Visual Studio Code guide covers the editor it runs in.",
    },
    {
        "sKey": "kiro", "sName": "Kiro", "sTitle": "Kiro help", "sProduct": "Kiro",
        "sIndexUrl": "https://kiro.dev/sitemap.xml", "sMode": "sitemap", "sCategoryMode": "tree", "sPagePattern": r"^/docs(/|$)",
        "dSectionRoots": {"IDE": "/docs", "CLI": "/docs/cli", "Web": "/docs/web", "Shared": "/docs"},
        "dSectionLabels": {"IDE": "Kiro IDE", "CLI": "Kiro CLI", "Web": "Kiro Web", "Shared": "Account, billing and privacy"},
        "lSharedPrefixes": ["/docs/billing", "/docs/enterprise", "/docs/models", "/docs/privacy-and-security", "/docs/migrating-from-q-developer"],
        "lExcludeSections": [],
        "lExcludePatterns": [(r"^/docs/enterprise(/|$)", "administrator material for organisations"),
                             (r"^/docs/cli/mcp/registry$", "administrator material for organisations")],
        "sIntro": ("This guide holds the documentation Amazon publishes for Kiro, its coding agent for the desktop (the Kiro IDE), "
                   "the terminal (the Kiro CLI, which replaced the Amazon Q Developer CLI) and the browser (Kiro Web), gathered on "
                   "{date} from Kiro's documentation web pages: {count} articles. Kiro also publishes Markdown copies and an index for "
                   "machine reading, but its robots.txt asks automated readers to leave those alone, so the ordinary pages listed in its "
                   "sitemap were read instead. The categories follow Kiro's page tree."),
        "sCaution": "Kiro meters its work in credits, and the billing articles explain what happens when a plan's credits run out.",
        "sSiblings": ("The Claude Code, OpenAI Codex and Google Antigravity guides in this collection cover three other coding "
                      "agents, and the Visual Studio Code guide covers the editor Kiro is built on."),
    },
    {
        "sKey": "opencode", "sName": "OpenCode", "sTitle": "OpenCode help", "sProduct": "OpenCode",
        "sIndexUrl": "https://opencode.ai/docs/llms.txt", "sMode": "pages", "sCategoryMode": "headings", "bHtmlFallback": True,
        "lExcludeSections": [("Build", "pages about building on OpenCode in code: plugins, the client, the SDK and the server")],
        "lExcludeSubsections": [("API", "the OpenCode Console API, for programs")],
        "lExcludePatterns": [(r"^/docs/build(/|$)", "pages about building on OpenCode in code: plugins, the client, the SDK and the server"),
                             (r"^/docs/console/api(/|$)", "the OpenCode Console API, for programs")],
        "sIntro": ("This guide holds the documentation the OpenCode project publishes for OpenCode version 2, its open-source coding "
                   "agent for the terminal, the desktop and phones, gathered on {date} from the pages its documentation index lists: "
                   "{count} articles, in the publisher's own sections."),
        "sCaution": "OpenCode version 2 is new and its project warns that things may change, so treat this guide as a snapshot.",
        "sSiblings": "The Ollama guide in this collection covers running a model on your own computer, which OpenCode can use.",
    },
    {
        # TRAE'S DOCUMENTATION WAS NOT VERIFIED (9 December 2026): its llms.txt is an empty page and docs.trae.ai did not
        # answer a reader of robots.txt, though other publishers link to docs.trae.ai/ide/... pages. So Trae is probed
        # first; the next delivery writes its gatherer from what probe.txt shows.
        "sKey": "trae", "sName": "Trae", "sTitle": "Trae help", "sProduct": "TRAE",
        # THE ARCOSITE MODE (version 6, third step). The second probe found each article's text inside its own app
        # page, as data in window._ROUTER_DATA.loaderData.layout.docDetail, and the page tree in busStructure on every
        # page; gatherArcosite reads both. The tree is the IDE documentation's, in English.
        "sMode": "arcosite", "sIndexUrl": "https://docs.trae.ai/ide/what-is-trae?_lang=en", "sPageBase": "https://docs.trae.ai/ide",
        "sLang": "en", "sLooseSection": "Updates and support", "sCategoryMode": "headings",
        "lExcludeSections": [("Policies", "the legal notices and policies, including a 45,000-word list of open-source licences")],
        "lExcludePatterns": [],
        "sIntro": ("This guide holds the documentation ByteDance publishes for TRAE, its AI coding app for the desktop, "
                   "web and mobile, gathered on {date} from the TRAE documentation site: {count} articles, in the "
                   "publisher's own sections."),
        "sCaution": "TRAE's plans limit how much you can use its models each month, so read Plans and billing before relying on it for long tasks.",
        "sSiblings": "The Visual Studio Code guide in this collection covers the editor TRAE is built on, and its extensions work in TRAE.",
    },
    {
        "sKey": "windsurf", "sName": "Windsurf", "sTitle": "Windsurf help", "sProduct": "Windsurf",
        "sIndexUrl": "https://docs.windsurf.com/llms.txt", "sMode": "pages", "sCategoryMode": "path", "sPathPrefix": "/",
        "sPrefixDefault": "The Windsurf editor",
        "dPrefixCategory": {"autocomplete": "Autocomplete and Tab", "best-practices": "Best practices", "chat": "Cascade",
                            "command": "Command", "context-awareness": "Context awareness",
                            "plugins": "Plugins for other editors", "security": "Security and privacy",
                            "tab": "Autocomplete and Tab", "troubleshooting": "Troubleshooting", "windsurf": "The Windsurf editor",
                            "windsurf/cascade": "Cascade"},
        "lExcludeSections": [("Optional", "blog posts, the support form and the community chat, which are not help pages")],
        "lExcludePatterns": [(r"(^|/)(enterprise|sso|scim|rbac|analytics|audit-logs?)(-|/|$)", "administrator material for organisations")],
        "sIntro": ("This guide holds the documentation Cognition publishes for Windsurf, its coding editor and its plugins for other "
                   "editors, gathered on {date} from the Markdown copies Windsurf publishes of each page: {count} articles, grouped by "
                   "the part of the documentation each page is in. Some of these pages now name docs.devin.ai as their home, so "
                   "Windsurf may be moving under the Devin name."),
        "sCaution": "Windsurf's Cascade agent can run commands; read its settings for auto-execution before you turn that on.",
        "sSiblings": "The Visual Studio Code guide in this collection covers the editor Windsurf is built on.",
    },
    {
        "sKey": "zed", "sName": "Zed", "sTitle": "Zed help", "sProduct": "Zed",
        "sIndexUrl": "https://zed.dev/docs/llms.txt", "sMode": "pages", "sCategoryMode": "headings",
        "lExcludeSections": [("Developing Zed", "pages about changing Zed itself"),
                             ("Zed Business", "administrator material for organisations")],
        "lExcludePatterns": [(r"^/docs/(nightly|preview)(/|$)", "the preview and nightly editions of these pages"),
                             (r"^/docs/extensions/developing", "pages about writing extensions for other people")],
        "sIntro": ("This guide holds the documentation Zed Industries publishes for Zed, its open-source code editor with built-in "
                   "AI agents, gathered on {date} from the Markdown copies Zed publishes of each page: {count} articles, in the "
                   "publisher's own sections."),
        "sCaution": "Zed's agent features can use paid models, so read the AI and billing articles before you turn them on.",
        "sSiblings": "The Visual Studio Code guide in this collection covers another editor with built-in AI agents.",
    },
]


def startLog(sRoot):
    """Opens this run's log in the collection's logs folder and records the environment."""
    sLogs = os.path.join(sRoot, "logs")
    os.makedirs(sLogs, exist_ok=True)
    sStamp = time.strftime("%Y%m%d-%H%M%S")
    sCollection = os.path.basename(sRoot.rstrip("\\/")) or "Guides"
    sPath = os.path.join(sLogs, "%s-getLlmsGuide-%s.log" % (sCollection, sStamp))
    iSame = 2
    while os.path.exists(sPath):
        sPath = os.path.join(sLogs, "%s-getLlmsGuide-%s-%d.log" % (sCollection, sStamp, iSame))
        iSame += 1
    oHandler = logging.StreamHandler(io.open(sPath, "w", encoding="utf-8-sig", newline="\r\n", errors="backslashreplace"))
    oHandler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logging.getLogger().addHandler(oHandler)
    logging.getLogger().setLevel(logging.INFO)
    logging.info("getLlmsGuide.py version %s", sVersion)
    logging.info("script %s; Python %s (%s) on %s", os.path.abspath(__file__), platform.python_version(), sys.executable, platform.platform())
    logging.info("working directory %s; command line: %s", os.getcwd(), " ".join(sys.argv))
    logging.info("settings: pause %.1f s, timeout %d s, retries %d, minimum words %d, user agent %s",
                 nPauseSeconds, iTimeoutSeconds, iRetries, iMinimumWords, sUserAgent)
    return sPath


def say(sText):
    """One succinct console line, flushed at once so a long run is never mistaken for a hang."""
    sys.stdout.write(sText + "\n")
    sys.stdout.flush()


def readText(sPath):
    """A saved file's text, whatever its encoding."""
    binBody = io.open(sPath, "rb").read()
    for sEncoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try: return binBody.decode(sEncoding)
        except UnicodeDecodeError: continue
    return binBody.decode("utf-8", "replace")


def writeText(sPath, sText):
    """Writes in the Homer encoding: UTF-8 with a byte order mark and Windows line endings."""
    sBody = sText.replace("\r\n", "\n").replace("\n", sNewLine)
    io.open(sPath, "wb").write(b"\xef\xbb\xbf" + sBody.encode("utf-8"))


def fetchText(sUrl, sWanted=sAccept):
    """Fetches one address, retrying a busy or failing host. Returns (status, text); status 0 means no answer."""
    for iAttempt in range(1, iRetries + 1):
        nStart = time.time()
        oRequest = urllib.request.Request(sUrl, headers={"User-Agent": sUserAgent, "Accept": sWanted})
        try:
            with urllib.request.urlopen(oRequest, timeout=iTimeoutSeconds) as oResponse:
                binBody = oResponse.read()
                sText = binBody.decode(oResponse.headers.get_content_charset() or "utf-8", "replace")
                logging.info("GET %s -> %d, %d bytes, %.1f s, %s", sUrl, oResponse.status, len(binBody), time.time() - nStart,
                             oResponse.headers.get("Content-Type", ""))
                return oResponse.status, sText
        except urllib.error.HTTPError as oError:
            logging.warning("GET %s -> %d (attempt %d of %d), %.1f s", sUrl, oError.code, iAttempt, iRetries, time.time() - nStart)
            if oError.code not in (429, 500, 502, 503, 504): return oError.code, ""
        except Exception as oError:
            logging.warning("GET %s failed (attempt %d of %d): %s: %s", sUrl, iAttempt, iRetries, type(oError).__name__, oError)
        time.sleep(nPauseSeconds * 5 * iAttempt)
    return 0, ""


def getRobots(dRobots, sUrl):
    """The robots rules for all agents on an address's host, read once per host: a list of (allowed, pattern)."""
    oParts = urllib.parse.urlsplit(sUrl)
    sHost = oParts.scheme + "://" + oParts.netloc
    if sHost in dRobots: return dRobots[sHost]
    iStatus, sText = fetchText(sHost + "/robots.txt")
    lRules = []
    # A WEB PAGE IS NOT A ROBOTS FILE (version 6): docs.trae.ai answers every address, robots.txt included, with its
    # 1.9 MB app page, which the log once copied line by line. Such an answer is noted in one line and holds no rules.
    if iStatus == 200 and re.match(r"[\s\ufeff]*(<!doctype|<html)", sText, re.I):
        logging.info("robots.txt %s: answered with a web page (%d characters), so there are no rules and nothing is refused", sHost, len(sText))
    elif iStatus == 200:
        for sLine in sText.splitlines()[:80]:
            if sLine.strip(): logging.info("robots.txt %s: %s", sHost, sLine.strip())
        # Python's own robots parser ignores the * and $ wildcards that hosts now use ("Disallow: /docs/*.md"), so the
        # rules for all agents are read here: the longest matching pattern wins, and Allow wins a tie.
        bForAll, bInRules = False, False
        for sLine in sText.splitlines():
            sLine = sLine.split("#", 1)[0].strip()
            if ":" not in sLine: continue
            sField, sValue = [s.strip() for s in sLine.split(":", 1)]
            sField = sField.lower()
            if sField == "user-agent":
                if bInRules: bForAll, bInRules = False, False
                if sValue == "*": bForAll = True
            elif sField in ("allow", "disallow"):
                bInRules = True
                if bForAll and sValue: lRules.append((sField == "allow", sValue))
    else:
        logging.info("robots.txt %s: none (status %d), so nothing is refused", sHost, iStatus)
    dRobots[sHost] = lRules
    return lRules


def robotsAllow(lRules, sPathAndQuery):
    """Whether a path is allowed under robots rules with wildcards: the longest matching pattern decides."""
    iBest, bAllowed = -1, True
    for bAllow, sPattern in lRules:
        sRegex = "".join(".*" if sChar == "*" else re.escape(sChar) for sChar in sPattern.rstrip("$"))
        if sPattern.endswith("$"): sRegex += "$"
        if not re.match(sRegex, sPathAndQuery): continue
        if len(sPattern) > iBest or (len(sPattern) == iBest and bAllow): iBest, bAllowed = len(sPattern), bAllow
    return bAllowed


def mayFetch(dRobots, sUrl):
    """Whether robots.txt lets any agent fetch this address."""
    oParts = urllib.parse.urlsplit(sUrl)
    return robotsAllow(getRobots(dRobots, sUrl), (oParts.path or "/") + ("?" + oParts.query if oParts.query else ""))


def keyOfUrl(sUrl):
    """A page's identity: its path in lower case, without .md, /index or a trailing slash."""
    sPath = urllib.parse.urlsplit(sUrl).path.lower()
    sPath = re.sub(r"\.mdx?$", "", sPath)
    sPath = re.sub(r"/index$", "", sPath)
    return sPath.rstrip("/") or "/"


def parseIndex(sText, dProduct=None):
    """The entries of an llms.txt: title, address, section and subsection, in the publisher's order. A product may let
    the index link by relative address, reach deeper headings, or stop where the index ends (version 5)."""
    dProduct = dProduct or {}
    iDepth = dProduct.get("iHeadingDepth", 3)
    bRelative = dProduct.get("bRelativeLinks", False)
    sBase = dProduct.get("sIndexUrl", "")
    if sText.count("\n") < 20:
        # Some indexes arrive with their line breaks flattened to spaces; restore one entry per line.
        sText = re.sub(r"\s+(#{2,3} )", r"\n\1", sText)
        sText = re.sub(r"\s+- \[", "\n- [", sText)
    lEntries, sSection, lChain = [], "", []
    sTarget = r"([^)\s]+)" if bRelative else r"(https?://[^)\s]+)"
    for sLine in sText.splitlines():
        if dProduct.get("sStopAt") and re.match(dProduct["sStopAt"], sLine): break
        # A heading that is itself a link is an entry (goose's map gives each page as "### [Hooks](docs/...md)").
        oEntry = re.match(r"^\s*(?:[-*]|#{2,6})\s+\[([^\]]+)\]\(" + sTarget + r"\)", sLine)
        if not oEntry:
            oHeading = re.match(r"^(#{2,%d})\s+(.+?)\s*$" % max(iDepth, 2), sLine)
            if oHeading:
                iLevel = len(oHeading.group(1))
                if iLevel == 2: sSection, lChain = oHeading.group(2), []
                else: lChain = lChain[:iLevel - 3] + [""] * max(0, iLevel - 3 - len(lChain)) + [oHeading.group(2)]
                continue
            continue
        sUrl = oEntry.group(2)
        if sUrl.startswith("#") or sUrl.startswith(("mailto:", "tel:")): continue
        if bRelative: sUrl = urllib.parse.urljoin(sBase, sUrl)
        if not re.match(r"^https?://", sUrl): continue
        lHeads = [s for s in lChain if s]
        lEntries.append({"sTitle": oEntry.group(1).replace("\\\"", "\"").strip(), "sUrl": sUrl, "sSection": sSection,
                         "sSubsection": lHeads[-1] if lHeads else "", "lChain": lHeads})
    return [canonicalEntry(dProduct, dEntry) for dEntry in lEntries]


def canonicalEntry(dProduct, dEntry):
    """Gives an entry the address the page is known by, and keeps the address its Markdown is fetched from. Kilo's
    index links each page as kilocode-docs.vercel.app/api/raw-markdown?path=%2Fcode-with-ai, which is the page
    kilo.ai/docs/code-with-ai; links in other pages use the second, so the guide must know the page by it (version 5)."""
    sQuery = dProduct.get("sKeyQuery", "")
    if not sQuery: return dEntry
    lValues = urllib.parse.parse_qs(urllib.parse.urlsplit(dEntry["sUrl"]).query).get(sQuery, [])
    if not lValues: return dEntry
    dEntry["sFetchUrl"] = dEntry["sUrl"]
    dEntry["sUrl"] = dProduct["sCanonicalBase"].rstrip("/") + "/" + lValues[0].lstrip("/")
    return dEntry


def fetchAddress(dProduct, dEntry):
    """Where an entry's Markdown copy is fetched: the address the index gave when it is not the page's own, the address
    as it stands when it is Markdown already, or the page's address with the product's suffix (".md" by default)."""
    if dEntry.get("sFetchUrl"): return dEntry["sFetchUrl"]
    sUrl = dEntry["sUrl"]
    sSuffix = dProduct.get("sMarkdownSuffix", ".md")
    if not sSuffix or re.search(r"\.mdx?(\?|$)", sUrl): return sUrl
    oParts = urllib.parse.urlsplit(sUrl)
    return urllib.parse.urlunsplit((oParts.scheme, oParts.netloc, oParts.path.rstrip("/") + sSuffix, oParts.query, ""))


def exclusionReason(dProduct, sKey, sSection, lChain=None):
    """Why a page is left out, or an empty string when it is kept. A heading under the section may leave it out too."""
    for sName, sReason in dProduct["lExcludeSections"]:
        if sSection.strip().lower() == sName.lower(): return sReason
    for sName, sReason in dProduct.get("lExcludeSubsections", []):
        if any(sHead.strip().lower() == sName.lower() for sHead in (lChain or [])): return sReason
    for sPattern, sReason in dProduct["lExcludePatterns"]:
        if re.search(sPattern, sKey): return sReason
    return ""


def fileNameFor(sKey):
    """A harvest file name for a page path."""
    sName = re.sub(r"[^a-z0-9._-]+", "_", sKey.strip("/")) or "index"
    return sName[:150] + ".md"


def gatherPages(dProduct, sFolder, lEntries, dRobots, bFresh):
    """Fetches the Markdown copy of every kept page into the harvest folder. Returns the manifest rows."""
    lRows, dSeen = [], {}
    lKept = []
    # The hosts a page may come from: the index's own, and any the product names (version 5).
    setHosts = {urllib.parse.urlsplit(dProduct["sIndexUrl"]).netloc.lower()} | {s.lower() for s in dProduct.get("lHosts", [])}
    for dEntry in lEntries:
        sKey = keyOfUrl(dEntry["sUrl"])
        if sKey in dSeen: continue
        dSeen[sKey] = True
        if urllib.parse.urlsplit(dEntry["sUrl"]).netloc.lower() not in setHosts:
            logging.info("not fetched, another host: %s", dEntry["sUrl"])
            continue
        sReason = exclusionReason(dProduct, sKey, dEntry["sSection"], dEntry.get("lChain"))
        if sReason:
            logging.info("left out before fetching: %s (%s)", dEntry["sUrl"], sReason)
            lRows.append((dEntry["sUrl"], "", "left out: " + sReason))
            continue
        lKept.append(dEntry)
    iTotal = len(lKept)
    say("%s: %d pages to gather, about one a second" % (dProduct["sProduct"], iTotal))
    iFallbacks = 0
    dEmbedded = embeddedPages(dProduct, sFolder)
    iEmbedded = 0
    for iIndex, dEntry in enumerate(lKept, 1):
        sKey = keyOfUrl(dEntry["sUrl"])
        if sKey in dEmbedded:
            sPath = os.path.join(sFolder, fileNameFor(sKey))
            writeText(sPath, dEmbedded[sKey])
            lRows.append((dEntry["sUrl"], os.path.basename(sPath), "saved, from the index file"))
            iEmbedded += 1
            continue
        bHtml = dProduct["sMode"] == "sitemap"
        sUrl = dEntry["sUrl"] if bHtml else fetchAddress(dProduct, dEntry)
        # The manifest names each page by its own address (version 5), so the build finds it by the same key the index
        # gives it, whichever address its copy came from.
        sPage = dEntry["sUrl"]
        sPath = os.path.join(sFolder, fileNameFor(sKey)[:-3] + (".htm" if bHtml else ".md"))
        sFallback = sPath[:-3] + ".htm"
        say("%s %d of %d: %s" % (dProduct["sProduct"], iIndex, iTotal, sKey))
        if not mayFetch(dRobots, sUrl):
            logging.warning("robots.txt refuses %s; not fetched", sUrl)
            lRows.append((sPage, "", "refused by robots.txt"))
            continue
        if not bFresh:
            sEarlier = next((s for s in (sPath, sFallback) if os.path.isfile(s) and os.path.getsize(s) > 0), "")
            if sEarlier:
                logging.info("kept from the last run: %s", sEarlier)
                lRows.append((sPage, os.path.basename(sEarlier), "saved earlier"))
                continue
        iStatus, sText = fetchText(sUrl, "text/html" if bHtml else sAccept)
        time.sleep(nPauseSeconds)
        bWebPage = not bHtml and iStatus == 200 and bool(re.match(r"[\s\ufeff]*(<!doctype|<html)", sText, re.I))
        if (iStatus != 200 or not sText.strip() or bWebPage) and not bHtml and dProduct.get("bHtmlFallback"):
            # THE PAGE ITSELF WHEN ITS MARKDOWN COPY FAILS (version 5): the web page is read the way the sitemap mode
            # reads Kiro's, and the log says so, page by page and in a count at the end.
            logging.info("%s answered %d%s; reading the page itself", sUrl, iStatus, " with a web page" if bWebPage else "")
            # A web page from the Markdown address is that address's answer, often a "not found" page served as found;
            # it is the page itself only when the two addresses are one.
            if bWebPage and sUrl == dEntry["sUrl"]: iStatus2, sText2 = iStatus, sText
            else:
                iStatus2, sText2 = fetchText(dEntry["sUrl"], "text/html")
                time.sleep(nPauseSeconds)
            if iStatus2 == 200 and sText2.strip():
                writeText(sFallback, sText2)
                lRows.append((sPage, os.path.basename(sFallback), "saved, web page"))
                iFallbacks += 1
                continue
            lRows.append((sPage, "", "status %d, and the page itself %d" % (iStatus, iStatus2)))
            continue
        if iStatus != 200 or not sText.strip():
            lRows.append((sPage, "", "status %d" % iStatus))
            continue
        if bWebPage:
            logging.warning("%s answered with a web page rather than Markdown; not kept", sUrl)
            lRows.append((sPage, "", "web page, not Markdown"))
            continue
        writeText(sPath, sText)
        lRows.append((sPage, os.path.basename(sPath), "saved"))
    if dEmbedded:
        logging.info("%s: %d of %d pages taken from the index file itself, %d fetched", dProduct["sProduct"], iEmbedded, iTotal, iTotal - iEmbedded)
        say("%s: %d of %d pages came from the index file itself" % (dProduct["sProduct"], iEmbedded, iTotal))
    if iFallbacks: logging.info("%s: %d of %d pages were read as web pages, since their Markdown copies did not answer", dProduct["sProduct"], iFallbacks, iTotal)
    return lRows


def embeddedPages(dProduct, sFolder):
    """The pages an index file carries in full (version 6), keyed as the index's entries are: {key: text}. Each page
    runs from its marker line to the next; its own front matter and the rule lines between pages are dropped."""
    sMarker = dProduct.get("sEmbeddedMarker", "")
    sIndexPath = os.path.join(sFolder, "llms.txt")
    if not sMarker or not os.path.isfile(sIndexPath): return {}
    lParts = re.split("(?m)" + sMarker, readText(sIndexPath).replace("\r\n", "\n"))
    sBase = dProduct.get("sCanonicalBase") or "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(dProduct["sIndexUrl"]))
    dPages = {}
    for iIndex in range(1, len(lParts) - 1, 2):
        sBody = lParts[iIndex + 1].strip("\n")
        sBody = re.sub(r"\A---\n.*?\n---\n", "", sBody, count=1, flags=re.S)
        sBody = re.sub(r"(\n\s*-{3,}\s*)+\Z", "", sBody).strip()
        if len(sBody.split()) < 5: continue
        dPages.setdefault(keyOfUrl(sBase.rstrip("/") + "/" + lParts[iIndex].strip().lstrip("/")), sBody + "\n")
    logging.info("%s: the index file carries %d pages in full", dProduct["sProduct"], len(dPages))
    return dPages


def harvestFolder(sRoot, dProduct):
    """Where a product's pages are kept between runs: the collection's data\\harvests\\<Name>Help."""
    return os.path.join(sRoot, "data", "harvests", dProduct["sName"] + "Help")


def gatherProduct(dProduct, sHere, dRobots, bFresh):
    """Reads the index and saves what the product's mode calls for. Returns True when there is something to build."""
    sFolder = harvestFolder(sHere, dProduct)
    os.makedirs(sFolder, exist_ok=True)
    say("%s: reading the %s" % (dProduct["sProduct"], {"sitemap": "sitemap", "pagelist": "page list", "probe": "addresses to probe"}.get(dProduct["sMode"], "index")))
    if dProduct["sMode"] == "sitemap": return gatherSitemap(dProduct, sFolder, dRobots, bFresh)
    if dProduct["sMode"] == "probe": return probeProduct(dProduct, sFolder, dRobots)
    if dProduct["sMode"] == "arcosite": return gatherArcosite(dProduct, sFolder, dRobots, bFresh)
    if not mayFetch(dRobots, dProduct["sIndexUrl"]):
        say("%s: robots.txt refuses the index, so nothing was gathered (see the log)" % dProduct["sProduct"])
        logging.error("%s: robots.txt refuses %s", dProduct["sProduct"], dProduct["sIndexUrl"])
        return False
    iStatus, sIndex = fetchText(dProduct["sIndexUrl"], "text/plain, application/json;q=0.9, */*;q=0.1" if dProduct["sMode"] == "pagelist" else sAccept)
    if iStatus == 200 and dProduct.get("sSubIndexPattern"): sIndex = expandSubIndexes(dProduct, sIndex, sFolder, dRobots)
    lEntries = pageListEntries(dProduct, sIndex) if dProduct["sMode"] == "pagelist" else parseIndex(sIndex, dProduct)
    if iStatus != 200 or not lEntries:
        say("%s: the index did not answer (status %d), so nothing was gathered" % (dProduct["sProduct"], iStatus))
        logging.error("%s: index %s answered %d with %d entries", dProduct["sProduct"], dProduct["sIndexUrl"], iStatus, len(lEntries))
        return False
    # The page list is kept as an index of its own, so the build reads it the way it reads any llms.txt.
    if dProduct["sMode"] == "pagelist":
        writeText(os.path.join(sFolder, "pagelist.txt"), sIndex)
        sIndex = "\n".join("- [%s](%s)" % (d["sTitle"], d["sUrl"]) for d in lEntries) + "\n"
    writeText(os.path.join(sFolder, "llms.txt"), sIndex)
    logging.info("%s: the index lists %d pages in %d sections", dProduct["sProduct"], len(lEntries), len({d["sSection"] for d in lEntries}))
    lRows = []
    if dProduct["sMode"] == "full":
        say("%s: downloading the whole manual (one file)" % dProduct["sProduct"])
        if not mayFetch(dRobots, dProduct["sFullUrl"]):
            say("%s: robots.txt refuses the manual file, so nothing was gathered" % dProduct["sProduct"])
            return False
        iStatus, sFull = fetchText(dProduct["sFullUrl"])
        if iStatus != 200 or "<!-- source:" not in sFull:
            say("%s: the manual file did not arrive whole (status %d)" % (dProduct["sProduct"], iStatus))
            logging.error("%s: %s answered %d, %d characters", dProduct["sProduct"], dProduct["sFullUrl"], iStatus, len(sFull))
            return False
        writeText(os.path.join(sFolder, "llms-full.txt"), sFull)
        lRows.append((dProduct["sFullUrl"], "llms-full.txt", "saved"))
    else:
        lRows = gatherPages(dProduct, sFolder, lEntries, dRobots, bFresh)
    lManifest = ["address\tfile\toutcome"] + ["\t".join(tRow) for tRow in lRows]
    writeText(os.path.join(sFolder, "manifest.txt"), "\n".join(lManifest) + "\n")
    iSaved = sum(1 for tRow in lRows if tRow[1])
    iRefused = sum(1 for tRow in lRows if tRow[2] == "refused by robots.txt")
    iLeft = sum(1 for tRow in lRows if tRow[2].startswith("left out: "))
    logging.info("%s: %d files saved or kept, %d left out, %d refused by robots.txt, %d failed", dProduct["sProduct"], iSaved, iLeft,
                 iRefused, len(lRows) - iSaved - iRefused - iLeft)
    if iRefused: say("%s: robots.txt refused %d page%s (named in the log)" % (dProduct["sProduct"], iRefused, "" if iRefused == 1 else "s"))
    shutil.make_archive(sFolder, "zip", sFolder)
    return iSaved > 0


def expandSubIndexes(dProduct, sIndex, sFolder, dRobots):
    """An index that lists section indexes (version 7): every page under its section's own name, as an llms.txt of
    "## Section" headings and "- [Title](address)" lines, in the publisher's order, each address once."""
    reSub = re.compile(dProduct["sSubIndexPattern"], re.I)
    dSections, lOrder, setSeen = {}, [], set()
    iSub = [0]

    def addPage(sSection, sTitle, sUrl):
        if keyOfUrl(sUrl) in setSeen: return
        setSeen.add(keyOfUrl(sUrl))
        if sSection not in dSections:
            dSections[sSection] = []
            lOrder.append(sSection)
        dSections[sSection].append((sTitle, sUrl))

    def readSub(sSection, sUrl, iDepth):
        if iDepth > 3 or sUrl in setSeen: return
        setSeen.add(sUrl)
        if not mayFetch(dRobots, sUrl):
            logging.warning("%s: robots.txt refuses the section index %s", dProduct["sProduct"], sUrl)
            return
        iStatus, sText = fetchText(sUrl)
        time.sleep(nPauseSeconds)
        iSub[0] += 1
        if iStatus != 200 or not sText.strip():
            logging.warning("%s: the section index %s answered %d; its pages are missing", dProduct["sProduct"], sUrl, iStatus)
            return
        writeText(os.path.join(sFolder, "sub-%d.txt" % iSub[0]), sText)
        lFound = parseIndex(sText, dict(dProduct, sStopAt=""))
        logging.info("%s: section index %s (%s) lists %d entries", dProduct["sProduct"], sUrl, sSection, len(lFound))
        for dEntry in lFound:
            if re.search(r"/llms\.txt$", dEntry["sUrl"]): continue
            if reSub.search(dEntry["sUrl"]): readSub(sSection, dEntry["sUrl"], iDepth + 1)
            else: addPage(sSection, dEntry["sTitle"], dEntry["sUrl"])

    writeText(os.path.join(sFolder, "llms-top.txt"), sIndex)
    lTop = parseIndex(sIndex, dProduct)
    say("%s: reading %d section indexes" % (dProduct["sProduct"], sum(1 for d in lTop if reSub.search(d["sUrl"]))))
    for dEntry in lTop:
        sSection = re.sub(r"\s*\(all pages\)\s*$", "", dEntry["sTitle"], flags=re.I).strip()
        if reSub.search(dEntry["sUrl"]): readSub(sSection, dEntry["sUrl"], 1)
        else: addPage(sSection, dEntry["sTitle"], dEntry["sUrl"])
    lLines = ["# " + dProduct["sProduct"] + " documentation, every section's pages", ""]
    for sSection in lOrder:
        lLines += ["## " + sSection, ""] + ["- [%s](%s)" % (sTitle.replace("]", ")"), sUrl) for sTitle, sUrl in dSections[sSection]] + [""]
    logging.info("%s: %d section indexes read; %d pages in %d sections", dProduct["sProduct"], iSub[0], sum(len(v) for v in dSections.values()), len(lOrder))
    return "\n".join(lLines) + "\n"


def pageListEntries(dProduct, sText):
    """For a publisher that lists its pages through an interface (GitHub's docs, version 5): every path in the answer
    that the product's pattern picks, as entries whose Markdown comes from the product's fetch address. The answer may
    be plain lines or JSON, so paths are found by their shape rather than by reading either."""
    oIndex = urllib.parse.urlsplit(dProduct["sIndexUrl"])
    lEntries, dSeen = [], {}
    for sPath in re.findall(r"(/[A-Za-z0-9._~%/@-]+)", sText):
        sPath = sPath.rstrip("/")
        if not re.search(dProduct["sPagePattern"], sPath) or sPath in dSeen: continue
        dSeen[sPath] = True
        lEntries.append({"sTitle": sPath.rsplit("/", 1)[-1].replace("-", " ").capitalize(),
                         "sUrl": oIndex.scheme + "://" + oIndex.netloc + sPath, "sSection": "", "sSubsection": "", "lChain": [],
                         "sFetchUrl": dProduct["sFetchTemplate"].format(path=urllib.parse.quote(sPath, safe="/@"))})
    logging.info("%s: the page list names %d pages the pattern picks", dProduct["sProduct"], len(lEntries))
    return lEntries


def probeProduct(dProduct, sFolder, dRobots):
    """Asks each address a product names and records what it answered, for a publisher whose documentation address
    could not be verified before the run (version 5). Nothing is built; probe.txt and the log say what each address gave:
    status, size, kind, title and opening words, and whether robots.txt allows it."""
    lLines = ["address\tstatus\tbytes\trobots\ttitle\topening"]
    for sUrl in dProduct["lProbeUrls"]:
        bAllowed = mayFetch(dRobots, sUrl)
        iStatus, sText = fetchText(sUrl, "text/html, text/markdown;q=0.9, text/plain;q=0.8, */*;q=0.1") if bAllowed else (0, "")
        time.sleep(nPauseSeconds)
        oTitle = re.search(r"(?is)<title>(.*?)</title>", sText) or re.search(r"(?m)^# (.+)$", sText)
        sTitle = re.sub(r"\s+", " ", html.unescape(oTitle.group(1))).strip() if oTitle else ""
        sBody = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", sText)
        sOpening = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", sBody))).strip()[:300]
        lLines.append("\t".join([sUrl, str(iStatus), str(len(sText.encode("utf-8"))), "allowed" if bAllowed else "refused", sTitle, sOpening]))
        # THE ANSWER ITSELF IS KEPT (version 6) when the product asks, as probe-<n>.txt: a .txt, so the trimmed archive
        # keeps its scripts, where an app page such as Trae's carries its content as data.
        if dProduct.get("bProbeSave") and iStatus == 200 and sText:
            sSaved = "probe-%d.txt" % (len(lLines) - 1)
            writeText(os.path.join(sFolder, sSaved), sText)
            logging.info("PROBE %s saved as %s", sUrl, sSaved)
        logging.info("PROBE %s: status %d, %d characters, robots %s, title %r, opening %r", sUrl, iStatus, len(sText),
                     "allowed" if bAllowed else "refused", sTitle, sOpening)
        say("%s: %s answered %s, %d characters%s" % (dProduct["sProduct"], sUrl, iStatus if bAllowed else "nothing (robots.txt refuses it)",
                                                     len(sText), ", titled " + sTitle if sTitle else ""))
    writeText(os.path.join(sFolder, "probe.txt"), "\n".join(lLines) + "\n")
    shutil.make_archive(sFolder, "zip", sFolder)
    say("%s: probed only; probe.txt and the log say what each address gave, for the next step" % dProduct["sProduct"])
    return True


def arcositeData(sHtml):
    """The data an Arcosite documentation page carries in window._ROUTER_DATA (version 6): {} when there is none."""
    import json
    iStart = sHtml.find("window._ROUTER_DATA = ")
    if iStart < 0: return {}
    iEnd = sHtml.find("</script>", iStart)
    try: dData = json.loads(sHtml[iStart + len("window._ROUTER_DATA = "):iEnd].strip().rstrip(";"))
    except ValueError: return {}
    return (dData.get("loaderData") or {}).get("layout") or {}


def arcositeTree(dLayout, sLang):
    """The articles of the page tree, in the publisher's order: (path, title, section, subsection)."""
    lOut = []
    def walk(lNodes, lChain):
        for dNode in lNodes:
            if dNode.get("lang") != sLang or dNode.get("deleted"): continue
            if dNode.get("is_dir"): walk(dNode.get("subs") or [], lChain + [dNode.get("title", "")])
            else:
                lOut.append((dNode.get("path", ""), dNode.get("title", ""), lChain[0] if lChain else "", lChain[-1] if len(lChain) > 1 else ""))
                walk(dNode.get("subs") or [], lChain)
    walk(dLayout.get("busStructure") or [], [])
    return lOut


def arcositeInline(dOp, sSite):
    """One run of text with its inline marks as Markdown."""
    import json
    dAttr = dOp.get("attributes") or {}
    sText = dOp.get("insert") if isinstance(dOp.get("insert"), str) else ""
    # A user-interface label is a placeholder whose words are in its attributes ("Open Folder").
    # It stands in a space of its own, so it is padded, and doubled spaces are closed up when the article is done.
    if dAttr.get("letter"): sText = " " + (dAttr.get("target_text") or dAttr.get("origin_text") or sText).strip() + " "
    if dAttr.get("image") or not sText.strip(): return sText if not dAttr.get("image") else ""
    sLead, sCore, sTrail = re.match(r"^(\s*)(.*?)(\s*)$", sText, re.S).groups()
    if dAttr.get("inlineCode"): sCore = "`" + sCore.replace("`", "'") + "`"
    elif dAttr.get("bold"): sCore = "**" + sCore + "**"
    if dAttr.get("hyperlink"):
        try: sHref = json.loads(dAttr["hyperlink"]).get("href", "")
        except ValueError: sHref = ""
        if sHref: sCore = "[" + sCore + "](" + urllib.parse.urljoin(sSite, sHref) + ")"
    return sLead + sCore + sTrail


def arcositeZoneLines(dZones, sZone, sSite, iDepth=0):
    """The Markdown lines of one zone of an Arcosite text: lines marked as headings, lists or paragraphs, with tables,
    tabs and columns read from the zones they name."""
    lLines, dBlock, lRun = [], {}, []
    if iDepth > 6 or sZone not in dZones: return lLines
    def flush():
        sText = "".join(lRun).strip()
        del lRun[:]
        if not sText: return
        sHeading, sList = dBlock.get("heading", ""), dBlock.get("list", "")
        if re.match(r"^h[1-6]$", sHeading): lLines.extend(["", "#" * max(2, int(sHeading[1])) + " " + sText, ""])
        elif sList.startswith("bullet"): lLines.append("    " * (int(re.sub(r"\D", "", sList) or 1) - 1) + "- " + sText)
        elif sList.startswith("number"): lLines.append("    " * (int(re.sub(r"\D", "", sList) or 1) - 1) + "1. " + sText)
        elif sList.startswith("indent"): lLines.extend(["", "    " * int(re.sub(r"\D", "", sList) or 1) + sText, ""])
        else: lLines.extend(["", sText, ""])
    for dOp in dZones[sZone].get("ops") or []:
        dAttr = dOp.get("attributes") or {}
        if dAttr.get("lmkr") or dAttr.get("heading") or dAttr.get("list"):
            dBlock = dAttr
            continue
        if dAttr.get("aceTable"):
            flush()
            lLines.extend([""] + arcositeTable(dZones, dAttr["aceTable"], sSite, iDepth) + [""])
            continue
        if dAttr.get("tabsZoneId"):
            flush()
            for dTab in (dZones.get(dAttr["tabsZoneId"]) or {}).get("ops") or []:
                dTabAttr = dTab.get("attributes") or {}
                if dTabAttr.get("zoneId"):
                    lLines.extend(["", "**" + dTabAttr.get("title", "") + "**", ""] + arcositeZoneLines(dZones, dTabAttr["zoneId"], sSite, iDepth + 1))
            continue
        if dAttr.get("multiColZoneId"):
            flush()
            for dCol in (dZones.get(dAttr["multiColZoneId"]) or {}).get("ops") or []:
                if (dCol.get("attributes") or {}).get("zoneId"): lLines.extend(arcositeZoneLines(dZones, dCol["attributes"]["zoneId"], sSite, iDepth + 1))
            continue
        sPiece = arcositeInline(dOp, sSite)
        lParts = sPiece.split("\n")
        for iPart, sPart in enumerate(lParts):
            lRun.append(sPart)
            if iPart < len(lParts) - 1:
                flush()
                dBlock = {}
    flush()
    return lLines


def arcositeTable(dZones, sZones, sSite, iDepth):
    """A table from its row zone and column zone, each cell a zone of its own named "x<row>x<column>"."""
    lNames = sZones.split()
    if len(lNames) < 2: return []
    lRows = [d["insert"]["id"] for d in (dZones.get(lNames[0]) or {}).get("ops") or [] if isinstance(d.get("insert"), dict)]
    lCols = [d["insert"]["id"] for d in (dZones.get(lNames[1]) or {}).get("ops") or [] if isinstance(d.get("insert"), dict)]
    lOut = []
    for iRow, sRow in enumerate(lRows):
        lCells = []
        for sCol in lCols:
            lCell = [s.strip() for s in arcositeZoneLines(dZones, "x" + sRow + "x" + sCol, sSite, iDepth + 1) if s.strip()]
            lCells.append(" ".join(re.sub(r"^(#+|-|\d+\.)\s+", "", s) for s in lCell).replace("|", "\\|"))
        lOut.append("| " + " | ".join(lCells) + " |")
        if iRow == 0: lOut.append("|" + "|".join(" --- " for s in lCols) + "|")
    return lOut


def arcositeMarkdown(dDoc, sSite):
    """An Arcosite article as Markdown: its title as the first heading, then each text block in page order."""
    lTexts = []
    def walk(oNode):
        if isinstance(oNode, dict):
            if oNode.get("id") == "ArcoText" and isinstance(((oNode.get("props") or {}).get("value") or {}).get("t"), dict):
                lTexts.append(oNode["props"]["value"]["t"])
                return
            for oValue in oNode.values(): walk(oValue)
        elif isinstance(oNode, list):
            for oValue in oNode: walk(oValue)
    walk(dDoc.get("content") or {})
    lLines = ["# " + dDoc.get("title", "")]
    for dZones in lTexts: lLines.extend(arcositeZoneLines(dZones, "0", sSite))
    sText = "\n".join(lLines)
    sText = re.sub(r"(?<=\S) {2,}", " ", sText)
    sText = re.sub(r" +([.,;:!?)])", r"\1", sText)
    sText = re.sub(r"\n{3,}", "\n\n", sText)
    # A list item after a paragraph needs a blank line before it, or Pandoc reads it as part of the paragraph.
    sText = re.sub(r"(?m)^([^\s\-#|].*)\n(\s*(?:- |1\. ))", r"\1\n\n\2", sText)
    return sText.strip() + "\n"


def gatherArcosite(dProduct, sFolder, dRobots, bFresh):
    """TRAE'S APP PAGES (version 6). docs.trae.ai answers every address with one app page, whose data
    (window._ROUTER_DATA) holds the whole page tree and, on an article's own page, that article's text in Lark's delta
    form. The tree read from the first page gives an index like any llms.txt, written as llms.txt so the build reads it
    as it reads the others; each article's page is fetched and its text turned into Markdown here."""
    sSite = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(dProduct["sIndexUrl"]))
    sLang = dProduct.get("sLang", "en")
    iStatus, sHtml = fetchText(dProduct["sIndexUrl"], "text/html")
    dLayout = arcositeData(sHtml) if iStatus == 200 else {}
    lTree = arcositeTree(dLayout, sLang)
    if not lTree:
        say("%s: the first page held no page tree (status %d), so nothing was gathered" % (dProduct["sProduct"], iStatus))
        logging.error("%s: %s answered %d with no busStructure", dProduct["sProduct"], dProduct["sIndexUrl"], iStatus)
        return False
    sBase = dProduct["sPageBase"].rstrip("/")
    # Each section's own articles are listed before its subsections, since an index heading stays open until the
    # next one: an article listed after "### Agent" would be filed under Agent.
    lIndex, dSections = ["# " + dProduct["sProduct"], ""], {}
    for sPath, sTitle, sSection, sSub in lTree:
        sSection = sSection or dProduct.get("sLooseSection", "General")
        dSections.setdefault(sSection, {}).setdefault(sSub, []).append("- [%s](%s/%s)" % (sTitle.replace("]", ")"), sBase, sPath))
    for sSection, dSubs in dSections.items():
        lIndex.extend(["", "## " + sSection, ""] + dSubs.get("", []))
        for sSub, lItems in dSubs.items():
            if sSub: lIndex.extend(["", "### " + sSub, ""] + lItems)
    writeText(os.path.join(sFolder, "llms.txt"), "\n".join(lIndex) + "\n")
    lEntries = parseIndex("\n".join(lIndex), dProduct)
    logging.info("%s: the page tree lists %d articles in %d sections", dProduct["sProduct"], len(lEntries), len({d["sSection"] for d in lEntries}))
    lRows, lKept = [], []
    for dEntry in lEntries:
        sReason = exclusionReason(dProduct, keyOfUrl(dEntry["sUrl"]), dEntry["sSection"], dEntry.get("lChain"))
        if sReason:
            logging.info("left out before fetching: %s (%s)", dEntry["sUrl"], sReason)
            lRows.append((dEntry["sUrl"], "", "left out: " + sReason))
        else: lKept.append(dEntry)
    say("%s: %d pages to gather, about one every two seconds" % (dProduct["sProduct"], len(lKept)))
    for iIndex, dEntry in enumerate(lKept, 1):
        sKey = keyOfUrl(dEntry["sUrl"])
        sPath = os.path.join(sFolder, fileNameFor(sKey))
        say("%s %d of %d: %s" % (dProduct["sProduct"], iIndex, len(lKept), sKey))
        if not bFresh and os.path.isfile(sPath) and os.path.getsize(sPath) > 0:
            lRows.append((dEntry["sUrl"], os.path.basename(sPath), "saved earlier"))
            continue
        sUrl = dEntry["sUrl"] + "?_lang=" + sLang
        if not mayFetch(dRobots, sUrl):
            lRows.append((dEntry["sUrl"], "", "refused by robots.txt"))
            continue
        iStatus, sHtml = fetchText(sUrl, "text/html")
        time.sleep(nPauseSeconds)
        dDoc = arcositeData(sHtml).get("docDetail") or {} if iStatus == 200 else {}
        if not dDoc.get("content"):
            logging.warning("%s answered %d with no article text", sUrl, iStatus)
            lRows.append((dEntry["sUrl"], "", "status %d, no article text" % iStatus))
            continue
        sMarkdown = arcositeMarkdown(dDoc, sSite)
        logging.info("%s: %d words from %s", sKey, len(sMarkdown.split()), sUrl)
        writeText(sPath, sMarkdown)
        lRows.append((dEntry["sUrl"], os.path.basename(sPath), "saved"))
    writeText(os.path.join(sFolder, "manifest.txt"), "address\tfile\toutcome\n" + "\n".join("\t".join(t) for t in lRows) + "\n")
    iSaved = sum(1 for t in lRows if t[1])
    logging.info("%s: %d files saved or kept, %d left out, %d failed", dProduct["sProduct"], iSaved,
                 sum(1 for t in lRows if t[2].startswith("left out: ")), sum(1 for t in lRows if not t[1] and not t[2].startswith("left out: ")))
    shutil.make_archive(sFolder, "zip", sFolder)
    return iSaved > 0


def gatherSitemap(dProduct, sFolder, dRobots, bFresh):
    """For a publisher whose robots.txt refuses its machine-readable copies: the ordinary pages its sitemap lists."""
    lQueue, lEntries, dSeen = [dProduct["sIndexUrl"]], [], {}
    sHost = urllib.parse.urlsplit(dProduct["sIndexUrl"]).netloc
    while lQueue:
        sMapUrl = lQueue.pop(0)
        if not mayFetch(dRobots, sMapUrl):
            logging.error("%s: robots.txt refuses the sitemap %s", dProduct["sProduct"], sMapUrl)
            continue
        iStatus, sMap = fetchText(sMapUrl, "application/xml, text/xml")
        if iStatus != 200:
            logging.error("%s: sitemap %s answered %d", dProduct["sProduct"], sMapUrl, iStatus)
            continue
        writeText(os.path.join(sFolder, fileNameFor(urllib.parse.urlsplit(sMapUrl).path)[:-3] + ".xml"), sMap)
        # A sitemap index lists further sitemaps; a sitemap lists pages.
        bIndex = "<sitemapindex" in sMap
        for sLoc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sMap):
            sLoc = sLoc.replace("&amp;", "&")
            if bIndex:
                lQueue.append(sLoc)
                continue
            sKey = keyOfUrl(sLoc)
            if urllib.parse.urlsplit(sLoc).netloc != sHost or not re.search(dProduct["sPagePattern"], sKey) or sKey in dSeen: continue
            dSeen[sKey] = True
            lEntries.append({"sTitle": "", "sUrl": sLoc, "sSection": "", "sSubsection": ""})
    logging.info("%s: the sitemap lists %d documentation pages", dProduct["sProduct"], len(lEntries))
    if not lEntries:
        say("%s: the sitemap listed no documentation pages, so nothing was gathered" % dProduct["sProduct"])
        return False
    lRows = gatherPages(dProduct, sFolder, lEntries, dRobots, bFresh)
    lManifest = ["address\tfile\toutcome"] + ["\t".join(tRow) for tRow in lRows]
    writeText(os.path.join(sFolder, "manifest.txt"), "\n".join(lManifest) + "\n")
    iSaved = sum(1 for tRow in lRows if tRow[1])
    iLeft = sum(1 for tRow in lRows if tRow[2].startswith("left out: "))
    logging.info("%s: %d pages saved or kept, %d left out, %d not gathered", dProduct["sProduct"], iSaved, iLeft, len(lRows) - iSaved - iLeft)
    shutil.make_archive(sFolder, "zip", sFolder)
    return iSaved > 0


def resolveStreaming(sHtml):
    """Puts each streamed block into its place, as the browser's script would. A site built with React streaming (Kiro)
    sends a placeholder, <template id="B:1">, where the article goes, and the article itself later in a hidden
    <div hidden id="S:1">; a streamed block may hold placeholders of its own."""
    dBlocks = {}
    for oStart in list(re.finditer(r'<div hidden id="S:(\d+)">', sHtml)):
        iDepth, iAt = 1, oStart.end()
        for oTag in re.finditer(r"<div\b|</div>", sHtml[oStart.end():]):
            iDepth += 1 if oTag.group(0) == "<div" else -1
            if not iDepth:
                iAt = oStart.end() + oTag.start()
                break
        dBlocks[oStart.group(1)] = (oStart.start(), iAt + len("</div>"), sHtml[oStart.end():iAt])
    if not dBlocks: return sHtml
    for sId, (iStart, iEnd, sBlock) in sorted(dBlocks.items(), key=lambda tItem: -tItem[1][0]): sHtml = sHtml[:iStart] + sHtml[iEnd:]
    for iPass in range(len(dBlocks) + 1):
        sBefore = sHtml
        sHtml = re.sub(r'(?s)<!--\$\?--><template id="B:(\d+)"></template>.*?<!--/\$-->',
                       lambda oMatch: dBlocks[oMatch.group(1)][2] if oMatch.group(1) in dBlocks else "", sHtml)
        if sHtml == sBefore: break
    return sHtml


def htmlToMarkdown(sPandoc, sHtml, sKey):
    """A documentation web page as (title, Markdown): its main region, without menus, scripts or page furniture."""
    sHtml = resolveStreaming(sHtml)
    oRegion = re.search(r"(?is)<main\b[^>]*>(.*)</main>", sHtml) or re.search(r"(?is)<article\b[^>]*>(.*)</article>", sHtml) \
        or re.search(r"(?is)<body\b[^>]*>(.*)</body>", sHtml)
    sRegion = oRegion.group(1) if oRegion else sHtml
    for sTag in ("script", "style", "noscript", "svg", "nav", "aside", "footer", "header", "form", "button", "template", "iframe"):
        sBefore = None
        while sBefore != sRegion:
            sBefore = sRegion
            sRegion = re.sub(r"(?is)<%s\b[^>]*>(?:(?!<%s\b).)*?</%s>" % (sTag, sTag, sTag), "", sRegion)
    # A code block is rebuilt as plain text in its language: Kiro wraps its code in styled layers that Pandoc would
    # otherwise read as a block with no language, or name after a styling class.
    def plainCode(oMatch):
        oLanguage = re.search(r"language-([\w+#-]+)", oMatch.group(1))
        sCode = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"(?i)<br\s*/?>", "\n", oMatch.group(1))))
        return '<pre><code class="' + (oLanguage.group(1) if oLanguage else "text") + '">' + html.escape(sCode, quote=False) + "</code></pre>"
    sRegion = re.sub(r"(?is)<pre\b[^>]*>(.*?)</pre>", plainCode, sRegion)
    oHeading = re.search(r"(?is)<h1\b[^>]*>(.*?)</h1>", sRegion)
    oTitle = re.search(r"(?is)<title>(.*?)</title>", sHtml)
    sTitle = re.sub(r"<[^>]+>", "", oHeading.group(1) if oHeading else (oTitle.group(1) if oTitle else ""))
    sTitle = re.sub(r"\s+", " ", re.sub(r"\s*[|\-\u2013\u2014]\s*Kiro\s*$", "", html.unescape(sTitle))).strip()
    if not sPandoc: return sTitle, re.sub(r"<[^>]+>", " ", sRegion)
    oResult = subprocess.run([sPandoc, "-f", "html", "-t", "gfm-raw_html", "--wrap=none"], input=sRegion.encode("utf-8"), capture_output=True)
    if oResult.returncode != 0:
        logging.warning("Pandoc could not read the page %s: %s", sKey, oResult.stderr.decode("utf-8", "replace")[-300:])
        return sTitle, ""
    lKept = []
    for sLine in oResult.stdout.decode("utf-8", "replace").replace("\r\n", "\n").split("\n"):
        sBare = re.sub(r"[*_`\[\]]", "", re.sub(r"\]\([^)]*\)", "]", sLine)).strip().lower()
        # Page furniture, named rather than guessed at: these lines are the site's, not the article's.
        if sBare in lPageFurniture: continue
        lKept.append(sLine)
    return sTitle, "\n".join(lKept)


def splitFullManual(dProduct, sFull):
    """Splits llms-full.txt at its source markers. Returns (key, page address, text) for each page."""
    lPages = []
    lParts = re.split(r"<!--\s*source:\s*(\S+?)\s*-->", sFull)
    for iIndex in range(1, len(lParts) - 1, 2):
        sSource = lParts[iIndex]
        sBody = re.sub(r"\n-{3,}\s*$", "", lParts[iIndex + 1].rstrip())
        sRelative = sSource[len(dProduct["sSourcePrefix"]):] if sSource.startswith(dProduct["sSourcePrefix"]) else sSource
        sOrigin = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(dProduct["sIndexUrl"]))
        sPageUrl = sOrigin + dProduct["sPathPrefix"] + sRelative
        lPages.append((keyOfUrl(sPageUrl), sPageUrl, sBody))
    return lPages


def fenceStep(sLine, iFence):
    """Follows code fences the CommonMark way. iFence is the open fence's length (negative for tildes, zero when none
    is open). A fence opens on three or more backticks with no backtick after them, or tildes; it closes only on a run
    of the same character at least as long, WITH NOTHING ELSE ON THE LINE, so "```bash" inside a block is code.
    Returns (whether this line is a fence, the new state)."""
    if not iFence:
        oOpen = reFence.match(sLine)
        if not oOpen: return False, 0
        sRun = oOpen.group(1)
        return True, len(sRun) if sRun[0] == "`" else -len(sRun)
    oClose = re.match(r"^\s*(`{3,}|~{3,})\s*$", sLine)
    if oClose and (oClose.group(1)[0] == "`") == (iFence > 0) and len(oClose.group(1)) >= abs(iFence): return True, 0
    return False, iFence


def stripComponents(sText):
    """Turns the publisher's page components into plain Markdown, keeping every word a reader needs."""
    sText = re.sub(r"(?s)<AgentInstructions>.*?</AgentInstructions>", "", sText)
    sText = re.sub(r"(?m)^This documentation is available as Markdown for AI agents and LLMs\..*$", "", sText)
    sText = re.sub(r"(?s)<!--.*?-->", "", sText)
    sText = re.sub(r"(?is)<div[^>]*>\s*<iframe.*?</iframe>\s*</div>", "", sText)
    sText = re.sub(r"(?is)<iframe.*?(/>|</iframe>)", "", sText)
    sText = re.sub(r"(?is)<summary>(.*?)</summary>", lambda oMatch: "\n**" + re.sub(r"<[^>]+>", "", oMatch.group(1)).strip() + "**\n", sText)
    sText = re.sub(r"(?im)^\s*</?details>\s*$", "", sText)
    lOut, iFence, bInTag = [], 0, False
    for sLine in sText.split("\n"):
        bFenceLine, iFence = fenceStep(sLine, iFence)
        if bFenceLine:
            lOut.append(sLine)
            continue
        if iFence:
            lOut.append(sLine)
            continue
        # LAYOUT TAGS ARE SCAFFOLDING (version 6, second try). Codex's pages carry interactive demos as <div> and
        # <section> tags whose opening runs over several lines and whose closing tag the Markdown copy leaves out, so
        # newer Pandoc read each as a block running to the end of the guide. A line that is only such a tag, or the
        # lines of a tag opened over several lines, are dropped; the words between them are kept.
        if bInTag:
            if ">" in sLine: bInTag = False
            continue
        if re.match(r"^\s*<(div|section|span)\b[^>]*$", sLine, re.I):
            bInTag = True
            continue
        if re.match(r"^\s*</?(div|section|span)\b[^>]*>\s*$", sLine, re.I): continue
        # A line that opens with layout tags and has words after them (GitHub's code tabs:
        # <div class="ghd-codetab" ...><div ... role="heading">TypeScript</div>) keeps only its words, as a bold label when
        # the tag called them a heading, since its lone closing tag is dropped above (version 6, third try).
        if re.match(r"^\s*<(div|section|span)\b[^>]*>", sLine, re.I):
            bHeading = bool(re.search(r"role=[\"']heading[\"']", sLine, re.I))
            sWords = re.sub(r"</?(div|section|span)\b[^>]*>", "", sLine, flags=re.I).strip()
            if sWords: lOut.extend(["", "**" + sWords + "**" if bHeading else sWords, ""])
            continue
        # A fenced block of three or more colons (version 6: Codex's pages open some with four, which Pandoc then read
        # as a div left open to the end of the guide).
        oAdmonition = re.match(r"^\s*:{3,}\s*\{?\.?(\w+)\}?\s*(.*)$", sLine)
        if oAdmonition:
            sLabel = oAdmonition.group(1).capitalize()
            sCaption = oAdmonition.group(2).strip()
            lOut.append("**" + sLabel + (": " + sCaption if sCaption else "") + "**")
            lOut.append("")
            continue
        if re.match(r"^\s*:{3,}\s*$", sLine): continue
        # MARKDOC TAGS (version 6): Kilo writes its tabs, callouts and pictures as {% tab label="VS Code" %} and the like.
        # A line of nothing but tags is scaffolding, keeping a tab's label and a callout's kind and title as a bold line;
        # a picture becomes a Markdown picture, which the guide's own rules then handle; any other tag is dropped.
        if "{%" in sLine:
            sLabel = markdocLabel(sLine)
            if re.match(r"^\s*(\{%.*?%\}\s*)+$", sLine) and not re.search(r"\{%\s*image\b", sLine):
                if sLabel: lOut.extend(["", "**" + sLabel + "**", ""])
                continue
            sLine = re.sub(r"\{%\s*image\b(.*?)/?%\}", markdocImage, sLine)
            sLine = re.sub(r"\{%\s*linebreak\s*/%\}", " ", sLine)
            sLine = re.sub(r"\{%.*?%\}", "", sLine)
        # An MDX import line is the page's own plumbing.
        if re.match(r"^import\s+.+\s+from\s+['\"].+['\"];?\s*$", sLine): continue
        # A line that is nothing but a component tag (an upper-case JSX name) is scaffolding; its words are on the lines
        # it wraps, which are kept. A tab's or a panel's label is kept as a bold line, so "Linux" and "macOS" are not lost.
        oComponent = re.match(r"^\s*<(/?)([A-Z][A-Za-z0-9.]*)(\s[^>]*)?/?>\s*$", sLine)
        if oComponent:
            oLabel = re.search(r"\b(?:label|title)=[\"']([^\"']+)[\"']", oComponent.group(3) or "")
            if oLabel and not oComponent.group(1): lOut.extend(["", "**" + oLabel.group(1) + "**", ""])
            continue
        # A heading's own identifier served links inside the page, which the guide no longer needs, and two pages using
        # the same one would give the .htm a duplicate.
        if re.match(r"^#{1,6} ", sLine): sLine = re.sub(r"\s*\{#[^}]*\}\s*$", "", sLine)
        lOut.append(sLine)
    return "\n".join(lOut)


def ownFootnotes(sText, sKey):
    """Gives an article's footnotes labels of its own (version 6). Two GitHub pages that each have a note [^9] made
    Pandoc warn "Duplicate note reference" and send both readers to one note. Each label gains a prefix made from the
    page's path, outside code, so a reference and its note still meet."""
    sPrefix = re.sub(r"[^a-z0-9]+", "-", sKey.lower()).strip("-") or "page"
    lOut, iFence = [], 0
    for sLine in sText.split("\n"):
        bFenceLine, iFence = fenceStep(sLine, iFence)
        if not bFenceLine and not iFence and "[^" in sLine:
            sLine = re.sub(r"\[\^([^\]\s]+)\]", lambda oMatch: "[^" + sPrefix + "-" + oMatch.group(1) + "]", sLine)
        lOut.append(sLine)
    return "\n".join(lOut)


def markdocAttribute(sTag, sName):
    """One attribute of a Markdoc tag, with its escaped quotes undone, or an empty string."""
    oValue = re.search(r"\b" + sName + r'="((?:[^"\\]|\\.)*)"', sTag)
    return oValue.group(1).replace('\\"', '"') if oValue else ""


def markdocLabel(sLine):
    """The words a line of Markdoc block tags carries for a reader: a tab's label, or a callout's kind and title."""
    oTab = re.search(r"\{%\s*tab\b(.*?)%\}", sLine)
    if oTab: return markdocAttribute(oTab.group(1), "label")
    oCallout = re.search(r"\{%\s*callout\b(.*?)%\}", sLine)
    if oCallout:
        sKind = markdocAttribute(oCallout.group(1), "type").lower()
        sKind = {"info": "Note", "generic": "Note", "note": "Note", "tip": "Tip", "warning": "Warning", "danger": "Warning"}.get(sKind, sKind.capitalize() or "Note")
        sTitle = markdocAttribute(oCallout.group(1), "title")
        return sKind + (": " + sTitle if sTitle else "")
    return ""


def markdocImage(oMatch):
    """A Markdoc picture as a Markdown one."""
    sTag = oMatch.group(1)
    return "![" + (markdocAttribute(sTag, "alt") or markdocAttribute(sTag, "caption")) + "](" + markdocAttribute(sTag, "src") + ")"


def dropTitleHeading(sText, sTitle):
    """Removes front matter and the page's own title heading, which the guide gives once as the article heading."""
    sText = re.sub(r"(?s)\A\ufeff?---\n.*?\n---\n", "", sText.replace("\r\n", "\n"))
    lLines = sText.split("\n")
    sWanted = re.sub(r"\W+", " ", sTitle.lower()).strip()
    while True:
        while lLines and not lLines[0].strip(): lLines.pop(0)
        # A page's opening level-one headings are its own title, sometimes given twice and sometimes worded longer than
        # the index's name for it ("Hermes Agent Quickstart" for "Quickstart"); the article heading already says it.
        if lLines and re.match(r"^# ", lLines[0]):
            sFound = re.sub(r"\W+", " ", lLines[0][2:].lower()).strip()
            if sFound != sWanted: logging.info("page title %r given as %r in the index", lLines[0][2:].strip(), sTitle)
            lLines.pop(0)
            continue
        break
    return "\n".join(lLines)


def pandocIdentifier(sHeading):
    """The identifier Pandoc itself gives a heading, before it makes duplicates unique."""
    oExplicit = re.search(r"\{#([^\s}]+)[^}]*\}\s*$", sHeading)
    if oExplicit: return oExplicit.group(1)
    sText = re.sub(r"\{[^}]*\}\s*$", "", sHeading)
    lParts = sText.split("`")
    for iPart in range(0, len(lParts), 2):
        sPart = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", lParts[iPart])
        sPart = re.sub(r"<[^>]+>", "", sPart)
        sPart = re.sub(r"(?<!\w)[*_]+|[*_]+(?!\w)", "", sPart)
        lParts[iPart] = re.sub(r"\\(.)", r"\1", sPart)
    sText = "".join(lParts)
    sId = "".join(sChar for sChar in sText if sChar.isalnum() or sChar in "_-." or sChar.isspace())
    sId = re.sub(r"\s+", "-", sId.strip()).lower()
    sId = re.sub(r"^[^a-z\u00c0-\uffff]+", "", sId)
    return sId or "section"


def assignIdentifiers(lLines):
    """Every heading's identifier as Pandoc assigns them, in document order. Returns a list of (line number, level, id)."""
    lFound, dUsed, iFence = [], {}, 0
    for iLine, sLine in enumerate(lLines):
        bFenceLine, iFence = fenceStep(sLine, iFence)
        if bFenceLine:
            continue
        if iFence: continue
        oHeading = re.match(r"^(#{1,6}) (.+?)\s*#*\s*$", sLine)
        if not oHeading: continue
        sBase = pandocIdentifier(oHeading.group(2))
        sId, iSuffix = sBase, 0
        while sId in dUsed:
            iSuffix += 1
            sId = sBase + "-" + str(iSuffix)
        dUsed[sId] = True
        lFound.append((iLine, len(oHeading.group(1)), sId))
    return lFound


def rewriteLinks(sText, sPageUrl, dAnchors, sSiteHost):
    """Points a link at the article in this guide when the guide holds it, and at the live page when it does not."""
    def replaceLink(oMatch):
        sLabel, sTarget = oMatch.group(1), oMatch.group(2)
        if sTarget.startswith("#"): return sLabel
        if sTarget.startswith(("mailto:", "tel:")): return oMatch.group(0)
        sAbsolute = urllib.parse.urljoin(sPageUrl, sTarget)
        oParts = urllib.parse.urlsplit(sAbsolute)
        if oParts.netloc.lower() != sSiteHost.lower(): return "[" + sLabel + "](" + sAbsolute + ")"
        sKey = keyOfUrl(sAbsolute)
        if sKey in dAnchors: return "[" + sLabel + "](#" + sPlaceholder + sKey + sPlaceholder + ")"
        sPath = re.sub(r"\.mdx?$", "", oParts.path)
        sPath = re.sub(r"/index$", "/", sPath)
        return "[" + sLabel + "](" + oParts.scheme + "://" + oParts.netloc + sPath + ("#" + oParts.fragment if oParts.fragment else "") + ")"

    def replaceImage(oMatch):
        sAlt = oMatch.group(1).strip()
        return "(Image: " + sAlt + ")" if sAlt else ""

    lOut, iFence = [], 0
    for sLine in sText.split("\n"):
        bFenceLine, iFence = fenceStep(sLine, iFence)
        if bFenceLine:
            lOut.append(sLine)
            continue
        if iFence:
            lOut.append(sLine)
            continue
        # A link's label may itself hold code ([`pre_tool_call`](#pre_tool_call)), so links are found across the whole
        # line and only a link that STARTS inside a code span is left alone.
        lCode = [oSpan.span() for oSpan in re.finditer(r"`[^`]*`", sLine)]
        fnOutside = lambda oMatch, fnDo: oMatch.group(0) if any(iStart < oMatch.start() < iEnd for iStart, iEnd in lCode) else fnDo(oMatch)
        sLine = re.sub(r"!\[([^\]]*)\]\([^)]*\)", lambda oMatch: fnOutside(oMatch, replaceImage), sLine)
        # A link with no words (a heading's link icon) says nothing to a reader.
        lCode = [oSpan.span() for oSpan in re.finditer(r"`[^`]*`", sLine)]
        sLine = re.sub(r"(?<!!)\[\s*\]\([^)]*\)", lambda oMatch: fnOutside(oMatch, lambda oInner: ""), sLine)
        lCode = [oSpan.span() for oSpan in re.finditer(r"`[^`]*`", sLine)]
        sLine = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", lambda oMatch: fnOutside(oMatch, replaceLink), sLine)
        lOut.append(sLine)
    return "\n".join(lOut)


def labelOneAddress(oMatch):
    """Builds the replacement for one address left bare in prose (the builder's rule)."""
    sUrl = oMatch.group(1).rstrip(".,;:")
    sTail = oMatch.group(1)[len(sUrl):]
    return "[" + readableAddress(sUrl) + "](" + sUrl + ")" + sTail


def readableAddress(sUrl):
    """An address as a reader hears it: host and path, without the scheme, a www or a closing slash."""
    return re.sub(r"^https?://(www\.)?", "", sUrl).rstrip("/")


def labelProse(lLines):
    """Labels bare addresses and escapes dollar signs in prose, leaving code exactly as the publisher wrote it."""
    lOut, iFence = [], 0
    for sLine in lLines:
        bFenceLine, iFence = fenceStep(sLine, iFence)
        if bFenceLine:
            lOut.append(sLine)
            continue
        if iFence:
            lOut.append(sLine)
            continue
        # AN ADDRESS IN BRACKETS THAT LINKS NOWHERE (version 8, 10 December 2026). IntelliJ IDEA's Code With Me page
        # shows the shape of an invitation as "[https://code-with-me.jetbrains.com/remoteDev...]", an example cut
        # short, not a link: no address follows it, so it was neither labelled nor linked, and the guide's gate
        # failed on a bare address. Such an example is code to read, so it becomes inline code, as written.
        sLine = re.sub(r"\[(https?://[^\]\s]+?)((?:\\\s)*)\\?\](?![\(\[])", lambda oMatch: "`" + oMatch.group(1) + "`", sLine)
        lParts = sLine.split("`")
        for iPart in range(0, len(lParts), 2):
            sPart = re.sub(r"(?<!\\)\$", r"\\$", lParts[iPart])
            sPart = re.sub(r"\[(https?://[^\]\s]+)\]\(([^)\s]+)\)", lambda oMatch: "[" + readableAddress(oMatch.group(1)) + "](" + oMatch.group(2) + ")", sPart)
            sPart = re.sub(r"(?<![\(\[<])(https?://[A-Za-z0-9-]+\.[A-Za-z]{2,}[^\s\)\]<>\"'`]*)", labelOneAddress, sPart)
            sPart = re.sub(r"<(https?://[^>\s]+)>", lambda oMatch: labelOneAddress(re.match(r"(.*)", oMatch.group(1))), sPart)
            lParts[iPart] = sPart
        lOut.append("`".join(lParts))
    return lOut


def balanceFences(lLines):
    """Closes a code fence an article leaves open (the builder's rule)."""
    iFence = 0
    for sLine in lLines:
        bFenceLine, iFence = fenceStep(sLine, iFence)
    if not iFence: return lLines
    logging.warning("an article left a code fence open; closing it")
    return list(lLines) + [("`" if iFence > 0 else "~") * abs(iFence), ""]


def renumberHeadings(lLines):
    """Renumbers an article's own headings by nesting depth from level four (the builder's rule)."""
    lOut, lStack, iFence = [], [], 0
    for sLine in lLines:
        bFenceLine, iFence = fenceStep(sLine, iFence)
        if bFenceLine:
            lOut.append(sLine)
            continue
        # A heading inside a list item arrives indented, and is still a heading to Pandoc.
        oHeading = None if iFence else re.match(r"^(\s*)(#{1,6}) (.+)$", sLine)
        if not oHeading:
            lOut.append(sLine)
            continue
        iSource = len(oHeading.group(2))
        while lStack and lStack[-1] >= iSource: lStack.pop()
        iLevel = min(6, 4 + len(lStack))
        lStack.append(iSource)
        # Pandoc reads a heading only after a blank line; without one, the line is text in a paragraph.
        if lOut and lOut[-1].strip(): lOut.append("")
        lOut.append(oHeading.group(1) + "#" * iLevel + " " + oHeading.group(3))
    return lOut


def sortKeyTitle(sTitle):
    """Case-insensitive title order, ignoring a leading A, An or The."""
    sKey = re.sub(r"\s+", " ", sTitle.strip().lower())
    for sArticle in ("a ", "an ", "the "):
        if sKey.startswith(sArticle): return sKey[len(sArticle):]
    return sKey


def sortKeyCategory(sCategory):
    """Alphabetical, except that Miscellaneous always comes last."""
    return "zzzz" if sCategory == sMiscellaneous else sortKeyTitle(sCategory)


def treeCategory(dProduct, sKey, sSection, dTitles):
    """For a publisher whose index gives few sections: the section, then the page tree beneath it."""
    sSectionName = sSection if sSection in dProduct["dSectionRoots"] else ""
    if not sSectionName:
        if sKey.startswith("/docs/cli"): sSectionName = "CLI"
        elif sKey.startswith("/docs/web"): sSectionName = "Web"
        elif any(sKey.startswith(sPrefix) for sPrefix in dProduct["lSharedPrefixes"]): sSectionName = "Shared"
        else: sSectionName = "IDE"
    sRoot = dProduct["dSectionRoots"][sSectionName]
    sLabel = dProduct["dSectionLabels"][sSectionName]
    sRest = sKey[len(sRoot):].strip("/") if sKey.startswith(sRoot) else sKey.strip("/")
    if not sRest or sRest == "index": return sLabel + ": Getting started", sLabel
    sGroup = sRest.split("/")[0]
    sGroupTitle = dTitles.get(sRoot.rstrip("/") + "/" + sGroup, sGroup.replace("-", " ").capitalize())
    return sLabel + ": " + sGroupTitle, sLabel


def prefixCategory(dProduct, sKey):
    """For a publisher whose index has one heading (version 4): the category the page name's first word names. The
    first word ends at a hyphen, an underscore or a slash, so spaces-gpus and xet/overview give spaces and xet."""
    sPrefix = dProduct.get("sPathPrefix", "/")
    sName = sKey[len(sPrefix):] if sKey.startswith(sPrefix.rstrip("/")) else sKey.strip("/")
    sFirst = re.split(r"[-_/]", sName.strip("/"), 1)[0]
    return dProduct.get("dPrefixCategory", {}).get(sFirst, dProduct.get("sPrefixDefault", sMiscellaneous))


def pathCategory(dProduct, sKey):
    """For a publisher whose index has one heading and whose page names do not carry the subject in a first word
    (version 5): the category of the longest key in dPrefixCategory that the path, after sPathPrefix, begins with, so
    windsurf/cascade can name a category apart from the rest of windsurf. A path no key fits goes to sPrefixDefault."""
    sPrefix = dProduct.get("sPathPrefix", "/").rstrip("/")
    sRest = (sKey[len(sPrefix):] if sKey.startswith(sPrefix) else sKey).strip("/")
    sBest, sCategory = "", dProduct.get("sPrefixDefault", sMiscellaneous)
    for sStart, sName in dProduct.get("dPrefixCategory", {}).items():
        if (sRest == sStart or sRest.startswith(sStart + "/")) and len(sStart) > len(sBest): sBest, sCategory = sStart, sName
    return sCategory


def collectArticles(dProduct, sFolder, sPandoc):
    """Reads the harvest into (category, title, key, page address, text) and counts what was left out and why."""
    sIndexPath = os.path.join(sFolder, "llms.txt")
    # The page list's own llms.txt names pages by their addresses, already absolute and already the pages' own.
    dIndexProduct = {} if dProduct["sMode"] == "pagelist" else dProduct
    lEntries = parseIndex(readText(sIndexPath), dIndexProduct) if os.path.isfile(sIndexPath) else []
    dIndex = {}
    for dEntry in lEntries: dIndex.setdefault(keyOfUrl(dEntry["sUrl"]), dEntry)
    dTitles = {sKey: dEntry["sTitle"] for sKey, dEntry in dIndex.items()}
    dLeftOut, lArticles = {}, []
    if dProduct["sMode"] == "full":
        lPages = splitFullManual(dProduct, readText(os.path.join(sFolder, "llms-full.txt")))
    elif dProduct["sMode"] == "sitemap":
        lPages = []
        lRows = [sLine.split("\t") for sLine in readText(os.path.join(sFolder, "manifest.txt")).splitlines()[1:]]
        say("%s: Pandoc is reading %d web pages" % (dProduct["sProduct"], sum(1 for lRow in lRows if len(lRow) >= 2 and lRow[1])))
        for lRow in lRows:
            if len(lRow) >= 3 and lRow[2].startswith("left out: "):
                dLeftOut[lRow[2][10:]] = dLeftOut.get(lRow[2][10:], 0) + 1
                continue
            if len(lRow) < 2 or not lRow[1]: continue
            sKey = keyOfUrl(lRow[0])
            sTitle, sText = htmlToMarkdown(sPandoc, readText(os.path.join(sFolder, lRow[1])), sKey)
            if not sText.strip():
                logging.warning("no article text found in %s", lRow[0])
                continue
            dIndex[sKey] = {"sTitle": sTitle or sKey.rsplit("/", 1)[-1].replace("-", " ").capitalize(), "sUrl": lRow[0],
                            "sSection": "", "sSubsection": ""}
            lPages.append((sKey, lRow[0], sText))
        dTitles = {sKey: dEntry["sTitle"] for sKey, dEntry in dIndex.items()}
    else:
        lPages = []
        dFiles = {}
        for sLine in readText(os.path.join(sFolder, "manifest.txt")).splitlines()[1:]:
            lParts = sLine.split("\t")
            if len(lParts) >= 2 and lParts[1]: dFiles[keyOfUrl(lParts[0])] = (lParts[0], lParts[1])
        setHosts = {urllib.parse.urlsplit(dProduct["sIndexUrl"]).netloc.lower()} | {s.lower() for s in dProduct.get("lHosts", [])}
        lWebPages = [sKey for sKey in dIndex if sKey in dFiles and dFiles[sKey][1].lower().endswith(".htm")]
        if lWebPages: say("%s: Pandoc is reading %d web pages" % (dProduct["sProduct"], len(lWebPages)))
        for sKey, dEntry in dIndex.items():
            if sKey in dFiles:
                sText = readText(os.path.join(sFolder, dFiles[sKey][1]))
                # A page read as a web page because its Markdown copy did not answer (version 5).
                if dFiles[sKey][1].lower().endswith(".htm"):
                    sText = htmlToMarkdown(sPandoc, sText, sKey)[1]
                    if not sText.strip():
                        logging.warning("no article text found in %s", dFiles[sKey][0])
                        continue
                lPages.append((sKey, dFiles[sKey][0], sText))
            elif urllib.parse.urlsplit(dEntry["sUrl"]).netloc.lower() in setHosts:
                sReason = exclusionReason(dProduct, sKey, dEntry["sSection"], dEntry.get("lChain"))
                if sReason: dLeftOut[sReason] = dLeftOut.get(sReason, 0) + 1
                else: logging.warning("listed in the index but not gathered: %s", dEntry["sUrl"])
    dTexts = {}
    # Shorter addresses first, so a page served twice is kept at its plainer address (/docs/billing, not /docs/cli/billing).
    lPages.sort(key=lambda tPage: (tPage[0].count("/"), tPage[0]))
    for sKey, sPageUrl, sText in lPages:
        # A page served at two addresses (Kiro gives its shared pages an IDE and a CLI address) is kept once.
        sDigest = hashlib.sha1(re.sub(r"\s+", " ", sText).strip().encode("utf-8")).hexdigest()
        if sDigest in dTexts:
            sReason = "second copies of pages published at two addresses"
            dLeftOut[sReason] = dLeftOut.get(sReason, 0) + 1
            logging.info("left out: %s is the same page as %s", sKey, dTexts[sDigest])
            continue
        dTexts[sDigest] = sKey
        dEntry = dIndex.get(sKey)
        sSection = dEntry["sSection"] if dEntry else ""
        sReason = exclusionReason(dProduct, sKey, sSection, dEntry.get("lChain") if dEntry else None)
        if sReason:
            dLeftOut[sReason] = dLeftOut.get(sReason, 0) + 1
            logging.info("left out: %s (%s)", sKey, sReason)
            continue
        # A page list names pages by address only (version 5), so their titles are their own first headings.
        if dEntry and dProduct["sMode"] != "pagelist": sTitle = dEntry["sTitle"]
        else:
            oFirst = re.search(r"(?m)^# (.+)$", sText) or re.search(r"(?m)^title:\s*[\"']?(.+?)[\"']?\s*$", sText)
            sTitle = oFirst.group(1).strip() if oFirst else sKey.rsplit("/", 1)[-1].replace("-", " ").capitalize()
        if dProduct.get("sSectionStrip"): sSection = re.sub("^" + re.escape(dProduct["sSectionStrip"]), "", sSection)
        if dProduct["sCategoryMode"] == "tree":
            sCategory, sShort = treeCategory(dProduct, sKey, sSection, dTitles)
        elif dProduct["sCategoryMode"] == "prefix":
            sCategory = prefixCategory(dProduct, sKey)
            sShort = sCategory
        elif dProduct["sCategoryMode"] == "path":
            sCategory = pathCategory(dProduct, sKey)
            sShort = sCategory
        elif dProduct["sCategoryMode"] == "subsections" and dEntry:
            sCategory = dEntry["sSubsection"] or sSection
            sShort = sCategory
        elif dEntry:
            # A heading that repeats its section's name ("Getting started" under "Getting started") adds nothing.
            sSub = dEntry["sSubsection"] if dEntry["sSubsection"].strip().lower() != sSection.strip().lower() else ""
            sCategory = sSection + (": " + sSub if sSub else "")
            sShort = sSection
        else:
            sFirstSegment = sKey[len(dProduct.get("sPathPrefix", "/")):].split("/")[0] if sKey.startswith(dProduct.get("sPathPrefix", "/")) else ""
            sCategory = dProduct.get("dPrefixCategory", {}).get(sFirstSegment, sMiscellaneous)
            sShort = sCategory
            logging.info("not in the index, placed by its path: %s -> %s", sKey, sCategory)
        lArticles.append({"sCategory": sCategory.strip() or sMiscellaneous, "sShort": sShort, "sTitle": sTitle,
                          "sKey": sKey, "sPageUrl": sPageUrl, "sText": sText})
    return lArticles, dLeftOut


def settleTitles(lArticles):
    """Folds one-article categories and gives every article a title, and so an anchor, of its own."""
    dCount = {}
    for dArticle in lArticles: dCount[dArticle["sCategory"]] = dCount.get(dArticle["sCategory"], 0) + 1
    for dArticle in lArticles:
        if dCount[dArticle["sCategory"]] < 2:
            # In a tree, a lone page first joins its own section's general pages before it falls to Miscellaneous.
            dArticle["sCategory"] = dArticle["sShort"] + ": General" if dArticle["sShort"] and dArticle["sShort"] != dArticle["sCategory"] else sMiscellaneous
    dCount = {}
    for dArticle in lArticles: dCount[dArticle["sCategory"]] = dCount.get(dArticle["sCategory"], 0) + 1
    for dArticle in lArticles:
        if dCount[dArticle["sCategory"]] < 2: dArticle["sCategory"] = sMiscellaneous
    for dArticle in lArticles: dArticle["sBaseTitle"] = dArticle["sTitle"]
    dGroups = {}
    for dArticle in lArticles: dGroups.setdefault(dArticle["sTitle"].lower(), []).append(dArticle)
    lWays = [lambda dItem: dItem["sShort"], lambda dItem: dItem["sCategory"].split(": ")[-1],
             lambda dItem: dItem["sKey"].strip("/").replace("/", " ")]
    for lSame in dGroups.values():
        if len(lSame) < 2: continue
        # The first description that tells every copy apart: the section, then the category, then the page's path.
        for fnWay in lWays:
            lValues = [fnWay(dItem) for dItem in lSame]
            if all(lValues) and len({s.lower() for s in lValues}) == len(lValues): break
        for dItem in lSame: dItem["sTitle"] = dItem["sTitle"] + " (" + fnWay(dItem) + ")"
    dTaken = {}
    for dArticle in lArticles:
        sAnchor = pandocIdentifier(dArticle["sTitle"])
        if sAnchor in dTaken:
            dArticle["sTitle"] = dArticle["sTitle"] + " (" + dArticle["sKey"].strip("/").replace("/", " ") + ")"
            sAnchor = pandocIdentifier(dArticle["sTitle"])
        dTaken[sAnchor] = True
    return lArticles


def leftOutSentence(dLeftOut):
    """The preamble's count of what was left out, largest first."""
    if not dLeftOut: return "Nothing was left out."
    lParts = ["%s (%d page%s)" % (sReason, iCount, "" if iCount == 1 else "s")
              for sReason, iCount in sorted(dLeftOut.items(), key=lambda tItem: (-tItem[1], tItem[0]))]
    if len(lParts) == 1: return "Left out: " + lParts[0] + "."
    if len(lParts) == 2: return "Left out: " + lParts[0] + " and " + lParts[1] + "."
    return "Left out: " + "; ".join(lParts[:-1]) + "; and " + lParts[-1] + "."


def codeFilterPath():
    """A one-line Pandoc filter, written once, that labels a code block with no language as text. Pandoc writes a
    labelled block between fences, which every check here reads correctly; an unlabelled one it would indent, and an
    indented comment line or address then looks like prose."""
    sPath = os.path.join(tempfile.gettempdir(), "getLlmsGuideCode.lua")
    if not os.path.isfile(sPath):
        # Written without a byte order mark, which Lua would read as code.
        io.open(sPath, "w", encoding="utf-8").write("function CodeBlock(oBlock)\n  if #oBlock.classes == 0 then oBlock.classes = {\"text\"} end\n  return oBlock\nend\n")
    return sPath


def normalizeMarkdown(sPandoc, sText, sKey):
    """Reads an article as the publisher wrote it (GitHub-style Markdown) and writes it as Pandoc's Markdown, so a
    heading, a code block or a list means the same to this script as to Pandoc. Unchanged when Pandoc is not here."""
    if not sPandoc: return sText
    lCommand = [sPandoc, "-f", "gfm-gfm_auto_identifiers", "--lua-filter", codeFilterPath(), "-t",
                "markdown-smart-header_attributes-link_attributes-bracketed_spans-native_divs-native_spans-simple_tables-multiline_tables-grid_tables",
                "--wrap=none"]
    oResult = subprocess.run(lCommand, input=sText.encode("utf-8"), capture_output=True)
    if oResult.returncode != 0:
        logging.warning("Pandoc could not read %s (exit %d): %s; kept as gathered", sKey, oResult.returncode, oResult.stderr.decode("utf-8", "replace")[-300:])
        return sText
    return oResult.stdout.decode("utf-8", "replace").replace("\r\n", "\n")


def buildGuideText(dProduct, lArticles, dLeftOut, sDate, sPandoc):
    """The finished guide, in the collection's shape, with every internal link pointing at Pandoc's own identifier."""
    sHost = urllib.parse.urlsplit(dProduct["sIndexUrl"]).netloc
    dAnchors = {dArticle["sKey"]: True for dArticle in lArticles}
    sPreamble = " ".join([dProduct["sIntro"].format(date=sDate, count=len(lArticles)), leftOutSentence(dLeftOut),
                          dProduct["sCaution"], dProduct["sSiblings"]])
    lLines = ["---", "title: \"" + dProduct["sTitle"] + "\"", "lang: en", "license: \"CC BY-SA 4.0\"",
              "license_url: \"https://creativecommons.org/licenses/by-sa/4.0/\"", "---", "", "# " + dProduct["sTitle"], "",
              sPreamble, "", sLicense, "", "## Contents", ""]
    dCategories = {}
    for dArticle in lArticles: dCategories.setdefault(dArticle["sCategory"], []).append(dArticle)
    lOrder = []
    for sCategory in sorted(dCategories, key=sortKeyCategory):
        dCategories[sCategory].sort(key=lambda dItem: sortKeyTitle(dItem["sTitle"]))
        lOrder.extend(dCategories[sCategory])
        lLines.append("- " + sCategory)
        for dArticle in dCategories[sCategory]:
            lLines.append("    - [" + dArticle["sTitle"] + "](#" + sPlaceholder + dArticle["sKey"] + sPlaceholder + ")")
    lLines.append("")
    lThin = []
    if sPandoc: say("%s: Pandoc is reading %d articles" % (dProduct["sProduct"], len(lOrder)))
    for sCategory in sorted(dCategories, key=sortKeyCategory):
        lLines.extend(["## " + sCategory, ""])
        for dArticle in dCategories[sCategory]:
            sBody = dropTitleHeading(stripComponents(dArticle["sText"].replace("\r\n", "\n")), dArticle["sBaseTitle"])
            sBody = normalizeMarkdown(sPandoc, sBody, dArticle["sKey"])
            # After Pandoc, which numbers each article's notes from 1 again (version 6, second try).
            sBody = ownFootnotes(sBody, dArticle["sKey"])
            sBody = rewriteLinks(sBody, dArticle["sPageUrl"], dAnchors, sHost)
            lBody = labelProse(renumberHeadings(balanceFences(sBody.split("\n"))))
            lClean = []
            for sLine in lBody:
                if sLine.strip() == "" and lClean and lClean[-1].strip() == "": continue
                lClean.append(sLine.rstrip())
            while lClean and not lClean[0].strip(): lClean.pop(0)
            while lClean and not lClean[-1].strip(): lClean.pop()
            if len(" ".join(lClean).split()) < iMinimumWords: lThin.append(dArticle["sKey"])
            lLines.extend(["### " + dArticle["sTitle"], ""] + lClean + [""])
    for sKey in lThin: logging.info("a short article, kept as the publisher wrote it: %s", sKey)
    # The article headings are the level-three headings after the contents list, one per article in order.
    lFlat = []
    for sLine in lLines: lFlat.extend(sLine.split("\n"))
    iContents = lFlat.index("## Contents")
    # Pandoc decides the identifiers, so Pandoc is asked; working them out here is only the fallback, because a
    # publisher's page can hold a line that looks like a heading to a reader and is not one to Pandoc.
    lArticleIds = pandocArticleIds(sPandoc, "\n".join(lFlat))
    if lArticleIds is None or len(lArticleIds) != len(lOrder):
        logging.warning("Pandoc's heading identifiers could not be used (%s); working them out instead",
                        "no Pandoc" if lArticleIds is None else "%d for %d articles" % (len(lArticleIds), len(lOrder)))
        lArticleIds = [sId for iLine, iLevel, sId in assignIdentifiers(lFlat) if iLevel == 3 and iLine > iContents]
    dIds = {dArticle["sKey"]: sId for dArticle, sId in zip(lOrder, lArticleIds)}
    if len(lArticleIds) != len(lOrder): logging.error("%d article headings found for %d articles", len(lArticleIds), len(lOrder))
    for dArticle in lOrder:
        if dIds.get(dArticle["sKey"]) != pandocIdentifier(dArticle["sTitle"]):
            logging.info("identifier made unique by Pandoc: %s -> %s", dArticle["sTitle"], dIds.get(dArticle["sKey"]))
    sText = sNewLine.join(lFlat) + sNewLine
    sText = re.sub(re.escape(sPlaceholder) + r"(.*?)" + re.escape(sPlaceholder), lambda oMatch: dIds.get(oMatch.group(1), "missing"), sText)
    return sText, dCategories


def pandocArticleIds(sPandoc, sText):
    """The identifiers Pandoc itself gives the level-three headings, in order, or None when Pandoc cannot say."""
    if not sPandoc: return None
    oResult = subprocess.run([sPandoc, "-f", "markdown", "-t", "html5"], input=sText.encode("utf-8"), capture_output=True)
    logging.info("pandoc asked for heading identifiers: exit %d %s", oResult.returncode, oResult.stderr.decode("utf-8", "replace")[-300:])
    if oResult.returncode != 0: return None
    return re.findall(r"<h3\b[^>]*\bid=\"([^\"]*)\"", oResult.stdout.decode("utf-8", "replace"))


def pageGates(sPagePath, bRaw=False):
    """Checks the built .htm. As Pandoc built it: every internal link has a target. Finished: one level-one heading
    and no identifier used twice."""
    lFailures = []
    sPage = readText(sPagePath)
    if bRaw:
        dIds = {sId: True for sId in re.findall(r"\sid=\"([^\"]+)\"", sPage)}
        lMissing = sorted({sHref for sHref in re.findall(r"href=\"#([^\"]+)\"", sPage) if sHref not in dIds})
        if lMissing: lFailures.append("%d internal links in the .htm have no target, first #%s" % (len(lMissing), lMissing[0]))
        for sFailure in lFailures: logging.error("PAGE GATE FAILED for %s: %s", sPagePath, sFailure)
        return lFailures
    lIds = re.findall(r"\sid=\"([^\"]+)\"", sPage)
    dIds = {}
    for sId in lIds: dIds[sId] = dIds.get(sId, 0) + 1
    lDouble = [sId for sId, iCount in dIds.items() if iCount > 1]
    if lDouble: lFailures.append("%d identifiers used twice in the .htm, first %s" % (len(lDouble), lDouble[0]))
    lMissing = sorted({sHref for sHref in re.findall(r"href=\"#([^\"]+)\"", sPage) if sHref not in dIds})
    if lMissing: lFailures.append("%d internal links in the .htm have no target, first #%s" % (len(lMissing), lMissing[0]))
    iHeadings = len(re.findall(r"(?i)<h1\b", sPage))
    if iHeadings != 1: lFailures.append("the .htm has %d level-one headings" % iHeadings)
    for sFailure in lFailures: logging.error("PAGE GATE FAILED for %s: %s", sPagePath, sFailure)
    return lFailures


def runGates(sProduct, sPath, sText):
    """Checks one finished guide and logs every result (the builder's gates)."""
    lFailures = []
    binHead = io.open(sPath, "rb").read(3)
    if binHead != b"\xef\xbb\xbf": lFailures.append("no byte order mark")
    if b"\r\n" not in io.open(sPath, "rb").read(): lFailures.append("no Windows line endings")
    lOutside, iFence = [], 0
    for sLine in sText.split(sNewLine):
        bFenceLine, iFence = fenceStep(sLine, iFence)
        if bFenceLine:
            continue
        if not iFence: lOutside.append(sLine)
    sBare = sNewLine.join(lOutside)
    iArticles = len(re.findall(r"^### ", sBare, re.M))
    sContents = sBare.split("## Contents", 1)[-1].split(sNewLine + "## ", 1)[0]
    iContents = len(re.findall(r"^    - \[", sContents, re.M))
    if iArticles != iContents: lFailures.append("contents lists %d entries against %d articles" % (iContents, iArticles))
    if iArticles < 3: lFailures.append("fewer than three articles")
    lWordCounts = sorted(len(s.split()) for s in re.split(r"(?m)^### .+$", sBare)[1:])
    iMedian = lWordCounts[len(lWordCounts) // 2] if lWordCounts else 0
    if iMedian < 25: lFailures.append("the median article holds only %d words" % iMedian)
    lLines = sText.split(sNewLine)
    if lLines and lLines[0].strip().lstrip("\ufeff") == "---":
        iEnd = next((i for i in range(1, len(lLines)) if lLines[i].strip() == "---"), 0)
        lLines = lLines[iEnd + 1:]
    lBare, iFence = [], 0
    for sLine in lLines:
        bFenceLine, iFence = fenceStep(sLine, iFence)
        if bFenceLine:
            continue
        if iFence: continue
        sProse = "".join(sLine.split("`")[0::2])
        sWithoutLinks = re.sub(r"\]\([^)]*\)", "]", sProse)
        if re.search(r"\bhttps?://[A-Za-z0-9-]+\.[A-Za-z]{2,}", sWithoutLinks): lBare.append(sProse)
    if lBare:
        lFailures.append("%d lines carry a bare address" % len(lBare))
        for sLine in lBare[:5]: logging.info("bare address: %s", sLine[:200])
    dKnown = {sId: True for iLine, iLevel, sId in assignIdentifiers(sText.split(sNewLine))}
    lBroken = sorted({oMatch.group(1) for oMatch in re.finditer(r"\]\(#([^\)]+)\)", sBare) if oMatch.group(1) not in dKnown})
    if lBroken: logging.info("%d internal links point at no heading by this script's own reckoning, first #%s; the .htm check decides", len(lBroken), lBroken[0])
    if iFence: lFailures.append("a code fence is left open at the end of the guide")
    dSeen = {}
    for sHeading in re.findall(r"^### (.+)$", sBare, re.M):
        sTitleKey = sHeading.strip().lower()
        if sTitleKey in dSeen: lFailures.append("two articles share the title " + sHeading)
        dSeen[sTitleKey] = True
    iLevel = 1
    for oMatch in re.finditer(r"(?m)^(#{1,6}) ", sBare):
        iThis = len(oMatch.group(1))
        if iThis > iLevel + 1: lFailures.append("heading level jumps from %d to %d" % (iLevel, iThis))
        iLevel = iThis
    for sFailure in lFailures[:10]: logging.error("GATE FAILED for %s: %s", sProduct, sFailure)
    logging.info("%s gates: %d articles, median %d words, %d failures", sProduct, iArticles, iMedian, len(lFailures))
    return lFailures, iArticles, iMedian


def loadFixPages(sHere):
    """The kit's fixPages.py: first the kit this script belongs to (scripts -> app-help-guide -> skills -> .claude ->
    the kit), then the HomerDev variable's, then C:\\HomerDev's."""
    sKit = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
    for sFolder in (os.path.join(sKit, "scripts"), os.path.join(os.environ.get("HomerDev", "") or r"C:\HomerDev", "scripts"), sHere):
        sPath = os.path.join(sFolder, "fixPages.py")
        if not os.path.isfile(sPath): continue
        try:
            oSpec = importlib.util.spec_from_file_location("fixPagesModule", sPath)
            oModule = importlib.util.module_from_spec(oSpec)
            oSpec.loader.exec_module(oModule)
        except Exception as oError:
            logging.warning("fixPages at %s could not be loaded: %s", sPath, oError)
            continue
        if hasattr(oModule, "loadRules") or hasattr(oModule, "buildPage"):
            logging.info("fixPages loaded from %s (%s)", sPath, "version 4 rules" if hasattr(oModule, "loadRules") else "version 3")
            return oModule
        logging.warning("fixPages at %s has neither loadRules nor buildPage; not used", sPath)
    logging.warning("fixPages.py was not found; the .htm is built with Pandoc directly")
    return None


def findPandoc(oFixPages):
    """The newest Pandoc, chosen the kit's way when the kit is here."""
    sPandoc = oFixPages.findPandoc() if oFixPages and hasattr(oFixPages, "findPandoc") else ""
    return sPandoc or shutil.which("pandoc") or ""


def buildPage(oFixPages, sMarkdownPath, sTitle):
    """Builds the .htm pair the kit's way. Returns True when it has exactly one level-one heading."""
    sPandoc = findPandoc(oFixPages)
    if not sPandoc:
        logging.error("Pandoc was not found, so %s has no .htm", sMarkdownPath)
        return False
    if oFixPages and hasattr(oFixPages, "buildPage") and not hasattr(oFixPages, "loadRules"):
        return oFixPages.buildPage(sPandoc, oFixPages.kitHeadingRule(), sMarkdownPath, sTitle)
    sFolder = os.path.dirname(os.path.abspath(sMarkdownPath))
    sPagePath = sMarkdownPath[:-3] + ".htm"
    oRules = oFixPages.loadRules() if oFixPages else None
    lCommand = [sPandoc, sMarkdownPath, "-f", "markdown", "-t", "html5", "--standalone", "--toc", "--toc-depth=2",
                "-M", "pagetitle=" + sTitle, "-M", "lang=" + (oRules.sLang if oRules else "en"), "-o", sPagePath]
    if not oRules: lCommand[-2:-2] = ["-M", "title="]
    oResult = subprocess.run(lCommand, capture_output=True)
    logging.info("RUN %s: exit %d %s", " ".join(lCommand), oResult.returncode, oResult.stderr.decode("utf-8", "replace")[-400:])
    if oResult.returncode != 0: return False
    sPage = readText(sPagePath).replace("\r\n", "\n")
    # Checked as Pandoc built it, before the kit's finish quietly turns a link to nothing into plain text.
    lRawFailures = pageGates(sPagePath, True)
    if lRawFailures: return False
    if oRules:
        # The kit's two page rules, exactly as fixPages version 4 applies them: one level-one heading, then the finish
        # (language, main landmark, unique identifiers, links that lead somewhere).
        sPage = oRules.oneTitleHeading(sPage)
        setLocal = {s.lower() for s in os.listdir(sFolder)}
        sPage, dDone = oRules.finishPage(sPage, setLocal, oFixPages.readFixes(sFolder))
        logging.info("%s finished by the kit's rules: %s", sPagePath, ", ".join("%s %d" % t for t in sorted(dDone.items())) or "unchanged")
    writeText(sPagePath, sPage)
    return len(re.findall(r"(?i)<h1\b", sPage)) == 1


def buildProduct(dProduct, sHere, oFixPages, sDate):
    """Builds one guide and its pair from the harvest. Returns True when every gate passed."""
    sFolder = harvestFolder(sHere, dProduct)
    if not os.path.isfile(os.path.join(sFolder, "manifest.txt")):
        say("%s: nothing gathered yet, so nothing to build" % dProduct["sProduct"])
        logging.error("%s: no harvest at %s", dProduct["sProduct"], sFolder)
        return False
    say("%s: building the guide" % dProduct["sProduct"])
    # "Gathered on" is the day the harvest was saved, so a later rebuild does not move the date.
    sDate = datetime.date.fromtimestamp(os.path.getmtime(os.path.join(sFolder, "manifest.txt"))).strftime("%d %B %Y").lstrip("0")
    lArticles, dLeftOut = collectArticles(dProduct, sFolder, findPandoc(oFixPages))
    lArticles = settleTitles(lArticles)
    sText, dCategories = buildGuideText(dProduct, lArticles, dLeftOut, sDate, findPandoc(oFixPages))
    sPath = os.path.join(sHere, dProduct["sName"] + ".md")
    writeText(sPath, sText)
    sText = readText(sPath).replace("\n", sNewLine).replace("\r\r\n", sNewLine)
    lFailures, iArticles, iMedian = runGates(dProduct["sProduct"], sPath, sText)
    logging.info("%s: %d articles in %d categories, %d words", dProduct["sProduct"], iArticles, len(dCategories), len(sText.split()))
    for sCategory in sorted(dCategories, key=sortKeyCategory): logging.info("    %s: %d", sCategory, len(dCategories[sCategory]))
    for sReason, iCount in sorted(dLeftOut.items()): logging.info("    left out, %s: %d", sReason, iCount)
    bPage = buildPage(oFixPages, sPath, dProduct["sTitle"])
    if not bPage: lFailures.append("the .htm pair did not build with one level-one heading")
    elif os.path.isfile(sPath[:-3] + ".htm"): lFailures.extend(pageGates(sPath[:-3] + ".htm"))
    say("%s: %s.md, %d article%s in %d categor%s, median %d words, %s" % (
        dProduct["sProduct"], dProduct["sName"], iArticles, "" if iArticles == 1 else "s", len(dCategories),
        "y" if len(dCategories) == 1 else "ies", iMedian, "all gates passed" if not lFailures else "%d gate%s failed (see the log)" % (
            len(lFailures), "" if len(lFailures) == 1 else "s")))
    return not lFailures


def main():
    # THE COLLECTION IS THE CURRENT FOLDER (version 3): the collection's scripts\getLlmsGuide.cmd starts it there. A
    # run from inside the kit would write guides into the kit, so it stops and says where to run it.
    sHere = os.getcwd()
    if os.path.isfile(os.path.join(sHere, "HomerDev.cs")) or os.path.abspath(sHere).startswith(os.path.dirname(os.path.abspath(__file__))):
        say("Run getLlmsGuide from the collection's folder, such as C:\\AppHelpGuides, not from the kit.")
        return 2
    sLogPath = startLog(sHere)
    lSwitches = [s.lower() for s in sys.argv[1:] if s.startswith("/")]
    lNames = [s.lower() for s in sys.argv[1:] if not s.startswith("/")]
    bGather = "/build" not in lSwitches
    bBuild = "/gather" not in lSwitches
    bFresh = "/fresh" in lSwitches
    lUnknown = [s for s in lNames if s not in [d["sKey"] for d in lProducts]]
    if lUnknown:
        say("Unknown product: " + ", ".join(lUnknown) + ". Known: " + ", ".join(d["sKey"] for d in lProducts) + ".")
        return 2
    lChosen = [d for d in lProducts if not lNames or d["sKey"] in lNames]
    logging.info("products %s; gather %s, build %s, fresh %s", ", ".join(d["sKey"] for d in lChosen), bGather, bBuild, bFresh)
    sDate = datetime.date.today().strftime("%d %B %Y").lstrip("0")
    dRobots = {}
    oFixPages = loadFixPages(sHere) if bBuild else None
    iFailed = 0
    for dProduct in lChosen:
        try:
            if bGather and not gatherProduct(dProduct, sHere, dRobots, bFresh):
                iFailed += 1
                continue
            # A probe builds nothing (version 5): what it found is read before a guide is attempted.
            if dProduct["sMode"] == "probe": continue
            if bBuild and not buildProduct(dProduct, sHere, oFixPages, sDate): iFailed += 1
        except Exception as oError:
            logging.exception("%s stopped with an error", dProduct["sProduct"])
            say("%s stopped with an error: %s (details in the log)" % (dProduct["sProduct"], oError))
            iFailed += 1
    say("Products needing a look: %d" % iFailed if iFailed else "Every product finished cleanly.")
    say("Log: " + sLogPath)
    return 1 if iFailed else 0


if __name__ == "__main__":
    sys.exit(main())
