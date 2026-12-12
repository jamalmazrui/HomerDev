// testWorkbook.cs -- makes a workbook from a Markdown file with the kit's C# twin, Table.markdownWorkbook
// (kit 1.453.0, 12 December 2026). build.py's checkWorkbookTwins compiles it with the conversion classes,
// runs it on scripts\testWorkbook.md, and compares the workbook part by part with the Python twin's.
//   testWorkbook <source.md> <target.xlsx>
using System;
using Homer;

public static class TestWorkbook {
    public static int Main(string[] aArgs) {
        if (aArgs.Length < 2) { Console.WriteLine("testWorkbook needs a Markdown file and a workbook to write."); return 2; }
        string sError;
        if (!Table.markdownWorkbook(aArgs[0], aArgs[1], out sError)) { Console.WriteLine("Not made: " + sError); return 1; }
        Console.WriteLine("Made " + aArgs[1]);
        return 0;
    }
}
