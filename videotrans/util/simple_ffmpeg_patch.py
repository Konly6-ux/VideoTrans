#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单FFmpeg补丁 - 只处理subprocess.run，避免冲突
"""

import os
import sys
import subprocess

def apply_simple_ffmpeg_patch():
    """应用简单FFmpeg补丁"""
    try:
        # 只替换subprocess.run，不替换Popen
        original_run = subprocess.run
        
        def patched_run(*args, **kwargs):
            """补丁的subprocess.run函数"""
            # 检查是否是FFmpeg相关命令
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 强制添加无窗口标志
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
                
                # 添加输出捕获（如果不存在）
                if 'capture_output' not in kwargs and 'stdout' not in kwargs:
                    kwargs['capture_output'] = True
                if 'text' not in kwargs:
                    kwargs['text'] = True
                
                print(f"[SIMPLE] 拦截FFmpeg调用: {' '.join(cmd)}")
            
            return original_run(*args, **kwargs)
        
        # 替换函数
        subprocess.run = patched_run
        
        # 设置环境变量
        os.environ['FFMPEG_NO_WINDOW'] = '1'
        
        print("[SIMPLE] 简单FFmpeg补丁已应用")
        return True
        
    except Exception as e:
        print(f"[SIMPLE] 简单FFmpeg补丁应用失败: {e}")
        return False

# 在模块导入时自动应用补丁
apply_simple_ffmpeg_patch() 