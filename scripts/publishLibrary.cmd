@echo off
rem publishLibrary.cmd -- runs publishLibrary.py, which measures the public databases an app offers in its library
rem and, with --publish, publishes them as configs\Library.inix allows (publishing=dry by default). Its log goes to the
rem project's logs folder.
python "%~dp0publishLibrary.py" %*
exit /b %errorlevel%
