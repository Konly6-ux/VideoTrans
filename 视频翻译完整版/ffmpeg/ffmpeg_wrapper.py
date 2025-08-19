#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FFmpeg包装器 - 无窗口版本
"""

import os
import sys
import subprocess
import ctypes
from pathlib import Path

# 设置无窗口标志
CREATE_NO_WINDOW = 0x08000000
DETACHED_PROCESS = 0x00000008

def run_ffmpeg_no_window(*args):
    """运行FFmpeg命令，无窗口显示"""
    try:
        # 获取FFmpeg路径
        current_dir = Path(__file__).parent
        ffmpeg_path = current_dir / "ffmpeg.exe"
        
        if not ffmpeg_path.exists():
            print("错误: 找不到ffmpeg.exe")
            return False
        
        # 构建命令
        cmd = [str(ffmpeg_path)] + list(args)
        
        # 设置启动信息
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = 0  # SW_HIDE
        
        # 执行命令
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            creationflags=CREATE_NO_WINDOW | DETACHED_PROCESS,
            startupinfo=startupinfo
        )
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"FFmpeg执行错误: {e}")
        return False

if __name__ == "__main__":
    # 直接传递参数给FFmpeg
    if len(sys.argv) > 1:
        success = run_ffmpeg_no_window(*sys.argv[1:])
        sys.exit(0 if success else 1)
    else:
        print("用法: ffmpeg_wrapper.py [ffmpeg参数...]")
        sys.exit(1)
