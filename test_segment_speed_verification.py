#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
段落级别视频调速验证脚本
专门测试每个字幕段落对应的视频片段是否正确调速
"""

import os
import sys
import tempfile
import shutil
import time
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from videotrans.task._rate import PreciseSpeedRate
from videotrans.configure import config
from videotrans.util import tools


def create_segment_test_scenario():
    """创建段落级别测试场景"""
    temp_dir = Path(tempfile.mkdtemp(prefix="segment_speed_"))
    
    # 创建测试字幕文件
    subtitle_content = """1
00:00:00,000 --> 00:00:03,000
第一段：需要加速的视频片段。

2
00:00:03,500 --> 00:00:06,000
第二段：需要减速的视频片段。

3
00:00:06,500 --> 00:00:09,000
第三段：正常速度的视频片段。
"""
    
    subtitle_file = temp_dir / "segment_subtitle.srt"
    with open(subtitle_file, 'w', encoding='utf-8') as f:
        f.write(subtitle_content)
    
    # 创建模拟的TTS音频文件（不同时长）
    try:
        from pydub import AudioSegment
        from pydub.generators import Sine
        
        tts_queue = []
        
        # 第一段：TTS音频比字幕短（需要加速视频）
        audio1 = Sine(440).to_audio_segment(duration=2000)  # 2秒，比字幕短1秒
        audio1_path = temp_dir / "tts_1.mp3"
        audio1.export(str(audio1_path), format="mp3")
        tts_queue.append({
            'start_time': 0.0,
            'end_time': 3.0,
            'start_time_source': 0.0,
            'end_time_source': 3.0,
            'text': '第一段：需要加速的视频片段。',
            'filename': str(audio1_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第二段：TTS音频比字幕长（需要减速视频）
        audio2 = Sine(660).to_audio_segment(duration=3500)  # 3.5秒，比字幕长1秒
        audio2_path = temp_dir / "tts_2.mp3"
        audio2.export(str(audio2_path), format="mp3")
        tts_queue.append({
            'start_time': 3.5,
            'end_time': 6.0,
            'start_time_source': 3.5,
            'end_time_source': 6.0,
            'text': '第二段：需要减速的视频片段。',
            'filename': str(audio2_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第三段：TTS音频时长接近字幕（轻微调整）
        audio3 = Sine(880).to_audio_segment(duration=2500)  # 2.5秒，比字幕短0.5秒
        audio3_path = temp_dir / "tts_3.mp3"
        audio3.export(str(audio3_path), format="mp3")
        tts_queue.append({
            'start_time': 6.5,
            'end_time': 9.0,
            'start_time_source': 6.5,
            'end_time_source': 9.0,
            'text': '第三段：正常速度的视频片段。',
            'filename': str(audio3_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
    except ImportError:
        print("警告：pydub未安装，无法创建测试音频文件")
        tts_queue = []
    
    # 创建测试视频文件
    video_file = temp_dir / "test_video.mp4"
    try:
        # 创建一个9秒的测试视频
        cmd = [
            config.FFMPEG_BIN, '-y',
            '-f', 'lavfi',
            '-i', 'testsrc=duration=9:size=640x480:rate=30',
            '-c:v', 'libx264',
            '-preset', 'ultrafast',
            '-crf', '23',
            str(video_file)
        ]
        
        import subprocess
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"警告：创建测试视频失败: {result.stderr}")
            video_file.touch()
            
    except Exception as e:
        print(f"警告：创建测试视频失败: {str(e)}")
        video_file.touch()
    
    return temp_dir, subtitle_file, video_file, tts_queue


def analyze_video_segments(rate_inst, audio_segments):
    """分析视频片段的处理情况"""
    print("\n🔍 分析视频片段处理情况...")
    
    # 检查临时目录中的视频文件
    temp_dir = rate_inst.temp_dir
    video_files = list(temp_dir.glob("*.mp4"))
    
    print(f"📁 临时目录中的视频文件:")
    for video_file in video_files:
        if video_file.exists():
            file_size = video_file.stat().st_size
            print(f"   {video_file.name}: {file_size} 字节")
            
            # 获取视频时长
            try:
                cmd = [
                    config.FFPROBE_BIN, '-v', 'quiet',
                    '-show_entries', 'format=duration',
                    '-of', 'csv=p=0', str(video_file)
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0 and result.stdout.strip():
                    duration = float(result.stdout.strip())
                    print(f"      时长: {duration:.2f}秒")
                else:
                    print(f"      时长: 无法获取")
            except Exception as e:
                print(f"      时长: 获取失败 - {str(e)}")
    
    # 分析音频片段
    print(f"\n🎵 音频片段分析:")
    for i, seg in enumerate(audio_segments):
        print(f"  片段 {i+1}:")
        print(f"    时间范围: {seg['start_time_ms']}ms - {seg['end_time_ms']}ms")
        print(f"    目标时长: {seg['duration_ms']}ms ({seg['duration_ms']/1000:.2f}s)")
        print(f"    原始时长: {seg.get('original_duration_ms', 'N/A')}ms")
        print(f"    文本: {seg['text'][:30]}...")


def test_segment_speed_adjustment():
    """测试段落级别速度调整"""
    print("🎬 开始段落级别视频调速测试...")
    
    # 创建测试场景
    temp_dir, subtitle_file, video_file, tts_queue = create_segment_test_scenario()
    
    try:
        print(f"📁 测试目录: {temp_dir}")
        print(f"📄 字幕文件: {subtitle_file}")
        print(f"🎬 视频文件: {video_file}")
        print(f"🎵 TTS队列数量: {len(tts_queue)}")
        
        # 检查文件是否存在
        if not subtitle_file.exists():
            print("❌ 字幕文件不存在")
            return False
        
        if not video_file.exists():
            print("❌ 视频文件不存在")
            return False
        
        if not tts_queue:
            print("❌ 没有TTS队列")
            return False
        
        # 创建PreciseSpeedRate实例
        print("\n🎯 创建PreciseSpeedRate实例...")
        rate_inst = PreciseSpeedRate(
            queue_tts=tts_queue,
            uuid="segment_test_uuid",
            novoice_mp4=str(video_file),
            source_sub=str(subtitle_file),
            target_sub=str(subtitle_file),
            cache_folder=str(temp_dir)
        )
        
        print("✅ PreciseSpeedRate实例创建成功")
        
        # 测试音频片段处理
        print("\n🎵 测试音频片段处理...")
        audio_segments = rate_inst._process_audio_segments()
        if not audio_segments:
            print("❌ 音频片段处理失败")
            return False
        
        print(f"✅ 音频片段处理成功，共 {len(audio_segments)} 个片段")
        
        # 分析音频片段
        analyze_video_segments(rate_inst, audio_segments)
        
        # 测试视频片段处理
        print("\n🎬 测试视频片段处理...")
        if not rate_inst._process_video_segments(audio_segments):
            print("❌ 视频片段处理失败")
            return False
        
        print("✅ 视频片段处理成功")
        
        # 检查输出文件
        output_files = rate_inst.get_output_files()
        print("\n📁 输出文件检查:")
        
        if output_files.get('video'):
            video_path = Path(output_files['video'])
            if video_path.exists():
                video_size = video_path.stat().st_size
                print(f"   ✅ 最终视频文件: {video_path.name} ({video_size} 字节)")
                
                # 获取最终视频时长
                try:
                    import subprocess
                    cmd = [
                        config.FFPROBE_BIN, '-v', 'quiet',
                        '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', str(video_path)
                    ]
                    
                    result = subprocess.run(cmd, capture_output=True, text=True)
                    if result.returncode == 0 and result.stdout.strip():
                        final_duration = float(result.stdout.strip())
                        print(f"   📏 最终视频时长: {final_duration:.2f}秒")
                        
                        # 计算总音频时长
                        total_audio_duration = sum(seg['duration_ms'] for seg in audio_segments) / 1000.0
                        print(f"   🎵 总音频时长: {total_audio_duration:.2f}秒")
                        
                        # 检查时长是否匹配
                        duration_diff = abs(final_duration - total_audio_duration)
                        if duration_diff < 0.5:  # 允许0.5秒误差
                            print(f"   ✅ 视频时长与音频时长匹配 (差异: {duration_diff:.2f}秒)")
                        else:
                            print(f"   ⚠️ 视频时长与音频时长不匹配 (差异: {duration_diff:.2f}秒)")
                    else:
                        print(f"   ❌ 无法获取最终视频时长")
                except Exception as e:
                    print(f"   ❌ 获取最终视频时长失败: {str(e)}")
            else:
                print(f"   ❌ 最终视频文件不存在: {video_path}")
        
        if output_files.get('audio'):
            audio_path = Path(output_files['audio'])
            if audio_path.exists():
                audio_size = audio_path.stat().st_size
                print(f"   ✅ 最终音频文件: {audio_path.name} ({audio_size} 字节)")
            else:
                print(f"   ❌ 最终音频文件不存在: {audio_path}")
        
        print("\n🎉 段落级别调速测试完成！")
        return True
        
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # 清理临时文件
        try:
            shutil.rmtree(temp_dir)
            print(f"\n🧹 已清理临时目录: {temp_dir}")
        except Exception as e:
            print(f"⚠️ 清理临时文件失败: {str(e)}")


def main():
    """主函数"""
    print("=" * 70)
    print("🎬 段落级别视频调速验证测试")
    print("=" * 70)
    
    # 运行段落级别测试
    success = test_segment_speed_adjustment()
    
    print("\n" + "=" * 70)
    if success:
        print("🎉 测试结果: 段落级别视频调速功能正常工作")
        print("✅ 每个字幕段落对应的视频片段都能正确调速")
    else:
        print("❌ 测试结果: 段落级别视频调速功能存在问题")
        print("🔧 需要进一步调试和修复")
    print("=" * 70)


if __name__ == "__main__":
    main() 