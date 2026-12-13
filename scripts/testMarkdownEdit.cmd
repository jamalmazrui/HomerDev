@echo off
rem testMarkdownEdit.cmd: runs testMarkdownEdit.py with the arguments given; see that script.
python "%~dp0testMarkdownEdit.py" %*
exit /b %errorlevel%
