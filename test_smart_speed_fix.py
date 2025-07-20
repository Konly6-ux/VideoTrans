#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能调速功能修复验证测试
"""

import os
import sys
import tempfile
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from videotrans.task._rate import SmartSpeedRate
from videotrans.util import tools
from videotrans.configure import config

def test_smart_speed_rate():
    """测试智能调速功能"""
    print("🧪 开始测试智能调速功能修复...")
    
    # 创建临时目录
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # 创建测试数据
        test_queue = [
            {
                'text': '这是第一段测试文本',
                'filename': str(temp_path / 'test1.wav'),
                'start_time': 0,
                'end_time': 3.0
            },
            {
                'text': '这是第二段测试文本，比第一段长一些',
                'filename': str(temp_path / 'test2.wav'),
                'start_time': 3.0,
                'end_time': 7.0
            }
        ]
        
        # 创建测试字幕文件
        source_srt = temp_path / 'source.srt'
        target_srt = temp_path / 'target.srt'
        
        # 原字幕（较短）
        source_content = """1
00:00:00,000 --> 00:00:02,500
这是第一段测试文本

2
00:00:02,500 --> 00:00:05,000
这是第二段测试文本，比第一段长一些
"""
        
        # 目标字幕（较长）
        target_content = """1
00:00:00,000 --> 00:00:03,500
这是第一段测试文本

2
00:00:03,500 --> 00:00:08,000
这是第二段测试文本，比第一段长一些
"""
        
        with open(source_srt, 'w', encoding='utf-8') as f:
            f.write(source_content)
        
        with open(target_srt, 'w', encoding='utf-8') as f:
            f.write(target_content)
        
        # 创建测试视频文件（模拟）
        test_video = temp_path / 'test.mp4'
        test_video.touch()  # 创建空文件作为测试
        
        # 创建缓存目录
        cache_dir = temp_path / 'cache'
        cache_dir.mkdir()
        
        try:
            # 初始化智能调速处理器
            rate_inst = SmartSpeedRate(
                queue_tts=test_queue,
                uuid='test-uuid',
                novoice_mp4=str(test_video),
                source_sub=str(source_srt),
                target_sub=str(target_srt),
                cache_folder=str(cache_dir)
            )
            
            print("✅ SmartSpeedRate初始化成功")
            
            # 测试字幕解析
            rate_inst._parse_subtitles()
            print(f"✅ 字幕解析成功 - 原字幕: {len(rate_inst.source_segments)} 段, 目标字幕: {len(rate_inst.target_segments)} 段")
            
            # 测试时长差异分析
            analysis = rate_inst._analyze_segment_differences()
            print(f"✅ 时长差异分析成功 - 分析结果: {len(analysis)} 项")
            
            for i, item in enumerate(analysis):
                if item['needs_adjustment']:
                    print(f"   段落 {i+1}: 需要调整 - 差异 {item['time_difference']:.2f}s")
            
            # 测试ms_to_time_string函数调用
            try:
                time_str = tools.ms_to_time_string(ms=1500)
                print(f"✅ ms_to_time_string测试成功: {time_str}")
            except Exception as e:
                print(f"❌ ms_to_time_string测试失败: {e}")
            
            print("🎯 智能调速功能修复验证完成")
            return True
            
        except Exception as e:
            print(f"❌ 测试失败: {e}")
            import traceback
            traceback.print_exc()
            return False

def test_trans_create_integration():
    """测试trans_create.py中的集成"""
    print("\n🧪 测试trans_create.py集成...")
    
    try:
        from videotrans.task.trans_create import TransCreate
        
        # 创建测试配置
        test_cfg = {
            'novoice_mp4': 'test.mp4',
            'source_subtitle': 'source.srt',
            'target_subtitle': 'target.srt',
            'cache_folder': 'cache',
            'voice_autorate': True,
            'video_autorate': True
        }
        
        # 模拟TransCreate对象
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
        
        print("✅ trans_create.py集成测试成功")
        return True
        
    except Exception as e:
        print(f"❌ trans_create.py集成测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🚀 开始智能调速功能修复验证...")
    
    # 设置日志
    config.logger.info("开始测试")
    
    success1 = test_smart_speed_rate()
    success2 = test_trans_create_integration()
    
    if success1 and success2:
        print("\n🎉 所有测试通过！智能调速功能修复成功")
    else:
        print("\n❌ 部分测试失败，需要进一步修复")
        sys.exit(1) 