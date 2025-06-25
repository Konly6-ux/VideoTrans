#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TTS音色对比测试脚本
"""

import os
import time

def test_voice_quality():
    """测试不同TTS引擎的音色质量"""
    print("🎵 TTS音色质量对比测试")
    print("=" * 50)
    
    test_text = "大家好，这是一个语音质量测试。我们将比较不同TTS引擎的音色效果，包括自然度、清晰度和情感表达能力。"
    
    tts_engines = {
        "Edge-TTS": {
            "voices": ["zh-CN-XiaoxiaoNeural", "zh-CN-YunxiNeural"],
            "quality": "⭐⭐⭐",
            "note": "免费，音质中等"
        },
        "ChatTTS": {
            "voices": ["默认女声", "默认男声"],
            "quality": "⭐⭐⭐⭐⭐",
            "note": "最自然，需本地部署"
        },
        "CosyVoice": {
            "voices": ["中文女", "中文男"],
            "quality": "⭐⭐⭐⭐",
            "note": "质量高，多语言支持"
        },
        "Azure TTS": {
            "voices": ["zh-CN-XiaoxiaoNeural", "zh-CN-XiaoyiNeural"],
            "quality": "⭐⭐⭐⭐",
            "note": "商业级，需要密钥"
        }
    }
    
    print(f"🎭 测试文本: {test_text}")
    print()
    
    for engine, info in tts_engines.items():
        print(f"🔊 {engine}")
        print(f"   质量等级: {info['quality']}")
        print(f"   推荐音色: {', '.join(info['voices'])}")
        print(f"   备注: {info['note']}")
        print()
    
    print("💡 测试建议:")
    print("1. 在VideoTrans中分别选择不同TTS引擎")
    print("2. 使用相同文本生成语音")
    print("3. 对比音色自然度和清晰度")
    print("4. 选择最适合您需求的引擎")

if __name__ == "__main__":
    test_voice_quality()
