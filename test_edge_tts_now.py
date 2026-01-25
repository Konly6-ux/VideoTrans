#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试 Edge TTS 是否可用"""

import asyncio
import os

async def test_edge_tts():
    try:
        import edge_tts
        print(f"[INFO] Edge TTS 版本: {edge_tts.__version__}")
        
        # 清除代理
        for k in ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY', 'all_proxy']:
            os.environ.pop(k, None)
        os.environ['NO_PROXY'] = '*'
        
        # 测试中文语音
        print("[INFO] 测试中文语音 (zh-CN-XiaoxiaoNeural)...")
        communicate = edge_tts.Communicate("你好，这是一个测试", voice="zh-CN-XiaoxiaoNeural")
        await communicate.save("test_edge_cn.mp3")
        
        if os.path.exists("test_edge_cn.mp3") and os.path.getsize("test_edge_cn.mp3") > 100:
            print("[OK] 中文语音测试成功！")
            file_size = os.path.getsize("test_edge_cn.mp3")
            print(f"[INFO] 文件大小: {file_size} bytes")
        else:
            print("[ERROR] 中文语音测试失败")
            return False
        
        # 测试英文语音
        print("[INFO] 测试英文语音 (en-US-AriaNeural)...")
        communicate = edge_tts.Communicate("Hello, this is a test", voice="en-US-AriaNeural")
        await communicate.save("test_edge_en.mp3")
        
        if os.path.exists("test_edge_en.mp3") and os.path.getsize("test_edge_en.mp3") > 100:
            print("[OK] 英文语音测试成功！")
            file_size = os.path.getsize("test_edge_en.mp3")
            print(f"[INFO] 文件大小: {file_size} bytes")
        else:
            print("[ERROR] 英文语音测试失败")
            return False
        
        print("\n" + "=" * 50)
        print("[SUCCESS] Edge TTS 完全可用！")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"[ERROR] Edge TTS 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    result = asyncio.run(test_edge_tts())
    if not result:
        print("\n[TIP] 如果测试失败，请运行: pip install edge-tts==6.1.19 --force-reinstall")
