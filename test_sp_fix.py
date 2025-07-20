#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试sp.py修复的脚本
"""

import sys
import os

def test_sp_voices():
    """测试sp.py中的语音列表"""
    print("🔍 测试sp.py中的语音列表...")
    
    try:
        # 导入sp模块
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from sp import ModelManager
        
        model_manager = ModelManager()
        edge_voices = model_manager.get_edge_voices()
        
        print("📋 获取到的Edge-TTS语音列表:")
        for lang, voices in edge_voices.items():
            print(f"  {lang}: {len(voices)} 个语音")
            # 显示前3个语音作为示例
            for i, voice in enumerate(voices[:3]):
                print(f"    {i+1}. {voice}")
            if len(voices) > 3:
                print(f"    ... 还有 {len(voices)-3} 个语音")
        
        # 检查是否包含原始API名称
        test_voice = "ja-JP-NanamiNeural"
        found = False
        for lang, voices in edge_voices.items():
            if test_voice in voices:
                found = True
                print(f"✅ 找到测试语音 {test_voice} 在 {lang} 语言中")
                break
        
        if not found:
            print(f"❌ 未找到测试语音 {test_voice}")
        
        # 检查是否还有自定义格式的语音名称
        custom_formats = []
        for lang, voices in edge_voices.items():
            for voice in voices:
                if "(" in voice and ")" in voice:  # 检查是否包含括号格式
                    custom_formats.append(voice)
        
        if custom_formats:
            print(f"⚠️ 发现自定义格式的语音名称: {custom_formats[:3]}")
        else:
            print("✅ 所有语音名称都使用原始API格式")
        
    except Exception as e:
        print(f"❌ 测试sp.py失败: {e}")

if __name__ == "__main__":
    print("🚀 开始测试sp.py修复...")
    test_sp_voices()
    print("✅ 测试完成！") 