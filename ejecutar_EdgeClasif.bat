@echo off
chcp 65001 >nul
title EdgeClasif v2.0 - Grupo 3
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] No se encontro Python. Instale Python desde python.org
  echo y marque "Add Python to PATH" durante la instalacion.
  pause & exit /b 1
)
python -c "import matplotlib" >nul 2>nul
if errorlevel 1 (
  echo Instalando dependencias por primera vez, espere...
  python -m pip install -r requirements.txt
)
python app_gui.py
