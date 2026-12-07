@echo off
setlocal
where py >nul 2>&1 && ( py -3 "%~dp0appStats.py" %* ) || ( python "%~dp0appStats.py" %* )
endlocal
