#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
深度分析Edge TTS问题的测试脚本
"""

import asyncio
import aiohttp
import ssl
import certifi
import os
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

async def test_edge_tts_deep_analysis():
    """深度分析Edge TTS问题"""
    print("=" * 60)
    print("🔍 深度分析Edge TTS问题")
    print("=" * 60)
    
    # 1. 测试网络连接
    print("1. 测试网络连接...")
    try:
        # 创建SSL上下文
        ssl_context = ssl.create_default_context(cafile=certifi.where())
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        # 创建连接器
        connector = aiohttp.TCPConnector(ssl=ssl_context)
        
        async with aiohttp.ClientSession(connector=connector) as session:
            # 测试语音列表URL
            voice_url = "https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/voices/list?trustedclienttoken=6A5AA1D4EAFF4E9FB37E23D68491D6F4"
            
            print(f"测试URL: {voice_url}")
            async with session.get(voice_url) as response:
                print(f"状态码: {response.status}")
                print(f"响应头: {dict(response.headers)}")
                
                if response.status == 200:
                    data = await response.json()
                    print(f"✓ 语音列表获取成功，包含 {len(data)} 个语音")
                else:
                    print(f"❌ 语音列表获取失败: {response.status}")
                    text = await response.text()
                    print(f"错误信息: {text[:200]}")
                    
    except Exception as e:
        print(f"❌ 网络连接测试失败: {e}")
    
    # 2. 测试不同的User-Agent
    print("\n2. 测试不同的User-Agent...")
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/120.0.0.0",
        "edge-tts/7.2.0",
        None
    ]
    
    for i, ua in enumerate(user_agents):
        try:
            headers = {}
            if ua:
                headers['User-Agent'] = ua
                
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.get(voice_url, headers=headers) as response:
                    print(f"User-Agent {i+1}: {ua or 'None'} -> 状态码: {response.status}")
                    
        except Exception as e:
            print(f"User-Agent {i+1} 测试失败: {e}")
    
    # 3. 测试不同的SSL配置
    print("\n3. 测试不同的SSL配置...")
    ssl_configs = [
        ("默认SSL", ssl.create_default_context(cafile=certifi.where())),
        ("不验证SSL", ssl.create_default_context()),
        ("完全禁用SSL验证", ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT))
    ]
    
    for name, ssl_ctx in ssl_configs:
        try:
            if name == "完全禁用SSL验证":
                ssl_ctx.check_hostname = False
                ssl_ctx.verify_mode = ssl.CERT_NONE
                
            connector = aiohttp.TCPConnector(ssl=ssl_ctx)
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.get(voice_url) as response:
                    print(f"{name}: 状态码 {response.status}")
                    
        except Exception as e:
            print(f"{name} 测试失败: {e}")
    
    # 4. 测试环境变量
    print("\n4. 检查环境变量...")
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'NO_PROXY', 'ALL_PROXY']
    for var in proxy_vars:
        value = os.environ.get(var)
        if value:
            print(f"⚠️  {var}: {value}")
        else:
            print(f"✓ {var}: 未设置")
    
    # 5. 测试edge-tts库的不同版本
    print("\n5. 测试edge-tts库...")
    try:
        import edge_tts
        print(f"edge-tts版本: {edge_tts.__version__}")
        
        # 测试语音列表
        print("测试edge_tts.list_voices()...")
        voices = await edge_tts.list_voices()
        print(f"✓ 获取到 {len(voices)} 个语音")
        
        # 测试Communicate
        print("测试Communicate...")
        communicate = edge_tts.Communicate("测试", "zh-CN-XiaoxiaoNeural")
        print(f"✓ Communicate创建成功")
        
    except Exception as e:
        print(f"❌ edge-tts测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_edge_tts_deep_analysis())
