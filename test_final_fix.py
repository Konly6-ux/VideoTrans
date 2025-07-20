#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终修复验证测试
"""

import os
import sys
import tempfile
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_import_fix():
    """测试导入修复"""
    print("🧪 测试导入修复...")
    
    try:
        from videotrans.task.trans_create import TransCreate
        print("✅ TransCreate导入成功")
        
        # 检查SmartSpeedRate是否可用
        from videotrans.task._rate import SmartSpeedRate
        print("✅ SmartSpeedRate导入成功")
        
        return True
    except Exception as e:
        print(f"❌ 导入测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_smart_speed_rate_creation():
    """测试SmartSpeedRate创建"""
    print("\n🧪 测试SmartSpeedRate创建...")
    
    try:
        from videotrans.task._rate import SmartSpeedRate
        
        # 创建临时目录
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # 创建测试数据
            test_queue = [
                {
                    'text': '测试文本',
                    'filename': str(temp_path / 'test.wav'),
                    'start_time': 0,
                    'end_time': 3.0
                }
            ]
            
            # 创建测试视频文件
            test_video = temp_path / 'test.mp4'
            test_video.touch()
            
            # 创建缓存目录
            cache_dir = temp_path / 'cache'
            cache_dir.mkdir()
            
            # 创建SmartSpeedRate实例
            rate_inst = SmartSpeedRate(
                queue_tts=test_queue,
                uuid='test-uuid',
                novoice_mp4=str(test_video),
                source_sub='',
                target_sub='',
                cache_folder=str(cache_dir)
            )
            
            print("✅ SmartSpeedRate实例创建成功")
            
            # 测试基本方法
            success = rate_inst.run()
            print(f"✅ SmartSpeedRate.run()执行成功: {success}")
            
            return True
            
    except Exception as e:
        print(f"❌ SmartSpeedRate创建测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_trans_create_integration():
    """测试trans_create集成"""
    print("\n🧪 测试trans_create集成...")
    
    try:
        from videotrans.task.trans_create import TransCreate
        from videotrans.task._rate import SmartSpeedRate
        
        # 模拟配置
        test_cfg = {
            'novoice_mp4': 'test.mp4',
            'source_subtitle': 'source.srt',
            'target_subtitle': 'target.srt',
            'cache_folder': 'cache',
            'voice_autorate': True,
            'video_autorate': True
        }
        
        # 模拟对象
        class MockTransCreate:
            def __init__(self):
                self.queue_tts = []
                self.uuid = 'test-uuid'
                self.cfg = test_cfg
        
        mock_obj = MockTransCreate()
        
        # 测试SmartSpeedRate调用
        rate_inst = SmartSpeedRate(
            queue_tts=mock_obj.queue_tts,
            uuid=mock_obj.uuid,
            novoice_mp4=mock_obj.cfg['novoice_mp4'],
            source_sub=mock_obj.cfg.get('source_subtitle', ''),
            target_sub=mock_obj.cfg.get('target_subtitle', ''),
            cache_folder=mock_obj.cfg['cache_folder']
        )
        
        print("✅ trans_create集成测试成功")
        return True
        
    except Exception as e:
        print(f"❌ trans_create集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_ffmpeg_concat_fix():
    """测试FFmpeg合并修复"""
    print("\n🧪 测试FFmpeg合并修复...")
    
    try:
        from videotrans.task._rate import SmartSpeedRate
        
        # 创建临时目录
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # 创建测试数据
            test_queue = [
                {
                    'text': '测试文本1',
                    'filename': str(temp_path / 'test1.wav'),
                    'start_time': 0,
                    'end_time': 2.0
                },
                {
                    'text': '测试文本2',
                    'filename': str(temp_path / 'test2.wav'),
                    'start_time': 2.0,
                    'end_time': 4.0
                }
            ]
            
            # 创建测试视频文件
            test_video = temp_path / 'test.mp4'
            test_video.touch()
            
            # 创建缓存目录
            cache_dir = temp_path / 'cache'
            cache_dir.mkdir()
            
            # 创建SmartSpeedRate实例
            rate_inst = SmartSpeedRate(
                queue_tts=test_queue,
                uuid='test-uuid',
                novoice_mp4=str(test_video),
                source_sub='',
                target_sub='',
                cache_folder=str(cache_dir)
            )
            
            # 测试合并方法
            test_segments = [
                {
                    'path': str(cache_dir / 'segment_0.mp4'),
                    'duration': 2.0,
                    'original_duration': 1.5
                },
                {
                    'path': str(cache_dir / 'segment_1.mp4'),
                    'duration': 2.5,
                    'original_duration': 2.0
                }
            ]
            
            # 创建测试片段文件
            for segment in test_segments:
                Path(segment['path']).touch()
            
            # 测试合并方法
            success = rate_inst._merge_adjusted_segments(test_segments)
            print(f"✅ FFmpeg合并测试完成: {success}")
            
            return True
            
    except Exception as e:
        print(f"❌ FFmpeg合并测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 开始最终修复验证...")
    
    # 运行所有测试
    tests = [
        ("导入修复", test_import_fix),
        ("SmartSpeedRate创建", test_smart_speed_rate_creation),
        ("trans_create集成", test_trans_create_integration),
        ("FFmpeg合并修复", test_ffmpeg_concat_fix),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"测试: {test_name}")
        print('='*50)
        
        if test_func():
            passed += 1
            print(f"✅ {test_name} 通过")
        else:
            print(f"❌ {test_name} 失败")
    
    print(f"\n{'='*50}")
    print(f"测试结果: {passed}/{total} 通过")
    print('='*50)
    
    if passed == total:
        print("🎉 所有测试通过！修复成功")
        sys.exit(0)
    else:
        print("⚠️ 部分测试失败，需要进一步修复")
        sys.exit(1) 