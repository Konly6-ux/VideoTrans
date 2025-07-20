#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试当前代码状态，验证音频加速逻辑是否已被移除
"""

import os
import sys
import re
from pathlib import Path

def check_audio_acceleration_code():
    """检查代码中是否还有音频加速相关的代码"""
    
    print("🔍 检查音频加速相关代码...")
    
    # 检查videotrans/task/_rate.py文件
    rate_file = Path("videotrans/task/_rate.py")
    if not rate_file.exists():
        print("❌ videotrans/task/_rate.py 文件不存在")
        return False
    
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查是否还有音频加速的调用
    acceleration_patterns = [
        r'_accelerate_audio\(',
        r'音频加速成功',
        r'TTS音频加速',
        r'⚡ 音频加速成功',
        r'⚡ 配音片段.*TTS音频加速'
    ]
    
    found_acceleration = False
    for pattern in acceleration_patterns:
        matches = re.findall(pattern, content)
        if matches:
            print(f"⚠️ 发现音频加速相关代码: {pattern}")
            print(f"   匹配次数: {len(matches)}")
            found_acceleration = True
    
    if not found_acceleration:
        print("✅ 未发现音频加速相关代码")
    
    # 检查_process_audio_segment方法
    if '_process_audio_segment' in content:
        print("✅ 找到_process_audio_segment方法")
        
        # 检查是否返回speed_ratio: 1.0
        if 'speed_ratio: 1.0' in content or "'speed_ratio': 1.0" in content:
            print("✅ 音频速度比例设置为1.0")
        else:
            print("⚠️ 未找到音频速度比例设置为1.0的代码")
            # 显示相关的代码片段
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if 'speed_ratio' in line:
                    print(f"   找到相关行 {i+1}: {line.strip()}")
        
        # 检查是否有"音频保持原速"的日志
        if '音频保持原速' in content:
            print("✅ 找到音频保持原速的日志")
        else:
            print("⚠️ 未找到音频保持原速的日志")
    
    return True

def check_trans_create_code():
    """检查trans_create.py中的TTS生成逻辑"""
    
    print("\n🔍 检查trans_create.py中的TTS生成逻辑...")
    
    trans_file = Path("videotrans/task/trans_create.py")
    if not trans_file.exists():
        print("❌ videotrans/task/trans_create.py 文件不存在")
        return False
    
    with open(trans_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查TTS生成时的速度设置
    if 'rate = 0' in content:
        print("✅ 找到TTS生成时速度设置为0（1.0倍速）")
    else:
        print("⚠️ 未找到TTS生成时速度设置为0的代码")
    
    # 检查智能调速模式
    if '智能调速模式：TTS生成使用1.0倍速' in content:
        print("✅ 找到智能调速模式的日志")
    else:
        print("⚠️ 未找到智能调速模式的日志")
    
    return True

def check_config_files():
    """检查配置文件中的默认速度设置"""
    
    print("\n🔍 检查配置文件中的默认速度设置...")
    
    # 检查sp.py中的默认速度设置
    sp_file = Path("sp.py")
    if sp_file.exists():
        with open(sp_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if 'voice_rate": "+0%"' in content:
            print("✅ sp.py中默认配音速度设置为+0%")
        else:
            print("⚠️ sp.py中默认配音速度可能不是+0%")
    
    return True

def main():
    """主函数"""
    print("🚀 开始检查当前代码状态...")
    print("=" * 50)
    
    # 检查音频加速相关代码
    check_audio_acceleration_code()
    
    # 检查trans_create.py中的TTS生成逻辑
    check_trans_create_code()
    
    # 检查配置文件
    check_config_files()
    
    print("\n" + "=" * 50)
    print("📋 检查完成")
    print("\n💡 建议:")
    print("1. 如果发现音频加速相关代码，请确保已完全移除")
    print("2. 如果发现TTS生成速度不是1.0倍速，请检查trans_create.py")
    print("3. 如果配置文件中的默认速度不是+0%，请检查sp.py")
    print("4. 建议清除Python缓存并重新启动程序")

if __name__ == "__main__":
    main() 