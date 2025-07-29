#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import subprocess
import tempfile
from pathlib import Path

def generate_test_video_with_speech():
    """生成带语音的测试视频"""
    try:
        print("[CINEMA] 开始生成带语音的测试视频...")
        
        # 创建测试目录
        test_dir = Path("test_files")
        test_dir.mkdir(exist_ok=True)
        
        # 生成测试音频（先aiff格式，再转wav）
        audio_aiff = test_dir / "test_speech.aiff"
        audio_file = test_dir / "test_speech.wav"
        
        # 使用say命令生成英文语音（aiff格式）
        text = "This is a test video with speech content for verifying the video processing workflow."
        cmd = [
            'say', '-o', str(audio_aiff),
            '-v', 'Daniel',  # 英文男声
            text
        ]
        
        print(f"[SOUND] 生成语音: {text}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[ERROR] 语音生成失败: {result.stderr}")
            return None
        
        # 转换为wav格式
        cmd = [
            'ffmpeg', '-y',
            '-i', str(audio_aiff),
            '-ac', '1',
            '-ar', '16000',
            str(audio_file)
        ]
        
        print("[REFRESH] 转换音频格式...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[ERROR] 音频转换失败: {result.stderr}")
            return None
        
        # 删除临时aiff文件
        if audio_aiff.exists():
            audio_aiff.unlink()
        
        # 生成测试视频（使用ffmpeg）
        video_file = test_dir / "test_video_with_speech.mp4"
        
        # 创建一个简单的视频背景
        cmd = [
            'ffmpeg', '-y',
            '-f', 'lavfi',
            '-i', 'color=c=blue:size=1280x720:duration=10',
            '-i', str(audio_file),
            '-c:v', 'libx264',
            '-c:a', 'aac',
            '-shortest',
            str(video_file)
        ]
        
        print("🎥 生成测试视频...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"[ERROR] 视频生成失败: {result.stderr}")
            return None
        
        # 验证生成的文件
        if video_file.exists():
            size = video_file.stat().st_size
            print(f"[OK] 测试视频生成成功: {video_file} ({size} bytes)")
            
            # 检查视频时长
            cmd = [
                'ffprobe', '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(video_file)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                duration = float(result.stdout.strip())
                print(f"📹 视频时长: {duration} 秒")
            
            return str(video_file)
        else:
            print("[ERROR] 视频文件未生成")
            return None
            
    except Exception as e:
        print(f"[ERROR] 生成测试视频失败: {e}")
        return None

if __name__ == "__main__":
    video_path = generate_test_video_with_speech()
    if video_path:
        print(f"[AIM] 测试视频路径: {video_path}")
        print("[OK] 可以用于主流程测试")
    else:
        print("[ERROR] 测试视频生成失败")
        sys.exit(1) 