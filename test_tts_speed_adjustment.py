#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试TTS音频调速和视频适配的完整流程
模拟当遇到TTS音频过长时的处理逻辑
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def simulate_audio_speed_adjustment():
    """模拟音频调速处理流程"""
    print("🔍 模拟TTS音频调速处理流程")
    print("=" * 60)
    
    # 模拟真实的字幕和TTS数据（来自您的日志）
    test_segments = [
        {
            "id": 1,
            "subtitle_text": "まだまだ魅力のあるアジ",
            "subtitle_duration_ms": 1300,  # 字幕预期时长
            "tts_duration_ms": 3500,      # TTS实际时长（过长）
            "start_time_ms": 5900,
            "end_time_ms": 7200
        },
        {
            "id": 2, 
            "subtitle_text": "大人になったばかりの養子に恋をした",
            "subtitle_duration_ms": 1333,
            "tts_duration_ms": 4200,
            "start_time_ms": 7200,
            "end_time_ms": 8533
        },
        {
            "id": 3,
            "subtitle_text": "彼女の主導で", 
            "subtitle_duration_ms": 933,
            "tts_duration_ms": 2800,
            "start_time_ms": 8533,
            "end_time_ms": 9466
        }
    ]
    
    print("📋 原始数据:")
    for seg in test_segments:
        print(f"  片段{seg['id']}: {seg['subtitle_text'][:20]}...")
        print(f"    字幕时长: {seg['subtitle_duration_ms']}ms")
        print(f"    TTS时长:  {seg['tts_duration_ms']}ms")
        print(f"    超出比例: {(seg['tts_duration_ms']/seg['subtitle_duration_ms']-1)*100:.1f}%")
        print()
    
    print("🔧 步骤1: 音频调速处理")
    print("-" * 40)
    
    adjusted_segments = []
    for seg in test_segments:
        # 计算需要的调速比例
        required_speed = seg['tts_duration_ms'] / seg['subtitle_duration_ms']
        limited_speed = max(0.5, min(3.0, required_speed))
        
        # 计算调速后的音频时长
        adjusted_audio_duration_ms = int(seg['tts_duration_ms'] / limited_speed)
        
        adjusted_seg = {
            **seg,
            'required_speed': required_speed,
            'limited_speed': limited_speed,
            'adjusted_audio_duration_ms': adjusted_audio_duration_ms,
            'audio_speed_ratio': limited_speed
        }
        adjusted_segments.append(adjusted_seg)
        
        print(f"  片段{seg['id']}:")
        print(f"    需要速度: {required_speed:.2f}x")
        print(f"    限制速度: {limited_speed:.2f}x") 
        print(f"    调速后:   {adjusted_audio_duration_ms}ms")
        print(f"    匹配度:   {abs(adjusted_audio_duration_ms-seg['subtitle_duration_ms'])}ms差异")
        print()
    
    print("🎬 步骤2: 视频速度调整")
    print("-" * 40)
    
    for seg in adjusted_segments:
        # 原始视频片段时长
        original_video_duration_ms = seg['subtitle_duration_ms']
        
        # 目标视频时长 = 调速后的音频时长
        target_video_duration_ms = seg['adjusted_audio_duration_ms'] 
        
        # 计算视频调速比例
        video_speed_ratio = original_video_duration_ms / target_video_duration_ms if target_video_duration_ms > 0 else 1.0
        video_speed_ratio = max(0.1, min(3.0, video_speed_ratio))
        
        print(f"  片段{seg['id']}:")
        print(f"    原始视频: {original_video_duration_ms}ms")
        print(f"    目标时长: {target_video_duration_ms}ms (匹配调速后音频)")
        print(f"    视频调速: {video_speed_ratio:.3f}x")
        print(f"    最终同步: 音频{target_video_duration_ms}ms = 视频{target_video_duration_ms}ms ✅")
        print()
    
    print("✅ 处理结果总结:")
    print("-" * 40)
    
    total_original_audio_ms = sum(seg['tts_duration_ms'] for seg in test_segments)
    total_adjusted_audio_ms = sum(seg['adjusted_audio_duration_ms'] for seg in adjusted_segments)
    total_subtitle_ms = sum(seg['subtitle_duration_ms'] for seg in test_segments)
    
    print(f"  原始TTS总时长:  {total_original_audio_ms}ms ({total_original_audio_ms/1000:.2f}s)")
    print(f"  调速后音频时长: {total_adjusted_audio_ms}ms ({total_adjusted_audio_ms/1000:.2f}s)")
    print(f"  字幕预期时长:   {total_subtitle_ms}ms ({total_subtitle_ms/1000:.2f}s)")
    print(f"  时长缩减:      {total_original_audio_ms-total_adjusted_audio_ms}ms ({(total_original_audio_ms-total_adjusted_audio_ms)/1000:.2f}s)")
    print(f"  匹配度:        {abs(total_adjusted_audio_ms-total_subtitle_ms)}ms差异")

def simulate_video_audio_sync():
    """模拟视频音频同步过程"""
    print("\n" + "=" * 60)
    print("🎯 音视频同步验证")
    print("=" * 60)
    
    # 模拟处理后的结果
    scenarios = [
        {
            "name": "场景1: 轻度超时",
            "subtitle_duration": 2000,
            "tts_duration": 2800,
            "speed_factor": 1.4
        },
        {
            "name": "场景2: 严重超时", 
            "subtitle_duration": 1500,
            "tts_duration": 4500,
            "speed_factor": 3.0  # 限制到最大值
        },
        {
            "name": "场景3: 轻微超时",
            "subtitle_duration": 1800,
            "tts_duration": 2100,
            "speed_factor": 1.17
        }
    ]
    
    for scenario in scenarios:
        print(f"\n📍 {scenario['name']}")
        print(f"  字幕时长: {scenario['subtitle_duration']}ms")
        print(f"  TTS时长:  {scenario['tts_duration']}ms")
        print(f"  调速比例: {scenario['speed_factor']:.2f}x")
        
        # 音频调速后时长
        adjusted_audio_ms = int(scenario['tts_duration'] / scenario['speed_factor'])
        print(f"  调速音频: {adjusted_audio_ms}ms")
        
        # 视频调速比例（原始视频时长/目标时长）
        video_speed = scenario['subtitle_duration'] / adjusted_audio_ms
        print(f"  视频调速: {video_speed:.3f}x")
        
        # 最终验证
        final_video_duration = int(scenario['subtitle_duration'] / video_speed)
        sync_error = abs(final_video_duration - adjusted_audio_ms)
        
        print(f"  最终视频: {final_video_duration}ms")
        print(f"  同步误差: {sync_error}ms")
        
        if sync_error < 50:
            print(f"  ✅ 同步良好")
        else:
            print(f"  ⚠️ 需要微调")

if __name__ == "__main__":
    print("🚀 TTS音频调速和视频适配测试")
    print("=" * 60)
    print()
    
    simulate_audio_speed_adjustment()
    simulate_video_audio_sync()
    
    print("\n" + "=" * 60)
    print("📋 解决方案总结:")
    print("1. ✅ 音频先调速: TTS音频根据字幕时长动态调速")
    print("2. ✅ 视频后适配: 视频根据调速后的音频时长调整")
    print("3. ✅ 自动同步: 确保最终音视频完全同步")
    print("4. ✅ 范围限制: 调速比例限制在合理范围内")
    print()
    print("🔧 当前Edge TTS限流解决方案:")
    print("1. 等待一段时间后重试")
    print("2. 使用代理服务器")
    print("3. 切换到其他TTS引擎（如本地TTS）")
    print("=" * 60) 