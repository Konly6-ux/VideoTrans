#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单语音测试脚本
"""

import asyncio
import edge_tts

async def test_voice():
    """测试语音名称"""
    try:
        # 测试日语语音名称
        voice_name = "ja-JP-NanamiNeural"
        print(f"测试语音名称: {voice_name}")
        
        # 尝试创建Communicate对象
        communicate = edge_tts.Communicate("こんにちは", voice_name)
        print("✅ 语音名称有效！")
        
        # 尝试生成音频
        print("正在生成测试音频...")
        await communicate.save("test_audio.mp3")
        print("✅ 音频生成成功！")
        
    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == "__main__":
    print("开始测试...")
    asyncio.run(test_voice())
    print("测试完成！") 