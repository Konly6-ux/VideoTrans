#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全局subprocess补丁
在程序启动时自动禁用所有FFmpeg弹窗
"""

import subprocess
import sys
import os

def apply_ffmpeg_popup_patch():
    """应用FFmpeg弹窗禁用补丁"""
    original_run = subprocess.run
    
    def patched_run(*args, **kwargs):
        # 检查是否是FFmpeg相关命令
        cmd = args[0] if args else kwargs.get('cmd', [])
        if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
            # 强制添加CREATE_NO_WINDOW标志
            if sys.platform == 'win32':
                kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
        return original_run(*args, **kwargs)
    
    # 替换subprocess.run
    subprocess.run = patched_run
    
    # 设置环境变量
    os.environ['FFMPEG_NO_WINDOW'] = '1'

# 在模块导入时自动应用补丁
apply_ffmpeg_popup_patch() 