// ComputerReport.cs -- a report on the computer in use, for Homer Tools (kit 1.469.39, 18 December 2026).
//
// Copyright 2006-2026 by Jamal Mazrui
// MIT License. See License.md, which carries the terms in full.
//
// WHY THIS EXISTS
//
// Jamal, 18 December 2026: "make sure that FileDir has a feature that reports extensive information about the computer
// in use. Please analyze all KeyLine scripts along these lines, as well as a program called something like BelArc
// Advisor." KeyLine had three such scripts: listDrives (each drive's letter, type and volume name),
// listInstalledPrograms (WMI's Win32_Product) and listStartupCommands (Win32_StartupCommand). Belarc Advisor builds one
// local web page: a summary, hardware, accounts, the network, software and its versions, installed updates (hotfixes),
// and security status. This report gathers all of that in one Markdown document, which an app saves beside an .htm made
// by the kit's Conversion. It lives in the kit, by Homer DRY, so any Homer app can offer it; FileDir is the first.
//
// WHAT IT LEARNED FROM KEYLINE. Installed programs come from the Windows uninstall lists in the registry (64-bit,
// 32-bit and the person's own), as Settings shows them, not from Win32_Product: that class lists only Windows Installer
// packages, takes minutes, and makes Windows check every package it lists, which can start a repair. Drives keep
// listDrives' letter, type and volume name, and add size and free space.
//
// WHAT IT LEAVES OUT. Belarc lists software license keys; this report does not, since a report is easily shared and a
// key in it is a key given away. No passwords, no Wi-Fi keys, no browsing history. Nothing is sent anywhere.
//
// HOW IT READS. WMI through its scripting object (WbemScripting.SWbemLocator) by late binding, so an app needs no new
// reference; the registry; and .NET's own drive, network and screen classes. Each section is gathered on its own, so
// one that fails says so in one line and the rest still come. The report is a heading per subject, in alphabetical
// order after the summary, and a list under each: an item's name first, its details in parentheses, the longest last,
// so a person reading by line can move on as soon as they know enough.
//
// C# 5, as the .NET Framework's own csc compiles it for DbDo, EdSharp and FileDir.

using Microsoft.Win32;
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Principal;
using System.Text;
using System.Text.RegularExpressions;
using System.Windows.Forms;

namespace Homer {

public static class ComputerReport {
    // sScreenReaders: the names a screen reader or magnifier goes by in the programs list.
    const string sScreenReaders = @"\b(JAWS|NVDA|ZoomText|Fusion|Dolphin|SuperNova|Narrator|System Access|Window-Eyes|Leasey)\b";

    // markdown: the whole report, as Markdown with one level-one heading. sApp names the program that made it. fProgress,
    // which may be null, hears the name of each section as its gathering starts, for the app to say now and then.
    public static string markdown(string sApp, Action<string> fProgress) {
        DateTime dtNow = DateTime.Now;
        string sName = Environment.MachineName;
        StringBuilder sb = new StringBuilder();
        sb.AppendLine("# Computer Report: " + sName);
        sb.AppendLine();
        sb.AppendLine("Gathered " + dtNow.ToString("d MMMM yyyy, h:mm tt", CultureInfo.InvariantCulture) + " by " + sApp
            + ". This report stays on this computer: nothing in it was sent anywhere. It holds no passwords and no license keys.");
        sb.AppendLine();
        List<string[]> lSections = new List<string[]>();
        // Summary first; then the subjects in alphabetical order.
        string[] asOrder = { "Summary", "Accessibility", "Drives", "Hardware", "Network", "Printers", "Security", "Software", "Startup Programs", "User Accounts", "Windows" };
        foreach (string sSection in asOrder) {
            if (fProgress != null) { try { fProgress(sSection); } catch (Exception) { } }
            List<string> lsLines;
            try { lsLines = section(sSection); }
            catch (Exception oError) {
                lsLines = new List<string>();
                lsLines.Add("- Not read (" + oError.Message + ")");
                Log.info("ComputerReport: " + sSection + ": " + oError);
            }
            sb.AppendLine("## " + sSection);
            sb.AppendLine();
            foreach (string sLine in lsLines) sb.AppendLine(sLine);
            sb.AppendLine();
        }
        return sb.ToString();
    }

    static List<string> section(string sSection) {
        switch (sSection) {
            case "Summary": return summary();
            case "Accessibility": return accessibility();
            case "Drives": return drives();
            case "Hardware": return hardware();
            case "Network": return network();
            case "Printers": return printers();
            case "Security": return security();
            case "Software": return software();
            case "Startup Programs": return startup();
            case "User Accounts": return accounts();
            case "Windows": return windows();
        }
        return new List<string>();
    }

    // ---- the sections ------------------------------------------------------------------------------------------------

    static List<string> summary() {
        List<string> ls = new List<string>();
        Dictionary<string, string> dSystem = first("Win32_ComputerSystem", "Manufacturer", "Model", "TotalPhysicalMemory");
        Dictionary<string, string> dCpu = first("Win32_Processor", "Name", "NumberOfCores", "NumberOfLogicalProcessors");
        Dictionary<string, string> dOs = first("Win32_OperatingSystem", "LastBootUpTime");
        ls.Add(item("Computer name", Environment.MachineName));
        ls.Add(item("Maker and model", joined(" ", value(dSystem, "Manufacturer"), value(dSystem, "Model"))));
        ls.Add(item("Windows", windowsName()));
        ls.Add(item("Processor", joined(", ", tidy(value(dCpu, "Name")), countWords(value(dCpu, "NumberOfCores"), "core"), countWords(value(dCpu, "NumberOfLogicalProcessors"), "thread"))));
        ls.Add(item("Memory", bytesWords(value(dSystem, "TotalPhysicalMemory"))));
        string sSystemDrive = Path.GetPathRoot(Environment.SystemDirectory);
        try {
            DriveInfo drive = new DriveInfo(sSystemDrive);
            ls.Add(item("System drive " + sSystemDrive.TrimEnd('\\'), bytesWords(drive.TotalFreeSpace.ToString(CultureInfo.InvariantCulture)) + " free of " + bytesWords(drive.TotalSize.ToString(CultureInfo.InvariantCulture))));
        } catch (Exception) { }
        DateTime dtBoot = wmiDate(value(dOs, "LastBootUpTime"));
        if (dtBoot != DateTime.MinValue) ls.Add(item("Running since", dtBoot.ToString("d MMMM yyyy, h:mm tt", CultureInfo.InvariantCulture) + " (" + spanWords(DateTime.Now - dtBoot) + ")"));
        List<string> lsReaders = screenReadersInstalled();
        ls.Add(item("Screen readers and magnifiers", lsReaders.Count == 0 ? "none found" : string.Join(", ", lsReaders.ToArray())));
        return clean(ls);
    }

    static List<string> accessibility() {
        List<string> ls = new List<string>();
        foreach (string sProgram in screenReadersInstalled()) ls.Add("- " + sProgram + " (installed)");
        Dictionary<string, string> dRunning = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        dRunning["jfw"] = "JAWS"; dRunning["nvda"] = "NVDA"; dRunning["Narrator"] = "Narrator"; dRunning["Magnify"] = "Magnifier";
        dRunning["ZoomText"] = "ZoomText"; dRunning["Zt"] = "ZoomText"; dRunning["Fusion"] = "Fusion"; dRunning["snova"] = "SuperNova";
        List<string> lsRunning = new List<string>();
        foreach (KeyValuePair<string, string> pair in dRunning) {
            try { if (System.Diagnostics.Process.GetProcessesByName(pair.Key).Length > 0 && !lsRunning.Contains(pair.Value)) lsRunning.Add(pair.Value); } catch (Exception) { }
        }
        lsRunning.Sort(StringComparer.OrdinalIgnoreCase);
        ls.Add(item("Running now", lsRunning.Count == 0 ? "none" : string.Join(", ", lsRunning.ToArray())));
        ls.Add(item("High contrast", SystemInformation.HighContrast ? "on" : "off"));
        try {
            using (System.Drawing.Graphics graphics = System.Drawing.Graphics.FromHwnd(IntPtr.Zero))
                ls.Add(item("Text and display scaling", ((int)Math.Round(graphics.DpiX * 100 / 96)).ToString(CultureInfo.InvariantCulture) + "%"));
        } catch (Exception) { }
        string sCursor = registryValue(Registry.CurrentUser, @"Control Panel\Cursors", "CursorBaseSize");
        if (sCursor.Length > 0) ls.Add(item("Mouse pointer size", sCursor + " pixels"));
        string sTextScale = registryValue(Registry.CurrentUser, @"Software\Microsoft\Accessibility", "TextScaleFactor");
        if (sTextScale.Length > 0) ls.Add(item("Text size", sTextScale + "%"));
        return clean(ls);
    }

    // drives: KeyLine's listDrives -- letter, type and volume name -- with size and free space.
    static List<string> drives() {
        List<string> ls = new List<string>();
        foreach (DriveInfo drive in DriveInfo.GetDrives()) {
            string sLetter = drive.Name.TrimEnd('\\');
            string sType = driveType(drive.DriveType);
            if (!drive.IsReady) { ls.Add("- " + sLetter + " (" + sType + ", not ready)"); continue; }
            string sLabel = "";
            try { sLabel = drive.VolumeLabel; } catch (Exception) { }
            ls.Add("- " + sLetter + (sLabel.Length > 0 ? " " + sLabel : "") + " (" + joined(", ", sType, drive.DriveFormat,
                bytesWords(drive.TotalFreeSpace.ToString(CultureInfo.InvariantCulture)) + " free of " + bytesWords(drive.TotalSize.ToString(CultureInfo.InvariantCulture))) + ")");
        }
        foreach (Dictionary<string, string> d in query("root\\cimv2", "SELECT Model, Size, MediaType, InterfaceType FROM Win32_DiskDrive", "Model", "Size", "MediaType", "InterfaceType"))
            ls.Add("- Disk: " + tidy(value(d, "Model")) + " (" + joined(", ", bytesWords(value(d, "Size")), value(d, "InterfaceType"), tidy(value(d, "MediaType"))) + ")");
        return clean(ls);
    }

    static List<string> hardware() {
        List<string> ls = new List<string>();
        Dictionary<string, string> dSystem = first("Win32_ComputerSystem", "Manufacturer", "Model", "SystemType", "TotalPhysicalMemory");
        Dictionary<string, string> dBios = first("Win32_BIOS", "Manufacturer", "SMBIOSBIOSVersion", "ReleaseDate", "SerialNumber");
        Dictionary<string, string> dBoard = first("Win32_BaseBoard", "Manufacturer", "Product");
        ls.Add(item("Maker and model", joined(" ", value(dSystem, "Manufacturer"), value(dSystem, "Model"))));
        ls.Add(item("System type", value(dSystem, "SystemType")));
        ls.Add(item("Serial number", tidy(value(dBios, "SerialNumber"))));
        ls.Add(item("Motherboard", joined(" ", value(dBoard, "Manufacturer"), value(dBoard, "Product"))));
        DateTime dtBios = wmiDate(value(dBios, "ReleaseDate"));
        ls.Add(item("BIOS", joined(", ", joined(" ", value(dBios, "Manufacturer"), value(dBios, "SMBIOSBIOSVersion")), dtBios == DateTime.MinValue ? "" : dtBios.ToString("d MMMM yyyy", CultureInfo.InvariantCulture))));
        foreach (Dictionary<string, string> d in query("root\\cimv2", "SELECT Name, NumberOfCores, NumberOfLogicalProcessors, MaxClockSpeed FROM Win32_Processor", "Name", "NumberOfCores", "NumberOfLogicalProcessors", "MaxClockSpeed"))
            ls.Add("- Processor: " + tidy(value(d, "Name")) + " (" + joined(", ", countWords(value(d, "NumberOfCores"), "core"), countWords(value(d, "NumberOfLogicalProcessors"), "thread"), mhzWords(value(d, "MaxClockSpeed"))) + ")");
        ls.Add(item("Memory", bytesWords(value(dSystem, "TotalPhysicalMemory"))));
        foreach (Dictionary<string, string> d in query("root\\cimv2", "SELECT DeviceLocator, Capacity, Speed, Manufacturer FROM Win32_PhysicalMemory", "DeviceLocator", "Capacity", "Speed", "Manufacturer"))
            ls.Add("- Memory module " + tidy(value(d, "DeviceLocator")) + " (" + joined(", ", bytesWords(value(d, "Capacity")), value(d, "Speed").Length > 0 ? value(d, "Speed") + " MHz" : "", tidy(value(d, "Manufacturer"))) + ")");
        foreach (Dictionary<string, string> d in query("root\\cimv2", "SELECT Name, DriverVersion, AdapterRAM FROM Win32_VideoController", "Name", "DriverVersion", "AdapterRAM"))
            ls.Add("- Graphics: " + tidy(value(d, "Name")) + " (" + joined(", ", value(d, "DriverVersion").Length > 0 ? "driver " + value(d, "DriverVersion") : "") + ")");
        int iScreen = 0;
        foreach (Screen screen in Screen.AllScreens) {
            iScreen++;
            ls.Add("- Display " + iScreen + " (" + joined(", ", screen.Bounds.Width + " by " + screen.Bounds.Height + " pixels", screen.Primary ? "primary" : "") + ")");
        }
        foreach (Dictionary<string, string> d in query("root\\cimv2", "SELECT Name, Status FROM Win32_SoundDevice", "Name", "Status"))
            ls.Add("- Sound: " + tidy(value(d, "Name")) + (value(d, "Status").Length > 0 && value(d, "Status") != "OK" ? " (" + value(d, "Status") + ")" : ""));
        foreach (Dictionary<string, string> d in query("root\\cimv2", "SELECT Name, EstimatedChargeRemaining, BatteryStatus FROM Win32_Battery", "Name", "EstimatedChargeRemaining", "BatteryStatus"))
            ls.Add("- Battery: " + tidy(value(d, "Name")) + " (" + joined(", ", value(d, "EstimatedChargeRemaining").Length > 0 ? value(d, "EstimatedChargeRemaining") + "% charged" : "", value(d, "BatteryStatus") == "2" ? "on power" : value(d, "BatteryStatus") == "1" ? "on battery" : "") + ")");
        return clean(ls);
    }

    static List<string> network() {
        List<string> ls = new List<string>();
        foreach (NetworkInterface adapter in NetworkInterface.GetAllNetworkInterfaces()) {
            if (adapter.NetworkInterfaceType == NetworkInterfaceType.Loopback || adapter.NetworkInterfaceType == NetworkInterfaceType.Tunnel) continue;
            if (adapter.OperationalStatus != OperationalStatus.Up) continue;
            List<string> lsAddresses = new List<string>(), lsGateways = new List<string>(), lsDns = new List<string>();
            try {
                IPInterfaceProperties properties = adapter.GetIPProperties();
                foreach (UnicastIPAddressInformation address in properties.UnicastAddresses)
                    if (address.Address.AddressFamily == AddressFamily.InterNetwork) lsAddresses.Add(address.Address.ToString());
                foreach (GatewayIPAddressInformation gateway in properties.GatewayAddresses)
                    if (gateway.Address.AddressFamily == AddressFamily.InterNetwork) lsGateways.Add(gateway.Address.ToString());
                foreach (System.Net.IPAddress dns in properties.DnsAddresses)
                    if (dns.AddressFamily == AddressFamily.InterNetwork) lsDns.Add(dns.ToString());
            } catch (Exception) { }
            string sMac = string.Join("-", adapter.GetPhysicalAddress().GetAddressBytes().Select(b => b.ToString("X2")).ToArray());
            ls.Add("- " + adapter.Name + " (" + joined(", ", adapterKind(adapter.NetworkInterfaceType),
                adapter.Speed > 0 ? speedWords(adapter.Speed) : "",
                lsAddresses.Count > 0 ? "address " + string.Join(" and ", lsAddresses.ToArray()) : "",
                lsGateways.Count > 0 ? "gateway " + string.Join(" and ", lsGateways.ToArray()) : "",
                lsDns.Count > 0 ? "DNS " + string.Join(" and ", lsDns.ToArray()) : "",
                sMac.Length > 0 ? "hardware address " + sMac : "",
                tidy(adapter.Description)) + ")");
        }
        if (ls.Count == 0) ls.Add("- No network connection is up");
        return clean(ls);
    }

    static List<string> printers() {
        List<string> ls = new List<string>();
        foreach (Dictionary<string, string> d in query("root\\cimv2", "SELECT Name, Default, PortName FROM Win32_Printer", "Name", "Default", "PortName"))
            ls.Add("- " + value(d, "Name") + (value(d, "Default") == "True" ? " (default)" : ""));
        ls.Sort(StringComparer.OrdinalIgnoreCase);
        if (ls.Count == 0) ls.Add("- None");
        return ls;
    }

    // security: the antivirus programs Windows Security Center knows, and the installed updates (hotfixes), newest first.
    static List<string> security() {
        List<string> ls = new List<string>();
        foreach (Dictionary<string, string> d in query("root\\SecurityCenter2", "SELECT displayName, productState FROM AntiVirusProduct", "displayName", "productState")) {
            long iState;
            string sState = "";
            if (long.TryParse(value(d, "productState"), NumberStyles.Integer, CultureInfo.InvariantCulture, out iState))
                sState = joined(", ", ((iState >> 12) & 0xF) == 1 ? "on" : "off", ((iState >> 4) & 0xF) == 0 ? "up to date" : "out of date");
            ls.Add("- Antivirus: " + value(d, "displayName") + (sState.Length > 0 ? " (" + sState + ")" : ""));
        }
        string sUac = registryValue(Registry.LocalMachine, @"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System", "EnableLUA");
        if (sUac.Length > 0) ls.Add(item("User Account Control", sUac == "1" ? "on" : "off"));
        List<KeyValuePair<DateTime, string>> lFixes = new List<KeyValuePair<DateTime, string>>();
        foreach (Dictionary<string, string> d in query("root\\cimv2", "SELECT HotFixID, Description, InstalledOn FROM Win32_QuickFixEngineering", "HotFixID", "Description", "InstalledOn")) {
            DateTime dtOn;
            if (!DateTime.TryParse(value(d, "InstalledOn"), CultureInfo.InvariantCulture, DateTimeStyles.None, out dtOn)) dtOn = DateTime.MinValue;
            lFixes.Add(new KeyValuePair<DateTime, string>(dtOn, value(d, "HotFixID") + " (" + joined(", ", value(d, "Description"), dtOn == DateTime.MinValue ? "" : "installed " + dtOn.ToString("d MMMM yyyy", CultureInfo.InvariantCulture)) + ")"));
        }
        lFixes.Sort(delegate(KeyValuePair<DateTime, string> a, KeyValuePair<DateTime, string> b) { return b.Key.CompareTo(a.Key); });
        ls.Add(item("Installed updates", lFixes.Count == 1 ? "1 update" : lFixes.Count + " updates"));
        foreach (KeyValuePair<DateTime, string> pair in lFixes) ls.Add("- Update " + pair.Value);
        return clean(ls);
    }

    // software: every program in the Windows uninstall lists, as Settings shows them -- not KeyLine's Win32_Product.
    static List<string> software() {
        List<string> ls = new List<string>();
        Dictionary<string, string[]> dPrograms = installedPrograms();
        List<string> lsNames = new List<string>(dPrograms.Keys);
        lsNames.Sort(StringComparer.OrdinalIgnoreCase);
        ls.Add(item("Installed programs", lsNames.Count == 1 ? "1 program" : lsNames.Count + " programs"));
        foreach (string sKey in lsNames) {
            string[] a = dPrograms[sKey];
            ls.Add("- " + a[0] + (joined(", ", a[1].Length > 0 ? "version " + a[1] : "", a[2], a[3].Length > 0 ? "installed " + a[3] : "").Length > 0
                ? " (" + joined(", ", a[1].Length > 0 ? "version " + a[1] : "", a[2], a[3].Length > 0 ? "installed " + a[3] : "") + ")" : ""));
        }
        string sNet = dotNetFramework();
        if (sNet.Length > 0) ls.Add(item(".NET Framework", sNet));
        return clean(ls);
    }

    // startup: KeyLine's listStartupCommands -- each program Windows starts at sign-in, with where it is set.
    static List<string> startup() {
        List<string> ls = new List<string>();
        foreach (Dictionary<string, string> d in query("root\\cimv2", "SELECT Name, Command, Location FROM Win32_StartupCommand", "Name", "Command", "Location"))
            ls.Add("- " + value(d, "Name") + " (" + joined(", ", tidy(value(d, "Location")), value(d, "Command")) + ")");
        ls.Sort(StringComparer.OrdinalIgnoreCase);
        if (ls.Count == 0) ls.Add("- None");
        return ls;
    }

    static List<string> accounts() {
        List<string> ls = new List<string>();
        bool bAdmin = false;
        try { bAdmin = new WindowsPrincipal(WindowsIdentity.GetCurrent()).IsInRole(WindowsBuiltInRole.Administrator); } catch (Exception) { }
        ls.Add(item("Signed in", Environment.UserDomainName + "\\" + Environment.UserName + (bAdmin ? " (this program runs as administrator)" : "")));
        foreach (Dictionary<string, string> d in query("root\\cimv2", "SELECT Name, FullName, Disabled FROM Win32_UserAccount WHERE LocalAccount = TRUE", "Name", "FullName", "Disabled"))
            ls.Add("- " + value(d, "Name") + (joined(", ", value(d, "FullName"), value(d, "Disabled") == "True" ? "turned off" : "").Length > 0
                ? " (" + joined(", ", value(d, "FullName"), value(d, "Disabled") == "True" ? "turned off" : "") + ")" : ""));
        return clean(ls);
    }

    static List<string> windows() {
        List<string> ls = new List<string>();
        const string c_sKey = @"SOFTWARE\Microsoft\Windows NT\CurrentVersion";
        ls.Add(item("Edition", windowsName()));
        ls.Add(item("Version", registryValue(Registry.LocalMachine, c_sKey, "DisplayVersion")));
        string sBuild = registryValue(Registry.LocalMachine, c_sKey, "CurrentBuild"), sUbr = registryValue(Registry.LocalMachine, c_sKey, "UBR");
        ls.Add(item("Build", sBuild + (sUbr.Length > 0 ? "." + sUbr : "")));
        ls.Add(item("Kind", Environment.Is64BitOperatingSystem ? "64-bit" : "32-bit"));
        Dictionary<string, string> dOs = first("Win32_OperatingSystem", "InstallDate", "LastBootUpTime", "FreePhysicalMemory", "RegisteredUser");
        DateTime dtInstall = wmiDate(value(dOs, "InstallDate"));
        if (dtInstall != DateTime.MinValue) ls.Add(item("Installed", dtInstall.ToString("d MMMM yyyy", CultureInfo.InvariantCulture)));
        DateTime dtBoot = wmiDate(value(dOs, "LastBootUpTime"));
        if (dtBoot != DateTime.MinValue) ls.Add(item("Last started", dtBoot.ToString("d MMMM yyyy, h:mm tt", CultureInfo.InvariantCulture) + " (" + spanWords(DateTime.Now - dtBoot) + " ago)"));
        long iFreeKb;
        if (long.TryParse(value(dOs, "FreePhysicalMemory"), NumberStyles.Integer, CultureInfo.InvariantCulture, out iFreeKb))
            ls.Add(item("Memory free now", bytesWords((iFreeKb * 1024).ToString(CultureInfo.InvariantCulture))));
        ls.Add(item("Registered to", value(dOs, "RegisteredUser")));
        ls.Add(item("Language and region", CultureInfo.CurrentCulture.DisplayName));
        ls.Add(item("Time zone", TimeZoneInfo.Local.DisplayName));
        return clean(ls);
    }

    // ---- what the sections share -------------------------------------------------------------------------------------

    // windowsName: the edition, as Windows names it. Windows 11 still writes "Windows 10" in ProductName, so a build of
    // 22000 or later is named Windows 11.
    static string windowsName() {
        const string c_sKey = @"SOFTWARE\Microsoft\Windows NT\CurrentVersion";
        string sName = registryValue(Registry.LocalMachine, c_sKey, "ProductName");
        int iBuild;
        if (int.TryParse(registryValue(Registry.LocalMachine, c_sKey, "CurrentBuild"), out iBuild) && iBuild >= 22000) sName = sName.Replace("Windows 10", "Windows 11");
        return sName;
    }

    static List<string> screenReadersInstalled() {
        List<string> ls = new List<string>();
        foreach (string[] a in installedPrograms().Values) {
            if (!Regex.IsMatch(a[0], sScreenReaders, RegexOptions.IgnoreCase)) continue;
            string sLine = a[0] + (a[1].Length > 0 && a[0].IndexOf(a[1], StringComparison.OrdinalIgnoreCase) < 0 ? " " + a[1] : "");
            if (!ls.Contains(sLine)) ls.Add(sLine);
        }
        ls.Sort(StringComparer.OrdinalIgnoreCase);
        return ls;
    }

    // installedPrograms: {name and version: [name, version, publisher, install date]} from the uninstall lists, leaving
    // out system components and the updates Windows lists under a program.
    static Dictionary<string, string[]> dProgramsCache;
    static Dictionary<string, string[]> installedPrograms() {
        if (dProgramsCache != null) return dProgramsCache;
        Dictionary<string, string[]> d = new Dictionary<string, string[]>(StringComparer.OrdinalIgnoreCase);
        const string sUninstall = @"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall";
        List<RegistryKey> lRoots = new List<RegistryKey>();
        try { lRoots.Add(RegistryKey.OpenBaseKey(RegistryHive.LocalMachine, RegistryView.Registry64)); } catch (Exception) { }
        try { lRoots.Add(RegistryKey.OpenBaseKey(RegistryHive.LocalMachine, RegistryView.Registry32)); } catch (Exception) { }
        try { lRoots.Add(RegistryKey.OpenBaseKey(RegistryHive.CurrentUser, RegistryView.Default)); } catch (Exception) { }
        foreach (RegistryKey root in lRoots) {
            try {
                using (RegistryKey list = root.OpenSubKey(sUninstall)) {
                    if (list == null) continue;
                    foreach (string sSub in list.GetSubKeyNames()) {
                        try {
                            using (RegistryKey program = list.OpenSubKey(sSub)) {
                                if (program == null) continue;
                                string sName = Convert.ToString(program.GetValue("DisplayName", "")).Trim();
                                if (sName.Length == 0) continue;
                                if (Convert.ToString(program.GetValue("SystemComponent", "")) == "1") continue;
                                if (Convert.ToString(program.GetValue("ParentKeyName", "")).Length > 0) continue;
                                string sVersion = Convert.ToString(program.GetValue("DisplayVersion", "")).Trim();
                                string sPublisher = Convert.ToString(program.GetValue("Publisher", "")).Trim();
                                string sDate = Convert.ToString(program.GetValue("InstallDate", "")).Trim();
                                DateTime dtDate;
                                if (DateTime.TryParseExact(sDate, "yyyyMMdd", CultureInfo.InvariantCulture, DateTimeStyles.None, out dtDate)) sDate = dtDate.ToString("d MMMM yyyy", CultureInfo.InvariantCulture);
                                else sDate = "";
                                string sKey = sName + "|" + sVersion;
                                if (!d.ContainsKey(sKey)) d[sKey] = new string[] { sName, sVersion, sPublisher, sDate };
                            }
                        } catch (Exception) { }
                    }
                }
            } catch (Exception) { }
            finally { try { root.Dispose(); } catch (Exception) { } }
        }
        dProgramsCache = d;
        return d;
    }

    static string dotNetFramework() {
        int iRelease;
        if (!int.TryParse(registryValue(Registry.LocalMachine, @"SOFTWARE\Microsoft\NET Framework Setup\NDP\v4\Full", "Release"), out iRelease)) return "";
        if (iRelease >= 533320) return "4.8.1";
        if (iRelease >= 528040) return "4.8";
        if (iRelease >= 461808) return "4.7.2";
        if (iRelease >= 461308) return "4.7.1";
        if (iRelease >= 460798) return "4.7";
        return "4.6.2 or earlier";
    }

    // query: the rows of a WMI query, each property as text ("" when absent), through WbemScripting by late binding.
    public static List<Dictionary<string, string>> query(string sNamespace, string sQuery, params string[] asProperties) {
        List<Dictionary<string, string>> lRows = new List<Dictionary<string, string>>();
        object oLocator = null, oService = null, oItems = null;
        try {
            Type locatorType = Type.GetTypeFromProgID("WbemScripting.SWbemLocator");
            if (locatorType == null) return lRows;
            oLocator = Activator.CreateInstance(locatorType);
            oService = locatorType.InvokeMember("ConnectServer", BindingFlags.InvokeMethod, null, oLocator, new object[] { ".", sNamespace });
            oItems = oService.GetType().InvokeMember("ExecQuery", BindingFlags.InvokeMethod, null, oService, new object[] { sQuery });
            foreach (object oItem in (IEnumerable)oItems) {
                Dictionary<string, string> dRow = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
                foreach (string sProperty in asProperties) {
                    string sValue = "";
                    try {
                        object oValue = oItem.GetType().InvokeMember(sProperty, BindingFlags.GetProperty, null, oItem, null);
                        if (oValue != null && !(oValue is DBNull)) sValue = Convert.ToString(oValue, CultureInfo.InvariantCulture).Trim();
                    } catch (Exception) { }
                    dRow[sProperty] = sValue;
                }
                lRows.Add(dRow);
                try { Marshal.ReleaseComObject(oItem); } catch (Exception) { }
            }
        } catch (Exception oError) {
            Log.info("ComputerReport: " + sQuery + " in " + sNamespace + ": " + oError.Message);
        } finally {
            foreach (object o in new object[] { oItems, oService, oLocator }) { try { if (o != null) Marshal.ReleaseComObject(o); } catch (Exception) { } }
        }
        return lRows;
    }

    static Dictionary<string, string> first(string sClass, params string[] asProperties) {
        List<Dictionary<string, string>> lRows = query("root\\cimv2", "SELECT " + string.Join(", ", asProperties) + " FROM " + sClass, asProperties);
        return lRows.Count > 0 ? lRows[0] : new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
    }

    static string value(Dictionary<string, string> d, string sKey) {
        string s;
        return d != null && d.TryGetValue(sKey, out s) && s != null ? s : "";
    }

    static string registryValue(RegistryKey root, string sKey, string sName) {
        try {
            using (RegistryKey key = root.OpenSubKey(sKey)) {
                if (key == null) return "";
                object o = key.GetValue(sName);
                return o == null ? "" : Convert.ToString(o, CultureInfo.InvariantCulture).Trim();
            }
        } catch (Exception) { return ""; }
    }

    // item: "- Name: value", or "" when the value is empty, so an empty field does not earn a line.
    static string item(string sName, string sValue) {
        return string.IsNullOrEmpty(sValue) ? "" : "- " + sName + ": " + sValue;
    }

    static List<string> clean(List<string> ls) {
        return ls.Select(s => s != null && s.EndsWith(" ()") ? s.Substring(0, s.Length - 3) : s)
                 .Where(s => !string.IsNullOrEmpty(s) && s.Trim() != "-").ToList();
    }

    static string joined(string sGlue, params string[] asParts) {
        return string.Join(sGlue, asParts.Where(s => !string.IsNullOrEmpty(s)).ToArray());
    }

    // tidy: a maker's text without its padding, its trademark marks or a placeholder such as "To be filled by O.E.M.".
    static string tidy(string s) {
        s = Regex.Replace(s ?? "", @"\((R|TM|C)\)", "", RegexOptions.IgnoreCase);
        s = Regex.Replace(s, @"\s+", " ").Trim();
        if (Regex.IsMatch(s, @"^(to be filled by o\.?e\.?m\.?|default string|system serial number|none|0+)$", RegexOptions.IgnoreCase)) return "";
        return s;
    }

    static string countWords(string sCount, string sWord) {
        int i;
        if (!int.TryParse(sCount, out i) || i <= 0) return "";
        return i + " " + sWord + (i == 1 ? "" : "s");
    }

    static string bytesWords(string sBytes) {
        double n;
        if (!double.TryParse(sBytes, NumberStyles.Float, CultureInfo.InvariantCulture, out n) || n <= 0) return "";
        string[] asUnits = { "bytes", "KB", "MB", "GB", "TB" };
        int iUnit = 0;
        while (n >= 1024 && iUnit < asUnits.Length - 1) { n /= 1024; iUnit++; }
        return (iUnit == 0 ? n.ToString("0", CultureInfo.InvariantCulture) : n.ToString(n >= 100 ? "0" : "0.#", CultureInfo.InvariantCulture)) + " " + asUnits[iUnit];
    }

    static string mhzWords(string sMhz) {
        int i;
        if (!int.TryParse(sMhz, out i) || i <= 0) return "";
        return (i / 1000.0).ToString("0.0#", CultureInfo.InvariantCulture) + " GHz";
    }

    static string speedWords(long iBitsPerSecond) {
        if (iBitsPerSecond >= 1000000000) return (iBitsPerSecond / 1e9).ToString("0.#", CultureInfo.InvariantCulture) + " gigabits a second";
        return (iBitsPerSecond / 1e6).ToString("0", CultureInfo.InvariantCulture) + " megabits a second";
    }

    static string spanWords(TimeSpan span) {
        if (span.TotalDays >= 1) return countWords(((int)span.TotalDays).ToString(CultureInfo.InvariantCulture), "day") + (span.Hours > 0 ? ", " + countWords(span.Hours.ToString(CultureInfo.InvariantCulture), "hour") : "");
        if (span.TotalHours >= 1) return countWords(((int)span.TotalHours).ToString(CultureInfo.InvariantCulture), "hour");
        return countWords(Math.Max(1, (int)span.TotalMinutes).ToString(CultureInfo.InvariantCulture), "minute");
    }

    // wmiDate: a WMI date (20261218093000.000000-480), or DateTime.MinValue.
    static DateTime wmiDate(string s) {
        DateTime dt;
        if (s != null && s.Length >= 14 && DateTime.TryParseExact(s.Substring(0, 14), "yyyyMMddHHmmss", CultureInfo.InvariantCulture, DateTimeStyles.None, out dt)) return dt;
        return DateTime.MinValue;
    }

    static string driveType(DriveType type) {
        switch (type) {
            case DriveType.Removable: return "removable";
            case DriveType.Fixed: return "fixed";
            case DriveType.Network: return "network";
            case DriveType.CDRom: return "CD or DVD";
            case DriveType.Ram: return "RAM disk";
        }
        return "unknown kind";
    }

    static string adapterKind(NetworkInterfaceType type) {
        switch (type) {
            case NetworkInterfaceType.Wireless80211: return "Wi-Fi";
            case NetworkInterfaceType.Ethernet: return "Ethernet";
            case NetworkInterfaceType.Ppp: return "dial-up or VPN";
        }
        return type.ToString();
    }
}

}
