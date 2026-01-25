#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 Python 导入优先级
"""

import sys
import os

print("=" * 80)
print("Python 导入优先级测试")
print("=" * 80)
print()

# 模拟打包环境
sys.frozen = True
sys._MEIPASS = os.path.join(os.path.dirname(__file__), 'fake_meipass')

# 创建测试目录结构
fake_meipass = sys._MEIPASS
site_packages = os.path.join(os.path.dirname(__file__), 'site-packages')

os.makedirs(fake_meipass, exist_ok=True)
os.makedirs(site_packages, exist_ok=True)

# 创建两个不同版本的测试模块
# 版本 1：在 _MEIPASS（模拟内嵌）
meipass_module = os.path.join(fake_meipass, 'test_module.py')
with open(meipass_module, 'w') as f:
    f.write('VERSION = "1.0.0 (MEIPASS)"\n')

# 版本 2：在 site-packages（模拟外部）
site_module = os.path.join(site_packages, 'test_module.py')
with open(site_module, 'w') as f:
    f.write('VERSION = "2.0.0 (SITE-PACKAGES)"\n')

print("[SETUP] 测试环境已创建")
print(f"  _MEIPASS: {fake_meipass}")
print(f"  site-packages: {site_packages}")
print()

# 测试 1：默认 sys.path
print("[TEST 1] 默认 sys.path（_MEIPASS 在前）")
print("-" * 80)
sys.path.insert(0, fake_meipass)
sys.path.insert(1, site_packages)

print(f"sys.path[:3] = {sys.path[:3]}")

if 'test_module' in sys.modules:
    del sys.modules['test_module']

import test_module
print(f"导入的版本: {test_module.VERSION}")
print(f"模块路径: {test_module.__file__}")
print()

# 测试 2：site-packages 在最前面
print("[TEST 2] site-packages 在 sys.path[0]")
print("-" * 80)
sys.path.remove(site_packages)
sys.path.remove(fake_meipass)
sys.path.insert(0, site_packages)
sys.path.insert(1, fake_meipass)

print(f"sys.path[:3] = {sys.path[:3]}")

if 'test_module' in sys.modules:
    del sys.modules['test_module']

import test_module
print(f"导入的版本: {test_module.VERSION}")
print(f"模块路径: {test_module.__file__}")
print()

# 测试 3：已导入后修改 sys.path
print("[TEST 3] 已导入后修改 sys.path（模拟运行时更新）")
print("-" * 80)

# 先导入 MEIPASS 版本
sys.path.remove(site_packages)
sys.path.remove(fake_meipass)
sys.path.insert(0, fake_meipass)
sys.path.insert(1, site_packages)

if 'test_module' in sys.modules:
    del sys.modules['test_module']

import test_module
print(f"初始导入: {test_module.VERSION}")

# 然后调整 sys.path
sys.path.remove(site_packages)
sys.path.remove(fake_meipass)
sys.path.insert(0, site_packages)
sys.path.insert(1, fake_meipass)

print(f"调整 sys.path 后...")
print(f"sys.path[:3] = {sys.path[:3]}")

# 不删除模块，直接重新导入
import test_module
print(f"重新导入（未删除）: {test_module.VERSION}")
print(f"模块路径: {test_module.__file__}")

# 删除模块后重新导入
del sys.modules['test_module']
import test_module
print(f"重新导入（已删除）: {test_module.VERSION}")
print(f"模块路径: {test_module.__file__}")
print()

# 清理
import shutil
shutil.rmtree(fake_meipass, ignore_errors=True)
shutil.rmtree(site_packages, ignore_errors=True)

print("=" * 80)
print("结论:")
print("  1. sys.path[0] 的模块优先级最高")
print("  2. 必须删除 sys.modules 中的旧模块")
print("  3. 删除后重新导入会使用 sys.path[0] 的版本")
print("=" * 80)
