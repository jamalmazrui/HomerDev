@echo off
rem installCalibre.cmd -- install or update Calibre, whose ebook-convert reads compiled help files (.chm) and Kindle
rem and other e-books, and makes Kindle books (kit 1.469.0, 13 December 2026). Optional: without it, those routes say
rem Calibre is missing, and every other conversion is unchanged. It brings back what Jamal's KeyLine toolkit did with
rem chm2htm, calibre2mobi and the rest.
rem
rem THE SHARED PATTERN (HomerDev 1.232.0), as the other install scripts: whether it is installed is asked of winget,
rem by package id, never of the PATH. Installed: winget upgrade. Missing, or reinstall: winget install. Every copy is
rem logged before and after.
setlocal enabledelayedexpansion
set "sScript=%~n0"
if not exist "%~dp0installCommon.cmd" (
  echo(
  echo installCommon.cmd is missing from %~dp0
  echo That file is part of this program. Reinstall, or copy it from the
  echo program's zip into this folder, and run this again.
  echo(
  if not defined noPause pause
  exit /b 1
)
call "%~dp0installCommon.cmd" setup "%~f0" %*

set "bReinstall="
for %%A in (%*) do if /i "%%A"=="reinstall" set "bReinstall=1"
set "sWhat=Calibre"
where winget >nul 2>&1
if errorlevel 1 (
  call "%~dp0installCommon.cmd" say "winget was not found, so Calibre cannot be installed or updated automatically."
  goto :failed
)
call "%~dp0installCommon.cmd" copies ebook-convert.exe "%ProgramFiles%\Calibre2\ebook-convert.exe"
call "%~dp0installCommon.cmd" log "before: !sHomerCopies!"
set "sFound="
for %%I in (calibre.calibre) do if not defined sFound (
  call "%~dp0installCommon.cmd" wingetHas %%I
  if not errorlevel 1 set "sFound=%%I"
)
call "%~dp0installCommon.cmd" log "installed under: !sFound!"
if defined sFound if not defined bReinstall goto :update
rem A REINSTALL REINSTALLS Calibre IS THERE: the id it is registered under, forced, never a second copy beside it.
set "sInstallId=calibre.calibre"
set "sForce="
if defined sFound set "sInstallId=!sFound!"
if defined bReinstall set "sForce=--force"
echo Installing Calibre. About 200 MB, and nothing is asked of you while it runs.
set "sHomerRunLong=winget install --id !sInstallId! !sForce! --exact --silent --accept-source-agreements --accept-package-agreements --disable-interactivity"
call "%~dp0installCommon.cmd" runLong "Calibre"
set "iCode=!ERRORLEVEL!"
call "%~dp0installCommon.cmd" log "winget install !sInstallId! !sForce! exit code !iCode!"
if not "!iCode!"=="0" goto :failed
echo Calibre is installed.
goto :after

:update
call "%~dp0installCommon.cmd" wingetUpgrade !sFound! "Calibre"
if errorlevel 1 goto :failed

:after
call "%~dp0installCommon.cmd" copies ebook-convert.exe "%ProgramFiles%\Calibre2\ebook-convert.exe"
call "%~dp0installCommon.cmd" log "after: !sHomerCopies!"
if defined sHomerShadow call "%~dp0installCommon.cmd" say "!sHomerShadow!"
goto :done

:failed
echo(
echo %sWhat% could not be installed or updated automatically. The log says why:
echo   %log%
echo(
if not defined noPause pause
endlocal
exit /b 1

:done
echo(
if not defined noPause pause
endlocal
exit /b 0
