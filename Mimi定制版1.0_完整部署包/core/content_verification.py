#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
内容验证脚本
验证配音内容的完整性和质量
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict

def verify_subtitle_content(subtitle_file: str) -> Dict:
    """验证字幕内容"""
    result = {
        'file': subtitle_file,
        'total_subtitles': 0,
        'empty_subtitles': 0,
        'short_subtitles': 0,
        'average_length': 0,
        'total_length': 0,
        'issues': []
    }
    
    try:
        with open(subtitle_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        subtitles = []
        current_subtitle = None
        
        for line in lines:
            line = line.strip()
            if line.isdigit():
                if current_subtitle:
                    subtitles.append(current_subtitle)
                current_subtitle = {'index': int(line), 'text': ''}
            elif '-->' in line:
                if current_subtitle:
                    current_subtitle['time'] = line
            elif line and current_subtitle:
                current_subtitle['text'] += line + ' '
        
        if current_subtitle:
            subtitles.append(current_subtitle)
        
        result['total_subtitles'] = len(subtitles)
        
        for sub in subtitles:
            text = sub['text'].strip()
            result['total_length'] += len(text)
            
            if not text:
                result['empty_subtitles'] += 1
                result['issues'].append(f"第{sub['index']}条字幕为空")
            elif len(text) < 2:
                result['short_subtitles'] += 1
                result['issues'].append(f"第{sub['index']}条字幕过短: '{text}'")
        
        if result['total_subtitles'] > 0:
            result['average_length'] = result['total_length'] / result['total_subtitles']
        
    except Exception as e:
        result['issues'].append(f"文件读取失败: {e}")
    
    return result

def verify_dubbing_output(video_file: str) -> Dict:
    """验证配音输出"""
    result = {
        'file': video_file,
        'exists': False,
        'duration': 0,
        'size': 0,
        'issues': []
    }
    
    if not os.path.exists(video_file):
        result['issues'].append("文件不存在")
        return result
    
    result['exists'] = True
    result['size'] = os.path.getsize(video_file)
    
    try:
        import subprocess
        cmd = [
            'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
            '-of', 'default=noprint_wrappers=1:nokey=1', video_file
        ]
        
        result_cmd = subprocess.run(cmd, capture_output=True, text=True)
        if result_cmd.returncode == 0:
            result['duration'] = float(result_cmd.stdout.strip())
        else:
            result['issues'].append("无法获取视频时长")
    except Exception as e:
        result['issues'].append(f"获取视频信息失败: {e}")
    
    return result

def generate_verification_report():
    """生成验证报告"""
    print("[SEARCH] 开始内容验证...")
    
    # 检查字幕文件
    subtitle_files = [
        "real_test_output/real_test_video.srt",
        "real_test_output/zh-cn.srt"
    ]
    
    print("\n📄 字幕内容验证:")
    for subtitle_file in subtitle_files:
        if os.path.exists(subtitle_file):
            result = verify_subtitle_content(subtitle_file)
            print(f"\n文件: {result['file']}")
            print(f"  总字幕数: {result['total_subtitles']}")
            print(f"  空字幕数: {result['empty_subtitles']}")
            print(f"  短字幕数: {result['short_subtitles']}")
            print(f"  平均长度: {result['average_length']:.1f} 字符")
            print(f"  总长度: {result['total_length']} 字符")
            
            if result['issues']:
                print("  问题:")
                for issue in result['issues']:
                    print(f"    - {issue}")
            else:
                print("  [OK] 内容正常")
    
    # 检查视频文件
    print("\n📹 配音输出验证:")
    video_files = list(Path("output").glob("*.mp4")) + list(Path("real_test_output").glob("*.mp4"))
    
    for video_file in video_files:
        result = verify_dubbing_output(str(video_file))
        print(f"\n文件: {result['file']}")
        print(f"  存在: {result['exists']}")
        print(f"  大小: {result['size']} 字节")
        print(f"  时长: {result['duration']:.2f} 秒")
        
        if result['issues']:
            print("  问题:")
            for issue in result['issues']:
                print(f"    - {issue}")
        else:
            print("  [OK] 输出正常")

if __name__ == "__main__":
    generate_verification_report()
