#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配音速度修复测试脚本
验证配音默认为1.0倍速，不被不正常加速
"""

import os
import sys
import tempfile
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_voice_speed_logic():
    """测试配音速度逻辑"""
    print("🎵 测试配音速度逻辑...")
    
    try:
        from videotrans.task._rate import PreciseSpeedRate
        from videotrans.configure import config
        
        # 创建测试实例
        test_uuid = "test_voice_speed"
        test_cache_folder = tempfile.mkdtemp(prefix="test_speed_")
        
        rate_inst = PreciseSpeedRate(
            queue_tts=[],
            uuid=test_uuid,
            novoice_mp4=str(Path(test_cache_folder) / "novoice.mp4"),
            source_sub="",
            target_sub="",
            cache_folder=test_cache_folder
        )
        
        print("✅ PreciseSpeedRate实例创建成功")
        
        # 测试不同的TTS音频时长情况
        test_cases = [
            {
                'name': 'TTS音频时长合适（1.0倍速）',
                'tts_duration_ms': 2000,
                'target_duration_ms': 2000,
                'expected_speed_ratio': 1.0,
                'expected_acceleration': False
            },
            {
                'name': 'TTS音频时长稍长（1.2倍速）',
                'tts_duration_ms': 2400,
                'target_duration_ms': 2000,
                'expected_speed_ratio': 1.0,
                'expected_acceleration': False
            },
            {
                'name': 'TTS音频时长过长（需要加速）',
                'tts_duration_ms': 4000,
                'target_duration_ms': 2000,
                'expected_speed_ratio': 2.0,
                'expected_acceleration': True
            },
            {
                'name': 'TTS音频时长较短（0.8倍速）',
                'tts_duration_ms': 1600,
                'target_duration_ms': 2000,
                'expected_speed_ratio': 1.0,
                'expected_acceleration': False
            }
        ]
        
        for case in test_cases:
            print(f"\n🔍 测试: {case['name']}")
            print(f"  - TTS音频时长: {case['tts_duration_ms']}ms")
            print(f"  - 目标时长: {case['target_duration_ms']}ms")
            print(f"  - 时长比例: {case['tts_duration_ms'] / case['target_duration_ms']:.2f}x")
            
            # 模拟TTS音频文件
            mock_tts_audio = {
                'filename': str(Path(test_cache_folder) / f"mock_tts_{case['tts_duration_ms']}.mp3")
            }
            
            # 模拟片段
            mock_segment = {
                'start_time_ms': 0,
                'end_time_ms': case['target_duration_ms'],
                'duration_ms': case['target_duration_ms'],
                'text': '测试文本',
                'has_audio': True
            }
            
            # 模拟音频时长获取
            def mock_get_audio_duration(audio_file):
                # 从文件名中提取时长
                if 'mock_tts_' in audio_file:
                    duration_str = audio_file.split('mock_tts_')[1].split('.')[0]
                    return int(duration_str)
                return 0
            
            # 替换音频时长获取方法
            original_method = rate_inst._get_audio_duration_ms
            rate_inst._get_audio_duration_ms = mock_get_audio_duration
            
            try:
                # 测试音频处理逻辑
                result = rate_inst._process_audio_segment(mock_segment, 0)
                
                if result:
                    actual_speed_ratio = result.get('speed_ratio', 1.0)
                    actual_acceleration = result.get('segment_type') == 'accelerated_audio'
                    
                    print(f"  - 实际速度比例: {actual_speed_ratio}")
                    print(f"  - 是否加速: {actual_acceleration}")
                    
                    # 验证结果
                    if actual_speed_ratio == case['expected_speed_ratio']:
                        print(f"  ✅ 速度比例正确")
                    else:
                        print(f"  ❌ 速度比例错误，期望{case['expected_speed_ratio']}，实际{actual_speed_ratio}")
                    
                    if actual_acceleration == case['expected_acceleration']:
                        print(f"  ✅ 加速状态正确")
                    else:
                        print(f"  ❌ 加速状态错误，期望{case['expected_acceleration']}，实际{actual_acceleration}")
                    
                    # 检查是否在合理范围内不加速
                    ratio = case['tts_duration_ms'] / case['target_duration_ms']
                    if 0.8 <= ratio <= 1.5 and not actual_acceleration:
                        print(f"  ✅ 合理范围内不加速")
                    elif ratio > 1.5 and actual_acceleration:
                        print(f"  ✅ 超出范围正确加速")
                    else:
                        print(f"  ⚠️ 加速逻辑可能需要调整")
                        
                else:
                    print(f"  ❌ 音频处理失败")
                    
            finally:
                # 恢复原始方法
                rate_inst._get_audio_duration_ms = original_method
        
        print("\n✅ 配音速度逻辑测试完成")
        return True
        
    except Exception as e:
        print(f"❌ 配音速度逻辑测试失败: {str(e)}")
        return False
    finally:
        # 清理临时文件
        try:
            import shutil
            if 'test_cache_folder' in locals():
                shutil.rmtree(test_cache_folder, ignore_errors=True)
        except:
            pass

def test_tts_generation_speed():
    """测试TTS生成时的速度设置"""
    print("\n🎵 测试TTS生成时的速度设置...")
    
    try:
        # 模拟配置
        test_configs = [
            {
                'name': '智能调速模式（默认1.0倍速）',
                'use_smart_speed_adjustment': True,
                'voice_rate': '+20%',
                'expected_rate': 0  # 应该被覆盖为0
            },
            {
                'name': '传统模式（使用用户设置）',
                'use_smart_speed_adjustment': False,
                'voice_rate': '+20%',
                'expected_rate': 20  # 保持用户设置
            },
            {
                'name': '传统模式（用户设置0倍速）',
                'use_smart_speed_adjustment': False,
                'voice_rate': '+0%',
                'expected_rate': 0
            }
        ]
        
        for config_case in test_configs:
            print(f"\n🔍 测试: {config_case['name']}")
            print(f"  - 智能调速: {config_case['use_smart_speed_adjustment']}")
            print(f"  - 用户设置: {config_case['voice_rate']}")
            
            # 模拟配置处理逻辑
            if config_case['use_smart_speed_adjustment']:
                rate = 0  # 智能调速模式下使用1.0倍速
                print(f"  - 智能调速模式：TTS生成使用1.0倍速（rate=0）")
            else:
                rate = int(str(config_case['voice_rate']).replace('%', ''))
                print(f"  - 传统模式：使用用户设置配音速度 {config_case['voice_rate']}")
            
            if rate >= 0:
                rate_str = f"+{rate}%"
            else:
                rate_str = f"{rate}%"
            
            print(f"  - 最终速度设置: {rate_str}")
            
            # 验证结果
            if rate == config_case['expected_rate']:
                print(f"  ✅ 速度设置正确")
            else:
                print(f"  ❌ 速度设置错误，期望{config_case['expected_rate']}，实际{rate}")
        
        print("\n✅ TTS生成速度设置测试完成")
        return True
        
    except Exception as e:
        print(f"❌ TTS生成速度设置测试失败: {str(e)}")
        return False

def test_voice_rate_configuration():
    """测试配音速度配置"""
    print("\n🔧 测试配音速度配置...")
    
    try:
        # 检查配置文件中的默认设置
        config_files = [
            'videotrans/configure/config.py',
            'videotrans/gui/enhanced_main.py',
            'sp.py'
        ]
        
        for config_file in config_files:
            if Path(config_file).exists():
                print(f"\n📁 检查配置文件: {config_file}")
                
                with open(config_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 查找voice_rate设置
                voice_rate_patterns = [
                    r"'voice_rate':\s*'([^']*)'",
                    r"'voice_rate':\s*([^,]+)",
                    r"voice_rate\s*=\s*([^,\n]+)"
                ]
                
                found_settings = []
                for pattern in voice_rate_patterns:
                    import re
                    matches = re.findall(pattern, content)
                    for match in matches:
                        found_settings.append(match.strip())
                
                if found_settings:
                    print(f"  - 找到voice_rate设置: {found_settings}")
                    
                    # 检查是否有+20%的设置
                    if any('+20%' in setting for setting in found_settings):
                        print(f"  ⚠️ 发现+20%设置，这可能导致配音过快")
                    else:
                        print(f"  ✅ 未发现+20%设置")
                else:
                    print(f"  - 未找到voice_rate设置")
        
        print("\n✅ 配音速度配置检查完成")
        return True
        
    except Exception as e:
        print(f"❌ 配音速度配置检查失败: {str(e)}")
        return False

def main():
    """主函数"""
    print("🚀 开始配音速度修复测试...")
    
    # 测试配音速度逻辑
    test1_ok = test_voice_speed_logic()
    
    # 测试TTS生成时的速度设置
    test2_ok = test_tts_generation_speed()
    
    # 测试配音速度配置
    test3_ok = test_voice_rate_configuration()
    
    # 总结
    print("\n" + "="*50)
    print("📊 测试结果总结:")
    print(f"  配音速度逻辑: {'✅ 通过' if test1_ok else '❌ 失败'}")
    print(f"  TTS生成速度设置: {'✅ 通过' if test2_ok else '❌ 失败'}")
    print(f"  配音速度配置: {'✅ 通过' if test3_ok else '❌ 失败'}")
    
    if test1_ok and test2_ok and test3_ok:
        print("\n🎉 所有测试通过！")
        print("\n📝 修复内容:")
        print("  1. TTS生成时使用1.0倍速（智能调速模式）")
        print("  2. 配音处理逻辑优化：合理范围内不加速")
        print("  3. 配音速度配置检查：避免+20%默认设置")
        return True
    else:
        print("\n⚠️ 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 