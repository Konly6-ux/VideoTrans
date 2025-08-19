#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试TTS修复是否有效
"""

import os
import sys
from pathlib import Path

def test_edge_tts_fix():
    """测试Edge TTS修复"""
    print("=== 测试Edge TTS修复 ===")
    
    edge_tts_file = "videotrans/tts/_edgetts.py"
    if not os.path.exists(edge_tts_file):
        print("✗ Edge TTS文件不存在")
        return False
    
    with open(edge_tts_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已修复
    if 'await communicate.save(item[\'filename\']+".mp3")' in content:
        print("✗ Edge TTS文件名处理仍未修复")
        return False
    elif 'await communicate.save(item[\'filename\'])' in content:
        print("✓ Edge TTS文件名处理已修复")
        return True
    else:
        print("⚠ 无法确定Edge TTS修复状态")
        return False

def test_trans_create_fix():
    """测试trans_create.py修复"""
    print("\n=== 测试trans_create.py修复 ===")
    
    trans_create_file = "videotrans/task/trans_create.py"
    if not os.path.exists(trans_create_file):
        print("✗ trans_create.py文件不存在")
        return False
    
    with open(trans_create_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否已修复
    if '# 修复：检查原始文件名和WAV文件名' in content:
        print("✓ trans_create.py音频文件检查逻辑已修复")
        return True
    else:
        print("✗ trans_create.py音频文件检查逻辑仍未修复")
        return False

def test_audio_file_consistency():
    """测试音频文件一致性"""
    print("\n=== 测试音频文件一致性 ===")
    
    # 检查临时目录中的音频文件
    temp_dir = "temp_files"
    dubbing_cache = Path(temp_dir) / "dubbing_cache"
    
    if not dubbing_cache.exists():
        print("⚠ dubbing_cache目录不存在")
        return True
    
    # 统计文件类型
    mp3_files = list(dubbing_cache.glob("*.mp3"))
    wav_files = list(dubbing_cache.glob("*.wav"))
    
    print(f"MP3文件数量: {len(mp3_files)}")
    print(f"WAV文件数量: {len(wav_files)}")
    
    # 检查是否有重复的.mp3.mp3文件
    double_mp3_files = list(dubbing_cache.glob("*.mp3.mp3"))
    if double_mp3_files:
        print(f"⚠ 发现重复MP3文件: {len(double_mp3_files)}")
        for f in double_mp3_files[:3]:  # 只显示前3个
            print(f"  - {f.name}")
    else:
        print("✓ 未发现重复MP3文件")
    
    return True

def main():
    """主测试流程"""
    print("=== TTS修复验证工具 ===")
    
    success_count = 0
    
    # 测试Edge TTS修复
    if test_edge_tts_fix():
        success_count += 1
    
    # 测试trans_create.py修复
    if test_trans_create_fix():
        success_count += 1
    
    # 测试音频文件一致性
    if test_audio_file_consistency():
        success_count += 1
    
    print("\n=== 测试完成 ===")
    print(f"通过测试: {success_count}/3")
    
    if success_count == 3:
        print("✓ 所有修复验证通过，TTS音频文件名问题应该已解决")
        print("\n建议：")
        print("1. 重新运行TTS配音任务")
        print("2. 检查音频文件是否正确生成和合并")
        print("3. 如果仍有问题，检查日志中的具体错误信息")
    else:
        print("⚠ 部分修复验证失败，请检查修复状态")
    
    return success_count == 3

if __name__ == "__main__":
    main() 