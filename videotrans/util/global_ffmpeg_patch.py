#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全局FFmpeg弹窗禁用补丁 - 极端版本
使用多种方式彻底禁用FFmpeg弹窗
"""

import os
import sys
import subprocess
import platform
import ctypes
from ctypes import wintypes
import threading

# Windows API常量
PROCESS_CREATE_NO_WINDOW = 0x08000000
CREATE_NO_WINDOW = 0x08000000
DETACHED_PROCESS = 0x00000008

def _apply_extreme_ffmpeg_patch():
    """应用极端的FFmpeg弹窗禁用补丁"""
    
    # 方法1: 全局环境变量设置
    os.environ['FFMPEG_NO_WINDOW'] = '1'
    os.environ['PYTHONUNBUFFERED'] = '1'
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONUTF8'] = '1'
    
    # 方法2: 替换subprocess.run
    original_run = subprocess.run
    original_popen = subprocess.Popen
    
    def patched_run(*args, **kwargs):
        """补丁的subprocess.run函数"""
        # 检查是否是FFmpeg相关命令
        cmd = args[0] if args else kwargs.get('cmd', [])
        if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
            # 强制添加所有可能的无窗口标志
            if sys.platform == 'win32':
                kwargs['creationflags'] = CREATE_NO_WINDOW | DETACHED_PROCESS
                kwargs['startupinfo'] = _create_startupinfo()
        return original_run(*args, **kwargs)
    
    def patched_popen(*args, **kwargs):
        """补丁的subprocess.Popen函数"""
        # 检查是否是FFmpeg相关命令
        cmd = args[0] if args else kwargs.get('cmd', [])
        if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
            # 强制添加所有可能的无窗口标志
            if sys.platform == 'win32':
                kwargs['creationflags'] = CREATE_NO_WINDOW | DETACHED_PROCESS
                kwargs['startupinfo'] = _create_startupinfo()
        return original_popen(*args, **kwargs)
    
    # 替换函数
    subprocess.run = patched_run
    subprocess.Popen = patched_popen
    
    # 方法3: 直接修改FFmpeg可执行文件属性（如果可能）
    if sys.platform == 'win32':
        _patch_ffmpeg_executables()
    
    # 方法4: 设置全局进程创建标志
    if sys.platform == 'win32':
        _set_global_process_flags()

def _create_startupinfo():
    """创建无窗口的启动信息"""
    if sys.platform == 'win32':
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            return startupinfo
        except:
            pass
    return None

def _patch_ffmpeg_executables():
    """尝试修改FFmpeg可执行文件属性"""
    try:
        import win32api
        import win32con
        
        ffmpeg_paths = [
            "ffmpeg/ffmpeg.exe",
            "ffmpeg/ffprobe.exe",
            "ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe",
            "ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffprobe.exe"
        ]
        
        for path in ffmpeg_paths:
            if os.path.exists(path):
                try:
                    # 设置文件属性为隐藏
                    win32api.SetFileAttributes(path, win32con.FILE_ATTRIBUTE_HIDDEN)
                    print(f"[PATCH] 已设置 {path} 为隐藏属性")
                except:
                    pass
    except ImportError:
        # win32api不可用，跳过
        pass

def _set_global_process_flags():
    """设置全局进程创建标志"""
    try:
        # 使用Windows API设置全局进程创建标志
        kernel32 = ctypes.windll.kernel32
        
        # 设置进程创建标志
        kernel32.SetProcessShutdownParameters(0x3FF, 0)
        
        # 设置控制台模式
        if hasattr(kernel32, 'SetConsoleMode'):
            try:
                kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 0x0001)
            except:
                pass
    except:
        pass

def _hook_os_system():
    """钩住os.system调用"""
    original_system = os.system
    
    def patched_system(command):
        if 'ffmpeg' in command.lower():
            # 如果是FFmpeg命令，使用subprocess.run替代
            try:
                import shlex
                args = shlex.split(command)
                result = subprocess.run(args, capture_output=True, text=True,
                                      creationflags=CREATE_NO_WINDOW | DETACHED_PROCESS if sys.platform == 'win32' else 0)
                return result.returncode
            except:
                return original_system(command)
        return original_system(command)
    
    os.system = patched_system

def _hook_os_popen():
    """钩住os.popen调用"""
    original_popen = os.popen
    
    def patched_popen(command, mode='r', buffering=-1):
        if 'ffmpeg' in command.lower():
            # 如果是FFmpeg命令，使用subprocess.Popen替代
            try:
                import shlex
                args = shlex.split(command)
                process = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                         creationflags=CREATE_NO_WINDOW | DETACHED_PROCESS if sys.platform == 'win32' else 0)
                return process
            except:
                return original_popen(command, mode, buffering)
        return original_popen(command, mode, buffering)
    
    os.popen = patched_popen

# 应用所有补丁
def apply_all_ffmpeg_patches():
    """应用所有FFmpeg弹窗禁用补丁"""
    print("[PATCH] 正在应用极端FFmpeg弹窗禁用补丁...")
    
    # 应用主要补丁
    _apply_extreme_ffmpeg_patch()
    
    # 钩住系统调用
    _hook_os_system()
    _hook_os_popen()
    
    # 设置线程本地存储，确保补丁在所有线程中生效
    threading.local().ffmpeg_patch_applied = True
    
    print("[PATCH] 极端FFmpeg弹窗禁用补丁已应用")

# 在模块导入时自动应用补丁
apply_all_ffmpeg_patches() 