#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速诊断Edge TTS问题
"""

import asyncio
import aiohttp
import os

async def quick_diagnosis():
    print("🔍 快速诊断Edge TTS问题...")
    
    # 1. 检查环境变量
    print("\n1. 检查代理环境变量:")
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'NO_PROXY', 'ALL_PROXY']
    for var in proxy_vars:
        value = os.environ.get(var)
        if value:
            print(f"⚠️  {var}: {value}")
        else:
            print(f"✓ {var}: 未设置")
    
    # 2. 测试语音列表URL
    print("\n2. 测试语音列表URL:")
    voice_url = "https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/voices/list?trustedclienttoken=6A5AA1D4EAFF4E9FB37E23D68491D6F4"
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(voice_url) as response:
                print(f"状态码: {response.status}")
                if response.status == 200:
                    data = await response.json()
                    print(f"✓ 成功获取 {len(data)} 个语音")
                else:
                    text = await response.text()
                    print(f"❌ 失败: {text[:100]}")
    except Exception as e:
        print(f"❌ 连接失败: {e}")
    
    # 3. 测试edge-tts库
    print("\n3. 测试edge-tts库:")
    try:
        import edge_tts
        print(f"版本: {edge_tts.__version__}")
        
        # 测试语音列表
        voices = await edge_tts.list_voices()
        print(f"✓ 获取到 {len(voices)} 个语音")
        
        # 测试Communicate
        communicate = edge_tts.Communicate("测试", "zh-CN-XiaoxiaoNeural")
        print("✓ Communicate创建成功")
        
    except Exception as e:
        print(f"❌ edge-tts测试失败: {e}")

if __name__ == "__main__":
    asyncio.run(quick_diagnosis())
