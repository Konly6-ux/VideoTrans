@echo off
chcp 65001 >nul
echo 🚀 Mimi定制版1.0 简化启动器
echo ================================================

REM 设置环境变量
set KMP_DUPLICATE_LIB_OK=True
set PYTORCH_ENABLE_MPS_FALLBACK=1
set TOKENIZERS_PARALLELISM=false
set CUDA_LAUNCH_BLOCKING=1
set TORCH_USE_CUDA_DSA=1

echo 🔧 环境变量设置完成

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python未安装或不在PATH中
    pause
    exit /b 1
)

echo ✅ Python环境检查通过

REM 启动程序
echo 🚀 启动主程序...
echo 💡 选择启动方式:
echo   1. 稳定启动 (推荐)
echo   2. 快速启动
echo   3. 原始启动
echo.

set /p choice="请选择启动方式 (1-3): "

if "%choice%"=="1" (
    echo 🚀 使用稳定启动方式...
    python stable_start.py
) else if "%choice%"=="2" (
    echo 🚀 使用快速启动方式...
    python quick_start.py
) else if "%choice%"=="3" (
    echo 🚀 使用原始启动方式...
    python sp.py
) else (
    echo 🚀 使用默认稳定启动方式...
    python stable_start.py
)

if errorlevel 1 (
    echo ❌ 程序启动失败
    echo 💡 尝试备用启动方式...
    python sp.py
)

pause 