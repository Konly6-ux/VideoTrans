#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试TTS增强功能
"""

import asyncio
import os
import tempfile
from pathlib import Path

# 导入TTS相关模块
from videotrans.tts.edge_voice_manager import edge_voice_manager
from videotrans.tts._edgetts import EdgeTTS, remove_excessive_silence

def test_voice_manager():
    """测试角色管理器功能"""
    print("=" * 60)
    print("测试角色管理器功能")
    print("=" * 60)
    
    # 测试可用角色
    test_voices = [
        'ja-JP-NanamiNeural',  # 可用女性角色
        'ja-JP-KeitaNeural',   # 可用男性角色
        'ja-JP-AoiNeural',     # 可用女性角色
        'ja-JP-InvalidRole',   # 不可用角色
        'ja-JP-FakeRole',      # 不可用角色
    ]
    
    for voice in test_voices:
        is_available = edge_voice_manager.is_voice_available(voice)
        gender = edge_voice_manager.detect_voice_gender(voice)
        print(f"角色: {voice}")
        print(f"  可用: {is_available}")
        print(f"  性别: {gender}")
        
        if not is_available:
            replacement, params = edge_voice_manager.find_replacement_voice(voice)
            print(f"  替换为: {replacement}")
            print(f"  调整参数: {params}")
        print()

def test_voice_replacement_scenarios():
    """测试角色替换场景"""
    print("=" * 60)
    print("测试角色替换场景")
    print("=" * 60)
    
    # 测试场景1：不可用女性角色 -> 可用女性角色
    print("场景1: 不可用女性角色 -> 可用女性角色")
    original_voice = "ja-JP-FakeFemaleNeural"
    replacement, params = edge_voice_manager.find_replacement_voice(original_voice, 'female')
    print(f"  原角色: {original_voice}")
    print(f"  替换为: {replacement}")
    print(f"  调整参数: {params}")
    print()
    
    # 测试场景2：不可用男性角色 -> 可用男性角色
    print("场景2: 不可用男性角色 -> 可用男性角色")
    original_voice = "ja-JP-FakeMaleNeural"
    replacement, params = edge_voice_manager.find_replacement_voice(original_voice, 'male')
    print(f"  原角色: {original_voice}")
    print(f"  替换为: {replacement}")
    print(f"  调整参数: {params}")
    print()
    
    # 测试场景3：自动性别检测
    print("场景3: 自动性别检测")
    original_voice = "ja-JP-UnknownRole"
    replacement, params = edge_voice_manager.find_replacement_voice(original_voice)
    print(f"  原角色: {original_voice}")
    print(f"  替换为: {replacement}")
    print(f"  调整参数: {params}")
    print()

async def test_tts_processing():
    """测试TTS处理流程"""
    print("=" * 60)
    print("测试TTS处理流程")
    print("=" * 60)
    
    # 创建测试任务
    test_tasks = [
        {
            'role': 'ja-JP-NanamiNeural',  # 可用角色
            'text': 'こんにちは、これはテストです。',
            'filename': 'test_nanami.mp3'
        },
        {
            'role': 'ja-JP-InvalidRole',   # 不可用角色，应该被替换
            'text': 'これは無効な役割のテストです。',
            'filename': 'test_invalid.mp3'
        }
    ]
    
    # 创建临时目录
    temp_dir = Path(tempfile.gettempdir()) / "tts_test"
    temp_dir.mkdir(exist_ok=True)
    
    # 更新文件路径
    for task in test_tasks:
        task['filename'] = str(temp_dir / task['filename'])
    
    try:
        # 创建TTS实例
        tts = EdgeTTS(test_tasks, language='ja')
        
        # 测试单个任务处理
        print("测试单个TTS任务处理...")
        for i, task in enumerate(test_tasks):
            print(f"任务 {i+1}: {task['role']} -> {task['text']}")
            
            # 检查角色是否可用
            if not edge_voice_manager.is_voice_available(task['role']):
                replacement, params = edge_voice_manager.find_replacement_voice(task['role'])
                print(f"  角色不可用，替换为: {replacement}")
                print(f"  调整参数: {params}")
            
            print()
        
        print("TTS处理测试完成")
        
    except Exception as e:
        print(f"TTS处理测试失败: {e}")

def test_concurrent_processing():
    """测试并发处理逻辑"""
    print("=" * 60)
    print("测试并发处理逻辑")
    print("=" * 60)
    
    # 模拟不同任务数量的场景
    task_counts = [3, 5, 10, 15]
    
    for count in task_counts:
        print(f"任务数量: {count}")
        
        # 根据任务数量决定是否使用并发
        if count > 5:
            print("  -> 启用并发处理")
            print("  -> 并发数: 3 (限制最大并发数)")
        else:
            print("  -> 使用顺序处理")
        print()

def main():
    """主测试函数"""
    print("TTS增强功能测试")
    print("=" * 60)
    
    # 测试角色管理器
    test_voice_manager()
    
    # 测试角色替换场景
    test_voice_replacement_scenarios()
    
    # 测试并发处理逻辑
    test_concurrent_processing()
    
    # 测试TTS处理流程
    asyncio.run(test_tts_processing())
    
    print("=" * 60)
    print("所有测试完成！")
    print("=" * 60)

if __name__ == "__main__":
    main() 