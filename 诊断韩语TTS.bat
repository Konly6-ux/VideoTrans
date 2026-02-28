@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title 诊断韩语TTS问题
color 0E

echo ========================================
echo    诊断韩语TTS问题
echo ========================================
echo.

:: 查找 Python
set PYTHON_EXE=

for %%p in (python.exe python3.exe py.exe) do (
    where %%p >nul 2>&1
    if !errorlevel! equ 0 (
        set PYTHON_EXE=%%p
        goto :found_python
    )
)

for %%d in (
    "C:\Python311\python.exe"
    "C:\Python310\python.exe"
) do (
    if exist %%d (
        set PYTHON_EXE=%%~d
        goto :found_python
    )
)

if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python311\python.exe
    goto :found_python
)

for /d %%d in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if exist "%%d\python.exe" (
        set PYTHON_EXE=%%d\python.exe
        goto :found_python
    )
)

echo [错误] 未找到 Python！
pause
exit /b 1

:found_python
echo [成功] 找到 Python: %PYTHON_EXE%
echo.

if not exist "diagnose_korean_tts_issue.py" (
    echo [错误] 未找到 diagnose_korean_tts_issue.py
    pause
    exit /b 1
)

cd /d "%~dp0"
"%PYTHON_EXE%" "diagnose_korean_tts_issue.py"

pause
