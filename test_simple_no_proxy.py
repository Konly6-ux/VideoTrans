#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的无代理Edge TTS测试
"""

import asyncio
import edge_tts

async def test_simple():
    print("测试无代理Edge TTS...")
    
    try:
        # 直接测试，不使用代理
        communicate = edge_tts.Communicate("测试文本", "zh-CN-XiaoxiaoNeural", proxy=None)
        await communicate.save("simple_test.mp3")
        print("✓ 测试成功！")
        return True
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_simple())
