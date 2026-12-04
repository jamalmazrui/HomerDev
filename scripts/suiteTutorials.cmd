@echo off
rem suiteTutorials.cmd -- runs suiteTutorials.py, passing every argument through: speaks the Homer Suite's ten walks and puts them beside its page.
python "%~dp0suiteTutorials.py" %*
exit /b %errorlevel%
