@echo off
rem Ejecución sin ventana (no programada). Los scripts ya escriben su propio registro en sync.log;
rem la salida de consola va a otro fichero para no bloquear sync.log (PermissionError).
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
".venv\Scripts\python.exe" garmin_sync.py >> sync_output.log 2>&1
".venv\Scripts\python.exe" garmin_details.py >> sync_output.log 2>&1
".venv\Scripts\python.exe" build_dashboard.py >> sync_output.log 2>&1
