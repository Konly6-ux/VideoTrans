# -*- coding: utf-8 -*-
"""
运行时钩子：设置环境变量和路径
"""

import os
import sys
from pathlib import Path

def setup_environment():
    """设置运行环境"""
    
    # 获取程序运行目录
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller打包后
        base_path = Path(sys._MEIPASS)
    else:
        # 开发环境
        base_path = Path(__file__).parent
    
    # 设置环境变量
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONUTF8'] = '1'
    
    # 设置FFmpeg路径
    ffmpeg_dir = base_path / "ffmpeg"
    if ffmpeg_dir.exists():
        os.environ['PATH'] = str(ffmpeg_dir) + os.pathsep + os.environ.get('PATH', '')
    
    # 设置PyTorch
    os.environ['TORCH_HOME'] = str(base_path / 'torch_cache')
    
    # 检查CUDA
    try:
        import torch
        if torch.cuda.is_available():
            print(f"[CUDA] CUDA可用: {torch.cuda.get_device_name(0)}")
        else:
            print("[CUDA] CUDA不可用，使用CPU模式")
    except Exception as e:
        print(f"[CUDA] PyTorch检查失败: {e}")

# 自动执行
setup_environment()
