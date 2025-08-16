@echo off
echo 正在安装CUDA环境...

REM 检查是否已安装CUDA
where nvcc >nul 2>nul
if %errorlevel% == 0 (
    echo CUDA已安装，版本:
    nvcc --version
    goto :check_pytorch
)

echo CUDA未安装，正在下载...

REM 下载CUDA Toolkit
echo 请访问以下链接下载CUDA Toolkit 12.1:
echo https://developer.nvidia.com/cuda-12-1-0-download-archive
echo.
echo 下载完成后，请手动安装，然后重新运行此脚本
pause
exit /b 1

:check_pytorch
echo.
echo 检查PyTorch...
python -c "import torch; print('PyTorch版本:', torch.__version__); print('CUDA可用:', torch.cuda.is_available())" 2>nul
if %errorlevel% == 0 (
    echo PyTorch已安装
) else (
    echo PyTorch未安装，正在安装GPU版本...
    pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121
)

echo.
echo CUDA环境配置完成！
echo 请重启程序以启用GPU加速
pause
