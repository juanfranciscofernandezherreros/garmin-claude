@echo off
rem Ejecución sin ventana (no programada). Los scripts ya escriben su propio registro en sync.log;
rem la salida de consola va a otro fichero para no bloquear sync.log (PermissionError).
rem Necesita conexión: los datos y el plan están en Supabase (spec 0041).
rem Al final compila la APK con el mismo dashboard (spec 0032) y la app nativa en Kotlin (spec 0033);
rem si fallan, queda en el log y la web ya está generada.
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
".venv\Scripts\python.exe" garmin_sync.py >> sync_output.log 2>&1
".venv\Scripts\python.exe" garmin_details.py >> sync_output.log 2>&1
".venv\Scripts\python.exe" build_dashboard.py >> sync_output.log 2>&1
powershell -NoProfile -ExecutionPolicy Bypass -File "apk\compilar.ps1" >> sync_output.log 2>&1
powershell -NoProfile -ExecutionPolicy Bypass -File "android\compilar.ps1" >> sync_output.log 2>&1
