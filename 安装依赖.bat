@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title VideoTrans 安装依赖
color 0E

echo ========================================
echo    VideoTrans 依赖安装
echo ========================================
echo.

:: 查找 Python
set PYTHON_EXE=

:: 方法 1: 尝试 PATH 中的 Python
for %%p in (python.exe python3.exe py.exe) do (
    where %%p >nul 2>&1
    if !errorlevel! equ 0 (
        set PYTHON_EXE=%%p
        goto :found_python
    )
)

:: 方法 2: 检查常见安装路径
for %%d in (
    "C:\Python311\python.exe"
    "C:\Python310\python.exe"
    "C:\Python39\python.exe"
    "C:\Python38\python.exe"
) do (
    if exist %%d (
        set PYTHON_EXE=%%~d
        goto :found_python
    )
)

:: 方法 3: 检查用户目录
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
    set PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python311\python.exe
    goto :found_python
)
if exist "%LOCALAPPDATA%\Programs\Python\Python310\python.exe" (
    set PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python310\python.exe
    goto :found_python
)
if exist "%LOCALAPPDATA%\Programs\Python\Python39\python.exe" (
    set PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python39\python.exe
    goto :found_python
)
if exist "%LOCALAPPDATA%\Programs\Python\Python38\python.exe" (
    set PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python38\python.exe
    goto :found_python
)

:: 方法 4: 检查 AppData\Local\Programs
for /d %%d in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if exist "%%d\python.exe" (
        set PYTHON_EXE=%%d\python.exe
        goto :found_python
    )
)

:: 未找到 Python
echo [错误] 未找到 Python！
echo.
echo 请先安装 Python 3.8+ 并添加到 PATH
echo 或确保 Python 安装在以下位置之一：
echo   - C:\Python3XX\
echo   - %LOCALAPPDATA%\Programs\Python\Python3XX\
echo.
pause
exit /b 1

:found_python
echo [成功] 找到 Python: %PYTHON_EXE%
"%PYTHON_EXE%" --version
echo.

:: 切换到脚本所在目录
cd /d "%~dp0"

:: 运行安装脚本
if exist "install.py" (
    echo [运行] install.py
    echo.
    "%PYTHON_EXE%" "install.py"
) else if exist "requirements.txt" (
    echo [运行] pip install -r requirements.txt
    echo.
    "%PYTHON_EXE%" -m pip install -r "requirements.txt"
    echo.
    echo ========================================
    echo    安装完成
    echo ========================================
    pause
) else (
    echo [错误] 未找到安装脚本或 requirements.txt
    echo.
    pause
    exit /b 1
)
