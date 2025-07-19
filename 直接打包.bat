@echo off
chcp 65001 >nul
title Mimi定制版 - 直接打包

echo ========================================
echo   Mimi定制版视频翻译程序 - 直接打包
echo ========================================
echo.

REM 设置编码环境变量
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

echo 🔍 清理旧文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist "Mimi定制版.spec" del /f /q "Mimi定制版.spec"

echo 🚀 开始打包...
echo 这可能需要几分钟时间，请耐心等待...
echo.

REM 执行PyInstaller打包命令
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
    --hidden-import openai ^
    --hidden-import pandas ^
    --hidden-import matplotlib ^
    --hidden-import scipy ^
    --hidden-import librosa ^
    --hidden-import moviepy ^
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

if %errorlevel% equ 0 (
    echo.
    echo ✅ 打包成功!
    
    REM 创建启动批处理文件
    echo @echo off > "dist\启动Mimi定制版.bat"
    echo chcp 65001 ^>nul >> "dist\启动Mimi定制版.bat"
    echo title Mimi定制版视频翻译程序 >> "dist\启动Mimi定制版.bat"
    echo echo 正在启动Mimi定制版... >> "dist\启动Mimi定制版.bat"
    echo "Mimi定制版.exe" >> "dist\启动Mimi定制版.bat"
    echo pause >> "dist\启动Mimi定制版.bat"
    
    echo ✅ 启动文件已创建: dist\启动Mimi定制版.bat
    echo ✅ 可执行文件: dist\Mimi定制版.exe
    echo.
    echo 🎉 打包完成! 所有文件已准备就绪。
) else (
    echo.
    echo ❌ 打包失败! 错误代码: %errorlevel%
)

echo.
pause 