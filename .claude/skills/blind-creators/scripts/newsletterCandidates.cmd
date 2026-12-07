@echo off
setlocal
where py >nul 2>&1 && ( py -3 "%~dp0newsletterCandidates.py" %* ) || ( python "%~dp0newsletterCandidates.py" %* )
endlocal
