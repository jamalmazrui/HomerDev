@echo off
rem testLibrary.cmd: runs testLibrary.py with the arguments given; see that script.
python "%~dp0testLibrary.py" %*
exit /b %errorlevel%
