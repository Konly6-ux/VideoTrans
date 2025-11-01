#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
可视化字幕时间轴

显示字幕条目和背景音区域的关系
"""

import sys
from pathlib import Path

def parse_srt_time(time_str):
    """解析SRT时间格式为毫秒"""
    h, m, s_ms = time_str.split(':')
    s, ms = s_ms.split(',')
    return int(h) * 3600000 + int(m) * 60000 + int(s) * 1000 + int(ms)

def visualize_timeline(srt_path):
    """可视化字幕时间轴"""
    if not Path(srt_path).exists():
        print(f"❌ 文件不存在: {srt_path}")
        return
    
    print(f"\n可视化字幕时间轴: {srt_path}")
    print("=" * 100)
    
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
                    'text': text[:30] + '...' if len(text) > 30 else text
                })
    
    if not entries:
        print("❌ 没有找到字幕条目")
        return
    
    # 计算时间轴范围
    min_time = entries[0]['start']
    max_time = entries[-1]['end']
    total_duration = max_time - min_time
    
    print(f"\n时间轴范围: {min_time}ms - {max_time}ms (总时长: {total_duration/1000:.2f}s)\n")
    
    # 可视化每个条目
    scale = 80 / total_duration  # 缩放比例，使用80个字符宽度
    
    for i, entry in enumerate(entries):
        # 计算相对位置
        rel_start = entry['start'] - min_time
        rel_end = entry['end'] - min_time
        
        # 计算字符位置
        start_pos = int(rel_start * scale)
        end_pos = int(rel_end * scale)
        width = max(1, end_pos - start_pos)
        
        # 绘制时间轴
        timeline = ' ' * start_pos + '█' * width
        
        print(f"条目 {i+1}:")
        print(f"  时间: {entry['start']}ms - {entry['end']}ms (时长: {entry['end']-entry['start']}ms)")
        print(f"  文本: {entry['text']}")
        print(f"  轴线: |{timeline}|")
        
        # 检查与下一条的间隔
        if i < len(entries) - 1:
            gap = entries[i+1]['start'] - entry['end']
            if gap > 0:
                gap_pos = int((entry['end'] - min_time) * scale)
                gap_width = int(gap * scale)
                gap_line = ' ' * gap_pos + '·' * max(1, gap_width)
                
                if gap >= 2000:
                    print(f"  间隔: |{gap_line}| ← 背景音区域 ({gap}ms = {gap/1000:.2f}s)")
                elif gap >= 100:
                    print(f"  间隔: |{gap_line}| ← 间隔 ({gap}ms)")
                else:
                    print(f"  间隔: 小间隔 ({gap}ms)")
            elif gap < 0:
                print(f"  ❌ 重叠: {-gap}ms")
        
        print()
    
    # 统计信息
    print("\n统计信息：")
    print("-" * 100)
    
    total_subtitle_time = sum(e['end'] - e['start'] for e in entries)
    total_gaps = 0
    background_gaps = []
    
    for i in range(len(entries) - 1):
        gap = entries[i+1]['start'] - entries[i]['end']
        if gap > 0:
            total_gaps += gap
            if gap >= 2000:
                background_gaps.append({
                    'after_entry': i + 1,
                    'start': entries[i]['end'],
                    'end': entries[i+1]['start'],
                    'duration': gap
                })
    
    print(f"字幕总时长: {total_subtitle_time}ms ({total_subtitle_time/1000:.2f}s)")
    print(f"间隔总时长: {total_gaps}ms ({total_gaps/1000:.2f}s)")
    print(f"覆盖率: {(total_subtitle_time/total_duration*100):.1f}%")
    print(f"背景音区域数量: {len(background_gaps)}")
    
    if background_gaps:
        print("\n背景音区域详情：")
        for i, bg in enumerate(background_gaps, 1):
            print(f"  区域{i}: 条目{bg['after_entry']}之后")
            print(f"    时间: {bg['start']}ms - {bg['end']}ms")
            print(f"    时长: {bg['duration']}ms ({bg['duration']/1000:.2f}s)")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        srt_path = sys.argv[1]
    else:
        print("使用方法: python visualize_subtitle_timeline.py <字幕文件路径>")
        print("\n示例:")
        print("  python visualize_subtitle_timeline.py output/video/ja.srt")
        sys.exit(1)
    
    visualize_timeline(srt_path)
