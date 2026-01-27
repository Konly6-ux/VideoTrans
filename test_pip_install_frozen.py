#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试在打包环境中 pip install 是否正确工作
"""

import sys
import os
import subprocess
import shutil

def test_pip_install():
    """测试 pip install"""
    print("=" * 60)
    print("测试 pip install 在打包环境中的行为")
    print("=" * 60)
    print()
    
    # 1. 检查当前环境
    print("[1] 检查当前环境")
    print(f"   sys.executable: {sys.executable}")
    print(f"   frozen: {getattr(sys, 'frozen', False)}")
    print()
    
    # 2. 找到 python.exe
    print("[2] 查找 python.exe")
    python_exe = shutil.which("python")
    if python_exe:
        print(f"   ✅ 找到: {python_exe}")
    else:
        print(f"   ❌ 未找到，尝试常见路径...")
        possible_paths = [
            r"C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe",
            r"C:\Python311\python.exe",
        ]
        for path in possible_paths:
            if os.path.exists(path):
                python_exe = path
                print(f"   ✅ 找到: {python_exe}")
                break
    
    if not python_exe:
        print(f"   ❌ 无法找到 python.exe")
        return False
    
    print()
    
    # 3. 测试 pip show（安装前）
    print("[3] 测试 pip show（安装前）")
    result = subprocess.run(
        [python_exe, "-m", "pip", "show", "edge-tts"],
        capture_output=True, text=True, timeout=10,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    if result.returncode == 0:
        print(f"   ✅ 已安装")
        for line in result.stdout.split('\n')[:5]:
            print(f"      {line}")
    else:
        print(f"   ❌ 未安装")
    print()
    
    # 4. 卸载 edge-tts
    print("[4] 卸载 edge-tts")
    result = subprocess.run(
        [python_exe, "-m", "pip", "uninstall", "edge-tts", "-y"],
        capture_output=True, text=True, timeout=30,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    if result.returncode == 0:
        print(f"   ✅ 卸载成功")
    else:
        print(f"   ⚠️ 卸载失败或未安装: {result.stderr[:100]}")
    print()
    
    # 5. 安装 edge-tts
    print("[5] 安装 edge-tts==7.2.7")
    print(f"   命令: {python_exe} -m pip install edge-tts==7.2.7")
    result = subprocess.run(
        [python_exe, "-m", "pip", "install", "edge-tts==7.2.7",
         "-i", "https://pypi.tuna.tsinghua.edu.cn/simple",
         "--upgrade", "--disable-pip-version-check"],
        capture_output=True, text=True, timeout=120,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    
    print(f"   返回码: {result.returncode}")
    if result.stdout:
        print(f"   stdout: {result.stdout[:300]}")
    if result.stderr:
        print(f"   stderr: {result.stderr[:300]}")
    
    if result.returncode == 0:
        print(f"   ✅ 安装成功")
    else:
        print(f"   ❌ 安装失败")
        return False
    
    print()
    
    # 6. 验证安装
    print("[6] 验证安装（pip show）")
    result = subprocess.run(
        [python_exe, "-m", "pip", "show", "edge-tts"],
        capture_output=True, text=True, timeout=10,
        creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
    )
    if result.returncode == 0:
        print(f"   ✅ 验证成功")
        for line in result.stdout.split('\n'):
            if line.strip():
                print(f"      {line}")
    else:
        print(f"   ❌ 验证失败")
        print(f"      {result.stderr}")
        return False
    
    print()
    
    # 7. 测试导入
    print("[7] 测试导入")
    try:
        # 删除旧模块
        if 'edge_tts' in sys.modules:
            del sys.modules['edge_tts']
        
        # 获取 site-packages 路径
        result = subprocess.run(
            [python_exe, '-c', 'import site; sp = site.getsitepackages(); print(sp[1] if len(sp) > 1 else sp[0])'],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        if result.returncode == 0:
            site_packages = result.stdout.strip()
            print(f"   site-packages: {site_packages}")
            
            # 添加到 sys.path
            if site_packages not in sys.path:
                sys.path.insert(0, site_packages)
                print(f"   ✅ 已添加到 sys.path")
        
        # 导入
        import edge_tts
        print(f"   ✅ 导入成功")
        print(f"      模块路径: {edge_tts.__file__}")
        
        # 获取版本
        try:
            version = edge_tts.__version__
        except AttributeError:
            try:
                from importlib.metadata import version as get_version
                version = get_version('edge-tts')
            except Exception:
                version = "Unknown"
        
        print(f"      版本: {version}")
        
        if version == "7.2.7":
            print(f"   ✅ 版本正确")
            return True
        else:
            print(f"   ⚠️ 版本不匹配: 期望 7.2.7, 实际 {version}")
            return False
        
    except Exception as e:
        print(f"   ❌ 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_pip_install()
    print()
    print("=" * 60)
    if success:
        print("✅ 测试通过！pip install 工作正常")
    else:
        print("❌ 测试失败！pip install 有问题")
    print("=" * 60)
