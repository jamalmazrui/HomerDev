@echo off
rem getNuGet.cmd: runs getNuGet.ps1 with the arguments given; see that script.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0getNuGet.ps1" %*
exit /b %errorlevel%
