#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试在打包环境中查找 python.exe
"""

import sys
import os
import subprocess

def test_find_python():
    """测试查找 python.exe"""
    print("=" * 60)
    print("查找 Python 可执行文件测试")
    print("=" * 60)
    print()
    
    # 模拟打包环境
    print("📋 步骤 1: 模拟打包环境")
    print("-" * 60)
    sys.frozen = True
    print(f"已设置 sys.frozen = True")
    print(f"sys.executable = {sys.executable}")
    print()
    
    # 方法1：尝试常见的 python 命令
    print("📋 步骤 2: 尝试常见的 python 命令")
    print("-" * 60)
    
    python_exe = None
    for cmd in ['python', 'python3', 'python.exe']:
        try:
            result = subprocess.run(
                [cmd, '--version'],
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            if result.returncode == 0:
                python_exe = cmd
                print(f"找到: {cmd}")
                print(f"版本: {result.stdout.strip()}")
                break
        except Exception as e:
            print(f"尝试 {cmd}: 失败 ({str(e)[:50]})")
    
    print()
    
    if not python_exe:
        print("未通过命令找到 Python")
        print()
        
        # 方法2：从注册表查找（Windows）
        if sys.platform == 'win32':
            print("📋 步骤 3: 从注册表查找（Windows）")
            print("-" * 60)
            
            try:
                import winreg
                for version in ['3.11', '3.10', '3.9', '3.8', '3.7']:
                    try:
                        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                                            f'SOFTWARE\\Python\\PythonCore\\{version}\\InstallPath')
                        install_path, _ = winreg.QueryValueEx(key, '')
                        winreg.CloseKey(key)
                        
                        test_python = os.path.join(install_path, 'python.exe')
                        if os.path.exists(test_python):
                            python_exe = test_python
                            print(f"找到: {test_python}")
                            print(f"版本: {version}")
                            break
                        else:
                            print(f"注册表中有 {version}，但文件不存在: {test_python}")
                    except Exception as e:
                        print(f"检查版本 {version}: 失败")
            except Exception as e:
                print(f"无法访问注册表: {e}")
            
            print()
    
    if python_exe:
        print("=" * 60)
        print(f"找到 Python: {python_exe}")
        print("=" * 60)
        print()
        
        # 测试 pip show
        print("📋 步骤 4: 测试 pip show")
        print("-" * 60)
        
        try:
            result = subprocess.run(
                [python_exe, "-m", "pip", "show", "edge-tts"],
                capture_output=True,
                text=True,
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            
            if result.returncode == 0:
                print("pip show 成功")
                print()
                
                # 解析 Location
                for line in result.stdout.split('\n'):
                    if line.startswith('Location:'):
                        location = line.split(':', 1)[1].strip()
                        print(f"Location: {location}")
                        
                        # 验证
                        if os.path.exists(location):
                            print(f"路径存在")
                            
                            edge_path = os.path.join(location, 'edge_tts')
                            if os.path.exists(edge_path):
                                print(f"edge_tts 存在")
                                print()
                                print("=" * 60)
                                print("测试通过！")
                                print("=" * 60)
                                return True
                            else:
                                print(f"edge_tts 不存在")
                        else:
                            print(f"路径不存在")
                        break
            else:
                print(f"pip show 失败: {result.stderr}")
        
        except subprocess.TimeoutExpired:
            print("pip show 超时")
        except Exception as e:
            print(f"pip show 异常: {e}")
    else:
        print("=" * 60)
        print("未找到 Python")
        print("=" * 60)
    
    return False


if __name__ == "__main__":
    success = test_find_python()
    sys.exit(0 if success else 1)
