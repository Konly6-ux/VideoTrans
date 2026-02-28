#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断 pip install 在打包环境中的行为
"""

import sys
import os
import subprocess
import shutil
from pathlib import Path

def test_pip_install():
    """测试 pip install 的各种情况"""
    print("=" * 70)
    print("诊断 pip install 行为")
    print("=" * 70)
    print()
    
    # 1. 检查环境
    print("1. 环境信息")
    print(f"   sys.executable: {sys.executable}")
    print(f"   sys.frozen: {getattr(sys, 'frozen', False)}")
    print(f"   Python 版本: {sys.version}")
    print()
    
    # 2. 查找 python.exe
    print("2. 查找 python.exe")
    python_exe = shutil.which("python")
    print(f"   shutil.which('python'): {python_exe}")
    
    if not python_exe:
        possible_paths = [
            r"C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe",
            r"C:\Python311\python.exe",
        ]
        for path in possible_paths:
            if os.path.exists(path):
                python_exe = path
                print(f"   找到: {path}")
                break
    
    if not python_exe:
        print("   ❌ 未找到 python.exe")
        return
    
    print(f"   ✅ 使用: {python_exe}")
    print()
    
    # 3. 测试 pip show（检查当前状态）
    print("3. 检查 edge-tts 当前状态")
    cmd_show = [python_exe, "-m", "pip", "show", "edge-tts"]
    print(f"   命令: {' '.join(cmd_show)}")
    
    result = subprocess.run(
        cmd_show,
        capture_output=True, text=True, timeout=30,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    
    print(f"   返回码: {result.returncode}")
    print(f"   stdout 长度: {len(result.stdout)}")
    print(f"   stderr 长度: {len(result.stderr)}")
    
    if result.stdout:
        print(f"   stdout 前200字符:")
        print(f"   {result.stdout[:200]}")
    else:
        print(f"   stdout: (空)")
    
    if result.stderr:
        print(f"   stderr 前200字符:")
        print(f"   {result.stderr[:200]}")
    else:
        print(f"   stderr: (空)")
    print()
    
    # 4. 测试 pip list（查看所有包）
    print("4. 查看所有已安装的包")
    cmd_list = [python_exe, "-m", "pip", "list"]
    print(f"   命令: {' '.join(cmd_list)}")
    
    result = subprocess.run(
        cmd_list,
        capture_output=True, text=True, timeout=30,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    
    print(f"   返回码: {result.returncode}")
    
    if result.stdout:
        # 查找 edge 相关的包
        lines = result.stdout.split('\n')
        edge_packages = [line for line in lines if 'edge' in line.lower()]
        if edge_packages:
            print(f"   找到 edge 相关包:")
            for pkg in edge_packages:
                print(f"      {pkg}")
        else:
            print(f"   未找到 edge 相关包")
    print()
    
    # 5. 测试 pip install（不带任何特殊参数）
    print("5. 测试 pip install edge-tts==7.2.7（标准）")
    cmd_install = [
        python_exe, "-m", "pip", "install", "edge-tts==7.2.7",
        "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
        "--disable-pip-version-check"
    ]
    print(f"   命令: {' '.join(cmd_install)}")
    
    result = subprocess.run(
        cmd_install,
        capture_output=True, text=True, timeout=120,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    
    print(f"   返回码: {result.returncode}")
    print(f"   stdout 长度: {len(result.stdout)}")
    print(f"   stderr 长度: {len(result.stderr)}")
    
    if result.stdout:
        print(f"   stdout:")
        print(f"   {result.stdout}")
    else:
        print(f"   stdout: (空)")
    
    if result.stderr:
        print(f"   stderr:")
        print(f"   {result.stderr}")
    else:
        print(f"   stderr: (空)")
    print()
    
    # 6. 测试 pip install（带 --force-reinstall）
    print("6. 测试 pip install edge-tts==7.2.7（--force-reinstall）")
    cmd_install_force = [
        python_exe, "-m", "pip", "install", "edge-tts==7.2.7",
        "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
        "--force-reinstall", "--no-deps",
        "--disable-pip-version-check"
    ]
    print(f"   命令: {' '.join(cmd_install_force)}")
    
    result = subprocess.run(
        cmd_install_force,
        capture_output=True, text=True, timeout=120,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    
    print(f"   返回码: {result.returncode}")
    print(f"   stdout 长度: {len(result.stdout)}")
    print(f"   stderr 长度: {len(result.stderr)}")
    
    if result.stdout:
        print(f"   stdout:")
        print(f"   {result.stdout}")
    else:
        print(f"   stdout: (空)")
    
    if result.stderr:
        print(f"   stderr:")
        print(f"   {result.stderr}")
    else:
        print(f"   stderr: (空)")
    print()
    
    # 7. 再次检查安装状态
    print("7. 再次检查 edge-tts 状态")
    result = subprocess.run(
        cmd_show,
        capture_output=True, text=True, timeout=30,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    
    print(f"   返回码: {result.returncode}")
    
    if result.stdout:
        print(f"   stdout:")
        print(f"   {result.stdout}")
    else:
        print(f"   stdout: (空)")
    print()
    
    # 8. 尝试导入 edge_tts
    print("8. 尝试导入 edge_tts")
    try:
        import edge_tts
        print(f"   ✅ 导入成功")
        
        try:
            version = edge_tts.__version__
            print(f"   版本: {version}")
        except AttributeError:
            print(f"   版本: Unknown (没有 __version__ 属性)")
        
        module_file = getattr(edge_tts, '__file__', 'Unknown')
        print(f"   模块路径: {module_file}")
        
    except ImportError as e:
        print(f"   ❌ 导入失败: {e}")
    print()
    
    print("=" * 70)
    print("诊断完成")
    print("=" * 70)

if __name__ == "__main__":
    test_pip_install()
    input("\n按回车键退出...")
