#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 授权验证模块
"""

try:
    from .license_manager import LicenseManager
    from .license_dialog import show_license_dialog
    LICENSE_AVAILABLE = True
except ImportError as e:
    print(f"授权模块导入失败: {e}")
    LICENSE_AVAILABLE = False
    
    # 创建占位符类，避免程序崩溃
    class LicenseManager:
        def verify_license(self, *args, **kwargs):
            return True, "授权模块未安装", 999
        
        def check_update(self):
            return {'has_update': False, 'error': '更新模块未安装'}
    
    def show_license_dialog(*args, **kwargs):
        return True

__all__ = ['LicenseManager', 'show_license_dialog', 'LICENSE_AVAILABLE'] 