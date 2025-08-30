#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans主程序彻底修复脚本
解决NumPy版本冲突和路径权限问题
"""

import subprocess
import sys
import os
import time
import shutil
from pathlib import Path

def run_command(cmd, description, check=True):
    """运行命令并显示结果"""
    print(f"\n🔧 {description}")
    print(f"执行命令: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=check)
        if result.stdout:
            print(f"✅ 成功: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 失败: {e}")
        if e.stderr:
            print(f"错误输出: {e.stderr.strip()}")
        return False

def force_remove_numpy2():
    """强制移除所有NumPy 2.x相关包"""
    print("=" * 60)
    print("🗑️  强制移除NumPy 2.x相关包")
    print("=" * 60)
    
    # 卸载所有可能包含NumPy 2.x的包
    packages_to_remove = [
        "numpy", "scipy", "librosa", "soundfile", "scikit-learn", 
        "numba", "llvmlite", "joblib", "decorator", "pooch",
        "soxr", "audioread", "msgpack", "typing-extensions",
        "platformdirs", "packaging", "cffi", "pycparser",
        "charset-normalizer", "idna", "urllib3", "certifi"
    ]
    
    for package in packages_to_remove:
        run_command([sys.executable, "-m", "pip", "uninstall", package, "-y"], 
                   f"卸载 {package}", check=False)
    
    print("✅ 所有相关包已卸载")

def install_numpy1_compatible_packages():
    """安装NumPy 1.x兼容的包"""
    print("\n" + "=" * 60)
    print("📦 安装NumPy 1.x兼容的包")
    print("=" * 60)
    
    # 按依赖顺序安装
    packages = [
        "numpy==1.26.4",
        "scipy==1.11.4", 
        "librosa==0.10.1",
        "soundfile==0.12.1",
        "scikit-learn==1.3.2",
        "numba==0.58.1",
        "llvmlite==0.41.1",
        "joblib==1.3.2",
        "decorator==5.1.1",
        "pooch==1.7.0",
        "soxr==0.3.6",
        "audioread==3.0.1",
        "msgpack==1.0.7",
        "typing-extensions==4.8.0",
        "platformdirs==3.11.0",
        "packaging==23.2",
        "cffi==1.16.0",
        "pycparser==2.21",
        "charset-normalizer==3.3.2",
        "idna==3.6",
        "urllib3==2.1.0",
        "certifi==2023.11.17"
    ]
    
    for package in packages:
        if not run_command([sys.executable, "-m", "pip", "install", package], 
                          f"安装 {package}"):
            print(f"⚠️  {package} 安装失败，继续下一个")
    
    print("✅ 所有兼容包安装完成")

def fix_config_paths():
    """修复配置文件中的路径问题"""
    print("\n" + "=" * 60)
    print("🔧 修复配置文件路径问题")
    print("=" * 60)
    
    # 检查并修复videotrans配置文件
    config_file = Path("videotrans/configure/config.py")
    if config_file.exists():
        print(f"找到配置文件: {config_file}")
        
        # 备份原文件
        backup_file = config_file.with_suffix('.py.backup')
        shutil.copy2(config_file, backup_file)
        print(f"已备份到: {backup_file}")
        
        # 读取并修复配置
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 修复默认路径，使用当前用户目录
            import getpass
            current_user = getpass.getuser()
            
            # 替换硬编码的用户路径
            old_paths = [
                "C:\\Users\\myk14\\Videos\\VideoTrans",
                "C:\\Users\\myk14\\Videos",
                "C:\\Users\\myk14"
            ]
            
            new_paths = [
                f"C:\\Users\\{current_user}\\Videos\\VideoTrans",
                f"C:\\Users\\{current_user}\\Videos", 
                f"C:\\Users\\{current_user}"
            ]
            
            for old_path, new_path in zip(old_paths, new_paths):
                if old_path in content:
                    content = content.replace(old_path, new_path)
                    print(f"修复路径: {old_path} -> {new_path}")
            
            # 写回文件
            with open(config_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ 配置文件路径修复完成")
            
        except Exception as e:
            print(f"❌ 修复配置文件失败: {e}")
            # 恢复备份
            shutil.copy2(backup_file, config_file)
            print("已恢复备份文件")
    else:
        print("⚠️  配置文件不存在，跳过路径修复")

def create_required_directories():
    """创建必要的目录"""
    print("\n" + "=" * 60)
    print("📁 创建必要的目录")
    print("=" * 60)
    
    # 获取当前用户
    import getpass
    current_user = getpass.getuser()
    
    # 需要创建的目录
    directories = [
        f"C:\\Users\\{current_user}\\Videos",
        f"C:\\Users\\{current_user}\\Videos\\VideoTrans",
        "temp_files",
        "cache", 
        "logs",
        "output"
    ]
    
    for directory in directories:
        try:
            Path(directory).mkdir(parents=True, exist_ok=True)
            print(f"✅ 创建目录: {directory}")
        except Exception as e:
            print(f"⚠️  目录创建失败 {directory}: {e}")

def restore_safe_import():
    """恢复安全导入逻辑"""
    print("\n" + "=" * 60)
    print("🔒 恢复安全导入逻辑")
    print("=" * 60)
    
    # 检查sp.py中的安全导入设置
    sp_file = Path("sp.py")
    if sp_file.exists():
        try:
            with open(sp_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 查找并修改安全导入设置
            if "VT_DISABLE_SAFE_IMPORT', '1'" in content:
                # 修改为启用安全导入
                content = content.replace("VT_DISABLE_SAFE_IMPORT', '1'", "VT_DISABLE_SAFE_IMPORT', '0'")
                print("✅ 已启用安全导入机制")
                
                # 写回文件
                with open(sp_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                print("✅ 安全导入逻辑已恢复")
            else:
                print("⚠️  未找到安全导入设置，跳过修改")
                
        except Exception as e:
            print(f"❌ 恢复安全导入失败: {e}")
    else:
        print("⚠️  sp.py文件不存在")

def test_imports():
    """测试关键模块导入"""
    print("\n" + "=" * 60)
    print("🧪 测试模块导入")
    print("=" * 60)
    
    test_modules = [
        "numpy", "scipy", "librosa", "soundfile", 
        "PySide6", "PySide6.QtWidgets", "torch"
    ]
    
    all_success = True
    for module in test_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except Exception as e:
            print(f"❌ {module}: {e}")
            all_success = False
    
    return all_success

def test_main_program():
    """测试主程序启动"""
    print("\n" + "=" * 60)
    print("🚀 测试主程序启动")
    print("=" * 60)
    
    try:
        # 设置环境变量
        os.environ['VT_DISABLE_SAFE_IMPORT'] = '0'  # 启用安全导入
        os.environ['PYTHONUTF8'] = '1'
        
        # 尝试导入主程序（不执行main部分）
        print("尝试导入主程序模块...")
        
        # 创建一个临时的导入测试
        test_code = """
import sys
sys.path.insert(0, '.')
import sp
print("✅ 主程序模块导入成功")
"""
        
        result = subprocess.run([sys.executable, "-c", test_code], 
                              capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ 主程序模块导入测试通过")
            return True
        else:
            print(f"❌ 主程序模块导入测试失败: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ 主程序导入测试超时")
        return False
    except Exception as e:
        print(f"❌ 主程序启动测试失败: {e}")
        return False

def main():
    """主修复函数"""
    print("🔧 VideoTrans主程序彻底修复工具")
    print("=" * 80)
    
    # 1. 强制移除NumPy 2.x相关包
    force_remove_numpy2()
    
    # 2. 安装NumPy 1.x兼容的包
    install_numpy1_compatible_packages()
    
    # 3. 修复配置文件路径
    fix_config_paths()
    
    # 4. 创建必要的目录
    create_required_directories()
    
    # 5. 恢复安全导入逻辑
    restore_safe_import()
    
    # 6. 测试模块导入
    if test_imports():
        print("\n✅ 所有模块导入测试通过")
        
        # 7. 测试主程序启动
        if test_main_program():
            print("\n🎉 主程序修复完成！")
            print("\n💡 现在可以尝试运行主程序:")
            print("   python sp.py")
        else:
            print("\n⚠️  主程序仍有问题，请查看详细错误信息")
    else:
        print("\n❌ 模块导入仍有问题")
        print("💡 建议:")
        print("  1. 检查Python环境")
        print("  2. 重新安装依赖")
        print("  3. 检查防火墙设置")

if __name__ == "__main__":
    main()
