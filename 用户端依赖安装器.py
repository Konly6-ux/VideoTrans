#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 用户端依赖安装器
自动安装所有必需的依赖包（精确版本）
"""

import subprocess
import sys
from pathlib import Path

def install_dependencies():
    """安装依赖"""
    print("=" * 60)
    print("   VideoTrans 用户端依赖安装器")
    print("=" * 60)
    print()
    
    # 检查 requirements_exact.txt 是否存在
    requirements_file = Path("requirements_exact.txt")
    if not requirements_file.exists():
        print("❌ 未找到 requirements_exact.txt 文件")
        print("   请确保该文件与此脚本在同一目录")
        input("\n按回车键退出...")
        return False
    
    print(f"✅ 找到依赖文件: {requirements_file}")
    print()
    
    # 升级 pip
    print("📦 升级 pip 到最新版本...")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "pip"],
            check=True
        )
        print("✅ pip 升级完成")
    except Exception as e:
        print(f"⚠️ pip 升级失败: {e}")
        print("   继续安装依赖...")
    
    print()
    
    # 安装依赖
    print("📦 开始安装依赖...")
    print("⏳ 这可能需要 10-30 分钟，请耐心等待...")
    print()
    
    try:
        # 使用 pip install -r 安装所有依赖
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)],
            check=True
        )
        print()
        print("✅ 所有依赖安装完成！")
        return True
        
    except subprocess.CalledProcessError as e:
        print()
        print(f"❌ 依赖安装失败: {e}")
        print()
        print("💡 建议:")
        print("   1. 检查网络连接")
        print("   2. 尝试使用国内镜像源:")
        print("      pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple")
        print("   3. 手动安装失败的包:")
        print("      pip install <package_name>")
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
        'requests': 'requests'
    }
    
    failed = []
    
    for name, module in key_packages.items():
        try:
            __import__(module)
            print(f"✅ {name} 已安装")
        except ImportError:
            print(f"❌ {name} 未安装")
            failed.append(name)
    
    print()
    
    if failed:
        print(f"❌ {len(failed)} 个依赖未正确安装:")
        for pkg in failed:
            print(f"   • {pkg}")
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
        print("   安装失败，请检查错误信息")
    print("=" * 60)
    print()
    
    input("按回车键退出...")

if __name__ == "__main__":
    main()
