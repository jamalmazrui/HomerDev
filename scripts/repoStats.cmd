@echo off
rem repoStats.cmd -- writes a report of how each of your GitHub repositories is used: downloads, clones, views; arguments go to the script.
python "%~dp0repoStats.py" %*
exit /b %errorlevel%
