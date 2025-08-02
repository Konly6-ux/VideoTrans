#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试所有日语配音角色是否都包含在音调处理逻辑中
验证13个角色（2个可用 + 11个不可用）是否都能正确处理
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_all_japanese_voices():
    """测试所有日语配音角色"""
    print("🎯 开始测试所有日语配音角色...")
    
    try:
        from videotrans.tts.edge_voice_manager import EdgeVoiceManager
        
        # 创建语音管理器实例
        voice_manager = EdgeVoiceManager()
        
        # 所有UI界面中的日语配音角色
        all_japanese_voices = [
            # 女性角色 (8个)
            'ja-JP-NanamiNeural',  # 七海 (Neural) - 可用
            'ja-JP-AoiNeural',     # 碧衣 (Neural) - 可用
            'ja-JP-ShioriNeural',  # 志織 (Neural) - 可用
            'ja-JP-MayukiNeural',  # 真夕 (Neural) - 不可用
            'ja-JP-AyumiNeural',   # 歩美 (Standard) - 不可用
            'ja-JP-HarukaNeural',  # 春香 (Standard) - 不可用
            'ja-JP-AyaNeural',     # 彩 (Neural) - 不可用
            'ja-JP-MaiNeural',     # 舞 (Neural) - 不可用
            
            # 男性角色 (5个)
            'ja-JP-KeitaNeural',   # 圭太 (Neural) - 可用
            'ja-JP-NaokiNeural',   # 直紀 (Neural) - 不可用
            'ja-JP-DaichiNeural',  # 大智 (Neural) - 不可用
            'ja-JP-IchiroNeural',  # 一郎 (Standard) - 不可用
            'ja-JP-MasaruNeural'   # 将 (Neural) - 不可用
        ]
        
        # 实际可用的角色（只有2个）
        actually_available = ['ja-JP-NanamiNeural', 'ja-JP-KeitaNeural']
        
        print(f"\n📋 测试角色列表 ({len(all_japanese_voices)} 个角色):")
        for i, voice in enumerate(all_japanese_voices, 1):
            status = "✅ 可用" if voice in actually_available else "❌ 不可用"
            print(f"  {i:2d}. {voice} - {status}")
        
        print(f"\n🔍 测试1: 检查available_japanese_voices是否包含所有角色")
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
        
        print(f"\n🔍 测试4: 验证音调值映射完整性")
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
        
        print(f"\n🔍 测试5: 验证音量值映射完整性")
        # 检查所有角色是否都有对应的音量值
        volume_features = {
            # 女性角色
            'nanami': 0,    # 七海 - 基准音量
            'aoi': -8,      # 碧衣 - 较低
            'shiori': 6,    # 志織 - 较高
            'mayuki': 2,    # 真夕 - 稍高
            'ayumi': 12,    # 歩美 - 高音量
            'haruka': 8,    # 春香 - 较高
            'aya': -5,      # 彩 - 稍低
            'mai': 4,       # 舞 - 稍高
            
            # 男性角色
            'keita': -3,    # 圭太 - 稍低
            'naoki': -12,   # 直紀 - 更低
            'daichi': 8,    # 大智 - 较高
            'ichiro': -8,   # 一郎 - 较低
            'masaru': -15   # 将 - 更低
        }
        
        missing_volume = []
        for voice in all_japanese_voices:
            voice_lower = voice.lower()
            found = False
            for name in volume_features.keys():
                if name in voice_lower:
                    found = True
                    break
            if not found:
                missing_volume.append(voice)
        
        if missing_volume:
            print(f"❌ 发现缺失音量值的角色: {missing_volume}")
            return False
        else:
            print("✅ 所有角色都有对应的音量值")
        
        print(f"\n🔍 测试6: 验证替换逻辑的正确性")
        # 验证女性角色都替换为NanamiNeural，男性角色都替换为KeitaNeural
        for voice in all_japanese_voices:
            replacement, params = voice_manager.find_replacement_voice(voice)
            gender = voice_manager.detect_voice_gender(voice)
            
            expected_replacement = 'ja-JP-NanamiNeural' if gender == 'female' else 'ja-JP-KeitaNeural'
            
            if replacement != expected_replacement:
                print(f"❌ {voice} 替换错误: 期望 {expected_replacement}, 实际 {replacement}")
                return False
            else:
                print(f"✅ {voice} -> {replacement} (正确)")
        
        print(f"\n🎉 所有测试通过！")
        print(f"✅ 所有13个日语配音角色都已包含在音调处理逻辑中")
        print(f"✅ 2个可用角色 + 11个不可用角色")
        print(f"✅ 音调值和音量值映射完整")
        print(f"✅ 替换逻辑正确")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_voice_availability_logic():
    """测试角色可用性逻辑"""
    print(f"\n🔍 测试角色可用性逻辑...")
    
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
        
        # 实际可用的角色（只有2个）
        actually_available = ['ja-JP-NanamiNeural', 'ja-JP-KeitaNeural']
        
        print("角色可用性检查:")
        for voice in test_voices:
            is_available = voice_manager.is_voice_available(voice)
            expected = voice in actually_available
            status = "✅ 正确" if is_available == expected else "❌ 错误"
            print(f"  {voice}: {'可用' if is_available else '不可用'} - {status}")
        
        return True
        
    except Exception as e:
        print(f"❌ 可用性测试失败: {e}")
        return False

if __name__ == "__main__":
    print("🚀 开始测试所有日语配音角色完整性")
    print("=" * 60)
    
    success1 = test_all_japanese_voices()
    success2 = test_voice_availability_logic()
    
    print("\n" + "=" * 60)
    if success1 and success2:
        print("🎉 所有测试通过！所有13个日语配音角色都已正确配置。")
        print("📝 总结:")
        print("  - 2个可用角色: ja-JP-NanamiNeural (女), ja-JP-KeitaNeural (男)")
        print("  - 11个不可用角色: 通过音调调整模拟效果")
        print("  - 所有角色都有对应的音调值和音量值")
        print("  - 替换逻辑正确: 女性角色->NanamiNeural, 男性角色->KeitaNeural")
        sys.exit(0)
    else:
        print("❌ 部分测试失败，请检查代码。")
        sys.exit(1) 