#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 依赖安装脚本
与当前开发环境状态完全一致
"""

import subprocess
import sys
import os

def install_dependencies():
    """安装所有依赖"""
    print("🚀 开始安装VideoTrans依赖...")
    
    # 核心依赖
    core_deps = [
        "PySide6>=6.5.0",
        "PyQt5>=5.15.0",
        "requests>=2.28.0",
        "pymysql>=1.0.0",
        "edge-tts>=6.1.0",
        "pydub>=0.25.0",
        "whisper>=1.0.0",
        "faster-whisper>=0.9.0",
        "openai>=1.0.0",
        "transformers>=4.30.0",
        "tokenizers>=0.13.0",
        "librosa>=0.10.0",
        "soundfile>=0.12.0",
        "scipy>=1.10.0",
        "numpy==1.26.4",  # 固定版本，避免兼容性问题
        "psutil>=5.9.0"
    ]
    
    # PyTorch GPU版本（CUDA 12.1）
    pytorch_deps = [
        "torch==2.1.0+cu121",
        "torchvision==0.16.0+cu121", 
        "torchaudio==2.1.0+cu121"
    ]
    
    # 构建工具
    build_deps = [
        "pyinstaller>=5.13.0"
    ]
    
    print("📦 安装核心依赖...")
    for dep in core_deps:
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", dep, "--no-cache-dir"], 
                          check=True, capture_output=True)
            print(f"✅ {dep}")
        except subprocess.CalledProcessError as e:
            print(f"❌ {dep}: {e}")
    
    print("\n🎮 安装PyTorch GPU版本...")
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", 
            *pytorch_deps,
            "--index-url", "https://download.pytorch.org/whl/cu121",
            "--no-cache-dir"
        ], check=True, capture_output=True)
        print("✅ PyTorch GPU版本安装成功")
    except subprocess.CalledProcessError as e:
        print(f"❌ PyTorch安装失败: {e}")
    
    print("\n🔨 安装构建工具...")
    for dep in build_deps:
        try:
            subprocess.run([sys.executable, "-m", "pip", "install", dep, "--no-cache-dir"], 
                          check=True, capture_output=True)
            print(f"✅ {dep}")
        except subprocess.CalledProcessError as e:
            print(f"❌ {dep}: {e}")
    
    print("\n🎉 依赖安装完成！")

if __name__ == "__main__":
    install_dependencies() 