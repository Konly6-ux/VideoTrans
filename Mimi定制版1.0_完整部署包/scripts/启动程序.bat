@echo off
chcp 65001 >nul
title Mimi定制版1.0

cd /d "%~dp0.."

echo.
echo ========================================
echo    🎬 Mimi定制版1.0 正在启动...
echo ========================================
echo.

REM 检查核心文件
if not exist "core\sp.py" (
    echo ❌ 程序文件缺失！
    pause
    exit /b 1
)

REM 启动程序
python core\sp.py

if errorlevel 1 (
    echo.
    echo ❌ 程序运行出错！
    echo 请查看错误信息或运行诊断工具
    pause
)
