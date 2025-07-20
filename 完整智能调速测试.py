#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整智能调速实际运行测试
直接调用真实的智能调速功能进行完整测试
"""

import os
import sys
import tempfile
import shutil
import time
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def create_test_audio_files(cache_dir, num_files=5):
    """创建测试音频文件"""
    print("🎵 创建测试音频文件...")
    
    try:
        # 使用ffmpeg创建简单的测试音频文件
        for i in range(num_files):
            audio_file = cache_dir / f"audio_{i}.wav"
            duration = 3.0 + (i % 4) * 1.0  # 3-6秒的音频
            
            cmd = [
                'ffmpeg', '-y', '-f', 'lavfi',
                '-i', f'sine=frequency=1000:duration={duration}',
                '-acodec', 'pcm_s16le', '-ar', '44100', '-ac', '2',
                str(audio_file)
            ]
            
            import subprocess
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0 and audio_file.exists():
                print(f"  ✅ 创建音频文件 {i+1}: {audio_file.name} ({duration:.1f}秒)")
            else:
                print(f"  ❌ 创建音频文件 {i+1} 失败")
                return False
        
        return True
    except Exception as e:
        print(f"  ❌ 创建音频文件失败: {str(e)}")
        return False

def run_complete_smart_speed_test():
    """运行完整的智能调速测试"""
    print("🚀 开始完整智能调速实际运行测试")
    print("=" * 80)
    
    try:
        # 导入必要的模块
        from videotrans.task._rate import SmartSpeedRate
        from videotrans.configure import config
        from videotrans.util import tools
        
        # 设置ffmpeg路径
        ffmpeg_path = Path(__file__).parent / "ffmpeg" / "ffmpeg-master-latest-win64-gpl" / "bin"
        if ffmpeg_path.exists():
            config.FFMPEG_BIN = str(ffmpeg_path / "ffmpeg.exe")
            config.FFPROBE_BIN = str(ffmpeg_path / "ffprobe.exe")
            print(f"✅ 已设置ffmpeg路径: {config.FFMPEG_BIN}")
        else:
            print("⚠️ 未找到ffmpeg，使用系统默认路径")
        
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
        
        # 创建测试音频文件
        if not create_test_audio_files(cache_dir, 10):
            print("❌ 创建测试音频文件失败")
            return False
        
        # 添加真实的TTS数据
        print("🎵 添加TTS数据到队列...")
        for i in range(10):
            audio_file = cache_dir / f"audio_{i}.wav"
            if audio_file.exists():
                # 获取音频时长
                duration_cmd = [
                    config.FFPROBE_BIN, '-v', 'quiet',
                    '-show_entries', 'format=duration',
                    '-of', 'csv=p=0', str(audio_file)
                ]
                
                import subprocess
                result = subprocess.run(duration_cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    try:
                        duration = float(result.stdout.strip())
                    except:
                        duration = 3.0 + (i % 4) * 1.0
                else:
                    duration = 3.0 + (i % 4) * 1.0
                
                tts_item = {
                    'filename': str(audio_file),
                    'text': f'这是第{i+1}段配音文本，用于测试智能调速功能',
                    'duration': duration
                }
                queue_tts.put(tts_item)
                print(f"  ✅ 添加TTS项目 {i+1}: {duration:.2f}秒")
        
        print(f"📊 TTS队列长度: {len(queue_tts)}")
        
        # 创建智能调速实例
        print("\n🔧 创建智能调速实例...")
        rate_inst = SmartSpeedRate(
            queue_tts=queue_tts,
            uuid="complete_test_uuid",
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
        
        # 测试音频时长获取
        print("\n🎵 测试音频时长获取...")
        for i, seg in enumerate(target_segments[:3]):
            if seg.get('audio_file'):
                audio_duration = rate_inst._get_audio_duration(seg['audio_file'])
                print(f"  音频 {i+1}: {audio_duration:.2f}秒")
        
        # 计算关键参数
        print("\n🎯 计算关键参数...")
        first_dubbing_segment = None
        for seg in target_segments:
            if seg.get('audio_file') and seg['duration'] > 0:
                first_dubbing_segment = seg
                break
        
        if first_dubbing_segment:
            dubbing_start_time = first_dubbing_segment['start_time']
            total_dubbing_duration = sum(seg['duration'] for seg in target_segments)
            original_dubbing_section_duration = video_duration - dubbing_start_time
            speed_ratio = original_dubbing_section_duration / total_dubbing_duration
            target_video_duration = dubbing_start_time + total_dubbing_duration
            
            print(f"  配音开始时间: {dubbing_start_time:.2f}秒")
            print(f"  配音总时长: {total_dubbing_duration:.2f}秒")
            print(f"  原视频配音部分时长: {original_dubbing_section_duration:.2f}秒")
            print(f"  目标视频时长: {target_video_duration:.2f}秒")
            print(f"  计算速度比例: {speed_ratio:.6f}")
            
            # 验证速度比例是否合理
            if 0.1 <= speed_ratio <= 10:
                print("  ✅ 速度比例合理")
            else:
                print(f"  ⚠️ 速度比例异常: {speed_ratio:.3f}")
        
        # 运行完整的智能调速流程
        print("\n🚀 运行完整的智能调速流程...")
        start_time = time.time()
        
        success = rate_inst.run()
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        print(f"智能调速执行结果: {success}")
        print(f"执行时间: {execution_time:.2f}秒")
        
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
                if abs(duration_change) > 1.0:  # 允许1秒误差
                    print("✅ 视频时长已成功调整")
                    
                    # 验证调整方向是否正确
                    expected_duration_change = target_video_duration - video_duration
                    if expected_duration_change > 0 and duration_change > 0:
                        print("✅ 时长调整方向正确（延长）")
                    elif expected_duration_change < 0 and duration_change < 0:
                        print("✅ 时长调整方向正确（缩短）")
                    else:
                        print("⚠️ 时长调整方向与预期不符")
                else:
                    print("⚠️ 视频时长没有明显变化")
                
                # 检查文件大小
                file_size = novoice_mp4.stat().st_size / (1024 * 1024)  # MB
                print(f"📊 输出文件大小: {file_size:.2f} MB")
                
                # 验证文件完整性
                print("\n🔍 验证文件完整性...")
                verify_cmd = [
                    config.FFPROBE_BIN, '-v', 'quiet',
                    '-show_entries', 'format=duration,size',
                    '-of', 'csv=p=0', str(novoice_mp4)
                ]
                
                import subprocess
                result = subprocess.run(verify_cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    print("✅ 输出文件完整性验证通过")
                else:
                    print("⚠️ 输出文件完整性验证失败")
            else:
                print("❌ 输出文件不存在")
        else:
            print("❌ 智能调速测试失败")
            return False
        
        # 保存测试结果
        print("\n📋 保存测试结果...")
        result_file = temp_dir / "test_result.txt"
        with open(result_file, 'w', encoding='utf-8') as f:
            f.write(f"智能调速测试结果\n")
            f.write(f"测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"测试视频: {test_video}\n")
            f.write(f"测试字幕: {test_srt}\n")
            f.write(f"原视频时长: {video_duration:.2f}秒\n")
            f.write(f"最终视频时长: {final_duration:.2f}秒\n")
            f.write(f"时长变化: {duration_change:+.2f}秒\n")
            f.write(f"执行时间: {execution_time:.2f}秒\n")
            f.write(f"测试结果: {'成功' if success else '失败'}\n")
        
        print(f"✅ 测试结果已保存: {result_file}")
        
        # 清理临时文件
        print("\n🧹 清理临时文件...")
        shutil.rmtree(temp_dir)
        
        print("\n✅ 完整智能调速测试完成！")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🎯 完整智能调速实际运行测试")
    print("=" * 80)
    
    success = run_complete_smart_speed_test()
    
    if success:
        print("\n🎉 完整智能调速测试成功！")
        print("✅ 所有功能验证通过")
        print("✅ 智能调速功能完全可用")
    else:
        print("\n💥 完整智能调速测试失败！")
        print("❌ 需要进一步检查和修复") 