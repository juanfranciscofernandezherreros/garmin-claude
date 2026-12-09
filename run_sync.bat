@echo off
rem Ejecución sin ventana (no programada). Los scripts ya escriben su propio registro en sync.log;
rem la salida de consola va a otro fichero para no bloquear sync.log (PermissionError).
rem Necesita el PostgreSQL local encendido: ahí están los datos y el plan (spec 0091).
rem Solo sincroniza Garmin Connect y baja los detalles: no genera ni compila nada (spec 0095).
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
".venv\Scripts\python.exe" backend\app\cli\garmin_sync.py >> sync_output.log 2>&1
".venv\Scripts\python.exe" backend\app\cli\garmin_details.py >> sync_output.log 2>&1
