#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版终极FFmpeg弹窗禁用补丁 - 整合多种解决方案
参考：
1. https://www.codeleading.com/article/84265634706/ - 代码先锋网解决方案
2. https://blog.csdn.net/qq_37934722/article/details/129961010 - CSDN解决方案
"""

import os
import sys
import subprocess
import ctypes
import ctypes.wintypes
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

def apply_enhanced_ultimate_ffmpeg_patch():
    """应用增强版终极FFmpeg弹窗禁用补丁"""
    try:
        print("[ENHANCED] 开始应用增强版终极FFmpeg弹窗禁用补丁...")
        
        # 方法1: 设置环境变量
        os.environ['FFMPEG_NO_WINDOW'] = '1'
        os.environ['PYTHONUNBUFFERED'] = '1'
        os.environ['PYTHONIOENCODING'] = 'utf-8'
        
        # 方法2: 修改FFmpeg可执行文件属性（如果可能）
        try:
            modify_ffmpeg_executables()
        except Exception as e:
            print(f"[ENHANCED] FFmpeg可执行文件修改失败: {e}")
        
        # 方法3: 补丁subprocess.run（整合代码先锋网方案）
        original_run = subprocess.run
        
        def patched_run(*args, **kwargs):
            """补丁的subprocess.run函数"""
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 强制添加无窗口标志
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW | 0x00000008
                    
                    # 创建STARTUPINFO结构
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    startupinfo.wShowWindow = SW_HIDE
                    kwargs['startupinfo'] = startupinfo
                
                # 强制捕获输出
                kwargs['capture_output'] = True
                kwargs['text'] = True
                
                # 整合代码先锋网方案：添加shell=True（如果可能）
                if 'shell' not in kwargs:
                    kwargs['shell'] = True
                
                print(f"[ENHANCED] 拦截subprocess.run FFmpeg调用: {' '.join(cmd)}")
            
            return original_run(*args, **kwargs)
        
        # 方法4: 补丁subprocess.Popen（整合代码先锋网方案）
        original_popen = subprocess.Popen
        
        def patched_popen(*args, **kwargs):
            """补丁的subprocess.Popen函数"""
            cmd = args[0] if args else kwargs.get('cmd', [])
            if isinstance(cmd, list) and any('ffmpeg' in str(arg).lower() for arg in cmd):
                # 强制添加无窗口标志
                if sys.platform == 'win32':
                    kwargs['creationflags'] = subprocess.CREATE_NO_WINDOW | 0x00000008
                    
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
                
                # 整合代码先锋网方案：添加shell=True和stdin=PIPE
                if 'shell' not in kwargs:
                    kwargs['shell'] = True
                if 'stdin' not in kwargs:
                    kwargs['stdin'] = subprocess.PIPE
                
                print(f"[ENHANCED] 拦截subprocess.Popen FFmpeg调用: {' '.join(cmd)}")
            
            return original_popen(*args, **kwargs)
        
        # 方法5: 补丁os.system
        original_system = os.system
        
        def patched_system(command):
            """补丁的os.system函数"""
            if 'ffmpeg' in command.lower():
                try:
                    import shlex
                    args = shlex.split(command)
                    result = subprocess.run(args, capture_output=True, text=True,
                                          creationflags=subprocess.CREATE_NO_WINDOW | 0x00000008 if sys.platform == 'win32' else 0,
                                          shell=True, stdin=subprocess.PIPE)
                    return result.returncode
                except:
                    return original_system(command)
            return original_system(command)
        
        # 方法6: 补丁os.popen
        original_popen_os = os.popen
        
        def patched_popen_os(command, mode='r', buffering=-1):
            """补丁的os.popen函数"""
            if 'ffmpeg' in command.lower():
                try:
                    import shlex
                    args = shlex.split(command)
                    process = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                             creationflags=subprocess.CREATE_NO_WINDOW | 0x00000008 if sys.platform == 'win32' else 0,
                                             shell=True, stdin=subprocess.PIPE)
                    return process
                except:
                    return original_popen_os(command, mode, buffering)
            return original_popen_os(command, mode, buffering)
        
        # 方法7: 补丁ffmpy库（如果存在）
        try:
            patch_ffmpy_library()
        except Exception as e:
            print(f"[ENHANCED] ffmpy库补丁失败: {e}")
        
        # 应用所有补丁
        subprocess.run = patched_run
        subprocess.Popen = patched_popen
        os.system = patched_system
        os.popen = patched_popen_os
        
        # 方法8: 设置全局窗口焦点控制
        if sys.platform == 'win32':
            setup_enhanced_window_focus_control()
        
        print("[ENHANCED] 增强版终极FFmpeg弹窗禁用补丁已应用")
        return True
        
    except Exception as e:
        print(f"[ENHANCED] 增强版终极FFmpeg补丁应用失败: {e}")
        return False

def modify_ffmpeg_executables():
    """修改FFmpeg可执行文件属性"""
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
                    print(f"[ENHANCED] 已设置 {path} 为隐藏属性")
                except ImportError:
                    # 如果没有win32api，尝试使用ctypes
                    try:
                        kernel32.SetFileAttributesW(path, 0x00000002)  # FILE_ATTRIBUTE_HIDDEN
                        print(f"[ENHANCED] 已设置 {path} 为隐藏属性")
                    except:
                        pass
    except Exception as e:
        print(f"[ENHANCED] 修改FFmpeg可执行文件失败: {e}")

def patch_ffmpy_library():
    """补丁ffmpy库（参考代码先锋网方案）"""
    try:
        import ffmpy
        original_run = ffmpy.FFmpeg.run
        
        def patched_ffmpy_run(self, input_data=None, stdout=None, stderr=None, env=None):
            """补丁的ffmpy.FFmpeg.run函数"""
            try:
                # 整合代码先锋网方案：添加shell=True和stdin=PIPE
                self.process = subprocess.Popen(
                    self._cmd, shell=True, stdin=subprocess.PIPE, 
                    stdout=stdout, stderr=stderr, env=env,
                    creationflags=subprocess.CREATE_NO_WINDOW | 0x00000008 if sys.platform == 'win32' else 0
                )
                print(f"[ENHANCED] 拦截ffmpy FFmpeg调用: {self._cmd}")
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
        ffmpy.FFmpeg.run = patched_ffmpy_run
        print("[ENHANCED] ffmpy库补丁已应用")
        
    except ImportError:
        print("[ENHANCED] ffmpy库未安装，跳过补丁")

def setup_enhanced_window_focus_control():
    """设置增强版窗口焦点控制"""
    try:
        # 创建一个线程来监控和控制FFmpeg窗口
        import threading
        import time
        
        def enhanced_focus_control_thread():
            """增强版焦点控制线程"""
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
                        return True
                    
                    # 枚举所有窗口
                    user32.EnumWindows(enum_windows_callback, None)
                    
                    time.sleep(0.05)  # 每50ms检查一次（更频繁）
                except:
                    time.sleep(1)
        
        # 启动焦点控制线程
        focus_thread = threading.Thread(target=enhanced_focus_control_thread, daemon=True)
        focus_thread.start()
        print("[ENHANCED] 增强版窗口焦点控制线程已启动")
        
    except Exception as e:
        print(f"[ENHANCED] 设置增强版窗口焦点控制失败: {e}")

# 在模块导入时自动应用补丁
apply_enhanced_ultimate_ffmpeg_patch() 