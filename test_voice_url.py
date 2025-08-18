#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Edge TTS语音列表URL的脚本
"""

import asyncio
import aiohttp

async def test_voice_url():
    """测试语音列表URL"""
    print("=" * 60)
    print("🔧 测试Edge TTS语音列表URL")
    print("=" * 60)
    
    url = "https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/voices/list?trustedclienttoken=6A5AA1D4EAFF4E9FB37E23D68491D6F4"
    
    try:
        async with aiohttp.ClientSession() as session:
            print(f"✓ 正在测试URL: {url}")
            
            async with session.get(url) as resp:
                print(f"✓ 状态码: {resp.status}")
                print(f"✓ 响应头: {dict(resp.headers)}")
                
                if resp.status == 200:
                    content = await resp.text()
                    print(f"✓ 内容长度: {len(content)} 字符")
                    print(f"✓ 内容预览: {content[:200]}...")
                    
                    # 尝试解析JSON
                    try:
                        import json
                        data = json.loads(content)
                        print(f"✓ JSON解析成功，包含 {len(data)} 个语音")
                        
                        if data:
                            print("前3个语音:")
                            for i, voice in enumerate(data[:3]):
                                print(f"  - {voice.get('ShortName', 'Unknown')}: {voice.get('FriendlyName', 'Unknown')}")
                    except json.JSONDecodeError as e:
                        print(f"❌ JSON解析失败: {e}")
                        print(f"内容: {content}")
                else:
                    print(f"❌ 请求失败，状态码: {resp.status}")
                    error_content = await resp.text()
                    print(f"错误内容: {error_content}")
                    
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    asyncio.run(test_voice_url())
