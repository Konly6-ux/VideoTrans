#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试TTS音频文件状态
"""

import os
import sys
from pathlib import Path

def test_tts_audio_files():
    """测试TTS音频文件状态"""
    print("🔍 测试TTS音频文件状态...")
    print("=" * 60)
    
    try:
        # 导入必要模块
        from videotrans.configure import config
        from videotrans.task.trans_create import TransCreate
        from videotrans.util import tools
        
        # 创建测试配置
        test_config = {
            'name': 'test_video',
            'source_wav': 'test_source.wav',
            'target_wav': 'test_target.m4a',
            'novoice_mp4': 'test_novoice.mp4',
            'source_sub': 'test_source.srt',
            'target_sub': 'test_target.srt',
            'cache_folder': 'test_cache',
            'target_dir': 'test_output',
            'tts_type': 0,  # Edge-TTS
            'voice_role': 'zh-CN-XiaoxiaoNeural',
            'voice_rate': '+20%',
            'volume': '+0%',
            'pitch': '+0%',
            'app_mode': 'biaozhun',
            'voice_autorate': True,
            'video_autorate': True,
            'use_smart_speed_adjustment': True,
            'fill_empty_segments_with_background': True,
            'dynamic_video_segment_adjustment': True,
            'disable_voice_interval': True
        }
        
        # 创建TransCreate实例
        trans_create = TransCreate(test_config)
        
        # 模拟TTS队列
        test_queue_tts = [
            {
                'text': '这是第一句话',
                'start_time': 0,
                'end_time': 3000,
                'start_time_source': 0,
                'end_time_source': 3000,
                'role': 'zh-CN-XiaoxiaoNeural',
                'rate': '+20%',
                'volume': '+0%',
                'pitch': '+0%',
                'tts_type': 0,
                'filename': 'test_cache/dubbing_cache/test1.mp3',
                'startraw': '00:00:00,000',
                'endraw': '00:00:03,000'
            },
            {
                'text': '这是第二句话',
                'start_time': 3000,
                'end_time': 6000,
                'start_time_source': 3000,
                'end_time_source': 6000,
                'role': 'zh-CN-XiaoxiaoNeural',
                'rate': '+20%',
                'volume': '+0%',
                'pitch': '+0%',
                'tts_type': 0,
                'filename': 'test_cache/dubbing_cache/test2.mp3',
                'startraw': '00:00:03,000',
                'endraw': '00:00:06,000'
            }
        ]
        
        trans_create.queue_tts = test_queue_tts
        
        print("✅ TransCreate实例创建成功")
        print(f"📋 TTS队列长度: {len(trans_create.queue_tts)}")
        
        # 检查TTS队列内容
        for i, item in enumerate(trans_create.queue_tts):
            print(f"  [{i+1}] 文本: {item['text']}")
            print(f"      时间: {item['start_time']}ms - {item['end_time']}ms")
            print(f"      文件: {item['filename']}")
            print(f"      角色: {item['role']}")
            print(f"      速度: {item['rate']}")
        
        # 检查缓存目录
        cache_dir = Path('test_cache/dubbing_cache')
        if cache_dir.exists():
            print(f"✅ 缓存目录存在: {cache_dir}")
            audio_files = list(cache_dir.glob('*.mp3'))
            print(f"📋 缓存目录中的音频文件: {len(audio_files)}")
            for audio_file in audio_files:
                print(f"  - {audio_file.name}")
        else:
            print(f"❌ 缓存目录不存在: {cache_dir}")
        
        # 测试TTS音频匹配逻辑
        from videotrans.task._rate import PreciseSpeedRate
        
        # 创建PreciseSpeedRate实例
        rate_inst = PreciseSpeedRate(
            queue_tts=test_queue_tts,
            uuid='test_uuid',
            novoice_mp4='test_novoice.mp4',
            source_sub='test_source.srt',
            target_sub='test_target.srt',
            cache_folder='test_cache'
        )
        
        print("✅ PreciseSpeedRate实例创建成功")
        
        # 测试TTS音频匹配
        test_segment = {
            'start_time_ms': 0,
            'end_time_ms': 3000,
            'text': '这是第一句话',
            'has_audio': True,
            'duration_ms': 3000
        }
        
        matched_tts = rate_inst._match_tts_audio(test_segment)
        if matched_tts:
            print(f"✅ TTS音频匹配成功: {matched_tts['text']}")
            print(f"   文件路径: {matched_tts['filename']}")
            print(f"   文件存在: {Path(matched_tts['filename']).exists()}")
        else:
            print("❌ TTS音频匹配失败")
        
        print("✅ TTS音频状态测试完成")
        
    except Exception as e:
        print(f"❌ TTS音频状态测试失败: {e}")
        import traceback
        traceback.print_exc()

def test_actual_tts_generation():
    """测试实际TTS生成过程"""
    print("\n🎵 测试实际TTS生成过程...")
    print("=" * 60)
    
    try:
        # 检查实际的TTS缓存目录
        cache_dirs = [
            'cache/dubbing_cache',
            'temp/dubbing_cache',
            'logs/dubbing_cache'
        ]
        
        for cache_dir in cache_dirs:
            if Path(cache_dir).exists():
                print(f"✅ 找到缓存目录: {cache_dir}")
                audio_files = list(Path(cache_dir).glob('*.mp3'))
                print(f"📋 音频文件数量: {len(audio_files)}")
                
                if audio_files:
                    print("📋 音频文件列表:")
                    for audio_file in audio_files[:5]:  # 只显示前5个
                        file_size = audio_file.stat().st_size
                        print(f"  - {audio_file.name} ({file_size} 字节)")
                    
                    if len(audio_files) > 5:
                        print(f"  ... 还有 {len(audio_files) - 5} 个文件")
                else:
                    print("❌ 没有找到音频文件")
            else:
                print(f"❌ 缓存目录不存在: {cache_dir}")
        
        # 检查最新的日志文件
        log_dir = Path('logs')
        if log_dir.exists():
            log_files = list(log_dir.glob('*.log'))
            if log_files:
                latest_log = max(log_files, key=lambda x: x.stat().st_mtime)
                print(f"📋 最新日志文件: {latest_log}")
                
                # 读取日志中的TTS相关信息
                try:
                    with open(latest_log, 'r', encoding='utf-8') as f:
                        log_content = f.read()
                    
                    # 查找TTS相关信息
                    tts_patterns = [
                        'TTS完成',
                        'TTS音频',
                        'dubbing_cache',
                        'filename',
                        'mp3'
                    ]
                    
                    for pattern in tts_patterns:
                        if pattern in log_content:
                            print(f"✅ 日志中找到: {pattern}")
                        else:
                            print(f"❌ 日志中未找到: {pattern}")
                            
                except Exception as e:
                    print(f"❌ 读取日志失败: {e}")
        
        print("✅ 实际TTS生成过程测试完成")
        
    except Exception as e:
        print(f"❌ 实际TTS生成过程测试失败: {e}")
        import traceback
        traceback.print_exc()

def main():
    """主函数"""
    print("🚀 开始TTS音频文件状态测试...")
    print("=" * 80)
    
    test_tts_audio_files()
    test_actual_tts_generation()
    
    print("\n" + "=" * 80)
    print("🎉 TTS音频文件状态测试完成！")

if __name__ == "__main__":
    main() 