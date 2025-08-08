@echo off
chcp 65001 >nul
title VideoTrans CUDA 自动安装程序

echo.
echo ========================================
echo    VideoTrans CUDA 自动安装程序
echo ========================================
echo.

REM 检查管理员权限
net session >nul 2>&1
if %errorLevel% == 0 (
    echo ✅ 已获得管理员权限
) else (
    echo ❌ 需要管理员权限运行此程序
    echo 💡 请右键点击此文件，选择"以管理员身份运行"
    pause
    exit /b 1
)

echo.
echo 🚀 开始安装CUDA环境...
echo.

REM 检查Python环境
echo 检查Python环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python未安装或未添加到PATH
    echo 请先安装Python 3.8或更高版本
    pause
    exit /b 1
)
echo ✅ Python环境正常
echo.

REM 检查pip环境
echo 检查pip环境...
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ pip未安装或未添加到PATH
    pause
    exit /b 1
)
echo ✅ pip环境正常
echo.

REM 检查CUDA安装脚本是否存在
if not exist "cuda_complete_installer.py" (
    echo ❌ CUDA安装脚本不存在: cuda_complete_installer.py
    echo 请确保脚本文件在当前目录中
    pause
    exit /b 1
)
echo ✅ 找到CUDA安装脚本
echo.

REM 运行Python安装脚本
echo 开始运行CUDA完整自动安装脚本...
python "cuda_complete_installer.py"

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo    ✅ 安装成功！
    echo ========================================
    echo.
    echo 🎉 CUDA环境安装完成！
    echo 💡 建议重启计算机以确保所有设置生效
    echo.
) else (
    echo.
    echo ========================================
    echo    ❌ 安装失败！
    echo ========================================
    echo.
    echo ⚠️ CUDA环境安装过程中出现错误
    echo 💡 请检查错误信息并重试
    echo.
)

pause 