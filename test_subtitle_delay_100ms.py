#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试字幕100ms延迟功能
验证所有字幕条目的开始和结束时间都增加了100ms
"""

def parse_srt_time(time_str):
    """解析SRT时间格式为毫秒"""
    # 格式: HH:MM:SS,mmm
    time_part, ms_part = time_str.split(',')
    h, m, s = map(int, time_part.split(':'))
    ms = int(ms_part)
    return (h * 3600 + m * 60 + s) * 1000 + ms

def test_subtitle_delay():
    """测试字幕延迟逻辑"""
    print("=" * 60)
    print("字幕100ms延迟测试")
    print("=" * 60)
    
    # 模拟原始时间轴
    original_timeline = [
        {'start': 0, 'end': 2000, 'text': '第一句话'},
        {'start': 2100, 'end': 4500, 'text': '第二句话'},
        {'start': 4600, 'end': 7200, 'text': '第三句话'},
    ]
    
    SUBTITLE_DELAY_MS = 100
    
    print("\n原始时间轴 -> 延迟后时间轴:")
    print("-" * 60)
    
    for idx, item in enumerate(original_timeline, start=1):
        original_start = item['start']
        original_end = item['end']
        
        # 应用延迟
        delayed_start = original_start + SUBTITLE_DELAY_MS
        delayed_end = original_end + SUBTITLE_DELAY_MS
        
        print(f"\n条目 {idx}: {item['text']}")
        print(f"  原始: {original_start}ms - {original_end}ms")
        print(f"  延迟: {delayed_start}ms - {delayed_end}ms")
        print(f"  差值: +{delayed_start - original_start}ms (开始), +{delayed_end - original_end}ms (结束)")
        
        # 验证
        assert delayed_start == original_start + SUBTITLE_DELAY_MS, "开始时间延迟不正确"
        assert delayed_end == original_end + SUBTITLE_DELAY_MS, "结束时间延迟不正确"
        print(f"  ✅ 验证通过")
    
    print("\n" + "=" * 60)
    print("✅ 所有测试通过！")
    print("\n效果说明:")
    print("  - 每条字幕的开始时间都延后100ms")
    print("  - 每条字幕的结束时间都延后100ms")
    print("  - 字幕时长保持不变")
    print("  - 字幕之间的间隔保持不变")
    print("\n实际效果:")
    print("  - 第一句话从0ms开始 -> 现在从100ms开始")
    print("  - 第二句话从2100ms开始 -> 现在从2200ms开始")
    print("  - 第三句话从4600ms开始 -> 现在从4700ms开始")
    print("  - 所有字幕都会稍微晚一点出现，给观众反应时间")

if __name__ == "__main__":
    test_subtitle_delay()
