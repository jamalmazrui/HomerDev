// StructuredData.cs -- the schema.org data a web page carries for machines, read for Homer apps (kit 1.346.0).
//
// WHY (30 November 2026, Jamal: "Is there a schema or de facto file format for a job vacancy listing?"). The de facto
// standard is schema.org's JobPosting, written as JSON-LD in a <script type="application/ld+json"> block, because
// Google's job search reads it; LinkedIn's public job pages and Indeed's carry one. JobTrail is to fill a job record
// from a page the person saved or copied, and the same reading will serve BookTrail (Book), RecipeTrail (Recipe) and
// MusicTrail (MusicAlbum), so it is the kit's, not one app's.
//
// WHAT IS HERE:
//   Json              a small, forgiving JSON reader, so the kit needs no reference beyond the framework itself.
//   StructuredData    every JSON-LD block in a page, every object in them, the objects of one schema.org type, and
//                     text at a dotted path such as "hiringOrganization.name".
//   JobPostingReader  a JobPosting's properties as plain text: the employer, the title, the location, the pay in
//                     words, the dates, the kind of employment, the reference, the address and the description.
//                     fromHtml gives the first posting in a page as name and value pairs, for a script;
//                     fromEmail gives a job from an email about it, saved as a web page or as text.
//   StructuredData.pageText   a saved page's text, whether saved as HTML or as a single-file MHTML archive, in
//                     UTF-8, UTF-16 or Windows-1252.
//
// Written at C# 5, in Camel Type, compiled by every Homer app's build as it is; scripts\testStructuredData proves it.

using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using System.Text.RegularExpressions;

namespace Homer {

// Json: reads JSON text into Dictionary<string, object> for an object, List<object> for an array, string, double,
// bool, or null. Forgiving where pages are careless: a raw line break or tab inside a string is kept, a trailing
// comma is passed over, and a comment block around the data is the caller's to strip. Anything else malformed throws
// FormatException with the position, so a caller can skip that block and keep the rest.
public static class Json {

    public static object parse(string sText) {
        int iAt = 0;
        string s = sText ?? "";
        skipSpace(s, ref iAt);
        object oValue = readValue(s, ref iAt);
        skipSpace(s, ref iAt);
        if (iAt < s.Length) throw new FormatException("unexpected text after the JSON value at position " + iAt);
        return oValue;
    } // parse method

    private static void skipSpace(string s, ref int iAt) {
        while (iAt < s.Length && char.IsWhiteSpace(s[iAt])) iAt++;
    } // skipSpace method

    private static object readValue(string s, ref int iAt) {
        if (iAt >= s.Length) throw new FormatException("the JSON text ended early");
        char ch = s[iAt];
        if (ch == '{') return readObject(s, ref iAt);
        if (ch == '[') return readArray(s, ref iAt);
        if (ch == '"') return readString(s, ref iAt);
        if (ch == '-' || char.IsDigit(ch)) return readNumber(s, ref iAt);
        if (string.CompareOrdinal(s, iAt, "true", 0, 4) == 0) { iAt += 4; return true; }
        if (string.CompareOrdinal(s, iAt, "false", 0, 5) == 0) { iAt += 5; return false; }
        if (string.CompareOrdinal(s, iAt, "null", 0, 4) == 0) { iAt += 4; return null; }
        throw new FormatException("unexpected character '" + ch + "' at position " + iAt);
    } // readValue method

    private static Dictionary<string, object> readObject(string s, ref int iAt) {
        Dictionary<string, object> dObject = new Dictionary<string, object>(StringComparer.Ordinal);
        iAt++;
        skipSpace(s, ref iAt);
        while (iAt < s.Length && s[iAt] != '}') {
            if (s[iAt] != '"') throw new FormatException("a name was expected at position " + iAt);
            string sName = readString(s, ref iAt);
            skipSpace(s, ref iAt);
            if (iAt >= s.Length || s[iAt] != ':') throw new FormatException("a colon was expected at position " + iAt);
            iAt++;
            skipSpace(s, ref iAt);
            dObject[sName] = readValue(s, ref iAt);
            skipSpace(s, ref iAt);
            if (iAt < s.Length && s[iAt] == ',') { iAt++; skipSpace(s, ref iAt); }
            else if (iAt < s.Length && s[iAt] != '}') throw new FormatException("a comma or } was expected at position " + iAt);
        }
        if (iAt >= s.Length) throw new FormatException("an object was not closed");
        iAt++;
        return dObject;
    } // readObject method

    private static List<object> readArray(string s, ref int iAt) {
        List<object> lItems = new List<object>();
        iAt++;
        skipSpace(s, ref iAt);
        while (iAt < s.Length && s[iAt] != ']') {
            lItems.Add(readValue(s, ref iAt));
            skipSpace(s, ref iAt);
            if (iAt < s.Length && s[iAt] == ',') { iAt++; skipSpace(s, ref iAt); }
            else if (iAt < s.Length && s[iAt] != ']') throw new FormatException("a comma or ] was expected at position " + iAt);
        }
        if (iAt >= s.Length) throw new FormatException("an array was not closed");
        iAt++;
        return lItems;
    } // readArray method

    private static string readString(string s, ref int iAt) {
        StringBuilder sb = new StringBuilder();
        iAt++;
        while (iAt < s.Length) {
            char ch = s[iAt++];
            if (ch == '"') return sb.ToString();
            if (ch != '\\') { sb.Append(ch); continue; }
            if (iAt >= s.Length) break;
            char chEscape = s[iAt++];
            if (chEscape == 'n') sb.Append('\n');
            else if (chEscape == 't') sb.Append('\t');
            else if (chEscape == 'r') sb.Append('\r');
            else if (chEscape == 'b') sb.Append('\b');
            else if (chEscape == 'f') sb.Append('\f');
            else if (chEscape == 'u' && iAt + 4 <= s.Length) {
                sb.Append((char)int.Parse(s.Substring(iAt, 4), NumberStyles.HexNumber, CultureInfo.InvariantCulture));
                iAt += 4;
            }
            else sb.Append(chEscape);
        }
        throw new FormatException("a string was not closed");
    } // readString method

    private static object readNumber(string s, ref int iAt) {
        int iStart = iAt;
        while (iAt < s.Length && "+-0123456789.eE".IndexOf(s[iAt]) >= 0) iAt++;
        double nValue;
        if (!double.TryParse(s.Substring(iStart, iAt - iStart), NumberStyles.Float, CultureInfo.InvariantCulture, out nValue))
            throw new FormatException("a number was expected at position " + iStart);
        return nValue;
    } // readNumber method
} // Json class

// StructuredData: the JSON-LD a page carries, and its schema.org objects.
public static class StructuredData {

    private static readonly Regex reJsonLd = new Regex(@"<script\b[^>]*\btype\s*=\s*[""']?application/ld\+json[""']?[^>]*>(.*?)</script\s*>",
        RegexOptions.IgnoreCase | RegexOptions.Singleline);

    // jsonLdBlocks: the text of each JSON-LD script block, with any comment or CDATA wrapper taken off.
    public static List<string> jsonLdBlocks(string sHtml) {
        List<string> lsBlocks = new List<string>();
        foreach (Match oMatch in reJsonLd.Matches(sHtml ?? "")) {
            string sBlock = oMatch.Groups[1].Value.Trim();
            sBlock = Regex.Replace(sBlock, @"^\s*(<!--|//\s*<!\[CDATA\[|<!\[CDATA\[)", "");
            sBlock = Regex.Replace(sBlock, @"(-->|//\s*\]\]>|\]\]>)\s*$", "").Trim();
            if (sBlock.Length > 0) lsBlocks.Add(sBlock);
        }
        return lsBlocks;
    } // jsonLdBlocks method

    // items: every top-level object in the page's JSON-LD -- each block's object, each member of a block that is an
    // array, and each member of an @graph -- in page order. A block that is not valid JSON is skipped and named in
    // lsProblems, so one careless block does not hide the rest.
    public static List<Dictionary<string, object>> items(string sHtml, List<string> lsProblems) {
        List<Dictionary<string, object>> lItems = new List<Dictionary<string, object>>();
        int iBlock = 0;
        foreach (string sBlock in jsonLdBlocks(sHtml)) {
            iBlock++;
            object oValue;
            try { oValue = Json.parse(sBlock); }
            catch (FormatException oError) {
                if (lsProblems != null) lsProblems.Add("JSON-LD block " + iBlock + " is not valid JSON: " + oError.Message);
                continue;
            }
            addItems(oValue, lItems);
        }
        return lItems;
    } // items method

    private static void addItems(object oValue, List<Dictionary<string, object>> lItems) {
        List<object> lArray = oValue as List<object>;
        if (lArray != null) { foreach (object oMember in lArray) addItems(oMember, lItems); return; }
        Dictionary<string, object> dObject = oValue as Dictionary<string, object>;
        if (dObject == null) return;
        object oGraph;
        if (dObject.TryGetValue("@graph", out oGraph)) { addItems(oGraph, lItems); if (!dObject.ContainsKey("@type")) return; }
        lItems.Add(dObject);
    } // addItems method

    // isType: true when an object's @type names sType, as "JobPosting", "schema:JobPosting" or
    // "https://schema.org/JobPosting", alone or in an array.
    public static bool isType(Dictionary<string, object> dObject, string sType) {
        object oType;
        if (dObject == null || !dObject.TryGetValue("@type", out oType)) return false;
        List<object> lTypes = oType as List<object>;
        if (lTypes == null) lTypes = new List<object> { oType };
        foreach (object oOne in lTypes) {
            string sOne = (oOne as string) ?? "";
            int iCut = Math.Max(sOne.LastIndexOf('/'), sOne.LastIndexOf(':'));
            if (iCut >= 0) sOne = sOne.Substring(iCut + 1);
            if (string.Equals(sOne, sType, StringComparison.OrdinalIgnoreCase)) return true;
        }
        return false;
    } // isType method

    // pageText (kit 1.346.0, 1 December 2026): the text of a page saved to disk. A browser saves a page as HTML
    // ("Webpage, HTML only" or "complete") or as one MHTML file (.mht or .mhtml), whose HTML is usually written in
    // quoted-printable form, where "=3D" stands for "=" and a line may end in "=" to continue; JSON-LD in that form is
    // unreadable until it is decoded. Either way the result is the page's text, ready for items or ofType.
    public static string pageText(string sPath) {
        byte[] binPage = System.IO.File.ReadAllBytes(sPath);
        string sText = decodeBytes(binPage);
        string sExt = (System.IO.Path.GetExtension(sPath) ?? "").ToLowerInvariant();
        bool bArchive = sExt == ".mht" || sExt == ".mhtml" || Regex.IsMatch(sText, @"^MIME-Version:", RegexOptions.Multiline);
        if (!bArchive || sText.IndexOf("quoted-printable", StringComparison.OrdinalIgnoreCase) < 0) return sText;
        return decodeQuotedPrintable(sText);
    } // pageText method

    // decodeBytes (kit 1.469.50, 19 December 2026): a saved file's text in its own encoding. Outlook saves an email as a
    // web page in UTF-16 and as text in Windows-1252, and both came out as nonsense read as UTF-8 (Jamal's Indeed and
    // Microsoft job emails). A byte order mark decides; else UTF-16 when every other byte is zero; else UTF-8 when the
    // bytes are valid UTF-8; else Windows-1252.
    public static string decodeBytes(byte[] binText) {
        if (binText == null || binText.Length == 0) return "";
        if (binText.Length >= 2 && binText[0] == 0xFF && binText[1] == 0xFE) return Encoding.Unicode.GetString(binText, 2, binText.Length - 2);
        if (binText.Length >= 2 && binText[0] == 0xFE && binText[1] == 0xFF) return Encoding.BigEndianUnicode.GetString(binText, 2, binText.Length - 2);
        if (binText.Length >= 3 && binText[0] == 0xEF && binText[1] == 0xBB && binText[2] == 0xBF) return Encoding.UTF8.GetString(binText, 3, binText.Length - 3);
        int iZeros = 0, iSample = Math.Min(binText.Length, 4000);
        for (int iAt = 1; iAt < iSample; iAt += 2) if (binText[iAt] == 0) iZeros++;
        if (iSample > 8 && iZeros * 4 > iSample) return Encoding.Unicode.GetString(binText);
        try { return new UTF8Encoding(false, true).GetString(binText); }
        catch (DecoderFallbackException) { return Encoding.GetEncoding(1252).GetString(binText); }
    } // decodeBytes method

    // decodeQuotedPrintable: soft line breaks removed and each "=XX" turned back into its byte, read as UTF-8.
    public static string decodeQuotedPrintable(string sText) {
        string sJoined = Regex.Replace(sText ?? "", @"=\r?\n", "");
        List<byte> lBytes = new List<byte>(sJoined.Length);
        byte[] binChars = Encoding.UTF8.GetBytes(sJoined);
        for (int iAt = 0; iAt < binChars.Length; iAt++) {
            if (binChars[iAt] == (byte)'=' && iAt + 2 < binChars.Length && isHex(binChars[iAt + 1]) && isHex(binChars[iAt + 2])) {
                lBytes.Add((byte)Convert.ToInt32(((char)binChars[iAt + 1]).ToString() + (char)binChars[iAt + 2], 16));
                iAt += 2;
            }
            else lBytes.Add(binChars[iAt]);
        }
        return Encoding.UTF8.GetString(lBytes.ToArray());
    } // decodeQuotedPrintable method

    private static bool isHex(byte iByte) {
        return (iByte >= (byte)'0' && iByte <= (byte)'9') || (iByte >= (byte)'A' && iByte <= (byte)'F') || (iByte >= (byte)'a' && iByte <= (byte)'f');
    } // isHex method

    // ofType: the page's objects of one schema.org type.
    public static List<Dictionary<string, object>> ofType(string sHtml, string sType, List<string> lsProblems) {
        List<Dictionary<string, object>> lFound = new List<Dictionary<string, object>>();
        foreach (Dictionary<string, object> dItem in items(sHtml, lsProblems)) if (isType(dItem, sType)) lFound.Add(dItem);
        return lFound;
    } // ofType method

    // node: the value at a dotted path, such as "hiringOrganization.name"; where a step meets an array, its first member.
    public static object node(object oFrom, string sPath) {
        object oAt = oFrom;
        foreach (string sStep in (sPath ?? "").Split('.')) {
            List<object> lArray = oAt as List<object>;
            if (lArray != null) oAt = lArray.Count > 0 ? lArray[0] : null;
            Dictionary<string, object> dObject = oAt as Dictionary<string, object>;
            if (dObject == null || !dObject.TryGetValue(sStep, out oAt)) return null;
        }
        return oAt;
    } // node method

    // text: the value at a path as text. A number is written without needless decimals; an object gives its "name",
    // else its "@value", else its "value"; an array gives its members' text joined by ", ".
    public static string text(object oFrom, string sPath) {
        return textOf(string.IsNullOrEmpty(sPath) ? oFrom : node(oFrom, sPath));
    } // text method

    public static string textOf(object oValue) {
        if (oValue == null) return "";
        if (oValue is string) return ((string)oValue).Trim();
        if (oValue is bool) return (bool)oValue ? "yes" : "no";
        if (oValue is double) return ((double)oValue).ToString("0.##", CultureInfo.InvariantCulture);
        List<object> lArray = oValue as List<object>;
        if (lArray != null) {
            List<string> lsParts = new List<string>();
            foreach (object oMember in lArray) { string sPart = textOf(oMember); if (sPart.Length > 0 && !lsParts.Contains(sPart)) lsParts.Add(sPart); }
            return string.Join(", ", lsParts.ToArray());
        }
        Dictionary<string, object> dObject = oValue as Dictionary<string, object>;
        if (dObject != null) {
            foreach (string sKey in new string[] { "name", "@value", "value" }) {
                object oInner;
                if (dObject.TryGetValue(sKey, out oInner)) return textOf(oInner);
            }
        }
        return "";
    } // textOf method
} // StructuredData class

// JobPostingReader: a schema.org JobPosting as plain text, property by property. What each becomes:
//   employer        hiringOrganization's name
//   title           title
//   location        each jobLocation's address as "city, region, country"; "Remote" for a telecommuting job, or
//                   "Remote, or" before the places when it has both
//   pay             baseSalary in words: "$70,000 to $85,000 a year", "$40 an hour", "EUR 3,000 a month"
//   datePosted, validThrough   as written, the date part only
//   employmentType  "FULL_TIME, CONTRACTOR" as "full time, contractor"
//   reference       identifier's value
//   url             url
//   description     as written, usually HTML, for the app to convert
public static class JobPostingReader {

    public static readonly string[] asFields = { "employer", "title", "location", "pay", "datePosted", "validThrough", "employmentType", "reference", "url", "description" };

    public static Dictionary<string, string> read(Dictionary<string, object> dPosting) {
        Dictionary<string, string> dFields = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        dFields["employer"] = StructuredData.text(dPosting, "hiringOrganization");
        dFields["title"] = StructuredData.text(dPosting, "title");
        dFields["location"] = locationText(dPosting);
        dFields["pay"] = payText(StructuredData.node(dPosting, "baseSalary"));
        dFields["datePosted"] = datePart(StructuredData.text(dPosting, "datePosted"));
        dFields["validThrough"] = datePart(StructuredData.text(dPosting, "validThrough"));
        dFields["employmentType"] = StructuredData.text(dPosting, "employmentType").Replace("_", " ").ToLowerInvariant();
        // An identifier is often a PropertyValue whose name is the employer and whose value is the reference, so the
        // value is taken first.
        dFields["reference"] = StructuredData.text(dPosting, "identifier.value");
        if (dFields["reference"].Length == 0) dFields["reference"] = StructuredData.text(dPosting, "identifier");
        dFields["url"] = StructuredData.text(dPosting, "url");
        dFields["description"] = StructuredData.text(dPosting, "description");
        return dFields;
    } // read method

    // fromHtml (kit 1.346.0, 1 December 2026): the first JobPosting in a page, as name and value pairs in asFields order
    // -- { "employer", "Contoso Health", "title", ... } -- for a script, which reads a plain array more easily than a
    // dictionary through reflection. An empty array when the page has no posting. A description written with its HTML
    // escaped ("&lt;p&gt;") is unescaped, so it reaches the app as HTML to convert.
    public static string[] fromHtml(string sHtml) {
        List<Dictionary<string, object>> lPostings = StructuredData.ofType(sHtml, "JobPosting", null);
        if (lPostings.Count == 0) return new string[0];
        Dictionary<string, string> dFields = read(lPostings[0]);
        string sDescription = dFields["description"];
        if (sDescription.IndexOf("&lt;", StringComparison.Ordinal) >= 0) dFields["description"] = System.Net.WebUtility.HtmlDecode(sDescription);
        List<string> lsPairs = new List<string>();
        foreach (string sField in asFields) { lsPairs.Add(sField); lsPairs.Add(dFields[sField] ?? ""); }
        return lsPairs.ToArray();
    } // fromHtml method

    private static string datePart(string sDate) {
        Match oMatch = Regex.Match(sDate ?? "", @"^\d{4}-\d{2}-\d{2}");
        return oMatch.Success ? oMatch.Value : (sDate ?? "");
    } // datePart method

    // locationText: the job's places, each as "city, region, country", joined by "; ".
    public static string locationText(Dictionary<string, object> dPosting) {
        List<string> lsPlaces = new List<string>();
        object oLocations = StructuredData.node(dPosting, "jobLocation");
        List<object> lLocations = oLocations as List<object>;
        if (lLocations == null && oLocations != null) lLocations = new List<object> { oLocations };
        if (lLocations != null) {
            foreach (object oPlace in lLocations) {
                object oAddress = StructuredData.node(oPlace, "address");
                string sPlace;
                if (oAddress is string) sPlace = ((string)oAddress).Trim();
                else {
                    List<string> lsParts = new List<string>();
                    foreach (string sPart in new string[] { "addressLocality", "addressRegion", "addressCountry" }) {
                        string sText = StructuredData.text(oAddress, sPart);
                        if (sText.Length > 0) lsParts.Add(sText);
                    }
                    sPlace = string.Join(", ", lsParts.ToArray());
                }
                if (sPlace.Length == 0) sPlace = StructuredData.text(oPlace, "name");
                if (sPlace.Length > 0 && !lsPlaces.Contains(sPlace)) lsPlaces.Add(sPlace);
            }
        }
        bool bRemote = StructuredData.text(dPosting, "jobLocationType").ToUpperInvariant().Contains("TELECOMMUTE");
        string sPlaces = string.Join("; ", lsPlaces.ToArray());
        if (!bRemote) return sPlaces;
        return sPlaces.Length == 0 ? "Remote" : "Remote, or " + sPlaces;
    } // locationText method

    // payText: a MonetaryAmount in words. Its value may be a number, or a QuantitativeValue with value or minValue and
    // maxValue, and unitText HOUR, DAY, WEEK, MONTH or YEAR.
    public static string payText(object oSalary) {
        if (oSalary == null) return "";
        if (oSalary is string) return ((string)oSalary).Trim();
        string sCurrency = StructuredData.text(oSalary, "currency").ToUpperInvariant();
        object oValue = StructuredData.node(oSalary, "value");
        double nLow = number(oValue), nHigh = double.NaN;
        string sUnit = StructuredData.text(oSalary, "unitText");
        if (oValue is Dictionary<string, object>) {
            nLow = number(StructuredData.node(oValue, "minValue"));
            nHigh = number(StructuredData.node(oValue, "maxValue"));
            if (double.IsNaN(nLow)) nLow = number(StructuredData.node(oValue, "value"));
            string sInnerUnit = StructuredData.text(oValue, "unitText");
            if (sInnerUnit.Length > 0) sUnit = sInnerUnit;
        }
        if (double.IsNaN(nLow) && double.IsNaN(nHigh)) return "";
        string sAmount = double.IsNaN(nLow) ? money(nHigh, sCurrency) : money(nLow, sCurrency);
        if (!double.IsNaN(nLow) && !double.IsNaN(nHigh) && nHigh != nLow) sAmount += " to " + money(nHigh, sCurrency);
        string sPer = unitWords(sUnit);
        return sPer.Length > 0 ? sAmount + " " + sPer : sAmount;
    } // payText method

    private static double number(object oValue) {
        if (oValue is double) return (double)oValue;
        double nValue;
        string sText = (oValue as string) ?? "";
        sText = sText.Replace(",", "").Trim();
        return double.TryParse(sText, NumberStyles.Float, CultureInfo.InvariantCulture, out nValue) ? nValue : double.NaN;
    } // number method

    private static string money(double nAmount, string sCurrency) {
        string sNumber = nAmount == Math.Floor(nAmount) ? nAmount.ToString("#,0", CultureInfo.InvariantCulture) : nAmount.ToString("#,0.00", CultureInfo.InvariantCulture);
        if (sCurrency == "USD" || sCurrency.Length == 0) return "$" + sNumber;
        return sCurrency + " " + sNumber;
    } // money method

    private static string unitWords(string sUnit) {
        switch ((sUnit ?? "").Trim().ToUpperInvariant()) {
            case "HOUR": return "an hour";
            case "DAY": return "a day";
            case "WEEK": return "a week";
            case "MONTH": return "a month";
            case "YEAR": return "a year";
            default: return "";
        }
    } // unitWords method

    // fromEmail (kit 1.469.50, 19 December 2026): a job from an email about it, as fromHtml gives one from a page.
    // NO "//" IN A STRING HERE (1.469.52): the build's C# 5 check sets comments aside first, and took the "//" of
    // "https?://" for one, so it misread the rest of the line; the patterns write ":/{2}", which matches the same.
    // WHY. Jamal's leads came as three emails: an Indeed match ("508 Docs Specialist @ General Dynamics Information
    // Technology"), a LinkedIn notice that a company had hired near him, and a listing forwarded from a mailing list
    // ("Employment Opportunity: Sr Technical Program Manager; Microsoft; Full Time; Redmond, Washington"). None carries
    // JobPosting data, so JobTrail could add none of them. An email saved from Outlook as a web page or as text is read
    // here: the title and employer from its subject, in the three shapes job emails use ("Title @ Employer", "Title;
    // Employer; kind; place", "Title at Employer", or "Employer is hiring a Title"), then the labeled facts in its text
    // (Job number, REQ#, Date posted, Employment type, Location, Closing date), the first range of pay, the job's own
    // address behind a "View job", "Apply now" or "Original Source" link (a Safe Links wrapper is opened, and a mail
    // tracker's address is not kept, since it expires), and the description from its Overview or Job description
    // section, its wrapped lines joined again. An email that is not about one job -- "hired near you", "companies
    // hiring" -- gives nothing, and so does one whose subject names no job.
    public static string[] fromEmail(string sEmail) {
        string sRaw = sEmail ?? "";
        string sText = plainText(sRaw);
        Dictionary<string, string> dFields = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        foreach (string sField in asFields) dFields[sField] = "";
        // An email saved as a web page keeps each header on one line; only a text email wraps its subject.
        string sSubject = subjectOf(sText, !Regex.IsMatch(sRaw, @"(?i)<(html|body|p|div|br|table)\b"));
        string sHead = sText.Length > 3000 ? sText.Substring(0, 3000) : sText;
        if (Regex.IsMatch(sSubject + "\n" + sHead, @"(?i)(hired near you|companies hiring|is a top company|people you may know|who viewed your profile)")
            && !Regex.IsMatch(sText, @"(?i)(job number|req(uisition)?\s*(id|#|number)|apply now|view job)")) return new string[0];
        string[] asParts = sSubject.Split(';');
        Match oMatch = Regex.Match(sSubject, @"^(.+?)\s+@\s+(.+)$");
        if (asParts.Length >= 3) {
            dFields["title"] = asParts[0].Trim();
            dFields["employer"] = asParts[1].Trim();
            for (int iPart = 2; iPart < asParts.Length; iPart++) {
                string sPart = asParts[iPart].Trim();
                if (Regex.IsMatch(sPart, @"(?i)\b(full|part)[ -]?time\b|contract|temporary|internship")) dFields["employmentType"] = sPart.ToLowerInvariant();
                else if (sPart.Length > 0) dFields["location"] = sPart;
            }
        }
        else if (oMatch.Success) {
            dFields["title"] = oMatch.Groups[1].Value.Trim();
            dFields["employer"] = oMatch.Groups[2].Value.Trim();
        }
        else {
            oMatch = Regex.Match(sSubject, @"^(.+?) is hiring(?: a| an| for)? (.+)$");
            if (oMatch.Success) {
                dFields["employer"] = oMatch.Groups[1].Value.Trim();
                dFields["title"] = oMatch.Groups[2].Value.Trim();
            }
            else {
                oMatch = Regex.Match(sSubject, @"^(.+?) at ([A-Z].+)$");
                if (oMatch.Success) {
                    dFields["title"] = oMatch.Groups[1].Value.Trim();
                    dFields["employer"] = oMatch.Groups[2].Value.Trim();
                }
            }
        }
        if (dFields["title"].Length == 0) return new string[0];
        if (dFields["location"].Length == 0 && dFields["employer"].Length > 0) {
            // Indeed writes "General Dynamics Information Technology · Remote", the employer and the place.
            string sEmployer = Regex.Replace(Regex.Escape(dFields["employer"]), @"(\\ |\s)+", @"\s+");
            oMatch = Regex.Match(sText, sEmployer + @"\s*[\u00b7\u2022]\s*([^\n]+)");
            if (oMatch.Success) dFields["location"] = oMatch.Groups[1].Value.Trim();
        }
        if (dFields["location"].Length == 0) dFields["location"] = labeled(sText, @"location|job location|work location");
        if (Regex.IsMatch(dFields["location"], @"(?i)^remote\s*$")) dFields["location"] = "Remote";
        dFields["reference"] = labeled(sText, @"job number|job id|job req|req(?:uisition)?(?: id| number)?|reference(?: number)?");
        if (dFields["reference"].Length == 0) {
            oMatch = Regex.Match(sText, @"(?i)\bREQ#:\s*([A-Z0-9-]+)");
            if (oMatch.Success) dFields["reference"] = oMatch.Groups[1].Value;
        }
        dFields["datePosted"] = labeled(sText, @"date posted|posted on|posted");
        if (dFields["employmentType"].Length == 0) dFields["employmentType"] = labeled(sText, @"employment type|job type").ToLowerInvariant();
        dFields["validThrough"] = labeled(sText, @"closing date|application deadline|apply by|deadline");
        oMatch = Regex.Match(sText, @"(?:USD\s*)?\$[\d,]+(?:\.\d+)?\s*(?:-|\u2013|to)\s*\$[\d,]+(?:\.\d+)?(?:\s*(?:a|per|/)\s*(?:year|yr|hour|hr|month|week))?");
        if (oMatch.Success) dFields["pay"] = payWords(oMatch.Value);
        dFields["url"] = jobAddress(sRaw);
        dFields["description"] = descriptionOf(sText);
        List<string> lsPairs = new List<string>();
        foreach (string sField in asFields) { lsPairs.Add(sField); lsPairs.Add(dFields[sField]); }
        return lsPairs.ToArray();
    } // fromEmail method

    // payWords: "USD $119,800 - $234,700 per year" as "$119,800 to $234,700 a year", the way payText words pay.
    public static string payWords(string sPay) {
        string sWords = Regex.Replace(sPay ?? "", @"\s+", " ").Replace("USD ", "");
        sWords = Regex.Replace(sWords, @"\s*(?:-|\u2013)\s*", " to ");
        sWords = Regex.Replace(sWords, @"\s*(?:per|/)\s*(year|yr|hour|hr|month|week)$", " a $1");
        sWords = Regex.Replace(sWords, @" a yr$", " a year");
        sWords = Regex.Replace(sWords, @" a hr$", " an hour");
        sWords = Regex.Replace(sWords, @" a hour$", " an hour");
        return sWords.Trim();
    } // payWords method

    // plainText: an email's text, from HTML when it is a web page, with invisible spacing characters removed and each
    // line's spaces collapsed.
    public static string plainText(string sText) {
        string sPlain = sText ?? "";
        if (Regex.IsMatch(sPlain, @"(?i)<(html|body|p|div|br|table)\b")) {
            sPlain = Regex.Replace(sPlain, @"(?is)<(script|style|head|xml)\b.*?</\1>", " ");
            sPlain = Regex.Replace(sPlain, @"(?s)<!--.*?-->", " ");
            // A line break in a page's source is a space; only its blocks and breaks end a line.
            sPlain = Regex.Replace(sPlain, @"\s+", " ");
            sPlain = Regex.Replace(sPlain, @"(?i)<li\b[^>]*>", "\n* ");
            sPlain = Regex.Replace(sPlain, @"(?i)<br\s*/?>|</(p|div|li|tr|h\d|table)>", "\n");
            sPlain = Regex.Replace(sPlain, @"<[^>]+>", " ");
            sPlain = System.Net.WebUtility.HtmlDecode(sPlain);
        }
        sPlain = Regex.Replace(sPlain, "[\u034f\u00ad\u200b\u200c\u200d\u2060\ufeff]", "").Replace("\u00a0", " ").Replace("\r", "");
        string[] asLines = sPlain.Split('\n');
        for (int iLine = 0; iLine < asLines.Length; iLine++) asLines[iLine] = Regex.Replace(asLines[iLine], "[ \t\u2002\u2003]+", " ").Trim();
        return string.Join("\n", asLines);
    } // plainText method

    // subjectOf: the last Subject line, the innermost of a forwarded email, with the prefixes taken off: RE:, FW:, a
    // list's [tag], and "Employment Opportunity:" and its kin. A text email wraps a long subject, so a line of 60
    // characters or more runs on into the next, unless that is blank or another header; bWrapped is false for an email
    // saved as a web page, whose paragraphs are its lines.
    public static string subjectOf(string sText, bool bWrapped) {
        string sSubject = "";
        string[] asLines = (sText ?? "").Split('\n');
        for (int iLine = 0; iLine < asLines.Length; iLine++) {
            Match oMatch = Regex.Match(asLines[iLine], @"(?i)^Subject:[ \t]*(.*)$");
            if (!oMatch.Success) continue;
            string sLine = asLines[iLine], sJoined = oMatch.Groups[1].Value.Trim();
            while (bWrapped && sLine.Length >= 60 && iLine + 1 < asLines.Length && asLines[iLine + 1].Trim().Length > 0
                && !Regex.IsMatch(asLines[iLine + 1], @"(?i)^(From|Sent|To|Cc|Date|Subject):")) {
                iLine++;
                sLine = asLines[iLine];
                sJoined += " " + sLine.Trim();
            }
            sSubject = Regex.Replace(sJoined, @"\s+", " ").Trim();
        }
        while (true) {
            string sShorter = Regex.Replace(sSubject, @"(?i)^\s*((re|fw|fwd)\s*:|\[[^\]]*\]|(employment|job) (opportunity|opening|posting|alert)\s*:|new job\s*:)\s*", "");
            if (sShorter == sSubject) break;
            sSubject = sShorter;
        }
        return sSubject.Trim();
    } // subjectOf method

    // labeled: the value of a label, written "Label: value" on one line, or the label alone with its value on the next.
    public static string labeled(string sText, string sLabels) {
        Match oMatch = Regex.Match(sText ?? "", @"(?im)^(?:" + sLabels + @")[ \t]*(?::|#:?)[ \t]*(\S.*)$");
        if (!oMatch.Success) oMatch = Regex.Match(sText ?? "", @"(?im)^(?:" + sLabels + @")[ \t]*\n(\S.*)$");
        return oMatch.Success ? oMatch.Groups[1].Value.Trim() : "";
    } // labeled method

    // jobAddress: the job's own address, behind a link labeled for it, with Outlook's Safe Links wrapper opened; ""
    // when the only address is a mail tracker's, which expires.
    public static string jobAddress(string sRaw) {
        List<string> lsAddresses = new List<string>();
        foreach (Match oMatch in Regex.Matches(sRaw ?? "", @"(?is)(?:original\s+source|view\s+job|apply\s+now|view\s+the\s+job|see\s+the\s+job|job\s+details)\s*<\s*(https?:/{2}[^>]+)>"))
            lsAddresses.Add(unwrapAddress(oMatch.Groups[1].Value));
        foreach (Match oMatch in Regex.Matches(sRaw ?? "", "(?is)<a\\b[^>]*href=\"(https?:/{2}[^\"]+)\"[^>]*>(.*?)</a>")) {
            if (Regex.IsMatch(Regex.Replace(oMatch.Groups[2].Value, "<[^>]+>", " "), @"(?i)(view\s+job|apply|original\s+source|job\s+details)"))
                lsAddresses.Add(unwrapAddress(oMatch.Groups[1].Value));
        }
        foreach (string sAddress in lsAddresses) {
            Uri oUri;
            if (!Uri.TryCreate(sAddress, UriKind.Absolute, out oUri)) continue;
            if (Regex.IsMatch(oUri.Host, @"(?i)^(cts\.indeed\.com|click\.|links?\.|email\.|e\.|t\.co$|lnkd\.in$)|safelinks\.")) continue;
            return sAddress;
        }
        return "";
    } // jobAddress method

    public static string unwrapAddress(string sAddress) {
        string sPlain = Regex.Replace(System.Net.WebUtility.HtmlDecode(sAddress ?? ""), @"\s+", "");
        Match oMatch = Regex.Match(sPlain, @"(?i)^https:/{2}[a-z0-9.]*safelinks\.protection\.outlook\.com/\?url=([^&]+)");
        if (oMatch.Success) sPlain = Uri.UnescapeDataString(oMatch.Groups[1].Value);
        return sPlain;
    } // unwrapAddress method

    // descriptionOf: the job's description, from the first of its usual section names found, to the equal opportunity
    // statement or the email's own furniture; a line that is only the tail of a long address is left out.
    public static string descriptionOf(string sText) {
        string sEnd = @"(?=^[^\n]*(?:equal opportunity employer|insights from previous hires|keep your profile|_\._,_\._,_|unsubscribe)|^learn more$|\z)";
        foreach (string sStart in new string[] { "overview", "about the role", "about the job", "job description preview", "responsibilities", "job description" }) {
            Match oMatch = Regex.Match(sText ?? "", @"(?ims)^" + sStart + @"[ \t]*\n(.*?)" + sEnd);
            if (!oMatch.Success) continue;
            string sBody = Regex.Replace(oMatch.Groups[1].Value, @"(?s)<https?:/{2}[^>]*>", "");
            List<string> lsLines = new List<string>();
            foreach (string sLine in sBody.Split('\n')) if (!Regex.IsMatch(sLine, @"^[A-Za-z0-9%=&_.~-]{30,}$")) lsLines.Add(sLine);
            return paragraphs(lsLines);
        }
        return "";
    } // descriptionOf method

    // paragraphs: an email's wrapped lines joined again. A line of 60 characters or more that ends without a stop runs
    // on into the next; a line starting with *, -, or a bullet (including Word's ·) is a list item, items stay together, and a blank line
    // comes before a list, as Markdown needs.
    public static string paragraphs(List<string> lsLines) {
        List<string> lsOut = new List<string>();
        foreach (string sRawLine in lsLines) {
            string sLine = sRawLine.Trim();
            Match oItem = Regex.Match(sLine, "^[*\u2022\u00b7\u25aa-]\\s+(.*)$");
            string sLast = lsOut.Count > 0 ? lsOut[lsOut.Count - 1] : null;
            if (sLine.Length == 0) {
                if (sLast != null && sLast.Length > 0) lsOut.Add("");
            }
            else if (oItem.Success) {
                if (lsOut.Count >= 2 && sLast.Length == 0 && lsOut[lsOut.Count - 2].StartsWith("- ")) lsOut.RemoveAt(lsOut.Count - 1);
                else if (sLast != null && sLast.Length > 0 && !sLast.StartsWith("- ")) lsOut.Add("");
                lsOut.Add("- " + oItem.Groups[1].Value);
            }
            else if (sLast != null && sLast.Length >= 60 && !Regex.IsMatch(sLast, @"[.:!?]$")) lsOut[lsOut.Count - 1] = sLast + " " + sLine;
            else {
                if (sLast != null && sLast.Length > 0) lsOut.Add("");
                lsOut.Add(sLine);
            }
        }
        return string.Join("\n", lsOut.ToArray()).Trim();
    } // paragraphs method
} // JobPostingReader class

} // namespace Homer
