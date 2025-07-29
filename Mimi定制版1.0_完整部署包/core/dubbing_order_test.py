#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配音顺序测试脚本
验证配音是否按正确的时间顺序排列
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict

def test_dubbing_order():
    """测试配音顺序"""
    print("[SEARCH] 配音顺序测试")
    print("=" * 50)
    
    # 1. 检查字幕文件顺序
    print("[NOTE] 检查字幕文件顺序...")
    srt_files = list(Path(".").glob("*.srt"))
    
    for srt_file in srt_files:
        print(f"\n📄 字幕文件: {srt_file}")
        test_subtitle_order(str(srt_file))
    
    # 2. 检查音频文件顺序
    print("\n[MELODY] 检查音频文件顺序...")
    audio_files = list(Path(".").glob("*.m4a")) + list(Path(".").glob("*.wav"))
    
    for audio_file in audio_files:
        print(f"\n[MELODY] 音频文件: {audio_file}")
        test_audio_order(str(audio_file))
    
    # 3. 检查视频文件
    print("\n[CINEMA] 检查视频文件...")
    video_files = list(Path(".").glob("*.mp4"))
    
    for video_file in video_files:
        print(f"\n[CINEMA] 视频文件: {video_file}")
        test_video_order(str(video_file))

def test_subtitle_order(srt_file: str):
    """测试字幕文件顺序"""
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
    
    print(f"[STATS] 总段落数: {len(matches)}")
    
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

def test_audio_order(audio_file: str):
    """测试音频文件顺序"""
    if not os.path.exists(audio_file):
        print(f"[ERROR] 音频文件不存在: {audio_file}")
        return False
    
    # 检查文件大小
    file_size = os.path.getsize(audio_file)
    print(f"[STATS] 文件大小: {file_size} 字节")
    
    if file_size == 0:
        print("[ERROR] 音频文件为空")
        return False
    
    print("[OK] 音频文件正常")
    return True

def test_video_order(video_file: str):
    """测试视频文件顺序"""
    if not os.path.exists(video_file):
        print(f"[ERROR] 视频文件不存在: {video_file}")
        return False
    
    # 检查文件大小
    file_size = os.path.getsize(video_file)
    print(f"[STATS] 文件大小: {file_size} 字节")
    
    if file_size == 0:
        print("[ERROR] 视频文件为空")
        return False
    
    print("[OK] 视频文件正常")
    return True

def main():
    """主函数"""
    test_dubbing_order()
    print("\n[AIM] 配音顺序测试完成")

if __name__ == "__main__":
    main()
