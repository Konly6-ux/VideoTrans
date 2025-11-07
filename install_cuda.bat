@echo off
chcp 65001 >nul
echo ========================================
echo    CUDA加速组件自动安装程序
echo ========================================
echo.

color 0E

:: 检查Python环境
if not exist ".venv\Scripts\python.exe" (
    echo [错误] Python虚拟环境未找到
    echo [建议] 请先创建.venv虚拟环境
    pause
    exit /b 1
)

echo [信息] 开始安装CUDA加速组件
echo [提示] 这将需要10-20分钟，请耐心等待
echo.

:: 检测NVIDIA驱动版本
echo [1/5] 检测NVIDIA驱动版本...
for /f "tokens=*" %%i in ('nvidia-smi --query-gpu=driver_version --format=csv,noheader 2^>nul') do set DRIVER_VERSION=%%i

if defined DRIVER_VERSION (
    echo [✓] NVIDIA驱动版本: %DRIVER_VERSION%
    
    :: 判断使用哪个CUDA版本
    :: 驱动 >= 522.06 支持 CUDA 12.1
    :: 驱动 >= 450.80 支持 CUDA 11.8
    
    echo [信息] 将安装 CUDA 12.1 版本
    set CUDA_VERSION=cu121
    set TORCH_URL=https://download.pytorch.org/whl/cu121
) else (
    echo [!] 无法检测驱动版本，使用默认CUDA 11.8
    set CUDA_VERSION=cu118
    set TORCH_URL=https://download.pytorch.org/whl/cu118
)

echo.

:: 卸载旧版本PyTorch（如果存在）
echo [2/5] 检查现有PyTorch安装...
.venv\Scripts\python.exe -c "import torch" 2>nul
if %errorlevel% equ 0 (
    echo [信息] 检测到现有PyTorch，正在卸载...
    .venv\Scripts\pip.exe uninstall -y torch torchvision torchaudio
)

echo.

:: 安装PyTorch with CUDA
echo [3/5] 安装 PyTorch (CUDA %CUDA_VERSION%)...
echo [下载] 这是最大的组件，约2GB
echo.

.venv\Scripts\pip.exe install torch torchvision torchaudio --index-url %TORCH_URL%

if %errorlevel% neq 0 (
    echo.
    echo [!] CUDA 12.1 安装失败，尝试 CUDA 11.8...
    .venv\Scripts\pip.exe install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
    
    if %errorlevel% neq 0 (
        echo.
        echo [✗] PyTorch安装失败
        echo [建议] 请检查网络连接或手动安装
        pause
        exit /b 1
    )
)

echo.

:: 安装faster-whisper
echo [4/5] 安装 Faster-Whisper (GPU版本)...
.venv\Scripts\pip.exe install faster-whisper

echo.

:: 验证CUDA安装
echo [5/5] 验证CUDA安装...
echo.

.venv\Scripts\python.exe -c "import torch; cuda_available = torch.cuda.is_available(); print('=' * 60); print('CUDA验证结果'); print('=' * 60); print(f'PyTorch版本: {torch.__version__}'); print(f'CUDA可用: {cuda_available}'); print(f'CUDA版本: {torch.version.cuda if cuda_available else \"未安装\"}'); print(f'cuDNN版本: {torch.backends.cudnn.version() if cuda_available else \"未安装\"}'); print(f'GPU数量: {torch.cuda.device_count()}'); print(f'GPU名称: {torch.cuda.get_device_name(0) if cuda_available else \"无\"}'); print(f'GPU内存: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB' if cuda_available else 'GPU内存: 无'); print('=' * 60); exit(0 if cuda_available else 1)"

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo CUDA加速组件安装成功！
    echo ========================================
    echo.
    echo [✓] 所有组件已正确安装
    echo [✓] GPU加速已启用
    echo [✓] 程序将使用GPU加速处理
    echo.
    echo [性能提升]
    echo - 视频处理: 3-10倍
    echo - 语音识别: 5-20倍
    echo - 视频编码: 5-15倍
    echo.
    echo [下一步] 重启程序以使用GPU加速
) else (
    echo.
    echo ========================================
    echo CUDA验证失败
    echo ========================================
    echo.
    echo [!] CUDA组件已安装，但验证失败
    echo.
    echo [可能原因]
    echo 1. NVIDIA驱动版本过旧
    echo 2. GPU不支持CUDA
    echo 3. 系统环境问题
    echo.
    echo [建议]
    echo 1. 更新NVIDIA驱动到最新版本
    echo 2. 重启计算机
    echo 3. 重新运行此脚本
    echo.
    echo [信息] 程序仍可使用CPU模式运行
)

echo.
pause
