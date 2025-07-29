#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 服务器启动器
启动后台服务器，无命令行窗口
"""

import sys
import os
import time
import subprocess
import requests
from pathlib import Path

def hide_console():
    """隐藏控制台窗口 (Windows)"""
    try:
        import ctypes
        import ctypes.wintypes
        
        # 获取控制台窗口句柄
        kernel32 = ctypes.windll.kernel32
        user32 = ctypes.windll.user32
        
        # 获取当前控制台窗口
        console_window = kernel32.GetConsoleWindow()
        
        if console_window:
            # 隐藏窗口
            user32.ShowWindow(console_window, 0)  # SW_HIDE = 0
            return True
    except Exception as e:
        print(f"隐藏控制台失败: {e}")
    
    return False

def check_server_status(url="http://localhost:5000", timeout=2):
    """检查服务器状态"""
    try:
        response = requests.get(f"{url}/api/v1/health", timeout=timeout)
        return response.status_code == 200
    except:
        return False

def start_server_process():
    """启动服务器进程"""
    try:
        # 查找服务器可执行文件
        server_exe = None
        possible_paths = [
            "VideoTrans_LicenseServer.exe",
            "./VideoTrans_LicenseServer.exe",
            "./build_output/VideoTrans_LicenseServer.exe",
            "../build_output/VideoTrans_LicenseServer.exe"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                server_exe = path
                break
        
        if not server_exe:
            print("错误: 找不到服务器可执行文件")
            return None
        
        print(f"启动服务器: {server_exe}")
        
        # 启动服务器进程 (无窗口)
        if sys.platform == "win32":
            # Windows: 使用 CREATE_NO_WINDOW 标志
            process = subprocess.Popen(
                [server_exe],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        else:
            # Linux/Mac
            process = subprocess.Popen(
                [server_exe],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
        
        return process
        
    except Exception as e:
        print(f"启动服务器失败: {e}")
        return None

def wait_for_server_ready(max_wait=30):
    """等待服务器就绪"""
    print("等待服务器启动...")
    
    for i in range(max_wait):
        if check_server_status():
            print(f"[OK] 服务器已启动 (耗时 {i+1} 秒)")
            return True
        
        print(f"⏳ 等待中... ({i+1}/{max_wait})")
        time.sleep(1)
    
    print("[ERROR] 服务器启动超时")
    return False

def create_pid_file(process):
    """创建PID文件用于进程管理"""
    try:
        pid_file = Path("videotrans_server.pid")
        with open(pid_file, 'w') as f:
            f.write(str(process.pid))
        print(f"PID文件已创建: {pid_file} (PID: {process.pid})")
    except Exception as e:
        print(f"创建PID文件失败: {e}")

def show_startup_info():
    """显示启动信息"""
    print("="*50)
    print("[START] VideoTrans 授权服务器启动器")
    print("="*50)
    print("功能: 启动后台授权服务器")
    print("地址: http://localhost:5000")
    print("管理: 使用管理工具或Web界面")
    print("停止: 通过任务管理器结束进程")
    print("="*50)

def main():
    """主函数"""
    show_startup_info()
    
    # 检查服务器是否已经运行
    if check_server_status():
        print("[OK] 服务器已经在运行中")
        print("[REFRESH] 3秒后自动关闭启动器...")
        time.sleep(3)
        hide_console()
        return
    
    # 启动服务器
    process = start_server_process()
    if not process:
        print("[ERROR] 服务器启动失败")
        input("按回车键退出...")
        return
    
    # 创建PID文件
    create_pid_file(process)
    
    # 等待服务器就绪
    if wait_for_server_ready():
        print("[SUCCESS] 服务器启动成功!")
        print("[MOBILE] 可以使用管理工具或主程序了")
        print("[REFRESH] 5秒后自动隐藏此窗口...")
        
        # 倒计时
        for i in range(5, 0, -1):
            print(f"[TIME] {i} 秒后隐藏窗口...")
            time.sleep(1)
        
        # 隐藏控制台窗口
        if hide_console():
            print("[OK] 窗口已隐藏，服务器在后台运行")
        else:
            print("[WARN] 无法隐藏窗口，但服务器正在运行")
            print("[TIP] 您可以手动最小化此窗口")
    else:
        print("[ERROR] 服务器启动失败或超时")
        print("[SEARCH] 请检查错误信息或重试")
        
        # 终止进程
        try:
            process.terminate()
            process.wait(timeout=5)
        except:
            process.kill()
        
        input("按回车键退出...")

if __name__ == "__main__":
    main()