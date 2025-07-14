#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环境检查和自动配置脚本
"""

import sys
import subprocess
import platform
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print(f"❌ Python版本过低: {version.major}.{version.minor}")
        print("   请安装Python 3.9或更高版本")
        return False
    
    print(f"✅ Python版本检查通过: {version.major}.{version.minor}.{version.micro}")
    return True

def check_pip():
    """检查pip是否可用"""
    try:
        import pip
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ pip可用: {result.stdout.strip()}")
            return True
    except:
        pass
    
    print("❌ pip不可用")
    return False

def setup_virtual_environment():
    """设置虚拟环境（可选）"""
    venv_path = Path("venv")
    if not venv_path.exists():
        print("🔧 创建虚拟环境...")
        result = subprocess.run([sys.executable, "-m", "venv", "venv"])
        if result.returncode == 0:
            print("✅ 虚拟环境创建成功")
            return True
        else:
            print("⚠️ 虚拟环境创建失败，将使用全局环境")
    else:
        print("✅ 虚拟环境已存在")
    
    return True

def main():
    print("🔍 Mimi定制版1.0 - 环境检查")
    print("="*40)
    
    if not check_python_version():
        return False
    
    if not check_pip():
        return False
    
    setup_virtual_environment()
    
    print("✅ 环境检查完成")
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        input("按回车键退出...")
        sys.exit(1)
