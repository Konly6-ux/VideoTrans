#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Edge Voice Manager的配音角色替换逻辑
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_edge_voice_manager():
    """测试Edge Voice Manager的所有功能"""
    try:
        from videotrans.tts.edge_voice_manager import edge_voice_manager
        
        print("🧪 开始测试Edge Voice Manager...")
        
        # 测试1: 检查日语角色可用性
        print("\n📋 测试1: 检查日语角色可用性")
        japanese_voices = [
            'ja-JP-NanamiNeural',      # 七海 (Neural)
            'ja-JP-AoiNeural',         # 碧衣 (Neural)
            'ja-JP-ShioriNeural',      # 志織 (Neural)
            'ja-JP-MayukiNeural',      # 真夕 (Neural)
            'ja-JP-AyumiNeural',       # 歩美 (Standard)
            'ja-JP-HarukaNeural',      # 春香 (Standard)
            'ja-JP-AyaNeural',         # 彩 (Neural)
            'ja-JP-MaiNeural',         # 舞 (Neural)
            'ja-JP-KeitaNeural',       # 圭太 (Neural)
            'ja-JP-NaokiNeural',       # 直紀 (Neural)
            'ja-JP-DaichiNeural',      # 大智 (Neural)
            'ja-JP-IchiroNeural',      # 一郎 (Standard)
            'ja-JP-MasaruNeural'       # 将 (Neural)
        ]
        
        for voice in japanese_voices:
            is_available = edge_voice_manager.is_voice_available(voice)
            print(f"  {voice}: {'✅ 可用' if is_available else '❌ 不可用'}")
        
        # 测试2: 检查性别检测
        print("\n👥 测试2: 检查性别检测")
        for voice in japanese_voices:
            gender = edge_voice_manager.detect_voice_gender(voice)
            print(f"  {voice}: {gender}")
        
        # 测试3: 测试角色替换逻辑
        print("\n🔄 测试3: 测试角色替换逻辑")
        test_cases = [
            ('ja-JP-AoiNeural', 'female'),      # 女性角色
            ('ja-JP-KeitaNeural', 'male'),      # 男性角色
            ('ja-JP-ShioriNeural', 'female'),   # 女性角色
            ('ja-JP-NaokiNeural', 'male'),      # 男性角色
        ]
        
        for original_voice, target_gender in test_cases:
            replacement_voice, adjustment_params = edge_voice_manager.find_replacement_voice(original_voice, target_gender)
            print(f"  原角色: {original_voice}")
            print(f"  替换为: {replacement_voice}")
            print(f"  调整参数: {adjustment_params}")
            print()
        
        # 测试4: 测试音调调整计算
        print("\n🎵 测试4: 测试音调调整计算")
        test_pitch_cases = [
            ('ja-JP-AoiNeural', 'ja-JP-NanamiNeural'),      # 碧衣 -> 七海
            ('ja-JP-ShioriNeural', 'ja-JP-NanamiNeural'),   # 志織 -> 七海
            ('ja-JP-KeitaNeural', 'ja-JP-NanamiNeural'),    # 圭太 -> 七海
        ]
        
        for original, replacement in test_pitch_cases:
            pitch_adj = edge_voice_manager._calculate_pitch_adjustment(original, replacement)
            volume_adj = edge_voice_manager._calculate_volume_adjustment(original, replacement)
            print(f"  {original} -> {replacement}")
            print(f"    音调调整: {pitch_adj}")
            print(f"    音量调整: {volume_adj}")
            print()
        
        # 测试5: 测试角色验证和修复
        print("\n🔧 测试5: 测试角色验证和修复")
        test_validate_cases = [
            'ja-JP-AoiNeural',
            'ja-JP-KeitaNeural',
            'ja-JP-ShioriNeural',
            'ja-JP-NaokiNeural',
        ]
        
        for voice in test_validate_cases:
            validated_voice, was_replaced = edge_voice_manager.validate_and_repair_voice(voice)
            status = "替换" if was_replaced else "保持"
            print(f"  {voice} -> {validated_voice} ({status})")
        
        print("\n✅ 所有测试完成！")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_edge_voice_manager() 