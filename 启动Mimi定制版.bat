@echo off
chcp 65001 >nul
title Mimi定制版 - 启动器

echo.
echo ========================================
echo           Mimi定制版 - 启动器
echo ========================================
echo.

REM 检测Python环境
echo 🔍 正在检测Python环境...

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未检测到Python环境！
    echo.
    echo 📥 请先安装Python 3.8或更高版本：
    echo    1. 访问 https://www.python.org/downloads/
    echo    2. 下载并安装Python 3.8+
    echo    3. 安装时请勾选"Add Python to PATH"
    echo.
    echo 🔧 然后运行"一键安装依赖.bat"安装所有依赖
    echo.
    pause
    exit /b 1
)

echo ✅ 检测到Python环境
python --version

echo.
echo 🔧 正在设置环境变量...

REM 设置环境变量
set WHISPER_ASSETS_PATH=%cd%\site-packages\whisper\assets
set FASTER_WHISPER_ASSETS_PATH=%cd%\site-packages\faster_whisper\assets
set PYTHONPATH=%cd%\site-packages;%PYTHONPATH%

echo ✅ 设置whisper资源路径: %WHISPER_ASSETS_PATH%
echo ✅ 设置faster_whisper资源路径: %FASTER_WHISPER_ASSETS_PATH%
echo ✅ 设置Python路径: %PYTHONPATH%

echo.
echo 🔍 正在验证关键库...

REM 验证关键库
python -c "import whisper; print('✅ whisper库加载成功')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ whisper库未安装，请先运行"一键安装依赖.bat"
    pause
    exit /b 1
)

python -c "import faster_whisper; print('✅ faster_whisper库加载成功')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ faster_whisper库未安装，请先运行"一键安装依赖.bat"
    pause
    exit /b 1
)

python -c "import PySide6; print('✅ PySide6库加载成功')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ PySide6库未安装，请先运行"一键安装依赖.bat"
    pause
    exit /b 1
)

echo.
echo 🚀 启动Mimi定制版...
echo.

REM 启动Python程序
python start_mimi.py

echo.
echo 程序已退出
pause
