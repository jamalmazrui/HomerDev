@echo off
rem publishLibrary.cmd -- runs publishLibrary.py, which measures the public databases an app offers in its library
rem (cycle 1: nothing is sent to GitHub). Its log goes to the project's logs folder.
python "%~dp0publishLibrary.py" %*
exit /b %errorlevel%
