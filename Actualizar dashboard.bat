@echo off
rem Doble clic: sincroniza Garmin, baja detalles, regenera el dashboard y lo abre.
rem (La tarea programada de las 07:00 sigue usando run_sync.bat, que no abre nada.)
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PY=.venv\Scripts\python.exe
title Actualizando dashboard Garmin

echo.
echo [1/3] Sincronizando con Garmin Connect...
"%PY%" garmin_sync.py || goto :error

echo.
echo [2/3] Descargando detalles de actividades nuevas...
"%PY%" garmin_details.py || goto :error

echo.
echo [3/3] Generando el dashboard...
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
