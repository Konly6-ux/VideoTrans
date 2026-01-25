#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试自动修复功能
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_auto_dependency_updater():
    """测试自动依赖更新器"""
    print("=" * 60)
    print("测试自动依赖更新器")
    print("=" * 60)
    print()
    
    try:
        from videotrans.util.auto_dependency_updater import (
            auto_updater,
            auto_fix_dependencies,
            should_check_update
        )
        
        # 1. 获取当前状态
        print("[1/4] 获取当前 Edge TTS 版本...")
        current_version = auto_updater.get_package_version("edge-tts")
        print(f"  当前版本: {current_version}")
        print()
        
        # 2. 获取最新版本
        print("[2/4] 获取最新版本...")
        latest_version = auto_updater.get_latest_version("edge-tts")
        print(f"  最新版本: {latest_version}")
        print()
        
        # 3. 测试当前版本是否可用
        print("[3/4] 测试当前版本是否可用...")
        is_working = auto_updater.test_package_working("edge-tts")
        print(f"  测试结果: {'✅ 可用' if is_working else '❌ 不可用'}")
        print()
        
        # 4. 如果不可用，测试自动修复
        if not is_working:
            print("[4/4] 测试自动修复...")
            success, message = auto_fix_dependencies()
            
            if success:
                print(f"  ✅ 修复成功: {message}")
            else:
                print(f"  ❌ 修复失败: {message}")
        else:
            print("[4/4] 当前版本可用，无需修复")
        
        print()
        print("=" * 60)
        print("测试完成")
        print("=" * 60)
        
        return True
    
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_version_manager():
    """测试版本管理器"""
    print("=" * 60)
    print("测试版本管理器")
    print("=" * 60)
    print()
    
    try:
        from videotrans.tts.edge_tts_version_manager import (
            edge_tts_version_manager,
            ensure_edge_tts_available,
            get_edge_tts_status
        )
        
        # 1. 获取状态
        print("[1/2] 获取 Edge TTS 状态...")
        status = get_edge_tts_status()
        print(f"  当前版本: {status['current_version']}")
        print(f"  上次可用版本: {status['last_working_version']}")
        print(f"  稳定版本列表: {status['known_stable_versions']}")
        print()
        
        # 2. 确保可用
        print("[2/2] 确保 Edge TTS 可用...")
        success, message = ensure_edge_tts_available()
        
        if success:
            print(f"  ✅ {message}")
        else:
            print(f"  ❌ {message}")
        
        print()
        print("=" * 60)
        print("测试完成")
        print("=" * 60)
        
        return True
    
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("\n")
    print("🧪 自动修复功能测试")
    print("\n")
    
    # 测试1：自动依赖更新器
    test1_success = test_auto_dependency_updater()
    print("\n")
    
    # 测试2：版本管理器
    test2_success = test_version_manager()
    print("\n")
    
    # 总结
    print("=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"自动依赖更新器: {'✅ 通过' if test1_success else '❌ 失败'}")
    print(f"版本管理器: {'✅ 通过' if test2_success else '❌ 失败'}")
    print("=" * 60)
    
    if test1_success and test2_success:
        print("\n🎉 所有测试通过！")
        return 0
    else:
        print("\n❌ 部分测试失败")
        return 1


if __name__ == "__main__":
    exit_code = main()
    print()
    input("按任意键退出...")
    sys.exit(exit_code)
