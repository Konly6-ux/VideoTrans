#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断 EXE 是否内嵌了 edge-tts
用于验证重新构建是否成功
"""

import sys
import os
import zipfile
from pathlib import Path

def diagnose_exe():
    """诊断 EXE 文件"""
    print("=" * 60)
    print("EXE edge-tts 内嵌诊断工具")
    print("=" * 60)
    print()
    
    exe_file = Path("dist/VideoTrans主程序.exe")
    
    if not exe_file.exists():
        print("❌ EXE 文件不存在: dist/VideoTrans主程序.exe")
        print("💡 请先运行构建脚本: python 完全自动构建脚本.py")
        return False
    
    print(f"📦 EXE 文件: {exe_file}")
    print(f"📏 文件大小: {exe_file.stat().st_size / (1024*1024):.2f} MB")
    print()
    
    # 检查 edge_tts_default 目录
    print("📋 检查 edge_tts_default 目录")
    print("-" * 60)
    
    default_dir = Path("dist/edge_tts_default")
    if default_dir.exists():
        print(f"✅ edge_tts_default 存在: {default_dir}")
        
        # 检查版本
        version_file = default_dir / '__version__.py'
        if version_file.exists():
            try:
                with open(version_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        if '__version__' in line:
                            version = line.split('=')[1].strip().strip('"\'')
                            print(f"📦 默认版本: {version}")
                            break
            except:
                pass
        
        # 列出文件
        files = list(default_dir.glob('*.py'))
        print(f"📄 包含 {len(files)} 个 Python 文件")
    else:
        print(f"❌ edge_tts_default 不存在")
        print("💡 构建脚本可能没有正确复制")
    
    print()
    
    # 尝试解析 EXE（PyInstaller 打包的 EXE 实际上是一个特殊的压缩包）
    print("📋 检查 EXE 内部是否包含 edge_tts")
    print("-" * 60)
    
    try:
        # PyInstaller 的 EXE 可以用 archive_viewer 查看
        # 这里我们尝试简单的字符串搜索
        
        print("🔍 搜索 EXE 中的 edge_tts 字符串...")
        
        with open(exe_file, 'rb') as f:
            content = f.read()
        
        # 搜索关键字符串
        search_strings = [
            b'edge_tts/__init__.py',
            b'edge_tts\\__init__.py',
            b'edge_tts.communicate',
            b'edge_tts.list_voices',
        ]
        
        found_count = 0
        for search_str in search_strings:
            if search_str in content:
                found_count += 1
                print(f"   ⚠️ 找到: {search_str.decode('utf-8', errors='ignore')}")
        
        print()
        
        if found_count > 0:
            print(f"❌ EXE 内部包含 edge_tts 相关内容（找到 {found_count} 个匹配）")
            print()
            print("🔧 问题诊断：")
            print("   1. spec 文件可能没有正确配置")
            print("   2. 或者使用了旧的 spec 文件构建")
            print()
            print("💡 解决方案：")
            print("   1. 运行: python test_solution3_complete.py")
            print("   2. 确认所有检查通过")
            print("   3. 删除 build 和 dist 目录")
            print("   4. 重新运行: python 完全自动构建脚本.py")
            print()
            return False
        else:
            print("✅ EXE 内部未找到 edge_tts 相关内容")
            print()
            print("🎉 恭喜！EXE 已正确配置为不内嵌 edge-tts")
            print()
            print("📝 预期行为：")
            print("   1. 首次运行使用 edge_tts_default（6.1.19）")
            print("   2. 自动更新后使用系统版本（7.2.7）")
            print("   3. 重启后持久使用系统版本")
            print()
            return True
    
    except Exception as e:
        print(f"⚠️ 无法完全分析 EXE: {e}")
        print()
        print("💡 建议：")
        print("   1. 运行 EXE 并查看启动日志")
        print("   2. 查找 [EDGE_TTS] 相关输出")
        print("   3. 如果显示 '使用系统版本' 或 '使用默认版本'，说明配置正确")
        print("   4. 如果没有这些输出，说明 edge-tts 被内嵌了")
        print()
        return None


if __name__ == "__main__":
    result = diagnose_exe()
    
    if result is True:
        print("=" * 60)
        print("✅ 诊断通过！可以进行自动更新测试")
        print("=" * 60)
        sys.exit(0)
    elif result is False:
        print("=" * 60)
        print("❌ 诊断失败！需要重新构建")
        print("=" * 60)
        sys.exit(1)
    else:
        print("=" * 60)
        print("⚠️ 无法确定，请手动测试")
        print("=" * 60)
        sys.exit(2)
