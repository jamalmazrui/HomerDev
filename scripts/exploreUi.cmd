@echo off
rem exploreUi.cmd -- runs exploreUi.py, passing every argument through: try an app's commands not tried before.
python "%~dp0exploreUi.py" %*
exit /b %errorlevel%
