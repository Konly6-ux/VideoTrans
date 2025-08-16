@echo off
chcp 65001 > nul
title Mimi定制版1.0 - Windows启动器

echo [START] Mimi定制版1.0 Windows启动器
echo ======================================
echo.

REM 设置环境变量
set PYTHONIOENCODING=utf-8
set PYGAME_HIDE_SUPPORT_PROMPT=1
set TF_CPP_MIN_LOG_LEVEL=2
set KMP_DUPLICATE_LIB_OK=True
set PYTORCH_ENABLE_MPS_FALLBACK=1
set TOKENIZERS_PARALLELISM=false

REM 直接启动主程序
echo [OK] 启动主程序...
python sp.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] 程序异常退出，启动调试模式...
    python sp.py --debug
)

echo.
echo 程序已退出，按任意键关闭...
pause > nul
