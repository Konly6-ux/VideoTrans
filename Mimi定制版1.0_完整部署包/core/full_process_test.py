#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全流程测试脚本
直接使用程序处理桌面的"1"视频，检查最后一句"我是一个播音员"
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def find_video_file():
    """查找桌面上的"1"视频文件"""
    desktop = Path.home() / "Desktop"
    
    # 查找可能的视频文件
    video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.webm']
    
    for ext in video_extensions:
        video_file = desktop / f"1{ext}"
        if video_file.exists():
            return str(video_file)
    
    # 查找包含"1"的文件夹
    for item in desktop.iterdir():
        if item.is_dir() and "1" in item.name:
            for ext in video_extensions:
                video_file = item / f"1{ext}"
                if video_file.exists():
                    return str(video_file)
    
    return None

def run_full_process_test(video_path: str):
    """运行全流程测试"""
    print(f"[START] 开始全流程测试: {video_path}")
    
    # 创建输出目录
    output_dir = Path("full_process_test_output")
    output_dir.mkdir(exist_ok=True)
    
    # 设置处理参数
    config = {
        "source_language": "中文简",
        "target_language": "英语", 
        "recognition_model": "OpenAI-Whisper(本地)",
        "recognition_submodel": "large-v3-turbo",
        "translation_model": "Microsoft翻译(免费)",
        "tts_model": "Edge-TTS(免费)",
        "voice_role": "en-US-AriaNeural",
        "voice_rate": "+0%",
        "volume": "+0%",
        "pitch": "+0Hz"
    }
    
    print("📋 处理配置:")
    for key, value in config.items():
        print(f"   {key}: {value}")
    
    # 构建处理命令
    cmd = [
        sys.executable, "sp.py",
        "--video", video_path,
        "--output", str(output_dir),
        "--source_lang", "zh",
        "--target_lang", "en",
        "--recognition", "1",  # OpenAI-Whisper
        "--recognition_model", "large-v3-turbo",
        "--translation", "1",  # Microsoft
        "--tts", "0",  # Edge-TTS
        "--voice_role", "en-US-AriaNeural",
        "--voice_rate", "0",
        "--volume", "0",
        "--pitch", "0"
    ]
    
    print(f"[REFRESH] 执行命令: {' '.join(cmd)}")
    
    try:
        # 执行处理
        start_time = time.time()
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)  # 10分钟超时
        end_time = time.time()
        
        print(f"⏱️ 处理耗时: {end_time - start_time:.2f}秒")
        
        if result.returncode == 0:
            print("[OK] 处理成功")
            return analyze_output(output_dir)
        else:
            print(f"[ERROR] 处理失败: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("[ERROR] 处理超时")
        return False
    except Exception as e:
        print(f"[ERROR] 处理异常: {e}")
        return False

def analyze_output(output_dir: Path):
    """分析输出结果"""
    print(f"[SEARCH] 分析输出结果: {output_dir}")
    
    # 查找输出文件
    output_files = list(output_dir.rglob("*"))
    
    print("📁 输出文件:")
    for file in output_files:
        if file.is_file():
            size_mb = file.stat().st_size / (1024*1024)
            print(f"   {file.name}: {size_mb:.1f} MB")
    
    # 查找字幕文件
    srt_files = list(output_dir.rglob("*.srt"))
    if srt_files:
        print(f"[NOTE] 找到字幕文件: {len(srt_files)}个")
        for srt_file in srt_files:
            analyze_subtitle_file(srt_file)
    
    # 查找音频文件
    audio_files = list(output_dir.rglob("*.m4a")) + list(output_dir.rglob("*.mp3"))
    if audio_files:
        print(f"[MELODY] 找到音频文件: {len(audio_files)}个")
        for audio_file in audio_files:
            analyze_audio_file(audio_file)
    
    # 查找视频文件
    video_files = list(output_dir.rglob("*.mp4")) + list(output_dir.rglob("*.mov"))
    if video_files:
        print(f"[CINEMA] 找到视频文件: {len(video_files)}个")
        for video_file in video_files:
            analyze_video_file(video_file)
    
    return True

def analyze_subtitle_file(srt_file: Path):
    """分析字幕文件"""
    print(f"[NOTE] 分析字幕文件: {srt_file}")
    
    try:
        with open(srt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.strip().split('\n')
        subtitles = []
        current_subtitle = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_subtitle:
                    subtitles.append(current_subtitle)
                    current_subtitle = {}
                continue
            
            if line.isdigit():
                if current_subtitle:
                    subtitles.append(current_subtitle)
                current_subtitle = {"index": int(line)}
            elif '-->' in line:
                time_parts = line.split(' --> ')
                if len(time_parts) == 2:
                    current_subtitle["start_time"] = time_parts[0]
                    current_subtitle["end_time"] = time_parts[1]
            else:
                if "text" not in current_subtitle:
                    current_subtitle["text"] = line
                else:
                    current_subtitle["text"] += " " + line
        
        if current_subtitle:
            subtitles.append(current_subtitle)
        
        print(f"   字幕数量: {len(subtitles)}")
        
        # 检查最后一句
        if subtitles:
            last_subtitle = subtitles[-1]
            last_text = last_subtitle.get("text", "")
            print(f"   最后一句: {last_text}")
            
            target_phrase = "我是一个播音员"
            if target_phrase in last_text:
                print(f"   [OK] 找到目标短语: '{target_phrase}'")
                return True
            else:
                print(f"   [ERROR] 未找到目标短语: '{target_phrase}'")
                return False
        
    except Exception as e:
        print(f"   [ERROR] 分析字幕文件失败: {e}")
        return False

def analyze_audio_file(audio_file: Path):
    """分析音频文件"""
    print(f"[MELODY] 分析音频文件: {audio_file}")
    
    try:
        # 使用ffprobe获取音频信息
        cmd = [
            'ffprobe', '-v', 'quiet', '-print_format', 'json',
            '-show_format', '-show_streams', str(audio_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            import json
            info = json.loads(result.stdout)
            
            duration = float(info['format']['duration'])
            size = int(info['format']['size'])
            
            print(f"   时长: {duration:.2f}秒")
            print(f"   大小: {size / (1024*1024):.1f} MB")
            
            # 检查是否有足够的音频内容
            if duration > 10:  # 至少10秒
                print("   [OK] 音频时长充足")
                return True
            else:
                print("   [WARN] 音频时长较短")
                return False
        else:
            print(f"   [ERROR] 音频文件分析失败")
            return False
            
    except Exception as e:
        print(f"   [ERROR] 分析音频文件失败: {e}")
        return False

def analyze_video_file(video_file: Path):
    """分析视频文件"""
    print(f"[CINEMA] 分析视频文件: {video_file}")
    
    try:
        # 使用ffprobe获取视频信息
        cmd = [
            'ffprobe', '-v', 'quiet', '-print_format', 'json',
            '-show_format', '-show_streams', str(video_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            import json
            info = json.loads(result.stdout)
            
            duration = float(info['format']['duration'])
            size = int(info['format']['size'])
            
            print(f"   时长: {duration:.2f}秒")
            print(f"   大小: {size / (1024*1024):.1f} MB")
            
            # 检查是否有音频流
            streams = info.get('streams', [])
            audio_streams = [s for s in streams if s.get('codec_type') == 'audio']
            
            if audio_streams:
                print(f"   [OK] 包含音频流: {len(audio_streams)}个")
                return True
            else:
                print("   [ERROR] 不包含音频流")
                return False
        else:
            print(f"   [ERROR] 视频文件分析失败")
            return False
            
    except Exception as e:
        print(f"   [ERROR] 分析视频文件失败: {e}")
        return False

def main():
    """主函数"""
    print("[CINEMA] 全流程测试脚本")
    print("目标: 验证'我是一个播音员'这句话的完整处理流程")
    
    # 1. 查找视频文件
    video_path = find_video_file()
    if not video_path:
        print("[ERROR] 未找到桌面上的'1'视频文件")
        print("请确保桌面上有名为'1'的视频文件（如1.mp4, 1.mov等）")
        return False
    
    print(f"[OK] 找到视频文件: {video_path}")
    
    # 2. 运行全流程测试
    success = run_full_process_test(video_path)
    
    if success:
        print("\n[SUCCESS] 全流程测试完成")
        print("请检查输出目录中的文件，验证最后一句是否为'我是一个播音员'")
    else:
        print("\n[ERROR] 全流程测试失败")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 