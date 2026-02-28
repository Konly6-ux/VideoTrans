@echo off
chcp 65001 >nul
title VideoTrans 依赖安装器（精确版本）
color 0E

echo ========================================
echo    VideoTrans 依赖安装器（精确版本）
echo ========================================
echo.
echo [提示] 此脚本将安装与开发环境完全相同的依赖版本
echo [提示] 这可能需要 10-30 分钟，请耐心等待
echo [提示] 建议在网络良好的环境下运行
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
%PYTHON_EXE% --version
echo.

:: 检查 requirements_exact.txt
echo [步骤 2/3] 检查依赖文件...
if not exist "requirements_exact.txt" (
    echo [错误] 未找到 requirements_exact.txt
    echo [提示] 请确保该文件与此脚本在同一目录
    pause
    exit /b 1
)
echo [成功] 找到依赖文件: requirements_exact.txt
echo.

:: 运行 Python 安装脚本
echo [步骤 3/3] 开始安装依赖...
%PYTHON_EXE% 用户端依赖安装器.py

echo.
echo 按任意键退出...
pause >nul
exit /b 0
