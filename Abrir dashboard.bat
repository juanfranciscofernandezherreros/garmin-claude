@echo off
rem Abre el dashboard (API y frontend en este ordenador, specs 0089 y 0091). Deja la ventana abierta mientras lo uses.
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
title Dashboard Garmin (no cerrar mientras lo uses)
".venv\Scripts\python.exe" backend\app\cli\servidor_local.py --abrir
if errorlevel 1 pause
