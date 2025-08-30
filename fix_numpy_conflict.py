#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NumPy版本冲突修复脚本
解决NumPy 2.x与1.x模块不兼容的问题
"""

import subprocess
import sys
import os
import time

def run_command(cmd, description):
    """运行命令并显示结果"""
    print(f"\n🔧 {description}")
    print(f"执行命令: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"✅ 成功: {result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 失败: {e}")
        print(f"错误输出: {e.stderr}")
        return False

def check_numpy_version():
    """检查当前NumPy版本"""
    print("🔍 检查NumPy版本...")
    try:
        result = subprocess.run([sys.executable, "-c", "import numpy; print(numpy.__version__)"], 
                              capture_output=True, text=True, check=True)
        version = result.stdout.strip()
        print(f"当前NumPy版本: {version}")
        return version
    except Exception as e:
        print(f"❌ 无法检查NumPy版本: {e}")
        return None

def fix_numpy_conflict():
    """修复NumPy版本冲突"""
    print("=" * 60)
    print("🔧 NumPy版本冲突修复")
    print("=" * 60)
    
    # 检查当前版本
    current_version = check_numpy_version()
    
    if current_version and current_version.startswith('2'):
        print("⚠️  检测到NumPy 2.x版本，这可能导致兼容性问题")
        print("📦 正在降级到NumPy 1.x版本...")
        
        # 卸载当前NumPy
        if run_command([sys.executable, "-m", "pip", "uninstall", "numpy", "-y"], "卸载当前NumPy"):
            print("✅ NumPy卸载成功")
        
        # 安装NumPy 1.x版本
        if run_command([sys.executable, "-m", "pip", "install", "numpy==1.26.4"], "安装NumPy 1.26.4"):
            print("✅ NumPy 1.26.4安装成功")
        
        # 重新安装可能受影响的包
        affected_packages = [
            "scipy==1.11.4",
            "librosa==0.10.1",
            "soundfile==0.12.1"
        ]
        
        print("\n🔄 重新安装受影响的包...")
        for package in affected_packages:
            run_command([sys.executable, "-m", "pip", "install", package, "--force-reinstall"], f"重新安装 {package}")
        
        # 验证修复
        new_version = check_numpy_version()
        if new_version and new_version.startswith('1'):
            print("✅ NumPy版本冲突修复成功")
            return True
        else:
            print("❌ NumPy版本冲突修复失败")
            return False
    else:
        print("✅ NumPy版本正常，无需修复")
        return True

def test_imports():
    """测试关键模块导入"""
    print("\n" + "=" * 60)
    print("🧪 测试模块导入")
    print("=" * 60)
    
    test_modules = [
        "numpy",
        "scipy", 
        "librosa",
        "soundfile",
        "PySide6",
        "PySide6.QtWidgets"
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

def main():
    """主函数"""
    print("🔧 VideoTrans NumPy版本冲突修复工具")
    print("=" * 80)
    
    # 修复NumPy冲突
    if fix_numpy_conflict():
        print("\n✅ NumPy版本冲突修复完成")
        
        # 测试导入
        if test_imports():
            print("\n🎉 所有模块导入测试通过！")
            print("\n💡 现在可以尝试运行主程序:")
            print("   python sp.py")
        else:
            print("\n⚠️  仍有模块导入问题，请检查其他依赖")
    else:
        print("\n❌ NumPy版本冲突修复失败")
        print("💡 请手动执行以下命令:")
        print("   pip uninstall numpy -y")
        print("   pip install numpy==1.26.4")
        print("   pip install scipy==1.11.4 --force-reinstall")
        print("   pip install librosa==0.10.1 --force-reinstall")

if __name__ == "__main__":
    main()
