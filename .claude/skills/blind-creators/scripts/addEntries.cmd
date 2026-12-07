@echo off
setlocal
where py >nul 2>&1 && ( py -3 "%~dp0addEntries.py" %* ) || ( python "%~dp0addEntries.py" %* )
endlocal
