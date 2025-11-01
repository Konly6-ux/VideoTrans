#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试字幕对齐精度

使用方法：
1. 处理一个包含背景音的视频
2. 运行此脚本分析生成的字幕文件
3. 检查背景音前后的字幕时间轴是否精确
"""

import sys
from pathlib import Path

def parse_srt_time(time_str):
    """解析SRT时间格式为毫秒"""
    h, m, s_ms = time_str.split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms)

def analyze_subtitle(srt_path):
    """分析字幕文件的时间轴"""
    if not Path(srt_path).exists():
        print(f"❌ 文件不存在: {srt_path}")
        return
    
    print(f"\n分析字幕文件: {srt_path}")
    print("=" * 80)
    
    content = Path(srt_path).read_text(encoding='utf-8')
    blocks = [b for b in content.split('\n\n') if b.strip()]
    
    print(f"总条目数: {len(blocks)}\n")
    
    entries = []
    for block in blocks:
        lines = block.split('\n')
        if len(lines) >= 3:
            time_line = lines[1]
            if ' --> ' in time_line:
                start_str, end_str = time_line.split(' --> ')
                start_ms = parse_srt_time(start_str.strip())
                end_ms = parse_srt_time(end_str.strip())
                text = '\n'.join(lines[2:])
                entries.append({
                    'start': start_ms,
                    'end': end_ms,
                    'duration': end_ms - start_ms,
                    'text': text[:50] + '...' if len(text) > 50 else text
                })
    
    # 分析间隔
    print("时间轴分析：")
    print("-" * 80)
    for i, entry in enumerate(entries):
        print(f"条目 {i+1}:")
        print(f"  时间: {entry['start']}ms - {entry['end']}ms")
        print(f"  时长: {entry['duration']}ms")
        print(f"  文本: {entry['text']}")
        
        if i < len(entries) - 1:
            gap = entries[i+1]['start'] - entry['end']
            if gap > 0:
                print(f"  ⚠️  间隔: {gap}ms (到下一条)")
            elif gap < 0:
                print(f"  ❌ 重叠: {-gap}ms (与下一条)")
        print()
    
    # 检查是否有大间隔（可能是背景音区域）
    print("\n背景音区域检测：")
    print("-" * 80)
    for i in range(len(entries) - 1):
        gap = entries[i+1]['start'] - entries[i]['end']
        if gap >= 2000:  # 大于2秒的间隔
            print(f"检测到背景音区域:")
            print(f"  位置: 条目{i+1}和条目{i+2}之间")
            print(f"  时间: {entries[i]['end']}ms - {entries[i+1]['start']}ms")
            print(f"  时长: {gap}ms ({gap/1000:.2f}秒)")
            print()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        srt_path = sys.argv[1]
    else:
        print("使用方法: python test_subtitle_alignment.py <字幕文件路径>")
        print("\n示例:")
        print("  python test_subtitle_alignment.py output/video/ja.srt")
        sys.exit(1)
    
    analyze_subtitle(srt_path)
