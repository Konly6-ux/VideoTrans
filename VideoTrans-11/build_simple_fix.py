#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版资源文件打包脚本
解决主程序启动时找不到资源文件的问题
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def build_main_program_simple():
    """简化版主程序构建"""
    print("开始构建主程序 VideoTrans.exe (简化版)...")
    
    # 确保build_output目录存在
    os.makedirs('build_output', exist_ok=True)
    
    # 简化的PyInstaller命令
    cmd = [
        'python', '-m', 'PyInstaller',
        '--onefile',
        '--console',  # 使用控制台模式，更稳定
        '--distpath=build_output',
        '--name=VideoTrans',
        # 只添加最关键的资源文件
        '--add-data=videotrans/language;videotrans/language',
        '--add-data=videotrans/styles;videotrans/styles',
        '--add-data=videotrans/prompts;videotrans/prompts',
        # 关键的隐藏导入
        '--hidden-import=videotrans.configure.config',
        '--hidden-import=videotrans.language',
        'sp.py'
    ]
    
    try:
        print("执行命令:", ' '.join(cmd))
        result = subprocess.run(cmd, check=True, text=True)
        print("主程序构建成功!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"主程序构建失败: {e}")
        return False

def copy_videotrans_manually():
    """手动复制videotrans目录到build_output"""
    print("手动复制videotrans资源目录...")
    
    try:
        # 复制整个videotrans目录到build_output
        dest_path = 'build_output/videotrans'
        if os.path.exists(dest_path):
            shutil.rmtree(dest_path)
        
        shutil.copytree('videotrans', dest_path)
        print("videotrans目录复制成功!")
        return True
    except Exception as e:
        print(f"复制videotrans目录失败: {e}")
        return False

def main():
    """主函数"""
    print("=== VideoTrans 简化打包脚本 ===")
    print("解决资源文件缺失问题")
    print()
    
    # 构建步骤
    steps = [
        ("构建主程序(简化版)", build_main_program_simple),
        ("手动复制资源目录", copy_videotrans_manually)
    ]
    
    success_count = 0
    for step_name, step_func in steps:
        print(f"\n执行步骤: {step_name}")
        if step_func():
            success_count += 1
            print(f"✓ {step_name} 完成")
        else:
            print(f"✗ {step_name} 失败")
    
    print(f"\n=== 构建完成 ===")
    print(f"成功完成 {success_count}/{len(steps)} 个步骤")
    
    if success_count == len(steps):
        print("\n[SUCCESS] 主程序构建成功!")
        print("现在VideoTrans.exe应该能够找到所需的资源文件")
    else:
        print("\n[WARN] 部分步骤失败，请检查错误信息")

if __name__ == '__main__':
    main()