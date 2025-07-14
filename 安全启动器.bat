@echo off
chcp 65001 > nul
title Mimi定制版1.0 - 安全启动器

echo 🚀 Mimi定制版1.0 安全启动器
echo ======================================
echo.

REM 设置环境变量
set PYTHONIOENCODING=utf-8
set PYGAME_HIDE_SUPPORT_PROMPT=1
set TF_CPP_MIN_LOG_LEVEL=2

REM 检查管理员权限
net session >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ 检测到管理员权限，启用COM修复
    python stability_enhancer.py --fix-com
) else (
    echo ⚠️ 非管理员权限，跳过COM修复
)

REM 优化启动参数
echo 🔍 优化Python环境...
python stability_enhancer.py --optimize-env

REM 启动主程序
echo ✅ 启动主程序...
python sp.py --safe-mode

if %errorlevel% neq 0 (
    echo.
    echo ❌ 程序异常退出，启动调试模式...
    python sp.py --debug
)

echo.
echo 程序已退出，按任意键关闭...
pause > nul
