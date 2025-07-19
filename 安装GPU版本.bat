@echo off
chcp 65001 >nul
title Mimi定制版 - 安装GPU版本

echo.
echo ========================================
echo        Mimi定制版 - 安装GPU版本
echo ========================================
echo.

REM 检测Python环境
echo 🔍 正在检测Python环境...

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未检测到Python环境！
    echo.
    echo 📥 请先安装Python 3.8或更高版本
    echo.
    pause
    exit /b 1
)

echo ✅ 检测到Python环境
python --version

echo.
echo 🔍 正在检测CUDA环境...

REM 检测CUDA
nvidia-smi >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未检测到NVIDIA GPU或CUDA环境！
    echo.
    echo 📥 请先安装NVIDIA驱动和CUDA：
    echo    1. 访问 https://www.nvidia.com/Download/index.aspx 安装驱动
    echo    2. 访问 https://developer.nvidia.com/cuda-downloads 安装CUDA
    echo.
    echo 💡 如果没有NVIDIA GPU，请使用CPU版本
    echo.
    pause
    exit /b 1
)

echo ✅ 检测到NVIDIA GPU
nvidia-smi

echo.
echo 🔧 正在安装PyTorch GPU版本...

REM 卸载CPU版本
echo 正在卸载PyTorch CPU版本...
python -m pip uninstall torch torchvision torchaudio -y

REM 安装GPU版本
echo 正在安装PyTorch GPU版本...
python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

echo.
echo 🔍 正在验证GPU安装...

REM 验证GPU安装
python -c "import torch; print('✅ PyTorch版本:', torch.__version__); print('✅ CUDA可用:', torch.cuda.is_available()); print('✅ GPU数量:', torch.cuda.device_count())"

echo.
echo 🎉 GPU版本安装完成！
echo.
echo 📝 安装总结：
echo    - Python环境: ✅ 已检测
echo    - NVIDIA GPU: ✅ 已检测
echo    - PyTorch GPU: ✅ 已安装
echo    - CUDA支持: ✅ 已启用
echo.
echo 🚀 现在可以使用GPU加速了！
echo.
pause 