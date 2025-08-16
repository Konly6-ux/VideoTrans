#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试音调调整功能
"""

import sys
import os
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

# 导入必要的模块
from videotrans.tts.edge_voice_manager import EdgeVoiceManager

def test_pitch_adjustment():
    """测试音调调整功能"""
    print("🎵 测试音调调整功能")
    print("=" * 50)
    
    try:
        # 创建EdgeVoiceManager实例
        print("正在创建EdgeVoiceManager实例...")
        voice_manager = EdgeVoiceManager()
        print("✅ EdgeVoiceManager实例创建成功")
    except Exception as e:
        print(f"❌ 创建EdgeVoiceManager实例失败: {e}")
        return
    
    # 测试用例
    test_cases = [
        # 原角色 -> 替换角色
        ('ja-JP-AyumiNeural', 'ja-JP-NanamiNeural'),
        ('ja-JP-HarukaNeural', 'ja-JP-AoiNeural'),
        ('ja-JP-ShioriNeural', 'ja-JP-NanamiNeural'),
        ('ja-JP-KeitaNeural', 'ja-JP-NaokiNeural'),
        ('ja-JP-DaichiNeural', 'ja-JP-KeitaNeural'),
    ]
    
    for original_voice, replacement_voice in test_cases:
        print(f"\n📝 测试: {original_voice} -> {replacement_voice}")
        
        # 计算音调调整
        pitch_adjustment = voice_manager._calculate_pitch_adjustment(original_voice, replacement_voice)
        volume_adjustment = voice_manager._calculate_volume_adjustment(original_voice, replacement_voice)
        
        print(f"  音调调整: {pitch_adjustment}")
        print(f"  音量调整: {volume_adjustment}")
        
        # 测试角色替换逻辑
        actual_replacement, adjustment_params = voice_manager.find_replacement_voice(original_voice)
        print(f"  实际替换: {original_voice} -> {actual_replacement}")
        print(f"  调整参数: {adjustment_params}")
    
    print("\n" + "=" * 50)
    print("✅ 音调调整测试完成")

if __name__ == "__main__":
    test_pitch_adjustment() 