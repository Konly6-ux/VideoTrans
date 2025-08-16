@echo off
chcp 65001 > nul
echo ========================================
echo VideoTrans PyTorch GPU 一键安装
echo ========================================
echo.

echo [1/4] 检查Python环境...
python --version
if errorlevel 1 (
    echo ❌ Python未安装或不在PATH中
    pause
    exit /b 1
)
echo ✅ Python环境正常
echo.

echo [2/4] 检查NVIDIA驱动...
nvidia-smi
if errorlevel 1 (
    echo ❌ NVIDIA驱动未安装或不可用
    echo 请先安装NVIDIA驱动
    pause
    exit /b 1
)
echo ✅ NVIDIA驱动正常
echo.

echo [3/4] 修复NumPy兼容性...
python -c "import numpy; print('当前NumPy版本:', numpy.__version__)"
if errorlevel 1 (
    echo 安装NumPy...
    pip install numpy==1.24.3
) else (
    python -c "
import numpy
version = numpy.__version__
if version.startswith('2.'):
    print('检测到NumPy 2.x，正在降级到1.24.3...')
    import subprocess
    subprocess.run(['pip', 'uninstall', 'numpy', '-y'])
    subprocess.run(['pip', 'install', 'numpy==1.24.3'])
    print('NumPy降级完成')
else:
    print('NumPy版本兼容')
"
)
echo ✅ NumPy兼容性检查完成
echo.

echo [4/4] 安装PyTorch GPU版本...
echo 正在安装支持CUDA的PyTorch...
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
if errorlevel 1 (
    echo ❌ PyTorch GPU安装失败
    echo 尝试安装CPU版本...
    pip install torch torchvision torchaudio
)
echo ✅ PyTorch安装完成
echo.

echo 验证PyTorch CUDA支持...
python -c "
import torch
print('PyTorch版本:', torch.__version__)
print('CUDA可用:', torch.cuda.is_available())
if torch.cuda.is_available():
    print('CUDA版本:', torch.version.cuda)
    print('GPU数量:', torch.cuda.device_count())
    for i in range(torch.cuda.device_count()):
        print(f'GPU {i}:', torch.cuda.get_device_name(i))
    print('✅ PyTorch CUDA支持正常')
else:
    print('❌ PyTorch CUDA不可用')
"
echo.

echo ========================================
echo 安装完成！
echo ========================================
echo.
echo 如果CUDA不可用，请检查：
echo 1. NVIDIA驱动是否正确安装
echo 2. CUDA Toolkit是否正确安装
echo 3. 环境变量是否正确设置
echo.
pause 