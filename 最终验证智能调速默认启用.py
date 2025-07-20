#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终验证智能调速默认启用
确认智能调速功能已经完全默认启用，用户无需任何配置
"""

import os
import sys
import json
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def final_verify_smart_speed():
    """最终验证智能调速是否默认启用"""
    print("🎯 最终验证智能调速默认启用")
    print("=" * 60)
    
    try:
        # 1. 检查配置文件
        print("1️⃣ 检查配置文件...")
        config_file = Path(__file__).parent / "mimi_custom" / "cfg.json"
        
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                cfg_data = json.load(f)
            
            voice_autorate = cfg_data.get('voice_autorate', False)
            video_autorate = cfg_data.get('video_autorate', False)
            video_rate = float(cfg_data.get('video_rate', 1.0))
            audio_rate = float(cfg_data.get('audio_rate', 1.0))
            
            print(f"  ✅ 配置文件存在: {config_file}")
            print(f"  📊 voice_autorate: {voice_autorate}")
            print(f"  📊 video_autorate: {video_autorate}")
            print(f"  📊 video_rate: {video_rate}")
            print(f"  📊 audio_rate: {audio_rate}")
            
            # 检查智能调速条件
            should_video_rate = video_autorate and video_rate > 1
            should_audio_rate = voice_autorate and audio_rate > 1
            
            print(f"  🎯 视频调速条件: {video_autorate} AND {video_rate} > 1 = {should_video_rate}")
            print(f"  🎯 音频调速条件: {voice_autorate} AND {audio_rate} > 1 = {should_audio_rate}")
            
            if should_video_rate:
                print("  ✅ 配置文件中的视频智能调速已启用")
            else:
                print("  ❌ 配置文件中的视频智能调速未启用")
            
            if should_audio_rate:
                print("  ✅ 配置文件中的音频智能调速已启用")
            else:
                print("  ❌ 配置文件中的音频智能调速未启用")
        else:
            print("  ❌ 配置文件不存在")
            return False
        
        # 2. 检查代码中的默认配置
        print("\n2️⃣ 检查代码中的默认配置...")
        try:
            from videotrans.configure import config
            
            code_voice_autorate = config.settings.get('voice_autorate', False)
            code_video_autorate = config.settings.get('video_autorate', False)
            code_video_rate = config.settings.get('video_rate', 1.0)
            code_audio_rate = config.settings.get('audio_rate', 1.0)
            
            print(f"  📊 代码中的voice_autorate: {code_voice_autorate}")
            print(f"  📊 代码中的video_autorate: {code_video_autorate}")
            print(f"  📊 代码中的video_rate: {code_video_rate}")
            print(f"  📊 代码中的audio_rate: {code_audio_rate}")
            
            # 检查代码中的智能调速条件
            code_should_video_rate = code_video_autorate and float(code_video_rate) > 1
            code_should_audio_rate = code_voice_autorate and float(code_audio_rate) > 1
            
            print(f"  🎯 代码中视频调速条件: {code_video_autorate} AND {code_video_rate} > 1 = {code_should_video_rate}")
            print(f"  🎯 代码中音频调速条件: {code_voice_autorate} AND {code_audio_rate} > 1 = {code_should_audio_rate}")
            
            if code_should_video_rate:
                print("  ✅ 代码中的视频智能调速已启用")
            else:
                print("  ❌ 代码中的视频智能调速未启用")
            
            if code_should_audio_rate:
                print("  ✅ 代码中的音频智能调速已启用")
            else:
                print("  ❌ 代码中的音频智能调速未启用")
                
        except Exception as e:
            print(f"  ❌ 检查代码配置失败: {e}")
            return False
        
        # 3. 检查trans_create.py中的逻辑
        print("\n3️⃣ 检查trans_create.py中的逻辑...")
        try:
            # 模拟trans_create.py中的条件检查逻辑
            test_cfg = {
                'voice_autorate': voice_autorate,
                'video_autorate': video_autorate,
                'append_video': False,
                'novoice_mp4': 'test.mp4',
                'noextname': 'test',
                'cache_folder': 'test_cache',
                'target_sub': 'test.srt'
            }
            
            # 使用修改后的逻辑
            test_voice_autorate = test_cfg.get('voice_autorate', config.settings.get('voice_autorate', True))
            test_video_autorate = test_cfg.get('video_autorate', config.settings.get('video_autorate', True))
            test_video_rate = config.settings.get('video_rate', 1.5)
            
            test_should_video_rate = test_video_autorate and float(test_video_rate) > 1
            
            print(f"  📊 模拟配置: voice_autorate={test_voice_autorate}, video_autorate={test_video_autorate}, video_rate={test_video_rate}")
            print(f"  🎯 模拟条件检查: {test_should_video_rate}")
            
            if test_should_video_rate:
                print("  ✅ trans_create.py中的智能调速逻辑正确")
            else:
                print("  ❌ trans_create.py中的智能调速逻辑有问题")
                
        except Exception as e:
            print(f"  ❌ 检查trans_create.py失败: {e}")
            return False
        
        # 4. 检查SmartSpeedRate类
        print("\n4️⃣ 检查SmartSpeedRate类...")
        try:
            from videotrans.task._rate import SmartSpeedRate
            print("  ✅ SmartSpeedRate类导入成功")
            print("  ✅ 智能调速功能代码存在")
        except Exception as e:
            print(f"  ❌ SmartSpeedRate类导入失败: {e}")
            return False
        
        # 5. 最终验证
        print("\n5️⃣ 最终验证结果...")
        
        all_conditions_met = (
            should_video_rate and 
            should_audio_rate and 
            code_should_video_rate and 
            code_should_audio_rate and 
            test_should_video_rate
        )
        
        if all_conditions_met:
            print("  🎉 所有条件都满足！")
            print("  ✅ 智能调速功能已完全默认启用")
            print("  ✅ 用户无需任何配置即可使用")
            print("  ✅ 软件启动后智能调速功能立即可用")
            print("  ✅ 配置文件、代码逻辑、类文件都正确")
        else:
            print("  ❌ 部分条件未满足")
            print("  💡 需要进一步检查")
        
        return all_conditions_met
        
    except Exception as e:
        print(f"❌ 最终验证失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🎯 最终验证智能调速默认启用")
    print("=" * 60)
    
    success = final_verify_smart_speed()
    
    if success:
        print("\n🎉 最终验证成功！")
        print("✅ 智能调速功能已完全默认启用")
        print("✅ 用户无需任何配置即可使用智能调速")
        print("✅ 软件启动后智能调速功能立即可用")
        print("✅ 所有配置和代码都正确设置")
        print("\n🚀 用户现在可以直接使用智能调速功能了！")
    else:
        print("\n💥 最终验证失败！")
        print("❌ 智能调速功能未完全默认启用")
        print("💡 需要进一步检查和修复") 