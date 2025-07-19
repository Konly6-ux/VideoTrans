@echo off
chcp 65001 >nul
title Mimi定制版 - 环境测试

echo.
echo ========================================
echo        Mimi定制版 - 环境测试
echo ========================================
echo.

echo 🔍 正在测试Python环境...

REM 测试Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python环境测试失败
    echo 请先安装Python 3.8+
    pause
    exit /b 1
)
echo ✅ Python环境正常
python --version

echo.
echo 🔍 正在测试核心依赖...

REM 测试核心依赖
echo 测试 torch...
python -c "import torch; print('✅ torch版本:', torch.__version__)" 2>nul
if %errorlevel% neq 0 (
    echo ❌ torch未安装
    set /a failed+=1
) else (
    echo ✅ torch已安装
)

echo 测试 whisper...
python -c "import whisper; print('✅ whisper版本:', whisper.__version__)" 2>nul
if %errorlevel% neq 0 (
    echo ❌ whisper未安装
    set /a failed+=1
) else (
    echo ✅ whisper已安装
)

echo 测试 faster_whisper...
python -c "import faster_whisper; print('✅ faster_whisper已安装')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ faster_whisper未安装
    set /a failed+=1
) else (
    echo ✅ faster_whisper已安装
)

echo 测试 PySide6...
python -c "import PySide6; print('✅ PySide6版本:', PySide6.__version__)" 2>nul
if %errorlevel% neq 0 (
    echo ❌ PySide6未安装
    set /a failed+=1
) else (
    echo ✅ PySide6已安装
)

echo 测试 numpy...
python -c "import numpy; print('✅ numpy版本:', numpy.__version__)" 2>nul
if %errorlevel% neq 0 (
    echo ❌ numpy未安装
    set /a failed+=1
) else (
    echo ✅ numpy已安装
)

echo 测试 opencv...
python -c "import cv2; print('✅ opencv版本:', cv2.__version__)" 2>nul
if %errorlevel% neq 0 (
    echo ❌ opencv未安装
    set /a failed+=1
) else (
    echo ✅ opencv已安装
)

echo 测试 soundfile...
python -c "import soundfile; print('✅ soundfile版本:', soundfile.__version__)" 2>nul
if %errorlevel% neq 0 (
    echo ❌ soundfile未安装
    set /a failed+=1
) else (
    echo ✅ soundfile已安装
)

echo 测试 pydub...
python -c "import pydub; print('✅ pydub已安装')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ pydub未安装
    set /a failed+=1
) else (
    echo ✅ pydub已安装
)

echo 测试 edge_tts...
python -c "import edge_tts; print('✅ edge_tts已安装')" 2>nul
if %errorlevel% neq 0 (
    echo ❌ edge_tts未安装
    set /a failed+=1
) else (
    echo ✅ edge_tts已安装
)

echo.
echo 🔍 正在测试whisper资源文件...

REM 测试whisper资源文件
python -c "import whisper; import os; assets_path = os.path.join(os.path.dirname(whisper.__file__), 'assets'); mel_filters = os.path.join(assets_path, 'mel_filters.npz'); print('✅ mel_filters.npz存在' if os.path.exists(mel_filters) else '❌ mel_filters.npz不存在')" 2>nul

echo.
echo 🔍 正在测试CUDA环境...

REM 测试CUDA
python -c "import torch; print('✅ CUDA可用:', torch.cuda.is_available()); print('✅ GPU数量:', torch.cuda.device_count())" 2>nul

echo.
echo 📊 测试结果总结：

if defined failed (
    echo ❌ 发现 %failed% 个依赖包未安装
    echo.
    echo 🔧 建议运行"一键安装依赖.bat"安装缺失的依赖
) else (
    echo ✅ 所有核心依赖已正确安装
    echo.
    echo 🚀 环境测试通过！可以运行Mimi定制版了
)

echo.
echo 💡 提示：
echo    - 如果看到❌标记，请运行"一键安装依赖.bat"
echo    - 如果whisper资源文件缺失，请运行"修复whisper路径.bat"
echo    - 测试完成后可以运行"简单启动.bat"启动程序
echo.
pause 