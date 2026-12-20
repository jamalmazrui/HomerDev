// testStructuredData.cs: proves exec\CSharp\StructuredData.cs (kit 1.345.0, extended in 1.346.0), cycle 1 of JobTrail's posting reader:
// the JSON-LD a job page carries, read into plain fields, before any app relies on it. scripts\testStructuredData.py
// compiles it with the .NET Framework's own C# 5 compiler beside StructuredData.cs, runs it, and keeps every line it
// prints in logs\HomerDev-testStructuredData-<time>.log. Each check prints PASS or FAIL with what was expected and
// what happened, and each sample page's fields are printed in full, so the log shows what a page gives.
//
// THE SAMPLES are written here in the shapes job sites use, after the examples in Google's documentation for
// JobPosting structured data: one posting with a yearly range and an address; an @graph holding an organization and a
// remote posting paid by the hour; a block that is an array, with @type given as an array and a full schema.org
// address; a page with a broken block before a good one; a page with none; and JSON with a raw line break and an
// escaped accent. A saved page put in the kit's notes\pages (any .htm or .html), which is never pushed, is read too, and
// its fields logged, so a real LinkedIn, Indeed or employer page can be tried without changing this test or publishing it.
// A saved job email there (.htm with no JobPosting, .txt or .eml) is read by fromEmail and logged the same way (1.469.50).
using Homer;
using System;
using System.Collections.Generic;
using System.IO;

internal static class TestStructuredData
{
    static int iPassed = 0, iFailed = 0;

    static bool check(string sName, bool bOk, string sExpected, string sActual)
    {
        if (bOk) { iPassed++; Console.WriteLine("PASS " + sName); }
        else { iFailed++; Console.WriteLine("FAIL " + sName + " -- expected " + sExpected + "; got " + sActual); }
        return bOk;
    }

    static bool same(string sName, string sExpected, string sActual) { return check(sName, sExpected == sActual, sExpected, sActual); }

    static string page(string sJson) { return "<html><head><title>A job</title><script type=\"application/ld+json\">" + sJson + "</script></head><body><p>Text</p></body></html>"; }

    static void logFields(string sLabel, Dictionary<string, string> dFields)
    {
        foreach (string sField in JobPostingReader.asFields)
        {
            string sValue;
            dFields.TryGetValue(sField, out sValue);
            sValue = (sValue ?? "").Replace("\r", " ").Replace("\n", " ");
            if (sValue.Length > 120) sValue = sValue.Substring(0, 120) + "...";
            Console.WriteLine("FIELD " + sLabel + ": " + sField + " = " + (sValue.Length > 0 ? sValue : "(none)"));
        }
    }

    static int Main(string[] aArgs)
    {
        List<string> lsProblems = new List<string>();

        // ---- one posting, a yearly range, an address ----
        string sOne = page("{\"@context\": \"https://schema.org/\", \"@type\": \"JobPosting\", \"title\": \"Accessibility Analyst\","
            + " \"description\": \"<p>Review web content against <b>WCAG 2.2</b>.</p>\", \"identifier\": {\"@type\": \"PropertyValue\", \"name\": \"Contoso\", \"value\": \"A-1234\"},"
            + " \"datePosted\": \"2026-11-20\", \"validThrough\": \"2026-12-31T00:00\", \"employmentType\": \"FULL_TIME\","
            + " \"hiringOrganization\": {\"@type\": \"Organization\", \"name\": \"Contoso Health\", \"sameAs\": \"https://example.org\"},"
            + " \"jobLocation\": {\"@type\": \"Place\", \"address\": {\"@type\": \"PostalAddress\", \"streetAddress\": \"1 Main St\", \"addressLocality\": \"Seattle\", \"addressRegion\": \"WA\", \"postalCode\": \"98101\", \"addressCountry\": \"US\"}},"
            + " \"baseSalary\": {\"@type\": \"MonetaryAmount\", \"currency\": \"USD\", \"value\": {\"@type\": \"QuantitativeValue\", \"minValue\": 70000, \"maxValue\": 85000, \"unitText\": \"YEAR\"}}}");
        List<Dictionary<string, object>> lPostings = StructuredData.ofType(sOne, "JobPosting", lsProblems);
        same("one posting is found", "1", lPostings.Count.ToString());
        Dictionary<string, string> dFields = JobPostingReader.read(lPostings.Count > 0 ? lPostings[0] : new Dictionary<string, object>());
        logFields("one", dFields);
        same("the employer is the organization's name", "Contoso Health", dFields["employer"]);
        same("the title", "Accessibility Analyst", dFields["title"]);
        same("the location is city, region, country", "Seattle, WA, US", dFields["location"]);
        same("a yearly range is said in words", "$70,000 to $85,000 a year", dFields["pay"]);
        same("validThrough keeps its date only", "2026-12-31", dFields["validThrough"]);
        same("employmentType reads as words", "full time", dFields["employmentType"]);
        same("the reference is the identifier's value, not its name", "A-1234", dFields["reference"]);
        check("the description keeps its HTML for the app to convert", dFields["description"].Contains("<b>WCAG 2.2</b>"), "HTML kept", dFields["description"]);

        // ---- an @graph, a remote posting, an hourly rate ----
        string sGraph = page("{\"@context\": \"https://schema.org\", \"@graph\": [{\"@type\": \"Organization\", \"name\": \"Fabrikam\"},"
            + " {\"@type\": \"JobPosting\", \"title\": \"Support Specialist\", \"hiringOrganization\": {\"name\": \"Fabrikam\"}, \"jobLocationType\": \"TELECOMMUTE\","
            + " \"applicantLocationRequirements\": {\"@type\": \"Country\", \"name\": \"USA\"}, \"employmentType\": [\"PART_TIME\", \"CONTRACTOR\"],"
            + " \"baseSalary\": {\"@type\": \"MonetaryAmount\", \"currency\": \"USD\", \"value\": {\"@type\": \"QuantitativeValue\", \"value\": 40, \"unitText\": \"HOUR\"}}}]}");
        lPostings = StructuredData.ofType(sGraph, "JobPosting", lsProblems);
        same("a posting inside @graph is found, the organization beside it is not", "1", lPostings.Count.ToString());
        same("the graph holds two items in all", "2", StructuredData.items(sGraph, lsProblems).Count.ToString());
        dFields = JobPostingReader.read(lPostings.Count > 0 ? lPostings[0] : new Dictionary<string, object>());
        logFields("graph", dFields);
        same("a telecommuting job with no place is Remote", "Remote", dFields["location"]);
        same("an hourly rate is said in words", "$40 an hour", dFields["pay"]);
        same("an array of employment types is joined", "part time, contractor", dFields["employmentType"]);

        // ---- a block that is an array, @type as an array, a remote job with a place, a currency other than dollars ----
        string sArray = page("[{\"@type\": \"WebSite\", \"name\": \"Jobs board\"}, {\"@type\": [\"JobPosting\"], \"title\": \"Data Steward\","
            + " \"hiringOrganization\": \"Northwind\", \"jobLocationType\": \"TELECOMMUTE\","
            + " \"jobLocation\": [{\"@type\": \"Place\", \"address\": {\"addressLocality\": \"Berlin\", \"addressCountry\": {\"@type\": \"Country\", \"name\": \"DE\"}}},"
            + " {\"@type\": \"Place\", \"address\": {\"addressLocality\": \"Munich\", \"addressCountry\": \"DE\"}}],"
            + " \"baseSalary\": {\"currency\": \"EUR\", \"value\": {\"value\": 3000, \"unitText\": \"MONTH\"}}}]");
        lPostings = StructuredData.ofType(sArray, "JobPosting", lsProblems);
        same("a posting in an array block, typed by an array, is found", "1", lPostings.Count.ToString());
        dFields = JobPostingReader.read(lPostings.Count > 0 ? lPostings[0] : new Dictionary<string, object>());
        logFields("array", dFields);
        same("an employer given as plain text is kept", "Northwind", dFields["employer"]);
        same("a remote job with places names both", "Remote, or Berlin, DE; Munich, DE", dFields["location"]);
        same("another currency is named before the amount", "EUR 3,000 a month", dFields["pay"]);
        check("a full schema.org address type matches", StructuredData.isType(new Dictionary<string, object> { { "@type", "https://schema.org/JobPosting" } }, "JobPosting"), "true", "false");
        check("schema: prefix matches", StructuredData.isType(new Dictionary<string, object> { { "@type", "schema:JobPosting" } }, "JobPosting"), "true", "false");

        // ---- a broken block before a good one ----
        lsProblems.Clear();
        string sBroken = "<script type='application/ld+json'>{\"@type\": \"JobPosting\", \"title\": }</script>" + page("{\"@type\": \"JobPosting\", \"title\": \"Archivist\"}");
        lPostings = StructuredData.ofType(sBroken, "JobPosting", lsProblems);
        same("a broken block is skipped and the good one read", "Archivist", lPostings.Count == 1 ? StructuredData.text(lPostings[0], "title") : lPostings.Count + " postings");
        same("the broken block is named as a problem", "1", lsProblems.Count.ToString());
        if (lsProblems.Count > 0) Console.WriteLine("PROBLEM " + lsProblems[0]);

        // ---- a page with none ----
        same("a page with no JSON-LD has no postings", "0", StructuredData.ofType("<html><body>No data</body></html>", "JobPosting", null).Count.ToString());

        // ---- JSON as careless pages write it: a raw line break, an escaped accent, a comment wrapper, a trailing comma ----
        string sCareless = "<script type=\"application/ld+json\"><!-- {\"@type\": \"JobPosting\", \"title\": \"Caf\\u00e9 Manager\", \"description\": \"Line one\nLine two\", } --></script>";
        lPostings = StructuredData.ofType(sCareless, "JobPosting", lsProblems);
        same("an escaped accent is decoded", "Café Manager", lPostings.Count == 1 ? StructuredData.text(lPostings[0], "title") : "no posting");
        check("a raw line break inside a string is kept", lPostings.Count == 1 && StructuredData.text(lPostings[0], "description").Contains("\n"), "kept", "lost");

        // ---- fromHtml, the pairs a script reads (kit 1.346.0) ----
        string[] asPairs = JobPostingReader.fromHtml(sOne);
        same("fromHtml gives a name and a value for each field", (JobPostingReader.asFields.Length * 2).ToString(), asPairs.Length.ToString());
        same("fromHtml's first pair is the employer", "employer=Contoso Health", asPairs.Length > 1 ? asPairs[0] + "=" + asPairs[1] : "none");
        same("fromHtml gives nothing for a page with no posting", "0", JobPostingReader.fromHtml("<html><body>No data</body></html>").Length.ToString());
        string[] asEscaped = JobPostingReader.fromHtml(page("{\"@type\": \"JobPosting\", \"title\": \"Clerk\", \"description\": \"&lt;p&gt;File &amp;amp; sort&lt;/p&gt;\"}"));
        string sEscaped = asEscaped.Length > 0 ? asEscaped[Array.IndexOf(asEscaped, "description") + 1] : "none";
        check("an escaped HTML description is unescaped", sEscaped.StartsWith("<p>"), "<p>File &amp; sort</p>", sEscaped);

        // ---- pageText: a page saved as one MHTML file, quoted-printable (kit 1.346.0) ----
        string sMht = "MIME-Version: 1.0\r\nContent-Type: multipart/related; boundary=\"b\"\r\n\r\n--b\r\nContent-Type: text/html\r\nContent-Transfer-Encoding: quoted-printable\r\n\r\n"
            + "<script type=3D\"application/ld+json\">{\"@type\": \"JobPosting\", \"title\": \"Caf=C3=A9 Ma=\r\nnager\"}</script>\r\n--b--\r\n";
        string sMhtFile = Path.Combine(Path.GetTempPath(), "testStructuredData-" + System.Diagnostics.Process.GetCurrentProcess().Id + ".mhtml");
        File.WriteAllText(sMhtFile, sMht);
        string sMhtText = StructuredData.pageText(sMhtFile);
        try { File.Delete(sMhtFile); } catch { }
        lPostings = StructuredData.ofType(sMhtText, "JobPosting", null);
        same("an MHTML page's posting is read after decoding", "Café Manager", lPostings.Count == 1 ? StructuredData.text(lPostings[0], "title") : lPostings.Count + " postings");

        // ---- fromEmail: a job from an email about it (kit 1.469.50) ----
        // An Indeed match, saved from Outlook as a web page, which Outlook writes in UTF-16.
        string sIndeed = "<html><body><p>From: Indeed &lt;donotreply@match.indeed.com&gt;</p><p>Subject: Accessibility\r\nTester @ Contoso Health</p>"
            + "<p>Accessibility Tester</p><p>Contoso Health \u00b7 Remote</p><p>$70,000 - $85,000 a year</p>"
            + "<p><a href=\"https://na01.safelinks.protection.outlook.com/?url=https%3A%2F%2Fcts.indeed.com%2Fv3%2Fabc&amp;data=1\">View job</a></p>"
            + "<p>Job description preview</p><p>Test web pages with JAWS and NVDA. REQ#: RQ1234</p><p>Learn more</p></body></html>";
        string sIndeedFile = Path.Combine(Path.GetTempPath(), "testStructuredData-" + System.Diagnostics.Process.GetCurrentProcess().Id + "-indeed.htm");
        File.WriteAllText(sIndeedFile, sIndeed, System.Text.Encoding.Unicode);
        string[] asEmail = JobPostingReader.fromEmail(StructuredData.pageText(sIndeedFile));
        try { File.Delete(sIndeedFile); } catch { }
        Dictionary<string, string> dEmail = new Dictionary<string, string>();
        for (int iPair = 0; iPair + 1 < asEmail.Length; iPair += 2) dEmail[asEmail[iPair]] = asEmail[iPair + 1];
        logFields("indeed email", dEmail);
        same("an Indeed email's title comes from its subject", "Accessibility Tester", dEmail.ContainsKey("title") ? dEmail["title"] : "(none)");
        same("an Indeed email's employer comes from its subject", "Contoso Health", dEmail.ContainsKey("employer") ? dEmail["employer"] : "(none)");
        same("an Indeed email's place follows the employer's name", "Remote", dEmail.ContainsKey("location") ? dEmail["location"] : "(none)");
        same("an email's pay is worded as a page's is", "$70,000 to $85,000 a year", dEmail.ContainsKey("pay") ? dEmail["pay"] : "(none)");
        same("an Indeed email's REQ# is its reference", "RQ1234", dEmail.ContainsKey("reference") ? dEmail["reference"] : "(none)");
        same("a mail tracker's address is not kept", "", dEmail.ContainsKey("url") ? dEmail["url"] : "(none)");

        // A listing forwarded from a mailing list, saved as text, which Outlook writes in Windows-1252.
        string sForward = "From: A Friend\r\nSubject: FW: Employment Opportunity: Program Manager; Fabrikam; Full Time; Redmond,\r\nWashington\r\n\r\n"
            + "-----Original Message-----\r\nSubject: [Jobs-List] Employment Opportunity: Program Manager; Fabrikam; Full Time; Redmond,\r\nWashington\r\n\r\n"
            + "Original \r\nSource<https://na01.safelinks.protection.outlook.com/?url=https%3A%2F%2Fcareers.fabrikam.com%2Fjob%2F42&data=05%7C02\r\n%7C&reserved=0>\r\n"
            + "Job number\r\n200042\r\nDate posted\r\nDec 18, 2026\r\nOverview\r\nThe Program Manager leads the team\u2019s accessibility programs across the products\r\nthat the company builds.\r\n"
            + "Responsibilities\r\n * Lead programs from problem definition through implementation, measurement and\r\ncontinuous improvement.\r\n * Coordinate dependencies.\r\n"
            + "The typical base pay range for this role is USD $119,800 - $234,700 per year.\r\nFabrikam is an equal opportunity employer.\r\n";
        string sForwardFile = Path.Combine(Path.GetTempPath(), "testStructuredData-" + System.Diagnostics.Process.GetCurrentProcess().Id + "-forward.txt");
        File.WriteAllBytes(sForwardFile, System.Text.Encoding.GetEncoding(1252).GetBytes(sForward));
        asEmail = JobPostingReader.fromEmail(StructuredData.pageText(sForwardFile));
        try { File.Delete(sForwardFile); } catch { }
        dEmail = new Dictionary<string, string>();
        for (int iPair = 0; iPair + 1 < asEmail.Length; iPair += 2) dEmail[asEmail[iPair]] = asEmail[iPair + 1];
        logFields("forwarded email", dEmail);
        same("a forwarded listing's title is the innermost subject's", "Program Manager", dEmail.ContainsKey("title") ? dEmail["title"] : "(none)");
        same("a forwarded listing's employer", "Fabrikam", dEmail.ContainsKey("employer") ? dEmail["employer"] : "(none)");
        same("a forwarded listing's place, its wrapped subject joined", "Redmond, Washington", dEmail.ContainsKey("location") ? dEmail["location"] : "(none)");
        same("a forwarded listing's kind of employment", "full time", dEmail.ContainsKey("employmentType") ? dEmail["employmentType"] : "(none)");
        same("a labeled job number on the next line", "200042", dEmail.ContainsKey("reference") ? dEmail["reference"] : "(none)");
        same("a labeled date posted", "Dec 18, 2026", dEmail.ContainsKey("datePosted") ? dEmail["datePosted"] : "(none)");
        same("a Safe Links address is opened", "https://careers.fabrikam.com/job/42", dEmail.ContainsKey("url") ? dEmail["url"] : "(none)");
        same("Windows-1252 text reads right, and wrapped lines join", "The Program Manager leads the team\u2019s accessibility programs across the products that the company builds.",
            dEmail.ContainsKey("description") ? dEmail["description"].Split('\n')[0] : "(none)");
        check("the description's list items stay items", dEmail.ContainsKey("description") && dEmail["description"].Contains("- Lead programs from problem definition through implementation, measurement and continuous improvement.\n- Coordinate dependencies."),
            "two joined list items", dEmail.ContainsKey("description") ? dEmail["description"].Replace("\n", " / ") : "(none)");

        // The same kind of listing saved from Outlook as a web page, as Jamal saves his email (.htm, UTF-16): each header
        // is one paragraph, the link's text wraps in the source, and Word writes a list item as a bullet character.
        string sWordHtml = "<html><head><style>p.MsoNormal {margin:0}</style></head><body lang=EN-US><div class=WordSection1>"
            + "<p class=MsoNormal><b>From:</b> A Friend<br><b>Subject:</b> FW: Employment\r\nOpportunity: Program Manager; Fabrikam; Full Time; Redmond, Washington</p>"
            + "<p class=MsoNormal>Did you see this?</p><p class=MsoNormal><b>Subject:</b> [Jobs-List] Employment Opportunity: Program Manager; Fabrikam; Full\r\nTime; Redmond, Washington</p>"
            + "<p class=MsoNormal><a href=\"https://na01.safelinks.protection.outlook.com/?url=https%3A%2F%2Fcareers.fabrikam.com%2Fjob%2F42&amp;data=05%7C02\">Original\r\nSource</a></p>"
            + "<p class=MsoNormal>Job number</p><p class=MsoNormal>200042</p><p class=MsoNormal>Overview</p>"
            + "<p class=MsoNormal>The Program Manager leads the team&#8217;s accessibility programs.</p><p class=MsoNormal>Responsibilities</p>"
            + "<ul><li class=MsoListParagraph>Lead programs from start to finish.</li><li class=MsoListParagraph>Coordinate dependencies.</li></ul>"
            + "<p class=MsoListParagraph><span style='font-family:Symbol'>\u00b7</span><span>&nbsp;&nbsp;&nbsp; </span>Report progress.</p>"
            + "<p class=MsoNormal>Fabrikam is an equal opportunity employer.</p></div></body></html>";
        string sWordFile = Path.Combine(Path.GetTempPath(), "testStructuredData-" + System.Diagnostics.Process.GetCurrentProcess().Id + "-forward.htm");
        File.WriteAllText(sWordFile, sWordHtml, System.Text.Encoding.Unicode);
        asEmail = JobPostingReader.fromEmail(StructuredData.pageText(sWordFile));
        try { File.Delete(sWordFile); } catch { }
        dEmail = new Dictionary<string, string>();
        for (int iPair = 0; iPair + 1 < asEmail.Length; iPair += 2) dEmail[asEmail[iPair]] = asEmail[iPair + 1];
        logFields("forwarded email as a web page", dEmail);
        same("a web page email's place stops at its own paragraph", "Redmond, Washington", dEmail.ContainsKey("location") ? dEmail["location"] : "(none)");
        same("a web page email's link text may wrap", "https://careers.fabrikam.com/job/42", dEmail.ContainsKey("url") ? dEmail["url"] : "(none)");
        same("a web page email's job number", "200042", dEmail.ContainsKey("reference") ? dEmail["reference"] : "(none)");
        check("a web page email's list items, Word's bullet among them", dEmail.ContainsKey("description") && dEmail["description"].EndsWith("- Lead programs from start to finish.\n- Coordinate dependencies.\n- Report progress."),
            "three list items", dEmail.ContainsKey("description") ? dEmail["description"].Replace("\n", " / ") : "(none)");

        // A notice that is not about one job gives nothing.
        asEmail = JobPostingReader.fromEmail("From: LinkedIn\nSubject: Chief Accessibility Officer: Contoso hired near you\n\nCompanies hiring for your role\n");
        same("a 'hired near you' notice is not a job", "0", asEmail.Length.ToString());

        // ---- saved pages, when there are any: logged, not judged ----
        if (aArgs.Length > 0 && Directory.Exists(aArgs[0]))
        {
            foreach (string sFile in Directory.GetFiles(aArgs[0]))
            {
                string sExt = Path.GetExtension(sFile).ToLowerInvariant();
                if (sExt == ".txt" || sExt == ".eml") {
                    string[] asSaved = JobPostingReader.fromEmail(StructuredData.pageText(sFile));
                    Dictionary<string, string> dSaved = new Dictionary<string, string>();
                    for (int iPair = 0; iPair + 1 < asSaved.Length; iPair += 2) dSaved[asSaved[iPair]] = asSaved[iPair + 1];
                    Console.WriteLine("EMAIL " + Path.GetFileName(sFile) + ": " + (asSaved.Length == 0 ? "no job" : "a job"));
                    if (asSaved.Length > 0) logFields(Path.GetFileName(sFile), dSaved);
                    continue;
                }
                if (sExt != ".htm" && sExt != ".html" && sExt != ".mht" && sExt != ".mhtml") continue;
                List<string> lsPageProblems = new List<string>();
                string sHtml = StructuredData.pageText(sFile);
                List<Dictionary<string, object>> lFound = StructuredData.ofType(sHtml, "JobPosting", lsPageProblems);
                Console.WriteLine("PAGE " + Path.GetFileName(sFile) + ": " + StructuredData.jsonLdBlocks(sHtml).Count + " JSON-LD blocks, " + lFound.Count + " JobPosting");
                if (lFound.Count == 0) {
                    string[] asPageEmail = JobPostingReader.fromEmail(sHtml);
                    Dictionary<string, string> dPageEmail = new Dictionary<string, string>();
                    for (int iPair = 0; iPair + 1 < asPageEmail.Length; iPair += 2) dPageEmail[asPageEmail[iPair]] = asPageEmail[iPair + 1];
                    Console.WriteLine("EMAIL " + Path.GetFileName(sFile) + ": " + (asPageEmail.Length == 0 ? "no job" : "a job"));
                    if (asPageEmail.Length > 0) logFields(Path.GetFileName(sFile), dPageEmail);
                }
                foreach (string sProblem in lsPageProblems) Console.WriteLine("PROBLEM " + Path.GetFileName(sFile) + ": " + sProblem);
                for (int i = 0; i < lFound.Count; i++) logFields(Path.GetFileName(sFile) + (lFound.Count > 1 ? " #" + (i + 1) : ""), JobPostingReader.read(lFound[i]));
            }
        }

        Console.WriteLine("testStructuredData: " + iPassed + " passed, " + iFailed + " failed");
        return iFailed == 0 ? 0 : 1;
    }
}
