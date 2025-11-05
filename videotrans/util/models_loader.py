#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Models文件夹外部加载脚本
在程序启动时检查并加载models文件夹
"""

import os
import sys
from pathlib import Path

def ensure_models_available():
    """确保models文件夹可用"""
    
    # 获取程序所在目录
    if getattr(sys, 'frozen', False):
        # 打包后的exe
        app_dir = Path(sys.executable).parent
    else:
        # 开发环境
        app_dir = Path(__file__).parent
    
    models_dir = app_dir / "models"
    
    # 检查models文件夹是否存在
    if not models_dir.exists():
        print("❌ 错误：找不到models文件夹")
        print(f"   预期位置: {models_dir}")
        print("\n请确保models文件夹与程序在同一目录")
        return False
    
    # 检查models文件夹是否为空
    model_files = list(models_dir.rglob("*.bin"))
    if not model_files:
        print("❌ 错误：models文件夹为空")
        print(f"   位置: {models_dir}")
        print("\n请下载并放置模型文件")
        return False
    
    print(f"✅ models文件夹已找到: {models_dir}")
    print(f"   包含 {len(model_files)} 个模型文件")
    
    return True

# 在程序启动时调用
if __name__ == "__main__":
    ensure_models_available()
