#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试TTS音频匹配修复
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from videotrans.configure import config

def test_tts_matching():
    """测试TTS音频匹配逻辑"""
    print("=" * 60)
    print("测试TTS音频匹配修复")
    print("=" * 60)
    
    # 模拟字幕片段
    test_segment = {
        'start_time_ms': 0,
        'end_time_ms': 1800,
        'duration_ms': 1800,
        'text': 'これは2002年式',
        'has_audio': True
    }
    
    # 模拟TTS队列（从日志中提取的实际数据）
    test_queue_tts = [
        {
            'text': 'これは2002年式',
            'start_time': 0.0,
            'end_time': 1.8,
            'filename': 'D:\\APPPP\\VideoTrans\\tmp\\dubbing_cache\\dae02f78bb8d\\fa22685326340aa51fc295e2eba3a08a.mp3'
        },
        {
            'text': '500万円で購入したトヨタ・ランドクルーザープラド',
            'start_time': 1.8,
            'end_time': 3.966,
            'filename': 'D:\\APPPP\\VideoTrans\\tmp\\dubbing_cache\\dae02f78bb8d\\0dab0dca0a344798d87891f381a083eb.mp3'
        }
    ]
    
    print(f"\n测试字幕片段:")
    print(f"  时间: {test_segment['start_time_ms']}ms - {test_segment['end_time_ms']}ms")
    print(f"  文本: {test_segment['text']}")
    
    print(f"\nTTS队列:")
    for i, item in enumerate(test_queue_tts):
        print(f"  项目 {i+1}:")
        print(f"    文本: {item['text']}")
        print(f"    时间: {item['start_time']}s - {item['end_time']}s")
        print(f"    文件: {item['filename']}")
        print(f"    文件存在: {Path(item['filename']).exists()}")
    
    # 测试匹配逻辑
    print(f"\n开始匹配测试...")
    
    # 方法1: 文本精确匹配
    print(f"\n方法1: 文本精确匹配")
    for i, tts_item in enumerate(test_queue_tts):
        if tts_item['text'].strip() == test_segment['text'].strip():
            print(f"  ✓ 匹配成功: TTS项目 {i+1}")
            print(f"    文件: {tts_item['filename']}")
            print(f"    文件存在: {Path(tts_item['filename']).exists()}")
            break
    else:
        print(f"  ✗ 未找到匹配")
    
    # 方法2: 时间范围匹配
    print(f"\n方法2: 时间范围匹配")
    for i, tts_item in enumerate(test_queue_tts):
        tts_start_ms = int(tts_item['start_time'] * 1000)
        tts_end_ms = int(tts_item['end_time'] * 1000)
        
        if (abs(tts_start_ms - test_segment['start_time_ms']) < 500 and
            abs(tts_end_ms - test_segment['end_time_ms']) < 500):
            print(f"  ✓ 匹配成功: TTS项目 {i+1}")
            print(f"    TTS时间: {tts_start_ms}ms - {tts_end_ms}ms")
            print(f"    字幕时间: {test_segment['start_time_ms']}ms - {test_segment['end_time_ms']}ms")
            print(f"    文件: {tts_item['filename']}")
            break
    else:
        print(f"  ✗ 未找到匹配")
    
    print(f"\n" + "=" * 60)
    print(f"测试完成")
    print(f"=" * 60)

if __name__ == '__main__':
    test_tts_matching()
