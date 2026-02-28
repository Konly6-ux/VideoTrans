#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 依赖安装器（带 pip 修复）
自动修复 pip 问题并安装所有依赖
"""

import subprocess
import sys
import os
import urllib.request
from pathlib import Path

def fix_pip():
    """修复 pip 模块"""
    print("🔧 检测并修复 pip...")
    
    # 检查 pip 是否可用
    try:
        import pip
        print("✅ pip 模块可用")
        return True
    except ImportError:
        print("❌ pip 模块不可用，开始修复...")
    
    # 方法 1: 使用 ensurepip
    print("\n[方法 1] 尝试使用 ensurepip 修复...")
    try:
        subprocess.run([sys.executable, "-m", "ensurepip", "--default-pip"], check=True)
        print("✅ ensurepip 修复成功")
        return True
    except Exception as e:
        print(f"⚠️ ensurepip 修复失败: {e}")
    
    # 方法 2: 下载 get-pip.py
    print("\n[方法 2] 尝试下载 get-pip.py...")
    try:
        get_pip_url = "https://bootstrap.pypa.io/get-pip.py"
        get_pip_file = Path("get-pip.py")
        
        print(f"📥 正在下载: {get_pip_url}")
        urllib.request.urlretrieve(get_pip_url, get_pip_file)
        print("✅ 下载完成")
        
        print("🔧 正在安装 pip...")
        subprocess.run([sys.executable, str(get_pip_file)], check=True)
        print("✅ pip 安装成功")
        
        # 清理临时文件
        if get_pip_file.exists():
            get_pip_file.unlink()
        
        return True
    except Exception as e:
        print(f"⚠️ get-pip.py 修复失败: {e}")
    
    # 方法 3: 使用国内镜像下载 get-pip.py
    print("\n[方法 3] 尝试使用国内镜像下载 get-pip.py...")
    try:
        get_pip_url = "https://mirrors.aliyun.com/pypi/get-pip.py"
        get_pip_file = Path("get-pip.py")
        
        print(f"📥 正在下载: {get_pip_url}")
        urllib.request.urlretrieve(get_pip_url, get_pip_file)
        print("✅ 下载完成")
        
        print("🔧 正在安装 pip...")
        subprocess.run([sys.executable, str(get_pip_file)], check=True)
        print("✅ pip 安装成功")
        
        # 清理临时文件
        if get_pip_file.exists():
            get_pip_file.unlink()
        
        return True
    except Exception as e:
        print(f"⚠️ 国内镜像修复失败: {e}")
    
    print("\n❌ 所有 pip 修复方法都失败了")
    print("\n💡 手动修复方法:")
    print("   1. 重新安装 Python（勾选 'pip' 组件）")
    print("   2. 或访问: https://bootstrap.pypa.io/get-pip.py")
    print("   3. 下载后运行: python get-pip.py")
    return False

def install_dependencies():
    """安装依赖"""
    print("\n" + "=" * 60)
    print("   VideoTrans 依赖安装器")
    print("=" * 60)
    print()
    
    # 检查 requirements_exact.txt 是否存在
    requirements_file = Path("requirements_exact.txt")
    if not requirements_file.exists():
        print("❌ 未找到 requirements_exact.txt 文件")
        print("   请确保该文件与此脚本在同一目录")
        return False
    
    print(f"✅ 找到依赖文件: {requirements_file}")
    print()
    
    # 修复 pip
    if not fix_pip():
        return False
    
    print()
    
    # 升级 pip
    print("📦 升级 pip 到最新版本...")
    try:
        # 尝试使用 python -m pip
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "pip"],
            check=True,
            capture_output=True
        )
        print("✅ pip 升级完成")
    except Exception as e:
        print(f"⚠️ pip 升级失败: {e}")
        # 尝试直接使用 pip 命令
        try:
            subprocess.run(
                ["pip", "install", "--upgrade", "pip"],
                check=True,
                capture_output=True
            )
            print("✅ pip 升级完成（使用直接命令）")
        except Exception as e2:
            print(f"⚠️ pip 升级失败: {e2}")
            print("   继续安装依赖...")
    
    print()
    
    # 安装依赖
    print("📦 开始安装依赖...")
    print("⏳ 这可能需要 10-30 分钟，请耐心等待...")
    print()
    
    try:
        # 尝试使用 python -m pip
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)],
            check=True
        )
        print()
        print("✅ 所有依赖安装完成！")
        return True
        
    except subprocess.CalledProcessError:
        print()
        print("⚠️ 使用 python -m pip 安装失败，尝试直接使用 pip 命令...")
        
        # 尝试直接使用 pip 命令
        try:
            subprocess.run(
                ["pip", "install", "-r", str(requirements_file)],
                check=True
            )
            print()
            print("✅ 所有依赖安装完成！")
            return True
        except subprocess.CalledProcessError as e:
            print()
            print(f"❌ 依赖安装失败")
            print()
            print("💡 建议:")
            print("   1. 检查网络连接")
            print("   2. 尝试使用国内镜像源:")
            print("      pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple")
            print("   3. 手动安装:")
            print(f"      pip install -r {requirements_file}")
            return False
    except Exception as e:
        print()
        print(f"❌ 发生错误: {e}")
        return False

def verify_installation():
    """验证安装"""
    print()
    print("=" * 60)
    print("   验证依赖安装")
    print("=" * 60)
    print()
    
    # 关键依赖列表
    key_packages = {
        'PySide6': 'PySide6',
        'edge-tts': 'edge_tts',
        'PyTorch': 'torch',
        'NumPy': 'numpy',
        'OpenCV': 'cv2',
        'pydub': 'pydub',
        'aiohttp': 'aiohttp',
        'websockets': 'websockets',
        'certifi': 'certifi',
        'requests': 'requests',
        'faster-whisper': 'faster_whisper',
    }
    
    failed = []
    
    for name, module in key_packages.items():
        try:
            mod = __import__(module)
            version = getattr(mod, '__version__', '未知')
            print(f"✅ {name:20s} {version}")
        except ImportError:
            print(f"❌ {name:20s} 未安装")
            failed.append(name)
    
    print()
    
    # 检查 CUDA 可用性
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✅ CUDA 可用")
            print(f"   GPU 数量: {torch.cuda.device_count()}")
            print(f"   GPU 名称: {torch.cuda.get_device_name(0)}")
        else:
            print(f"⚠️ CUDA 不可用（将使用 CPU 模式）")
    except Exception as e:
        print(f"⚠️ 无法检测 CUDA: {e}")
    
    print()
    
    if failed:
        print(f"❌ {len(failed)} 个依赖未正确安装:")
        for pkg in failed:
            print(f"   • {pkg}")
        print()
        print("💡 请手动安装失败的包:")
        for pkg in failed:
            print(f"   pip install {pkg}")
        return False
    else:
        print("✅ 所有关键依赖已正确安装！")
        return True

def main():
    """主函数"""
    success = install_dependencies()
    
    if success:
        verify_installation()
    
    print()
    print("=" * 60)
    if success:
        print("   安装完成！")
        print()
        print("📋 下一步:")
        print("   1. 运行 '自动检测并更新EdgeTTS.bat' 确保 Edge TTS 可用")
        print("   2. 运行 '启动主程序-源码模式.bat' 启动程序")
    else:
        print("   安装未完全成功，请检查错误信息")
        print()
        print("💡 常见解决方案:")
        print("   1. 重新安装 Python（确保勾选 pip 组件）")
        print("   2. 使用国内镜像源:")
        print("      pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple")
        print("   3. 手动安装失败的包:")
        print("      pip install <package_name>")
    print("=" * 60)
    print()
    
    input("按回车键退出...")

if __name__ == "__main__":
    main()
