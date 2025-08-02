#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安全FFmpeg补丁 - 只使用CREATE_NO_WINDOW标志，避免其他问题
"""

import os
import sys
import subprocess

def apply_safe_ffmpeg_patch():
    """应用安全FFmpeg补丁"""
    try:
        print("[SAFE] 开始应用安全FFmpeg弹窗禁用补丁...")
        
        # 设置环境变量
        os.environ['FFMPEG_NO_WINDOW'] = '1'
        os.environ['PYTHONUNBUFFERED'] = '1'
        
        # 补丁subprocess.run
        original_run = subprocess.run
        
        def patched_run(*args, **kwargs):
            """补丁的subprocess.run函数"""
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 只添加无窗口标志，不修改其他参数
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
                
                print(f"[SAFE] 拦截subprocess.run FFmpeg调用: {' '.join(cmd)}")
            
            return original_run(*args, **kwargs)
        
        # 补丁subprocess.Popen
        original_popen = subprocess.Popen
        
        def patched_popen(*args, **kwargs):
            """补丁的subprocess.Popen函数"""
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 只添加无窗口标志，不修改其他参数
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW
                
                print(f"[SAFE] 拦截subprocess.Popen FFmpeg调用: {' '.join(cmd)}")
            
            return original_popen(*args, **kwargs)
        
        # 应用补丁
        subprocess.run = patched_run
        subprocess.Popen = patched_popen
        
        print("[SAFE] 安全FFmpeg弹窗禁用补丁已应用")
        return True
        
    except Exception as e:
        print(f"[SAFE] 安全FFmpeg补丁应用失败: {e}")
        return False

# 在模块导入时自动应用补丁
apply_safe_ffmpeg_patch() 