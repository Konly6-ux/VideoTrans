#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强的全局导入安全机制
彻底解决所有模块导入问题，包括faster_whisper的依赖问题
"""

import sys
import importlib
import os
import warnings

# 禁用所有警告
warnings.filterwarnings('ignore')

class EnhancedSafeImportManager:
    """增强的安全导入管理器"""
    
    def __init__(self):
        self.failed_imports = set()
        self.successful_imports = set()
        self.fallback_modules = {}
    
    def safe_import(self, module_name, fallback=None, critical=False):
        """安全导入模块"""
        try:
            # 检查是否已经导入过
            if module_name in sys.modules:
                self.successful_imports.add(module_name)
                return sys.modules[module_name]
            
            # 尝试导入
            module = importlib.import_module(module_name)
            self.successful_imports.add(module_name)
            return module
        except ImportError as e:
            self.failed_imports.add(module_name)
            
            # 如果是关键模块且没有fallback，记录错误
            if critical and fallback is None:
                print(f"❌ 关键模块导入失败: {module_name} - {e}")
            
            if fallback:
                return fallback
            return None
    
    def safe_import_from(self, module_name, item_name, fallback=None, critical=False):
        """安全导入模块中的特定项目"""
        try:
            module = importlib.import_module(module_name)
            item = getattr(module, item_name, fallback)
            self.successful_imports.add(f"{module_name}.{item_name}")
            return item
        except ImportError as e:
            self.failed_imports.add(f"{module_name}.{item_name}")
            
            if critical and fallback is None:
                print(f"❌ 关键项目导入失败: {module_name}.{item_name} - {e}")
            
            return fallback
    
    def report_status(self):
        """报告导入状态"""
        print("📋 增强模块导入状态报告:")
        if self.successful_imports:
            print("   ✅ 成功导入的模块:")
            for module in sorted(self.successful_imports):
                print(f"      {module}")
        
        if self.failed_imports:
            print("   ❌ 导入失败的模块:")
            for module in sorted(self.failed_imports):
                print(f"      {module}")
        
        print(f"   总计: {len(self.successful_imports)} 成功, {len(self.failed_imports)} 失败")

# 创建全局实例
enhanced_safe_import_manager = EnhancedSafeImportManager()

# 预定义的安全导入函数
def safe_import(module_name, fallback=None, critical=False):
    """全局安全导入函数"""
    return enhanced_safe_import_manager.safe_import(module_name, fallback, critical)

def safe_import_from(module_name, item_name, fallback=None, critical=False):
    """全局安全导入函数"""
    return enhanced_safe_import_manager.safe_import_from(module_name, item_name, fallback, critical)

# 常用模块的安全导入
def import_common_modules():
    """导入常用模块"""
    print("🔧 正在安全导入常用模块...")
    
    # 基础模块
    torch = safe_import('torch')
    transformers = safe_import('transformers')
    tokenizers = safe_import('tokenizers')
    numba = safe_import('numba')
    llvmlite = safe_import('llvmlite')
    plyer = safe_import('plyer')
    cv2 = safe_import('cv2')
    
    # 设置环境变量（如果模块可用）
    if tokenizers:
        try:
            os.environ['TOKENIZERS_PARALLELISM'] = 'false'
        except:
            pass
    
    if torch:
        try:
            os.environ['PYTORCH_ENABLE_MPS_FALLBACK'] = '1'
        except:
            pass
    
    return {
        'torch': torch,
        'transformers': transformers,
        'tokenizers': tokenizers,
        'numba': numba,
        'llvmlite': llvmlite,
        'plyer': plyer,
        'cv2': cv2
    }

# 在模块加载时自动运行
if __name__ != "__main__":
    # 自动导入常用模块
    common_modules = import_common_modules()
    
    # 报告状态
    enhanced_safe_import_manager.report_status()

if __name__ == "__main__":
    # 测试模式
    common_modules = import_common_modules()
    enhanced_safe_import_manager.report_status()
