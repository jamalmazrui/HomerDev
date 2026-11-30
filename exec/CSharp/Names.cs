// Names.cs -- a typed name matched to the names a program knows, forgivingly, for Homer Tools (kit 1.325.0, 29 November 2026).
//
// Copyright 2006-2026 by Jamal Mazrui
// MIT License. See License.md, which carries the terms in full.
//
// WHY THIS EXISTS
//
// From Simple.Data, a .NET data library studied on 29 November 2026: it compares names after lowercasing them and
// dropping everything but letters and digits, so "Act Rules", "act-rules" and "ActRules" all reach act_rules. DbDo's
// dot prompt wanted a table's exact name, case included, and other places that take a typed name differed. One
// matcher here gives every Homer app the same forgiving rule.
//
// THE RULE, in order, the first step that finds exactly one name winning:
//   1. the same name, ignoring case;
//   2. the same letters and digits, ignoring case, spaces, hyphens and underscores (Simple.Data's homogenizing);
//   3. the same as a singular or plural of a known name, as the kit's checkDb forms them -- s, es, y to ies, and the
//      irregular plurals it lists, such as criterion and criteria.
// A step that finds two or more names stops the search with no match, so a forgiving match is never a guess; the
// caller can then list what it found.

using System;
using System.Collections.Generic;
using System.Text;

namespace Homer {

public static class Names {
    // The same irregular plurals as the kit's checkDb.py and Conversion.cs, plural first.
    private static readonly Dictionary<string, string> dIrregular = new Dictionary<string, string> {
        { "children", "child" }, { "criteria", "criterion" }, { "data", "data" }, { "men", "man" }, { "people", "person" }, { "women", "woman" } };

    // homogenize: a name lowercased, with every character but a letter or digit taken out.
    public static string homogenize(string sName) {
        StringBuilder sb = new StringBuilder();
        foreach (char c in (sName ?? "").ToLowerInvariant()) if (char.IsLetterOrDigit(c)) sb.Append(c);
        return sb.ToString();
    }

    // forms: a homogenized name and its singular and plural forms.
    private static List<string> forms(string sHomogenized) {
        List<string> lsOut = new List<string> { sHomogenized };
        string s = sHomogenized;
        if (s.Length == 0) return lsOut;
        foreach (KeyValuePair<string, string> kv in dIrregular) {
            if (s == kv.Key) lsOut.Add(kv.Value);
            if (s == kv.Value) lsOut.Add(kv.Key);
        }
        if (s.EndsWith("ies")) lsOut.Add(s.Substring(0, s.Length - 3) + "y");
        if (s.EndsWith("es")) lsOut.Add(s.Substring(0, s.Length - 2));
        if (s.EndsWith("s")) lsOut.Add(s.Substring(0, s.Length - 1));
        if (s.EndsWith("y")) lsOut.Add(s.Substring(0, s.Length - 1) + "ies");
        lsOut.Add(s + "s");
        lsOut.Add(s + "es");
        return lsOut;
    }

    // find: the one known name sTyped means, or null when none does or more than one might; lsCandidates then holds
    // the names the deciding step found, for the caller to say.
    public static string find(string sTyped, IEnumerable<string> lsNames, out List<string> lsCandidates) {
        lsCandidates = new List<string>();
        if (string.IsNullOrEmpty(sTyped) || lsNames == null) return null;
        List<string> lsAll = new List<string>(lsNames);
        string sTrim = sTyped.Trim();
        foreach (string sName in lsAll) if (string.Equals(sName, sTrim, StringComparison.OrdinalIgnoreCase)) lsCandidates.Add(sName);
        if (lsCandidates.Count > 0) return lsCandidates.Count == 1 ? lsCandidates[0] : null;
        string sHomogenized = homogenize(sTrim);
        if (sHomogenized.Length == 0) return null;
        foreach (string sName in lsAll) if (homogenize(sName) == sHomogenized) lsCandidates.Add(sName);
        if (lsCandidates.Count > 0) return lsCandidates.Count == 1 ? lsCandidates[0] : null;
        List<string> lsForms = forms(sHomogenized);
        foreach (string sName in lsAll) if (lsForms.Contains(homogenize(sName))) lsCandidates.Add(sName);
        return lsCandidates.Count == 1 ? lsCandidates[0] : null;
    }

    public static string find(string sTyped, IEnumerable<string> lsNames) {
        List<string> lsCandidates;
        return find(sTyped, lsNames, out lsCandidates);
    }
}

}
