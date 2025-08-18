#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试核弹级代理清除的Edge TTS实现
确保绝对不使用任何代理设置
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_proxy_environment():
    """测试代理环境变量"""
    print("=== 代理环境变量测试 ===")
    
    # 设置一些测试代理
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
    
    print("\n当前环境变量:")
    for key in test_proxies.keys():
        value = os.environ.get(key, '未设置')
        print(f"  {key} = {value}")
    
    return test_proxies

def test_edge_tts_proxy_clear():
    """测试Edge TTS的代理清除功能"""
    print("\n=== Edge TTS 代理清除测试 ===")
    
    try:
        from videotrans.tts._edgetts import EdgeTTS
        
        # 创建EdgeTTS实例（这会触发代理清除）
        print("创建EdgeTTS实例...")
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
        
        print("EdgeTTS实例创建成功")
        
        # 检查代理设置
        print(f"  tts.proxies = {tts.proxies}")
        print(f"  tts.shound_del = {getattr(tts, 'shound_del', 'N/A')}")
        
        return tts
        
    except Exception as e:
        print(f"创建EdgeTTS实例失败: {e}")
        return None

def test_environment_after_clear():
    """测试清除后的环境"""
    print("\n=== 清除后的环境检查 ===")
    
    proxy_vars = [
        'HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy',
        'ALL_PROXY', 'all_proxy', 'NO_PROXY', 'no_proxy'
    ]
    
    for var in proxy_vars:
        value = os.environ.get(var, '未设置')
        print(f"  {var} = {value}")

def test_safe_mode():
    """测试安全模式"""
    print("\n=== Edge TTS 安全模式测试 ===")
    
    try:
        from videotrans.tts._edgetts_safe import EdgeTTSSafe
        
        # 创建安全模式实例
        print("创建EdgeTTSSafe实例...")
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
        
        print("EdgeTTSSafe实例创建成功")
        print(f"  safe_tts.proxies = {safe_tts.proxies}")
        
        return safe_tts
        
    except Exception as e:
        print(f"创建EdgeTTSSafe实例失败: {e}")
        return None

async def test_tts_execution(tts, mode_name):
    """测试TTS执行"""
    print(f"\n=== {mode_name} TTS执行测试 ===")
    
    try:
        # 模拟执行环境
        from videotrans.configure import config
        config.current_status = 'ing'
        config.box_tts = 'ing'
        
        # 创建测试目录
        test_dir = Path('test_output')
        test_dir.mkdir(exist_ok=True)
        
        print(f"开始执行{mode_name}...")
        
        # 执行TTS（这会触发实际的代理清除和TTS调用）
        tts.run()
        
        print(f"{mode_name}执行完成")
        return True
        
    except Exception as e:
        print(f"{mode_name}执行失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 Edge TTS 核弹级代理清除测试")
    print("=" * 50)
    
    # 1. 测试代理环境设置
    test_proxies = test_proxy_environment()
    
    # 2. 测试Edge TTS代理清除
    tts = test_edge_tts_proxy_clear()
    
    # 3. 检查清除后的环境
    test_environment_after_clear()
    
    # 4. 测试安全模式
    safe_tts = test_safe_mode()
    
    # 5. 测试TTS执行
    if tts:
        asyncio.run(test_tts_execution(tts, "标准Edge TTS"))
    
    if safe_tts:
        asyncio.run(test_tts_execution(safe_tts, "安全模式Edge TTS"))
    
    print("\n" + "=" * 50)
    print("✅ 测试完成")
    
    # 清理测试代理
    print("\n清理测试代理环境变量...")
    for key in test_proxies.keys():
        if key in os.environ:
            del os.environ[key]
            print(f"  已删除: {key}")

if __name__ == '__main__':
    main()
