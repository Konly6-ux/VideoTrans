@echo off
chcp 65001 >nul
echo ========================================
echo    NVIDIA GPU 和 CUDA 检测工具
echo ========================================
echo.

color 0B

:: 检测NVIDIA GPU
echo [1/4] 检测NVIDIA GPU...
nvidia-smi >nul 2>&1

if %errorlevel% equ 0 (
    echo [✓] 检测到NVIDIA GPU
    echo.
    echo GPU信息:
    nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader
    echo.
) else (
    echo [✗] 未检测到NVIDIA GPU 或驱动未安装
    echo.
    echo [建议] 请安装NVIDIA显卡驱动
    echo [下载] https://www.nvidia.com/drivers
    echo.
    echo [信息] 程序将使用CPU模式运行
    pause
    exit /b 0
)

:: 检测Python环境
echo [2/4] 检测Python环境...
if exist ".venv\Scripts\python.exe" (
    echo [✓] Python环境正常
) else (
    echo [✗] Python环境未找到
    echo [错误] 请先创建虚拟环境
    pause
    exit /b 1
)

:: 检测PyTorch
echo.
echo [3/4] 检测PyTorch和CUDA...
.venv\Scripts\python.exe -c "import torch; print(f'[✓] PyTorch版本: {torch.__version__}'); print(f'[✓] CUDA可用: {torch.cuda.is_available()}'); print(f'[✓] CUDA版本: {torch.version.cuda if torch.cuda.is_available() else \"未安装\"}'); print(f'[✓] GPU数量: {torch.cuda.device_count()}'); print(f'[✓] GPU名称: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"无\"}')" 2>nul

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo CUDA加速已正确配置！
    echo ========================================
    echo.
    echo [信息] 程序将使用GPU加速
    echo [性能] 处理速度将提升3-10倍
) else (
    echo.
    echo [!] CUDA未正确配置
    echo.
    echo [检测] 您有NVIDIA GPU，但CUDA组件未安装
    echo [影响] 程序将使用CPU模式，速度较慢
    echo.
    echo ========================================
    echo 是否安装CUDA加速组件？
    echo ========================================
    echo.
    echo [大小] 约2GB下载
    echo [时间] 约10-20分钟
    echo [效果] 处理速度提升3-10倍
    echo.
    set /p choice="安装CUDA组件? (Y/N): "
    
    if /i "%choice%"=="Y" goto install
    if /i "%choice%"=="y" goto install
    
    echo.
    echo [跳过] 将使用CPU模式运行
    goto end
)

goto end

:install
echo.
echo [安装] 正在启动CUDA安装程序...
call install_cuda.bat
goto end

:end
echo.
echo [4/4] 检测完成
echo.
pause
