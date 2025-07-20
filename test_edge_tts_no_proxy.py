#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
无代理Edge-TTS测试脚本
"""

import asyncio
import edge_tts
import os

async def test_edge_tts_no_proxy():
    """测试无代理Edge-TTS连接"""
    print("🔧 测试无代理Edge-TTS连接...")
    
    # 确保没有代理设置
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy']
    for var in proxy_vars:
        if var in os.environ:
            del os.environ[var]
    
    try:
        # 创建通信对象，明确不使用代理
        communicate = edge_tts.Communicate("zh-CN-XiaoxiaoNeural", "zh-CN")
        
        # 测试文本转语音
        text = "你好，这是一个测试。"
        output_file = "test_output.mp3"
        
        print(f"📝 测试文本: {text}")
        print(f"🎯 输出文件: {output_file}")
        
        # 生成语音
        await communicate.save(output_file)
        
        # 检查文件是否生成
        if os.path.exists(output_file) and os.path.getsize(output_file) > 1000:
            print("✅ Edge-TTS测试成功！")
            print(f"📁 生成文件大小: {os.path.getsize(output_file)} 字节")
            return True
        else:
            print("❌ Edge-TTS测试失败：文件未生成或过小")
            return False
            
    except Exception as e:
        print(f"❌ Edge-TTS测试失败: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_edge_tts_no_proxy())
