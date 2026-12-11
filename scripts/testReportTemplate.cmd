@echo off
rem testReportTemplate.cmd: runs testReportTemplate.py with the arguments given; see that script.
python "%~dp0testReportTemplate.py" %*
exit /b %errorlevel%
