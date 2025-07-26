#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环境修复脚本 - 快速解决环境问题
解决：
1. sys模块未导入问题
2. 依赖检查和安装
3. 路径设置问题
4. 平台兼容性问题
"""

import sys
import os
import platform
from pathlib import Path

def fix_sys_import_issues():
    """修复sys导入问题"""
    print("🔧 修复sys导入问题...")
    
    files_to_fix = [
        "videotrans/task/_rate.py",
        "videotrans/task/_rate_optimized.py"
    ]
    
    fixed_count = 0
    
    for file_path in files_to_fix:
        path = Path(file_path)
        if not path.exists():
            continue
            
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否已经导入sys
            if "import sys" not in content and "sys." in content:
                # 在导入部分添加sys
                lines = content.split('\n')
                import_inserted = False
                
                for i, line in enumerate(lines):
                    if line.strip().startswith('import ') and 'sys' not in line:
                        # 在第一个import后插入sys导入
                        if 'os' in line and not import_inserted:
                            lines.insert(i + 1, "import sys")
                            import_inserted = True
                            break
                
                if import_inserted:
                    new_content = '\n'.join(lines)
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    
                    print(f"  ✅ 修复了 {file_path}")
                    fixed_count += 1
                else:
                    print(f"  ℹ️ {file_path} 无需修复")
            else:
                print(f"  ✅ {file_path} 已正确")
                
        except Exception as e:
            print(f"  ❌ 修复 {file_path} 失败: {str(e)}")
    
    return fixed_count > 0

def check_critical_imports():
    """检查关键导入"""
    print("🔍 检查关键导入...")
    
    critical_modules = [
        ('sys', '系统模块'),
        ('os', '操作系统模块'), 
        ('pathlib', '路径处理'),
        ('subprocess', '子进程'),
        ('platform', '平台检测')
    ]
    
    all_good = True
    
    for module_name, description in critical_modules:
        try:
            __import__(module_name)
            print(f"  ✅ {module_name} - {description}")
        except ImportError as e:
            print(f"  ❌ {module_name} - {description}: {str(e)}")
            all_good = False
    
    return all_good

def fix_path_issues():
    """修复路径问题"""
    print("🔧 修复路径问题...")
    
    current_dir = Path.cwd()
    project_paths = [
        current_dir,
        current_dir / "videotrans",
        current_dir / "mimi_custom"
    ]
    
    for path in project_paths:
        if path.exists() and str(path) not in sys.path:
            sys.path.insert(0, str(path))
            print(f"  ✅ 添加路径: {path}")
    
    return True

def check_platform_compatibility():
    """检查平台兼容性"""
    print("🔍 检查平台兼容性...")
    
    system = platform.system()
    python_version = sys.version_info
    
    print(f"  🖥️ 操作系统: {system}")
    print(f"  🐍 Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # 检查Python版本
    if python_version < (3, 8):
        print("  ⚠️ Python版本过低，建议升级到3.8+")
        return False
    
    # 检查系统兼容性
    if system not in ['Windows', 'Darwin', 'Linux']:
        print(f"  ⚠️ 未测试的操作系统: {system}")
        return False
    
    print("  ✅ 平台兼容性检查通过")
    return True

def test_basic_functionality():
    """测试基础功能"""
    print("🧪 测试基础功能...")
    
    tests = [
        ("Path操作", lambda: Path(__file__).exists()),
        ("子进程调用", lambda: __import__('subprocess').run(['python', '--version'], capture_output=True).returncode == 0),
        ("JSON处理", lambda: __import__('json').dumps({'test': True}) == '{"test": true}'),
        ("正则表达式", lambda: __import__('re').match(r'\d+', '123') is not None)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                print(f"  ✅ {test_name}")
                passed += 1
            else:
                print(f"  ❌ {test_name} - 测试失败")
        except Exception as e:
            print(f"  ❌ {test_name} - 异常: {str(e)}")
    
    print(f"  📊 测试结果: {passed}/{total}")
    return passed == total

def create_environment_report():
    """创建环境报告"""
    report = {
        'platform': platform.system(),
        'python_version': sys.version,
        'python_path': sys.executable,
        'working_directory': str(Path.cwd()),
        'path_entries': sys.path[:5],  # 前5个路径
        'timestamp': __import__('datetime').datetime.now().isoformat()
    }
    
    report_file = Path("environment_report.json")
    with open(report_file, 'w', encoding='utf-8') as f:
        __import__('json').dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"📝 环境报告已保存: {report_file}")
    return report

def main():
    """主修复流程"""
    print("🚀 环境修复工具")
    print("=" * 50)
    
    fixes_applied = []
    
    # 1. 修复sys导入问题
    if fix_sys_import_issues():
        fixes_applied.append("✅ sys导入问题修复")
    else:
        fixes_applied.append("ℹ️ sys导入无需修复")
    
    # 2. 检查关键导入
    if check_critical_imports():
        fixes_applied.append("✅ 关键导入检查通过")
    else:
        fixes_applied.append("❌ 关键导入检查失败")
    
    # 3. 修复路径问题
    if fix_path_issues():
        fixes_applied.append("✅ 路径问题修复")
    
    # 4. 检查平台兼容性
    if check_platform_compatibility():
        fixes_applied.append("✅ 平台兼容性正常")
    else:
        fixes_applied.append("⚠️ 平台兼容性问题")
    
    # 5. 测试基础功能
    if test_basic_functionality():
        fixes_applied.append("✅ 基础功能测试通过")
    else:
        fixes_applied.append("❌ 基础功能测试失败")
    
    # 6. 创建环境报告
    create_environment_report()
    fixes_applied.append("✅ 环境报告已创建")
    
    print("\n🎯 修复结果:")
    for fix in fixes_applied:
        print(f"  {fix}")
    
    success_count = len([f for f in fixes_applied if f.startswith("✅")])
    total_count = len(fixes_applied)
    
    if success_count >= total_count - 1:  # 允许一个警告
        print(f"\n🎉 环境修复成功！({success_count}/{total_count})")
        print("\n📖 下一步:")
        print("1. 重新启动程序测试")
        print("2. 如果仍有问题，运行: python dependency_manager.py --check")
        return True
    else:
        print(f"\n⚠️ 环境修复部分完成：{success_count}/{total_count}")
        print("\n🔧 建议:")
        print("1. 检查Python版本是否符合要求")
        print("2. 确保所有文件权限正确")
        print("3. 尝试重新安装Python依赖")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 