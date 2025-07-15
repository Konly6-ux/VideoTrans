#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
自动依赖处理器 - 运行时检查和安装缺失的依赖项
"""

import subprocess
import sys
import importlib
import os
from pathlib import Path

class AutoDependencyHandler:
    """自动依赖处理器"""
    
    def __init__(self):
        self.required_packages = {
            'plyer': 'plyer',
            'faster_whisper': 'faster-whisper',
            'torch': 'torch',
            'PySide6': 'PySide6',
            'requests': 'requests',
            'zhconv': 'zhconv',
            'multiprocessing': None,  # 内置模块
            'threading': None,  # 内置模块
            'pathlib': None,  # 内置模块
            'time': None,  # 内置模块
            'os': None,  # 内置模块
            're': None,  # 内置模块
            'json': None,  # 内置模块
            'traceback': None,  # 内置模块
            'sys': None,  # 内置模块
            'shutil': None,  # 内置模块
        }
        
        self.missing_packages = []
        self.installed_packages = []
    
    def check_package(self, package_name):
        """检查单个包是否已安装"""
        try:
            importlib.import_module(package_name)
            return True
        except ImportError:
            return False
    
    def install_package(self, package_name):
        """安装单个包"""
        try:
            print(f"📦 正在安装 {package_name}...")
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', package_name, '--upgrade'
            ])
            print(f"✅ {package_name} 安装成功")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ 安装 {package_name} 失败: {e}")
            return False
    
    def check_all_dependencies(self):
        """检查所有依赖项"""
        print("🔍 检查依赖项...")
        
        for import_name, package_name in self.required_packages.items():
            if package_name is None:  # 内置模块
                continue
                
            if not self.check_package(import_name):
                self.missing_packages.append(package_name)
                print(f"⚠️  缺失: {package_name}")
            else:
                self.installed_packages.append(package_name)
                print(f"✅ 已安装: {package_name}")
        
        return len(self.missing_packages) == 0
    
    def install_missing_dependencies(self):
        """安装所有缺失的依赖项"""
        if not self.missing_packages:
            print("🎉 所有依赖项都已安装!")
            return True
        
        print(f"📦 需要安装 {len(self.missing_packages)} 个缺失的依赖项...")
        
        success_count = 0
        for package in self.missing_packages:
            if self.install_package(package):
                success_count += 1
        
        if success_count == len(self.missing_packages):
            print("🎉 所有缺失的依赖项都已成功安装!")
            return True
        else:
            print(f"⚠️  {success_count}/{len(self.missing_packages)} 个依赖项安装成功")
            return False
    
    def handle_dependencies(self):
        """处理所有依赖项 - 检查并安装缺失的"""
        print("🚀 自动依赖处理器启动...")
        
        # 检查依赖项
        if self.check_all_dependencies():
            print("✅ 所有依赖项检查通过")
            return True
        
        # 安装缺失的依赖项
        return self.install_missing_dependencies()

def main():
    """主函数"""
    handler = AutoDependencyHandler()
    success = handler.handle_dependencies()
    
    if success:
        print("✅ 依赖项处理完成，程序可以正常运行")
        return 0
    else:
        print("❌ 依赖项处理失败，程序可能无法正常运行")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 