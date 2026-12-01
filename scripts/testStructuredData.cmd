@echo off
rem testStructuredData.cmd: runs testStructuredData.py with the arguments given; see that script.
python "%~dp0testStructuredData.py" %*
exit /b %errorlevel%
