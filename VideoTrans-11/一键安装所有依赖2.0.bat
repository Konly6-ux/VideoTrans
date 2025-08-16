@echo off
chcp 65001 >nul
title Mimi定制版 2.0 一键安装依赖

echo.
echo ========================================
echo    Mimi定制版 2.0 一键安装所有依赖
echo ========================================
echo.

echo 🔍 正在检测Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python未安装或未添加到PATH
    echo 请先安装Python 3.8+
    pause
    exit /b 1
)
echo ✅ Python环境检测通过

echo.
echo 🔄 正在升级pip...
python -m pip install --upgrade pip
echo ✅ pip升级完成

echo.
echo 📦 开始安装依赖包...

echo [1/26] 正在安装 PySide6 (GUI框架)...
python -m pip install PySide6==6.9.1

echo [2/26] 正在安装 PyTorch (深度学习框架 - GPU版本)...
python -m pip install torch==2.1.0+cu121 torchvision==0.16.0+cu121 torchaudio==2.1.0+cu121 --index-url https://download.pytorch.org/whl/cu121

echo [3/26] 正在安装 openai-whisper (语音识别)...
python -m pip install openai-whisper

echo [4/26] 正在安装 faster-whisper (快速语音识别)...
python -m pip install faster-whisper

echo [5/26] 正在安装 numpy (数值计算)...
python -m pip install numpy

echo [6/26] 正在安装 opencv-python (图像处理)...
python -m pip install opencv-python

echo [7/26] 正在安装 soundfile (音频处理)...
python -m pip install soundfile

echo [8/26] 正在安装 pydub (音频处理)...
python -m pip install pydub

echo [9/26] 正在安装 requests (网络请求)...
python -m pip install requests

echo [10/26] 正在安装 tqdm (进度条)...
python -m pip install tqdm

echo [11/26] 正在安装 scipy (科学计算)...
python -m pip install scipy

echo [12/26] 正在安装 librosa (音频分析)...
python -m pip install librosa

echo [13/26] 正在安装 edge-tts (TTS服务)...
python -m pip install edge-tts

echo [14/26] 正在安装 google-cloud-texttospeech (Google TTS)...
python -m pip install google-cloud-texttospeech

echo [15/26] 正在安装 pillow (图像处理)...
python -m pip install pillow

echo [16/26] 正在安装 matplotlib (数据可视化)...
python -m pip install matplotlib

echo [17/26] 正在安装 seaborn (数据可视化)...
python -m pip install seaborn

echo [18/26] 正在安装 pandas (数据处理)...
python -m pip install pandas

echo [19/26] 正在安装 scikit-learn (机器学习)...
python -m pip install scikit-learn

echo [20/26] 正在安装 zhconv (中文转换)...
python -m pip install zhconv

echo [21/26] 正在安装 aiohttp (异步HTTP)...
python -m pip install aiohttp

echo [22/26] 正在安装 httpx (HTTP客户端)...
python -m pip install httpx

echo [23/26] 正在安装 srt (字幕处理)...
python -m pip install srt

echo [24/26] 正在安装 chardet (编码检测)...
python -m pip install chardet

echo [25/26] 正在安装 tabulate (表格显示)...
python -m pip install tabulate

echo [26/26] 正在安装 Flask (Web服务器)...
python -m pip install flask flask-cors flask-sqlalchemy

echo.
echo 🔍 正在验证安装结果...
echo.

python -c "import PySide6; print('✅ PySide6 已安装')" 2>nul
python -c "import torch; print('✅ PyTorch 已安装')" 2>nul
python -c "import whisper; print('✅ Whisper 已安装')" 2>nul
python -c "import faster_whisper; print('✅ Faster-Whisper 已安装')" 2>nul
python -c "import numpy; print('✅ NumPy 已安装')" 2>nul
python -c "import cv2; print('✅ OpenCV 已安装')" 2>nul
python -c "import soundfile; print('✅ SoundFile 已安装')" 2>nul
python -c "import pydub; print('✅ PyDub 已安装')" 2>nul
python -c "import requests; print('✅ Requests 已安装')" 2>nul
python -c "import edge_tts; print('✅ Edge-TTS 已安装')" 2>nul
python -c "import flask; print('✅ Flask 已安装')" 2>nul

echo.
echo 🎉 依赖安装完成！
echo.
echo 📋 安装的包包括：
echo    - PySide6 (GUI框架)
echo    - PyTorch (深度学习)
echo    - Whisper (语音识别)
echo    - Edge-TTS (语音合成)
echo    - OpenCV (图像处理)
echo    - NumPy (数值计算)
echo    - Flask (Web服务器)
echo    - 以及其他26个核心依赖包
echo.
echo 🚀 现在可以运行 Mimi定制版 2.0 了！
echo.
pause 