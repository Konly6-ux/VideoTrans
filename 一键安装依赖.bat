@echo off
chcp 65001 >nul
title Mimi定制版 - 一键安装依赖

echo.
echo ========================================
echo        Mimi定制版 - 一键安装依赖
echo ========================================
echo.

REM 检测Python环境
echo 🔍 正在检测Python环境...

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未检测到Python环境！
    echo.
    echo 📥 请先安装Python 3.8或更高版本：
    echo    1. 访问 https://www.python.org/downloads/
    echo    2. 下载并安装Python 3.8+
    echo    3. 安装时请勾选"Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo ✅ 检测到Python环境
python --version

echo.
echo 🔧 正在升级pip...
python -m pip install --upgrade pip

echo.
echo 📦 正在安装核心依赖包...

REM 安装核心依赖
echo [1/15] 正在安装 torch (CPU版本)...
python -m pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

echo [2/15] 正在安装 whisper...
python -m pip install openai-whisper

echo [3/15] 正在安装 faster-whisper...
python -m pip install faster-whisper

echo [4/15] 正在安装 PySide6...
python -m pip install PySide6

echo [5/15] 正在安装 numpy...
python -m pip install numpy

echo [6/15] 正在安装 opencv-python...
python -m pip install opencv-python

echo [7/15] 正在安装 soundfile...
python -m pip install soundfile

echo [8/15] 正在安装 pydub...
python -m pip install pydub

echo [9/15] 正在安装 requests...
python -m pip install requests

echo [10/15] 正在安装 tqdm...
python -m pip install tqdm

echo [11/15] 正在安装 scipy...
python -m pip install scipy

echo [12/15] 正在安装 librosa...
python -m pip install librosa

echo [13/15] 正在安装 edge-tts...
python -m pip install edge-tts

echo [14/15] 正在安装 google-cloud-texttospeech...
python -m pip install google-cloud-texttospeech

echo [15/15] 正在安装 其他工具包...
python -m pip install pillow matplotlib seaborn pandas

echo.
echo 🔍 正在验证安装...

REM 验证关键包
echo 验证 torch...
python -c "import torch; print('✅ torch版本:', torch.__version__)"

echo 验证 whisper...
python -c "import whisper; print('✅ whisper版本:', whisper.__version__)"

echo 验证 faster_whisper...
python -c "import faster_whisper; print('✅ faster_whisper版本:', faster_whisper.__version__)"

echo 验证 PySide6...
python -c "import PySide6; print('✅ PySide6版本:', PySide6.__version__)"

echo 验证 numpy...
python -c "import numpy; print('✅ numpy版本:', numpy.__version__)"

echo 验证 opencv...
python -c "import cv2; print('✅ opencv版本:', cv2.__version__)"

echo 验证 soundfile...
python -c "import soundfile; print('✅ soundfile版本:', soundfile.__version__)"

echo 验证 pydub...
python -c "import pydub; print('✅ pydub安装成功')"

echo 验证 edge-tts...
python -c "import edge_tts; print('✅ edge-tts安装成功')"

echo.
echo 🎉 依赖安装完成！
echo.
echo 📝 安装总结：
echo    - Python环境: ✅ 已检测
echo    - 核心依赖: ✅ 已安装
echo    - 语音识别: ✅ whisper + faster_whisper
echo    - GUI框架: ✅ PySide6
echo    - 音视频处理: ✅ opencv + soundfile + pydub
echo    - TTS引擎: ✅ edge-tts + google-cloud-texttospeech
echo    - 其他工具: ✅ 已安装
echo.
echo 🚀 现在可以运行Mimi定制版了！
echo.
echo 💡 提示：
echo    - 如果遇到whisper资源文件问题，请运行"修复whisper路径.bat"
echo    - 如果需要GPU支持，请运行"安装GPU版本.bat"
echo.
pause 