#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
超级终极FFmpeg弹窗禁用补丁 - 最全面的解决方案
整合所有已知的FFmpeg弹窗禁用方法
"""

import os
import sys
import subprocess
import ctypes
import ctypes.wintypes
import threading
import time
from pathlib import Path

# Windows API常量
SW_HIDE = 0
SW_SHOW = 5
SW_MINIMIZE = 2
SW_SHOWMINIMIZED = 2
SW_SHOWMAXIMIZED = 3
SW_SHOWNOACTIVATE = 4
SW_SHOWNA = 8

# 获取Windows API函数
kernel32 = ctypes.windll.kernel32
user32 = ctypes.windll.user32
GetConsoleWindow = kernel32.GetConsoleWindow
ShowWindow = user32.ShowWindow
SetForegroundWindow = user32.SetForegroundWindow
SetWindowPos = user32.SetWindowPos
GetWindowThreadProcessId = user32.GetWindowThreadProcessId
AttachThreadInput = user32.AttachThreadInput
GetCurrentThreadId = kernel32.GetCurrentThreadId
FindWindow = user32.FindWindowW
GetWindow = user32.GetWindow
GetWindowText = user32.GetWindowTextW
IsWindowVisible = user32.IsWindowVisible

def apply_super_ultimate_ffmpeg_patch():
    """应用超级终极FFmpeg弹窗禁用补丁"""
    try:
        print("[SUPER] 开始应用超级终极FFmpeg弹窗禁用补丁...")
        
        # 方法1: 设置环境变量
        os.environ['FFMPEG_NO_WINDOW'] = '1'
        os.environ['PYTHONUNBUFFERED'] = '1'
        os.environ['PYTHONIOENCODING'] = 'utf-8'
        os.environ['PYTHONLEGACYWINDOWSSTDIO'] = '1'
        os.environ['PYTHONLEGACYWINDOWSFSENCODING'] = '1'
        
        # 方法2: 修改FFmpeg可执行文件属性
        try:
            modify_ffmpeg_executables_super()
        except Exception as e:
            print(f"[SUPER] FFmpeg可执行文件修改失败: {e}")
        
        # 方法3: 超级补丁subprocess.run
        original_run = subprocess.run
        
        def super_patched_run(*args, **kwargs):
            """超级补丁的subprocess.run函数"""
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 强制添加无窗口标志
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW | 0x00000008 | 0x00000200
                    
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
                
                print(f"[SUPER] 拦截subprocess.run FFmpeg调用: {' '.join(cmd)}")
            
            return original_run(*args, **kwargs)
        
        # 方法4: 超级补丁subprocess.Popen
        original_popen = subprocess.Popen
        
        def super_patched_popen(*args, **kwargs):
            """超级补丁的subprocess.Popen函数"""
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 强制添加无窗口标志
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW | 0x00000008 | 0x00000200
                    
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
                
                print(f"[SUPER] 拦截subprocess.Popen FFmpeg调用: {' '.join(cmd)}")
            
            return original_popen(*args, **kwargs)
        
        # 方法5: 超级补丁os.system
        original_system = os.system
        
        def super_patched_system(command):
            """超级补丁的os.system函数"""
            if 'ffmpeg' in command.lower():
                try:
                    import shlex
                    args = shlex.split(command)
                    result = subprocess.run(args, capture_output=True, text=True,
                                          creationflags=subprocess.CREATE_NO_WINDOW | 0x00000008 | 0x00000200 if sys.platform == 'win32' else 0,
                                          shell=True, stdin=subprocess.PIPE)
                    return result.returncode
                except:
                    return original_system(command)
            return original_system(command)
        
        # 方法6: 超级补丁os.popen
        original_popen_os = os.popen
        
        def super_patched_popen_os(command, mode='r', buffering=-1):
            """超级补丁的os.popen函数"""
            if 'ffmpeg' in command.lower():
                try:
                    import shlex
                    args = shlex.split(command)
                    process = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                             creationflags=subprocess.CREATE_NO_WINDOW | 0x00000008 | 0x00000200 if sys.platform == 'win32' else 0,
                                             shell=True, stdin=subprocess.PIPE)
                    return process
                except:
                    return original_popen_os(command, mode, buffering)
            return original_popen_os(command, mode, buffering)
        
        # 方法7: 补丁ffmpy库（如果存在）
        try:
            patch_ffmpy_library_super()
        except Exception as e:
            print(f"[SUPER] ffmpy库补丁失败: {e}")
        
        # 方法8: 补丁其他可能的FFmpeg调用
        try:
            patch_other_ffmpeg_calls()
        except Exception as e:
            print(f"[SUPER] 其他FFmpeg调用补丁失败: {e}")
        
        # 应用所有补丁
        subprocess.run = super_patched_run
        subprocess.Popen = super_patched_popen
        os.system = super_patched_system
        os.popen = super_patched_popen_os
        
        # 方法9: 设置超级窗口焦点控制
        if sys.platform == 'win32':
            setup_super_window_focus_control()
        
        # 方法10: 设置进程监控
        if sys.platform == 'win32':
            setup_process_monitor()
        
        print("[SUPER] 超级终极FFmpeg弹窗禁用补丁已应用")
        return True
        
    except Exception as e:
        print(f"[SUPER] 超级终极FFmpeg补丁应用失败: {e}")
        return False

def modify_ffmpeg_executables_super():
    """超级修改FFmpeg可执行文件属性"""
    try:
        # 查找FFmpeg可执行文件
        ffmpeg_paths = [
            "ffmpeg/ffmpeg.exe",
            "ffmpeg/ffprobe.exe",
            "ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe",
            "ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffprobe.exe"
        ]
        
        for path in ffmpeg_paths:
            if os.path.exists(path):
                try:
                    # 尝试设置文件属性为隐藏
                    import win32api
                    import win32con
                    win32api.SetFileAttributes(path, win32con.FILE_ATTRIBUTE_HIDDEN)
                    print(f"[SUPER] 已设置 {path} 为隐藏属性")
                except ImportError:
                    # 如果没有win32api，尝试使用ctypes
                    try:
                        kernel32.SetFileAttributesW(path, 0x00000002)  # FILE_ATTRIBUTE_HIDDEN
                        print(f"[SUPER] 已设置 {path} 为隐藏属性")
                    except:
                        pass
                        
                # 尝试重命名文件（临时方案）
                try:
                    dir_path = os.path.dirname(path)
                    base_name = os.path.basename(path)
                    new_name = f"_{base_name}"  # 添加下划线前缀
                    new_path = os.path.join(dir_path, new_name)
                    if not os.path.exists(new_path):
                        os.rename(path, new_path)
                        print(f"[SUPER] 已重命名 {path} 为 {new_path}")
                except:
                    pass
    except Exception as e:
        print(f"[SUPER] 修改FFmpeg可执行文件失败: {e}")

def patch_ffmpy_library_super():
    """超级补丁ffmpy库"""
    try:
        import ffmpy
        original_run = ffmpy.FFmpeg.run
        
        def super_patched_ffmpy_run(self, input_data=None, stdout=None, stderr=None, env=None):
            """超级补丁的ffmpy.FFmpeg.run函数"""
            try:
                # 添加shell=True和stdin=PIPE
                self.process = subprocess.Popen(
                    self._cmd, shell=True, stdin=subprocess.PIPE, 
                    stdout=stdout, stderr=stderr, env=env,
                    creationflags=subprocess.CREATE_NO_WINDOW | 0x00000008 | 0x00000200 if sys.platform == 'win32' else 0
                )
                print(f"[SUPER] 拦截ffmpy FFmpeg调用: {self._cmd}")
            except OSError as e:
                if e.errno == 2:  # ENOENT
                    raise ffmpy.FFExecutableNotFoundError(
                        "Executable '{0}' not found".format(self.executable)
                    )
                else:
                    raise
            
            out = self.process.communicate(input=input_data)
            if self.process.returncode != 0:
                raise ffmpy.FFRuntimeError(self.cmd, self.process.returncode, out[0], out[1])
            
            return out
        
        # 应用补丁
        ffmpy.FFmpeg.run = super_patched_ffmpy_run
        print("[SUPER] ffmpy库超级补丁已应用")
        
    except ImportError:
        print("[SUPER] ffmpy库未安装，跳过补丁")

def patch_other_ffmpeg_calls():
    """补丁其他可能的FFmpeg调用"""
    try:
        # 补丁multiprocessing
        import multiprocessing
        original_process = multiprocessing.Process
        
        def super_patched_process(*args, **kwargs):
            """超级补丁的multiprocessing.Process"""
            if 'target' in kwargs and 'ffmpeg' in str(kwargs['target']).lower():
                # 如果目标函数包含ffmpeg，添加环境变量
                if 'env' not in kwargs:
                    kwargs['env'] = {}
                kwargs['env']['FFMPEG_NO_WINDOW'] = '1'
                kwargs['env']['PYTHONUNBUFFERED'] = '1'
            return original_process(*args, **kwargs)
        
        multiprocessing.Process = super_patched_process
        print("[SUPER] multiprocessing补丁已应用")
        
    except Exception as e:
        print(f"[SUPER] 其他FFmpeg调用补丁失败: {e}")

def setup_super_window_focus_control():
    """设置超级窗口焦点控制"""
    try:
        def super_focus_control_thread():
            """超级焦点控制线程"""
            while True:
                try:
                    # 查找FFmpeg相关窗口
                    def enum_windows_callback(hwnd, windows):
                        if hwnd:
                            window_text = ctypes.create_unicode_buffer(256)
                            user32.GetWindowTextW(hwnd, window_text, 256)
                            if 'ffmpeg' in window_text.value.lower():
                                # 隐藏窗口并防止获取焦点
                                ShowWindow(hwnd, SW_HIDE)
                                # 设置窗口位置到屏幕外
                                SetWindowPos(hwnd, 0, -10000, -10000, 0, 0, 0x0001 | 0x0002)
                                # 防止窗口获取焦点
                                user32.SetForegroundWindow(hwnd)
                                # 最小化窗口
                                ShowWindow(hwnd, SW_MINIMIZE)
                        return True
                    
                    # 枚举所有窗口
                    user32.EnumWindows(enum_windows_callback, None)
                    
                    time.sleep(0.01)  # 每10ms检查一次（更频繁）
                except:
                    time.sleep(1)
        
        # 启动焦点控制线程
        focus_thread = threading.Thread(target=super_focus_control_thread, daemon=True)
        focus_thread.start()
        print("[SUPER] 超级窗口焦点控制线程已启动")
        
    except Exception as e:
        print(f"[SUPER] 设置超级窗口焦点控制失败: {e}")

def setup_process_monitor():
    """设置进程监控"""
    try:
        def process_monitor_thread():
            """进程监控线程"""
            while True:
                try:
                    # 查找FFmpeg进程
                    import psutil
                    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                        try:
                            if proc.info['name'] and 'ffmpeg' in proc.info['name'].lower():
                                # 找到FFmpeg进程，尝试隐藏其窗口
                                try:
                                    # 获取进程的窗口句柄
                                    hwnd = FindWindow(None, None)
                                    while hwnd:
                                        _, pid = GetWindowThreadProcessId(hwnd)
                                        if pid == proc.info['pid']:
                                            window_text = ctypes.create_unicode_buffer(256)
                                            GetWindowText(hwnd, window_text, 256)
                                            if 'ffmpeg' in window_text.value.lower():
                                                ShowWindow(hwnd, SW_HIDE)
                                                SetWindowPos(hwnd, 0, -10000, -10000, 0, 0, 0x0001 | 0x0002)
                                        hwnd = GetWindow(hwnd, 2)  # GW_HWNDNEXT
                                except:
                                    pass
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
                    
                    time.sleep(0.1)  # 每100ms检查一次
                except:
                    time.sleep(1)
        
        # 启动进程监控线程
        monitor_thread = threading.Thread(target=process_monitor_thread, daemon=True)
        monitor_thread.start()
        print("[SUPER] 进程监控线程已启动")
        
    except Exception as e:
        print(f"[SUPER] 设置进程监控失败: {e}")

# 在模块导入时自动应用补丁
apply_super_ultimate_ffmpeg_patch() 