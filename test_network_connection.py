#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试网络连接的脚本
"""

import asyncio
import aiohttp
import ssl
import certifi

async def test_network_connection():
    """测试网络连接"""
    print("=" * 60)
    print("🔧 测试网络连接")
    print("=" * 60)
    
    # 测试URL
    url = "https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/voices/list?trustedclienttoken=6A5AA1D4EAFF4E9FB37E23D68491D6F4"
    
    try:
        # 创建SSL上下文
        ssl_context = ssl.create_default_context(cafile=certifi.where())
        
        # 创建客户端会话
        connector = aiohttp.TCPConnector(ssl=ssl_context)
        
        async with aiohttp.ClientSession(connector=connector) as session:
            print(f"✓ 正在测试URL: {url}")
            
            async with session.get(url) as resp:
                print(f"✓ 状态码: {resp.status}")
                print(f"✓ 响应头: {dict(resp.headers)}")
                
                if resp.status == 200:
                    content = await resp.text()
                    print(f"✓ 内容长度: {len(content)} 字符")
                    print(f"✓ 连接成功！")
                    return True
                else:
                    print(f"❌ 请求失败，状态码: {resp.status}")
                    return False
                    
    except Exception as e:
        print(f"❌ 连接失败: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_edge_tts_connection():
    """测试Edge TTS连接"""
    print("\n" + "=" * 60)
    print("🔧 测试Edge TTS连接")
    print("=" * 60)
    
    try:
        import edge_tts
        
        # 测试语音列表获取
        print("✓ 正在获取语音列表...")
        voices = await edge_tts.list_voices()
        print(f"✓ 成功获取到 {len(voices)} 个语音")
        
        # 测试音频生成
        print("✓ 正在测试音频生成...")
        communicate = edge_tts.Communicate("测试文本", "zh-CN-XiaoxiaoNeural")
        await communicate.save("test_network.mp3")
        
        print("✓ Edge TTS连接和功能正常！")
        return True
        
    except Exception as e:
        print(f"❌ Edge TTS连接失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    asyncio.run(test_network_connection())
    asyncio.run(test_edge_tts_connection())
