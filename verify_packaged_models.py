#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证打包后的models文件夹
"""

import os
from pathlib import Path

def verify_packaged_models():
    """验证打包后的models文件夹"""
    
    print("=" * 50)
    print("验证打包后的models文件夹")
    print("=" * 50)
    
    # 检查dist目录
    dist_dir = Path("dist")
    if not dist_dir.exists():
        print("❌ dist目录不存在，请先运行构建脚本")
        return False
    
    # 查找VideoTrans主程序目录
    main_dirs = list(dist_dir.glob("VideoTrans主程序*"))
    
    if not main_dirs:
        print("❌ 未找到VideoTrans主程序目录")
        return False
    
    main_dir = main_dirs[0]
    print(f"✅ 找到主程序目录: {main_dir}")
    
    # 检查models文件夹
    models_dir = main_dir / "models"
    
    if not models_dir.exists():
        print("❌ models文件夹不存在！")
        print(f"   预期位置: {models_dir}")
        return False
    
    print(f"✅ models文件夹存在: {models_dir}")
    
    # 统计文件
    model_files = list(models_dir.rglob("*"))
    model_files = [f for f in model_files if f.is_file()]
    
    if not model_files:
        print("❌ models文件夹为空！")
        return False
    
    total_size = sum(f.stat().st_size for f in model_files)
    
    print(f"📁 包含 {len(model_files)} 个文件")
    print(f"📊 总大小: {total_size / (1024*1024):.2f} MB")
    
    # 显示文件列表
    print("\n文件列表:")
    for i, file in enumerate(model_files, 1):
        rel_path = file.relative_to(models_dir)
        size_mb = file.stat().st_size / (1024*1024)
        print(f"  {i}. {rel_path} ({size_mb:.2f} MB)")
    
    print("\n✅ models文件夹验证通过！")
    return True

if __name__ == "__main__":
    import sys
    success = verify_packaged_models()
    sys.exit(0 if success else 1)
