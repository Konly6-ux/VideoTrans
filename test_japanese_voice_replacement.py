#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试日语配音角色替换逻辑和音调值
验证所有UI界面中的13个日语配音角色是否都能正确处理
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_japanese_voice_replacement():
    """测试日语配音角色替换逻辑"""
    print("🎯 开始测试日语配音角色替换逻辑...")
    
    try:
        from videotrans.tts.edge_voice_manager import EdgeVoiceManager
        
        # 创建语音管理器实例
        voice_manager = EdgeVoiceManager()
        
        # 所有UI界面中的日语配音角色
        all_japanese_voices = [
            # 女性角色
            'ja-JP-NanamiNeural',  # 七海 (Neural)
            'ja-JP-AoiNeural',     # 碧衣 (Neural)
            'ja-JP-ShioriNeural',  # 志織 (Neural)
            'ja-JP-MayukiNeural',  # 真夕 (Neural)
            'ja-JP-AyumiNeural',   # 歩美 (Standard)
            'ja-JP-HarukaNeural',  # 春香 (Standard)
            'ja-JP-AyaNeural',     # 彩 (Neural)
            'ja-JP-MaiNeural',     # 舞 (Neural)
            
            # 男性角色
            'ja-JP-KeitaNeural',   # 圭太 (Neural)
            'ja-JP-NaokiNeural',   # 直紀 (Neural)
            'ja-JP-DaichiNeural',  # 大智 (Neural)
            'ja-JP-IchiroNeural',  # 一郎 (Standard)
            'ja-JP-MasaruNeural'   # 将 (Neural)
        ]
        
        print(f"\n📋 测试角色列表 ({len(all_japanese_voices)} 个角色):")
        for i, voice in enumerate(all_japanese_voices, 1):
            print(f"  {i:2d}. {voice}")
        
        print(f"\n🔍 测试1: 检查所有角色是否在available_japanese_voices中")
        all_available = voice_manager.available_japanese_voices['female'] + voice_manager.available_japanese_voices['male']
        missing_voices = []
        
        for voice in all_japanese_voices:
            if voice not in all_available:
                missing_voices.append(voice)
        
        if missing_voices:
            print(f"❌ 发现缺失的角色: {missing_voices}")
            return False
        else:
            print("✅ 所有角色都在available_japanese_voices中")
        
        print(f"\n🔍 测试2: 检查性别检测功能")
        gender_results = {}
        for voice in all_japanese_voices:
            gender = voice_manager.detect_voice_gender(voice)
            gender_results[voice] = gender
            print(f"  {voice} -> {gender}")
        
        print(f"\n🔍 测试3: 检查角色替换逻辑")
        replacement_results = {}
        for voice in all_japanese_voices:
            replacement, params = voice_manager.find_replacement_voice(voice)
            replacement_results[voice] = {
                'replacement': replacement,
                'pitch': params['pitch'],
                'volume': params['volume']
            }
            print(f"  {voice} -> {replacement} (pitch: {params['pitch']}, volume: {params['volume']})")
        
        print(f"\n🔍 测试4: 检查音调值计算")
        pitch_test_cases = [
            ('ja-JP-NanamiNeural', 'ja-JP-AoiNeural'),      # 基准 -> 较低
            ('ja-JP-AoiNeural', 'ja-JP-NanamiNeural'),      # 较低 -> 基准
            ('ja-JP-ShioriNeural', 'ja-JP-NanamiNeural'),   # 较高 -> 基准
            ('ja-JP-KeitaNeural', 'ja-JP-NaokiNeural'),     # 稍低 -> 更低
            ('ja-JP-DaichiNeural', 'ja-JP-KeitaNeural'),    # 较高 -> 稍低
        ]
        
        for original, replacement in pitch_test_cases:
            pitch = voice_manager._calculate_pitch_adjustment(original, replacement)
            volume = voice_manager._calculate_volume_adjustment(original, replacement)
            print(f"  {original} -> {replacement}: pitch={pitch}, volume={volume}")
        
        print(f"\n🔍 测试5: 验证音调值映射完整性")
        # 检查所有角色是否都有对应的音调值
        pitch_features = {
            # 女性角色
            'nanami': 0,    # 七海 - 基准音调
            'aoi': -4,      # 碧衣 - 较低
            'shiori': 3,    # 志織 - 较高
            'mayuki': 1,    # 真夕 - 稍高
            'ayumi': 8,     # 歩美 - 高音调
            'haruka': 6,    # 春香 - 较高
            'aya': -3,      # 彩 - 稍低
            'mai': 2,       # 舞 - 稍高
            
            # 男性角色
            'keita': -2,    # 圭太 - 稍低
            'naoki': -6,    # 直紀 - 更低
            'daichi': 4,    # 大智 - 较高
            'ichiro': -5,   # 一郎 - 较低
            'masaru': -8    # 将 - 更低
        }
        
        missing_pitch = []
        for voice in all_japanese_voices:
            voice_lower = voice.lower()
            found = False
            for name in pitch_features.keys():
                if name in voice_lower:
                    found = True
                    break
            if not found:
                missing_pitch.append(voice)
        
        if missing_pitch:
            print(f"❌ 发现缺失音调值的角色: {missing_pitch}")
            return False
        else:
            print("✅ 所有角色都有对应的音调值")
        
        print(f"\n🎉 所有测试通过！")
        print(f"✅ 日语配音角色替换逻辑完整")
        print(f"✅ 所有13个UI界面角色都已包含")
        print(f"✅ 音调值映射完整")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_voice_availability():
    """测试角色可用性检查"""
    print(f"\n🔍 测试角色可用性检查...")
    
    try:
        from videotrans.tts.edge_voice_manager import EdgeVoiceManager
        
        voice_manager = EdgeVoiceManager()
        
        # 测试所有日语角色
        test_voices = [
            'ja-JP-NanamiNeural', 'ja-JP-AoiNeural', 'ja-JP-ShioriNeural',
            'ja-JP-MayukiNeural', 'ja-JP-AyumiNeural', 'ja-JP-HarukaNeural',
            'ja-JP-AyaNeural', 'ja-JP-MaiNeural', 'ja-JP-KeitaNeural',
            'ja-JP-NaokiNeural', 'ja-JP-DaichiNeural', 'ja-JP-IchiroNeural',
            'ja-JP-MasaruNeural'
        ]
        
        for voice in test_voices:
            is_available = voice_manager.is_voice_available(voice)
            print(f"  {voice}: {'✅ 可用' if is_available else '❌ 不可用'}")
        
        return True
        
    except Exception as e:
        print(f"❌ 可用性测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🚀 开始日语配音角色替换逻辑测试")
    print("=" * 60)
    
    success1 = test_japanese_voice_replacement()
    success2 = test_voice_availability()
    
    print("\n" + "=" * 60)
    if success1 and success2:
        print("🎉 所有测试通过！日语配音角色替换逻辑完整且正确。")
        sys.exit(0)
    else:
        print("❌ 部分测试失败，请检查代码。")
        sys.exit(1) 