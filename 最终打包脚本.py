#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
import shutil

def main():
    print("🚀 Mimi定制版 - 最终打包脚本")
    print("=" * 50)
    
    # 设置环境变量
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONUTF8'] = '1'
    
    # 清理旧文件
    print("🧹 清理旧文件...")
    for item in ['build', 'dist', 'Mimi定制版.spec']:
        try:
            if os.path.isfile(item):
                os.remove(item)
                print(f"✅ 已删除 {item}")
            elif os.path.isdir(item):
                shutil.rmtree(item)
                print(f"✅ 已删除 {item}")
        except:
            pass
    
    # 最简单的打包命令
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
    
    print("🚀 开始打包...")
    print("这可能需要几分钟时间，请耐心等待...")
    print()
    
    try:
        # 执行打包，使用简单的subprocess.run
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        
        if result.returncode == 0:
            print("✅ 打包成功!")
            print()
            
            # 创建启动文件
            launcher_content = '''@echo off
chcp 65001 >nul
title Mimi定制版视频翻译程序
echo ========================================
echo   Mimi定制版视频翻译程序
echo ========================================
echo.
echo 🚀 正在启动程序...
echo.
"Mimi定制版.exe"
if errorlevel 1 (
    echo.
    echo ❌ 程序运行出错
    pause
)
'''
            
            try:
                with open('dist/启动Mimi定制版.bat', 'w', encoding='utf-8') as f:
                    f.write(launcher_content)
                print("✅ 启动文件已创建: dist/启动Mimi定制版.bat")
            except:
                print("⚠️ 启动文件创建失败")
            
            print("✅ 可执行文件: dist/Mimi定制版.exe")
            print()
            print("🎉 打包完成! 可以开始使用了!")
            
        else:
            print("❌ 打包失败!")
            print("错误输出:")
            print(result.stderr)
            
    except Exception as e:
        print(f"❌ 打包过程中出现错误: {e}")
    
    print()
    input("按回车键退出...")

if __name__ == "__main__":
    main() 