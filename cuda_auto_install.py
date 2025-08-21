#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUDA自动安装脚本
自动检测并安装CUDA环境
"""

import os
import sys
import subprocess
import urllib.request
import zipfile
from pathlib import Path

def check_nvidia_driver():
    """检查NVIDIA驱动"""
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ NVIDIA驱动已安装")
            return True
        else:
            print("❌ NVIDIA驱动未安装或不可用")
            return False
    except Exception as e:
        print(f"❌ NVIDIA驱动检测失败: {e}")
        return False

def install_cuda_toolkit():
    """安装CUDA Toolkit"""
    print("🔧 开始安装CUDA Toolkit...")
    
    # CUDA 12.1 下载链接
    cuda_url = "https://developer.download.nvidia.com/compute/cuda/12.1.0/local_installers/cuda_12.1.0_531.14_windows.exe"
    cuda_installer = "cuda_installer.exe"
    
    try:
        # 下载CUDA安装程序
        print(f"📥 下载CUDA安装程序: {cuda_url}")
        urllib.request.urlretrieve(cuda_url, cuda_installer)
        
        # 运行安装程序
        print("🚀 运行CUDA安装程序...")
        subprocess.run([cuda_installer, "/S"], check=True)
        
        print("✅ CUDA Toolkit安装完成")
        return True
        
    except Exception as e:
        print(f"❌ CUDA Toolkit安装失败: {e}")
        return False

def install_pytorch_cuda():
    """安装GPU版PyTorch"""
    print("🔧 开始安装GPU版PyTorch...")
    
    try:
        # 使用pip安装GPU版PyTorch
        cmd = [
            sys.executable, "-m", "pip", "install",
            "torch", "torchvision", "torchaudio",
            "--index-url", "https://download.pytorch.org/whl/cu121"
        ]
        
        print(f"📦 执行安装命令: {' '.join(cmd)}")
        result = subprocess.run(cmd, check=True)
        
        if result.returncode == 0:
            print("✅ GPU版PyTorch安装完成")
            return True
        else:
            print("❌ GPU版PyTorch安装失败")
            return False
            
    except Exception as e:
        print(f"❌ GPU版PyTorch安装失败: {e}")
        return False

def main():
    """主函数"""
    print("🎯 CUDA自动安装脚本")
    print("=" * 50)
    
    # 1. 检查NVIDIA驱动
    if not check_nvidia_driver():
        print("❌ 请先安装NVIDIA显卡驱动")
        return False
    
    # 2. 安装CUDA Toolkit
    if not install_cuda_toolkit():
        print("❌ CUDA Toolkit安装失败")
        return False
    
    # 3. 安装GPU版PyTorch
    if not install_pytorch_cuda():
        print("❌ GPU版PyTorch安装失败")
        return False
    
    print("🎉 CUDA环境安装完成！")
    print("💡 请重启程序以启用CUDA加速")
    return True

if __name__ == "__main__":
    success = main()
    if success:
        input("按回车键退出...")
    else:
        input("安装失败，按回车键退出...")
