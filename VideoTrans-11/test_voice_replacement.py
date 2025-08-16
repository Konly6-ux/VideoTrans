#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试角色替换和音调调整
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

def test_voice_replacement():
    """测试角色替换和音调调整"""
    print("🎭 测试角色替换和音调调整")
    print("=" * 60)
    
    try:
        # 创建EdgeVoiceManager实例
        voice_manager = EdgeVoiceManager()
        print("✅ EdgeVoiceManager实例创建成功")
        
        # 测试原角色（不可用）
        original_voice = 'ja-JP-AyumiNeural'
        print(f"\n🎯 测试原角色: {original_voice}")
        
        # 检查角色是否可用
        is_available = voice_manager.is_voice_available(original_voice)
        print(f"   角色可用性: {'✅ 可用' if is_available else '❌ 不可用'}")
        
        # 获取替代角色和调整参数
        replacement_voice, adjustment_params = voice_manager.find_replacement_voice(original_voice)
        print(f"   替代角色: {replacement_voice}")
        print(f"   音调调整: {adjustment_params['pitch']}")
        print(f"   音量调整: {adjustment_params['volume']}")
        print(f"   语速调整: {adjustment_params['rate']}")
        
        # 验证音调计算
        pitch_adjustment = voice_manager._calculate_pitch_adjustment(original_voice, replacement_voice)
        volume_adjustment = voice_manager._calculate_volume_adjustment(original_voice, replacement_voice)
        print(f"   计算音调: {pitch_adjustment}")
        print(f"   计算音量: {volume_adjustment}")
        
        # 测试其他角色
        test_voices = [
            'ja-JP-HarukaNeural',
            'ja-JP-ShioriNeural', 
            'ja-JP-KeitaNeural',
            'ja-JP-DaichiNeural'
        ]
        
        print(f"\n📋 测试其他角色:")
        for voice in test_voices:
            replacement, params = voice_manager.find_replacement_voice(voice)
            print(f"   {voice} -> {replacement}: pitch={params['pitch']}, volume={params['volume']}")
        
        print("\n" + "=" * 60)
        print("✅ 角色替换测试完成")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_voice_replacement() 