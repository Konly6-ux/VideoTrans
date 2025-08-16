#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字幕语序测试脚本
验证字幕是否按正确的时间顺序排列
"""

import os
import re
from pathlib import Path

def test_subtitle_order(srt_file):
    """测试字幕文件的语序"""
    if not os.path.exists(srt_file):
        print(f"[ERROR] 字幕文件不存在: {srt_file}")
        return False
    
    with open(srt_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 解析字幕时间戳
    time_pattern = r'(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})'
    matches = re.findall(time_pattern, content)
    
    if not matches:
        print("[ERROR] 未找到时间戳")
        return False
    
    print(f"[STATS] 字幕文件: {srt_file}")
    print(f"[NOTE] 总段落数: {len(matches)}")
    
    # 检查时间顺序
    prev_end_time = 0
    order_issues = []
    
    for i, match in enumerate(matches):
        start_h, start_m, start_s, start_ms = map(int, match[:4])
        end_h, end_m, end_s, end_ms = map(int, match[4:])
        
        start_time = start_h * 3600 + start_m * 60 + start_s + start_ms / 1000
        end_time = end_h * 3600 + end_m * 60 + end_s + end_ms / 1000
        
        if start_time < prev_end_time:
            order_issues.append((i+1, prev_end_time, start_time))
        
        prev_end_time = end_time
    
    if order_issues:
        print("[ERROR] 发现语序问题:")
        for issue in order_issues:
            print(f"   段落 {issue[0]}: 前一段结束时间 {issue[1]:.3f}s > 当前开始时间 {issue[2]:.3f}s")
        return False
    else:
        print("[OK] 字幕语序正确")
        return True

def main():
    """主函数"""
    print("[SEARCH] 字幕语序测试")
    print("=" * 50)
    
    # 测试当前目录下的字幕文件
    srt_files = list(Path(".").glob("*.srt"))
    
    if not srt_files:
        print("[WARN] 当前目录下没有找到.srt文件")
        return
    
    for srt_file in srt_files:
        print(f"\n📄 测试文件: {srt_file.name}")
        test_subtitle_order(str(srt_file))

if __name__ == '__main__':
    main()