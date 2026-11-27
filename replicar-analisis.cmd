@echo off
setlocal
cd /d "%~dp0"
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
if not exist .venv\Scripts\python.exe py -3.12 -m venv .venv
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe -m pip install -r analitica\requirements-lock.txt
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe analitica\pipeline.py --offline
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe analitica\verificar.py
if errorlevel 1 exit /b 1
start "" analitica\resultados\informe.html
pause
