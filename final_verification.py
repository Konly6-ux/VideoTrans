#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终验证脚本 - 检查所有修复是否正确应用
"""

import sys
import os
import re
from pathlib import Path

def check_file_content(file_path, checks):
    """检查文件内容"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        results = []
        for check_name, pattern, should_exist in checks:
            found = bool(re.search(pattern, content, re.MULTILINE | re.DOTALL))
            passed = found == should_exist
            results.append((check_name, passed, found, should_exist))
        
        return results
    except Exception as e:
        print(f"  ❌ 读取文件失败: {e}")
        return []

def main():
    print("=" * 80)
    print("最终验证 - 检查所有修复")
    print("=" * 80)
    print()
    
    all_passed = True
    
    # 检查 sp.py
    print("[1/4] 检查 sp.py...")
    sp_checks = [
        ("使用 shutil.which", r"shutil\.which\(['\"]python['\"]\)", True),
        ("使用 sp\[1\]", r"sp\[1\] if len\(sp\) > 1 else sp\[0\]", True),
        ("edge_tts_default 添加到末尾", r"_edge_sys\.path\.append\(_parent_dir\)", True),
        ("不使用 sys.executable 执行 Python", r"\[sys\.executable,\s*['\"]?-c['\"]?,\s*['\"]import site", False),
    ]
    
    results = check_file_content("sp.py", sp_checks)
    for check_name, passed, found, should_exist in results:
        status = "✅" if passed else "❌"
        print(f"  {status} {check_name}: {'找到' if found else '未找到'} ({'应该' if should_exist else '不应该'})")
        if not passed:
            all_passed = False
    print()
    
    # 检查 auto_dependency_updater.py
    print("[2/4] 检查 videotrans/util/auto_dependency_updater.py...")
    updater_checks = [
        ("使用 shutil.which", r"shutil\.which\(['\"]python['\"]\)", True),
        ("使用 sp\[1\]", r"sp\[1\] if len\(sp\) > 1 else sp\[0\]", True),
        ("删除所有子模块", r"modules_to_remove = \[key for key in list\(sys\.modules\.keys\(\)\) if key\.startswith\(['\"]edge_tts['\"]\)\]", True),
        ("验证版本", r"actual_version = edge_tts\.__version__", True),
        ("不使用 sys.executable 执行 Python", r"\[sys\.executable,\s*['\"]?-c['\"]?,\s*['\"]import site", False),
    ]
    
    results = check_file_content("videotrans/util/auto_dependency_updater.py", updater_checks)
    for check_name, passed, found, should_exist in results:
        status = "✅" if passed else "❌"
        print(f"  {status} {check_name}: {'找到' if found else '未找到'} ({'应该' if should_exist else '不应该'})")
        if not passed:
            all_passed = False
    print()
    
    # 检查 update_progress_dialog.py
    print("[3/4] 检查 videotrans/util/update_progress_dialog.py...")
    dialog_checks = [
        ("使用 shutil.which", r"shutil\.which\(['\"]python['\"]\)", True),
        ("使用 sp\[1\]", r"sp\[1\] if len\(sp\) > 1 else sp\[0\]", True),
        ("删除所有子模块", r"modules_to_remove = \[key for key in sys\.modules\.keys\(\) if key\.startswith\(['\"]edge_tts['\"]\)\]", True),
        ("验证版本", r"actual_version = edge_tts\.__version__", True),
        ("不使用 sys.executable 执行 Python", r"\[sys\.executable,\s*['\"]?-c['\"]?,\s*['\"]import site", False),
    ]
    
    results = check_file_content("videotrans/util/update_progress_dialog.py", dialog_checks)
    for check_name, passed, found, should_exist in results:
        status = "✅" if passed else "❌"
        print(f"  {status} {check_name}: {'找到' if found else '未找到'} ({'应该' if should_exist else '不应该'})")
        if not passed:
            all_passed = False
    print()
    
    # 检查 videotrans/process/_overall.py
    print("[4/4] 检查 videotrans/process/_overall.py...")
    overall_checks = [
        ("不包含表情符号", r"[⚠️✅❌🔧💡🎯]", False),
    ]
    
    results = check_file_content("videotrans/process/_overall.py", overall_checks)
    for check_name, passed, found, should_exist in results:
        status = "✅" if passed else "❌"
        print(f"  {status} {check_name}: {'找到' if found else '未找到'} ({'应该' if should_exist else '不应该'})")
        if not passed:
            all_passed = False
    print()
    
    # 总结
    print("=" * 80)
    print("验证结果")
    print("=" * 80)
    print()
    
    if all_passed:
        print("✅ 所有检查通过！")
        print()
        print("💡 下一步：")
        print("   1. 运行: python verify_sys_executable_fix.py")
        print("   2. 运行: python test_complete_edge_tts_update_flow.py")
        print("   3. 构建: python 完全自动构建脚本.py")
        print("   4. 测试: dist\\VideoTrans主程序.exe")
        print()
        return 0
    else:
        print("❌ 部分检查失败！")
        print()
        print("请检查上述失败的项目并修复。")
        print()
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"\n❌ 验证异常: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
