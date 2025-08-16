#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的TTS测试脚本
"""

import os
import sys
from pathlib import Path

def check_tts_cache():
    """检查TTS缓存目录"""
    print("[SEARCH] 检查TTS缓存目录...")
    print("=" * 60)
    
    # 查找所有可能的缓存目录
    possible_cache_dirs = []
    
    # 检查当前目录下的缓存目录
    for root, dirs, files in os.walk('.'):
        for dir_name in dirs:
            if 'cache' in dir_name.lower() or 'temp' in dir_name.lower():
                possible_cache_dirs.append(Path(root) / dir_name)
    
    # 检查logs目录
    if Path('logs').exists():
        possible_cache_dirs.append(Path('logs'))
    
    print(f"📋 找到 {len(possible_cache_dirs)} 个可能的缓存目录:")
    for cache_dir in possible_cache_dirs:
        print(f"  - {cache_dir}")
    
    # 检查每个目录中的音频文件
    for cache_dir in possible_cache_dirs:
        print(f"\n[SEARCH] 检查目录: {cache_dir}")
        
        # 查找音频文件
        audio_files = []
        for ext in ['*.mp3', '*.m4a', '*.wav', '*.aac']:
            audio_files.extend(cache_dir.rglob(ext))
        
        if audio_files:
            print(f"[OK] 找到 {len(audio_files)} 个音频文件:")
            for audio_file in audio_files[:10]:  # 只显示前10个
                try:
                    file_size = audio_file.stat().st_size
                    print(f"  - {audio_file.name} ({file_size} 字节)")
                except:
                    print(f"  - {audio_file.name} (无法获取大小)")
            
            if len(audio_files) > 10:
                print(f"  ... 还有 {len(audio_files) - 10} 个文件")
        else:
            print("[ERROR] 没有找到音频文件")

def check_logs_for_tts():
    """检查日志中的TTS信息"""
    print("\n📋 检查日志中的TTS信息...")
    print("=" * 60)
    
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
    
    try:
        with open(latest_log, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # 查找TTS相关的行
        tts_lines = []
        for i, line in enumerate(lines):
            if any(keyword in line for keyword in ['TTS', 'dubbing', 'mp3', 'filename', 'audio']):
                tts_lines.append((i+1, line.strip()))
        
        print(f"📋 找到 {len(tts_lines)} 行TTS相关信息:")
        for line_num, line in tts_lines[-20:]:  # 显示最后20行
            print(f"  [{line_num}] {line}")
        
        if len(tts_lines) > 20:
            print(f"  ... 还有 {len(tts_lines) - 20} 行")
            
    except Exception as e:
        print(f"[ERROR] 读取日志失败: {e}")

def check_config_settings():
    """检查配置设置"""
    print("\n[CONFIG] 检查配置设置...")
    print("=" * 60)
    
    try:
        from videotrans.configure import config
        
        # 检查关键配置
        key_configs = [
            'FFMPEG_BIN',
            'FFPROBE_BIN',
            'TEMP_DIR',
            'use_smart_speed_adjustment',
            'fill_empty_segments_with_background',
            'dynamic_video_segment_adjustment',
            'disable_voice_interval'
        ]
        
        for config_name in key_configs:
            value = getattr(config, config_name, None)
            print(f"  {config_name}: {value}")
        
        # 检查settings
        if hasattr(config, 'settings'):
            print(f"\n📋 Settings配置:")
            for key, value in config.settings.items():
                if 'speed' in key.lower() or 'audio' in key.lower() or 'video' in key.lower():
                    print(f"  {key}: {value}")
        
    except Exception as e:
        print(f"[ERROR] 检查配置失败: {e}")

def main():
    """主函数"""
    print("[START] 开始简单TTS测试...")
    print("=" * 80)
    
    check_tts_cache()
    check_logs_for_tts()
    check_config_settings()
    
    print("\n" + "=" * 80)
    print("[SUCCESS] 简单TTS测试完成！")

if __name__ == "__main__":
    main() 