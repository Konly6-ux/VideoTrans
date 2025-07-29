#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量复制修复文件脚本
从完整版目录复制所有修复文件到当前项目
"""

import os
import shutil
import sys
from pathlib import Path

def copy_fix_files():
    """复制所有修复文件"""
    
    # 源目录（完整版）
    source_dir = Path(r"C:\Users\mac\Downloads\视频翻译程序_完整版")
    
    # 目标目录（当前项目）
    target_dir = Path.cwd()
    
    # 需要复制的修复文件列表
    fix_files = [
        "batch_processing_optimizer.py",
        "enhanced_dependency_checker.py", 
        "cross_platform_fix.py",
        "whisper_ssl_fix.py",
        "whisper_worker.py",
        "platform_config.py",
        "ssl_config.py",
        "auto_dependency_handler.py",
        "whisper_ssl_patch.py",
        "ssl_certificate_fix.py",
        "multitask_thread.py",
        "quick_fix.py",
        "replace_thread.py",
        "requirements_deployment.txt",
        "rewrite_manager.py",
        "smart_model_manager.py",
        "smart_model_selection.py",
        "stability_enhancer.py",
        "unified_model_manager.py"
    ]
    
    print("[START] 开始复制修复文件...")
    print(f"📁 源目录: {source_dir}")
    print(f"📁 目标目录: {target_dir}")
    print("-" * 50)
    
    success_count = 0
    error_count = 0
    
    for file_name in fix_files:
        source_file = source_dir / file_name
        target_file = target_dir / file_name
        
        try:
            if source_file.exists():
                shutil.copy2(source_file, target_file)
                print(f"[OK] 已复制: {file_name}")
                success_count += 1
            else:
                print(f"[ERROR] 文件不存在: {file_name}")
                error_count += 1
        except Exception as e:
            print(f"[ERROR] 复制失败 {file_name}: {e}")
            error_count += 1
    
    print("-" * 50)
    print(f"[STATS] 复制完成统计:")
    print(f"   [OK] 成功: {success_count} 个文件")
    print(f"   [ERROR] 失败: {error_count} 个文件")
    
    if success_count > 0:
        print("\n[SUCCESS] 修复文件复制完成！")
        print("[CONFIG] 现在可以运行程序进行测试了")
    else:
        print("\n[WARN] 没有成功复制任何文件，请检查源目录路径")

if __name__ == "__main__":
    copy_fix_files() 