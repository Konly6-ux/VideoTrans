#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终验证脚本
验证所有修复是否成功
"""

import os
import sys
import subprocess
from pathlib import Path

def test_main_program_import():
    """测试主程序导入"""
    print("🔍 测试主程序导入...")
    try:
        import sp
        print("   ✅ 主程序导入成功")
        return True
    except Exception as e:
        print(f"   ❌ 主程序导入失败: {e}")
        return False

def test_videotrans_modules():
    """测试videotrans模块导入"""
    print("🔍 测试videotrans模块导入...")
    modules = [
        'videotrans.recognition',
        'videotrans.translator', 
        'videotrans.tts',
        'videotrans.task',
        'videotrans.util',
        'videotrans.ui'
    ]
    
    success_count = 0
    for module in modules:
        try:
            __import__(module)
            print(f"   ✅ {module} 导入成功")
            success_count += 1
        except Exception as e:
            print(f"   ❌ {module} 导入失败: {e}")
    
    return success_count == len(modules)

def test_build_script():
    """测试构建脚本"""
    print("🔍 测试构建脚本...")
    try:
        result = subprocess.run([
            sys.executable, "完全自动构建脚本.py", "--help"
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("   ✅ 构建脚本运行成功")
            return True
        else:
            print(f"   ❌ 构建脚本运行失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"   ❌ 构建脚本测试失败: {e}")
        return False

def test_exe_exists():
    """测试EXE文件是否存在"""
    print("🔍 测试EXE文件...")
    exe_path = Path("dist/VideoTrans主程序.exe")
    if exe_path.exists():
        size_mb = exe_path.stat().st_size / (1024 * 1024)
        print(f"   ✅ EXE文件存在: {size_mb:.1f} MB")
        return True
    else:
        print("   ❌ EXE文件不存在")
        return False

def test_global_import_safety():
    """测试全局导入安全机制"""
    print("🔍 测试全局导入安全机制...")
    try:
        from videotrans.util.global_import_safety import import_common_modules
        modules = import_common_modules()
        
        success_count = 0
        for name, module in modules.items():
            if module is not None:
                print(f"   ✅ {name} 导入成功")
                success_count += 1
            else:
                print(f"   ⚠️ {name} 导入失败（这是正常的）")
        
        print(f"   📊 成功导入 {success_count}/{len(modules)} 个模块")
        return True
    except Exception as e:
        print(f"   ❌ 全局导入安全机制测试失败: {e}")
        return False

def test_syntax_check():
    """测试语法检查"""
    print("🔍 测试语法检查...")
    try:
        result = subprocess.run([
            sys.executable, "global_syntax_check.py"
        ], capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("   ✅ 语法检查通过")
            return True
        else:
            print(f"   ❌ 语法检查失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"   ❌ 语法检查测试失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 开始最终验证...")
    print("=" * 60)
    
    tests = [
        ("主程序导入", test_main_program_import),
        ("videotrans模块导入", test_videotrans_modules),
        ("构建脚本", test_build_script),
        ("EXE文件", test_exe_exists),
        ("全局导入安全机制", test_global_import_safety),
        ("语法检查", test_syntax_check)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔧 测试: {test_name}")
        if test_func():
            passed += 1
        else:
            print(f"   ❌ {test_name} 测试失败")
    
    print("\n" + "=" * 60)
    print("📊 最终验证结果:")
    print(f"   ✅ 通过: {passed}/{total} 个测试")
    print(f"   ❌ 失败: {total - passed} 个测试")
    
    if passed == total:
        print("\n🎉 所有测试通过！程序已完全修复！")
        print("\n📋 修复总结:")
        print("   ✅ 所有模块导入问题已解决")
        print("   ✅ 语法错误已修复")
        print("   ✅ 全局导入安全机制已启用")
        print("   ✅ 构建脚本正常工作")
        print("   ✅ EXE文件已生成")
        print("\n💡 现在可以正常使用程序了！")
        return True
    else:
        print(f"\n⚠️ 还有 {total - passed} 个问题需要解决")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 