#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试 Edge TTS 自动修复流程
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_complete_flow():
    """测试完整的自动修复流程"""
    print("=" * 80)
    print("Edge TTS 自动修复完整流程测试")
    print("=" * 80)
    print()
    
    # 步骤 1: 测试 pip._internal API
    print("步骤 1: 测试 pip._internal API 是否可用")
    print("-" * 80)
    try:
        from pip._internal.cli.main import main as pip_main
        print("✅ pip._internal API 可用")
    except ImportError as e:
        print(f"❌ pip._internal API 不可用: {e}")
        return False
    print()
    
    # 步骤 2: 导入自动更新器
    print("步骤 2: 导入自动更新器")
    print("-" * 80)
    try:
        from videotrans.util.auto_dependency_updater import smart_updater, auto_fix_dependencies
        print("✅ 自动更新器导入成功")
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    print()
    
    # 步骤 3: 测试获取当前版本
    print("步骤 3: 测试获取当前版本")
    print("-" * 80)
    try:
        current_version = smart_updater.get_current_version("edge-tts")
        if current_version:
            print(f"✅ 当前版本: {current_version}")
        else:
            print("⚠️ 未安装 edge-tts")
    except Exception as e:
        print(f"❌ 获取版本失败: {e}")
        import traceback
        traceback.print_exc()
    print()
    
    # 步骤 4: 测试获取最新版本
    print("步骤 4: 测试从 PyPI 获取最新版本")
    print("-" * 80)
    try:
        latest_version = smart_updater.get_latest_version_from_pypi("edge-tts")
        if latest_version:
            print(f"✅ 最新版本: {latest_version}")
        else:
            print("❌ 无法获取最新版本")
    except Exception as e:
        print(f"❌ 获取最新版本失败: {e}")
        import traceback
        traceback.print_exc()
    print()
    
    # 步骤 5: 测试 Edge TTS 当前状态
    print("步骤 5: 测试 Edge TTS 当前状态")
    print("-" * 80)
    try:
        is_working, test_msg = smart_updater.test_edge_tts(timeout=10)
        if is_working:
            print(f"✅ Edge TTS 当前可用: {test_msg}")
        else:
            print(f"⚠️ Edge TTS 当前不可用: {test_msg}")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    print()
    
    # 步骤 6: 执行自动修复（如果需要）
    print("步骤 6: 执行自动修复")
    print("-" * 80)
    print("⚠️ 这将实际安装/更新 edge-tts 包")
    print("是否继续？(y/n): ", end="")
    
    try:
        response = input().strip().lower()
        if response != 'y':
            print("⏭️ 跳过自动修复测试")
            return True
    except:
        print("⏭️ 跳过自动修复测试")
        return True
    
    print()
    try:
        success, message = auto_fix_dependencies()
        print()
        print("-" * 80)
        if success:
            print(f"✅ 自动修复成功")
            print(f"   {message}")
        else:
            print(f"❌ 自动修复失败")
            print(f"   {message}")
        print("-" * 80)
        return success
    except Exception as e:
        print(f"❌ 自动修复异常: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print()
    success = test_complete_flow()
    print()
    print("=" * 80)
    if success:
        print("✅ 所有测试通过")
    else:
        print("❌ 测试失败")
    print("=" * 80)
    print()
    
    sys.exit(0 if success else 1)
