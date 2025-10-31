#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TTS音频匹配问题诊断工具
"""

import sys
from pathlib import Path
import json

# 添加项目根目录到路径
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def diagnose_tts_cache():
    """诊断TTS缓存目录"""
    print("=" * 70)
    print("TTS音频匹配问题诊断工具")
    print("=" * 70)
    
    # 检查TTS缓存目录
    print("\n1. 检查TTS缓存目录...")
    
    tmp_dir = Path("tmp/dubbing_cache")
    if not tmp_dir.exists():
        print(f"  ✗ TTS缓存目录不存在: {tmp_dir}")
        return
    
    print(f"  ✓ TTS缓存目录存在: {tmp_dir}")
    
    # 列出所有UUID目录
    uuid_dirs = [d for d in tmp_dir.iterdir() if d.is_dir()]
    print(f"\n2. 找到 {len(uuid_dirs)} 个UUID目录:")
    
    for uuid_dir in uuid_dirs:
        print(f"\n  UUID: {uuid_dir.name}")
        
        # 列出音频文件
        audio_files = list(uuid_dir.glob("*.mp3")) + list(uuid_dir.glob("*.m4a"))
        print(f"    音频文件数量: {len(audio_files)}")
        
        if audio_files:
            print(f"    前5个音频文件:")
            for i, audio_file in enumerate(audio_files[:5]):
                file_size = audio_file.stat().st_size
                print(f"      {i+1}. {audio_file.name} ({file_size} 字节)")
    
    # 检查最近的日志文件
    print(f"\n3. 检查最近的日志文件...")
    
    log_dir = Path("logs")
    if log_dir.exists():
        log_files = sorted(log_dir.glob("*.log"), key=lambda x: x.stat().st_mtime, reverse=True)
        if log_files:
            latest_log = log_files[0]
            print(f"  ✓ 最新日志文件: {latest_log}")
            
            # 读取最后100行
            with open(latest_log, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                last_lines = lines[-100:]
            
            # 查找TTS相关的错误
            tts_errors = [line for line in last_lines if 'TTS' in line and ('ERROR' in line or 'WARNING' in line)]
            if tts_errors:
                print(f"\n  发现 {len(tts_errors)} 个TTS相关错误:")
                for error in tts_errors[:5]:
                    print(f"    {error.strip()}")
        else:
            print(f"  ✗ 未找到日志文件")
    else:
        print(f"  ✗ 日志目录不存在: {log_dir}")
    
    # 检查配置文件
    print(f"\n4. 检查配置...")
    
    try:
        from videotrans.configure import config
        print(f"  ✓ TEMP_DIR: {config.TEMP_DIR}")
        print(f"  ✓ FFMPEG_BIN: {config.FFMPEG_BIN}")
        print(f"  ✓ FFPROBE_BIN: {config.FFPROBE_BIN}")
    except Exception as e:
        print(f"  ✗ 配置加载失败: {e}")
    
    print(f"\n" + "=" * 70)
    print(f"诊断完成")
    print(f"=" * 70)
    
    print(f"\n建议:")
    print(f"  1. 如果音频文件存在但匹配失败，请检查 queue_tts 的数据结构")
    print(f"  2. 如果音频文件不存在，请检查TTS生成过程")
    print(f"  3. 查看日志文件获取更多详细信息")
    print(f"  4. 运行 test_tts_matching_fix.py 测试匹配逻辑")

if __name__ == '__main__':
    diagnose_tts_cache()
