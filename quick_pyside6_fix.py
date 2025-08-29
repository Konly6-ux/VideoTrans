#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PySide6 DLL问题快速修复脚本
专门解决"找不到指定的模块"错误
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path

def run_command(cmd, description=""):
    """运行命令"""
    print(f"\n🔧 {description}")
    print(f"执行: {cmd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
        if result.stdout:
            print("输出:", result.stdout.strip())
        if result.stderr:
            print("错误:", result.stderr.strip())
        return result.returncode == 0
    except Exception as e:
        print(f"❌ 执行失败: {e}")
        return False

def quick_fix_pyside6():
    """快速修复PySide6问题"""
    print("🚀 PySide6 DLL问题快速修复")
    print("=" * 40)
    
    # 1. 强制卸载现有PySide6
    print("\n🧹 步骤1: 强制清理现有PySide6")
    cleanup_commands = [
        "pip uninstall PySide6 -y",
        "pip uninstall PySide6-Qt6 -y", 
        "pip uninstall PySide6-Addons -y",
        "pip cache purge"
    ]
    
    for cmd in cleanup_commands:
        run_command(cmd, f"清理: {cmd}")
    
    # 2. 安装特定版本的PySide6
    print("\n📦 步骤2: 安装稳定版PySide6")
    install_commands = [
        "pip install PySide6==6.5.3",
        "pip install PySide6-Qt6==6.5.3",
        "pip install PySide6-Addons==6.5.3"
    ]
    
    for cmd in install_commands:
        if not run_command(cmd, f"安装: {cmd}"):
            print(f"❌ {cmd} 安装失败")
            return False
    
    # 3. 验证安装
    print("\n🔍 步骤3: 验证PySide6安装")
    verify_script = """
try:
    import PySide6
    print("✅ PySide6版本:", PySide6.__version__)
    
    from PySide6.QtCore import QThread, Signal
    print("✅ QtCore导入成功")
    
    from PySide6.QtWidgets import QApplication
    print("✅ QtWidgets导入成功")
    
    print("🎉 PySide6修复成功！")
except ImportError as e:
    print("❌ 导入失败:", e)
    sys.exit(1)
"""
    
    verify_file = Path("verify_pyside6.py")
    with open(verify_file, 'w', encoding='utf-8') as f:
        f.write(verify_script)
    
    if run_command("python verify_pyside6.py", "验证PySide6"):
        print("✅ PySide6修复成功！")
        verify_file.unlink()  # 删除验证文件
        return True
    else:
        print("❌ PySide6修复失败")
        return False

def main():
    """主函数"""
    print("PySide6 DLL问题快速修复工具")
    print("此工具将解决'找不到指定的模块'错误")
    print()
    
    # 检查系统
    if platform.system() != "Windows":
        print("⚠️ 此工具专为Windows系统设计")
        return
    
    # 确认修复
    response = input("是否开始修复PySide6问题？(y/N): ").strip().lower()
    if response not in ['y', 'yes', '是']:
        print("修复已取消")
        return
    
    # 执行修复
    if quick_fix_pyside6():
        print("\n🎉 修复完成！")
        print("现在可以尝试运行: python sp.py")
    else:
        print("\n❌ 修复失败")
        print("请尝试运行完整安装脚本: python complete_dependency_installer.py")
    
    input("\n按回车键退出...")

if __name__ == "__main__":
    main()
