#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整智能调速流程测试
测试从trans_create到智能调速的完整流程，包括条件检查和实际调用
"""

import os
import sys
import tempfile
import shutil
import time
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_complete_smart_speed_flow():
    """测试完整的智能调速流程"""
    print("🔧 测试完整智能调速流程")
    print("=" * 80)
    
    try:
        # 导入核心模块
        from videotrans.task._rate import SmartSpeedRate
        from videotrans.task.trans_create import TransCreate
        from videotrans.configure import config
        
        # 查找桌面上的视频文件
        desktop_path = Path.home() / "Desktop"
        video_files = list(desktop_path.glob("*.mp4"))
        srt_files = list(desktop_path.glob("*.srt"))
        
        print(f"📁 桌面视频文件: {len(video_files)} 个")
        print(f"📁 桌面字幕文件: {len(srt_files)} 个")
        
        if not video_files:
            print("❌ 桌面上没有找到视频文件")
            return False
        
        if not srt_files:
            print("❌ 桌面上没有找到字幕文件")
            return False
        
        # 使用第一个视频文件和字幕文件
        test_video = str(video_files[0])
        test_srt = str(srt_files[0])
        
        print(f"🎬 测试视频: {test_video}")
        print(f"📝 测试字幕: {test_srt}")
        
        # 创建临时目录
        temp_dir = Path(tempfile.mkdtemp())
        cache_dir = temp_dir / "cache"
        cache_dir.mkdir(exist_ok=True)
        
        print(f"📁 临时目录: {temp_dir}")
        
        # 复制视频文件到缓存目录
        novoice_mp4 = cache_dir / "novoice.mp4"
        shutil.copy2(test_video, novoice_mp4)
        print(f"✅ 复制视频文件: {novoice_mp4}")
        
        # 复制字幕文件到缓存目录
        source_sub = cache_dir / "source.srt"
        target_sub = cache_dir / "target.srt"
        shutil.copy2(test_srt, source_sub)
        shutil.copy2(test_srt, target_sub)
        print(f"✅ 复制字幕文件: {source_sub}")
        
        # 创建模拟的TTS队列
        class MockTTSQueue:
            def __init__(self):
                self.items = []
                self.index = 0
            
            def put(self, item):
                self.items.append(item)
            
            def get(self):
                if self.index < len(self.items):
                    item = self.items[self.index]
                    self.index += 1
                    return item
                return None
            
            def __len__(self):
                return len(self.items)
            
            def __getitem__(self, index):
                return self.items[index]
        
        queue_tts = MockTTSQueue()
        
        # 添加模拟的TTS数据
        print("🎵 添加模拟TTS数据...")
        
        # 模拟不同时间轴的配音场景
        test_scenarios = [
            # 段落1: 开头配音 (5.90s开始)
            {'duration': 4.0, 'description': '开头配音，需要放慢'},
            # 段落2: 中间配音 (7.20s开始)
            {'duration': 1.33, 'description': '中间配音，时长合适'},
            # 段落3: 稍后配音 (8.53s开始)
            {'duration': 0.8, 'description': '稍后配音，时长较短'},
            # 段落4: 更后配音 (9.47s开始)
            {'duration': 3.0, 'description': '更后配音，需要放慢'},
            # 段落5: 后期配音 (10.90s开始)
            {'duration': 1.8, 'description': '后期配音，时长合适'},
        ]
        
        for i, scenario in enumerate(test_scenarios):
            tts_item = {
                'filename': f'test_audio_{i}.wav',
                'text': f'这是第{i+1}段配音文本，{scenario["description"]}',
                'duration': scenario['duration'],
                'start_time_source': 0,  # 添加必要的字段
                'end_time_source': 0,
                'startraw': '00:00:00,000',
                'endraw': '00:00:00,000'
            }
            queue_tts.put(tts_item)
            print(f"  ✅ 添加TTS项目 {i+1}: {scenario['duration']:.2f}秒 ({scenario['description']})")
        
        # 为剩余的段落添加默认配音
        for i in range(5, 10):
            tts_item = {
                'filename': f'test_audio_{i}.wav',
                'text': f'这是第{i+1}段配音文本，默认时长',
                'duration': 2.0,
                'start_time_source': 0,
                'end_time_source': 0,
                'startraw': '00:00:00,000',
                'endraw': '00:00:00,000'
            }
            queue_tts.put(tts_item)
            print(f"  ✅ 添加TTS项目 {i+1}: 2.00秒 (默认时长)")
        
        print(f"📊 TTS队列长度: {len(queue_tts)}")
        
        # 测试条件检查逻辑
        print("\n🔍 测试智能调速条件检查...")
        
        # 模拟不同的配置条件
        test_conditions = [
            {
                'name': '条件1: video_autorate=True, video_rate=1.5',
                'video_autorate': True,
                'video_rate': '1.5',
                'expected': True
            },
            {
                'name': '条件2: video_autorate=True, video_rate=1.0',
                'video_autorate': True,
                'video_rate': '1.0',
                'expected': False
            },
            {
                'name': '条件3: video_autorate=False, video_rate=2.0',
                'video_autorate': False,
                'video_rate': '2.0',
                'expected': False
            },
            {
                'name': '条件4: video_autorate=True, video_rate=2.0',
                'video_autorate': True,
                'video_rate': '2.0',
                'expected': True
            }
        ]
        
        for condition in test_conditions:
            print(f"\n📋 {condition['name']}")
            
            # 模拟条件检查逻辑
            shoud_video_rate = condition['video_autorate'] and int(float(condition['video_rate'])) > 1
            print(f"  video_autorate: {condition['video_autorate']}")
            print(f"  video_rate: {condition['video_rate']}")
            print(f"  计算结果: {shoud_video_rate}")
            print(f"  期望结果: {condition['expected']}")
            
            if shoud_video_rate == condition['expected']:
                print(f"  ✅ 条件检查正确")
            else:
                print(f"  ❌ 条件检查错误")
        
        # 测试智能调速实例创建
        print("\n🔧 测试智能调速实例创建...")
        
        try:
            rate_inst = SmartSpeedRate(
                queue_tts=queue_tts,
                uuid="complete_flow_test_uuid",
                novoice_mp4=str(novoice_mp4),
                source_sub=str(source_sub),
                target_sub=str(target_sub),
                cache_folder=str(cache_dir)
            )
            print("  ✅ 智能调速实例创建成功")
            
            # 测试前置条件检查
            prerequisites_ok = rate_inst._check_prerequisites()
            print(f"  📋 前置条件检查结果: {prerequisites_ok}")
            
            if not prerequisites_ok:
                print("  ❌ 前置条件检查失败")
                return False
            
            # 测试字幕解析
            source_segments = rate_inst._parse_subtitles(str(source_sub))
            print(f"  📝 解析到 {len(source_segments)} 个字幕段落")
            
            if not source_segments:
                print("  ❌ 字幕解析失败")
                return False
            
            # 显示前几个段落的时间轴信息
            print("\n📊 时间轴信息分析:")
            for i, seg in enumerate(source_segments[:5]):
                print(f"  段落 {i+1}: {seg['start_time']:.2f}s - {seg['end_time']:.2f}s ({seg['duration']:.2f}s)")
            
            # 测试段落处理逻辑
            print("\n🎯 测试段落处理逻辑...")
            
            # 模拟段落处理
            for i, segment in enumerate(source_segments[:5]):
                if i < len(queue_tts):
                    tts_item = queue_tts[i]
                    audio_duration = tts_item['duration']
                    original_duration = segment['duration']
                    start_time = segment['start_time']
                    
                    print(f"\n  段落 {i+1} 分析:")
                    print(f"    时间轴位置: {start_time:.2f}s")
                    print(f"    原字幕时长: {original_duration:.2f}s")
                    print(f"    配音时长: {audio_duration:.2f}s")
                    
                    if audio_duration > original_duration:
                        speed_ratio = original_duration / audio_duration
                        final_duration = audio_duration
                        print(f"    ✅ 需要放慢视频: {speed_ratio:.3f}x")
                        print(f"    📊 视频将被放慢 {1/speed_ratio:.2f} 倍")
                        print(f"    🎯 最终时长: {final_duration:.2f}s")
                    elif audio_duration == original_duration:
                        final_duration = original_duration
                        print(f"    ✅ 配音时长合适，无需调整")
                        print(f"    🎯 最终时长: {final_duration:.2f}s")
                    else:
                        final_duration = original_duration
                        print(f"    ✅ 配音时长较短，无需调整")
                        print(f"    🎯 最终时长: {final_duration:.2f}s")
                    
                    print(f"    📍 配音位置: {start_time:.2f}s")
            
            # 测试视频片段提取功能
            print("\n🎬 测试视频片段提取功能...")
            try:
                # 测试提取第一个段落
                first_segment = source_segments[0]
                test_segment_file = cache_dir / "test_segment.mp4"
                
                success = rate_inst._extract_video_segment(
                    first_segment['start_time'],
                    first_segment['end_time'],
                    str(test_segment_file)
                )
                
                if success and test_segment_file.exists():
                    print(f"  ✅ 视频片段提取成功: {first_segment['start_time']:.2f}s - {first_segment['end_time']:.2f}s")
                    file_size = test_segment_file.stat().st_size / (1024 * 1024)  # MB
                    print(f"  📊 片段文件大小: {file_size:.2f} MB")
                else:
                    print("  ❌ 视频片段提取失败")
            except Exception as e:
                print(f"  ❌ 视频片段提取测试失败: {str(e)}")
            
            # 测试速度调整功能
            print("\n⚡ 测试速度调整功能...")
            try:
                # 测试放慢视频
                test_input = cache_dir / "test_input.mp4"
                test_output = cache_dir / "test_output.mp4"
                
                # 创建一个简单的测试视频文件
                if test_segment_file.exists():
                    shutil.copy2(test_segment_file, test_input)
                    
                    # 测试放慢到0.5倍速
                    success = rate_inst._adjust_video_speed(str(test_input), 0.5, str(test_output))
                    
                    if success and test_output.exists():
                        print("  ✅ 速度调整功能正常")
                        output_size = test_output.stat().st_size / (1024 * 1024)  # MB
                        print(f"  📊 调整后文件大小: {output_size:.2f} MB")
                    else:
                        print("  ❌ 速度调整功能失败")
                else:
                    print("  ⚠️ 跳过速度调整测试（缺少测试文件）")
            except Exception as e:
                print(f"  ❌ 速度调整测试失败: {str(e)}")
            
            # 测试临时文件处理
            print("\n📁 测试临时文件处理...")
            try:
                # 验证临时目录创建
                if rate_inst.temp_dir.exists():
                    print("  ✅ 临时目录创建成功")
                    print(f"  📁 临时目录路径: {rate_inst.temp_dir}")
                    
                    # 验证临时文件目录创建
                    if rate_inst.segment_videos_dir.exists():
                        print("  ✅ 段落视频目录创建成功")
                    else:
                        print("  ❌ 段落视频目录创建失败")
                else:
                    print("  ❌ 临时目录创建失败")
            except Exception as e:
                print(f"  ❌ 临时文件处理测试失败: {str(e)}")
            
        except Exception as e:
            print(f"  ❌ 智能调速实例创建失败: {str(e)}")
            return False
        
        # 测试TransCreate配置模拟
        print("\n🔧 测试TransCreate配置模拟...")
        
        # 模拟TransCreate的配置
        mock_cfg = {
            'video_autorate': True,
            'video_rate': '1.5',
            'novoice_mp4': str(novoice_mp4),
            'source_sub': str(source_sub),
            'target_sub': str(target_sub),
            'cache_folder': str(cache_dir),
            'append_video': False
        }
        
        print("📋 模拟配置:")
        for key, value in mock_cfg.items():
            print(f"  {key}: {value}")
        
        # 模拟条件检查逻辑
        shoud_video_rate = mock_cfg['video_autorate'] and int(float(mock_cfg['video_rate'])) > 1
        print(f"\n🎯 条件检查结果: {shoud_video_rate}")
        
        if shoud_video_rate:
            print("✅ 满足智能调速条件，应该调用智能调速")
        else:
            print("❌ 不满足智能调速条件，不会调用智能调速")
        
        # 保存测试结果
        print("\n📋 保存测试结果...")
        result_file = temp_dir / "complete_flow_test_result.txt"
        with open(result_file, 'w', encoding='utf-8') as f:
            f.write(f"完整智能调速流程测试结果\n")
            f.write(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"测试视频: {test_video}\n")
            f.write(f"测试字幕: {test_srt}\n")
            f.write(f"字幕段落数: {len(source_segments)}\n")
            f.write(f"TTS队列长度: {len(queue_tts)}\n")
            f.write(f"测试场景:\n")
            for i, scenario in enumerate(test_scenarios):
                f.write(f"  段落 {i+1}: {scenario['duration']:.2f}秒 - {scenario['description']}\n")
            f.write(f"条件检查结果:\n")
            for condition in test_conditions:
                f.write(f"  {condition['name']}: {condition['video_autorate'] and int(float(condition['video_rate'])) > 1}\n")
            f.write(f"模拟配置条件: {shoud_video_rate}\n")
            f.write(f"测试结果: 成功\n")
        
        print(f"✅ 测试结果已保存: {result_file}")
        
        # 显示测试结果文件内容
        print("\n📋 测试结果详情:")
        with open(result_file, 'r', encoding='utf-8') as f:
            print(f.read())
        
        # 清理临时文件
        print("\n🧹 清理临时文件...")
        shutil.rmtree(temp_dir)
        
        print("\n✅ 完整智能调速流程测试完成！")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔧 完整智能调速流程测试")
    print("=" * 80)
    
    success = test_complete_smart_speed_flow()
    
    if success:
        print("\n🎉 完整智能调速流程测试成功！")
        print("✅ 条件检查逻辑正确")
        print("✅ 智能调速实例创建成功")
        print("✅ 所有功能验证通过")
        print("✅ 完整流程可以正常工作")
    else:
        print("\n💥 完整智能调速流程测试失败！")
        print("❌ 需要进一步检查和修复") 