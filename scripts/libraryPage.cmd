@echo off
rem libraryPage.cmd -- a Homer app's database library as one web page, DbDo Library, with a direct
rem download for every database and a link to every spoken tutorial. libraryPage.py says how.
rem
rem     libraryPage             write it in MyPages\pages\DbDoLibrary, or the kit's work folder
rem     libraryPage <folder>    write it in that folder; the folder's name, less Library, names the app
setlocal
where python >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python was not found on the PATH. Install it with: winget install Python.Python.3.12
    endlocal
    exit /b 1
)
python "%~dp0libraryPage.py" %*
set exitCode=%errorlevel%
endlocal & exit /b %exitCode%
