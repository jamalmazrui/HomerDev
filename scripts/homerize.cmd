@echo off
rem homerize.cmd -- makes a legacy project a Homer project, so build_release works in its folder; arguments go to the script.
python "%~dp0homerize.py" %*
exit /b %errorlevel%
