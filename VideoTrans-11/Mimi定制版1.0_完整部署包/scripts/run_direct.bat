@echo off
chcp 65001 >nul
echo [START] Mimi定制版1.0 直接启动器
echo ================================================

REM 设置环境变量
set KMP_DUPLICATE_LIB_OK=True
set PYTORCH_ENABLE_MPS_FALLBACK=1
set TOKENIZERS_PARALLELISM=false
set CUDA_LAUNCH_BLOCKING=1
set TORCH_USE_CUDA_DSA=1
set PYTHONUNBUFFERED=1

echo [CONFIG] 环境变量设置完成

REM 直接启动程序，不使用调试器
echo [START] 启动主程序...
python sp.py

if errorlevel 1 (
    echo [ERROR] 程序启动失败
    echo [TIP] 请检查Python环境和依赖包
    pause
    exit /b 1
)

echo [OK] 程序正常退出
pause 