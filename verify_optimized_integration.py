#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证 _edgetts_optimized.py 的自动修复集成
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def main():
    """主函数"""
    print("=" * 60)
    print("验证 _edgetts_optimized.py 自动修复集成")
    print("=" * 60)
    print()
    
    # 检查文件是否存在
    print("[1/3] 检查文件...")
    optimized_file = Path("videotrans/tts/_edgetts_optimized.py")
    if not optimized_file.exists():
        print("❌ 文件不存在: videotrans/tts/_edgetts_optimized.py")
        return 1
    print("✅ 文件存在")
    print()
    
    # 检查是否包含自动修复代码
    print("[2/3] 检查自动修复集成...")
    with open(optimized_file, "r", encoding="utf-8") as f:
        content = f.read()
    
    checks = {
        "导入 show_update_progress_dialog": "from videotrans.util.update_progress_dialog import show_update_progress_dialog" in content,
        "导入 auto_fix_dependencies": "from videotrans.util.auto_dependency_updater import auto_fix_dependencies" in content,
        "调用 show_update_progress_dialog": "show_update_progress_dialog()" in content,
        "检测 403 错误": '"403" in error_msg_lower' in content or "'403' in error_msg_lower" in content,
        "启动自动修复程序": "启动自动修复程序" in content,
    }
    
    all_passed = True
    for check_name, check_result in checks.items():
        print(f"  {'✅' if check_result else '❌'} {check_name}")
        if not check_result:
            all_passed = False
    print()
    
    # 检查是否移除了旧的错误处理
    print("[3/3] 检查旧代码是否已移除...")
    old_error_msg = "Edge TTS服务暂时不可用，建议："
    if old_error_msg in content:
        print(f"❌ 仍包含旧的错误信息: {old_error_msg}")
        all_passed = False
    else:
        print("✅ 旧的错误处理已移除")
    print()
    
    # 总结
    print("=" * 60)
    print("验证总结")
    print("=" * 60)
    if all_passed:
        print("🎉 所有检查通过！")
        print()
        print("📝 _edgetts_optimized.py 已成功集成自动修复功能")
        print()
        print("下一步：")
        print("   1. 运行完整测试: python test_complete_auto_update_flow.py")
        print("   2. 重新构建程序: python 完全自动构建脚本.py")
        print("   3. 测试打包后的 exe 文件")
        return 0
    else:
        print("❌ 部分检查失败")
        print()
        print("💡 建议：")
        print("   1. 检查失败的项目")
        print("   2. 确保所有修改都已正确应用")
        print("   3. 重新运行验证")
        return 1


if __name__ == "__main__":
    exit_code = main()
    print()
    input("按任意键退出...")
    sys.exit(exit_code)
