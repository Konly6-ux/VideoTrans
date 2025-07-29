@echo off
chcp 65001 >nul
title 测试修复后的程序

echo.
echo ========================================
echo    测试修复后的Mimi定制版2.0程序
echo ========================================
echo.

cd /d "%~dp0dist\Mimi定制版2.0_安装包"

echo 🔍 检查文件完整性...
if exist "videotrans\language\zh.json" (
    echo ✅ videotrans/language目录存在
) else (
    echo ❌ videotrans/language目录缺失
    pause
    exit /b 1
)

if exist "admin_tools\__init__.py" (
    echo ✅ admin_tools模块存在
) else (
    echo ❌ admin_tools模块缺失
    pause
    exit /b 1
)

if exist "deployment\server\app_local.py" (
    echo ✅ 授权服务器文件存在
) else (
    echo ❌ 授权服务器文件缺失
    pause
    exit /b 1
)

echo.
echo 🚀 启动授权服务器...
cd deployment\server
start "Mimi授权服务器" cmd /c "python app_local.py"
echo ✅ 授权服务器已启动（后台运行）

echo.
echo ⏳ 等待服务器启动...
timeout /t 3 /nobreak >nul

echo.
echo 🎯 测试主程序...
cd ..\..
echo 正在启动主程序，请观察是否还有错误...
"Mimi定制版2.0.exe"

echo.
echo 主程序测试完成
pause 