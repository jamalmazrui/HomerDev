@echo off
rem suitePage.cmd -- runs suitePage.py, passing every argument through.
python "%~dp0suitePage.py" %*
exit /b %errorlevel%
