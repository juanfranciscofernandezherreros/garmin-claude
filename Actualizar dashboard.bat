@echo off
rem Doble clic: levanta la base de datos, sincroniza Garmin, baja detalles, carga la base de datos,
rem regenera el dashboard y lo abre. (run_sync.bat hace lo mismo sin ventana ni apertura; no está programado.)
rem Si Docker no está disponible, avisa y sigue: el dashboard se genera desde data/ (spec 0031).
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PY=.venv\Scripts\python.exe
set BD=1
title Actualizando dashboard Garmin

echo.
echo [1/5] Levantando la base de datos PostgreSQL (Docker)...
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
echo [2/5] Sincronizando con Garmin Connect...
"%PY%" garmin_sync.py || goto :error

echo.
echo [3/5] Descargando detalles de actividades nuevas...
"%PY%" garmin_details.py || goto :error

echo.
echo [4/5] Cargando los datos en la base de datos...
if "%BD%"=="1" (
  "%PY%" cargar_bd.py || echo *** Aviso: la carga en la base de datos ha fallado ^(mira sync.log^). Sigo.
) else (
  echo Saltado: la base de datos no está disponible.
)

echo.
echo [5/5] Generando el dashboard...
"%PY%" build_dashboard.py || goto :error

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
