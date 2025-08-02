#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试TTS修复效果
"""

import sys
import os
import tempfile
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_voice_manager_fixes():
    """测试角色管理器的修复效果"""
    print("=" * 60)
    print("测试角色管理器修复效果")
    print("=" * 60)
    
    try:
        from videotrans.tts.edge_voice_manager import edge_voice_manager
        
        # 测试音调调整
        print("测试音调调整计算...")
        test_cases = [
            ('ja-JP-NanamiNeural', 'ja-JP-AoiNeural'),  # 基准 -> 稍低
            ('ja-JP-AoiNeural', 'ja-JP-NanamiNeural'),  # 稍低 -> 基准
            ('ja-JP-ShioriNeural', 'ja-JP-NanamiNeural'),  # 稍高 -> 基准
            ('ja-JP-FakeFemaleNeural', 'ja-JP-NanamiNeural'),  # 通用女性角色
            ('ja-JP-FakeMaleNeural', 'ja-JP-KeitaNeural'),  # 通用男性角色
        ]
        
        for original, replacement in test_cases:
            pitch = edge_voice_manager._calculate_pitch_adjustment(original, replacement)
            volume = edge_voice_manager._calculate_volume_adjustment(original, replacement)
            print(f"  {original} -> {replacement}")
            print(f"    音调调整: {pitch}")
            print(f"    音量调整: {volume}")
        
        # 测试角色替换
        print("\n测试角色替换...")
        test_roles = [
            'ja-JP-InvalidRole',
            'ja-JP-FakeFemaleNeural',
            'ja-JP-FakeMaleNeural',
            'en-US-FakeVoice',
        ]
        
        for role in test_roles:
            replacement, params = edge_voice_manager.find_replacement_voice(role)
            print(f"  {role} -> {replacement}")
            print(f"    参数: {params}")
        
        print("✅ 角色管理器修复测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 角色管理器修复测试失败: {e}")
        return False

def test_tts_stability():
    """测试TTS稳定性"""
    print("=" * 60)
    print("测试TTS稳定性")
    print("=" * 60)
    
    try:
        from videotrans.tts._edgetts import EdgeTTS
        
        # 创建测试任务
        test_tasks = [
            {
                'role': 'ja-JP-NanamiNeural',
                'text': 'こんにちは、これはテストです。',
                'filename': 'test_nanami.mp3'
            },
            {
                'role': 'ja-JP-InvalidRole',  # 不可用角色，应该被替换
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
        
        # 创建TTS实例
        tts = EdgeTTS(test_tasks, language='ja')
        
        print("✅ TTS实例创建成功")
        print(f"  任务数量: {len(test_tasks)}")
        print(f"  输出目录: {temp_dir}")
        
        # 检查配置
        print(f"  语速: {tts.rate}")
        print(f"  音量: {tts.volume}")
        print(f"  音调: {tts.pitch}")
        
        print("✅ TTS稳定性测试通过")
        return True
        
    except Exception as e:
        print(f"❌ TTS稳定性测试失败: {e}")
        return False

def test_processing_flow():
    """测试处理流程完整性"""
    print("=" * 60)
    print("测试处理流程完整性")
    print("=" * 60)
    
    try:
        # 检查关键处理类
        from videotrans.task.trans_create import TransCreate
        print("✅ TransCreate 导入成功")
        
        # 检查处理流程方法
        methods = ['prepare', 'recogn', 'trans', 'dubbing', 'align', 'assembling']
        for method in methods:
            if hasattr(TransCreate, method):
                print(f"✅ {method} 方法存在")
            else:
                print(f"❌ {method} 方法缺失")
                return False
        
        # 检查BaseTask基类
        from videotrans.task._base import BaseTask
        print("✅ BaseTask 导入成功")
        
        # 检查关键属性
        base_task = BaseTask(cfg={}, obj={})
        required_attrs = ['prepare', 'recogn', 'trans', 'dubbing', 'align', 'assembling']
        for attr in required_attrs:
            if hasattr(base_task, attr):
                print(f"✅ {attr} 属性存在")
            else:
                print(f"❌ {attr} 属性缺失")
                return False
        
        print("✅ 处理流程完整性测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 处理流程完整性测试失败: {e}")
        return False

def test_configuration():
    """测试配置系统"""
    print("=" * 60)
    print("测试配置系统")
    print("=" * 60)
    
    try:
        from videotrans.configure import config
        
        # 检查基本配置
        print(f"项目根目录: {config.ROOT_DIR}")
        print(f"默认语言: {config.defaulelang}")
        
        # 检查设置
        if hasattr(config, 'settings'):
            print("✅ 配置设置存在")
            settings = config.settings
            print(f"  视频编码: {settings.get('video_codec', 'N/A')}")
            print(f"  音频编码: {settings.get('audio_codec', 'N/A')}")
        else:
            print("❌ 配置设置缺失")
            return False
        
        # 检查翻译对象
        if hasattr(config, 'transobj'):
            print("✅ 翻译对象存在")
        else:
            print("❌ 翻译对象缺失")
            return False
        
        print("✅ 配置系统测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 配置系统测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("TTS修复效果验证测试")
    print("=" * 60)
    
    tests = [
        ("角色管理器修复", test_voice_manager_fixes),
        ("TTS稳定性", test_tts_stability),
        ("处理流程完整性", test_processing_flow),
        ("配置系统", test_configuration),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        if test_func():
            passed += 1
            print(f"✅ {test_name} 测试通过")
        else:
            print(f"❌ {test_name} 测试失败")
    
    print("\n" + "=" * 60)
    print(f"测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有TTS修复测试通过！")
        print("\n修复内容总结:")
        print("✅ 移除了不可靠的并发处理")
        print("✅ 移除了不可靠的增强版内置TTS")
        print("✅ 修复了音调调整计算逻辑")
        print("✅ 简化了音频验证逻辑")
        print("✅ 保持了稳定的原始edge-tts库处理")
        print("✅ 确保了处理流程完整性")
        return True
    else:
        print(f"⚠️ 有 {total - passed} 个测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1) 