@echo off
rem Kriptogram oyununu tek tikla acar (Windows). Bu dosya arayuz.py ile ayni klasorde olmali.
cd /d "%~dp0"

set "PY="
if exist "%USERPROFILE%\anaconda3\python.exe" set "PY=%USERPROFILE%\anaconda3\python.exe"
if not defined PY if exist "%USERPROFILE%\miniconda3\python.exe" set "PY=%USERPROFILE%\miniconda3\python.exe"
if not defined PY if exist "C:\ProgramData\anaconda3\python.exe" set "PY=C:\ProgramData\anaconda3\python.exe"
if not defined PY if exist "C:\ProgramData\miniconda3\python.exe" set "PY=C:\ProgramData\miniconda3\python.exe"
if not defined PY where py >nul 2>nul && set "PY=py"
if not defined PY where python >nul 2>nul && set "PY=python"

if not defined PY (
    echo Python bulunamadi. Python veya Anaconda kurulu olmali.
    pause
    exit /b 1
)

"%PY%" arayuz.py
if errorlevel 1 (
    echo.
    echo Oyun acilamadi. arayuz.py ve main.py ayni klasorde mi?
    pause
)
