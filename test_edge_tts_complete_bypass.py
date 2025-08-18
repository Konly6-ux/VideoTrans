#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试完全绕过代理系统的Edge TTS实现
验证是否能成功绕过_set_proxy、tools.set_proxy、Windows注册表等所有代理系统
"""

import os
import sys
import asyncio
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_proxy_bypass():
    """测试代理绕过功能"""
    print("🚀 Edge TTS 完全代理绕过系统测试")
    print("=" * 60)
    
    # 1. 设置测试代理环境
    test_proxies = {
        'HTTP_PROXY': 'http://test.proxy:8080',
        'HTTPS_PROXY': 'https://test.proxy:8080',
        'http_proxy': 'http://test.proxy:8080',
        'https_proxy': 'https://test.proxy:8080',
        'ALL_PROXY': 'socks5://test.proxy:1080',
        'all_proxy': 'socks5://test.proxy:1080',
        'bak_proxy': 'http://backup.proxy:8080'
    }
    
    print("设置测试代理环境变量...")
    for key, value in test_proxies.items():
        os.environ[key] = value
        print(f"  {key} = {value}")
    
    # 2. 创建EdgeTTS实例（触发代理绕过）
    try:
        from videotrans.tts._edgetts import EdgeTTS
        
        print("\n创建EdgeTTS实例...")
        tts = EdgeTTS(
            queue_tts=[{
                'role': 'ja-JP-NanamiNeural',
                'text': 'テスト音声（完全无代理）',
                'filename': 'test_output/test_complete_bypass',
                'rate': '+0%',
                'volume': '+0%',
                'pitch': '+0Hz'
            }]
        )
        
        print("✅ EdgeTTS实例创建成功")
        print(f"  tts.proxies = {tts.proxies}")
        print(f"  tts.shound_del = {getattr(tts, 'shound_del', 'N/A')}")
        
        # 检查_set_proxy方法是否被替换
        if hasattr(tts, '_original_set_proxy'):
            print("✅ _set_proxy方法已被成功替换")
        else:
            print("❌ _set_proxy方法未被替换")
        
        return tts
        
    except Exception as e:
        print(f"❌ 创建EdgeTTS实例失败: {e}")
        return None
    
    # 3. 检查环境变量是否被清除
    print("\n检查环境变量清除结果:")
    proxy_vars = [
        'HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy',
        'ALL_PROXY', 'all_proxy', 'bak_proxy'
    ]
    
    for var in proxy_vars:
        value = os.environ.get(var, '未设置')
        status = "✅ 已清除" if value == '未设置' else f"❌ 仍存在: {value}"
        print(f"  {var} = {value} - {status}")
    
    # 4. 检查NO_PROXY设置
    no_proxy_vars = ['NO_PROXY', 'no_proxy']
    for var in no_proxy_vars:
        value = os.environ.get(var, '未设置')
        status = "✅ 已设置" if value == '*' else f"❌ 未正确设置: {value}"
        print(f"  {var} = {value} - {status}")

def test_tts_execution():
    """测试TTS执行"""
    print("\n=== TTS执行测试 ===")
    
    try:
        # 模拟应用环境
        from videotrans.configure import config
        config.current_status = 'ing'
        config.box_tts = 'ing'
        
        # 创建测试目录
        test_dir = Path('test_output')
        test_dir.mkdir(exist_ok=True)
        
        # 创建测试队列
        queue = [{
            'role': 'ja-JP-NanamiNeural',
            'text': 'テスト音声（执行测试）',
            'filename': 'test_output/test_execution',
            'tts_type': 0,  # EDGE_TTS
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0Hz',
        }]
        
        print("开始TTS执行测试...")
        
        # 调用应用TTS
        from videotrans.tts.__init__ import run
        run(queue_tts=queue, language='ja', inst=None, uuid='test_execution', play=False, is_test=False)
        
        # 检查输出文件
        mp3_file = "test_output/test_execution.mp3"
        wav_file = "test_output/test_execution.wav"
        
        if Path(mp3_file).exists() and Path(mp3_file).stat().st_size > 100:
            print(f"✅ TTS执行测试成功: {mp3_file}")
            if Path(wav_file).exists():
                print(f"✅ WAV转换成功: {wav_file}")
            return True
        else:
            print("❌ TTS执行测试失败: 文件无效")
            return False
            
    except Exception as e:
        print(f"❌ TTS执行测试失败: {e}")
        return False

def test_proxy_interception():
    """测试代理拦截功能"""
    print("\n=== 代理拦截测试 ===")
    
    try:
        from videotrans.tts._edgetts import EdgeTTS
        
        tts = EdgeTTS(
            queue_tts=[{
                'role': 'ja-JP-NanamiNeural',
                'text': 'テスト',
                'filename': 'test_output/test_intercept',
                'rate': '+0%',
                'volume': '+0%',
                'pitch': '+0Hz'
            }]
        )
        
        # 测试_set_proxy方法是否被拦截
        result = tts._set_proxy(type='set')
        if result is None:
            print("✅ 代理设置请求被成功拦截")
        else:
            print(f"❌ 代理设置请求未被拦截: {result}")
        
        # 测试_set_proxy方法是否被拦截
        result = tts._set_proxy(type='del')
        if result is None:
            print("✅ 代理删除请求被成功拦截")
        else:
            print(f"❌ 代理删除请求未被拦截: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ 代理拦截测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 Edge TTS 完全代理绕过系统测试")
    print("=" * 60)
    
    # 1. 测试代理绕过
    tts = test_proxy_bypass()
    
    # 2. 测试代理拦截
    if tts:
        test_proxy_interception()
    
    # 3. 测试TTS执行
    test_tts_execution()
    
    # 4. 清理测试环境
    print("\n清理测试环境...")
    test_proxies = [
        'HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy',
        'ALL_PROXY', 'all_proxy', 'bak_proxy'
    ]
    for key in test_proxies:
        if key in os.environ:
            del os.environ[key]
            print(f"  已删除: {key}")
    
    print("\n" + "=" * 60)
    print("✅ 完全代理绕过系统测试完成")

if __name__ == '__main__':
    main()
