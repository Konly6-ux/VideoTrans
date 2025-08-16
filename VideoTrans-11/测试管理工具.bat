@echo off
chcp 65001 >nul
title 测试管理工具

echo.
echo ========================================
echo    测试修复后的Mimi管理工具2.0
echo ========================================
echo.

cd /d "%~dp0dist\Mimi定制版2.0_安装包"

echo 🔍 检查管理工具文件...
if exist "admin_tools\__init__.py" (
    echo ✅ admin_tools模块存在
) else (
    echo ❌ admin_tools模块缺失
    pause
    exit /b 1
)

if exist "admin_tools\admin_tools_gui.py" (
    echo ✅ admin_tools_gui.py存在
) else (
    echo ❌ admin_tools_gui.py缺失
    pause
    exit /b 1
)

if exist "admin_tools_gui.py" (
    echo ✅ 根目录admin_tools_gui.py存在
) else (
    echo ❌ 根目录admin_tools_gui.py缺失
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
echo 🎯 测试管理工具...
cd ..\..
echo 正在启动管理工具，请观察是否还有错误...
echo 管理员密码: 42068654891
"Mimi管理工具2.0.exe"

echo.
echo 管理工具测试完成
pause 