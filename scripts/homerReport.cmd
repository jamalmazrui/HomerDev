@echo off
rem homerReport.cmd -- runs homerReport.py, passing every argument through: HomerReport in results.
python "%~dp0homerReport.py" %*
exit /b %errorlevel%
