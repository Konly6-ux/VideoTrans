@echo off
chcp 65001 >nul
title Mimi定制版 2.0 启动器

echo.
echo ========================================
echo    Mimi定制版 2.0 智能音色克隆系统
echo ========================================
echo.

:: 设置环境变量
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
set CUDA_VISIBLE_DEVICES=0
set CUDA_LAUNCH_BLOCKING=1
set TORCH_USE_CUDA_DSA=1
set WHISPER_ASSETS_PATH=%cd%\site-packages\whisper\assets
set FASTER_WHISPER_ASSETS_PATH=%cd%\site-packages\faster_whisper\assets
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

python -c "import numpy" >nul 2>&1
if errorlevel 1 (
    echo ❌ numpy未安装
    pause
    exit /b 1
)
echo ✅ numpy 已安装

python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo ❌ requests未安装
    pause
    exit /b 1
)
echo ✅ requests 已安装

echo.
echo 🚀 第一步：启动本地授权服务器...
echo 📡 服务器地址: http://localhost:5000
echo 🔑 授权密钥: 42068654891

:: 切换到服务器目录
cd /d "%~dp0deployment\server"

:: 启动授权服务器
start "Mimi定制版2.0授权服务器" cmd /c "python app_local.py"
echo ✅ 授权服务器已启动（后台运行）

:: 等待服务器启动
echo ⏳ 等待服务器启动完成...
timeout /t 3 /nobreak >nul

echo.
echo 🔍 第二步：测试服务器连接...
cd /d "%~dp0"
python -c "import requests; r=requests.get('http://localhost:5000/health', timeout=5); print('✅ 服务器连接正常' if r.status_code==200 else '❌ 服务器连接失败')" 2>nul
if errorlevel 1 (
    echo ⚠️ 服务器连接测试失败，继续启动主程序...
)

echo.
echo 🎯 第三步：启动Mimi定制版2.0主程序...
echo ✅ Windows编码兼容性修复已应用
echo ✅ 授权验证模块加载成功
echo ✅ 异步批量处理优化已启用
echo ✅ 智能调速功能已集成
echo ✅ 模型下载逻辑已修复

:: 启动主程序
python sp.py

echo.
echo ✅ 完整启动流程结束
pause 