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
//                     fromHtml gives the first posting in a page as name and value pairs, for a script.
//   StructuredData.pageText   a saved page's text, whether saved as HTML or as a single-file MHTML archive.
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
        string sText = Encoding.UTF8.GetString(binPage);
        string sExt = (System.IO.Path.GetExtension(sPath) ?? "").ToLowerInvariant();
        bool bArchive = sExt == ".mht" || sExt == ".mhtml" || Regex.IsMatch(sText, @"^MIME-Version:", RegexOptions.Multiline);
        if (!bArchive || sText.IndexOf("quoted-printable", StringComparison.OrdinalIgnoreCase) < 0) return sText;
        return decodeQuotedPrintable(sText);
    } // pageText method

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
} // JobPostingReader class

} // namespace Homer
