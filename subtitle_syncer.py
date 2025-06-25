#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字幕时间轴同步处理器
"""

import os
import re
import json
import subprocess
from pathlib import Path
from datetime import datetime, timedelta

class SubtitleSyncer:
    """字幕时间轴同步处理器"""
    
    def __init__(self):
        self.supported_formats = ['.srt', '.ass', '.vtt', '.webvtt']
        self.stretch_ratio = 1.0
        self.time_offset = 0.0
    
    def detect_video_stretch_ratio(self, original_video, processed_video):
        """检测视频拉长倍率"""
        try:
            def get_video_duration(video_path):
                cmd = [
                    'ffprobe', '-v', 'quiet', '-print_format', 'json',
                    '-show_format', video_path
                ]
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    data = json.loads(result.stdout)
                    return float(data['format']['duration'])
                return None
            
            original_duration = get_video_duration(original_video)
            processed_duration = get_video_duration(processed_video)
            
            if original_duration and processed_duration:
                ratio = processed_duration / original_duration
                print(f"🎬 视频时长变化：{original_duration:.1f}s → {processed_duration:.1f}s")
                print(f"📊 拉长倍率：{ratio:.3f}x")
                return ratio
            else:
                print("⚠️ 无法获取视频时长，使用默认倍率1.0")
                return 1.0
                
        except Exception as e:
            print(f"❌ 检测倍率失败：{e}")
            return 1.0
    
    def parse_srt_time(self, time_str):
        """解析SRT时间格式：00:00:01,500"""
        try:
            time_str = time_str.strip()
            if ',' in time_str:
                main_part, ms_part = time_str.split(',')
                ms = int(ms_part)
            else:
                main_part = time_str
                ms = 0
            
            time_obj = datetime.strptime(main_part, '%H:%M:%S')
            total_seconds = time_obj.hour * 3600 + time_obj.minute * 60 + time_obj.second
            total_ms = total_seconds * 1000 + ms
            return total_ms
        except Exception as e:
            print(f"⚠️ 时间解析错误：{time_str} - {e}")
            return 0
    
    def format_srt_time(self, total_ms):
        """格式化为SRT时间格式"""
        try:
            total_seconds = total_ms // 1000
            ms = total_ms % 1000
            
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            
            return f"{hours:02d}:{minutes:02d}:{seconds:02d},{ms:03d}"
        except Exception as e:
            print(f"⚠️ 时间格式化错误：{total_ms} - {e}")
            return "00:00:00,000"
    
    def sync_srt_subtitle(self, input_srt, output_srt, stretch_ratio=None):
        """同步SRT字幕时间轴"""
        try:
            if stretch_ratio:
                self.stretch_ratio = stretch_ratio
            
            print(f"📝 处理SRT字幕：{input_srt}")
            print(f"🔄 拉长倍率：{self.stretch_ratio:.3f}x")
            
            with open(input_srt, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # SRT时间轴正则表达式
            time_pattern = r'(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})'
            
            def adjust_time_match(match):
                start_time = match.group(1)
                end_time = match.group(2)
                
                # 解析时间为毫秒
                start_ms = self.parse_srt_time(start_time)
                end_ms = self.parse_srt_time(end_time)
                
                # 应用拉长倍率
                new_start_ms = int(start_ms * self.stretch_ratio)
                new_end_ms = int(end_ms * self.stretch_ratio)
                
                # 格式化回字符串
                new_start = self.format_srt_time(new_start_ms)
                new_end = self.format_srt_time(new_end_ms)
                
                return f"{new_start} --> {new_end}"
            
            # 替换所有时间轴
            synced_content = re.sub(time_pattern, adjust_time_match, content)
            
            # 写入同步后的字幕
            with open(output_srt, 'w', encoding='utf-8') as f:
                f.write(synced_content)
            
            print(f"✅ 同步完成：{output_srt}")
            return True
            
        except Exception as e:
            print(f"❌ SRT同步失败：{e}")
            return False

def main():
    """主函数 - 交互式使用"""
    print("🎬 字幕时间轴同步工具")
    print("=" * 40)
    
    while True:
        print("\n📋 选择操作：")
        print("1. 根据视频文件自动检测倍率并同步字幕")
        print("2. 手动指定倍率同步字幕") 
        print("3. 基于VideoTrans的标准倍率同步 (1.54x)")
        print("q. 退出")
        
        choice = input("\n请选择 (1-3, q): ").strip()
        
        if choice == 'q':
            break
        elif choice == '1':
            original_video = input("原始视频路径: ").strip()
            processed_video = input("处理后视频路径: ").strip()
            subtitle_file = input("字幕文件路径: ").strip()
            
            if all(os.path.exists(p) for p in [original_video, processed_video, subtitle_file]):
                syncer = SubtitleSyncer()
                ratio = syncer.detect_video_stretch_ratio(original_video, processed_video)
                output_file = Path(subtitle_file).parent / f"{Path(subtitle_file).stem}_synced{Path(subtitle_file).suffix}"
                syncer.sync_srt_subtitle(subtitle_file, str(output_file), ratio)
            else:
                print("❌ 某些文件不存在")
                
        elif choice == '2':
            subtitle_file = input("字幕文件路径: ").strip()
            try:
                ratio = float(input("拉长倍率 (如1.54): ").strip())
                if os.path.exists(subtitle_file):
                    syncer = SubtitleSyncer()
                    output_file = Path(subtitle_file).parent / f"{Path(subtitle_file).stem}_synced{Path(subtitle_file).suffix}"
                    syncer.sync_srt_subtitle(subtitle_file, str(output_file), ratio)
                else:
                    print("❌ 字幕文件不存在")
            except ValueError:
                print("❌ 倍率格式错误")
                
        elif choice == '3':
            subtitle_file = input("字幕文件路径: ").strip()
            if os.path.exists(subtitle_file):
                syncer = SubtitleSyncer()
                output_file = Path(subtitle_file).parent / f"{Path(subtitle_file).stem}_videotrans_synced{Path(subtitle_file).suffix}"
                # 基于你的实际测试数据：79秒变成122秒，倍率1.54
                syncer.sync_srt_subtitle(subtitle_file, str(output_file), 1.54)
                print("✅ 已使用VideoTrans标准倍率(1.54x)同步字幕")
            else:
                print("❌ 字幕文件不存在")
        else:
            print("❌ 无效选择")

if __name__ == "__main__":
    main()
