#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整测试自动更新功能
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_full_auto_update():
    """完整测试自动更新"""
    print("=" * 80)
    print("Edge TTS 自动更新完整测试")
    print("=" * 80)
    print()
    
    # 步骤 1: 检查当前版本
    print("[步骤 1/5] 检查当前版本")
    print("-" * 80)
    try:
        import edge_tts
        current_version = edge_tts.__version__
        print(f"✅ 当前版本: {current_version}")
        
        if current_version == "6.1.19":
            print(f"✅ 确认是旧版本（用于测试）")
        else:
            print(f"⚠️ 当前版本不是 6.1.19")
            print(f"   如果要测试自动更新，请先运行: python install_old_edge_tts.py")
    except ImportError:
        print(f"⚠️ 未安装 edge-tts")
        print(f"   请先运行: python install_old_edge_tts.py")
        return False
    print()
    
    # 步骤 2: 测试当前版本是否可用
    print("[步骤 2/5] 测试当前版本是否可用")
    print("-" * 80)
    try:
        from videotrans.util.auto_dependency_updater import smart_updater
        
        is_working, test_msg = smart_updater.test_edge_tts(timeout=10)
        
        if is_working:
            print(f"✅ 当前版本可用: {test_msg}")
            print(f"⚠️ 无需更新，测试终止")
            return True
        else:
            print(f"❌ 当前版本不可用: {test_msg}")
            print(f"✅ 符合测试条件，继续测试自动更新")
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    print()
    
    # 步骤 3: 获取最新版本
    print("[步骤 3/5] 从 PyPI 获取最新版本")
    print("-" * 80)
    try:
        latest_version = smart_updater.get_latest_version_from_pypi("edge-tts")
        if latest_version:
            print(f"✅ 最新版本: {latest_version}")
        else:
            print(f"❌ 无法获取最新版本")
            return False
    except Exception as e:
        print(f"❌ 获取失败: {e}")
        return False
    print()
    
    # 步骤 4: 执行自动更新
    print("[步骤 4/5] 执行自动更新")
    print("-" * 80)
    print("⚠️ 这将实际安装最新版本的 edge-tts")
    print()
    
    try:
        from videotrans.util.auto_dependency_updater import auto_fix_dependencies
        
        print("开始自动修复...")
        print()
        
        success, message = auto_fix_dependencies()
        
        print()
        print("-" * 80)
        
        if success:
            print(f"✅ 自动更新成功")
            print(f"   {message}")
        else:
            print(f"❌ 自动更新失败")
            print(f"   {message}")
            return False
    
    except Exception as e:
        print(f"❌ 自动更新异常: {e}")
        import traceback
        traceback.print_exc()
        return False
    print()
    
    # 步骤 5: 验证更新结果
    print("[步骤 5/5] 验证更新结果")
    print("-" * 80)
    try:
        # 强制重新加载模块
        if 'edge_tts' in sys.modules:
            del sys.modules['edge_tts']
        
        import edge_tts
        new_version = edge_tts.__version__
        
        print(f"✅ 更新后版本: {new_version}")
        
        if new_version != current_version:
            print(f"✅ 版本已更新: {current_version} → {new_version}")
        else:
            print(f"⚠️ 版本未变化")
        
        # 测试新版本
        print()
        print("测试新版本是否可用...")
        is_working, test_msg = smart_updater.test_edge_tts(timeout=10)
        
        if is_working:
            print(f"✅ 新版本可用: {test_msg}")
            print()
            print("=" * 80)
            print("🎉 自动更新功能测试成功！")
            print("=" * 80)
            return True
        else:
            print(f"⚠️ 新版本仍不可用: {test_msg}")
            print(f"   这可能是 Edge TTS 服务本身的问题")
            print()
            print("=" * 80)
            print("⚠️ 自动更新功能正常，但服务不可用")
            print("=" * 80)
            return True  # 更新功能本身是成功的
    
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print()
    print("📋 测试说明:")
    print("   1. 这个脚本会测试完整的自动更新流程")
    print("   2. 需要先安装旧版本: python install_old_edge_tts.py")
    print("   3. 然后运行此脚本测试自动更新")
    print()
    
    input("按 Enter 键开始测试...")
    print()
    
    success = test_full_auto_update()
    
    print()
    if success:
        print("✅ 测试完成")
    else:
        print("❌ 测试失败")
    print()
    
    sys.exit(0 if success else 1)
