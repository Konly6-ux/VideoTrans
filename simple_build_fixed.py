#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
import shutil

def main():
    print("开始打包Mimi定制版...")
    
    # 设置环境变量
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONUTF8'] = '1'
    
    # 清理旧文件
    print("清理旧文件...")
    for item in ['build', 'dist', 'Mimi定制版.spec']:
        try:
            if os.path.isfile(item):
                os.remove(item)
            elif os.path.isdir(item):
                shutil.rmtree(item)
        except:
            pass
    
    # 构建命令
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',
        '--console',
        '--name', 'Mimi定制版',
        '--add-data', 'videotrans;videotrans',
        '--add-data', 'models;models', 
        '--add-data', 'ffmpeg;ffmpeg',
        '--hidden-import', 'PySide6.QtCore',
        '--hidden-import', 'PySide6.QtWidgets',
        '--hidden-import', 'PySide6.QtGui',
        '--hidden-import', 'numpy',
        '--hidden-import', 'cv2',
        '--hidden-import', 'requests',
        '--hidden-import', 'pydub',
        '--hidden-import', 'soundfile',
        '--hidden-import', 'torch',
        '--hidden-import', 'torchaudio',
        '--hidden-import', 'transformers',
        '--hidden-import', 'whisper',
        '--hidden-import', 'faster_whisper',
        '--hidden-import', 'edge_tts',
        '--hidden-import', 'openai',
        '--hidden-import', 'pandas',
        '--hidden-import', 'matplotlib',
        '--hidden-import', 'scipy',
        '--hidden-import', 'librosa',
        '--hidden-import', 'moviepy',
        '--hidden-import', 'aiohttp',
        '--hidden-import', 'asyncio',
        '--hidden-import', 'concurrent.futures',
        '--hidden-import', 'threading',
        '--hidden-import', 'multiprocessing',
        '--hidden-import', 'queue',
        '--hidden-import', 'json',
        '--hidden-import', 'xml',
        '--hidden-import', 'csv',
        '--hidden-import', 'sqlite3',
        '--hidden-import', 'hashlib',
        '--hidden-import', 'base64',
        '--hidden-import', 'urllib',
        '--hidden-import', 'urllib3',
        '--hidden-import', 'ssl',
        '--hidden-import', 'certifi',
        '--hidden-import', 'charset_normalizer',
        '--hidden-import', 'idna',
        'sp.py'
    ]
    
    print("执行打包命令...")
    print(" ".join(cmd))
    
    try:
        # 执行打包
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        
        if result.returncode == 0:
            print("打包成功!")
            
            # 创建启动文件
            launcher = '''@echo off
chcp 65001 >nul
title Mimi定制版视频翻译程序
echo 正在启动Mimi定制版...
"Mimi定制版.exe"
pause
'''
            
            with open('dist/启动Mimi定制版.bat', 'w', encoding='utf-8') as f:
                f.write(launcher)
            
            print("启动文件已创建: dist/启动Mimi定制版.bat")
            print("可执行文件: dist/Mimi定制版.exe")
            
        else:
            print("打包失败!")
            print("错误输出:", result.stderr)
            
    except Exception as e:
        print(f"打包出错: {e}")
    
    input("按回车键退出...")

if __name__ == "__main__":
    main() 