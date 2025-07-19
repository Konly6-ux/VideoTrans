@echo off
chcp 65001 >nul
title Mimi定制版 - 简单启动

echo.
echo ========================================
echo         Mimi定制版 - 简单启动
echo ========================================
echo.

echo 🔍 检测Python环境...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python未安装或未添加到PATH
    echo 请先安装Python 3.8+
    pause
    exit /b 1
)

echo.
echo 🚀 启动Mimi定制版...
echo.

REM 直接运行Python程序
python sp.py

echo.
echo 程序已退出
pause 