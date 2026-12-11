// testReportTemplate.cs -- proves exec\CSharp\ReportTemplate.cs (kit 1.450.0, 11 December 2026). Compiled and run by
// scripts\testReportTemplate.py; each check prints PASS or FAIL with what was expected and what came out.

using System;
using System.Collections.Generic;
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
