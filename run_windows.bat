@echo off
cd /d "%~dp0"
if not exist .venv python -m venv .venv
call .venv\Scripts\activate
pip install -r requirements.txt || goto :end
python -m ml.train || goto :end
set /p ADMIN_PASSWORD=Choose an admin password: 
echo Open http://127.0.0.1:5000
python app.py
:end
pause
