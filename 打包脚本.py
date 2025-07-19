# -*- coding: utf-8 -*-
"""
Mimi定制版 - Python打包脚本
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def main():
    print("🚀 Mimi定制版 - Python打包脚本")
    print("=" * 50)
    
    # 清理旧的打包文件
    print("🔍 清理旧的打包文件...")
    for item in ['dist', 'build']:
        if Path(item).exists():
            try:
                shutil.rmtree(item)
                print(f"✅ 已删除 {item}")
            except Exception as e:
                print(f"⚠️ 删除 {item} 失败: {e}")
    
    for spec_file in Path('.').glob('*.spec'):
        try:
            spec_file.unlink()
            print(f"✅ 已删除 {spec_file}")
        except Exception as e:
            print(f"⚠️ 删除 {spec_file} 失败: {e}")
    
    # 检查Python环境
    print("\n🔍 检查Python环境...")
    try:
        result = subprocess.run([sys.executable, '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ Python版本: {result.stdout.strip()}")
    except Exception as e:
        print(f"❌ Python检查失败: {e}")
        return False
    
    # 检查PyInstaller
    print("\n📦 检查PyInstaller...")
    try:
        result = subprocess.run([sys.executable, '-m', 'PyInstaller', '--version'], 
                              capture_output=True, text=True, check=True)
        print(f"✅ PyInstaller版本: {result.stdout.strip()}")
    except Exception as e:
        print(f"❌ PyInstaller检查失败: {e}")
        print("正在安装PyInstaller...")
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'pyinstaller'], 
                          check=True)
            print("✅ PyInstaller安装成功")
        except Exception as e:
            print(f"❌ PyInstaller安装失败: {e}")
            return False
    
    # 开始打包
    print("\n🚀 开始打包程序...")
    print("这可能需要几分钟时间，请耐心等待...")
    
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',
        '--console',
        '--name', 'Mimi定制版',
        '--add-data', 'videotrans;videotrans',
        '--add-data', 'models;models',
        '--add-data', 'ffmpeg;ffmpeg',
        'sp.py'
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ 打包成功！")
        print(f"输出: {result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败: {e}")
        print(f"错误输出: {e.stderr}")
        return False

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n🎉 打包完成！")
            print("📁 输出文件位置: dist/")
            print("📋 包含文件:")
            print("   - Mimi定制版.exe (主程序)")
        else:
            print("\n❌ 打包失败！")
        input("按回车键退出...")
    except Exception as e:
        print(f"\n❌ 发生未预期的错误: {e}")
        input("按回车键退出...") 