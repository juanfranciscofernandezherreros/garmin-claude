@echo off
rem Doble clic: sincroniza Garmin Connect con la base local y baja los detalles de las actividades nuevas.
rem (run_sync.bat hace lo mismo sin ventana; no está programado.) Solo sincroniza: no genera ni compila nada.
rem Necesita el PostgreSQL local encendido: ahí están los datos y el plan (spec 0091).
rem Para ver los datos, abre "Abrir dashboard.bat" (specs 0089, 0091 y 0095).
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PY=.venv\Scripts\python.exe
title Sincronizando Garmin

echo.
echo [1/2] Sincronizando con Garmin Connect...
"%PY%" backend\app\cli\garmin_sync.py || goto :error

echo.
echo [2/2] Descargando detalles de actividades nuevas...
"%PY%" backend\app\cli\garmin_details.py || goto :error

echo.
echo Listo. Para ver los datos, abre "Abrir dashboard.bat".
timeout /t 5 >nul
exit /b 0

:error
echo.
echo *** Algo ha fallado (mira el mensaje de arriba y sync.log). ***
pause
exit /b 1
