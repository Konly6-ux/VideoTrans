#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版代理清除测试
"""

import os
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_proxy_clear():
    """测试代理清除功能"""
    print("🚀 Edge TTS 代理清除功能测试")
    print("=" * 50)
    
    # 1. 设置测试代理
    test_proxies = {
        'HTTP_PROXY': 'http://test.proxy:8080',
        'HTTPS_PROXY': 'https://test.proxy:8080',
        'http_proxy': 'http://test.proxy:8080',
        'https_proxy': 'https://test.proxy:8080',
        'ALL_PROXY': 'socks5://test.proxy:1080',
        'all_proxy': 'socks5://test.proxy:1080'
    }
    
    print("设置测试代理环境变量...")
    for key, value in test_proxies.items():
        os.environ[key] = value
        print(f"  {key} = {value}")
    
    # 2. 创建EdgeTTS实例（触发代理清除）
    try:
        from videotrans.tts._edgetts import EdgeTTS
        
        print("\n创建EdgeTTS实例...")
        tts = EdgeTTS(
            queue_tts=[{
                'role': 'ja-JP-NanamiNeural',
                'text': 'テスト',
                'filename': 'test_output/test_proxy_clear',
                'rate': '+0%',
                'volume': '+0%',
                'pitch': '+0Hz'
            }]
        )
        
        print("✅ EdgeTTS实例创建成功")
        print(f"  tts.proxies = {tts.proxies}")
        print(f"  tts.shound_del = {getattr(tts, 'shound_del', 'N/A')}")
        
    except Exception as e:
        print(f"❌ 创建EdgeTTS实例失败: {e}")
        return False
    
    # 3. 检查环境变量是否被清除
    print("\n检查环境变量清除结果:")
    proxy_vars = [
        'HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy',
        'ALL_PROXY', 'all_proxy', 'NO_PROXY', 'no_proxy'
    ]
    
    for var in proxy_vars:
        value = os.environ.get(var, '未设置')
        status = "✅ 已清除" if var.startswith('NO_') and value == '*' else "✅ 已删除" if value == '未设置' else f"❌ 仍存在: {value}"
        print(f"  {var} = {value} - {status}")
    
    # 4. 测试安全模式
    try:
        from videotrans.tts._edgetts_safe import EdgeTTSSafe
        
        print("\n创建EdgeTTSSafe实例...")
        safe_tts = EdgeTTSSafe(
            queue_tts=[{
                'role': 'ja-JP-NanamiNeural',
                'text': 'テスト（安全モード）',
                'filename': 'test_output/test_safe_mode',
                'rate': '+0%',
                'volume': '+0%',
                'pitch': '+0Hz'
            }]
        )
        
        print("✅ EdgeTTSSafe实例创建成功")
        print(f"  safe_tts.proxies = {safe_tts.proxies}")
        
    except Exception as e:
        print(f"❌ 创建EdgeTTSSafe实例失败: {e}")
    
    # 5. 清理测试环境
    print("\n清理测试环境...")
    for key in test_proxies.keys():
        if key in os.environ:
            del os.environ[key]
            print(f"  已删除: {key}")
    
    print("\n" + "=" * 50)
    print("✅ 代理清除功能测试完成")
    return True

if __name__ == '__main__':
    test_proxy_clear()
