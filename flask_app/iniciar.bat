@echo off
rem Inicia CounterVault con Flask y abre el navegador en http://127.0.0.1:5000
rem Para cerrarlo: cerrar esta ventana (o Ctrl+C).
cd /d "%~dp0"
set PY=python
python --version >nul 2>&1 || set PY=py
start "" http://127.0.0.1:5000
%PY% run.py
pause
