#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接测试 install_package 方法
"""

import sys

# 模拟打包环境
sys.frozen = True

print("=" * 70)
print("直接测试 install_package 方法")
print("=" * 70)
print()

# 导入
from videotrans.util.auto_dependency_updater import smart_updater

print(f"smart_updater 类型: {type(smart_updater)}")
print(f"smart_updater 类: {smart_updater.__class__.__name__}")
print(f"smart_updater 模块: {smart_updater.__class__.__module__}")
print()

# 卸载
print("[1] 卸载 edge-tts...")
import subprocess
result = subprocess.run(
    ["python", "-m", "pip", "uninstall", "edge-tts", "-y"],
    capture_output=True, text=True
)
print(f"  返回码: {result.returncode}")
print()

# 测试 install_package
print("[2] 测试 install_package...")
print()

success, message = smart_updater.install_package("edge-tts", "7.2.7")

print()
print(f"结果: {success}")
print(f"消息: {message}")
print()

# 验证
print("[3] 验证安装...")
result = subprocess.run(
    ["python", "-m", "pip", "show", "edge-tts"],
    capture_output=True, text=True
)
if result.returncode == 0:
    print("✅ 验证成功")
    for line in result.stdout.split('\n')[:5]:
        print(f"  {line}")
else:
    print("❌ 验证失败")
    print(f"  {result.stderr}")

print()
print("=" * 70)
