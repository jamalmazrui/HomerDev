; HomerSuite_setup.iss -- one installer for the apps of the Homer Suite: DbDo, EdSharp, FileDir and HomerView.
;
; WHAT IT IS (3 December 2026). Jamal asked for HomerSuite_setup.exe, with the same verbs as every Homer installer, its
; components being the suite's apps. It carries NO APP CODE: for each app it finds what is installed, asks GitHub for
; the app's newest release, and words a finish-page box Install, Update or Reinstall, exactly as an app's own installer
; words its components -- through the kit's HomerComponents.iss, the one copy of that logic. A box that is run
; downloads that app's own <App>_setup.exe from its latest release and runs it with /silent /default: the app's
; installer does all the installing, every default taken (its screen reader scripts and tools included), as Enter on
; every one of its screens would -- its Results box shown, and the app started when that box is closed (kit 1.377.0;
; until then /nolaunch kept every app from starting, and no app's Results box was shown). So the suite installer is never out of date with
; the apps: it installs whatever each app published last.
;
; WHERE IT LIVES. In the kit, not a repository of its own: the kit already names every Homer project in
; data\Projects.inix (suite=yes marks the suite), holds the installer logic every app includes, and builds it with the
; rest. scripts\suiteSetup writes the app list into work\HomerSuite\HomerSuite_apps*.iss from Projects.inix, compiles
; this script there, and publishes HomerSuite_setup.exe on the HomerDev repository's release tagged homersuite, a
; standing address that never becomes the kit's latest release:
;     https://github.com/JamalMazrui/HomerDev/releases/download/homersuite/HomerSuite_setup.exe
;
; NOTHING TO UNINSTALL. It installs no files of its own (CreateAppDir=no, Uninstallable=no); each app keeps its own
; uninstaller under Apps in Windows Settings. Its setup log is kept in %LOCALAPPDATA%\HomerSuite\logs.

#define AppName       "HomerSuite"
#define AppTitle      "Homer Suite"

#ifndef HomerDev
#define HomerDev SourcePath + ".."
#endif
#ifndef SuiteWork
#define SuiteWork HomerDev + "\work\HomerSuite"
#endif
; SuiteAppNames, "DbDo, EdSharp, FileDir and HomerView", from data\Projects.inix.
#include SuiteWork + "\HomerSuite_apps_define.iss"

#define VerFile FileOpen(HomerDev + "\version.txt")
#define AppVersion Trim(FileRead(VerFile))
#expr FileClose(VerFile)
#undef VerFile

#define AppPublisher  "Jamal Mazrui"
#define AppUrl        "https://JamalMazrui.github.io/HomerSuite/"
#define AppCopyright  "Copyright (c) 2026 Jamal Mazrui. MIT License."

[Setup]
AppId=HomerSuite
; AppName is HomerSuite, one word, so the setup log goes to %LOCALAPPDATA%\HomerSuite\logs as every Homer
; installer's goes to its app's folder; the title the person hears is Homer Suite.
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppTitle} {#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppUrl}
AppSupportURL={#AppUrl}
AppCopyright={#AppCopyright}
VersionInfoVersion={#AppVersion}
VersionInfoTextVersion={#AppVersion}
VersionInfoProductVersion={#AppVersion}
VersionInfoProductTextVersion={#AppVersion}
VersionInfoCompany={#AppPublisher}
VersionInfoCopyright={#AppCopyright}
VersionInfoDescription={#AppTitle} Setup
CreateAppDir=no
Uninstallable=no
DisableProgramGroupPage=yes
DisableReadyPage=yes
SetupLogging=yes
OutputDir={#SuiteWork}
OutputBaseFilename={#AppName}_setup
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
MinVersion=10.0
SetupIconFile={#HomerDev}\HomerDev.ico
PrivilegesRequired=admin
UsedUserAreasWarning=no
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
WelcomeLabel1=Install, update or reinstall the Homer Suite
WelcomeLabel2=This will look at the Homer Suite apps on your computer -- {#SuiteAppNames} -- and offer to install each one that is missing and update each one that is older than its newest release. Each app is installed by its own newest setup program, downloaded from GitHub, with every default taken.%n%nThe apps are licensed under the MIT License: free to use, copy, modify, and distribute; provided "as is" with no warranty.
FinishedHeadingLabel=Choose the apps to install or update
FinishedLabelNoIcons=Each marked box runs that app's own setup program, one after another; a progress window shows each. Install and Update are marked; Reinstall is not.
FinishedLabel=Each marked box runs that app's own setup program, one after another; a progress window shows each. Install and Update are marked; Reinstall is not.

[Run]
; THE FINISH PAGE, in the Homer order (help\FinishPage.md): every Install box, marked, then every Update box, marked,
; then every Reinstall box, unmarked, each group in alphabetical order. The entries are written by scripts\suiteSetup
; from data\Projects.inix, three per app, and Check: shows the one that fits.
#include SuiteWork + "\HomerSuite_apps_run.iss"

[Code]
#include HomerDev + "\Templates\HomerComponents.iss"

var
  sActions: String;

procedure addAction(sText: String);
begin
  if sText = '' then exit;
  if sActions <> '' then sActions := sActions + #13#10;
  sActions := sActions + '  ' + sText;
end;

//  THE APPS, written by scripts\suiteSetup from data\Projects.inix: a variable for each, registerApps, the label and
//  the three verbs of each, and reportApps, which adds each marked app's outcome to the Results box.
#include SuiteWork + "\HomerSuite_apps_code.iss"

function InitializeSetup(): Boolean;
begin
  //  setup.exe /verysilent /default: every default taken, no screens, as in every Homer installer.
  if homerStartForDefaults() then begin Result := False; exit; end;
  registerApps();
  Result := True;
end;

//  fetchSetup: before an app's box runs, download that app's own newest setup program into the temporary folder,
//  where its [Run] entry finds it. A download that fails is logged; the entry then finds no file and Inno says so.
procedure fetchSetup(sApp, sRepo: String);
var
  sUrl: String;
begin
  sUrl := 'https://github.com/' + sRepo + '/releases/latest/download/' + sApp + '_setup.exe';
  homerSay('Downloading ' + sApp, True);
  Log('Downloading ' + sUrl);
  try
    DownloadTemporaryFile(sUrl, sApp + '_setup.exe', '', nil);
    Log('Downloaded ' + sApp + '_setup.exe');
  except
    Log('The download of ' + sUrl + ' failed: ' + GetExceptionMessage());
  end;
  homerSay('Installing ' + sApp, True);
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if CurPageID = wpFinished then homerNoteTicked();
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  sBody: String;
begin
  if CurStep = ssPostInstall then homerProbeAll(False);
  if CurStep = ssDone then
  begin
    reportApps();
    if sActions = '' then sBody := 'Nothing was installed or updated.'
    else sBody := 'The Homer Suite apps:' + #13#10 + #13#10 + sActions;
    sBody := sBody + #13#10 + #13#10 + 'Each app keeps its own setup log in its folder under '
           + ExpandConstant('{localappdata}') + '.';
    homerResultsBox(sBody);
  end;
end;
