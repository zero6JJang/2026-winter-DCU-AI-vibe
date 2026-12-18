@echo off
cd /d "%~dp0"
set PY=C:\Users\ai784\AppData\Local\Python\pythoncore-3.14-64\python.exe
"%PY%" collect.py >> run.log 2>&1 && "%PY%" report.py >> run.log 2>&1 && "%PY%" detail.py >> run.log 2>&1 && "%PY%" report_html.py >> run.log 2>&1
