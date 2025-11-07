@echo off
chcp 65001 >nul
title Mimi定制版 - CUDA加速一键安装

echo ========================================
echo    Mimi定制版 - CUDA加速一键安装
echo ========================================
echo.
echo 本脚本将为您的系统安装CUDA加速支持
echo 安装后可大幅提升视频处理速度
echo.
echo 按任意键开始安装，或关闭窗口取消...
pause >nul

echo.
echo [1/5] 检测系统环境...
echo.

:: 检测NVIDIA显卡
nvidia-smi >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到NVIDIA显卡或驱动未安装
    echo.
    echo 请先安装NVIDIA显卡驱动：
    echo https://www.nvidia.cn/Download/index.aspx
    echo.
    pause
    exit /b 1
)

echo [成功] 检测到NVIDIA显卡
nvidia-smi --query-gpu=name --format=csv,noheader
echo.

:: 检测Python环境
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到Python环境
    echo 请确保Python已正确安装
    pause
    exit /b 1
)

echo [成功] Python环境正常
python --version
echo.

echo [2/5] 检测CUDA工具包...
echo.

:: 检测CUDA是否已安装
nvcc --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [信息] 检测到已安装的CUDA工具包：
    nvcc --version | findstr "release"
    echo.
    echo 是否继续安装PyTorch CUDA版本？(Y/N)
    set /p continue=
    if /i not "%continue%"=="Y" (
        echo 安装已取消
        pause
        exit /b 0
    )
) else (
    echo [信息] 未检测到CUDA工具包，将安装PyTorch内置CUDA
)

echo.
echo [3/5] 卸载旧版PyTorch（如果存在）...
echo.

pip uninstall -y torch torchvision torchaudio 2>nul
echo [完成] 旧版本已清理
echo.

echo [4/5] 安装PyTorch CUDA版本...
echo.
echo 这可能需要几分钟时间，请耐心等待...
echo.

:: 安装PyTorch CUDA 11.8版本（兼容性最好）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

if %errorlevel% neq 0 (
    echo.
    echo [错误] PyTorch CUDA安装失败
    echo.
    echo 尝试使用国内镜像源重新安装...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 -i https://pypi.tuna.tsinghua.edu.cn/simple
    
    if %errorlevel% neq 0 (
        echo.
        echo [错误] 安装仍然失败，请检查网络连接
        pause
        exit /b 1
    )
)

echo.
echo [成功] PyTorch CUDA版本安装完成
echo.

echo [5/5] 验证CUDA加速...
echo.

:: 创建临时Python脚本验证CUDA
echo import torch > cuda_test.py
echo print(f"PyTorch版本: {torch.__version__}") >> cuda_test.py
echo print(f"CUDA可用: {torch.cuda.is_available()}") >> cuda_test.py
echo if torch.cuda.is_available(): >> cuda_test.py
echo     print(f"CUDA版本: {torch.version.cuda}") >> cuda_test.py
echo     print(f"GPU设备: {torch.cuda.get_device_name(0)}") >> cuda_test.py
echo     print(f"GPU数量: {torch.cuda.device_count()}") >> cuda_test.py
echo else: >> cuda_test.py
echo     print("警告: CUDA不可用，将使用CPU模式") >> cuda_test.py

python cuda_test.py

if %errorlevel% neq 0 (
    echo.
    echo [错误] CUDA验证失败
    del cuda_test.py 2>nul
    pause
    exit /b 1
)

del cuda_test.py 2>nul

echo.
echo ========================================
echo    CUDA加速安装完成！
echo ========================================
echo.
echo 现在您可以：
echo 1. 重启Mimi定制版程序
echo 2. 在处理视频时将自动使用GPU加速
echo 3. 处理速度将提升3-10倍
echo.
echo 注意事项：
echo - 如果遇到"CUDA out of memory"错误，说明显存不足
echo - 可以尝试处理较小的视频或降低分辨率
echo - 程序会自动回退到CPU模式，不影响正常使用
echo.
echo 按任意键退出...
pause >nul
