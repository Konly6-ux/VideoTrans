#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
导入错误处理器
在程序启动时捕获和处理所有导入错误
"""

import sys
import traceback
from pathlib import Path

def handle_import_error(error, module_name):
    """处理导入错误"""
    error_msg = str(error)
    
    # 检查是否是已知的模块导入错误
    known_errors = {
        'tokenizers': 'tokenizers模块不可用，这是正常的（已排除）',
        'transformers': 'transformers模块不可用，这是正常的（已排除）',
        'torch': 'PyTorch模块不可用，这是正常的（已排除）',
        'numba': 'Numba模块不可用，这是正常的（已排除）',
        'llvmlite': 'LLVMLite模块不可用，这是正常的（已排除）',
        'plyer': 'Plyer模块不可用，这是正常的（已排除）'
    }
    
    for known_module, message in known_errors.items():
        if known_module in error_msg:
            print(f"⚠️ {message}")
            return True
    
    # 如果是其他错误，记录详细信息
    print(f"❌ 未知导入错误: {module_name}")
    print(f"   错误信息: {error_msg}")
    return False

def setup_import_error_handling():
    """设置导入错误处理"""
    original_import = __builtins__['__import__']
    
    def safe_import(name, *args, **kwargs):
        try:
            return original_import(name, *args, **kwargs)
        except ImportError as e:
            if handle_import_error(e, name):
                # 对于已知错误，返回None而不是抛出异常
                return None
            else:
                # 对于未知错误，重新抛出异常
                raise e
    
    __builtins__['__import__'] = safe_import

# 自动设置导入错误处理
setup_import_error_handling()
