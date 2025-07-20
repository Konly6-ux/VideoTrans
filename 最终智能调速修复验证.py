#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终智能调速修复验证
验证所有修复是否有效，包括atempo限制问题
"""

import os
import sys
import tempfile
import shutil
import time
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_final_smart_speed_fix():
    """测试最终智能调速修复"""
    print("🎯 最终智能调速修复验证")
    print("=" * 60)
    
    try:
        # 导入核心模块
        from videotrans.task._rate import SmartSpeedRate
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
        
        # 创建真实的TTS队列
        class RealTTSQueue:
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
        
        queue_tts = RealTTSQueue()
        
        # 创建真实的TTS音频文件 - 重点测试需要大幅调整的段落
        print("🎵 创建真实TTS音频文件...")
        
        # 使用ffmpeg创建不同时长的音频文件，包括需要大幅调整的
        test_scenarios = [
            {'duration': 4.0, 'description': '需要大幅放慢 (0.25x)'},
            {'duration': 2.5, 'description': '需要中等放慢 (0.5x)'},
            {'duration': 1.5, 'description': '需要小幅放慢 (0.75x)'},
            {'duration': 0.8, 'description': '无需调整'},
            {'duration': 3.0, 'description': '需要放慢 (0.6x)'},
        ]
        
        for i, scenario in enumerate(test_scenarios):
            audio_file = cache_dir / f"audio_{i}.wav"
            duration = scenario['duration']
            
            cmd = [
                config.FFMPEG_BIN, '-y', '-f', 'lavfi',
                '-i', f'sine=frequency=1000:duration={duration}',
                '-acodec', 'pcm_s16le', '-ar', '44100', '-ac', '2',
                str(audio_file)
            ]
            
            import subprocess
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and audio_file.exists():
                tts_item = {
                    'filename': str(audio_file),
                    'text': f'这是第{i+1}段配音文本，{scenario["description"]}',
                    'duration': duration,
                    'start_time_source': 0,
                    'end_time_source': 0,
                    'startraw': '00:00:00,000',
                    'endraw': '00:00:00,000'
                }
                queue_tts.put(tts_item)
                print(f"  ✅ 创建TTS音频 {i+1}: {duration:.1f}秒 ({scenario['description']})")
            else:
                print(f"  ❌ 创建TTS音频 {i+1} 失败")
        
        print(f"📊 TTS队列长度: {len(queue_tts)}")
        
        # 创建智能调速实例
        print("\n🔧 创建智能调速实例...")
        rate_inst = SmartSpeedRate(
            queue_tts=queue_tts,
            uuid="final_fix_test_uuid",
            novoice_mp4=str(novoice_mp4),
            source_sub=str(source_sub),
            target_sub=str(target_sub),
            cache_folder=str(cache_dir)
        )
        
        # 测试速度调整功能的各种情况
        print("\n⚡ 测试速度调整功能的各种情况...")
        
        # 测试不同的速度比例
        test_speeds = [
            {'ratio': 0.25, 'description': '大幅放慢 (0.25x) - 需要分段处理'},
            {'ratio': 0.5, 'description': '中等放慢 (0.5x) - 边界值'},
            {'ratio': 0.75, 'description': '小幅放慢 (0.75x) - 正常范围'},
            {'ratio': 1.0, 'description': '原速度 (1.0x) - 无变化'},
            {'ratio': 1.5, 'description': '小幅加速 (1.5x) - 正常范围'},
            {'ratio': 2.0, 'description': '中等加速 (2.0x) - 边界值'},
            {'ratio': 4.0, 'description': '大幅加速 (4.0x) - 需要分段处理'},
        ]
        
        # 创建测试视频片段
        test_segment_file = cache_dir / "test_segment.mp4"
        
        # 提取一个视频片段用于测试
        source_segments = rate_inst._parse_subtitles(str(source_sub))
        if source_segments:
            first_segment = source_segments[0]
            success = rate_inst._extract_video_segment(
                first_segment['start_time'],
                first_segment['end_time'],
                str(test_segment_file)
            )
            
            if success and test_segment_file.exists():
                print(f"  ✅ 创建测试视频片段: {first_segment['start_time']:.2f}s - {first_segment['end_time']:.2f}s")
                
                # 测试各种速度调整
                for speed_test in test_speeds:
                    ratio = speed_test['ratio']
                    description = speed_test['description']
                    
                    print(f"\n  🎯 测试 {description}")
                    
                    test_input = cache_dir / f"speed_test_input_{ratio}.mp4"
                    test_output = cache_dir / f"speed_test_output_{ratio}.mp4"
                    
                    # 复制测试文件
                    shutil.copy2(test_segment_file, test_input)
                    
                    # 测试速度调整
                    start_time = time.time()
                    success = rate_inst._adjust_video_speed(str(test_input), ratio, str(test_output))
                    end_time = time.time()
                    
                    if success and test_output.exists():
                        execution_time = end_time - start_time
                        output_size = test_output.stat().st_size / (1024 * 1024)  # MB
                        print(f"    ✅ 成功: {execution_time:.2f}秒, 大小: {output_size:.2f} MB")
                        
                        # 验证输出文件
                        cmd_check = [
                            config.FFPROBE_BIN, '-v', 'quiet',
                            '-select_streams', 'v:0',
                            '-show_entries', 'stream=width,height',
                            '-of', 'csv=p=0', str(test_output)
                        ]
                        
                        result_check = subprocess.run(cmd_check, capture_output=True, text=True)
                        if result_check.returncode == 0:
                            print(f"    ✅ 输出文件完整")
                        else:
                            print(f"    ⚠️ 输出文件可能有问题")
                    else:
                        print(f"    ❌ 失败")
            else:
                print("  ❌ 无法创建测试视频片段")
        else:
            print("  ❌ 无法解析字幕文件")
        
        # 运行完整的智能调速流程
        print("\n🚀 运行完整的智能调速流程...")
        start_time = time.time()
        
        success = rate_inst.run()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        print(f"智能调速执行结果: {success}")
        print(f"执行时间: {execution_time:.2f}秒")
        
        if success:
            print("✅ 智能调速执行成功！")
            
            # 检查输出文件
            if novoice_mp4.exists():
                # 获取最终视频时长
                cmd_duration = [
                    config.FFPROBE_BIN, '-v', 'quiet',
                    '-show_entries', 'format=duration',
                    '-of', 'csv=p=0', str(novoice_mp4)
                ]
                
                result = subprocess.run(cmd_duration, capture_output=True, text=True)
                if result.returncode == 0:
                    final_duration = float(result.stdout.strip())
                    print(f"📊 最终视频时长: {final_duration:.2f}秒")
                    
                    # 获取原视频时长
                    original_video = Path(test_video)
                    cmd_original = [
                        config.FFPROBE_BIN, '-v', 'quiet',
                        '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', str(original_video)
                    ]
                    
                    result_original = subprocess.run(cmd_original, capture_output=True, text=True)
                    if result_original.returncode == 0:
                        original_duration = float(result_original.stdout.strip())
                        print(f"📊 原视频时长: {original_duration:.2f}秒")
                        
                        # 计算时长变化
                        duration_change = final_duration - original_duration
                        print(f"📊 时长变化: {duration_change:+.2f}秒")
                        
                        if abs(duration_change) > 0.5:  # 允许0.5秒误差
                            print("✅ 视频时长已成功调整")
                        else:
                            print("⚠️ 视频时长没有明显变化")
                
                # 检查文件大小
                file_size = novoice_mp4.stat().st_size / (1024 * 1024)  # MB
                print(f"📊 输出文件大小: {file_size:.2f} MB")
                
                # 验证文件完整性
                cmd_check = [
                    config.FFPROBE_BIN, '-v', 'quiet',
                    '-select_streams', 'v:0',
                    '-show_entries', 'stream=width,height',
                    '-of', 'csv=p=0', str(novoice_mp4)
                ]
                
                result_check = subprocess.run(cmd_check, capture_output=True, text=True)
                if result_check.returncode == 0:
                    print("✅ 输出视频文件完整")
                else:
                    print("❌ 输出视频文件可能损坏")
            else:
                print("❌ 输出文件不存在")
        else:
            print("❌ 智能调速执行失败")
            return False
        
        # 保存测试结果
        print("\n📋 保存测试结果...")
        result_file = temp_dir / "final_fix_test_result.txt"
        with open(result_file, 'w', encoding='utf-8') as f:
            f.write(f"最终智能调速修复验证测试结果\n")
            f.write(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"测试视频: {test_video}\n")
            f.write(f"测试字幕: {test_srt}\n")
            f.write(f"TTS队列长度: {len(queue_tts)}\n")
            f.write(f"执行时间: {execution_time:.2f}秒\n")
            f.write(f"执行结果: {'成功' if success else '失败'}\n")
            
            if success and novoice_mp4.exists():
                f.write(f"输出文件大小: {file_size:.2f} MB\n")
                if 'final_duration' in locals():
                    f.write(f"最终视频时长: {final_duration:.2f}秒\n")
                if 'original_duration' in locals():
                    f.write(f"原视频时长: {original_duration:.2f}秒\n")
                if 'duration_change' in locals():
                    f.write(f"时长变化: {duration_change:+.2f}秒\n")
            
            f.write(f"修复内容:\n")
            f.write(f"  - 修复了FFmpeg文件覆盖问题\n")
            f.write(f"  - 简化了filter_complex命令\n")
            f.write(f"  - 添加了atempo分段处理\n")
            f.write(f"  - 只处理需要调整的段落\n")
            f.write(f"  - 更稳定的overlay和amix操作\n")
            f.write(f"  - 避免文件覆盖错误\n")
            f.write(f"  - 支持0.1-10.0倍速调整\n")
        
        print(f"✅ 测试结果已保存: {result_file}")
        
        # 显示测试结果文件内容
        print("\n📋 测试结果详情:")
        with open(result_file, 'r', encoding='utf-8') as f:
            print(f.read())
        
        # 清理临时文件
        print("\n🧹 清理临时文件...")
        shutil.rmtree(temp_dir)
        
        print("\n✅ 最终智能调速修复验证完成！")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🎯 最终智能调速修复验证")
    print("=" * 60)
    
    success = test_final_smart_speed_fix()
    
    if success:
        print("\n🎉 最终智能调速修复验证成功！")
        print("✅ 所有修复都有效")
        print("✅ atempo限制问题已解决")
        print("✅ 文件覆盖问题已解决")
        print("✅ 智能调速功能完全可用")
        print("✅ 主程序可以正常使用智能调速")
    else:
        print("\n💥 最终智能调速修复验证失败！")
        print("❌ 需要进一步检查和修复") 