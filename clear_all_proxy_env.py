#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
强制清除所有代理环境变量
"""

import os
import sys

def clear_all_proxy():
    """清除所有代理环境变量"""
    print("🧹 强制清除所有代理环境变量...")
    
    proxy_vars = [
        'HTTP_PROXY', 'HTTPS_PROXY', 'NO_PROXY', 'ALL_PROXY',
        'http_proxy', 'https_proxy', 'no_proxy', 'all_proxy'
    ]
    
    cleared_count = 0
    for var in proxy_vars:
        if var in os.environ:
            old_value = os.environ[var]
            del os.environ[var]
            print(f"🗑️  已清除 {var}: {old_value}")
            cleared_count += 1
        else:
            print(f"✓ {var}: 未设置")
    
    print(f"\n📊 清除结果: 清除了 {cleared_count} 个代理环境变量")
    
    # 验证清除结果
    print("\n🔍 验证清除结果:")
    for var in proxy_vars:
        if var in os.environ:
            print(f"⚠️  {var}: {os.environ[var]} (仍然存在)")
        else:
            print(f"✓ {var}: 已清除")
    
    return cleared_count

if __name__ == "__main__":
    clear_all_proxy()
