#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import ssl
import urllib.request

def apply_whisper_ssl_patch():
    """应用whisper SSL补丁"""
    print("🔧 应用Whisper SSL补丁...")
    
    # 创建不验证SSL证书的上下文
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    # 保存原始的urlopen函数
    original_urlopen = urllib.request.urlopen
    
    # 创建新的urlopen函数
    def patched_urlopen(url, *args, **kwargs):
        # 如果kwargs中已经有context，使用它，否则使用我们的SSL上下文
        if 'context' not in kwargs:
            kwargs['context'] = ssl_context
        return original_urlopen(url, *args, **kwargs)
    
    # 替换urllib.request.urlopen
    urllib.request.urlopen = patched_urlopen
    
    print("✅ Whisper SSL补丁已应用")

# 自动应用补丁
if __name__ == "__main__":
    apply_whisper_ssl_patch()
