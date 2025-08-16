#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析字幕文件中的间隔情况
"""

def analyze_subtitle_gaps(srt_file_path):
    """分析字幕文件中的间隔"""
    print("=" * 60)
    print("字幕文件间隔分析")
    print("=" * 60)
    
    try:
        with open(srt_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.strip().split('\n')
        segments = []
        current_segment = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_segment:
                    segments.append(current_segment)
                    current_segment = {}
                continue
            
            if line.isdigit():
                # 字幕序号
                current_segment['index'] = int(line)
            elif '-->' in line:
                # 时间轴
                times = line.split(' --> ')
                current_segment['start_time'] = times[0]
                current_segment['end_time'] = times[1]
            else:
                # 字幕文本
                current_segment['text'] = line
        
        if current_segment:
            segments.append(current_segment)
        
        print(f"总字幕数: {len(segments)}")
        print()
        
        # 分析间隔
        gaps = []
        for i in range(len(segments) - 1):
            current_end = segments[i]['end_time']
            next_start = segments[i + 1]['start_time']
            
            # 转换时间到毫秒
            current_end_ms = time_to_ms(current_end)
            next_start_ms = time_to_ms(next_start)
            
            gap_ms = next_start_ms - current_end_ms
            
            if gap_ms > 0:
                gaps.append({
                    'between_segments': (i + 1, i + 2),
                    'gap_ms': gap_ms,
                    'gap_seconds': gap_ms / 1000.0,
                    'current_end': current_end,
                    'next_start': next_start
                })
        
        print("间隔分析:")
        print("-" * 60)
        
        # 按间隔大小排序
        gaps.sort(key=lambda x: x['gap_ms'], reverse=True)
        
        for gap in gaps:
            seg1, seg2 = gap['between_segments']
            gap_sec = gap['gap_seconds']
            
            if gap_sec >= 1.0:
                print(f"🔴 大间隔 ({gap_sec:.2f}s): 字幕{seg1} -> 字幕{seg2}")
                print(f"   时间: {gap['current_end']} -> {gap['next_start']}")
                print(f"   应该提取背景音频")
            elif gap_sec >= 0.1:
                print(f"🟡 中等间隔 ({gap_sec:.2f}s): 字幕{seg1} -> 字幕{seg2}")
                print(f"   时间: {gap['current_end']} -> {gap['next_start']}")
                print(f"   应该添加间隔音")
            else:
                print(f"🟢 小间隔 ({gap_sec:.2f}s): 字幕{seg1} -> 字幕{seg2}")
        
        print()
        
        # 统计
        large_gaps = [g for g in gaps if g['gap_seconds'] >= 1.0]
        medium_gaps = [g for g in gaps if 0.1 <= g['gap_seconds'] < 1.0]
        small_gaps = [g for g in gaps if g['gap_seconds'] < 0.1]
        
        print("间隔统计:")
        print(f"  大间隔 (≥1s): {len(large_gaps)} 个")
        print(f"  中等间隔 (0.1-1s): {len(medium_gaps)} 个")
        print(f"  小间隔 (<0.1s): {len(small_gaps)} 个")
        
        # 计算总时长
        if segments:
            first_start = time_to_ms(segments[0]['start_time'])
            last_end = time_to_ms(segments[-1]['end_time'])
            total_duration = (last_end - first_start) / 1000.0
            print(f"  字幕总时长: {total_duration:.2f}秒")
        
        return gaps
        
    except Exception as e:
        print(f"分析失败: {e}")
        return []

def time_to_ms(time_str):
    """将SRT时间格式转换为毫秒"""
    # 格式: HH:MM:SS,mmm
    time_part, ms_part = time_str.split(',')
    h, m, s = map(int, time_part.split(':'))
    ms = int(ms_part)
    
    total_ms = (h * 3600 + m * 60 + s) * 1000 + ms
    return total_ms

if __name__ == "__main__":
    srt_file = r"c:\Users\Administrator\Desktop\1\ja.srt"
    gaps = analyze_subtitle_gaps(srt_file) 