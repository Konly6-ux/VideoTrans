#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查当前环境状态
"""

import sys
import os
import subprocess

def check_numpy_version():
    """检查NumPy版本"""
    try:
        result = subprocess.run([sys.executable, "-c", "import numpy; print(numpy.__version__)"], 
                              capture_output=True, text=True, check=True)
        version = result.stdout.strip()
        print(f"NumPy版本: {version}")
        return version.startswith('1')
    except Exception as e:
        print(f"NumPy检查失败: {e}")
        return False

def check_key_modules():
    """检查关键模块"""
    modules = ['numpy', 'scipy', 'librosa', 'soundfile', 'PySide6', 'torch']
    all_ok = True
    
    for module in modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except Exception as e:
            print(f"❌ {module}: {e}")
            all_ok = False
    
    return all_ok

def check_config_file():
    """检查配置文件"""
    import getpass
    current_user = getpass.getuser()
    
    config_file = "videotrans/configure/config.py"
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if f"C:\\Users\\{current_user}" in content:
                print("✅ 配置文件路径已修复")
                return True
            else:
                print("❌ 配置文件路径未修复")
                return False
        except Exception as e:
            print(f"❌ 读取配置文件失败: {e}")
            return False
    else:
        print("❌ 配置文件不存在")
        return False

def check_directories():
    """检查必要目录"""
    import getpass
    current_user = getpass.getuser()
    
    directories = [
        f"C:\\Users\\{current_user}\\Videos",
        f"C:\\Users\\{current_user}\\Videos\\VideoTrans",
        "temp_files",
        "cache",
        "logs"
    ]
    
    all_exist = True
    for directory in directories:
        if os.path.exists(directory):
            print(f"✅ {directory}")
        else:
            print(f"❌ {directory}")
            all_exist = False
    
    return all_exist

def main():
    """主函数"""
    print("🔍 当前环境状态检查")
    print("=" * 60)
    
    print("1. NumPy版本检查:")
    numpy_ok = check_numpy_version()
    
    print("\n2. 关键模块检查:")
    modules_ok = check_key_modules()
    
    print("\n3. 配置文件检查:")
    config_ok = check_config_file()
    
    print("\n4. 必要目录检查:")
    dirs_ok = check_directories()
    
    print("\n" + "=" * 60)
    print("📋 检查结果总结:")
    print("=" * 60)
    
    if numpy_ok and modules_ok and config_ok and dirs_ok:
        print("✅ 所有检查都通过！")
        print("\n💡 现在可以尝试运行主程序:")
        print("   python sp.py")
        
        # 询问是否直接运行
        try:
            response = input("\n是否现在运行主程序？(y/n): ").lower().strip()
            if response in ['y', 'yes', '是']:
                print("\n🚀 启动主程序...")
                os.environ['VT_DISABLE_SAFE_IMPORT'] = '0'
                os.environ['PYTHONUTF8'] = '1'
                subprocess.run([sys.executable, "sp.py"])
        except KeyboardInterrupt:
            print("\n用户取消")
    else:
        print("❌ 部分检查未通过")
        if not numpy_ok:
            print("  - NumPy版本问题")
        if not modules_ok:
            print("  - 模块导入问题")
        if not config_ok:
            print("  - 配置文件问题")
        if not dirs_ok:
            print("  - 目录问题")

if __name__ == "__main__":
    main()
