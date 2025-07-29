#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配音内容测试脚本
验证配音文本是否完整
"""

import os
import sys
from pathlib import Path

def test_subtitle_content():
    """测试字幕内容完整性"""
    
    # 检查最近处理的字幕文件
    test_files = [
        "real_test_output/real_test_video.srt",
        "real_test_output/zh-cn.srt",
        "output/*.srt"
    ]
    
    print("[SEARCH] 检查字幕内容完整性...")
    
    for pattern in test_files:
        if '*' in pattern:
            import glob
            files = glob.glob(pattern)
        else:
            files = [pattern] if os.path.exists(pattern) else []
        
        for file_path in files:
            if os.path.exists(file_path):
                print(f"\n📄 检查文件: {file_path}")
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 分析字幕内容
                lines = content.split('\n')
                subtitle_count = 0
                total_text_length = 0
                empty_subtitles = 0
                
                for i, line in enumerate(lines):
                    if line.strip().isdigit():
                        subtitle_count += 1
                        # 查找对应的文本行
                        text_lines = []
                        j = i + 2  # 跳过时间行
                        while j < len(lines) and lines[j].strip():
                            text_lines.append(lines[j].strip())
                            j += 1
                        
                        text = ' '.join(text_lines)
                        total_text_length += len(text)
                        
                        if len(text.strip()) < 2:
                            empty_subtitles += 1
                            print(f"  [WARN] 第{subtitle_count}条字幕内容过短: '{text}'")
                
                print(f"  [STATS] 统计信息:")
                print(f"    - 字幕条数: {subtitle_count}")
                print(f"    - 总文本长度: {total_text_length} 字符")
                print(f"    - 平均每条字幕: {total_text_length/subtitle_count if subtitle_count > 0 else 0:.1f} 字符")
                print(f"    - 空字幕条数: {empty_subtitles}")
                
                if empty_subtitles > 0:
                    print(f"  [ERROR] 发现问题: {empty_subtitles} 条字幕内容过短")
                else:
                    print(f"  [OK] 字幕内容正常")

def test_dubbing_output():
    """测试配音输出文件"""
    
    print("\n[SEARCH] 检查配音输出文件...")
    
    # 查找配音输出文件
    output_dirs = ["output", "real_test_output"]
    
    for output_dir in output_dirs:
        if os.path.exists(output_dir):
            for file_path in Path(output_dir).glob("*.mp4"):
                print(f"\n📹 检查视频文件: {file_path}")
                
                # 检查视频时长
                try:
                    import subprocess
                    result = subprocess.run([
                        'ffprobe', '-v', 'quiet', '-show_entries', 'format=duration',
                        '-of', 'default=noprint_wrappers=1:nokey=1', str(file_path)
                    ], capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        duration = float(result.stdout.strip())
                        print(f"  [STATS] 视频时长: {duration:.2f} 秒")
                        
                        if duration < 10:
                            print(f"  [WARN] 视频时长过短，可能配音内容缺失")
                        else:
                            print(f"  [OK] 视频时长正常")
                    else:
                        print(f"  [ERROR] 无法获取视频时长")
                except Exception as e:
                    print(f"  [ERROR] 检查视频时长失败: {e}")

if __name__ == "__main__":
    test_subtitle_content()
    test_dubbing_output()
