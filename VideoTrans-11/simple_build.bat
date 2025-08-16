@echo off
chcp 65001 > nul
title Mimi定制版 - 简化打包工具
echo ========================================
echo    Mimi定制版视频翻译程序 - 简化打包
echo ========================================
echo.

echo [SEARCH] 检查Python环境...
python --version
if errorlevel 1 (
    echo [ERROR] Python未安装或未添加到PATH
    pause
    exit /b 1
)

echo.
echo [PACKAGE] 检查并安装PyInstaller...
python -m pip install pyinstaller --upgrade

echo.
echo [START] 开始打包程序...
echo 这可能需要几分钟时间，请耐心等待...

python -m PyInstaller ^
    --onefile ^
    --console ^
    --name "Mimi定制版" ^
    --add-data "videotrans;videotrans" ^
    --add-data "models;models" ^
    --add-data "ffmpeg;ffmpeg" ^
    --hidden-import PySide6.QtCore ^
    --hidden-import PySide6.QtWidgets ^
    --hidden-import PySide6.QtGui ^
    --hidden-import numpy ^
    --hidden-import cv2 ^
    --hidden-import requests ^
    --hidden-import pydub ^
    --hidden-import soundfile ^
    --hidden-import torch ^
    --hidden-import torchaudio ^
    --hidden-import transformers ^
    --hidden-import whisper ^
    --hidden-import faster_whisper ^
    --hidden-import edge_tts ^
    --hidden-import azure.cognitiveservices.speech ^
    --hidden-import openai ^
    --hidden-import google.cloud.speech ^
    --hidden-import google.cloud.translate ^
    --hidden-import google.cloud.texttospeech ^
    --hidden-import boto3 ^
    --hidden-import pandas ^
    --hidden-import matplotlib ^
    --hidden-import seaborn ^
    --hidden-import scipy ^
    --hidden-import scikit-learn ^
    --hidden-import librosa ^
    --hidden-import moviepy ^
    --hidden-import ffmpeg-python ^
    --hidden-import youtube_dl ^
    --hidden-import yt_dlp ^
    --hidden-import websockets ^
    --hidden-import aiohttp ^
    --hidden-import asyncio ^
    --hidden-import concurrent.futures ^
    --hidden-import threading ^
    --hidden-import multiprocessing ^
    --hidden-import queue ^
    --hidden-import json ^
    --hidden-import xml ^
    --hidden-import csv ^
    --hidden-import sqlite3 ^
    --hidden-import hashlib ^
    --hidden-import base64 ^
    --hidden-import urllib ^
    --hidden-import urllib3 ^
    --hidden-import ssl ^
    --hidden-import certifi ^
    --hidden-import charset_normalizer ^
    --hidden-import idna ^
    sp.py

echo.
echo 📋 创建启动批处理文件...

echo @echo off > "启动Mimi定制版.bat"
echo chcp 65001 ^> nul >> "启动Mimi定制版.bat"
echo title Mimi定制版视频翻译程序 >> "启动Mimi定制版.bat"
echo echo 正在启动Mimi定制版... >> "启动Mimi定制版.bat"
echo echo. >> "启动Mimi定制版.bat"
echo. >> "启动Mimi定制版.bat"
echo REM 设置环境变量 >> "启动Mimi定制版.bat"
echo set PYTHONIOENCODING=utf-8 >> "启动Mimi定制版.bat"
echo set PYTHONUTF8=1 >> "启动Mimi定制版.bat"
echo. >> "启动Mimi定制版.bat"
echo REM 启动程序 >> "启动Mimi定制版.bat"
echo "Mimi定制版.exe" >> "启动Mimi定制版.bat"
echo. >> "启动Mimi定制版.bat"
echo REM 如果程序异常退出，暂停以便查看错误信息 >> "启动Mimi定制版.bat"
echo if errorlevel 1 ^( >> "启动Mimi定制版.bat"
echo     echo. >> "启动Mimi定制版.bat"
echo     echo 程序异常退出，错误代码: %%errorlevel%% >> "启动Mimi定制版.bat"
echo     pause >> "启动Mimi定制版.bat"
echo ^) >> "启动Mimi定制版.bat"

echo.
echo 📋 创建使用说明...

echo # Mimi定制版视频翻译程序 > "使用说明.txt"
echo. >> "使用说明.txt"
echo ## 使用说明 >> "使用说明.txt"
echo. >> "使用说明.txt"
echo ### 启动方式 >> "使用说明.txt"
echo 1. **推荐方式**: 双击 `启动Mimi定制版.bat` 文件 >> "使用说明.txt"
echo 2. **直接启动**: 双击 `Mimi定制版.exe` 文件 >> "使用说明.txt"
echo. >> "使用说明.txt"
echo ### 注意事项 >> "使用说明.txt"
echo - 程序需要联网下载模型文件 >> "使用说明.txt"
echo - 首次运行可能需要较长时间 >> "使用说明.txt"
echo - 如遇到编码问题，请使用批处理文件启动 >> "使用说明.txt"
echo. >> "使用说明.txt"
echo ### 系统要求 >> "使用说明.txt"
echo - Windows 10/11 (64位) >> "使用说明.txt"
echo - 至少4GB内存 >> "使用说明.txt"
echo - 支持CUDA的显卡（可选，用于加速） >> "使用说明.txt"
echo. >> "使用说明.txt"
echo ### 故障排除 >> "使用说明.txt"
echo 1. **编码错误**: 使用批处理文件启动 >> "使用说明.txt"
echo 2. **缺少依赖**: 确保所有文件都在同一目录 >> "使用说明.txt"
echo 3. **模型下载失败**: 检查网络连接 >> "使用说明.txt"
echo. >> "使用说明.txt"
echo ### 技术支持 >> "使用说明.txt"
echo 如有问题，请查看程序日志文件或联系技术支持。 >> "使用说明.txt"

echo.
echo [SUCCESS] 打包完成！
echo 📁 输出文件位置: dist/
echo 📋 包含文件:
echo    - Mimi定制版.exe (主程序)
echo    - 启动Mimi定制版.bat (推荐启动方式)
echo    - 使用说明.txt (使用说明)
echo.
echo [TIP] 建议使用批处理文件启动以避免编码问题
echo.
pause 