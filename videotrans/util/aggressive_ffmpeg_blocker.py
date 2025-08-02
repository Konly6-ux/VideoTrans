#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
激进FFmpeg拦截器 - 最激进的弹窗阻止方案
"""

import os
import sys
import subprocess
import ctypes
import threading
import time
import signal

# Windows API常量
SW_HIDE = 0
SW_MINIMIZE = 2
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010

# 获取Windows API函数
kernel32 = ctypes.windll.kernel32
user32 = ctypes.windll.user32
psapi = ctypes.windll.psapi

def apply_aggressive_ffmpeg_blocker():
    """应用激进FFmpeg拦截器"""
    try:
        print("[AGGRESSIVE] 开始应用激进FFmpeg拦截器...")
        
        # 设置环境变量
        os.environ['FFMPEG_NO_WINDOW'] = '1'
        os.environ['PYTHONUNBUFFERED'] = '1'
        os.environ['PYTHONIOENCODING'] = 'utf-8'
        os.environ['PYTHONLEGACYWINDOWSSTDIO'] = '1'
        os.environ['PYTHONLEGACYWINDOWSFSENCODING'] = '1'
        
        # 激进补丁subprocess.run
        original_run = subprocess.run
        
        def aggressive_patched_run(*args, **kwargs):
            """激进补丁的subprocess.run函数"""
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 最激进的窗口禁用设置
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW | 0x00000008 | 0x00000200 | 0x08000000
                    
                    # 创建STARTUPINFO结构
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    startupinfo.wShowWindow = SW_HIDE
                    kwargs['startupinfo'] = startupinfo
                
                # 强制捕获输出
                kwargs['capture_output'] = True
                kwargs['text'] = True
                
                # 添加shell=True和stdin=PIPE
                if 'shell' not in kwargs:
                    kwargs['shell'] = True
                if 'stdin' not in kwargs:
                    kwargs['stdin'] = subprocess.PIPE
                
                print(f"[AGGRESSIVE] 拦截subprocess.run FFmpeg调用: {' '.join(cmd)}")
            
            return original_run(*args, **kwargs)
        
        # 激进补丁subprocess.Popen
        original_popen = subprocess.Popen
        
        def aggressive_patched_popen(*args, **kwargs):
            """激进补丁的subprocess.Popen函数"""
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 最激进的窗口禁用设置
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW | 0x00000008 | 0x00000200 | 0x08000000
                    
                    # 创建STARTUPINFO结构
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    startupinfo.wShowWindow = SW_HIDE
                    kwargs['startupinfo'] = startupinfo
                
                # 确保输出被捕获
                if 'stdout' not in kwargs:
                    kwargs['stdout'] = subprocess.PIPE
                if 'stderr' not in kwargs:
                    kwargs['stderr'] = subprocess.PIPE
                
                # 添加shell=True和stdin=PIPE
                if 'shell' not in kwargs:
                    kwargs['shell'] = True
                if 'stdin' not in kwargs:
                    kwargs['stdin'] = subprocess.PIPE
                
                print(f"[AGGRESSIVE] 拦截subprocess.Popen FFmpeg调用: {' '.join(cmd)}")
            
            return original_popen(*args, **kwargs)
        
        # 应用补丁
        subprocess.run = aggressive_patched_run
        subprocess.Popen = aggressive_patched_popen
        
        # 启动激进窗口监控
        if sys.platform == 'win32':
            start_aggressive_window_monitor()
        
        # 启动进程杀手
        if sys.platform == 'win32':
            start_process_killer()
        
        print("[AGGRESSIVE] 激进FFmpeg拦截器已应用")
        return True
        
    except Exception as e:
        print(f"[AGGRESSIVE] 激进FFmpeg拦截器应用失败: {e}")
        return False

def start_aggressive_window_monitor():
    """启动激进窗口监控"""
    def aggressive_window_monitor():
        """激进窗口监控线程"""
        while True:
            try:
                # 查找所有窗口
                def enum_windows_callback(hwnd, windows):
                    if hwnd:
                        window_text = ctypes.create_unicode_buffer(256)
                        user32.GetWindowTextW(hwnd, window_text, 256)
                        window_title = window_text.value.lower()
                        
                        # 检查是否包含FFmpeg相关关键词
                        ffmpeg_keywords = ['ffmpeg', 'ffprobe', 'video', 'audio', 'convert', 'encode', 'decode']
                        if any(keyword in window_title for keyword in ffmpeg_keywords):
                            # 立即隐藏窗口
                            user32.ShowWindow(hwnd, SW_HIDE)
                            # 移动到屏幕外
                            user32.SetWindowPos(hwnd, 0, -10000, -10000, 0, 0, 0x0001 | 0x0002)
                            # 最小化
                            user32.ShowWindow(hwnd, SW_MINIMIZE)
                            # 防止获取焦点
                            user32.SetForegroundWindow(hwnd)
                            print(f"[AGGRESSIVE] 隐藏FFmpeg窗口: {window_title}")
                    return True
                
                # 枚举所有窗口
                user32.EnumWindows(enum_windows_callback, None)
                
                time.sleep(0.005)  # 每5ms检查一次（极频繁）
            except:
                time.sleep(0.1)
    
    # 启动监控线程
    monitor_thread = threading.Thread(target=aggressive_window_monitor, daemon=True)
    monitor_thread.start()
    print("[AGGRESSIVE] 激进窗口监控线程已启动")

def start_process_killer():
    """启动进程杀手"""
    def process_killer():
        """进程杀手线程"""
        while True:
            try:
                # 查找FFmpeg进程
                import psutil
                for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                    try:
                        proc_name = proc.info['name']
                        if proc_name and 'ffmpeg' in proc_name.lower():
                            # 检查进程是否有窗口
                            try:
                                # 获取进程的窗口句柄
                                hwnd = user32.FindWindowW(None, None)
                                while hwnd:
                                    _, pid = user32.GetWindowThreadProcessId(hwnd)
                                    if pid == proc.info['pid']:
                                        window_text = ctypes.create_unicode_buffer(256)
                                        user32.GetWindowTextW(hwnd, window_text, 256)
                                        if 'ffmpeg' in window_text.value.lower():
                                            # 强制隐藏窗口
                                            user32.ShowWindow(hwnd, SW_HIDE)
                                            user32.SetWindowPos(hwnd, 0, -10000, -10000, 0, 0, 0x0001 | 0x0002)
                                            print(f"[AGGRESSIVE] 强制隐藏FFmpeg进程窗口: {proc_name}")
                                    hwnd = user32.GetWindow(hwnd, 2)  # GW_HWNDNEXT
                            except:
                                pass
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
                
                time.sleep(0.05)  # 每50ms检查一次
            except:
                time.sleep(0.1)
    
    # 启动进程杀手线程
    killer_thread = threading.Thread(target=process_killer, daemon=True)
    killer_thread.start()
    print("[AGGRESSIVE] 进程杀手线程已启动")

# 在模块导入时自动应用补丁
apply_aggressive_ffmpeg_blocker() 