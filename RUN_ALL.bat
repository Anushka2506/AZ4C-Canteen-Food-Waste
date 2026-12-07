@echo off
set /p INVITE_EMAIL=Enter the email address your AZ4C invitation was sent to:
python data\generate.py --me "%INVITE_EMAIL%"
if errorlevel 1 pause & exit /b 1
python -m pip install -r requirements.txt
if errorlevel 1 pause & exit /b 1
python -m pytest
if errorlevel 1 pause & exit /b 1
python research_run.py
if errorlevel 1 pause & exit /b 1
python sql\load_db.py
if errorlevel 1 pause & exit /b 1
python sql\run_queries.py
pause
