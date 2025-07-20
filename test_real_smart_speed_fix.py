#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
真实智能调速修复验证测试
使用桌面上的真实视频和字幕文件测试修复后的智能调速功能
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_real_smart_speed_fix():
    """测试修复后的智能调速功能"""
    print("🔧 测试修复后的智能调速功能...")
    
    try:
        from videotrans.task._rate import SmartSpeedRate
        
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
        
        # 复制视频文件到缓存目录
        novoice_mp4 = cache_dir / "novoice.mp4"
        shutil.copy2(test_video, novoice_mp4)
        
        # 复制字幕文件到缓存目录
        source_sub = cache_dir / "source.srt"
        target_sub = cache_dir / "target.srt"
        shutil.copy2(test_srt, source_sub)
        shutil.copy2(test_srt, target_sub)
        
        # 创建模拟的TTS队列
        class MockQueue:
            def __init__(self):
                self.items = []
            
            def put(self, item):
                self.items.append(item)
            
            def get(self):
                return self.items.pop(0) if self.items else None
            
            def __len__(self):
                return len(self.items)
            
            def __getitem__(self, index):
                return self.items[index]
        
        queue_tts = MockQueue()
        
        # 添加模拟的TTS数据
        for i in range(10):  # 添加10个模拟的TTS项目
            queue_tts.put({
                'filename': f'test_audio_{i}.wav',
                'text': f'这是第{i+1}段配音文本',
                'duration': 2.0 + (i % 3) * 0.5  # 模拟不同的配音时长
            })
        
        # 创建智能调速实例
        rate_inst = SmartSpeedRate(
            queue_tts=queue_tts,
            uuid="test_uuid",
            novoice_mp4=str(novoice_mp4),
            source_sub=str(source_sub),
            target_sub=str(target_sub),
            cache_folder=str(cache_dir)
        )
        
        # 测试前置条件检查
        print("\n🔍 测试前置条件检查...")
        prerequisites_ok = rate_inst._check_prerequisites()
        print(f"前置条件检查结果: {prerequisites_ok}")
        
        if not prerequisites_ok:
            print("❌ 前置条件检查失败")
            return False
        
        # 测试字幕解析
        print("\n📝 测试字幕解析...")
        source_segments = rate_inst._parse_subtitles(str(source_sub))
        print(f"解析到 {len(source_segments)} 个字幕段落")
        
        if not source_segments:
            print("❌ 字幕解析失败")
            return False
        
        # 显示前几个段落的信息
        for i, seg in enumerate(source_segments[:5]):
            print(f"  段落 {i+1}: {seg['start_time']:.2f}s - {seg['end_time']:.2f}s ({seg['duration']:.2f}s)")
        
        # 测试目标段落创建
        print("\n🎯 测试目标段落创建...")
        target_segments = rate_inst._create_target_segments_from_subtitles(source_segments)
        print(f"创建了 {len(target_segments)} 个目标段落")
        
        if not target_segments:
            print("❌ 目标段落创建失败")
            return False
        
        # 显示前几个目标段落的信息
        for i, seg in enumerate(target_segments[:5]):
            print(f"  目标段落 {i+1}: {seg['start_time']:.2f}s - {seg['end_time']:.2f}s ({seg['duration']:.2f}s)")
        
        # 测试视频时长获取
        print("\n📊 测试视频时长获取...")
        video_duration = rate_inst._get_video_duration(str(novoice_mp4))
        print(f"视频时长: {video_duration:.2f}秒")
        
        if video_duration <= 0:
            print("❌ 无法获取视频时长")
            return False
        
        # 测试智能调速算法
        print("\n🎯 测试智能调速算法...")
        
        # 计算关键参数
        first_dubbing_segment = None
        for seg in target_segments:
            if seg.get('audio_file') and seg['duration'] > 0:
                first_dubbing_segment = seg
                break
        
        if first_dubbing_segment:
            dubbing_start_time = first_dubbing_segment['start_time']
            total_dubbing_duration = sum(seg['duration'] for seg in target_segments)
            target_video_duration = dubbing_start_time + total_dubbing_duration
            speed_ratio = video_duration / target_video_duration
            
            print(f"  配音开始时间: {dubbing_start_time:.2f}秒")
            print(f"  配音总时长: {total_dubbing_duration:.2f}秒")
            print(f"  目标视频时长: {target_video_duration:.2f}秒")
            print(f"  计算速度比例: {speed_ratio:.6f}")
            
            # 验证速度比例是否合理
            if 0.1 <= speed_ratio <= 10:
                print("  ✅ 速度比例合理")
            else:
                print(f"  ⚠️ 速度比例异常: {speed_ratio:.3f}")
        else:
            print("  ⚠️ 没有找到配音段落")
        
        # 测试完整的智能调速流程
        print("\n🚀 测试完整的智能调速流程...")
        success = rate_inst.run()
        print(f"智能调速执行结果: {success}")
        
        if success:
            print("✅ 智能调速测试成功！")
            
            # 检查输出文件
            if novoice_mp4.exists():
                final_duration = rate_inst._get_video_duration(str(novoice_mp4))
                print(f"📊 最终视频时长: {final_duration:.2f}秒")
                
                # 计算时长变化
                duration_change = final_duration - video_duration
                print(f"📊 时长变化: {duration_change:+.2f}秒")
                
                # 验证是否符合预期
                if abs(duration_change) > 0.1:  # 允许0.1秒误差
                    print("✅ 视频时长已成功调整")
                else:
                    print("⚠️ 视频时长没有明显变化")
        else:
            print("❌ 智能调速测试失败")
            return False
        
        # 清理临时文件
        shutil.rmtree(temp_dir)
        
        print("\n✅ 所有测试通过！")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_real_smart_speed_fix()
    if success:
        print("\n🎉 智能调速功能修复验证成功！")
    else:
        print("\n💥 智能调速功能修复验证失败！") 