@echo off
rem suiteSetup.cmd -- runs suiteSetup.py, passing every argument through: builds and publishes HomerSuite_setup.exe.
python "%~dp0suiteSetup.py" %*
exit /b %errorlevel%
