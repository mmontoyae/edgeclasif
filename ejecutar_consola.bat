@echo off
chcp 65001 >nul
title EdgeClasif v2.0 (consola) - Grupo 3
cd /d "%~dp0"
python -c "import matplotlib" >nul 2>nul || python -m pip install -r requirements.txt
python main.py
pause
