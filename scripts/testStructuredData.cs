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

        // ---- saved pages, when there are any: logged, not judged ----
        if (aArgs.Length > 0 && Directory.Exists(aArgs[0]))
        {
            foreach (string sFile in Directory.GetFiles(aArgs[0]))
            {
                string sExt = Path.GetExtension(sFile).ToLowerInvariant();
                if (sExt != ".htm" && sExt != ".html" && sExt != ".mht" && sExt != ".mhtml") continue;
                List<string> lsPageProblems = new List<string>();
                string sHtml = StructuredData.pageText(sFile);
                List<Dictionary<string, object>> lFound = StructuredData.ofType(sHtml, "JobPosting", lsPageProblems);
                Console.WriteLine("PAGE " + Path.GetFileName(sFile) + ": " + StructuredData.jsonLdBlocks(sHtml).Count + " JSON-LD blocks, " + lFound.Count + " JobPosting");
                foreach (string sProblem in lsPageProblems) Console.WriteLine("PROBLEM " + Path.GetFileName(sFile) + ": " + sProblem);
                for (int i = 0; i < lFound.Count; i++) logFields(Path.GetFileName(sFile) + (lFound.Count > 1 ? " #" + (i + 1) : ""), JobPostingReader.read(lFound[i]));
            }
        }

        Console.WriteLine("testStructuredData: " + iPassed + " passed, " + iFailed + " failed");
        return iFailed == 0 ? 0 : 1;
    }
}
