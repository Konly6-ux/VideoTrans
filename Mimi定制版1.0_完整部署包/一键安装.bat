@echo off
chcp 65001 >nul
title Mimi定制版1.0 - 一键安装

echo.
echo ========================================
echo    Mimi定制版1.0 - 智能视频翻译配音工具
echo    一键安装程序
echo ========================================
echo.

echo [1/4] 检查Python环境...
python scripts\check_environment.py
if errorlevel 1 (
    echo 环境检查失败！请安装Python 3.9+
    pause
    exit /b 1
)

echo.
echo [2/4] 安装Python依赖...
python -m pip install --upgrade pip
python -m pip install -r tools\requirements_deployment.txt
if errorlevel 1 (
    echo 依赖安装失败！
    pause
    exit /b 1
)

echo.
echo [3/4] 初始化程序配置...
python tools\complete_dependency_installer.py
if errorlevel 1 (
    echo 配置初始化失败！
    pause
    exit /b 1
)

echo.
echo [4/4] 创建桌面快捷方式...
copy scripts\启动程序.bat "%USERPROFILE%\Desktop\Mimi定制版1.0.bat"

echo.
echo ========================================
echo    ✅ 安装完成！
echo    
echo    可以通过以下方式启动程序：
echo    1. 双击桌面快捷方式
echo    2. 运行 启动程序.bat
echo ========================================
echo.
pause
