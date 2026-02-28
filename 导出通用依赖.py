#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导出通用依赖列表
移除平台特定的版本标识，生成可在任何环境安装的依赖列表
"""

import subprocess
import sys
import re
from pathlib import Path

def export_universal_dependencies():
    """导出通用依赖列表"""
    print("🔍 正在导出通用依赖列表...")
    
    try:
        # 使用 pip freeze 获取所有已安装的包及其版本
        result = subprocess.run(
            [sys.executable, "-m", "pip", "freeze"],
            capture_output=True,
            text=True,
            check=True
        )
        
        dependencies = result.stdout.strip().split('\n')
        
        # 过滤掉不需要的包
        exclude_packages = [
            'pip',
            'setuptools',
            'wheel',
            'pyinstaller',
            'altgraph',  # PyInstaller 依赖
        ]
        
        universal_deps = []
        
        for dep in dependencies:
            if not dep or dep.startswith('#'):
                continue
            
            # 跳过排除的包
            package_name = dep.split('==')[0].split('[')[0].lower()
            if any(package_name.startswith(pkg.lower()) for pkg in exclude_packages):
                continue
            
            # 移除平台特定的版本标识
            # 例如: torch==2.1.0+cu121 -> torch==2.1.0
            # 例如: numpy==1.26.4+mkl -> numpy==1.26.4
            dep_clean = re.sub(r'\+[a-zA-Z0-9]+', '', dep)
            
            universal_deps.append(dep_clean)
        
        print(f"✅ 找到 {len(universal_deps)} 个依赖包")
        
        # 保存到 requirements.txt（通用版本）
        requirements_file = Path("requirements.txt")
        with open(requirements_file, 'w', encoding='utf-8') as f:
            f.write("# VideoTrans 通用依赖列表\n")
            f.write("# 此文件可在任何 Python 环境中安装\n")
            f.write("# 生成时间: " + subprocess.run(
                ["python", "-c", "import datetime; print(datetime.datetime.now())"],
                capture_output=True,
                text=True
            ).stdout.strip() + "\n\n")
            
            for dep in universal_deps:
                f.write(dep + '\n')
        
        print(f"✅ 通用依赖列表已保存到: {requirements_file}")
        
        # 显示关键依赖的版本
        print("\n📋 关键依赖版本:")
        key_packages = [
            'PySide6',
            'edge-tts',
            'torch',
            'torchaudio',
            'torchvision',
            'numpy',
            'opencv-python',
            'pydub',
            'aiohttp',
            'websockets',
            'certifi',
            'requests'
        ]
        
        for pkg in key_packages:
            for dep in universal_deps:
                if dep.lower().startswith(pkg.lower()):
                    print(f"   • {dep}")
                    break
        
        return requirements_file
        
    except subprocess.CalledProcessError as e:
        print(f"❌ 导出依赖失败: {e}")
        return None
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        return None

def main():
    """主函数"""
    print("=" * 60)
    print("   VideoTrans 通用依赖导出工具")
    print("=" * 60)
    print()
    
    # 导出依赖
    requirements_file = export_universal_dependencies()
    
    if requirements_file:
        print()
        print("=" * 60)
        print("   导出完成！")
        print("=" * 60)
        print()
        print("📋 生成的文件:")
        print("   • requirements.txt - 通用依赖列表")
        print()
        print("📦 部署到用户端:")
        print("   1. 将 requirements.txt 复制到用户端")
        print("   2. 将 修复pip并安装依赖.py 复制到用户端")
        print("   3. 将 一键安装所有依赖-修复版.bat 复制到用户端")
        print("   4. 用户双击运行 '一键安装所有依赖-修复版.bat'")
        print()
        print("✅ 通用依赖列表可在任何 Python 环境中安装！")
        print("✅ 自动移除了平台特定的版本标识（如 +cu121）！")
        print()
        
        # 显示注意事项
        print("⚠️ 注意事项:")
        print("   • PyTorch 将安装默认版本（可能是 CPU 版本）")
        print("   • 如需 GPU 加速，用户需要手动安装 CUDA 版本:")
        print("     pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
        print()
    else:
        print()
        print("❌ 导出失败，请检查错误信息")
        print()

if __name__ == "__main__":
    main()
