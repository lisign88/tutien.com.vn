@echo off
chcp 65001 >nul
title Van Co Tien Do - Game Tu Tien (FastAPI + PostgreSQL)

cd /d "%~dp0"

set "PYTHON_EXE=python"
if exist "%LOCALAPPDATA%\Python\bin\python.exe" (
    set "PYTHON_EXE=%LOCALAPPDATA%\Python\bin\python.exe"
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Dang tao moi truong ao Python (.venv)...
    "%PYTHON_EXE%" -m venv .venv
)

echo [2/3] Dang kiem tra va cai dat thu vien...
".venv\Scripts\python.exe" -m pip install -q -r requirements.txt

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo [Luu y] Da tao file .env tu .env.example. Hay dien DATABASE_URL PostgreSQL cua ban!
)

echo [3/3] Dang khoi dong Game Tu Tien...
".venv\Scripts\python.exe" main.py
pause
