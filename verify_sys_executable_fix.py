#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证 sys.executable 修复
测试在打包环境中能否找到正确的 python.exe
"""

import sys
import os
import shutil
import subprocess

def test_find_python():
    """测试查找 python.exe"""
    print("=" * 80)
    print("测试查找 python.exe")
    print("=" * 80)
    print()
    
    # 显示当前环境
    print(f"sys.executable: {sys.executable}")
    print(f"sys.frozen: {getattr(sys, 'frozen', False)}")
    print()
    
    # 方法1：使用 shutil.which
    print("[方法1] 使用 shutil.which('python')...")
    python_from_path = shutil.which("python")
    if python_from_path:
        print(f"  ✅ 找到: {python_from_path}")
    else:
        print(f"  ❌ 未找到")
    print()
    
    # 方法2：检查常见路径
    print("[方法2] 检查常见路径...")
    possible_paths = [
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe",
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python310\python.exe",
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python39\python.exe",
        r"C:\Python311\python.exe",
        r"C:\Python310\python.exe",
        r"C:\Python39\python.exe",
    ]
    
    found_paths = []
    for path in possible_paths:
        if os.path.exists(path):
            print(f"  ✅ 找到: {path}")
            found_paths.append(path)
        else:
            print(f"  ❌ 不存在: {path}")
    print()
    
    # 选择最佳的 python.exe
    python_exe = python_from_path or (found_paths[0] if found_paths else None)
    
    if not python_exe:
        print("❌ 未找到任何可用的 python.exe")
        return False
    
    print(f"✅ 选择的 python.exe: {python_exe}")
    print()
    
    # 测试执行 Python 代码
    print("[测试] 执行 Python 代码...")
    try:
        result = subprocess.run(
            [python_exe, '-c', 'import sys; print(sys.version)'],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        if result.returncode == 0:
            print(f"  ✅ 成功")
            print(f"  Python 版本: {result.stdout.strip()}")
        else:
            print(f"  ❌ 失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"  ❌ 异常: {e}")
        return False
    print()
    
    # 测试获取 site-packages
    print("[测试] 获取 site-packages...")
    try:
        result = subprocess.run(
            [python_exe, '-c', 'import site; print(site.getsitepackages()[0])'],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        if result.returncode == 0:
            site_packages = result.stdout.strip()
            print(f"  ✅ 成功")
            print(f"  site-packages: {site_packages}")
            
            # 验证路径是否存在
            if os.path.exists(site_packages):
                print(f"  ✅ 路径存在")
                
                # 检查 edge-tts 是否在其中
                edge_tts_path = os.path.join(site_packages, 'edge_tts')
                if os.path.exists(edge_tts_path):
                    print(f"  ✅ edge-tts 存在: {edge_tts_path}")
                else:
                    print(f"  ⚠️ edge-tts 不存在: {edge_tts_path}")
            else:
                print(f"  ❌ 路径不存在")
                return False
        else:
            print(f"  ❌ 失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"  ❌ 异常: {e}")
        return False
    print()
    
    return True

def test_sys_path_priority():
    """测试 sys.path 优先级"""
    print("=" * 80)
    print("测试 sys.path 优先级")
    print("=" * 80)
    print()
    
    # 获取 site-packages
    python_exe = shutil.which("python")
    if not python_exe:
        print("❌ 未找到 python.exe")
        return False
    
    try:
        result = subprocess.run(
            [python_exe, '-c', 'import site; print(site.getsitepackages()[0])'],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        if result.returncode == 0:
            site_packages = result.stdout.strip()
            print(f"site-packages: {site_packages}")
            print()
            
            # 检查是否在 sys.path 中
            if site_packages in sys.path:
                index = sys.path.index(site_packages)
                print(f"✅ site-packages 在 sys.path 中")
                print(f"   位置: {index}")
                print(f"   优先级: {'高' if index < 3 else '中' if index < 10 else '低'}")
            else:
                print(f"❌ site-packages 不在 sys.path 中")
                return False
            print()
            
            # 显示 sys.path 前5个
            print("sys.path 前5个:")
            for i, path in enumerate(sys.path[:5]):
                print(f"  [{i}] {path}")
            print()
            
            return True
        else:
            print(f"❌ 获取 site-packages 失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 异常: {e}")
        return False

if __name__ == "__main__":
    try:
        print("\n")
        print("🔍 验证 sys.executable 修复")
        print("\n")
        
        # 测试1：查找 python.exe
        test1 = test_find_python()
        
        # 测试2：sys.path 优先级
        test2 = test_sys_path_priority()
        
        # 总结
        print("=" * 80)
        print("测试总结")
        print("=" * 80)
        print()
        print(f"查找 python.exe: {'✅ 成功' if test1 else '❌ 失败'}")
        print(f"sys.path 优先级: {'✅ 成功' if test2 else '❌ 失败'}")
        print()
        
        if test1 and test2:
            print("✅ 所有测试通过！")
            print()
            print("💡 下一步：")
            print("   1. 重新构建 EXE: python 完全自动构建脚本.py")
            print("   2. 运行 EXE 并测试自动更新")
            sys.exit(0)
        else:
            print("❌ 部分测试失败")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n❌ 测试异常: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
