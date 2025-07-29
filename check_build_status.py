#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查构建状态脚本
"""

import os
import time
from pathlib import Path

def check_build_status():
    """检查构建状态"""
    print("检查构建状态...")
    
    # 检查dist目录
    dist_dir = Path('dist')
    if dist_dir.exists():
        exe_files = list(dist_dir.glob('*.exe'))
        if exe_files:
            exe_file = exe_files[0]
            file_size = exe_file.stat().st_size / (1024 * 1024)
            print(f"找到可执行文件: {exe_file.name}")
            print(f"文件大小: {file_size:.2f} MB")
            return True
        else:
            print("dist目录存在但没有可执行文件")
    else:
        print("dist目录不存在")
    
    # 检查build目录
    build_dir = Path('build')
    if build_dir.exists():
        print("build目录存在，构建可能正在进行...")
        build_subdirs = list(build_dir.iterdir())
        if build_subdirs:
            print(f"build子目录: {[d.name for d in build_subdirs if d.is_dir()]}")
    else:
        print("build目录不存在")
    
    # 检查安装包目录
    package_dir = Path("Mimi定制版_安装包")
    if package_dir.exists():
        print("找到安装包目录:")
        for item in package_dir.iterdir():
            if item.is_file():
                size = item.stat().st_size / (1024 * 1024)
                print(f"  {item.name}: {size:.2f} MB")
            else:
                print(f"  {item.name}/ (目录)")
        return True
    else:
        print("安装包目录不存在")
    
    return False

def check_processes():
    """检查Python进程"""
    try:
        import psutil
        python_processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                if 'python' in proc.info['name'].lower():
                    cmdline = ' '.join(proc.info['cmdline']) if proc.info['cmdline'] else ''
                    if 'simple_build' in cmdline or 'PyInstaller' in cmdline:
                        python_processes.append(f"PID {proc.info['pid']}: {cmdline}")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        if python_processes:
            print("发现构建相关进程:")
            for proc in python_processes:
                print(f"  {proc}")
        else:
            print("没有发现构建相关进程")
            
    except ImportError:
        print("无法检查进程 (psutil未安装)")

if __name__ == "__main__":
    print("="*50)
    print("        构建状态检查")
    print("="*50)
    
    if check_build_status():
        print("\n构建成功完成！")
    else:
        print("\n构建尚未完成或失败")
        check_processes()
    
    print("="*50) 