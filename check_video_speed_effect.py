#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查视频速度调整效果
"""

import os
import sys
import subprocess
from pathlib import Path

def check_video_speed_effect():
    """检查视频速度调整效果"""
    print("[CINEMA] 检查视频速度调整效果...")
    print("=" * 60)
    
    try:
        # 查找最新的输出视频文件
        output_dirs = [
            Path('output'),
            Path('C:/Users/mac/Desktop'),
            Path('.')
        ]
        
        video_files = []
        for output_dir in output_dirs:
            if output_dir.exists():
                video_files.extend(output_dir.glob('*.mp4'))
        
        if not video_files:
            print("[ERROR] 没有找到输出视频文件")
            return
        
        # 按修改时间排序，获取最新的视频文件
        latest_video = max(video_files, key=lambda x: x.stat().st_mtime)
        print(f"📋 最新视频文件: {latest_video}")
        
        # 检查视频时长
        try:
            cmd = [
                'ffprobe', '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', str(latest_video)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                duration = float(result.stdout.strip())
                print(f"📋 视频时长: {duration:.2f}秒 ({duration/60:.2f}分钟)")
            else:
                print("[ERROR] 无法获取视频时长")
        except Exception as e:
            print(f"[ERROR] 检查视频时长失败: {e}")
        
        # 检查视频是否包含音频
        try:
            cmd = [
                'ffprobe', '-v', 'quiet',
                '-select_streams', 'a',
                '-show_entries', 'stream=codec_type',
                '-of', 'csv=p=0', str(latest_video)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and 'audio' in result.stdout:
                print("[OK] 视频包含音频流")
            else:
                print("[ERROR] 视频不包含音频流")
        except Exception as e:
            print(f"[ERROR] 检查音频流失败: {e}")
        
        # 检查视频文件大小
        try:
            file_size = latest_video.stat().st_size
            file_size_mb = file_size / (1024 * 1024)
            print(f"📋 视频文件大小: {file_size_mb:.2f} MB")
        except Exception as e:
            print(f"[ERROR] 检查文件大小失败: {e}")
        
        print("[OK] 视频文件检查完成")
        
    except Exception as e:
        print(f"[ERROR] 检查视频速度调整效果失败: {e}")

def check_audio_speed():
    """检查音频速度"""
    print("\n[MELODY] 检查音频速度...")
    print("=" * 60)
    
    try:
        # 查找音频文件
        audio_files = []
        for root, dirs, files in os.walk('.'):
            for file in files:
                if file.endswith(('.m4a', '.mp3', '.wav')):
                    audio_files.append(Path(root) / file)
        
        if not audio_files:
            print("[ERROR] 没有找到音频文件")
            return
        
        # 按修改时间排序，获取最新的音频文件
        latest_audio = max(audio_files, key=lambda x: x.stat().st_mtime)
        print(f"📋 最新音频文件: {latest_audio}")
        
        # 检查音频时长
        try:
            cmd = [
                'ffprobe', '-v', 'quiet',
                '-show_entries', 'format=duration',
                '-of', 'csv=p=0', str(latest_audio)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                duration = float(result.stdout.strip())
                print(f"📋 音频时长: {duration:.2f}秒")
            else:
                print("[ERROR] 无法获取音频时长")
        except Exception as e:
            print(f"[ERROR] 检查音频时长失败: {e}")
        
        print("[OK] 音频文件检查完成")
        
    except Exception as e:
        print(f"[ERROR] 检查音频速度失败: {e}")

def check_speed_adjustment_logs():
    """检查速度调整日志"""
    print("\n📋 检查速度调整日志...")
    print("=" * 60)
    
    try:
        log_dir = Path('logs')
        if not log_dir.exists():
            print("[ERROR] logs目录不存在")
            return
        
        log_files = list(log_dir.glob('*.log'))
        if not log_files:
            print("[ERROR] 没有找到日志文件")
            return
        
        latest_log = max(log_files, key=lambda x: x.stat().st_mtime)
        print(f"📋 最新日志文件: {latest_log}")
        
        # 读取日志中的速度调整信息
        try:
            with open(latest_log, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # 查找速度调整相关的行
            speed_lines = []
            for i, line in enumerate(lines):
                if any(keyword in line for keyword in ['速度比例', 'speed_ratio', '加速', '放慢', '视频片段']):
                    speed_lines.append((i+1, line.strip()))
            
            print(f"📋 找到 {len(speed_lines)} 行速度调整信息:")
            for line_num, line in speed_lines[-10:]:  # 显示最后10行
                print(f"  [{line_num}] {line}")
            
            if len(speed_lines) > 10:
                print(f"  ... 还有 {len(speed_lines) - 10} 行")
                
        except Exception as e:
            print(f"[ERROR] 读取日志失败: {e}")
        
        print("[OK] 速度调整日志检查完成")
        
    except Exception as e:
        print(f"[ERROR] 检查速度调整日志失败: {e}")

def main():
    """主函数"""
    print("[START] 开始检查视频速度调整效果...")
    print("=" * 80)
    
    check_video_speed_effect()
    check_audio_speed()
    check_speed_adjustment_logs()
    
    print("\n" + "=" * 80)
    print("[SUCCESS] 视频速度调整效果检查完成！")
    print("[TIP] 如果视频速度调整效果不明显，可能需要调整速度比例计算逻辑")

if __name__ == "__main__":
    main() 