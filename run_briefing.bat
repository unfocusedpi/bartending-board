@echo off
cd /d C:\Users\RENTKAR\Desktop\Bartending
call venv\Scripts\activate.bat
python main.py >> logs\scheduler_stdout.log 2>&1
