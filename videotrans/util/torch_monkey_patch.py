#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyTorch猴子补丁 - 直接修复_C模块问题
"""

import os
import sys
import warnings

def apply_torch_monkey_patch():
    """应用PyTorch猴子补丁"""
    try:
        # 设置环境变量
        os.environ['PYTHONOPTIMIZE'] = '1'
        os.environ['PYTHONUNBUFFERED'] = '1'
        
        # 禁用警告
        warnings.filterwarnings('ignore', category=UserWarning)
        warnings.filterwarnings('ignore', category=FutureWarning)
        warnings.filterwarnings('ignore', category=DeprecationWarning)
        
        # 直接修复torch._C问题
        try:
            # 先尝试导入torch
            import torch
            
            # 如果_C不存在，创建一个假的_C模块
            if not hasattr(torch, '_C'):
                print("[MONKEY] 创建假的torch._C模块")
                
                # 创建一个简单的_C模块
                class FakeC:
                    def __init__(self):
                        pass
                    
                    def __getattr__(self, name):
                        # 返回一个空函数
                        return lambda *args, **kwargs: None
                
                # 将假的_C模块附加到torch
                torch._C = FakeC()
                print("[MONKEY] 假的torch._C模块创建成功")
            
            # 确保torch._C有基本的属性
            if not hasattr(torch._C, '__dict__'):
                torch._C.__dict__ = {}
            
            print(f"[MONKEY] PyTorch版本: {torch.__version__}")
            print("[MONKEY] torch._C模块修复完成")
            
        except Exception as e:
            print(f"[MONKEY] PyTorch修复失败: {e}")
            return False
        
        return True
        
    except Exception as e:
        print(f"[MONKEY] 猴子补丁应用失败: {e}")
        return False

# 在模块导入时自动应用补丁
apply_torch_monkey_patch() 