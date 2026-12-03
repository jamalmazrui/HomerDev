@echo off
rem replyIssues.cmd -- runs replyIssues.py, passing every argument through: post the issue replies approved in notes\IssueReplies.inix.
python "%~dp0replyIssues.py" %*
exit /b %errorlevel%
