#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FFmpeg CUDA包装器
自动启用CUDA加速的FFmpeg调用
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def run_ffmpeg_with_cuda(args):
    """使用CUDA加速运行FFmpeg"""
    
    # 检查CUDA可用性
    cuda_available = False
    try:
        import torch
        cuda_available = torch.cuda.is_available()
    except:
        pass
    
    # 构建FFmpeg命令
    cmd = ['ffmpeg', '-hide_banner', '-ignore_unknown', '-y']
    
    # 如果CUDA可用，添加硬件加速
    if cuda_available:
        # 查找输入文件位置
        input_index = -1
        for i, arg in enumerate(args):
            if arg == '-i' and i + 1 < len(args):
                input_index = i
                break
        
        if input_index >= 0:
            # 在输入文件前添加CUDA硬件加速
            args.insert(input_index, 'cuda')
            args.insert(input_index, '-hwaccel')
            print("[CUDA] 启用FFmpeg CUDA硬件加速")
    
    cmd.extend(args)
    
    # 执行命令
    creationflags = 0
    if platform.system() == 'Windows':
        creationflags = subprocess.CREATE_NO_WINDOW
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, 
                              creationflags=creationflags, timeout=300)
        return result
    except Exception as e:
        print(f"FFmpeg执行失败: {e}")
        return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python ffmpeg_cuda_wrapper.py [ffmpeg参数...]")
        sys.exit(1)
    
    args = sys.argv[1:]
    result = run_ffmpeg_with_cuda(args)
    
    if result:
        sys.exit(result.returncode)
    else:
        sys.exit(1)
