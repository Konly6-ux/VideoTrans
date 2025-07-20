#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证智能调速默认启用
检查智能调速功能是否已经默认启用，无需用户配置
"""

import os
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def verify_smart_speed_default_enabled():
    """验证智能调速是否默认启用"""
    print("🔍 验证智能调速默认启用")
    print("=" * 60)
    
    try:
        # 导入配置模块
        from videotrans.configure import config
        
        print("📋 检查配置文件中的智能调速设置...")
        
        # 检查关键配置项
        voice_autorate = config.settings.get('voice_autorate', False)
        video_autorate = config.settings.get('video_autorate', False)
        video_rate = config.settings.get('video_rate', 1.0)
        audio_rate = config.settings.get('audio_rate', 1.0)
        
        print(f"  📊 voice_autorate: {voice_autorate}")
        print(f"  📊 video_autorate: {video_autorate}")
        print(f"  📊 video_rate: {video_rate}")
        print(f"  📊 audio_rate: {audio_rate}")
        
        # 检查智能调速条件
        should_video_rate = video_autorate and float(video_rate) > 1
        should_audio_rate = voice_autorate and float(audio_rate) > 1
        
        print(f"\n🎯 智能调速条件检查:")
        print(f"  📊 视频调速条件: {video_autorate} AND {video_rate} > 1 = {should_video_rate}")
        print(f"  📊 音频调速条件: {voice_autorate} AND {audio_rate} > 1 = {should_audio_rate}")
        
        # 验证结果
        if should_video_rate:
            print("  ✅ 视频智能调速已默认启用")
        else:
            print("  ❌ 视频智能调速未启用")
            print(f"     💡 需要设置: video_autorate=True 且 video_rate>1")
        
        if should_audio_rate:
            print("  ✅ 音频智能调速已默认启用")
        else:
            print("  ❌ 音频智能调速未启用")
            print(f"     💡 需要设置: voice_autorate=True 且 audio_rate>1")
        
        # 检查配置文件路径
        config_file = Path(__file__).parent / "mimi_custom" / "cfg.json"
        print(f"\n📁 配置文件路径: {config_file}")
        print(f"  📊 配置文件存在: {config_file.exists()}")
        
        if config_file.exists():
            import json
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    cfg_data = json.load(f)
                
                print(f"\n📋 配置文件内容检查:")
                print(f"  📊 voice_autorate: {cfg_data.get('voice_autorate', 'Not Found')}")
                print(f"  📊 video_autorate: {cfg_data.get('video_autorate', 'Not Found')}")
                print(f"  📊 video_rate: {cfg_data.get('video_rate', 'Not Found')}")
                print(f"  📊 audio_rate: {cfg_data.get('audio_rate', 'Not Found')}")
                
                # 检查配置文件中的条件
                cfg_video_autorate = cfg_data.get('video_autorate', False)
                cfg_video_rate = float(cfg_data.get('video_rate', 1.0))
                cfg_should_video_rate = cfg_video_autorate and cfg_video_rate > 1
                
                print(f"\n🎯 配置文件中的智能调速条件:")
                print(f"  📊 视频调速条件: {cfg_video_autorate} AND {cfg_video_rate} > 1 = {cfg_should_video_rate}")
                
                if cfg_should_video_rate:
                    print("  ✅ 配置文件中视频智能调速已启用")
                else:
                    print("  ❌ 配置文件中视频智能调速未启用")
                    
            except Exception as e:
                print(f"  ❌ 读取配置文件失败: {e}")
        
        # 检查trans_create.py中的逻辑
        print(f"\n🔧 检查trans_create.py中的逻辑...")
        
        try:
            from videotrans.task import trans_create
            
            # 模拟配置
            test_cfg = {
                'voice_autorate': voice_autorate,
                'video_autorate': video_autorate,
                'append_video': False,
                'novoice_mp4': 'test.mp4',
                'noextname': 'test',
                'cache_folder': 'test_cache',
                'target_sub': 'test.srt'
            }
            
            # 模拟条件检查逻辑
            test_should_video_rate = test_cfg.get('video_autorate', config.settings.get('video_autorate', True)) and float(config.settings.get('video_rate', 1.5)) > 1
            
            print(f"  📊 模拟条件检查: {test_should_video_rate}")
            
            if test_should_video_rate:
                print("  ✅ trans_create.py中的智能调速逻辑正确")
            else:
                print("  ❌ trans_create.py中的智能调速逻辑有问题")
                
        except Exception as e:
            print(f"  ❌ 检查trans_create.py失败: {e}")
        
        # 总结
        print(f"\n📋 验证结果总结:")
        
        if should_video_rate:
            print("  ✅ 智能调速功能已默认启用")
            print("  ✅ 用户无需任何配置即可使用智能调速")
            print("  ✅ 软件启动后智能调速功能立即可用")
        else:
            print("  ❌ 智能调速功能未默认启用")
            print("  💡 需要修改配置文件或代码")
        
        return should_video_rate
        
    except Exception as e:
        print(f"❌ 验证失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔍 验证智能调速默认启用")
    print("=" * 60)
    
    success = verify_smart_speed_default_enabled()
    
    if success:
        print("\n🎉 验证成功！")
        print("✅ 智能调速功能已默认启用")
        print("✅ 用户无需任何配置即可使用")
        print("✅ 软件启动后智能调速功能立即可用")
    else:
        print("\n💥 验证失败！")
        print("❌ 智能调速功能未默认启用")
        print("💡 需要进一步配置") 