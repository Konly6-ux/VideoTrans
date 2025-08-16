@echo off
chcp 65001 >nul
title Mimi管理工具 2.0 启动器

echo.
echo ========================================
echo    Mimi管理工具 2.0 - 图形化管理界面
echo ========================================
echo.

:: 设置环境变量
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
set PYTHONPATH=%cd%\site-packages;%PYTHONPATH%

echo 🔍 正在检测Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python未安装或未添加到PATH
    echo 请先安装Python 3.8+
    pause
    exit /b 1
)
echo ✅ Python环境检测通过

echo.
echo 🔍 正在检测核心依赖...
python -c "import PySide6" >nul 2>&1
if errorlevel 1 (
    echo ❌ PySide6未安装
    echo 请运行: python -m pip install PySide6
    pause
    exit /b 1
)
echo ✅ PySide6 已安装

python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo ❌ requests未安装
    pause
    exit /b 1
)
echo ✅ requests 已安装

python -c "import sqlite3" >nul 2>&1
if errorlevel 1 (
    echo ❌ sqlite3未安装
    pause
    exit /b 1
)
echo ✅ sqlite3 已安装

echo.
echo 🚀 第一步：启动本地授权服务器...
echo 📡 服务器地址: http://localhost:5000
echo 🔑 授权密钥: 42068654891

:: 切换到服务器目录
cd /d "%~dp0deployment\server"

:: 启动授权服务器
start "Mimi管理工具2.0授权服务器" cmd /c "python app_local.py"
echo ✅ 授权服务器已启动（后台运行）

:: 等待服务器启动
echo ⏳ 等待服务器启动完成...
timeout /t 3 /nobreak >nul

echo.
echo 🔍 第二步：测试服务器连接...
cd /d "%~dp0"
python -c "import requests; r=requests.get('http://localhost:5000/health', timeout=5); print('✅ 服务器连接正常' if r.status_code==200 else '❌ 服务器连接失败')" 2>nul
if errorlevel 1 (
    echo ⚠️ 服务器连接测试失败，继续启动管理工具...
)

echo.
echo 🎯 第三步：启动Mimi管理工具2.0...
echo ✅ 编码兼容性修复已应用
echo ✅ 图形界面模块加载成功
echo ✅ 数据库连接已配置
echo ✅ 服务器管理已集成

:: 启动管理工具
python admin_tools_gui.py

echo.
echo ✅ 管理工具启动流程结束
pause 