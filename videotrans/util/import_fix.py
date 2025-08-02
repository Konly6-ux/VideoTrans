#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通用导入修复补丁
解决模块导入顺序和依赖问题
"""

import os
import sys
import warnings
import importlib

def fix_import_issues():
    """修复导入问题"""
    try:
        # 设置环境变量
        os.environ['PYTHONOPTIMIZE'] = '1'
        os.environ['PYTHONUNBUFFERED'] = '1'
        os.environ['OMP_NUM_THREADS'] = str(os.cpu_count() or 4)
        os.environ['MKL_NUM_THREADS'] = str(os.cpu_count() or 4)
        
        # 禁用警告
        warnings.filterwarnings('ignore', category=UserWarning)
        warnings.filterwarnings('ignore', category=FutureWarning)
        warnings.filterwarnings('ignore', category=DeprecationWarning)
        
        # 预加载关键模块
        try:
            import torch
            print(f"[IMPORT] PyTorch预加载成功: {torch.__version__}")
            
            # 确保_C模块存在
            if not hasattr(torch, '_C'):
                print("[IMPORT] 尝试修复torch._C模块...")
                try:
                    import torch._C
                    print("[IMPORT] torch._C模块修复成功")
                except Exception as e:
                    print(f"[IMPORT] torch._C模块修复失败: {e}")
            
        except Exception as e:
            print(f"[IMPORT] PyTorch预加载失败: {e}")
        
        # 预加载其他关键模块
        try:
            import numpy
            print(f"[IMPORT] NumPy预加载成功: {numpy.__version__}")
        except Exception as e:
            print(f"[IMPORT] NumPy预加载失败: {e}")
        
        try:
            import faster_whisper
            print("[IMPORT] Faster Whisper预加载成功")
        except Exception as e:
            print(f"[IMPORT] Faster Whisper预加载失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"[IMPORT] 导入修复失败: {e}")
        return False

def safe_import(module_name, fallback=None):
    """安全导入模块"""
    try:
        return importlib.import_module(module_name)
    except Exception as e:
        print(f"[IMPORT] 模块 {module_name} 导入失败: {e}")
        return fallback

# 在模块导入时自动修复
fix_import_issues() 