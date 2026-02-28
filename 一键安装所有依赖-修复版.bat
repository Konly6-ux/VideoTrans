@echo off
chcp 65001 >nul
title VideoTrans 依赖安装器（修复版）
color 0E

echo ========================================
echo    VideoTrans 依赖安装器（修复版）
echo ========================================
echo.
echo [提示] 此脚本将自动修复 pip 问题并安装所有依赖
echo [提示] 这可能需要 10-30 分钟，请耐心等待
echo [提示] 建议在网络良好的环境下运行
echo.
echo [特性]
echo   • 自动检测并修复 pip 问题
echo   • 使用与开发环境完全相同的依赖版本
echo   • 详细的安装进度和错误提示
echo.

:: 检查是否以管理员权限运行
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [警告] 未以管理员权限运行
    echo [建议] 右键选择"以管理员身份运行"以获得最佳效果
    echo.
    choice /C YN /M "是否继续（不推荐）"
    if !errorlevel! equ 2 exit /b 1
    echo.
)

:: 查找 Python
echo [步骤 1/3] 正在查找 Python...
set PYTHON_EXE=
for %%p in (python.exe python3.exe py.exe) do (
    where %%p >nul 2>&1
    if !errorlevel! equ 0 (
        set PYTHON_EXE=%%p
        goto :found_python
    )
)

:: 检查常见安装路径（不带引号）
for %%d in (C:\Python311\python.exe C:\Python310\python.exe C:\Python39\python.exe) do (
    if exist "%%d" (
        set PYTHON_EXE=%%d
        goto :found_python
    )
)

:: 检查用户目录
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

echo [错误] 未找到 Python！
echo.
echo [解决方案]
echo 1. 下载并安装 Python 3.8 或更高版本
echo 2. 下载地址: https://www.python.org/downloads/
echo 3. 安装时务必勾选 "Add Python to PATH"
echo.
pause
exit /b 1

:found_python
echo [成功] 找到 Python: %PYTHON_EXE%
"%PYTHON_EXE%" --version
echo.

:: 检查依赖文件
echo [步骤 2/3] 检查依赖文件...
if not exist "requirements.txt" (
    echo [错误] 未找到 requirements.txt
    echo [提示] 请确保该文件与此脚本在同一目录
    pause
    exit /b 1
)
echo [成功] 找到依赖文件: requirements.txt
echo.

:: 检查安装脚本
if not exist "修复pip并安装依赖.py" (
    echo [错误] 未找到 修复pip并安装依赖.py
    echo [提示] 请确保该文件与此脚本在同一目录
    pause
    exit /b 1
)
echo [成功] 找到安装脚本: 修复pip并安装依赖.py
echo.

:: 运行安装脚本
echo [步骤 3/3] 开始安装...
echo.
"%PYTHON_EXE%" 修复pip并安装依赖.py

echo.
echo 按任意键退出...
pause >nul
exit /b 0
