@echo off
rem auditTemplates.cmd -- audit every DbDo template database in a folder: shown columns, sort, row length,
rem repeated .inix sections and full-text indexes. Reads only. auditTemplates.py says what each note means.
rem
rem     auditTemplates               the templates folder under the current folder
rem     auditTemplates C:\DbDo\templates
setlocal
where python >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python was not found on the PATH. Install it with: winget install Python.Python.3.12
    endlocal
    exit /b 1
)
python "%~dp0auditTemplates.py" %*
set exitCode=%errorlevel%
endlocal & exit /b %exitCode%
