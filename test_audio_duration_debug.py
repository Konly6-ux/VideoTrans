#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频时长调试脚本
用于诊断TTS音频时长异常问题
"""

import os
import sys
import subprocess
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from videotrans.configure import config

def get_audio_duration_ms(audio_file: str) -> int:
    """获取音频时长（毫秒）"""
    try:
        cmd = [
            config.FFPROBE_BIN, '-v', 'quiet',
            '-show_entries', 'format=duration',
            '-of', 'csv=p=0', audio_file
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            duration_sec = float(result.stdout.strip())
            return int(duration_sec * 1000)
        else:
            print(f"⚠️ 无法获取时长: {audio_file}")
            return 0
    except Exception as e:
        print(f"❌ 获取音频时长失败: {str(e)}")
        return 0

def analyze_tts_audio_files():
    """分析TTS音频文件时长"""
    print("🔍 开始分析TTS音频文件...")
    
    # 查找dubbing_cache目录中的TTS文件
    cache_dir = Path("tmp/dubbing_cache")
    if not cache_dir.exists():
        print(f"❌ TTS缓存目录不存在: {cache_dir}")
        return
    
    mp3_files = list(cache_dir.glob("*.mp3"))
    if not mp3_files:
        print(f"❌ 没有找到TTS音频文件: {cache_dir}")
        return
    
    print(f"📁 找到 {len(mp3_files)} 个TTS音频文件")
    
    total_duration_ms = 0
    suspicious_files = []
    
    for i, mp3_file in enumerate(sorted(mp3_files)):
        duration_ms = get_audio_duration_ms(str(mp3_file))
        total_duration_ms += duration_ms
        
        print(f"  [{i+1:2d}] {mp3_file.name}: {duration_ms}ms ({duration_ms/1000:.2f}s)")
        
        # 检查异常时长的文件
        if duration_ms > 10000:  # 超过10秒的单个TTS片段
            suspicious_files.append((mp3_file.name, duration_ms))
        elif duration_ms < 500:  # 少于0.5秒的片段
            suspicious_files.append((mp3_file.name, duration_ms))
    
    print(f"\n📊 总计时长: {total_duration_ms}ms ({total_duration_ms/1000:.2f}s)")
    
    if suspicious_files:
        print(f"\n⚠️ 发现 {len(suspicious_files)} 个异常时长的文件:")
        for filename, duration in suspicious_files:
            print(f"   {filename}: {duration}ms ({duration/1000:.2f}s)")
    else:
        print(f"\n✅ 所有TTS文件时长正常")

def check_silence_in_audio():
    """检查音频文件中的静音片段"""
    print("\n🔍 检查TTS文件中的静音...")
    
    cache_dir = Path("tmp/dubbing_cache")
    mp3_files = list(cache_dir.glob("*.mp3"))[:5]  # 只检查前5个文件
    
    for mp3_file in mp3_files:
        print(f"\n📄 分析文件: {mp3_file.name}")
        
        # 使用ffmpeg检测静音片段
        cmd = [
            config.FFMPEG_BIN, '-i', str(mp3_file),
            '-af', 'silencedetect=noise=-30dB:duration=0.1',
            '-f', 'null', '-'
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if 'silence_start' in result.stderr:
                print(f"   🔇 检测到静音片段")
                # 提取静音信息
                lines = result.stderr.split('\n')
                silence_lines = [line for line in lines if 'silence_start' in line or 'silence_end' in line]
                for line in silence_lines[:3]:  # 只显示前3个
                    print(f"     {line.strip()}")
            else:
                print(f"   ✅ 未检测到明显静音")
        except Exception as e:
            print(f"   ❌ 静音检测失败: {e}")

if __name__ == "__main__":
    print("🎯 TTS音频时长调试工具")
    print("=" * 50)
    
    # 检查必要工具
    if not hasattr(config, 'FFPROBE_BIN') or not Path(config.FFPROBE_BIN).exists():
        print("❌ FFprobe工具未找到")
        sys.exit(1)
    
    analyze_tts_audio_files()
    check_silence_in_audio()
    
    print("\n" + "=" * 50)
    print("🎯 调试完成") 