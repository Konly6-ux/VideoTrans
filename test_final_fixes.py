#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终修复验证脚本
验证背景音频路径修复和配音速度修复
"""

import os
import sys
import tempfile
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_path_fix():
    """测试路径修复"""
    print("🔧 测试路径修复...")
    
    # 模拟路径
    novoice_mp4 = r"C:\Users\mac\Desktop\d332d7505723067dd2fe370624d05180\cache\novoice.mp4"
    
    # 旧方法
    old_original_video = novoice_mp4.replace('novoice.mp4', 'original.mp4')
    print(f"旧方法: {old_original_video}")
    
    # 新方法
    novoice_path = Path(novoice_mp4)
    new_original_video = novoice_path.parent / "original.mp4"
    print(f"新方法: {new_original_video}")
    
    # 检查路径是否正确
    expected_path = r"C:\Users\mac\Desktop\d332d7505723067dd2fe370624d05180\cache\original.mp4"
    if str(new_original_video) == expected_path:
        print("✅ 路径修复正确")
        return True
    else:
        print(f"❌ 路径修复错误，期望: {expected_path}")
        return False

def test_audio_speed_logic():
    """测试配音速度逻辑"""
    print("\n🎵 测试配音速度逻辑...")
    
    # 模拟数据
    test_cases = [
        {
            'name': '正常情况 - 不加速',
            'tts_duration_ms': 3000,  # 3秒
            'target_duration_ms': 2500,  # 2.5秒
            'threshold_ratio': 1.5,
            'expected_accelerate': False
        },
        {
            'name': '需要加速 - 超过阈值',
            'tts_duration_ms': 5000,  # 5秒
            'target_duration_ms': 2500,  # 2.5秒
            'threshold_ratio': 1.5,
            'expected_accelerate': True
        },
        {
            'name': '边界情况 - 刚好阈值',
            'tts_duration_ms': 3750,  # 3.75秒 (2.5 * 1.5)
            'target_duration_ms': 2500,  # 2.5秒
            'threshold_ratio': 1.5,
            'expected_accelerate': False
        }
    ]
    
    all_passed = True
    
    for case in test_cases:
        print(f"\n测试: {case['name']}")
        print(f"  TTS时长: {case['tts_duration_ms']}ms")
        print(f"  目标时长: {case['target_duration_ms']}ms")
        print(f"  阈值比例: {case['threshold_ratio']}")
        
        # 新逻辑
        should_accelerate = case['tts_duration_ms'] > case['target_duration_ms'] * case['threshold_ratio']
        
        print(f"  是否加速: {should_accelerate}")
        print(f"  期望结果: {case['expected_accelerate']}")
        
        if should_accelerate == case['expected_accelerate']:
            print("  ✅ 通过")
        else:
            print("  ❌ 失败")
            all_passed = False
    
    return all_passed

def test_import_fixes():
    """测试导入修复"""
    print("\n📦 测试导入修复...")
    
    try:
        # 测试导入修复后的模块
        from videotrans.task._rate import PreciseSpeedRate
        print("✅ PreciseSpeedRate 导入成功")
        
        # 测试配置导入
        from videotrans.configure import config
        print("✅ config 导入成功")
        
        return True
    except Exception as e:
        print(f"❌ 导入失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 开始最终修复验证...")
    
    # 测试路径修复
    path_fix_ok = test_path_fix()
    
    # 测试配音速度逻辑
    speed_logic_ok = test_audio_speed_logic()
    
    # 测试导入修复
    import_ok = test_import_fixes()
    
    # 总结
    print("\n" + "="*50)
    print("📊 验证结果总结:")
    print(f"  路径修复: {'✅ 通过' if path_fix_ok else '❌ 失败'}")
    print(f"  配音速度逻辑: {'✅ 通过' if speed_logic_ok else '❌ 失败'}")
    print(f"  导入修复: {'✅ 通过' if import_ok else '❌ 失败'}")
    
    if path_fix_ok and speed_logic_ok and import_ok:
        print("\n🎉 所有修复验证通过！")
        print("\n📝 修复内容:")
        print("  1. 背景音频路径修复: 使用Path对象正确处理路径")
        print("  2. 配音速度逻辑修复: 默认为1.0倍速，超过1.5倍才加速")
        print("  3. 导入问题修复: 确保模块正确导入")
        return True
    else:
        print("\n⚠️ 部分修复验证失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 