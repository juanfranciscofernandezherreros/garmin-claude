@echo off
rem Ejecución sin ventana (no programada). Los scripts ya escriben su propio registro en sync.log;
rem la salida de consola va a otro fichero para no bloquear sync.log (PermissionError).
rem Levanta la base de datos (spec 0031); si Docker no está disponible lo anota y sigue sin ella.
rem Al final compila la APK con el mismo dashboard (spec 0032) y la app nativa en Kotlin (spec 0033);
rem si fallan, queda en el log y la web ya está generada.
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set BD=1
".venv\Scripts\python.exe" cargar_bd.py --preparar >> sync_output.log 2>&1
docker compose up -d --wait >> sync_output.log 2>&1 || set BD=0
if "%BD%"=="0" echo Aviso: base de datos no disponible, se sigue sin ella >> sync_output.log
".venv\Scripts\python.exe" garmin_sync.py >> sync_output.log 2>&1
".venv\Scripts\python.exe" garmin_details.py >> sync_output.log 2>&1
if "%BD%"=="1" ".venv\Scripts\python.exe" cargar_bd.py >> sync_output.log 2>&1
".venv\Scripts\python.exe" build_dashboard.py >> sync_output.log 2>&1
powershell -NoProfile -ExecutionPolicy Bypass -File "apk\compilar.ps1" >> sync_output.log 2>&1
powershell -NoProfile -ExecutionPolicy Bypass -File "android\compilar.ps1" >> sync_output.log 2>&1
