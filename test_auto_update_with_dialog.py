#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试带进度条的自动更新功能
模拟真实场景：Edge TTS 失效 -> 自动修复 -> 提示重启
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_with_dialog():
    """测试带进度条的更新"""
    print("=" * 60)
    print("测试 Edge TTS 自动更新（带进度条）")
    print("=" * 60)
    print()
    
    print("[步骤 1] 检查当前 Edge TTS 版本...")
    try:
        import edge_tts
        current_version = edge_tts.__version__
        print(f"  当前版本: {current_version}")
    except Exception as e:
        print(f"  无法获取版本: {e}")
    
    print()
    print("[步骤 2] 启动自动更新对话框...")
    print("  （将显示图形界面，请等待...）")
    print()
    
    try:
        from videotrans.util.update_progress_dialog import show_update_progress_dialog
        
        success, message = show_update_progress_dialog()
        
        print()
        print("=" * 60)
        if success:
            print(f"✅ 更新成功: {message}")
            print()
            print("⚠️  重要提示：")
            print("   请重新启动程序以应用更新！")
        else:
            print(f"❌ 更新失败: {message}")
            print()
            print("💡 建议：")
            print("   1. 手动运行：一键更新EdgeTTS到最新版本.bat")
            print("   2. 或切换到其他TTS服务")
        print("=" * 60)
        
        return success
    
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_without_dialog():
    """测试命令行模式更新"""
    print("=" * 60)
    print("测试 Edge TTS 自动更新（命令行模式）")
    print("=" * 60)
    print()
    
    try:
        from videotrans.util.auto_dependency_updater import auto_fix_dependencies
        
        print("[步骤 1] 开始自动修复...")
        success, message = auto_fix_dependencies()
        
        print()
        print("=" * 60)
        if success:
            print(f"✅ 修复成功: {message}")
            print()
            print("⚠️  重要提示：")
            print("   请重新启动程序以应用更新！")
        else:
            print(f"❌ 修复失败: {message}")
        print("=" * 60)
        
        return success
    
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("\n")
    print("🧪 Edge TTS 自动更新测试")
    print("\n")
    
    # 询问测试模式
    print("请选择测试模式：")
    print("  1. 图形界面模式（推荐）")
    print("  2. 命令行模式")
    print()
    
    choice = input("请输入选择 (1/2): ").strip()
    print()
    
    if choice == "1":
        success = test_with_dialog()
    elif choice == "2":
        success = test_without_dialog()
    else:
        print("❌ 无效选择")
        return 1
    
    print()
    if success:
        print("🎉 测试完成！更新成功")
        print()
        print("📝 下一步：")
        print("   1. 关闭当前程序")
        print("   2. 重新启动程序")
        print("   3. 验证 Edge TTS 是否正常工作")
        return 0
    else:
        print("❌ 测试失败")
        return 1


if __name__ == "__main__":
    exit_code = main()
    print()
    input("按任意键退出...")
    sys.exit(exit_code)
