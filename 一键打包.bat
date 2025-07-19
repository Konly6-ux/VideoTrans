@echo off
chcp 65001 > nul
title Mimi定制版 - 一键打包工具
echo ========================================
echo    Mimi定制版视频翻译程序 - 一键打包
echo ========================================
echo.

echo 🔍 检查Python环境...
python --version
if errorlevel 1 (
    echo ❌ Python未安装或未添加到PATH
    pause
    exit /b 1
)

echo.
echo 📦 检查并安装PyInstaller...
python -m pip install pyinstaller --upgrade

echo.
echo 🚀 开始打包程序...
python build_exe_encoded.py

echo.
echo 📋 打包完成！请查看dist目录
pause 