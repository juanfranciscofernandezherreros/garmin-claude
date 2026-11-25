@echo off
rem Doble clic: levanta la base de datos, sincroniza Garmin, baja detalles, carga la base de datos,
rem regenera el dashboard, compila la APK (y la instala si hay un móvil conectado) y abre el dashboard. (run_sync.bat hace lo mismo sin ventana ni apertura; no está programado.)
rem Si Docker no está disponible, avisa y sigue: el dashboard se genera desde data/ (spec 0031).
rem Si faltan Node, Java o el SDK de Android, avisa y sigue: la web ya está generada (spec 0032).
rem El paso 7 compila la app nativa en Kotlin (android/) con los mismos datos (spec 0033).
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PY=.venv\Scripts\python.exe
set BD=1
title Actualizando dashboard Garmin

echo.
echo [1/7] Levantando la base de datos PostgreSQL (Docker)...
"%PY%" cargar_bd.py --preparar
where docker >nul 2>&1 || goto :sinbd
docker compose up -d --wait || goto :sinbd
goto :sync
:sinbd
set BD=0
echo *** Aviso: la base de datos no está disponible (¿Docker Desktop está arrancado?).
echo *** Sigo sin ella: el dashboard se genera igual desde data\.

:sync
echo.
echo [2/7] Sincronizando con Garmin Connect...
"%PY%" garmin_sync.py || goto :error

echo.
echo [3/7] Descargando detalles de actividades nuevas...
"%PY%" garmin_details.py || goto :error

echo.
echo [4/7] Cargando los datos en la base de datos...
if "%BD%"=="1" (
  "%PY%" cargar_bd.py || echo *** Aviso: la carga en la base de datos ha fallado ^(mira sync.log^). Sigo.
) else (
  echo Saltado: la base de datos no está disponible.
)

echo.
echo [5/7] Generando el dashboard...
"%PY%" build_dashboard.py || goto :error

echo.
echo [6/7] Compilando la APK de Android (mismo dashboard)...
powershell -NoProfile -ExecutionPolicy Bypass -File "apk\compilar.ps1" || echo *** Aviso: la APK no está al día ^(mira el mensaje de arriba^). La web sí lo está.

echo.
echo [7/7] Compilando la app nativa en Kotlin (mismos datos)...
powershell -NoProfile -ExecutionPolicy Bypass -File "android\compilar.ps1" || echo *** Aviso: la app nativa no está al día ^(mira el mensaje de arriba^). La web sí lo está.

echo.
echo Listo. Abriendo el dashboard...
start "" "%~dp0dashboard.html"
timeout /t 5 >nul
exit /b 0

:error
echo.
echo *** Algo ha fallado (mira el mensaje de arriba y sync.log). ***
pause
exit /b 1
