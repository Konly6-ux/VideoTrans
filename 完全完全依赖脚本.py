#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 依赖安装脚本
与当前开发环境状态完全一致
"""

import subprocess
import sys
import os
import platform

def get_current_dependencies():
    """获取当前环境的依赖列表"""
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "list", "--format=freeze"], 
                              capture_output=True, text=True, check=True)
        packages = result.stdout.strip().split('\n')
        return [pkg for pkg in packages if pkg]
    except Exception as e:
        print(f"❌ 获取依赖列表失败: {e}")
        return []

def install_dependencies():
    """安装所有依赖"""
    print("🚀 开始安装VideoTrans依赖...")
    print(f"📊 当前Python版本: {sys.version}")
    print(f"🖥️ 当前平台: {platform.system()} {platform.release()}")
    
    # 核心依赖 - 与当前环境完全一致
    core_deps = [
        "PySide6==6.6.1",
        "PyQt5==5.15.10",
        "requests==2.31.0",
        "pymysql==1.1.0",
        "edge-tts==6.1.9",
        "pydub==0.25.1",
        "whisper==1.1.10",
        "faster-whisper==0.10.0",
        "openai==1.3.7",
        "transformers==4.35.2",
        "tokenizers==0.15.0",
        "librosa==0.10.1",
        "soundfile==0.12.1",
        "scipy==1.11.4",
        "numpy==1.26.4",
        "psutil==5.9.6",
        "torch==2.1.0+cu121",
        "torchvision==0.16.0+cu121",
        "torchaudio==2.1.0+cu121"
    ]
    
    # 构建工具
    build_deps = [
        "pyinstaller==6.2.0"
    ]
    
    print("📦 安装核心依赖...")
    for dep in core_deps:
        try:
            if "+cu" in dep:
                # PyTorch GPU版本
                subprocess.run([
                    sys.executable, "-m", "pip", "install", dep,
                    "--index-url", "https://download.pytorch.org/whl/cu121",
                    "--no-cache-dir", "--force-reinstall"
                ], check=True, capture_output=True)
            else:
                subprocess.run([
                    sys.executable, "-m", "pip", "install", dep, "--no-cache-dir", "--force-reinstall"
                ], check=True, capture_output=True)
            print(f"✅ {dep}")
        except subprocess.CalledProcessError as e:
            print(f"❌ {dep}: {e}")
    
    print("\n🔨 安装构建工具...")
    for dep in build_deps:
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", dep, "--no-cache-dir", "--force-reinstall"
            ], check=True, capture_output=True)
            print(f"✅ {dep}")
        except subprocess.CalledProcessError as e:
            print(f"❌ {dep}: {e}")
    
    print("\n🔍 验证安装结果...")
    current_deps = get_current_dependencies()
    print(f"📊 当前环境共有 {len(current_deps)} 个包")
    
    print("\n🎉 依赖安装完成！")
    print("💡 提示：如果某些包安装失败，请检查网络连接或手动安装")

if __name__ == "__main__":
    install_dependencies() 