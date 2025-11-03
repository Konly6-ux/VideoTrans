#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试Qt启动是否正常，验证"invalid metadata"警告是否被抑制
"""

import subprocess
import sys

print("=" * 60)
print("测试 Qt 启动和警告抑制")
print("=" * 60)

# 运行 sp.py 并捕获输出
result = subprocess.run(
    [sys.executable, 'sp.py'],
    capture_output=True,
    text=True,
    timeout=15,
    encoding='utf-8',
    errors='ignore'
)

# 检查是否有 "invalid metadata" 警告
stderr_output = result.stderr
stdout_output = result.stdout

print("\n[检查1] 检测 'invalid metadata' 警告...")
if 'invalid metadata' in stderr_output.lower() or 'invalid metadata' in stdout_output.lower():
    print("❌ 失败: 仍然存在 'invalid metadata' 警告")
    print("\n相关输出:")
    for line in (stderr_output + stdout_output).split('\n'):
        if 'invalid' in line.lower():
            print(f"  {line}")
else:
    print("✅ 成功: 没有 'invalid metadata' 警告")

print("\n[检查2] 检测 Qt 平台插件加载...")
if 'Could not load the Qt platform plugin' in stderr_output or 'Could not load the Qt platform plugin' in stdout_output:
    print("❌ 失败: Qt 平台插件加载失败")
    print("\n错误输出:")
    print(stderr_output[:500])
else:
    print("✅ 成功: Qt 平台插件加载正常")

print("\n[检查3] 检测 Qt 路径配置...")
if 'QT_QPA_PLATFORM_PLUGIN_PATH' in stdout_output:
    print("✅ 成功: Qt 路径已配置")
    for line in stdout_output.split('\n'):
        if 'QT_QPA' in line or 'Qt运行时' in line:
            print(f"  {line}")
else:
    print("❌ 失败: 未找到 Qt 路径配置信息")

print("\n[检查4] 检测程序是否正常启动...")
if '授权验证' in stdout_output or '创建Qt应用' in stdout_output:
    print("✅ 成功: 程序正常启动")
else:
    print("⚠️  警告: 无法确认程序是否完全启动（可能需要更长时间）")

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
