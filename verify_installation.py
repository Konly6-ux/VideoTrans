#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证 edge-tts 安装情况
"""

import sys
import subprocess

def verify_installation():
    """验证安装"""
    print("=" * 80)
    print("验证 edge-tts 安装情况")
    print("=" * 80)
    print()
    
    # 1. 检查 Python 环境中的版本
    print("[1/4] 检查 Python 环境中的版本...")
    try:
        # 强制重新导入
        if 'edge_tts' in sys.modules:
            del sys.modules['edge_tts']
        
        import edge_tts
        print(f"✅ Python 环境版本: {edge_tts.__version__}")
        print(f"   模块路径: {edge_tts.__file__}")
    except ImportError as e:
        print(f"❌ 未安装: {e}")
        return False
    print()
    
    # 2. 使用 pip show 检查
    print("[2/4] 使用 pip show 检查...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "show", "edge-tts"],
            capture_output=True, text=True, timeout=10
        )
        
        if result.returncode == 0:
            print("✅ pip show 输出:")
            for line in result.stdout.split('\n'):
                if line.strip():
                    print(f"   {line}")
        else:
            print(f"❌ pip show 失败")
    except Exception as e:
        print(f"❌ 检查失败: {e}")
    print()
    
    # 3. 使用 pip list 检查
    print("[3/4] 使用 pip list 检查...")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "list", "--format=freeze"],
            capture_output=True, text=True, timeout=10
        )
        
        if result.returncode == 0:
            for line in result.stdout.split('\n'):
                if 'edge-tts' in line.lower():
                    print(f"✅ pip list: {line}")
        else:
            print(f"❌ pip list 失败")
    except Exception as e:
        print(f"❌ 检查失败: {e}")
    print()
    
    # 4. 检查所有 Python 进程中的 edge_tts 模块
    print("[4/4] 检查当前进程中的 edge_tts 模块...")
    try:
        import sys
        edge_modules = [key for key in sys.modules.keys() if 'edge' in key.lower()]
        if edge_modules:
            print(f"✅ 已加载的 edge 相关模块:")
            for mod in edge_modules:
                print(f"   - {mod}")
        else:
            print(f"⚠️ 没有已加载的 edge 相关模块")
    except Exception as e:
        print(f"❌ 检查失败: {e}")
    print()
    
    print("=" * 80)
    print("验证完成")
    print("=" * 80)
    
    return True


if __name__ == "__main__":
    print()
    verify_installation()
    print()
