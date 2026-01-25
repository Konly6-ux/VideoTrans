#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断自动更新集成状态
检查所有文件是否正确配置
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def check_file_exists(file_path: str) -> bool:
    """检查文件是否存在"""
    path = Path(file_path)
    exists = path.exists()
    print(f"  {'✅' if exists else '❌'} {file_path}")
    return exists

def check_import(module_path: str) -> bool:
    """检查模块是否可导入"""
    try:
        __import__(module_path)
        print(f"  ✅ {module_path}")
        return True
    except ImportError as e:
        print(f"  ❌ {module_path} - {e}")
        return False
    except Exception as e:
        print(f"  ⚠️ {module_path} - {e}")
        return False

def check_function_exists(module_path: str, function_name: str) -> bool:
    """检查函数是否存在"""
    try:
        module = __import__(module_path, fromlist=[function_name])
        func = getattr(module, function_name, None)
        if func:
            print(f"  ✅ {module_path}.{function_name}")
            return True
        else:
            print(f"  ❌ {module_path}.{function_name} - 函数不存在")
            return False
    except Exception as e:
        print(f"  ❌ {module_path}.{function_name} - {e}")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("自动更新集成诊断")
    print("=" * 60)
    print()
    
    results = {}
    
    # 1. 检查核心文件是否存在
    print("[1/5] 检查核心文件...")
    files_to_check = [
        "videotrans/util/auto_dependency_updater.py",
        "videotrans/util/update_progress_dialog.py",
        "videotrans/tts/_edgetts.py",
        "videotrans/tts/edge_tts_version_manager.py",
    ]
    
    results['files'] = all(check_file_exists(f) for f in files_to_check)
    print()
    
    # 2. 检查模块是否可导入
    print("[2/5] 检查模块导入...")
    modules_to_check = [
        "videotrans.util.auto_dependency_updater",
        "videotrans.util.update_progress_dialog",
        "videotrans.tts.edge_tts_version_manager",
    ]
    
    results['imports'] = all(check_import(m) for m in modules_to_check)
    print()
    
    # 3. 检查关键函数是否存在
    print("[3/5] 检查关键函数...")
    functions_to_check = [
        ("videotrans.util.auto_dependency_updater", "auto_fix_dependencies"),
        ("videotrans.util.update_progress_dialog", "show_update_progress_dialog"),
        ("videotrans.tts.edge_tts_version_manager", "ensure_edge_tts_available"),
    ]
    
    results['functions'] = all(check_function_exists(m, f) for m, f in functions_to_check)
    print()
    
    # 4. 检查 _edgetts.py 中的集成
    print("[4/5] 检查 _edgetts.py 集成...")
    try:
        with open("videotrans/tts/_edgetts.py", "r", encoding="utf-8") as f:
            content = f.read()
        
        checks = {
            "导入 show_update_progress_dialog": "from videotrans.util.update_progress_dialog import show_update_progress_dialog" in content,
            "导入 auto_fix_dependencies": "from videotrans.util.auto_dependency_updater import auto_fix_dependencies" in content,
            "调用 show_update_progress_dialog": "show_update_progress_dialog()" in content,
            "检测 403 错误": '"403" in error_msg_lower' in content or "'403' in error_msg_lower" in content,
        }
        
        for check_name, check_result in checks.items():
            print(f"  {'✅' if check_result else '❌'} {check_name}")
        
        results['edgetts_integration'] = all(checks.values())
    except Exception as e:
        print(f"  ❌ 检查失败: {e}")
        results['edgetts_integration'] = False
    print()
    
    # 5. 检查构建脚本配置
    print("[5/5] 检查构建脚本...")
    try:
        with open("完全自动构建脚本.py", "r", encoding="utf-8") as f:
            content = f.read()
        
        checks = {
            "添加 util 目录": "videotrans/util" in content and "--add-data" in content,
            "隐藏导入 auto_dependency_updater": "--hidden-import=videotrans.util.auto_dependency_updater" in content,
            "隐藏导入 update_progress_dialog": "--hidden-import=videotrans.util.update_progress_dialog" in content,
        }
        
        for check_name, check_result in checks.items():
            print(f"  {'✅' if check_result else '❌'} {check_name}")
        
        results['build_script'] = all(checks.values())
    except Exception as e:
        print(f"  ❌ 检查失败: {e}")
        results['build_script'] = False
    print()
    
    # 总结
    print("=" * 60)
    print("诊断总结")
    print("=" * 60)
    print(f"1. 核心文件存在: {'✅ 通过' if results['files'] else '❌ 失败'}")
    print(f"2. 模块可导入: {'✅ 通过' if results['imports'] else '❌ 失败'}")
    print(f"3. 关键函数存在: {'✅ 通过' if results['functions'] else '❌ 失败'}")
    print(f"4. _edgetts.py 集成: {'✅ 通过' if results['edgetts_integration'] else '❌ 失败'}")
    print(f"5. 构建脚本配置: {'✅ 通过' if results['build_script'] else '❌ 失败'}")
    print("=" * 60)
    
    if all(results.values()):
        print("\n🎉 所有检查通过！自动更新功能已正确集成")
        print()
        print("📝 下一步：")
        print("   1. 运行测试: python test_complete_auto_update_flow.py")
        print("   2. 或直接使用主程序测试")
        return 0
    else:
        print("\n❌ 部分检查失败")
        print()
        print("💡 建议：")
        print("   1. 检查失败的项目")
        print("   2. 确保所有文件都已正确创建")
        print("   3. 重新运行诊断")
        return 1


if __name__ == "__main__":
    exit_code = main()
    print()
    input("按任意键退出...")
    sys.exit(exit_code)
