@echo off
rem Doble clic: sincroniza Garmin (guarda en la base local), baja los detalles, regenera el dashboard,
rem compila la APK (y la instala si hay un móvil conectado) y abre el dashboard. (run_sync.bat hace lo mismo sin ventana ni apertura; no está programado.)
rem Necesita el PostgreSQL local encendido: ahí están los datos y el plan (spec 0091).
rem Si faltan Node, Java o el SDK de Android, avisa y sigue: la web ya está generada (spec 0032).
rem El paso 5 compila la app nativa en Kotlin (android/) con los mismos datos (spec 0033).
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PY=.venv\Scripts\python.exe
title Actualizando dashboard Garmin

echo.
echo [1/5] Sincronizando con Garmin Connect...
"%PY%" backend\app\cli\garmin_sync.py || goto :error

echo.
echo [2/5] Descargando detalles de actividades nuevas...
"%PY%" backend\app\cli\garmin_details.py || goto :error

echo.
echo [3/5] Generando el dashboard...
"%PY%" backend\app\cli\generar_dashboard.py || goto :error

echo.
echo [4/5] Compilando la APK de Android (mismo dashboard)...
powershell -NoProfile -ExecutionPolicy Bypass -File "apk\compilar.ps1" || echo *** Aviso: la APK no está al día ^(mira el mensaje de arriba^). La web sí lo está.

echo.
echo [5/5] Compilando la app nativa en Kotlin (mismos datos)...
powershell -NoProfile -ExecutionPolicy Bypass -File "android\compilar.ps1" || echo *** Aviso: la app nativa no está al día ^(mira el mensaje de arriba^). La web sí lo está.

echo.
echo Listo. Abriendo el dashboard...
start "" "%~dp0Abrir dashboard.bat"
timeout /t 5 >nul
exit /b 0

:error
echo.
echo *** Algo ha fallado (mira el mensaje de arriba y sync.log). ***
pause
exit /b 1
