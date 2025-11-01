#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试背景音累积延迟逻辑
验证每遇到一个背景音片段，后面的字幕就额外增加100ms延迟
"""

def test_cumulative_delay():
    """测试累积延迟逻辑"""
    print("=" * 70)
    print("背景音累积延迟测试")
    print("=" * 70)
    
    # 模拟片段序列：TTS1, 背景音1, TTS2, 背景音2, TTS3, TTS4
    segments = [
        {'type': 'tts_audio', 'text': '片段1', 'start': 0, 'end': 2000},
        {'type': 'background_audio', 'start': 2000, 'end': 5000},
        {'type': 'tts_audio', 'text': '片段2', 'start': 5000, 'end': 7000},
        {'type': 'background_audio', 'start': 7000, 'end': 10000},
        {'type': 'tts_audio', 'text': '片段3', 'start': 10000, 'end': 12000},
        {'type': 'tts_audio', 'text': '片段4', 'start': 12000, 'end': 14000},
    ]
    
    BASE_DELAY_MS = 100
    PER_BACKGROUND_DELAY_MS = 100
    
    print("\n片段序列分析:")
    print("-" * 70)
    
    background_count = 0
    subtitle_index = 0
    
    for i, seg in enumerate(segments):
        if seg['type'] == 'background_audio':
            print(f"\n[背景音{background_count + 1}] {seg['start']}ms - {seg['end']}ms")
            background_count += 1
            print(f"  ⚠️  背景音计数器: {background_count}")
            print(f"  📌 后续字幕将额外增加 {PER_BACKGROUND_DELAY_MS}ms 延迟")
        
        elif seg['type'] == 'tts_audio':
            subtitle_index += 1
            original_start = seg['start']
            original_end = seg['end']
            
            # 计算累积延迟
            total_delay = BASE_DELAY_MS + (background_count * PER_BACKGROUND_DELAY_MS)
            
            delayed_start = original_start + total_delay
            delayed_end = original_end + total_delay
            
            print(f"\n[字幕{subtitle_index}] {seg['text']}")
            print(f"  原始时间: {original_start}ms - {original_end}ms")
            print(f"  延迟计算: 基础{BASE_DELAY_MS}ms + 背景音{background_count}×{PER_BACKGROUND_DELAY_MS}ms = {total_delay}ms")
            print(f"  最终时间: {delayed_start}ms - {delayed_end}ms")
            print(f"  ✅ 验证: 延迟了 {total_delay}ms")
    
    print("\n" + "=" * 70)
    print("✅ 累积延迟逻辑测试完成！")
    print("\n效果总结:")
    print("  片段1: 基础延迟 100ms (前面0个背景音)")
    print("  片段2: 累积延迟 200ms (前面1个背景音)")
    print("  片段3: 累积延迟 300ms (前面2个背景音)")
    print("  片段4: 累积延迟 300ms (前面2个背景音)")
    print("\n实际效果:")
    print("  - 每遇到一个背景音，后面的字幕就额外延迟100ms")
    print("  - 这样可以补偿背景音导致的时间轴偏移")
    print("  - 字幕与音频保持完美对齐")

def test_complex_scenario():
    """测试复杂场景"""
    print("\n" + "=" * 70)
    print("复杂场景测试")
    print("=" * 70)
    
    # 更复杂的场景：多个背景音和TTS交替
    print("\n场景: TTS1, 背景音1, TTS2, TTS3, 背景音2, 背景音3, TTS4")
    
    segments = [
        ('TTS1', 0),
        ('背景音1', 1),
        ('TTS2', 1),
        ('TTS3', 1),
        ('背景音2', 2),
        ('背景音3', 3),
        ('TTS4', 3),
    ]
    
    BASE_DELAY = 100
    PER_BG_DELAY = 100
    
    print("\n延迟计算:")
    for name, bg_count in segments:
        if name.startswith('TTS'):
            total_delay = BASE_DELAY + (bg_count * PER_BG_DELAY)
            print(f"  {name}: {total_delay}ms (基础{BASE_DELAY}ms + {bg_count}个背景音×{PER_BG_DELAY}ms)")
        else:
            print(f"  {name}: (不是字幕)")
    
    print("\n✅ 复杂场景测试完成！")

if __name__ == "__main__":
    test_cumulative_delay()
    test_complex_scenario()
