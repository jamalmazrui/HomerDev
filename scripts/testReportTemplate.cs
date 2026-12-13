// testReportTemplate.cs -- proves exec\CSharp\ReportTemplate.cs (kit 1.450.0, 11 December 2026), and since kit 1.452.0
// InixTable's inix tables in Markdown, whose outputs testReportTemplate.py compares with the Python twin's expected ones. Compiled and run by
// scripts\testReportTemplate.py; each check prints PASS or FAIL with what was expected and what came out.

using System;
using System.Collections.Generic;
using System.IO;
using Homer;

public static class TestReportTemplate
{
    private static int iPassed, iFailed;

    public static int Main()
    {
        List<Dictionary<string, object>> lRecords = new List<Dictionary<string, object>>();
        lRecords.Add(record("Alpha Radio", "Seattle", "120", "Sports"));
        lRecords.Add(record("Beta FM", "", "30", "Music"));
        lRecords.Add(record("Gamma AM", "Toronto", "", "Sports"));

        check("front matter", ReportTemplate.parse("---\r\ntable: stations\r\n# a comment\r\nfilter: status = 'favorite'\r\n---\r\n# Title\r\n").setting("filter"), "status = 'favorite'");
        check("body after front matter", ReportTemplate.parse("---\ntable: stations\n---\n\n# Title\n").sBody, "# Title\n");
        check("name from file", ReportTemplate.nameFromFile(@"C:\x\Report-Favorite-Stations.md"), "Favorite Stations");
        check("file from name", ReportTemplate.fileFromName("practice list"), "Report-practice-list.md");
        check("report file test", ReportTemplate.isReportFile("Report-Most-Played.md") && !ReportTemplate.isReportFile("Notes.md") ? "yes" : "no", "yes");

        check("list, standalone tags, plural",
            render("# Stations\n\n{{#each records}}\n- {{name}}\n{{/each}}\n\n{{count}} {{plural count \"station\"}} in all.\n", lRecords, null),
            "# Stations\r\n\r\n- Alpha Radio\r\n- Beta FM\r\n- Gamma AM\r\n\r\n3 stations in all.\r\n");
        check("plural of one, irregular plural",
            render("{{plural 1 \"entry\" \"entries\"}} {{plural 2 \"entry\" \"entries\"}}\n", lRecords, null), "entry entries\r\n");
        check("an empty field leaves no line",
            render("{{#each records}}\n## {{name}}\n{{#if city}}\n- City: {{city}}\n{{/if}}\n{{/each}}\n", lRecords, null),
            "## Alpha Radio\r\n- City: Seattle\r\n## Beta FM\r\n## Gamma AM\r\n- City: Toronto\r\n");
        check("a dollar sign and indentation are kept",
            render("Price: $5\n- Top\n  - Nested {{count}}\n", lRecords, null), "Price: $5\r\n- Top\r\n  - Nested 3\r\n");
        List<Dictionary<string, object>> lOdd = new List<Dictionary<string, object>>();
        lOdd.Add(record("R&B <Hits>", "", "", ""));
        check("Markdown is not HTML-escaped", render("{{#each records}}{{name}}{{/each}}\n", lOdd, null), "R&B <Hits>\r\n");
        check("totals", render("{{sum records \"votes\"}} {{avg records \"votes\"}} {{min records \"votes\"}} {{max records \"votes\"}}\n", lRecords, null),
            "150 75 30 120\r\n");
        check("groups by a field",
            render("---\ngroup: genre\n---\n{{#each groups}}\n## {{key}}\n{{#each records}}\n- {{name}}\n{{/each}}\n{{count}} {{plural count \"station\"}}, first {{name}}.\n{{/each}}\n", lRecords, null),
            "## Sports\r\n- Alpha Radio\r\n- Gamma AM\r\n2 stations, first Alpha Radio.\r\n## Music\r\n- Beta FM\r\n1 station, first Beta FM.\r\n");
        Func<string, IDictionary<string, object>, string> fnScript = delegate(string sExpr, IDictionary<string, object> dHere)
        {
            object oName;
            return "[" + sExpr + " for " + (dHere.TryGetValue("name", out oName) ? oName : "nothing") + "]";
        };
        check("a script expression sees its record",
            render("{{#each records}}\n{{js \"upper\"}}\n{{/each}}\n", lRecords, fnScript),
            "[upper for Alpha Radio]\r\n[upper for Beta FM]\r\n[upper for Gamma AM]\r\n");
        check("today", render("{{today}}\n", lRecords, null), DateTime.Now.ToString("yyyy-MM-dd") + "\r\n");
        check("comments leave nothing", render("{{!-- a note for the author --}}\nText\n", lRecords, null), "Text\r\n");

        // 1.467.0: an appendix in another order, and the id a heading carries.
        List<Dictionary<string, object>> lBooks = new List<Dictionary<string, object>>();
        Dictionary<string, object> dOne = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase); dOne["title"] = "The Wager"; dOne["author"] = "David Grann"; lBooks.Add(dOne);
        Dictionary<string, object> dTwo = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase); dTwo["title"] = "A Tender Age"; dTwo["author"] = "Chang-rae Lee"; lBooks.Add(dTwo);
        Dictionary<string, object> dThree = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase); dThree["title"] = "1873"; dThree["author"] = "Liaquat Ahamed and Sam Jones Jr."; lBooks.Add(dThree);
        check("eachSorted by title, a leading article set aside",
            render("{{#eachSorted records \"title\"}}\n- {{title}}\n{{/eachSorted}}\n", lBooks, null), "- 1873\r\n- A Tender Age\r\n- The Wager\r\n");
        check("eachSorted by surname",
            render("{{#eachSorted records \"author\" \"surname\"}}\n- {{author}}\n{{/eachSorted}}\n", lBooks, null),
            "- Liaquat Ahamed and Sam Jones Jr.\r\n- David Grann\r\n- Chang-rae Lee\r\n");
        check("headingId", render("## Fiction {{headingId \"genre\" \"Science Fiction, Fantasy and Horror\"}}\n", lBooks, null), "## Fiction {#genre-science-fiction-fantasy-and-horror}\r\n");
        check("anchor", render("{{#each records}}\n{{anchor \"book\" title}}\n{{/each}}\n", lBooks, null), "book-the-wager\r\nbook-a-tender-age\r\nbook-1873\r\n");

        // 1.452.0: hard line breaks and fenced code survive the tidying; a failing script is counted, not silent.
        check("a hard line break is kept", render("Line one  \nLine two\n", lRecords, null), "Line one  \r\nLine two\r\n");
        check("trailing spaces before a blank line go", render("End  \n\nNext\n", lRecords, null), "End\r\n\r\nNext\r\n");
        check("a fenced code block is kept as written", render("```\ncode  \n\n\n  x\n```\n", lRecords, null), "```\r\ncode  \r\n\r\n\r\n  x\r\n```\r\n");
        Func<string, IDictionary<string, object>, string> fnFailing = delegate(string sExpr, IDictionary<string, object> dHere)
        {
            if (sExpr == "bad") throw new InvalidOperationException("syntax error");
            return "ok";
        };
        ReportTemplate oFailing = ReportTemplate.parse("{{js \"good\"}} {{js \"bad\"}}\n");
        string sFailing;
        try { sFailing = oFailing.render(lRecords, fnFailing); } catch (Exception oError) { sFailing = "ERROR " + oError.Message; }
        check("a failing script writes nothing", sFailing, "ok\r\n");
        check("a failing script is counted", oFailing.lsProblems.Count == 1 && oFailing.lsProblems[0].IndexOf("syntax error") >= 0 ? "counted" : "not counted: " + string.Join("; ", oFailing.lsProblems.ToArray()), "counted");
        ReportTemplate oNoRunner = ReportTemplate.parse("{{js \"1 + 1\"}}\n");
        try { oNoRunner.render(lRecords, null); } catch (Exception) { }
        check("a script with no runner is counted", oNoRunner.lsProblems.Count == 1 ? "counted" : "not counted", "counted");
        // Informs only: Handlebars.js prints \{{name}} literally; whether Handlebars.Net does decides what Developer.md promises.
        string sLiteral = render("\\{{name}}\n", lRecords, null);
        Console.WriteLine("INFO literal braces: \\{{name}} gives " + show(sLiteral) + (sLiteral == "{{name}}\r\n" ? ", literal, as Handlebars.js documents" : ", not a literal {{name}}"));

        // 1.452.0: the C# twin of inix tables in Markdown, on the cases testReportTemplate.py wrote beside this program.
        string[] aCases = Directory.GetFiles(Environment.CurrentDirectory, "inixcase-*.md");
        Array.Sort(aCases, StringComparer.OrdinalIgnoreCase);
        foreach (string sCase in aCases)
        {
            string sText = File.ReadAllText(sCase);
            int iBreak = sText.IndexOf('\n');
            string sName = sText.Substring(0, iBreak), sInput = sText.Substring(iBreak + 1);
            string sOutput = InixTable.expandMarkdownText(sInput);
            if (sName == "never closed" && InixTable.lsExpandProblems.Count == 0) sOutput += " (and no problem was reported)";
            Console.WriteLine("INIXCASE " + sName + "=" + sOutput.Replace("\r", "\\r").Replace("\n", "\\n"));
        }

        Console.WriteLine("testReportTemplate: " + iPassed + " passed, " + iFailed + " failed");
        return iFailed == 0 ? 0 : 1;
    }

    private static Dictionary<string, object> record(string sName, string sCity, string sVotes, string sGenre)
    {
        Dictionary<string, object> dRecord = new Dictionary<string, object>(StringComparer.OrdinalIgnoreCase);
        dRecord["name"] = sName;
        dRecord["city"] = sCity;
        dRecord["votes"] = sVotes;
        dRecord["genre"] = sGenre;
        return dRecord;
    }

    private static string render(string sText, List<Dictionary<string, object>> lRecords, Func<string, IDictionary<string, object>, string> fnScript)
    {
        try { return ReportTemplate.parse(sText).render(lRecords, fnScript); }
        catch (Exception oError) { return "ERROR " + oError.GetType().Name + ": " + oError.Message; }
    }

    private static void check(string sWhat, string sActual, string sExpected)
    {
        if (sActual == sExpected) { iPassed++; Console.WriteLine("PASS " + sWhat); return; }
        iFailed++;
        Console.WriteLine("FAIL " + sWhat + ": expected " + show(sExpected) + ", got " + show(sActual));
    }

    private static string show(string s)
    {
        return "\"" + (s ?? "(null)").Replace("\r", "\\r").Replace("\n", "\\n") + "\"";
    }
}
