#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
FFmpeg包装器 - 直接拦截和替换所有FFmpeg调用
"""

import os
import sys
import subprocess
import threading
import time
from pathlib import Path

class FFmpegWrapper:
    """FFmpeg调用包装器"""
    
    def __init__(self):
        self._original_subprocess_run = subprocess.run
        self._original_subprocess_popen = subprocess.Popen
        self._original_os_system = os.system
        self._original_os_popen = os.popen
        self._patch_applied = False
        
    def apply_patch(self):
        """应用FFmpeg调用补丁"""
        if self._patch_applied:
            return
            
        # 替换subprocess.run
        def patched_run(*args, **kwargs):
            return self._handle_ffmpeg_call(self._original_subprocess_run, *args, **kwargs)
        
        # 替换subprocess.Popen
        def patched_popen(*args, **kwargs):
            return self._handle_ffmpeg_call(self._original_subprocess_popen, *args, **kwargs)
        
        # 替换os.system
        def patched_system(command):
            if 'ffmpeg' in command.lower():
                return self._handle_ffmpeg_system_call(command)
            return self._original_os_system(command)
        
        # 替换os.popen
        def patched_popen_os(command, mode='r', buffering=-1):
            if 'ffmpeg' in command.lower():
                return self._handle_ffmpeg_popen_call(command, mode, buffering)
            return self._original_os_popen(command, mode, buffering)
        
        # 应用补丁
        subprocess.run = patched_run
        subprocess.Popen = patched_popen
        os.system = patched_system
        os.popen = patched_popen_os
        
        self._patch_applied = True
        print("[WRAPPER] FFmpeg包装器补丁已应用")
    
    def _handle_ffmpeg_call(self, original_func, *args, **kwargs):
        """处理FFmpeg调用"""
        cmd = args[0] if args else kwargs.get('cmd', [])
        
        # 检查是否是FFmpeg调用
        if self._is_ffmpeg_command(cmd):
            # 强制添加无窗口标志
            if sys.platform == 'win32':
                kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW | 0x00000008  # DETACHED_PROCESS
                kwargs['startupinfo'] = self._create_startupinfo()
            
            # 添加输出捕获
            if 'capture_output' not in kwargs:
                kwargs['capture_output'] = True
            if 'text' not in kwargs:
                kwargs['text'] = True
            
            print(f"[WRAPPER] 拦截FFmpeg调用: {' '.join(cmd)}")
        
        return original_func(*args, **kwargs)
    
    def _handle_ffmpeg_system_call(self, command):
        """处理FFmpeg系统调用"""
        print(f"[WRAPPER] 拦截FFmpeg系统调用: {command}")
        
        # 使用subprocess.run替代os.system
        try:
            import shlex
            args = shlex.split(command)
            # 检查Python版本，兼容性处理
            if hasattr(subprocess.run, '__call__'):
                result = subprocess.run(args, capture_output=True, text=True,
                                      creationflags=subprocess.CREATE_NO_WINDOW | 0x00000008 if sys.platform == 'win32' else 0)
                return result.returncode
            else:
                # 旧版本Python兼容
                result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                      creationflags=subprocess.CREATE_NO_WINDOW | 0x00000008 if sys.platform == 'win32' else 0)
                return result.returncode
        except Exception as e:
            print(f"[WRAPPER] 系统调用转换失败: {e}")
            return self._original_os_system(command)
    
    def _handle_ffmpeg_popen_call(self, command, mode='r', buffering=-1):
        """处理FFmpeg popen调用"""
        print(f"[WRAPPER] 拦截FFmpeg popen调用: {command}")
        
        # 使用subprocess.Popen替代os.popen
        try:
            import shlex
            args = shlex.split(command)
            # 检查Python版本，兼容性处理
            if hasattr(subprocess.Popen, '__call__'):
                process = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                         creationflags=subprocess.CREATE_NO_WINDOW | 0x00000008 if sys.platform == 'win32' else 0)
                return process
            else:
                # 旧版本Python兼容
                process = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                         creationflags=subprocess.CREATE_NO_WINDOW | 0x00000008 if sys.platform == 'win32' else 0)
                return process
        except Exception as e:
            print(f"[WRAPPER] popen调用转换失败: {e}")
            return self._original_os_popen(command, mode, buffering)
    
    def _is_ffmpeg_command(self, cmd):
        """检查是否是FFmpeg命令"""
        if not cmd:
            return False
        
        cmd_str = ' '.join(str(arg) for arg in cmd).lower()
        return 'ffmpeg' in cmd_str or 'ffprobe' in cmd_str
    
    def _create_startupinfo(self):
        """创建无窗口启动信息"""
        if sys.platform == 'win32':
            try:
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                return startupinfo
            except:
                pass
        return None

# 全局FFmpeg包装器实例
_ffmpeg_wrapper = None

def get_ffmpeg_wrapper():
    """获取全局FFmpeg包装器实例"""
    global _ffmpeg_wrapper
    if _ffmpeg_wrapper is None:
        _ffmpeg_wrapper = FFmpegWrapper()
    return _ffmpeg_wrapper

def apply_ffmpeg_wrapper_patch():
    """应用FFmpeg包装器补丁"""
    wrapper = get_ffmpeg_wrapper()
    wrapper.apply_patch()

# 在模块导入时自动应用补丁
apply_ffmpeg_wrapper_patch() 