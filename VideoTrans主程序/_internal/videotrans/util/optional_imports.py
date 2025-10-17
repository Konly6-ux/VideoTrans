#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可选导入包装器
提供安全的模块导入，避免构建后出现模块错误
"""

import sys
import importlib

class OptionalImportWrapper:
    """可选导入包装器"""
    
    def __init__(self, module_name, fallback=None):
        self.module_name = module_name
        self.fallback = fallback
        self._module = None
        self._load_module()
    
    def _load_module(self):
        """加载模块"""
        try:
            self._module = importlib.import_module(self.module_name)
        except ImportError:
            self._module = self.fallback
    
    def __getattr__(self, name):
        """获取模块属性"""
        if self._module is None:
            raise AttributeError(f"Module '{self.module_name}' not available")
        return getattr(self._module, name)
    
    def __bool__(self):
        """检查模块是否可用"""
        return self._module is not None
    
    def __call__(self, *args, **kwargs):
        """调用模块"""
        if self._module is None:
            raise RuntimeError(f"Module '{self.module_name}' not available")
        return self._module(*args, **kwargs)

# 常用模块的安全导入
def safe_import(module_name, fallback=None):
    """安全导入模块"""
    return OptionalImportWrapper(module_name, fallback)

# 预定义的安全导入
torch = safe_import('torch')
transformers = safe_import('transformers')
tokenizers = safe_import('tokenizers')
numba = safe_import('numba')
llvmlite = safe_import('llvmlite')
plyer = safe_import('plyer')

# 检查模块可用性
def check_module_availability():
    """检查模块可用性"""
    modules = {
        'torch': torch,
        'transformers': transformers,
        'tokenizers': tokenizers,
        'numba': numba,
        'llvmlite': llvmlite,
        'plyer': plyer
    }
    
    print("📋 模块可用性检查:")
    for name, module in modules.items():
        status = "✅ 可用" if module else "❌ 不可用"
        print(f"   {name}: {status}")
    
    return modules

if __name__ == "__main__":
    check_module_availability()
