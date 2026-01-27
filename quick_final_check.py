#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速最终检查 - 验证所有修复
"""

import sys
import os
from pathlib import Path

def main():
    print("=" * 80)
    print("快速最终检查")
    print("=" * 80)
    print()
    
    all_passed = True
    
    # 1. 检查关键文件是否存在
    print("[1/5] 检查关键文件...")
    required_files = [
        "sp.py",
        "videotrans/util/auto_dependency_updater.py",
        "videotrans/util/update_progress_dialog.py",
        "videotrans/util/safe_edge_tts_utils.py",
        "videotrans/process/_overall.py",
    ]
    
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} - 不存在！")
            all_passed = False
    print()
    
    # 2. 测试 safe_edge_tts_utils
    print("[2/5] 测试 safe_edge_tts_utils...")
    try:
        from videotrans.util.safe_edge_tts_utils import (
            get_edge_tts_version,
            check_edge_tts_available,
            find_python_executable,
            get_site_packages_path
        )
        print("  ✅ 导入成功")
        
        # 测试找到 python.exe
        python_exe = find_python_executable()
        if python_exe:
            print(f"  ✅ 找到 python.exe: {python_exe[:60]}...")
        else:
            print(f"  ❌ 未找到 python.exe")
            all_passed = False
        
        # 测试获取 site-packages
        site_packages = get_site_packages_path()
        if site_packages and 'site-packages' in site_packages:
            print(f"  ✅ 获取 site-packages: {site_packages[:60]}...")
        else:
            print(f"  ⚠️ site-packages 路径可能不正确: {site_packages}")
        
        # 测试检查 edge-tts
        available, message = check_edge_tts_available()
        print(f"  {'✅' if available else '⚠️'} edge-tts: {message}")
        
    except Exception as e:
        print(f"  ❌ 测试失败: {e}")
        all_passed = False
    print()
    
    # 3. 检查 sp.py 中的关键代码
    print("[3/5] 检查 sp.py...")
    try:
        with open("sp.py", 'r', encoding='utf-8') as f:
            content = f.read()
        
        checks = [
            ("shutil.which", "shutil.which" in content),
            ("sp[1]", "sp[1] if len(sp) > 1 else sp[0]" in content),
            ("sys.path.append", "_edge_sys.path.append(_parent_dir)" in content),
            ("安全获取版本", "get_version('edge-tts')" in content or "importlib.metadata" in content),
        ]
        
        for check_name, passed in checks:
            print(f"  {'✅' if passed else '❌'} {check_name}")
            if not passed:
                all_passed = False
    except Exception as e:
        print(f"  ❌ 检查失败: {e}")
        all_passed = False
    print()
    
    # 4. 检查 auto_dependency_updater.py
    print("[4/5] 检查 auto_dependency_updater.py...")
    try:
        with open("videotrans/util/auto_dependency_updater.py", 'r', encoding='utf-8') as f:
            content = f.read()
        
        checks = [
            ("shutil.which", "shutil.which" in content),
            ("sp[1]", "sp[1] if len(sp) > 1 else sp[0]" in content),
            ("删除所有子模块", "modules_to_remove = [key for key in list(sys.modules.keys())" in content),
            ("安全获取版本", "get_version('edge-tts')" in content or "importlib.metadata" in content),
        ]
        
        for check_name, passed in checks:
            print(f"  {'✅' if passed else '❌'} {check_name}")
            if not passed:
                all_passed = False
    except Exception as e:
        print(f"  ❌ 检查失败: {e}")
        all_passed = False
    print()
    
    # 5. 检查 update_progress_dialog.py
    print("[5/5] 检查 update_progress_dialog.py...")
    try:
        with open("videotrans/util/update_progress_dialog.py", 'r', encoding='utf-8') as f:
            content = f.read()
        
        checks = [
            ("shutil.which", "shutil.which" in content),
            ("sp[1]", "sp[1] if len(sp) > 1 else sp[0]" in content),
            ("删除所有子模块", "modules_to_remove = [key for key in sys.modules.keys()" in content),
            ("安全获取版本", "importlib.metadata" in content or "pip show" in content),
        ]
        
        for check_name, passed in checks:
            print(f"  {'✅' if passed else '❌'} {check_name}")
            if not passed:
                all_passed = False
    except Exception as e:
        print(f"  ❌ 检查失败: {e}")
        all_passed = False
    print()
    
    # 总结
    print("=" * 80)
    print("检查结果")
    print("=" * 80)
    print()
    
    if all_passed:
        print("✅ 所有检查通过！")
        print()
        print("💡 下一步：")
        print("   1. 构建 EXE: python 完全自动构建脚本.py")
        print("   2. 测试 EXE: dist\\VideoTrans主程序.exe")
        print()
        print("🎯 预期结果：")
        print("   - 找到 Python: C:\\...\\python.exe")
        print("   - 添加 site-packages: C:\\...\\Lib\\site-packages")
        print("   - 模块重载成功，实际版本: 7.2.7")
        print("   - 测试成功 (版本: 7.2.7)")
        print()
        return 0
    else:
        print("❌ 部分检查失败！")
        print()
        print("请检查上述失败的项目。")
        print()
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print(f"\n❌ 检查异常: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
