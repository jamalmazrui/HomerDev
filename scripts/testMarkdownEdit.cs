// testMarkdownEdit.cs -- proves exec\CSharp\MarkdownEdit.cs (kit 1.468.0, 13 December 2026). Compiled at C# 5 and run by
// scripts\testMarkdownEdit.py; each check prints PASS or FAIL with what was expected and what came out. The expected texts
// were worked out case by case, and the identifiers checked against Pandoc 3's own for the same headings.

using System;
using System.Collections.Generic;
using Homer;

public static class TestMarkdownEdit
{
    private static int iPassed, iFailed;

    public static int Main()
    {
        expect("bold the word at the cursor", "make this bold now", MarkdownEdit.toggleEmphasis("make this bold now", 7, 0, "**", "Bold"), "make **this** bold now", 9, 0, "Bold");
        expect("bold off the word", "make **this** bold", MarkdownEdit.toggleEmphasis("make **this** bold", 9, 0, "**", "Bold"), "make this bold", 7, 0, "Not bold");
        expect("bold a selection", "make this bold", MarkdownEdit.toggleEmphasis("make this bold", 5, 5, "**", "Bold"), "make **this** bold", 7, 4, "Bold");
        expect("bold off around a selection", "a **x** b", MarkdownEdit.toggleEmphasis("a **x** b", 4, 1, "**", "Bold"), "a x b", 2, 1, "Not bold");
        expect("italic pair to type in", "a  b", MarkdownEdit.toggleEmphasis("a  b", 2, 0, "*", "Italic"), "a ** b", 3, 0, "Italic");
        expect("italic inside bold", "a **bc** d", MarkdownEdit.toggleEmphasis("a **bc** d", 4, 0, "*", "Italic"), "a ***bc*** d", 5, 0, "Italic");
        expect("step past the closing mark", "**typed**", MarkdownEdit.toggleEmphasis("**typed**", 7, 0, "**", "Bold"), "**typed**", 9, 0, "Not bold");
        expect("heading 2", "Title\nnext", MarkdownEdit.setHeading("Title\nnext", 2, 2), "## Title\nnext", 5, 0, "Heading 2");
        expect("heading 2 again is a paragraph", "## Title", MarkdownEdit.setHeading("## Title", 5, 2), "Title", 2, 0, "Paragraph");
        expect("heading 2 to 1", "## Title", MarkdownEdit.setHeading("## Title", 5, 1), "# Title", 4, 0, "Heading 1");
        expect("bulleted list", "one\ntwo\n\nthree", MarkdownEdit.toggleList("one\ntwo\n\nthree", 0, 14, false), "- one\n- two\n\n- three", 0, 20, "Bulleted list, 3 items");
        expect("bulleted list off", "- one\n- two", MarkdownEdit.toggleList("- one\n- two", 0, 11, false), "one\ntwo", 0, 7, "Not a list");
        expect("bullets to numbers", "- one\n- two", MarkdownEdit.toggleList("- one\n- two", 0, 11, true), "1. one\n2. two", 0, 13, "Numbered list, 2 items");
        expect("numbers by level", "a\n  b\n  c\nd", MarkdownEdit.toggleList("a\n  b\n  c\nd", 0, 11, true), "1. a\n  1. b\n  2. c\n2. d", 0, 23, "Numbered list, 4 items");
        expect("bullet on a blank line", "x\n\ny", MarkdownEdit.toggleList("x\n\ny", 2, 0, false), "x\n- \ny", 4, 0, "Bulleted list");
        expect("bulleted list, Windows line breaks", "one\r\ntwo", MarkdownEdit.toggleList("one\r\ntwo", 0, 8, false), "- one\r\n- two", 0, 12, "Bulleted list, 2 items");
        expect("lazy quote of a paragraph", "first line\nwraps here\n\nsecond para", MarkdownEdit.toggleQuote("first line\nwraps here\n\nsecond para", 3, 0), "> first line\nwraps here\n\nsecond para", 0, 0, "Quoted, 1 paragraph");
        expect("lazy quote of two", "first line\nwraps here\n\nsecond para", MarkdownEdit.toggleQuote("first line\nwraps here\n\nsecond para", 0, 34), "> first line\nwraps here\n\n> second para", 0, 38, "Quoted, 2 paragraphs");
        expect("quote off", "> first line\nwraps here\n\n> second para", MarkdownEdit.toggleQuote("> first line\nwraps here\n\n> second para", 0, 38), "first line\nwraps here\n\nsecond para", 0, 34, "Not quoted");
        expect("endnote", "One fact.\n\nAnother", MarkdownEdit.endnote("One fact.\n\nAnother", 8, "Source A."), "One fact[^1].\n\nAnother\n\n[^1]: Source A.\n", 12, 0, "Endnote 1");
        expect("second endnote", "One fact[^1].\n\nAnother\n\n[^1]: Source A.\n", MarkdownEdit.endnote("One fact[^1].\n\nAnother\n\n[^1]: Source A.\n", 20, "B"), "One fact[^1].\n\nAnoth[^2]er\n\n[^1]: Source A.\n[^2]: B\n", 24, 0, "Endnote 2");
        expect("table of contents", "---\ntitle: x\n---\n# Best Books\n\nIntro\n\n## Fiction (33)\n\n### The Wager\n\n### 1873\n\n```\n# not\n```\n## Fiction (33)\n## Science Fiction, Fantasy and Horror {#sf}\n", MarkdownEdit.tableOfContents("---\ntitle: x\n---\n# Best Books\n\nIntro\n\n## Fiction (33)\n\n### The Wager\n\n### 1873\n\n```\n# not\n```\n## Fiction (33)\n## Science Fiction, Fantasy and Horror {#sf}\n", 38, 3), "---\ntitle: x\n---\n# Best Books\n\nIntro\n\n## Table of Contents\n\n- [Fiction (33)](#fiction-33)\n  - [The Wager](#the-wager)\n  - [1873](#section)\n- [Fiction (33)](#fiction-33-1)\n- [Science Fiction, Fantasy and Horror](#sf)\n\n## Fiction (33)\n\n### The Wager\n\n### 1873\n\n```\n# not\n```\n## Fiction (33)\n## Science Fiction, Fantasy and Horror {#sf}\n", 38, 0, "Table of Contents, 5 headings");
        expect("table of contents refreshed", "---\ntitle: x\n---\n# Best Books\n\nIntro\n\n## Table of Contents\n\n- [Fiction (33)](#fiction-33)\n  - [The Wager](#the-wager)\n  - [1873](#section)\n- [Fiction (33)](#fiction-33-1)\n- [Science Fiction, Fantasy and Horror](#sf)\n\n## Fiction (33)\n\n### The Wager\n\n### 1873\n\n```\n# not\n```\n## Fiction (33)\n## Science Fiction, Fantasy and Horror {#sf}\n", MarkdownEdit.tableOfContents("---\ntitle: x\n---\n# Best Books\n\nIntro\n\n## Table of Contents\n\n- [Fiction (33)](#fiction-33)\n  - [The Wager](#the-wager)\n  - [1873](#section)\n- [Fiction (33)](#fiction-33-1)\n- [Science Fiction, Fantasy and Horror](#sf)\n\n## Fiction (33)\n\n### The Wager\n\n### 1873\n\n```\n# not\n```\n## Fiction (33)\n## Science Fiction, Fantasy and Horror {#sf}\n", 0, 2), "---\ntitle: x\n---\n# Best Books\n\nIntro\n\n## Table of Contents\n\n- [Fiction (33)](#fiction-33)\n- [Fiction (33)](#fiction-33-1)\n- [Science Fiction, Fantasy and Horror](#sf)\n\n## Fiction (33)\n\n### The Wager\n\n### 1873\n\n```\n# not\n```\n## Fiction (33)\n## Science Fiction, Fantasy and Horror {#sf}\n", 38, 0, "Table of Contents, 3 headings");
        // Identifiers, as Pandoc makes them.
        check("identifier, digits first", MarkdownEdit.identifier("1873"), "section");
        check("identifier, leading number dropped", MarkdownEdit.identifier("99 Ways to Die"), "ways-to-die");
        check("identifier, formatting and link", MarkdownEdit.identifier("Caf\u00e9 *Noir* [link](u)"), "caf\u00e9-noir-link");
        check("identifier, underscores and code", MarkdownEdit.identifier("snake_case _em_ and `code`"), "snake_case-em-and-code");
        check("identifier, periods kept", MarkdownEdit.identifier("Dr. Who? 3.5 Ways"), "dr.-who-3.5-ways");
        // GitHub's identifiers (13 December 2026), as github-slugger makes them for the same headings.
        check("GitHub identifier, digits first", MarkdownEdit.identifier("1873", true), "1873");
        check("GitHub identifier, leading number kept", MarkdownEdit.identifier("99 Ways to Die", true), "99-ways-to-die");
        check("GitHub identifier, periods dropped", MarkdownEdit.identifier("Dr. Who? 3.5 Ways", true), "dr-who-35-ways");
        check("GitHub identifier, hyphens kept apart", MarkdownEdit.identifier("A -- B", true), "a----b");
        check("GitHub identifier, formatting and link", MarkdownEdit.identifier("Caf\u00e9 *Noir* [link](u)", true), "caf\u00e9-noir-link");
        check("GitHub table of contents", MarkdownEdit.tableOfContents("# T\n\n## 1873\n\n## 1873\n\n## Go {#go}\n", 4, 3, true).sText, "## Table of Contents\n\n- [1873](#1873)\n- [1873](#1873-1)\n- [Go {#go}](#go-go)\n\n");
        List<MarkdownHeading> lHeadings = MarkdownEdit.headings("# A\n## B\n## B\n```\n# not\n```\n## C {#see}\n");
        check("headings found, code skipped", lHeadings.Count.ToString(), "4");
        check("a repeated heading", lHeadings[2].sId, "b-1");
        check("an explicit identifier", lHeadings[3].sId, "see");
        check("link", MarkdownEdit.link("Homer", "https://example.com"), "[Homer](https://example.com)");
        check("link with no words", MarkdownEdit.link("", "https://example.com"), "<https://example.com>");
        check("image", MarkdownEdit.image("A cat", "cat.png"), "![A cat](cat.png)");
        check("image with a space in its path", MarkdownEdit.image("A cat", "my cat.png"), "![A cat](<my cat.png>)");
        check("citation", MarkdownEdit.citation("@smith2020", "p. 33"), "[@smith2020, p. 33]");
        check("front matter keys", string.Join(",", MarkdownEdit.bibliographyKeys("---\nreferences:\n- id: doe99\n- id: abe01\n---\nText", "").ToArray()), "abe01,doe99");
        check("new text is Markdown", MarkdownEdit.extensionForText("Hello there"), "md");
        check("a web page", MarkdownEdit.extensionForText("<!DOCTYPE html><html></html>"), "htm");
        check("JSON", MarkdownEdit.extensionForText("{\"a\": 1}"), "json");
        check("inix", MarkdownEdit.extensionForText("[Options]\r\nName=Value\r\n"), "inix");
        check("a Markdown link is not inix", MarkdownEdit.extensionForText("[Homer](https://example.com) is a kit."), "md");
        Console.WriteLine("testMarkdownEdit: " + iPassed + " passed, " + iFailed + " failed");
        return iFailed == 0 ? 0 : 1;
    }

    private static void expect(string sWhat, string sBefore, MarkdownChange oChange, string sAfter, int iSelectStart, int iSelectLength, string sSaid)
    {
        string sActual;
        try { sActual = MarkdownEdit.apply(sBefore, oChange); }
        catch (Exception oError) { sActual = "ERROR " + oError.Message; }
        check(sWhat, sActual + " | select " + oChange.iSelectStart + " for " + oChange.iSelectLength + " | " + oChange.sSaid,
            sAfter + " | select " + iSelectStart + " for " + iSelectLength + " | " + sSaid);
    }

    private static void check(string sWhat, string sActual, string sExpected)
    {
        if (sActual == sExpected) { iPassed++; Console.WriteLine("PASS " + sWhat); }
        else { iFailed++; Console.WriteLine("FAIL " + sWhat + ": expected [" + show(sExpected) + "], got [" + show(sActual) + "]"); }
    }

    private static string show(string s)
    {
        return (s ?? "").Replace("\r", "\\r").Replace("\n", "\\n");
    }
}
