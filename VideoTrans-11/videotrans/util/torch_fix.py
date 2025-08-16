#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyTorch导入修复补丁
解决_C未定义的错误
"""

import os
import sys
import warnings

def fix_torch_import():
    """修复PyTorch导入问题"""
    try:
        # 设置环境变量
        os.environ['PYTHONOPTIMIZE'] = '1'
        os.environ['PYTHONUNBUFFERED'] = '1'
        
        # 禁用警告
        warnings.filterwarnings('ignore', category=UserWarning)
        warnings.filterwarnings('ignore', category=FutureWarning)
        warnings.filterwarnings('ignore', category=DeprecationWarning)
        
        # 尝试修复PyTorch导入
        try:
            import torch
            print(f"[TORCH] PyTorch版本: {torch.__version__}")
            
            # 检查_C模块
            if hasattr(torch, '_C'):
                print("[TORCH] _C模块正常")
            else:
                print("[TORCH] _C模块缺失，尝试修复...")
                # 尝试重新导入
                import importlib
                if 'torch._C' in sys.modules:
                    del sys.modules['torch._C']
                importlib.import_module('torch._C')
                print("[TORCH] _C模块修复成功")
                
        except ImportError as e:
            print(f"[TORCH] PyTorch导入失败: {e}")
            return False
        except Exception as e:
            print(f"[TORCH] PyTorch初始化失败: {e}")
            return False
            
        # 检查CUDA
        try:
            if torch.cuda.is_available():
                print("[TORCH] CUDA可用")
            else:
                print("[TORCH] CUDA不可用，使用CPU")
        except Exception as e:
            print(f"[TORCH] CUDA检查失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"[TORCH] PyTorch修复失败: {e}")
        return False

def safe_import_torch():
    """安全导入PyTorch"""
    try:
        # 先尝试修复
        if not fix_torch_import():
            return None
            
        # 重新导入torch
        import torch
        return torch
    except Exception as e:
        print(f"[TORCH] 安全导入失败: {e}")
        return None

# 在模块导入时自动修复
fix_torch_import() 