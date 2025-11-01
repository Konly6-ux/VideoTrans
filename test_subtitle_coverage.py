#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试字幕覆盖完整性

检查字幕是否完整覆盖TTS音频，特别是背景音前后的片段
"""

import sys
from pathlib import Path

def parse_srt_time(time_str):
    """解析SRT时间格式为毫秒"""
    h, m, s_ms = time_str.split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms)

def analyze_coverage(srt_path, audio_segments_info=None):
    """分析字幕覆盖情况"""
    if not Path(srt_path).exists():
        print(f"❌ 文件不存在: {srt_path}")
        return
    
    print(f"\n分析字幕覆盖: {srt_path}")
    print("=" * 80)
    
    content = Path(srt_path).read_text(encoding='utf-8')
    blocks = [b for b in content.split('\n\n') if b.strip()]
    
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
                    'text': text
                })
    
    print(f"总条目数: {len(entries)}\n")
    
    # 分析每个条目
    print("字幕条目详情：")
    print("-" * 80)
    for i, entry in enumerate(entries):
        print(f"\n条目 {i+1}:")
        print(f"  开始: {entry['start']}ms ({entry['start']/1000:.3f}s)")
        print(f"  结束: {entry['end']}ms ({entry['end']/1000:.3f}s)")
        print(f"  时长: {entry['duration']}ms ({entry['duration']/1000:.3f}s)")
        print(f"  文本: {entry['text'][:60]}{'...' if len(entry['text']) > 60 else ''}")
        
        # 检查与下一条的间隔
        if i < len(entries) - 1:
            gap = entries[i+1]['start'] - entry['end']
            if gap > 0:
                if gap >= 2000:
                    print(f"  ✅ 背景音区域: {gap}ms ({gap/1000:.2f}s)")
                elif gap >= 100:
                    print(f"  ⚠️  间隔: {gap}ms")
                else:
                    print(f"  ℹ️  小间隔: {gap}ms")
            elif gap < 0:
                print(f"  ❌ 重叠: {-gap}ms")
            else:
                print(f"  ⚠️  连续（无间隔）")
    
    # 检查覆盖率
    print("\n\n覆盖率分析：")
    print("-" * 80)
    if entries:
        total_subtitle_duration = sum(e['duration'] for e in entries)
        total_timeline = entries[-1]['end'] - entries[0]['start']
        coverage_rate = (total_subtitle_duration / total_timeline * 100) if total_timeline > 0 else 0
        
        print(f"字幕总时长: {total_subtitle_duration}ms ({total_subtitle_duration/1000:.2f}s)")
        print(f"时间轴总长: {total_timeline}ms ({total_timeline/1000:.2f}s)")
        print(f"覆盖率: {coverage_rate:.1f}%")
        
        # 计算间隔总时长
        total_gap = 0
        for i in range(len(entries) - 1):
            gap = entries[i+1]['start'] - entries[i]['end']
            if gap > 0:
                total_gap += gap
        
        print(f"间隔总时长: {total_gap}ms ({total_gap/1000:.2f}s)")
        print(f"间隔占比: {(total_gap/total_timeline*100):.1f}%")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        srt_path = sys.argv[1]
    else:
        print("使用方法: python test_subtitle_coverage.py <字幕文件路径>")
        print("\n示例:")
        print("  python test_subtitle_coverage.py output/video/ja.srt")
        sys.exit(1)
    
    analyze_coverage(srt_path)
