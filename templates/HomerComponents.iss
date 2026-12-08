// HomerComponents.iss -- shared component detection for Homer installers.
//
//   #include "C:\HomerDev\Inno\HomerComponents.iss"
//
// A FAITHFUL PORT OF WHAT ALREADY WORKS. EdSharp and FileDir have got this
// right for months; HomerScribe kept getting it wrong because I wrote my own
// instead of reading theirs. Three things I was missing, and each one caused a
// component he already had to be offered as "Install":
//
//   1. SEVERAL WINGET IDS PER COMPONENT. A tool can register under more than
//      one id -- Node from the plain download is OpenJS.NodeJS, from winget it
//      is OpenJS.NodeJS.LTS -- so every id is tried before giving up.
//   2. ASK THE EXECUTABLE ITSELF. A tool installed by its own installer, or by
//      an MSI, is invisible to `winget list`. `<exe> --version` still answers,
//      and an install winget does not know about is still an install.
//   3. THE REMOTE VERSION EVEN WHEN NOTHING IS INSTALLED. `winget show` gives
//      the latest version, so "Install X 1.8.4" carries a number in parallel
//      with "Update X from 1.8.2 to 1.8.4".
//
// THE TABLE. An app registers each component once, in InitializeWizard, and
// quotes the returned index in its Check: and {code:} expressions. Nothing
// about a component is written twice.
//
// THE THREE STATES, and what each means for the finish page:
//   0 absent    "Install X <latest>"                MARKED
//   1 outdated  "Update X from <old> to <new>"      MARKED
//   2 current   "Reinstall X <version>"             unmarked
//
// Pressing Enter therefore installs everything missing and updates everything
// stale, and reinstalls nothing already current.

// NO [Code] LINE HERE. This file is #included FROM INSIDE the app's own [Code]
// section, so declaring one of its own started a second section: everything
// after the include reverted to [Setup], and the app's real [Code] section
// later in the file replaced these functions rather than adding to them. The
// compiler then reported "Unknown identifier 'homerAdd'" while the definitions
// sat right there in the log, included and read.

type
  THomerComponent = record
    sName:    String;   (* shown to a person: "Whisper" *)
    sIdList:  String;   (* winget ids, semicolon separated; may be empty *)
    sExe:     String;   (* an executable that answers --version *)
    sFile:    String;   (* a path that proves it, Inno constants allowed *)
    sUse:     String;   (* three or four words: "transcribes speech" *)
    sRegKey:  String;   (* uninstall key name, e.g. "Ollama"; "" if none *)
    iState:   Integer;
    sLocal:   String;
    sRemote:  String;
    bKnown:   Boolean;
    (* the same three, probed again after the finish-page scripts have run *)
    iStateAfter: Integer;
    sLocalAfter: String;
    bKnownAfter: Boolean;
  end;

var
  gHomer: array of THomerComponent;
  (* captions of the finish-page boxes that were marked when Finish was
     pressed, one per line -- see homerNoteTicked *)
  gHomerTicked: String;

(* SPOKEN STATUS WHILE SETUP LOOKS AROUND (3 November 2026). The finish page
   asks each component what is installed the first time it is shown, and each
   question is a winget call, a version check or a screen reader probe -- about
   thirty seconds on Jamal's machine on 3 November, with nothing said between
   the last file copied and the page with the Install button. homerSay speaks a
   short status through JAWS, by its own COM interface, and when JAWS is not
   there through the Windows voice, which every machine has; NVDA's controller
   library is 64-bit and cannot load into Setup, which is a 32-bit program. A
   status is said at most every four seconds, so a quick run says little and a
   slow one keeps saying where it is. The setup log has every status too. *)
var
  gHomerConfirming: Boolean;   (* True while homerStateAfter probes: says Confirming, not Checking *)
  gHomerAsUserDone: Boolean;   (* True once the requests to run as the signed-in user have been run *)
  gHomerSaidAt: Cardinal;
  gHomerVoice: Variant;
  gHomerVoiceTried: Boolean;
  gHomerJawsApi: Variant;
  gHomerJawsTried: Boolean;

(* Inno has no GetTickCount of its own -- 1.108.0 called one, and every installer stopped compiling with
   "Unknown identifier 'GetTickCount'" -- so it is taken from Windows itself. *)
function homerTickCount: Cardinal; external 'GetTickCount@kernel32.dll stdcall';

(* WHO IS WATCHING (kit 1.377.0). These three come before homerSay, which asks homerResultsShown whether anyone is
   there to hear it; homerDefaults is described with the defaults switch, below. *)
function homerDefaults(): Boolean;
var
  i: Integer;
  sArg: String;
begin
  Result := False;
  for i := 1 to ParamCount do
  begin
    sArg := Uppercase(Trim(ParamStr(i)));
    while (Length(sArg) > 0) and ((sArg[1] = '/') or (sArg[1] = '-')) do sArg := Copy(sArg, 2, Length(sArg) - 1);
    if (sArg = 'D') or (sArg = 'DEFAULT') or (sArg = 'DEFAULTS') then Result := True;
  end;
end;

function homerVerySilent(): Boolean;
(* /VERYSILENT on the command line, in any case and with any leading slashes or hyphens: no window at all, so nobody is
   there to read a box. *)
var
  i: Integer;
  sArg: String;
begin
  Result := False;
  for i := 1 to ParamCount do
  begin
    sArg := Uppercase(Trim(ParamStr(i)));
    while (Length(sArg) > 0) and ((sArg[1] = '/') or (sArg[1] = '-')) do sArg := Copy(sArg, 2, Length(sArg) - 1);
    if sArg = 'VERYSILENT' then Result := True;
  end;
end;

function homerResultsShown(): Boolean;
(* THE RESULTS BOX IN A /DEFAULT RUN (kit 1.377.0, 4 December 2026). Jamal asked that /default behave as pressing Enter
   on every screen does: the default boxes run, the Results box is shown, and when it is closed the program starts.
   Until now a silent run never showed the box (kit 1.72.12), since a /VERYSILENT install had stopped on it waiting
   for an OK nobody could see -- so /default, which runs silently, took the box as read, and the Homer Suite's
   installer, which runs each app's setup with /silent /default, showed no app's results. Now the box shows in a
   silent run that says /default, unless it also says /VERYSILENT: /SILENT shows a progress window, so a person is
   watching, while /VERYSILENT shows nothing and still writes the box to the log alone. Each installer's Results
   summary asks this, in place of WizardSilent, and the launch that follows the box comes with it. Elevate Version
   (F11) starts setup with no switches, so it is unchanged.
   ROLLBACK: return not WizardSilent. *)
begin
  Result := (not WizardSilent) or (homerDefaults() and not homerVerySilent());
end;

procedure homerSay(sText: String; bAlways: Boolean);
var
  iNow: Cardinal;
begin
  Log('Status: ' + sText);
  (* SPOKEN IN A WATCHED SILENT RUN TOO (kit 1.377.0, 4 December 2026). The Homer Suite installer runs each app's setup
     with /silent /default, and Jamal heard long silent pauses while an app installed: this returned at once in any
     silent run. Now it speaks whenever a person is watching -- with screens, or /silent /default -- and stays quiet
     only in a plain silent run or under /verysilent. *)
  if not homerResultsShown() then exit;
  iNow := homerTickCount();
  if (not bAlways) and (gHomerSaidAt <> 0) and (iNow - gHomerSaidAt < 4000) then exit;
  gHomerSaidAt := iNow;
  if not gHomerJawsTried then
  begin
    gHomerJawsTried := True;
    try
      if FindWindowByClassName('JFWUI2') <> 0 then gHomerJawsApi := CreateOleObject('FreedomSci.JawsApi');
    except
      Log('Status: JAWS could not be reached for speech: ' + GetExceptionMessage());
    end;
  end;
  try
    if not VarIsEmpty(gHomerJawsApi) then
    begin
      gHomerJawsApi.SayString(sText, False);
      exit;
    end;
  except
    Log('Status: JAWS would not speak: ' + GetExceptionMessage());
  end;
  if not gHomerVoiceTried then
  begin
    gHomerVoiceTried := True;
    try
      gHomerVoice := CreateOleObject('SAPI.SpVoice');
    except
      Log('Status: the Windows voice could not be reached: ' + GetExceptionMessage());
    end;
  end;
  try
    (* 1 = speak without waiting, so Setup does not pause for the voice *)
    if not VarIsEmpty(gHomerVoice) then gHomerVoice.Speak(sText, 1);
  except
    Log('Status: the Windows voice would not speak: ' + GetExceptionMessage());
  end;
end;

function homerProbeLines(sCommand: String; var lsLines: TArrayOfString): Boolean;
var
  sTemp: String;
  iCode: Integer;
begin
  Result := False;
  sTemp := ExpandConstant('{tmp}\homerProbe.txt');
  if not Exec(ExpandConstant('{cmd}'), '/c ' + sCommand + ' > "' + sTemp + '" 2>&1',
              '', SW_HIDE, ewWaitUntilTerminated, iCode) then exit;
  Result := LoadStringsFromFile(sTemp, lsLines);
  DeleteFile(sTemp);
end;

(* A PYTHON PACKAGE AS A COMPONENT (3 November 2026). An id written pip:<package> is read with
   "python -m pip index versions <package>", whose INSTALLED and LATEST lines give both versions; no
   INSTALLED line means not installed. HomerDev's PDF tools were registered under winget's Python 3.13,
   so Setup compared Python's own versions -- "3.13.15 found, 3.13.17 available" -- and offered an Update
   after every install, though installPdfTools updates pymupdf4llm, never Python. *)
function homerPipInfo(sPackage: String; var sInstalled, sAvailable: String): Boolean;
var
  lsLines: TArrayOfString;
  i: Integer;
  sLine: String;
begin
  Result := False; sInstalled := ''; sAvailable := '';
  if not homerProbeLines('python -m pip index versions ' + sPackage + ' --disable-pip-version-check', lsLines) then exit;
  for i := 0 to GetArrayLength(lsLines) - 1 do
  begin
    sLine := Trim(lsLines[i]);
    if Pos('INSTALLED:', Uppercase(sLine)) = 1 then sInstalled := Trim(Copy(sLine, 11, 100));
    if Pos('LATEST:', Uppercase(sLine)) = 1 then sAvailable := Trim(Copy(sLine, 8, 100));
  end;
  Log('pip ' + sPackage + ': installed ' + sInstalled + ', latest ' + sAvailable);
  Result := sInstalled <> '';
end;

function homerWingetInfo(sId: String; var sInstalled, sAvailable: String): Boolean;
(* True when winget lists the package. Columns are located from the header row,
   because package names contain spaces. *)
var
  lsLines: TArrayOfString;
  i, iVer, iAvail, iSrc: Integer;
  sLine: String;
begin
  Result := False; sInstalled := ''; sAvailable := '';
  iVer := 0; iAvail := 0; iSrc := 0;
  if sId = '' then exit;
  if not homerProbeLines('winget list --id ' + sId + ' --exact --disable-interactivity',
                         lsLines) then exit;
  for i := 0 to GetArrayLength(lsLines) - 1 do
  begin
    sLine := lsLines[i];
    if (iVer = 0) and (Pos('Name', sLine) > 0) and (Pos('Version', sLine) > 0) then
    begin
      iVer := Pos('Version', sLine);
      iAvail := Pos('Available', sLine);
      iSrc := Pos('Source', sLine);
      continue;
    end;
    if (iVer > 0) and (Pos(sId, sLine) > 0) then
    begin
      Result := True;
      if iAvail > 0 then
      begin
        sInstalled := Trim(Copy(sLine, iVer, iAvail - iVer));
        if iSrc > iAvail then sAvailable := Trim(Copy(sLine, iAvail, iSrc - iAvail))
        else sAvailable := Trim(Copy(sLine, iAvail, 200));
      end
      else if iSrc > iVer then sInstalled := Trim(Copy(sLine, iVer, iSrc - iVer))
      else sInstalled := Trim(Copy(sLine, iVer, 200));
      exit;
    end;
  end;
end;

function homerWingetLatest(sId: String): String;
(* The newest version winget offers, installed or not, so an Install label can
   carry a number as an Update label does. *)
var
  lsLines: TArrayOfString;
  i: Integer;
  sLine: String;
begin
  Result := '';
  if sId = '' then exit;
  if not homerProbeLines('winget show --id ' + sId + ' --exact --disable-interactivity',
                         lsLines) then exit;
  for i := 0 to GetArrayLength(lsLines) - 1 do
  begin
    sLine := Trim(lsLines[i]);
    if Pos('Version:', sLine) = 1 then
    begin
      Result := Trim(Copy(sLine, 9, 100));
      exit;
    end;
  end;
end;

(* THE NEWEST VERSION, WHEREVER IT IS PUBLISHED (6 November 2026). Ace by DAISY, Axe.Windows, EPUBCheck and Whisper
   were offered as Reinstall only because "no newer version could be looked up": none is in winget. An id written
   github:owner/repository is read from that project's latest release tag, through GitHub's public API, and one
   written npm:package from npm; any other id is winget's, as before. A lookup that fails -- offline, say -- answers
   nothing, and the component is offered as Reinstall, as it was. *)
function homerFirstLine(var lsLines: TArrayOfString): String;
var
  i: Integer;
begin
  Result := '';
  for i := 0 to GetArrayLength(lsLines) - 1 do
    if Trim(lsLines[i]) <> '' then
    begin
      Result := Trim(lsLines[i]);
      exit;
    end;
end;

function homerLatestOf(sId: String): String;
var
  lsLines: TArrayOfString;
begin
  Result := '';
  if Pos('github:', sId) = 1 then
  begin
    if homerProbeLines('powershell -NoProfile -Command "try { (Invoke-RestMethod -Uri https://api.github.com/repos/'
        + Copy(sId, 8, Length(sId)) + '/releases/latest -TimeoutSec 20 -Headers @{''User-Agent''=''HomerDev''}).tag_name } catch { }"', lsLines) then
      Result := homerFirstLine(lsLines);
  end
  else if Pos('npm:', sId) = 1 then
  begin
    if homerProbeLines('npm view ' + Copy(sId, 5, Length(sId)) + ' version', lsLines) then
      Result := homerFirstLine(lsLines);
  end
  else
    Result := homerWingetLatest(sId);
  Log('Newest of ' + sId + ': ' + Result);
end;

function homerExeVersion(sExe: String): String;
(* What the tool says about itself. This is what catches an install winget has
   never heard of -- and it is the check HomerScribe was missing when it kept
   offering to install things he already had. *)
var
  lsLines: TArrayOfString;
  i: Integer;
begin
  Result := '';
  if sExe = '' then exit;
  if not homerProbeLines(sExe + ' --version', lsLines) then exit;
  for i := 0 to GetArrayLength(lsLines) - 1 do
    if Trim(lsLines[i]) <> '' then
    begin
      Result := Trim(lsLines[i]);
      exit;
    end;
end;

// ---- versions read from a program found by its file (15 October 2026) ------
// winget lists only what it installed. DbDo 1.0.287 found mpv by its file under
// Program Files, which winget had not installed, and stopped there: its log said
// "its version could not be read", and the box could only ever say Reinstall.
// These three ask the program itself and compare the answer with the newest
// release winget offers, so a stale copy is offered as Update.

function homerVersionIn(sText: String): String;
(* The first version number in a line: digits joined by dots, with at least one
   dot. "mpv v0.40.0-dirty Copyright 2000-2025" gives 0.40.0. Empty if none. *)
var
  bDot: Boolean;
  i, iLength, iStart: Integer;
begin
  Result := '';
  iLength := Length(sText);
  i := 1;
  while i <= iLength do
  begin
    if (sText[i] >= '0') and (sText[i] <= '9') then
    begin
      iStart := i;
      bDot := False;
      while i <= iLength do
      begin
        if (sText[i] >= '0') and (sText[i] <= '9') then
          i := i + 1
        else if (sText[i] = '.') and (i < iLength) then
        begin
          if (sText[i + 1] >= '0') and (sText[i + 1] <= '9') then
          begin
            bDot := True;
            i := i + 1;
          end
          else break;
        end
        else break;
      end;
      if bDot then
      begin
        Result := Copy(sText, iStart, i - iStart);
        exit;
      end;
    end
    else i := i + 1;
  end;
end;

function homerVersionPart(var sRest: String): Integer;
(* The next dot-separated number, taken off the front of sRest; -1 when none is left. *)
var
  iDot: Integer;
begin
  Result := -1;
  if sRest = '' then exit;
  iDot := Pos('.', sRest);
  if iDot = 0 then
  begin
    Result := StrToIntDef(sRest, 0);
    sRest := '';
  end
  else
  begin
    Result := StrToIntDef(Copy(sRest, 1, iDot - 1), 0);
    sRest := Copy(sRest, iDot + 1, 100);
  end;
end;

function homerVersionOrder(sOne, sTwo: String): Integer;
(* -1 when sOne is older than sTwo, 0 the same, 1 newer; 2 when they cannot be
   compared -- either is empty, or one is a dated build (a first number of 1000
   or more) and the other a numbered release -- so no box gets its verb on a guess. *)
var
  iOne, iTwo: Integer;
begin
  Result := 2;
  if (sOne = '') or (sTwo = '') then exit;
  iOne := homerVersionPart(sOne);
  iTwo := homerVersionPart(sTwo);
  if (iOne >= 1000) <> (iTwo >= 1000) then exit;
  while True do
  begin
    if iOne < iTwo then begin Result := -1; exit; end;
    if iOne > iTwo then begin Result := 1; exit; end;
    if (sOne = '') and (sTwo = '') then begin Result := 0; exit; end;
    iOne := homerVersionPart(sOne);
    iTwo := homerVersionPart(sTwo);
    if iOne < 0 then iOne := 0;
    if iTwo < 0 then iTwo := 0;
  end;
end;

function homerFileVersion(sPath: String): String;
(* The version a program at a full path gives for --version, as a number. TWO
   PAIRS OF QUOTES: cmd /c strips the outermost pair, which leaves the quoted
   Program Files path whole. *)
var
  lsLines: TArrayOfString;
  i, iCode: Integer;
  sTemp: String;
begin
  Result := '';
  if (sPath = '') or (not FileExists(sPath)) then exit;
  // A VERSION.TXT BESIDE THE FILE ANSWERS FIRST (kit 1.78.2). EPUBCheck is a .jar with no --version an
  // installer can run, so its version was never known ("its version could not be read" at every install).
  // Its install script writes version.txt beside the jar; any component whose script does the same is read
  // the same way. Only a program, .exe or .cmd, is asked for --version.
  sTemp := ExtractFilePath(sPath) + 'version.txt';
  if FileExists(sTemp) and LoadStringsFromFile(sTemp, lsLines) then
    for i := 0 to GetArrayLength(lsLines) - 1 do
      if homerVersionIn(lsLines[i]) <> '' then
      begin
        Result := homerVersionIn(lsLines[i]);
        exit;
      end;
  if (CompareText(ExtractFileExt(sPath), '.exe') <> 0) and (CompareText(ExtractFileExt(sPath), '.cmd') <> 0) then exit;
  sTemp := ExpandConstant('{tmp}\homerVersion.txt');
  if not Exec(ExpandConstant('{cmd}'), '/c ""' + sPath + '" --version > "' + sTemp + '" 2>&1"',
              '', SW_HIDE, ewWaitUntilTerminated, iCode) then exit;
  if LoadStringsFromFile(sTemp, lsLines) then
    for i := 0 to GetArrayLength(lsLines) - 1 do
      if homerVersionIn(lsLines[i]) <> '' then
      begin
        Result := homerVersionIn(lsLines[i]);
        break;
      end;
  DeleteFile(sTemp);
end;

function homerAdd(sName, sIdList, sExe, sFile, sUse, sRegKey: String): Integer;
(* Register one component and get its index back. Call these from
   InitializeWizard, in any order -- homerOrder sorts them for display. *)
var
  iAt: Integer;
begin
  iAt := GetArrayLength(gHomer);
  SetArrayLength(gHomer, iAt + 1);
  gHomer[iAt].sName := sName;
  gHomer[iAt].sIdList := sIdList;
  gHomer[iAt].sExe := sExe;
  gHomer[iAt].sFile := sFile;
  gHomer[iAt].sUse := sUse;
  gHomer[iAt].sRegKey := sRegKey;
  gHomer[iAt].bKnown := False;
  Result := iAt;
end;

function homerNextId(var sRest: String): String;
(* Pull the next semicolon-separated id off the list. *)
var
  iSplit: Integer;
begin
  iSplit := Pos(';', sRest);
  if iSplit > 0 then
  begin
    Result := Copy(sRest, 1, iSplit - 1);
    sRest := Copy(sRest, iSplit + 1, 500);
  end
  else
  begin
    Result := sRest;
    sRest := '';
  end;
end;

function homerAppVersion(sName: String): String;
(* A HOMER APP'S INSTALLED VERSION, BY ITS NAME (kit 1.370.0, 3 December 2026), for HomerSuite_setup.exe, whose
   components are the suite's apps. Every Homer installer writes its app's uninstall key with DisplayName "<App>
   <version>" and DisplayVersion, under an AppId that differs by app; so the uninstall keys are read -- the 64-bit
   view, the 32-bit view and the user's own -- and the first whose DisplayName is the name, or the name then a space,
   gives its DisplayVersion. '' when the app is not installed. A component asks for this with sRegKey 'app:<App>'. *)
var
  aRoots: array[0..2] of Integer;
  aKeys: TArrayOfString;
  i, j: Integer;
  sBase, sDisplay, sFound: String;
begin
  Result := '';
  aRoots[0] := HKLM64; aRoots[1] := HKLM32; aRoots[2] := HKCU;
  sBase := 'Software\Microsoft\Windows\CurrentVersion\Uninstall';
  for i := 0 to 2 do
  begin
    if (i = 0) and not IsWin64 then continue;
    if not RegGetSubkeyNames(aRoots[i], sBase, aKeys) then continue;
    for j := 0 to GetArrayLength(aKeys) - 1 do
      if RegQueryStringValue(aRoots[i], sBase + '\' + aKeys[j], 'DisplayName', sDisplay) then
        if (CompareText(sDisplay, sName) = 0) or (CompareText(Copy(sDisplay, 1, Length(sName) + 1), sName + ' ') = 0) then
          if RegQueryStringValue(aRoots[i], sBase + '\' + aKeys[j], 'DisplayVersion', sFound) and (sFound <> '') then
          begin
            Result := sFound;
            Log('App ' + sName + ': ' + sFound + ' found in the uninstall key ' + aKeys[j]);
            exit;
          end;
  end;
end;

function homerAppExe(sName: String): String;
(* A HOMER APP'S PROGRAM, BY ITS NAME (kit 1.378.0, 4 December 2026), for HomerSuite_setup.exe, which starts each app
   itself once that app's setup has finished. Read as homerAppVersion reads the version: the uninstall key whose
   DisplayName is the name, or the name then a space, gives DisplayIcon, which every Homer installer sets to its
   program (UninstallDisplayIcon). Quotes and an icon index such as ",0" are set aside. '' when it is not found. *)
var
  aRoots: array[0..2] of Integer;
  aKeys: TArrayOfString;
  i, j, iComma: Integer;
  sBase, sDisplay, sFound: String;
begin
  Result := '';
  aRoots[0] := HKLM64; aRoots[1] := HKLM32; aRoots[2] := HKCU;
  sBase := 'Software\Microsoft\Windows\CurrentVersion\Uninstall';
  for i := 0 to 2 do
  begin
    if (i = 0) and not IsWin64 then continue;
    if not RegGetSubkeyNames(aRoots[i], sBase, aKeys) then continue;
    for j := 0 to GetArrayLength(aKeys) - 1 do
      if RegQueryStringValue(aRoots[i], sBase + '\' + aKeys[j], 'DisplayName', sDisplay) then
        if (CompareText(sDisplay, sName) = 0) or (CompareText(Copy(sDisplay, 1, Length(sName) + 1), sName + ' ') = 0) then
          if RegQueryStringValue(aRoots[i], sBase + '\' + aKeys[j], 'DisplayIcon', sFound) and (sFound <> '') then
          begin
            sFound := Trim(sFound);
            iComma := Pos('.exe,', Lowercase(sFound));
            if iComma > 0 then sFound := Copy(sFound, 1, iComma + 3);
            StringChangeEx(sFound, '"', '', True);
            Result := Trim(sFound);
            Log('App ' + sName + ': its program is ' + Result);
            exit;
          end;
  end;
end;

function homerState(iAt: Integer): Integer;
(* 0 absent, 1 outdated, 2 current. Worked out once and remembered, because
   winget is slow enough that asking repeatedly shows as a pause.

   The order matters: every winget id first, then the FILE, then the EXE. A
   file that exists cannot lie; winget can be absent, slow or refused. *)
var
  iOrder: Integer;
  sAvailable, sId, sInstalled, sRest, sVersion: String;
begin
  Result := 0;
  if (iAt < 0) or (iAt >= GetArrayLength(gHomer)) then exit;
  if gHomer[iAt].bKnown then
  begin
    Result := gHomer[iAt].iState;
    exit;
  end;

  if gHomerConfirming then homerSay('Confirming ' + gHomer[iAt].sName, False)
  else homerSay('Checking ' + gHomer[iAt].sName, False);
  sRest := gHomer[iAt].sIdList;
  while (Result = 0) and (sRest <> '') do
  begin
    sId := homerNextId(sRest);
    if Pos('pip:', sId) = 1 then
    begin
      if homerPipInfo(Copy(sId, 5, Length(sId)), sInstalled, sAvailable) then
      begin
        gHomer[iAt].sLocal := sInstalled;
        gHomer[iAt].sRemote := sAvailable;
        if (sAvailable <> '') and (homerVersionOrder(sInstalled, sAvailable) < 0) then Result := 1 else Result := 2;
      end;
    end
    else if (Pos('github:', sId) <> 1) and (Pos('npm:', sId) <> 1) and homerWingetInfo(sId, sInstalled, sAvailable) then
    begin
      gHomer[iAt].sLocal := sInstalled;
      gHomer[iAt].sRemote := sAvailable;
      if sAvailable <> '' then Result := 1
      else
      begin
        Result := 2;
        // WINGET'S SILENCE IS AN ANSWER (kit 1.77.7, from Jamal's setup logs of 19 October
        // 2026). winget list fills its Available column only when an upgrade exists, so a
        // package it lists with nothing there is the newest winget knows. That is a real
        // comparison; 17 of 19 components were logged "no newer version could be looked up"
        // when each was in fact current, as ImageMagick showed: Update on 18 October, then this.
        gHomer[iAt].sRemote := sInstalled;
      end;
    end;
  end;

  (* Installed outside winget's knowledge still counts as installed: offer a
     reinstall, not a second copy. *)
  if (Result = 0) and (gHomer[iAt].sFile <> '')
     and FileExists(ExpandConstant(gHomer[iAt].sFile)) then Result := 2;

  // THE REGISTRY, which DbDo checked and I had dropped. The installer runs
  // ELEVATED, and in that context winget is often not reachable at all and a
  // per-user tool like Ollama is not on the PATH -- so the two probes above
  // can both come back empty for something plainly installed. The uninstall
  // key is written by the component's own installer and is readable from
  // anywhere. This is what stopped Ollama being offered as "Install" on a
  // machine that runs it every day.
  // A HOMER APP, FOUND BY NAME (kit 1.370.0): sRegKey 'app:<App>' reads the version its own installer recorded, and
  // compares it with the app's newest release, so the suite installer words each app Install, Update or Reinstall.
  if (Result = 0) and (Pos('app:', gHomer[iAt].sRegKey) = 1) then
  begin
    sVersion := homerAppVersion(Copy(gHomer[iAt].sRegKey, 5, Length(gHomer[iAt].sRegKey)));
    if sVersion <> '' then
    begin
      gHomer[iAt].sLocal := sVersion;
      Result := 2;
      sRest := gHomer[iAt].sIdList;
      if sRest <> '' then gHomer[iAt].sRemote := homerVersionIn(homerLatestOf(homerNextId(sRest)));
      if homerVersionOrder(gHomer[iAt].sLocal, gHomer[iAt].sRemote) = -1 then Result := 1;
    end;
  end;
  if (Result = 0) and (gHomer[iAt].sRegKey <> '') and (Pos('app:', gHomer[iAt].sRegKey) <> 1) then
  begin
    if RegKeyExists(HKEY_LOCAL_MACHINE,
         'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + gHomer[iAt].sRegKey)
    or RegKeyExists(HKEY_CURRENT_USER,
         'Software\Microsoft\Windows\CurrentVersion\Uninstall\' + gHomer[iAt].sRegKey)
    or RegKeyExists(HKEY_LOCAL_MACHINE,
         'Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\' + gHomer[iAt].sRegKey)
    then Result := 2;
  end;
  if Result = 0 then
  begin
    sVersion := homerExeVersion(gHomer[iAt].sExe);
    if sVersion <> '' then
    begin
      gHomer[iAt].sLocal := sVersion;
      Result := 2;
    end;
  end;

  // FOUND OUTSIDE WINGET, ITS VERSION IS STILL READ (15 October 2026): the program
  // found is asked, by its file when there is one, and compared with the newest
  // release winget offers; older is Update, marked. Two numbers that cannot be
  // compared stay Reinstall, and the log says so. installCommon's wingetUpgrade
  // installs the newest release when winget knows no installed copy.
  if (Result = 2) and (gHomer[iAt].sLocal = '') then
  begin
    if (gHomer[iAt].sFile <> '') and FileExists(ExpandConstant(gHomer[iAt].sFile)) then
      gHomer[iAt].sLocal := homerFileVersion(ExpandConstant(gHomer[iAt].sFile))
    else
      gHomer[iAt].sLocal := homerVersionIn(homerExeVersion(gHomer[iAt].sExe));
    if gHomer[iAt].sLocal <> '' then
    begin
      sRest := gHomer[iAt].sIdList;
      if sRest <> '' then gHomer[iAt].sRemote := homerVersionIn(homerLatestOf(homerNextId(sRest)));
      iOrder := homerVersionOrder(gHomer[iAt].sLocal, gHomer[iAt].sRemote);
      if iOrder = -1 then Result := 1;
      if (iOrder = 2) and (gHomer[iAt].sRemote <> '') then
      begin
        Log('Component ' + gHomer[iAt].sName + ': ' + gHomer[iAt].sLocal + ' found and '
            + gHomer[iAt].sRemote + ' offered, but the two cannot be compared');
        gHomer[iAt].sRemote := '';
      end;
    end;
  end;

  (* Nothing installed: fetch the version that WOULD be installed, so the
     Install label carries a number too. *)
  if Result = 0 then
  begin
    sRest := gHomer[iAt].sIdList;
    if sRest <> '' then gHomer[iAt].sRemote := homerLatestOf(homerNextId(sRest));
    // A RELEASE TAG READS AS ITS NUMBER (kit 1.370.0): "Install DbDo 1.0.540", not "v1.0.540".
    if Pos('github:', gHomer[iAt].sIdList) = 1 then gHomer[iAt].sRemote := homerVersionIn(gHomer[iAt].sRemote);
  end;

  gHomer[iAt].iState := Result;
  gHomer[iAt].bKnown := True;
  // EVERY VERDICT IS LOGGED (1.43.20). Reinstalling all ten apps on 27
  // September left no record of why a box was marked: only EdSharp and DbDo,
  // with their own probes, said what they found. Now the setup log -- the one
  // written with /LOG, copied to the app's logs folder -- names each
  // component, what was found, and the verb its box was given.
  case Result of
    0: Log('Component ' + gHomer[iAt].sName + ': not found; offered as Install ' + gHomer[iAt].sRemote);
    1: Log('Component ' + gHomer[iAt].sName + ': ' + gHomer[iAt].sLocal + ' found, '
           + gHomer[iAt].sRemote + ' available; offered as Update');
  else
    // "CURRENT" ONLY WHEN COMPARED (13 October 2026, from an audit): mpv and Whisper were
    // logged "found, current" with no version read at all. Reinstall is still the right
    // offer, unmarked, but the log says what is actually known.
    if gHomer[iAt].sLocal = '' then
      Log('Component ' + gHomer[iAt].sName + ': found; its version could not be read, so whether a newer one exists is unknown; offered as Reinstall')
    else if gHomer[iAt].sRemote = '' then
      Log('Component ' + gHomer[iAt].sName + ': ' + gHomer[iAt].sLocal + ' found; no newer version could be looked up; offered as Reinstall')
    else
      Log('Component ' + gHomer[iAt].sName + ': ' + gHomer[iAt].sLocal + ' found, current (' + gHomer[iAt].sRemote + ' is the newest); offered as Reinstall');
  end;
end;

function homerIs(iAt, iState: Integer): Boolean;
(* The Check: for one of the three entries a component has on the finish
   page: 0 its Install entry, 1 its Update entry, 2 its Reinstall entry.

   THE FINISH-PAGE ORDER IS THE ORDER OF THE [Run] SECTION. Inno shows entries
   in script order and Check: hides those that do not apply, so an app writes
   every Install entry first (screen reader scripts before the rest, then
   components in alphabetical order), then every Update entry, then every
   Reinstall entry (with the unchecked flag), then Launch, then Open the user
   guide. Three entries per component, one per verb, and the page groups
   itself with no sorting code at all. *)
begin
  Result := homerState(iAt) = iState;
  (* SAYING EACH STEP AS IT STARTS (kit 1.377.0, 4 December 2026). In a silent run this Check is asked just before its
     entry runs, so a true answer is the moment that component starts: "Installing whisper.cpp" says what the next
     minute or two is spent on. Only Install and Update are said; a Reinstall entry is unchecked, and a silent run may
     ask its Check without running it. With screens the finish page asks these Checks to build its list, so nothing is
     said then. *)
  if Result and WizardSilent() and (iState <> 2) then
    if iState = 0 then homerSay('Installing ' + gHomer[iAt].sName, True)
    else homerSay('Updating ' + gHomer[iAt].sName, True);
end;

function homerWanted(iAt: Integer): Boolean;
(* What a Check: expression uses. True when missing or stale -- the two cases
   where pressing Enter should act. *)
begin
  Result := homerState(iAt) <> 2;
end;

function homerMessageBox(hWnd: Integer; sText, sCaption: String; iType: Cardinal): Integer;
  external 'MessageBoxW@user32.dll stdcall';

(* THE DEFAULTS SWITCH. setup.exe /verysilent /defaults installs with no screens
   and takes every default the finish page would: it runs each finish-page entry
   whose box is marked by default -- Install and Update yes, Reinstall no, Launch
   yes, the user guide no -- and writes the Results box to the setup log. /silent
   /defaults does the same with a progress window, and since kit 1.377.0 shows the
   Results box too, then starts the program when it is closed (homerResultsShown). The switches are read without
   regard to case.
   ONLY WITH A SILENT SWITCH (13 October 2026). /defaults alone used to start
   setup again with /verysilent added, since Inno decides whether to show screens
   from the command line before any code runs and no code can change that for the
   run under way. The second start failed on DbDo with no reason given, and two
   installers never tried it, so all three showed every screen. That restart is
   gone: given alone, /defaults changes nothing, and the log says to add
   /verysilent. Plain /silent and /verysilent still install the program alone and
   run no entry. Each [Run] finish-page entry says Check: homerFinishRuns (and its
   own test) in place of skipifsilent; Inno itself then runs a marked entry in a
   silent install, leaves an unmarked one, and evaluates each entry's own Check as
   the finish page would. *)
(* ONE SWITCH, ANY SPELLING (kit 1.85.0; any leading punctuation, kit 1.88.7, the author's
   request of 23 October 2026): d, default or defaults, in any case, with or without leading
   slashes or hyphens -- /default, -d, --default and plain default alike. Each is read as a whole
   argument once the punctuation is stripped, so none of Inno Setup's own switches can match:
   /DIR=, /LOG= and the rest are other words. Inno ignores arguments it does not know, so a bare
   word reaches this code without complaint. Docs show /default, the form of Inno's own switches. *)
function homerFinishRuns(): Boolean;
(* A finish-page entry may run: the page is shown, or /defaults stands in for it. *)
begin
  Result := (not WizardSilent) or homerDefaults();
end;

function homerLaunchWanted(): Boolean;
(* THE LAUNCH BOX MAY RUN (kit 1.370.0, 3 December 2026): as homerFinishRuns, except when the command line says
   /nolaunch -- in any case, with or without leading slashes or hyphens. HomerSuite_setup.exe runs each app's own setup
   with /silent /default /nolaunch, so installing the suite does not start every app it installed. An app's Launch
   entry says Check: homerLaunchWanted. *)
var
  i: Integer;
  sArg: String;
begin
  Result := homerFinishRuns();
  if not Result then exit;
  for i := 1 to ParamCount do
  begin
    sArg := Uppercase(Trim(ParamStr(i)));
    while (Length(sArg) > 0) and ((sArg[1] = '/') or (sArg[1] = '-')) do sArg := Copy(sArg, 2, Length(sArg) - 1);
    if sArg = 'NOLAUNCH' then
    begin
      Log('/nolaunch: the program is not started at the end');
      Result := False;
    end;
  end;
end;

function homerStartForDefaults(): Boolean;
(* /DEFAULT IS ENTER ALL THE WAY (kit 1.85.0): the run a user gets by pressing Enter on every
   screen, the finish page and the Results box included. Inno decides before any code runs
   whether a run shows screens, so a run started with screens starts setup again here,
   silently, with the same switches -- /SILENT, so a progress window still shows -- and
   returns True, so this copy steps aside. The new copy is silent and sees /default, so it
   runs every finish-page entry marked by default (homerFinishRuns) and logs the Results box.
   It is already elevated, so Windows does not ask again; /CLOSEAPPLICATIONS closes a running
   copy of the program, which a silent install otherwise stops on without saying why -- the
   likeliest reason the first restart failed on DbDo on 13 October 2026, its AppMutex held.
   The new copy writes its own log in %TEMP%, named here, so whatever stops it is on disk.
   ROLLBACK: return False without starting anything, and /default skips pages as before. *)
var
  i, iCode: Integer;
  sArg, sCopy, sLog, sParams, sStamp: String;
  findRec: TFindRec;
begin
  Result := False;
  if not homerDefaults() or WizardSilent then exit;
  (* THIS RUN FINISHES ITSELF, WITHOUT STARTING AGAIN (kit 1.424.0, 8 December 2026). Every attempt to start setup
     again was refused on Jamal's computer -- Exec, the shell, and a copy in the temporary folder all met "Access is
     denied" (DbDo's setup log of 8 December 2026, 13:02, with Windows' RedirectionGuard enforcing) -- and every time
     the fallback did the whole job: the screens were skipped, the components were asked before the finish page, the
     finish page finished itself with every box as marked by default, and the program started. So the fallback is now
     the way: one process, no second elevation, no copy left in the temporary folder, and four lines fewer in every
     log saying something failed. HomerSuite_setup.exe runs each app's setup with /silent already, which never
     reached here. ROLLBACK: delete the two lines below, and the start-again code after them runs as before. *)
  Log('/default: this run skips its screens and finishes itself, every default taken, as Enter on every screen');
  exit;
  sParams := '';
  for i := 1 to ParamCount do
  begin
    sArg := ParamStr(i);
    if Pos(' ', sArg) > 0 then sArg := '"' + sArg + '"';
    sParams := sParams + ' ' + sArg;
  end;
  sStamp := GetDateTimeString('yyyymmdd-hhnnss', #0, #0);
  sLog := ExpandConstant('{tmp}\..\HomerSetupDefault-' + sStamp + '.log');
  sParams := sParams + ' /SILENT /SUPPRESSMSGBOXES /NORESTART /CLOSEAPPLICATIONS /LOG="' + sLog + '"';
  Log('/default: starting setup again silently, every default taken, as Enter on every screen: ' + ExpandConstant('{srcexe}') + sParams);
  (* ACCESS IS DENIED, THEN THE SHELL (kit 1.403.0, 5 December 2026). Jamal ran "DbDo_setup -default" and got the whole
     wizard: the log said the switch was read and setup was started again, and then "setup could not be started again
     (Access is denied)". Exec is CreateProcess, which this elevated copy, started by Setup's own spawn, was refused for
     its own setup file. ShellExec asks Windows' shell instead, as a double-click does, which runs it; Exec is still
     tried first, since it worked before, and the folder of the setup file is the working folder for both. *)
  (* A COPY OF THE SETUP FILE, NOT THE FILE ITSELF (kit 1.410.0, 6 December 2026). The shell was refused too: Jamal ran
     "DbDo_setup.exe -default" again, and Exec and ShellExec both said "Access is denied" for C:\DbDo\DbDo_setup.exe,
     the file the copy that showed the UAC prompt was started from and still holds. So the setup file is copied to the
     temporary folder, as HomerSetupDefault-<time>-<name>, and the copy is started; copies left by earlier runs are
     deleted first. Every installer here carries all its files inside itself, so a copy installs the same. The
     original is still tried, by Exec and then the shell, if the copy cannot be made or started. *)
  if FindFirst(ExpandConstant('{tmp}\..\HomerSetupDefault-*.exe'), findRec) then
  begin
    try
      repeat
        if DeleteFile(ExpandConstant('{tmp}\..\') + findRec.Name) then Log('/default: an earlier copy was deleted: ' + findRec.Name);
      until not FindNext(findRec);
    finally
      FindClose(findRec);
    end;
  end;
  sCopy := ExpandConstant('{tmp}\..\HomerSetupDefault-' + sStamp + '-' + ExtractFileName(ExpandConstant('{srcexe}')));
  (* CopyFile, FileCopy's name since Inno Setup 6.5, whose compiler hinted at the old name in every app's build (8 December 2026). *)
  if CopyFile(ExpandConstant('{srcexe}'), sCopy, False) then
  begin
    if Exec(sCopy, sParams, ExtractFileDir(sCopy), SW_SHOW, ewNoWait, iCode) then
    begin
      Log('/default: setup started again from a copy: ' + sCopy);
      Result := True;
      exit;
    end;
    Log('/default: the copy could not be started (' + SysErrorMessage(iCode) + '); the setup file itself is tried');
  end
  else Log('/default: the setup file could not be copied to ' + sCopy + '; the setup file itself is tried');
  if Exec(ExpandConstant('{srcexe}'), sParams, ExtractFileDir(ExpandConstant('{srcexe}')), SW_SHOW, ewNoWait, iCode) then
    Result := True
  else
  begin
    Log('/default: Exec could not start setup again (' + SysErrorMessage(iCode) + '); the shell is asked instead');
    if ShellExec('', ExpandConstant('{srcexe}'), sParams, ExtractFileDir(ExpandConstant('{srcexe}')), SW_SHOW, ewNoWait, iCode) then
      Result := True
    else
      Log('/default: setup could not be started again (' + SysErrorMessage(iCode) + '); this run skips its screens and finishes itself');
  end;
end;

<event('CurPageChanged')>
procedure homerFinishForDefaults(CurPageID: Integer);
(* THE FINISH PAGE FINISHES ITSELF UNDER /DEFAULT (kit 1.410.0, 6 December 2026). When setup could not start again
   silently, /default skipped every screen up to the finish page (ShouldSkipPage), and the finish page then waited for
   Enter, so the run seemed unaffected by the switch. Now, under /default with screens, the finish page is finished as
   soon as it opens, with every box as it was marked by default -- what Enter on that page does. The Next button's own
   handler is called; no key is sent and no window is clicked. Inno's help lets ShouldSkipPage skip wpFinished, but does
   not say whether the page's marked entries then run, so the page is opened and finished instead. This is an event
   attribute, so an installer's own CurPageChanged still runs too.
   ROLLBACK: delete this procedure, and the finish page waits for Enter as before. *)
begin
  if (CurPageID = wpFinished) and homerDefaults() and (not WizardSilent) then
  begin
    Log('/default: the finish page is finished at once, every box as marked by default');
    WizardForm.NextButton.OnClick(WizardForm.NextButton);
  end;
end;

function ShouldSkipPage(PageID: Integer): Boolean;
(* /DEFAULTS ALONE TAKES THE DEFAULTS (14 October 2026, from an audit by another
   AI, after Jamal ran "setup /defaults" and got the whole wizard). Inno decides
   before any code runs whether a run is silent, so this cannot make the run
   silent; what it can do, from the command line and in Pascal, is skip every
   page Inno allows to be skipped -- each keeps its default, as if Next had been
   pressed on it. The finish page is kept: it is where the default boxes, marked,
   run when Enter finishes, and skipping it is not something this kit has seen
   work. So /defaults alone is one Enter, not a wizard; /silent and /verysilent
   with /defaults still show nothing. No installer here defines this event
   itself; one that needs to must fold this rule into its own. *)
begin
  Result := homerDefaults() and (not WizardSilent) and (PageID <> wpFinished);
end;

function homerPriorVersion(): String;
(* THE VERSION ALREADY INSTALLED, FROM THE KEY INNO REALLY WROTE (kit 1.261.0, 18 November 2026). Six installers looked
   for 'Uninstall\{#SetupSetting("AppId")}_is1'. An AppId written {{GUID} -- Inno's way of putting a brace in a setting
   -- comes back from SetupSetting with both braces, while Inno names the key with one, so the lookup never found
   anything: urlCheck 1.12.55 to 1.12.56 and urlFido 1.2.40 to 1.2.41 were each reported as "Installed", never
   "Updated", on the welcome page and in the Results box. The doubled brace is undone here, and the key is looked for
   in the 64-bit and 32-bit views and the user's own hive, wherever an earlier install may have put it. Read it once,
   in InitializeSetup, before this install writes the key. *)
var
  sId, sKey, sFound: String;
begin
  Result := '';
  sId := '{#SetupSetting("AppId")}';
  StringChangeEx(sId, '{{', '{', True);
  sKey := 'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\' + sId + '_is1';
  if IsWin64 and RegQueryStringValue(HKLM64, sKey, 'DisplayVersion', sFound) then Result := sFound
  else if RegQueryStringValue(HKLM32, sKey, 'DisplayVersion', sFound) then Result := sFound
  else if RegQueryStringValue(HKCU, sKey, 'DisplayVersion', sFound) then Result := sFound;
  Log('Installed before this setup: ' + sId + ' ' + Result);
end;

procedure homerKeepSetupLog();
(* THE SAVED SETUP LOG ENDS WITH THE RESULTS (kit 1.260.0, 18 November 2026). Every installer copies Inno's log into
   %LOCALAPPDATA%\<App>\logs from CurStepChanged(ssDone), and then builds its Results box, which is when each marked
   box's "Outcome" line is logged. The copy was made first, so no saved setup log ever held an Outcome line, and an
   audit could not tell whether a marked action succeeded. The Results box now saves the log again, after the
   outcomes: over the copy the installer made a moment earlier, the newest <App>-setup-*.log, or as a new one when
   there is none. *)
var
  oFind: TFindRec;
  sFolder, sNewest: String;
begin
  sFolder := ExpandConstant('{localappdata}\{#SetupSetting("AppName")}\logs');
  if not DirExists(sFolder) then
    if not ForceDirectories(sFolder) then exit;
  sNewest := '';
  if FindFirst(sFolder + '\{#SetupSetting("AppName")}-setup-*.log', oFind) then
  try
    repeat
      if (sNewest = '') or (CompareText(oFind.Name, sNewest) > 0) then sNewest := oFind.Name;
    until not FindNext(oFind);
  finally
    FindClose(oFind);
  end;
  if sNewest = '' then sNewest := '{#SetupSetting("AppName")}-setup-' + GetDateTimeString('yyyymmdd-hhnnss', #0, #0) + '.log';
  Log('Setup log saved as ' + sFolder + '\' + sNewest);
  CopyFile(ExpandConstant('{log}'), sFolder + '\' + sNewest, False);
end;

procedure homerResultsBox(sBody: String);
(* THE RESULTS BOX HAS A TITLE (1.43.20): "<App> Setup Results". Inno's MsgBox
   takes none -- its caption is the wizard's own, so the box a screen reader
   announced was called "Setup", not "Results". Windows' own MessageBox takes a
   caption, and is otherwise the same OK box: information icon, one button.
   NOT IN A SILENT INSTALL (kit 1.72.12): /SUPPRESSMSGBOXES reaches only Inno's
   own boxes, so a /VERYSILENT install stopped here, waiting for an OK nobody
   could see. Silent, the results go to the setup log instead -- for /defaults,
   the box taken as read. *)
begin
  if not homerResultsShown() then
  begin
    Log('Results (not shown: a silent install): ' + sBody);
    homerKeepSetupLog();
    exit;
  end;
  Log('Results: ' + sBody);
  homerKeepSetupLog();
  (* A SILENT /DEFAULT RUN HAS NO WIZARD TO OWN THE BOX (kit 1.377.0): its window is hidden, and a box owned by a hidden
     window can open behind whatever has the focus -- under the Homer Suite installer, behind the suite's own window.
     So it has no owner there, and comes to the front on top of the others. *)
  if WizardSilent then
    homerMessageBox(0, sBody, '{#SetupSetting("AppName")} Setup Results',
      MB_OK or $40 or $10000 or $40000)  (* $40 information icon, $10000 MB_SETFOREGROUND, $40000 MB_TOPMOST *)
  else
    homerMessageBox(WizardForm.Handle, sBody,
      '{#SetupSetting("AppName")} Setup Results', MB_OK or $40);  (* $40: the information icon *)
end;

function homerLabel(iAt: Integer): String;
(* The checkbox wording: the action first, a version, then three or four words
   saying what the component is for. A finish page is arrowed down, not
   studied, so nothing else belongs here. *)
var
  sUse: String;
begin
  sUse := '';
  if gHomer[iAt].sUse <> '' then sUse := ' (' + gHomer[iAt].sUse + ')';
  case homerState(iAt) of
    0:
      if gHomer[iAt].sRemote <> '' then
        Result := 'Install ' + gHomer[iAt].sName + ' ' + gHomer[iAt].sRemote + sUse
      else
        Result := 'Install ' + gHomer[iAt].sName + sUse;
    1:
      Result := 'Update ' + gHomer[iAt].sName + ' from ' + gHomer[iAt].sLocal
                + ' to ' + gHomer[iAt].sRemote + sUse;
  else
    if gHomer[iAt].sLocal <> '' then
      Result := 'Reinstall ' + gHomer[iAt].sName + ' ' + gHomer[iAt].sLocal + sUse
    else
      Result := 'Reinstall ' + gHomer[iAt].sName + sUse;
  end;
end;

function homerSummaryLine(iAt: Integer; sCost: String): String;
(* One line for the Results box, from the same probe as the checkbox, so the
   two cannot tell different stories. *)
begin
  case homerState(iAt) of
    0:
      Result := gHomer[iAt].sName + ' is not installed. ' + sCost;
    1:
      Result := gHomer[iAt].sName + ' ' + gHomer[iAt].sLocal + ' is installed; '
                + gHomer[iAt].sRemote + ' is available.';
  else
    if gHomer[iAt].sLocal <> '' then
      Result := gHomer[iAt].sName + ' ' + gHomer[iAt].sLocal + ' is installed and current.'
    else
      Result := gHomer[iAt].sName + ' is installed.';
  end;
end;

function homerGroup(iAt: Integer): Integer;
(* 1 Install, 2 Update, 3 Reinstall -- the order the finish page shows them:
   the marked boxes first, then the unmarked ones (FinishPage.md; 1.43.25, when
   this said Install, Reinstall, Update against that document). A number rather
   than a sort of the verbs, so rewording a label later cannot quietly change
   the order. *)
begin
  case homerState(iAt) of
    0: Result := 1;
    1: Result := 2;
  else Result := 3;
  end;
end;

function homerSortsBefore(iOne, iTwo: Integer): Boolean;
(* Group first, then the name, always case-insensitively. *)
begin
  if homerGroup(iOne) <> homerGroup(iTwo) then
  begin
    Result := homerGroup(iOne) < homerGroup(iTwo);
    exit;
  end;
  Result := CompareText(gHomer[iOne].sName, gHomer[iTwo].sName) < 0;
end;

function homerOrder(): String;
(* The indices in display order, comma separated. *)
var
  lOrder: array of Integer;
  i, j, iSwap, iCount: Integer;
begin
  iCount := GetArrayLength(gHomer);
  SetArrayLength(lOrder, iCount);
  for i := 0 to iCount - 1 do lOrder[i] := i;
  for i := 0 to iCount - 2 do
    for j := 0 to iCount - 2 - i do
      if homerSortsBefore(lOrder[j + 1], lOrder[j]) then
      begin
        iSwap := lOrder[j];
        lOrder[j] := lOrder[j + 1];
        lOrder[j + 1] := iSwap;
      end;
  Result := '';
  for i := 0 to iCount - 1 do
  begin
    if Result <> '' then Result := Result + ',';
    Result := Result + IntToStr(lOrder[i]);
  end;
end;


// ---- Ollama models ---------------------------------------------------------
// A model is not a program: winget knows nothing of it and there is no file to
// test for. `ollama list` says what is pulled. Asked once and remembered.

var
  gOllamaList: String;
  gOllamaListKnown: Boolean;
  gOllamaListAfter: String;
  gOllamaListAfterKnown: Boolean;

(* ---- JAWS scripts and NVDA add-on as components (1.43.43) ----------------
   Each is worded and marked like any other component: Install when nothing of
   this app's is there, Update when what is there differs from what ships,
   Reinstall (unmarked) when it is the same. installScreenReaderSupport.cmd
   decides, since only it can read a JAWS settings folder or an NVDA add-on;
   the answer is asked once per reader and kept. -1 means the reader is not on
   this computer, or the app ships nothing for it, and every box is hidden. *)
var
  gHomerJawsState, gHomerNvdaState: Integer;
  gHomerJawsRead, gHomerNvdaRead: Boolean;

//  THE APP'S OWN SCREEN READER SCRIPT, ASKED THE KIT'S WAY (10 October 2026). Most apps ship the kit's
//  installScreenReaderSupport.cmd. An app whose screen reader support needs more than unpacking and compiling --
//  HomerView chains its scripts into JAWS's defaults -- names its own script with #define HomerReaderScript before
//  this include; that script answers the same question in the same form ("state jaws <file>", writing install,
//  update or reinstall), so every installer's verbs and marks come from this one function.
#ifndef HomerReaderScript
  #define HomerReaderScript "installScreenReaderSupport.cmd"
#endif
(* AN APP THAT SHIPS NOTHING FOR A READER IS NOT CHECKED FOR IT (22 November 2026). BatCon's installer said "Checking
   the JAWS scripts" and "Checking the NVDA add-on" aloud, then found it ships neither, so neither box could appear.
   With the kit's own installScreenReaderSupport.cmd, an app's JAWS scripts are scripts\<App>_JAWS.zip and its NVDA
   add-on scripts\<App>.nvda-addon; when that file is not installed, the reader is not offered, logged once and never
   said. An app that names its own reader script, as HomerView does, is always asked. *)
function homerShipsReader(sReader: String): Boolean;
var
  sPackage: String;
begin
  Result := True;
#ifdef AppName
  if CompareText('{#HomerReaderScript}', 'installScreenReaderSupport.cmd') <> 0 then exit;
  // Before the files are copied nothing can be told yet, so the reader is asked as before.
  if not FileExists(ExpandConstant('{app}\scripts\{#HomerReaderScript}')) then exit;
  if sReader = 'jaws' then sPackage := ExpandConstant('{app}\scripts\{#AppName}_JAWS.zip')
  else sPackage := ExpandConstant('{app}\scripts\{#AppName}.nvda-addon');
  Result := FileExists(sPackage);
  if not Result then
  begin
    Log('Component ' + sReader + ' scripts: {#AppName} ships none (' + sPackage + ' is not installed), so the box is not offered');
    if sReader = 'jaws' then begin gHomerJawsState := -1; gHomerJawsRead := True; end
    else begin gHomerNvdaState := -1; gHomerNvdaRead := True; end;
  end;
#endif
end;

function homerReaderState(sReader: String): Integer;
var
  sFile, sScript: String;
  sAnswer: AnsiString;
  iCode: Integer;
begin
  if (sReader = 'jaws') and gHomerJawsRead then begin Result := gHomerJawsState; exit; end;
  if (sReader = 'nvda') and gHomerNvdaRead then begin Result := gHomerNvdaState; exit; end;
  if not homerShipsReader(sReader) then begin Result := -1; exit; end;
  if sReader = 'jaws' then homerSay('Checking the JAWS scripts', False) else homerSay('Checking the NVDA add-on', False);
  Result := -1;
  sScript := ExpandConstant('{app}\scripts\{#HomerReaderScript}');
  sFile := ExpandConstant('{tmp}\homerReader_') + sReader + '.txt';
  if FileExists(sScript) then
    if Exec(ExpandConstant('{cmd}'), '/c ""' + sScript + '" state ' + sReader + ' "' + sFile + '""',
            ExpandConstant('{app}\scripts'), SW_HIDE, ewWaitUntilTerminated, iCode) then
      if LoadStringFromFile(sFile, sAnswer) then
      begin
        sAnswer := Trim(sAnswer);
        if sAnswer = 'install' then Result := 0
        else if sAnswer = 'update' then Result := 1
        else if sAnswer = 'reinstall' then Result := 2;
      end;
  Log('Component ' + sReader + ' scripts: state ' + IntToStr(Result) + ' (-1 not offered, 0 Install, 1 Update, 2 Reinstall)');
  if sReader = 'jaws' then begin gHomerJawsState := Result; gHomerJawsRead := True; end
  else begin gHomerNvdaState := Result; gHomerNvdaRead := True; end;
end;

function homerReaderIs(sReader: String; iWanted: Integer): Boolean;
begin
  Result := homerReaderState(sReader) = iWanted;
  (* Said as homerIs says a component (kit 1.377.0). *)
  if Result and WizardSilent() and (iWanted <> 2) then
    if sReader = 'jaws' then homerSay('Installing the JAWS scripts', True)
    else homerSay('Installing the NVDA add-on', True);
end;

function homerReaderLabel(sReader: String): String;
var
  sVerb, sWhat: String;
begin
  case homerReaderState(sReader) of
    1: sVerb := 'Update';
    2: sVerb := 'Reinstall';
  else sVerb := 'Install';
  end;
  if sReader = 'jaws' then sWhat := 'JAWS scripts' else sWhat := 'NVDA add-on';
  Result := sVerb + ' ' + sWhat;
end;

function homerScreenReaderFile(): String;
(* Where installScreenReaderSupport.cmd reports: beside the setup log. The
   script runs as the same account as the installer (runascurrentuser), so
   {localappdata} is the same folder for both. *)
begin
  Result := ExpandConstant('{localappdata}\{#SetupSetting("AppName")}\logs\{#SetupSetting("AppName")}_screenReaders.txt');
end;

procedure homerNoteTicked();
(* Call from NextButtonClick when CurPageID = wpFinished: that is the moment
   the finish page's boxes are settled and the scripts have not yet run. The
   Results box later reports on exactly these, and on nothing else -- a box
   nobody marked is not an action taken this session. *)
var
  i: Integer;
begin
  gHomerTicked := '';
  //  EVERY BOX IN THE LOG, MARKED OR NOT (kit 1.260.0, 18 November 2026). An audit of a day's setup logs could not
  //  say which boxes the person had marked: the log showed what was offered and which scripts ran, never the choice
  //  between them. Each finish-page box is now logged with its wording and whether it was marked.
  for i := 0 to WizardForm.RunList.Items.Count - 1 do
    if WizardForm.RunList.Checked[i] then
    begin
      gHomerTicked := gHomerTicked + WizardForm.RunList.ItemCaption[i] + #10;
      Log('Box marked: ' + WizardForm.RunList.ItemCaption[i]);
    end
    else
      Log('Box not marked: ' + WizardForm.RunList.ItemCaption[i]);
  //  A report left by an earlier install must not be read as this one's.
  DeleteFile(homerScreenReaderFile());
end;

function homerScreenReaderOutcome(): String;
(* The lines installScreenReaderSupport.cmd wrote this session -- one per JAWS
   version, and one for NVDA -- for the Results box: installed and compiled,
   or NOT installed with the reason (1.43.39). Empty when neither box was
   marked. The file is removed once read. *)
var
  aLines: TArrayOfString;
  i: Integer;
begin
  Result := '';
  if not LoadStringsFromFile(homerScreenReaderFile(), aLines) then exit;
  for i := 0 to GetArrayLength(aLines) - 1 do
    if Trim(aLines[i]) <> '' then
    begin
      if Result <> '' then Result := Result + #13#10 + '  ';
      Result := Result + Trim(aLines[i]);
    end;
  DeleteFile(homerScreenReaderFile());
end;

function homerTicked(sCaption: String): Boolean;
begin
  Result := Pos(#10 + sCaption + #10, #10 + gHomerTicked) > 0;
end;

procedure homerRunAsUserRequests();
(* AS THE SIGNED-IN USER (26 November 2026). Setup runs elevated, and winget refuses there to upgrade a package one
   user installed for themselves; yt-dlp stayed at 2026.10.26 through every update for that. installCommon then
   writes the upgrade as %TEMP%\homerAsUser-<id>.cmd, and here, once, before the outcomes are confirmed, each such
   file is run as the person who started Setup, which winget accepts, and then deleted. Every one is logged. *)
var
  oFind: TFindRec;
  sDir, sFile: String;
  iCode: Integer;
begin
  if gHomerAsUserDone then exit;
  gHomerAsUserDone := True;
  sDir := AddBackslash(GetEnv('TEMP'));
  if FindFirst(sDir + 'homerAsUser-*.cmd', oFind) then
  try
    repeat
      sFile := sDir + oFind.Name;
      homerSay('Finishing an update as you', False);
      if ExecAsOriginalUser(ExpandConstant('{cmd}'), '/c ""' + sFile + '""', '', SW_HIDE, ewWaitUntilTerminated, iCode) then
        Log('As the signed-in user: ' + oFind.Name + ' exit code ' + IntToStr(iCode))
      else
        Log('As the signed-in user: ' + oFind.Name + ' could not be started: ' + SysErrorMessage(iCode));
      DeleteFile(sFile);
    until not FindNext(oFind);
  finally
    FindClose(oFind);
  end;
end;

function homerStateAfter(iAt: Integer): Integer;
(* The state probed again NOW, after the scripts have run. The first probe is
   kept untouched, because the checkbox wording and the outcome wording both
   need to know what was true before. *)
var
  iState: Integer;
  sLocal, sRemote: String;
  bKnown: Boolean;
begin
  homerRunAsUserRequests();
  if not gHomer[iAt].bKnownAfter then
  begin
    iState := gHomer[iAt].iState; sLocal := gHomer[iAt].sLocal;
    sRemote := gHomer[iAt].sRemote; bKnown := gHomer[iAt].bKnown;
    gHomer[iAt].bKnown := False;
    //  CONFIRMING, NOT CHECKING (22 November 2026): this probe runs after Finish, to word the Results box from what
    //  is true now. Jamal heard "Checking Whisper" after the finish page and took it for the installer still deciding
    //  its verbs; the verbs were decided before the page, so this one says Confirming.
    gHomerConfirming := True;
    gHomer[iAt].iStateAfter := homerState(iAt);
    gHomerConfirming := False;
    gHomer[iAt].sLocalAfter := gHomer[iAt].sLocal;
    gHomer[iAt].bKnownAfter := True;
    gHomer[iAt].iState := iState; gHomer[iAt].sLocal := sLocal;
    gHomer[iAt].sRemote := sRemote; gHomer[iAt].bKnown := bKnown;
  end;
  Result := gHomer[iAt].iStateAfter;
end;

function homerOutcomeLine(iAt: Integer): String;
(* One Results-box line for a component whose box was marked; '' when it was
   not. Says what happened, in the past tense, from a probe made after the
   script ran -- not what was hoped for when the box was drawn. *)
var
  sName, sBefore, sAfter: String;
  iBefore, iAfter: Integer;
begin
  Result := '';
  if not homerTicked(homerLabel(iAt)) then exit;
  sName := gHomer[iAt].sName;
  iBefore := homerState(iAt);
  sBefore := gHomer[iAt].sLocal;
  iAfter := homerStateAfter(iAt);
  sAfter := gHomer[iAt].sLocalAfter;
  case iBefore of
    0:
      if iAfter > 0 then
        Result := sName + ' ' + sAfter + ' was installed.'
      else
        Result := sName + ' was not installed. Its log says why.';
    1:
      if (sAfter <> '') and (sAfter <> sBefore) then
        Result := sName + ' was updated from ' + sBefore + ' to ' + sAfter + '.'
      else if iAfter = 2 then
        Result := sName + ' ' + sAfter + ' is current.'
      else
        Result := sName + ' is still ' + sBefore + '. Its log says why.';
  else
    if iAfter > 0 then
      Result := sName + ' ' + sAfter + ' was reinstalled.'
    else
      Result := sName + ' was not reinstalled. Its log says why.';
  end;
  // EXPECTED AGAINST ACTUAL, IN SETUP'S OWN LOG (HomerDev 1.232.0, 15 November 2026). The Results box said this, and
  // the log did not: three Setup logs showed Pandoc "offered as Update" and its script "exit code 0", and nothing to
  // say Pandoc was still 3.13 afterwards. Each marked component's outcome is now logged with the version wanted, the
  // version before and the version found after, and a mismatch is marked, so scripts\auditInstallers can read it.
  if (iBefore = 1) and ((sAfter = '') or (sAfter = sBefore)) and (iAfter <> 2) then
    Log('Outcome ' + sName + ': MISMATCH; wanted ' + gHomer[iAt].sRemote + ', before ' + sBefore + ', after ' + sAfter + '; ' + Result)
  else if (iBefore <> 1) and (iAfter = 0) then
    Log('Outcome ' + sName + ': MISMATCH; wanted installed, after not found; ' + Result)
  else
    Log('Outcome ' + sName + ': as expected; wanted ' + gHomer[iAt].sRemote + ', before ' + sBefore + ', after ' + sAfter + '; ' + Result);
end;

function homerOllamaList(): String;
var
  lsLines: TArrayOfString;
  i: Integer;
begin
  if not gOllamaListKnown then
  begin
    homerSay('Checking the AI models', False);
    gOllamaList := '';
    if homerProbeLines('ollama list', lsLines) then
      for i := 0 to GetArrayLength(lsLines) - 1 do
        gOllamaList := gOllamaList + Lowercase(lsLines[i]) + #10;
    gOllamaListKnown := True;
  end;
  Result := gOllamaList;
end;

function homerModelPresent(sModel: String): Boolean;
// True when `ollama list` names the model. "qwen2.5vl:7b" matches a line that
// starts with it; ":latest" is how ollama shows an untagged pull.
begin
  Result := Pos(Lowercase(sModel), homerOllamaList()) > 0;
end;

function homerModelIs(sModel: String; bPresent: Boolean): Boolean;
// The Check: for a model's Install entry (bPresent False) or Reinstall entry
// (bPresent True). A model has no Update entry: ollama pull always fetches the
// current one.
begin
  Result := homerModelPresent(sModel) = bPresent;
  (* Said as homerIs says a component (kit 1.377.0); a model can be gigabytes, so the wait is named. *)
  if Result and WizardSilent() and (not bPresent) then homerSay('Downloading the ' + sModel + ' model, which can take several minutes', True);
end;

function homerModelWanted(sModel: String): Boolean;
// The Check: for a model box -- marked when the model is missing.
begin
  Result := not homerModelPresent(sModel);
end;

function homerModelPresentAfter(sModel: String): Boolean;
(* Asks ollama again, once, after the scripts have run. The first list is kept
   for the "before" side of the outcome. *)
var
  lsAfterLines: TArrayOfString;
  iAfter: Integer;
begin
  if not gOllamaListAfterKnown then
  begin
    gOllamaListAfterKnown := True;
    gOllamaListAfter := '';
    if homerProbeLines('ollama list', lsAfterLines) then
      for iAfter := 0 to GetArrayLength(lsAfterLines) - 1 do
        gOllamaListAfter := gOllamaListAfter + Lowercase(lsAfterLines[iAfter]) + #10;
  end;
  Result := Pos(Lowercase(sModel), gOllamaListAfter) > 0;
end;


function homerModelLabel(sModel, sUse, sSize: String): String;
// "Install <model> (<use>, <size>)" or "Reinstall <model> (<use>)".
begin
  if homerModelPresent(sModel) then
    Result := 'Reinstall ' + sModel + ' (' + sUse + ')'
  else
    Result := 'Install ' + sModel + ' (' + sUse + ', ' + sSize + ')';
end;

function homerModelOutcomeLine(sModel, sUse, sSize: String): String;
(* The Results-box line for a model whose box was marked; '' when it was not. *)
var
  bBefore, bAfter: Boolean;
begin
  Result := '';
  if not homerTicked(homerModelLabel(sModel, sUse, sSize)) then exit;
  bBefore := homerModelPresent(sModel);
  bAfter := homerModelPresentAfter(sModel);
  if bBefore then
  begin
    if bAfter then Result := 'The ' + sUse + ' model ' + sModel + ' was reinstalled.'
    else Result := 'The ' + sUse + ' model ' + sModel + ' was not reinstalled. Its log says why.';
  end else begin
    if bAfter then Result := 'The ' + sUse + ' model ' + sModel + ' was installed.'
    else Result := 'The ' + sUse + ' model ' + sModel + ' was not installed. Its log says why.';
  end;
end;

//  ---- every question before the finish page --------------------------------
procedure homerProbeAll(bReaders: Boolean);
(* EVERY VERB DECIDED BEFORE THE CHECKBOXES (22 November 2026, a long-standing Homer rule that Jamal restated). Each
   box on the finish page says Install, Update or Reinstall, and that word can only be right when what is installed
   was found out before the page appears. Left to the page itself, each component is asked the first time Inno words
   its box -- in whatever order Inno happens to ask, with nothing on screen. Call this at the end of
   CurStepChanged(ssPostInstall), after the app's files and scripts are in place (bReaders True when the page has
   JAWS and NVDA boxes): it asks the screen readers' state, every component and, when Ollama is one of them, the AI
   models, with the progress bar's status line and the spoken status saying what is being checked, so the finish
   page appears with every answer known. EdSharp's warmComponentProbes did this first, for its own probes. After
   Finish, only homerStateAfter asks again, for the Results box, and it says Confirming.

   IN LOWERCASE ALPHABETICAL ORDER (22 November 2026, Jamal's ruling). DbDo's installer said JAWS, NVDA, then mpv:
   the readers always went first. Heard in alphabetical order, how far the names have got through the alphabet says
   how far the checking has got. Every item -- components, the JAWS scripts, the NVDA add-on and the AI models -- is
   sorted together by its name in lowercase, a leading "the" set aside, and asked in that order. Anything an app
   already asked (EdSharp asks its own first) is left out, and when nothing is left, nothing is said. *)
var
  i, j, iCount: Integer;
  bOllama: Boolean;
  aKeys, aKinds, aShown: TArrayOfString;
  sSwap: String;
begin
  try
    iCount := 0;
    SetArrayLength(aKeys, GetArrayLength(gHomer) + 3);
    SetArrayLength(aKinds, GetArrayLength(gHomer) + 3);
    SetArrayLength(aShown, GetArrayLength(gHomer) + 3);
    if bReaders and (not gHomerJawsRead) and homerShipsReader('jaws') then
    begin
      aKeys[iCount] := 'jaws scripts'; aKinds[iCount] := 'jaws'; aShown[iCount] := 'the JAWS scripts'; iCount := iCount + 1;
    end;
    if bReaders and (not gHomerNvdaRead) and homerShipsReader('nvda') then
    begin
      aKeys[iCount] := 'nvda add-on'; aKinds[iCount] := 'nvda'; aShown[iCount] := 'the NVDA add-on'; iCount := iCount + 1;
    end;
    bOllama := False;
    for i := 0 to GetArrayLength(gHomer) - 1 do
    begin
      if CompareText(gHomer[i].sName, 'Ollama') = 0 then bOllama := True;
      if not gHomer[i].bKnown then
      begin
        aKeys[iCount] := Lowercase(gHomer[i].sName); aKinds[iCount] := IntToStr(i); aShown[iCount] := gHomer[i].sName;
        iCount := iCount + 1;
      end;
    end;
    if bOllama and (not gOllamaListKnown) then
    begin
      aKeys[iCount] := 'ai models'; aKinds[iCount] := 'models'; aShown[iCount] := 'the AI models'; iCount := iCount + 1;
    end;
    if iCount = 0 then
    begin
      Log('homerProbeAll: everything was already asked; nothing to check');
      exit;
    end;
    //  Insertion sort, in place, by the lowercase key.
    for i := 1 to iCount - 1 do
    begin
      j := i;
      while (j > 0) and (CompareStr(aKeys[j - 1], aKeys[j]) > 0) do
      begin
        sSwap := aKeys[j - 1]; aKeys[j - 1] := aKeys[j]; aKeys[j] := sSwap;
        sSwap := aKinds[j - 1]; aKinds[j - 1] := aKinds[j]; aKinds[j] := sSwap;
        sSwap := aShown[j - 1]; aShown[j - 1] := aShown[j]; aShown[j] := sSwap;
        j := j - 1;
      end;
    end;
    WizardForm.StatusLabel.Caption := 'Checking which components are installed ...';
    WizardForm.ProgressGauge.Style := npbstMarquee;
    WizardForm.Refresh();
    homerSay('Checking which components are installed', True);
    for i := 0 to iCount - 1 do
    begin
      WizardForm.StatusLabel.Caption := 'Checking ' + aShown[i] + ' ...';
      WizardForm.Refresh();
      Log('homerProbeAll: ' + IntToStr(i + 1) + ' of ' + IntToStr(iCount) + ', ' + aShown[i]);
      if aKinds[i] = 'jaws' then homerReaderState('jaws')
      else if aKinds[i] = 'nvda' then homerReaderState('nvda')
      else if aKinds[i] = 'models' then homerOllamaList()
      else homerState(StrToInt(aKinds[i]));
    end;
    WizardForm.ProgressGauge.Style := npbstNormal;
    WizardForm.StatusLabel.Caption := '';
    Log('homerProbeAll: ' + IntToStr(iCount) + ' items asked before the finish page, in alphabetical order');
  except
    Log('homerProbeAll: ' + GetExceptionMessage());
  end;
end;

//  ---- the screen reader wrappers the [Components] lines call ------------
//  An app's [Components] checks name isInstallJaws, isUpdateJaws and so on,
//  and Inno wants each as a function of its own. They are the same three
//  lines for every app, so the kit supplies them; an app that writes its
//  own -- DbDo did, before the kit had these -- says so with
//  #define HomerReaderWrappersInApp before the include, and these stay out,
//  since Inno refuses a function defined twice. FileDir's build failed on
//  6 October 2026 because a kit without these was laid over one that had
//  them; the kit carries them from now on.
#ifndef HomerReaderWrappersInApp
function labelJaws(sParam: String): String;  begin Result := homerReaderLabel('jaws'); end;
function isInstallJaws(): Boolean;           begin Result := homerReaderIs('jaws', 0); end;
function isUpdateJaws(): Boolean;            begin Result := homerReaderIs('jaws', 1); end;
function isReinstallJaws(): Boolean;         begin Result := homerReaderIs('jaws', 2); end;
function labelNvda(sParam: String): String;  begin Result := homerReaderLabel('nvda'); end;
function isInstallNvda(): Boolean;           begin Result := homerReaderIs('nvda', 0); end;
function isUpdateNvda(): Boolean;            begin Result := homerReaderIs('nvda', 1); end;
function isReinstallNvda(): Boolean;         begin Result := homerReaderIs('nvda', 2); end;
#endif
