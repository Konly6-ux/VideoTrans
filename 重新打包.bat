@echo off
chcp 65001 > nul
title Mimi定制版 - 重新打包工具
echo ========================================
echo    Mimi定制版视频翻译程序 - 重新打包
echo ========================================
echo.

echo 🔍 清理旧的打包文件...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
del *.spec 2>nul

echo.
echo 🔍 检查Python环境...
python --version
if errorlevel 1 (
    echo ❌ Python未安装或未添加到PATH
    pause
    exit /b 1
)

echo.
echo 📦 检查并安装PyInstaller...
python -m pip install pyinstaller --upgrade

echo.
echo 🚀 开始打包程序...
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
echo 📋 检查打包结果...
if exist "dist\Mimi定制版.exe" (
    echo ✅ 打包成功！生成文件: dist\Mimi定制版.exe
    
    echo.
    echo 📋 创建启动批处理文件...
    
    echo @echo off > "dist\启动Mimi定制版.bat"
    echo chcp 65001 ^> nul >> "dist\启动Mimi定制版.bat"
    echo title Mimi定制版视频翻译程序 >> "dist\启动Mimi定制版.bat"
    echo echo 正在启动Mimi定制版... >> "dist\启动Mimi定制版.bat"
    echo echo. >> "dist\启动Mimi定制版.bat"
    echo. >> "dist\启动Mimi定制版.bat"
    echo REM 设置环境变量 >> "dist\启动Mimi定制版.bat"
    echo set PYTHONIOENCODING=utf-8 >> "dist\启动Mimi定制版.bat"
    echo set PYTHONUTF8=1 >> "dist\启动Mimi定制版.bat"
    echo. >> "dist\启动Mimi定制版.bat"
    echo REM 启动程序 >> "dist\启动Mimi定制版.bat"
    echo "Mimi定制版.exe" >> "dist\启动Mimi定制版.bat"
    echo. >> "dist\启动Mimi定制版.bat"
    echo REM 如果程序异常退出，暂停以便查看错误信息 >> "dist\启动Mimi定制版.bat"
    echo if errorlevel 1 ^( >> "dist\启动Mimi定制版.bat"
    echo     echo. >> "dist\启动Mimi定制版.bat"
    echo     echo 程序异常退出，错误代码: %%errorlevel%% >> "dist\启动Mimi定制版.bat"
    echo     pause >> "dist\启动Mimi定制版.bat"
    echo ^) >> "dist\启动Mimi定制版.bat"
    
    echo.
    echo 📋 创建使用说明...
    
    echo # Mimi定制版视频翻译程序 > "dist\使用说明.txt"
    echo. >> "dist\使用说明.txt"
    echo ## 使用说明 >> "dist\使用说明.txt"
    echo. >> "dist\使用说明.txt"
    echo ### 启动方式 >> "dist\使用说明.txt"
    echo 1. **推荐方式**: 双击 `启动Mimi定制版.bat` 文件 >> "dist\使用说明.txt"
    echo 2. **直接启动**: 双击 `Mimi定制版.exe` 文件 >> "dist\使用说明.txt"
    echo. >> "dist\使用说明.txt"
    echo ### 注意事项 >> "dist\使用说明.txt"
    echo - 程序需要联网下载模型文件 >> "dist\使用说明.txt"
    echo - 首次运行可能需要较长时间 >> "dist\使用说明.txt"
    echo - 如遇到编码问题，请使用批处理文件启动 >> "dist\使用说明.txt"
    echo. >> "dist\使用说明.txt"
    echo ### 系统要求 >> "dist\使用说明.txt"
    echo - Windows 10/11 (64位) >> "dist\使用说明.txt"
    echo - 至少4GB内存 >> "dist\使用说明.txt"
    echo - 支持CUDA的显卡（可选，用于加速） >> "dist\使用说明.txt"
    echo. >> "dist\使用说明.txt"
    echo ### 故障排除 >> "dist\使用说明.txt"
    echo 1. **编码错误**: 使用批处理文件启动 >> "dist\使用说明.txt"
    echo 2. **缺少依赖**: 确保所有文件都在同一目录 >> "dist\使用说明.txt"
    echo 3. **模型下载失败**: 检查网络连接 >> "dist\使用说明.txt"
    echo. >> "dist\使用说明.txt"
    echo ### 技术支持 >> "dist\使用说明.txt"
    echo 如有问题，请查看程序日志文件或联系技术支持。 >> "dist\使用说明.txt"
    
    echo.
    echo 🎉 打包完成！
    echo 📁 输出文件位置: dist\
    echo 📋 包含文件:
    echo    - Mimi定制版.exe (主程序)
    echo    - 启动Mimi定制版.bat (推荐启动方式)
    echo    - 使用说明.txt (使用说明)
    echo.
    echo 💡 建议使用批处理文件启动以避免编码问题
) else (
    echo ❌ 打包失败！未找到目标文件
    echo 请检查错误信息并重试
)

echo.
pause 