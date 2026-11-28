@echo off
rem Abre el dashboard con la pestaña Notas funcionando (spec 0042). Deja la ventana abierta mientras lo uses.
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
title Dashboard Garmin (no cerrar mientras lo uses)
".venv\Scripts\python.exe" notas_local.py --abrir
if errorlevel 1 pause
