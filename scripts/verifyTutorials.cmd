@echo off
rem verifyTutorials.cmd -- prove the spoken tutorials match their walks. Runs from the project it sits in, or names one.
python "%~dp0verifyTutorials.py" %*
