#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全局subprocess monkey patch
在程序启动时自动应用，确保所有subprocess调用都无弹窗
"""

import subprocess as _original_subprocess
import sys

# 保存原始函数
_original_run = _original_subprocess.run
_original_call = _original_subprocess.call
_original_Popen = _original_subprocess.Popen
_original_check_output = _original_subprocess.check_output

def _add_no_window_kwargs(kwargs):
    """添加无弹窗参数"""
    if sys.platform == 'win32':
        if 'creationflags' not in kwargs:
            kwargs['creationflags'] = _original_subprocess.CREATE_NO_WINDOW
        
        if 'startupinfo' not in kwargs:
            startupinfo = _original_subprocess.STARTUPINFO()
            startupinfo.dwFlags |= _original_subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = _original_subprocess.SW_HIDE
            kwargs['startupinfo'] = startupinfo
        
        # 如果使用shell=True，添加额外的保护
        if kwargs.get('shell', False):
            # 尝试转换为shell=False
            # 但保留shell=True以防某些命令需要
            pass
    
    return kwargs

def patched_run(*args, **kwargs):
    """包装subprocess.run"""
    kwargs = _add_no_window_kwargs(kwargs)
    return _original_run(*args, **kwargs)

def patched_call(*args, **kwargs):
    """包装subprocess.call"""
    kwargs = _add_no_window_kwargs(kwargs)
    return _original_call(*args, **kwargs)

def patched_Popen(*args, **kwargs):
    """包装subprocess.Popen"""
    kwargs = _add_no_window_kwargs(kwargs)
    return _original_Popen(*args, **kwargs)

def patched_check_output(*args, **kwargs):
    """包装subprocess.check_output"""
    kwargs = _add_no_window_kwargs(kwargs)
    return _original_check_output(*args, **kwargs)

# 应用monkey patch
_original_subprocess.run = patched_run
_original_subprocess.call = patched_call
_original_subprocess.Popen = patched_Popen
_original_subprocess.check_output = patched_check_output

print("[MONKEY_PATCH] subprocess无弹窗补丁已应用")
