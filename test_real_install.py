#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试真实的安装流程
"""

import sys

print("=" * 60)
print("测试真实的安装流程")
print("=" * 60)
print()

# 1. 导入 sp.py（设置拦截器）
print("[1/3] 导入 sp.py...")
import sp
print("✅ sp.py 已导入")
print()

# 2. 测试自动更新器
print("[2/3] 测试自动更新器...")
from videotrans.util.auto_dependency_updater import smart_updater

print("   获取当前版本...")
current_version = smart_updater.get_current_version("edge-tts")
print(f"   当前版本: {current_version}")
print()

# 3. 测试安装（不实际安装，只测试逻辑）
print("[3/3] 测试安装逻辑...")
import subprocess

print(f"   subprocess._original_run 存在: {hasattr(subprocess, '_original_run')}")

if hasattr(subprocess, '_original_run'):
    print("   ✅ 可以绕过拦截器")
    
    # 测试一个简单的命令
    result = subprocess._original_run(
        [sys.executable, "-m", "pip", "--version"],
        capture_output=True, text=True
    )
    print(f"   测试命令结果: {result.stdout[:50]}")
else:
    print("   ❌ 无法绕过拦截器")

print()
print("=" * 60)
print("测试完成")
print("=" * 60)
print()

# 现在测试真实的安装
print("是否要测试真实的安装？(y/n): ", end='')
choice = input().strip().lower()

if choice == 'y':
    print()
    print("开始真实安装测试...")
    print("安装 edge-tts==7.2.7...")
    
    success, message = smart_updater.install_package("edge-tts", "7.2.7")
    
    print()
    if success:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")
else:
    print("跳过真实安装测试")

print()
input("按任意键退出...")
