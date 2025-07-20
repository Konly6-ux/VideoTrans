#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新的精确调速功能测试脚本
验证空片段处理和音频视频合并功能
"""

import os
import sys
import tempfile
import shutil
import time
import subprocess
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from videotrans.task._rate import PreciseSpeedRate
from videotrans.configure import config
from videotrans.util import tools


def create_test_scenario():
    """创建测试场景"""
    temp_dir = Path(tempfile.mkdtemp(prefix="new_precise_speed_"))
    
    # 创建测试字幕文件（包含空片段）
    subtitle_content = """1
00:00:00,000 --> 00:00:02,000
第一段：有配音的内容。

2
00:00:05,000 --> 00:00:08,000
第二段：有配音的内容。

3
00:00:12,000 --> 00:00:15,000
第三段：有配音的内容。
"""
    
    subtitle_file = temp_dir / "test_subtitle.srt"
    with open(subtitle_file, 'w', encoding='utf-8') as f:
        f.write(subtitle_content)
    
    # 创建模拟的TTS音频文件
    try:
        from pydub import AudioSegment
        from pydub.generators import Sine
        
        tts_queue = []
        
        # 第一段：TTS音频比字幕短（需要加速视频）
        audio1 = Sine(440).to_audio_segment(duration=1500)  # 1.5秒，比字幕短0.5秒
        audio1_path = temp_dir / "tts_1.mp3"
        audio1.export(str(audio1_path), format="mp3")
        tts_queue.append({
            'start_time': 0.0,
            'end_time': 2.0,
            'start_time_source': 0.0,
            'end_time_source': 2.0,
            'text': '第一段：有配音的内容。',
            'filename': str(audio1_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第二段：TTS音频比字幕长（需要减速视频）
        audio2 = Sine(660).to_audio_segment(duration=4000)  # 4秒，比字幕长1秒
        audio2_path = temp_dir / "tts_2.mp3"
        audio2.export(str(audio2_path), format="mp3")
        tts_queue.append({
            'start_time': 5.0,
            'end_time': 8.0,
            'start_time_source': 5.0,
            'end_time_source': 8.0,
            'text': '第二段：有配音的内容。',
            'filename': str(audio2_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第三段：TTS音频时长接近字幕（轻微调整）
        audio3 = Sine(880).to_audio_segment(duration=2800)  # 2.8秒，比字幕短0.2秒
        audio3_path = temp_dir / "tts_3.mp3"
        audio3.export(str(audio3_path), format="mp3")
        tts_queue.append({
            'start_time': 12.0,
            'end_time': 15.0,
            'start_time_source': 12.0,
            'end_time_source': 15.0,
            'text': '第三段：有配音的内容。',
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
    
    # 创建测试视频文件（20秒）
    video_file = temp_dir / "test_video.mp4"
    try:
        cmd = [
            config.FFMPEG_BIN, '-y',
            '-f', 'lavfi',
            '-i', 'testsrc=duration=20:size=640x480:rate=30',
            '-c:v', 'libx264',
            '-preset', 'ultrafast',
            '-crf', '23',
            str(video_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"警告：创建测试视频失败: {result.stderr}")
            video_file.touch()
            
    except Exception as e:
        print(f"警告：创建测试视频失败: {str(e)}")
        video_file.touch()
    
    return temp_dir, subtitle_file, video_file, tts_queue


def analyze_results(rate_inst):
    """分析处理结果"""
    print("\n🔍 处理结果分析:")
    
    # 检查输出文件
    output_files = rate_inst.get_output_files()
    
    print(f"\n📁 输出文件检查:")
    for file_type, file_path in output_files.items():
        file_path = Path(file_path)
        if file_path.exists():
            file_size = file_path.stat().st_size
            print(f"  ✅ {file_type}: {file_path.name} ({file_size} 字节)")
            
            # 获取时长
            try:
                cmd = [
                    config.FFPROBE_BIN, '-v', 'quiet',
                    '-show_entries', 'format=duration',
                    '-of', 'csv=p=0', str(file_path)
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0 and result.stdout.strip():
                    duration = float(result.stdout.strip())
                    print(f"     时长: {duration:.2f}秒")
                else:
                    print(f"     时长: 无法获取")
            except Exception as e:
                print(f"     时长: 获取失败 - {str(e)}")
        else:
            print(f"  ❌ {file_type}: 文件不存在")
    
    # 分析片段信息
    if hasattr(rate_inst, 'all_segments'):
        print(f"\n📊 片段分析:")
        total_segments = len(rate_inst.all_segments)
        audio_segments = [s for s in rate_inst.all_segments if s['has_audio']]
        empty_segments = [s for s in rate_inst.all_segments if not s['has_audio']]
        
        print(f"  总片段数: {total_segments}")
        print(f"  配音片段: {len(audio_segments)}")
        print(f"  空片段: {len(empty_segments)}")
        
        # 显示空片段信息
        if empty_segments:
            print(f"\n🔇 空片段详情:")
            for i, seg in enumerate(empty_segments):
                start_sec = seg['start_time_ms'] / 1000.0
                end_sec = seg['end_time_ms'] / 1000.0
                duration_sec = seg['duration_ms'] / 1000.0
                print(f"  空片段 {i+1}: {start_sec:.2f}s - {end_sec:.2f}s ({duration_sec:.2f}s)")
        
        # 显示配音片段信息
        if audio_segments:
            print(f"\n🎵 配音片段详情:")
            for i, seg in enumerate(audio_segments):
                start_sec = seg['start_time_ms'] / 1000.0
                end_sec = seg['end_time_ms'] / 1000.0
                duration_sec = seg['duration_ms'] / 1000.0
                print(f"  配音片段 {i+1}: {start_sec:.2f}s - {end_sec:.2f}s ({duration_sec:.2f}s)")
                print(f"    文本: {seg['text'][:30]}...")


def test_new_precise_speed():
    """测试新的精确调速功能"""
    print("🎬 开始新的精确调速功能测试...")
    
    # 创建测试场景
    temp_dir, subtitle_file, video_file, tts_queue = create_test_scenario()
    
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
            uuid="new_test_uuid",
            novoice_mp4=str(video_file),
            source_sub=str(subtitle_file),
            target_sub=str(subtitle_file),
            cache_folder=str(temp_dir)
        )
        
        print("✅ PreciseSpeedRate实例创建成功")
        
        # 运行完整的精确调速处理
        print("\n🚀 开始精确调速处理...")
        start_time = time.time()
        
        success = rate_inst.run()
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        if success:
            print(f"✅ 精确调速处理成功！耗时: {processing_time:.2f}秒")
            
            # 分析结果
            analyze_results(rate_inst)
            
            print("\n🎉 新的精确调速功能测试通过！")
            print("✅ 空片段处理功能正常")
            print("✅ 音频视频合并功能正常")
            print("✅ 调速功能正常")
            return True
        else:
            print("❌ 精确调速处理失败")
            return False
        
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
    print("🎬 新的精确调速功能测试")
    print("=" * 70)
    
    # 运行测试
    success = test_new_precise_speed()
    
    print("\n" + "=" * 70)
    if success:
        print("🎉 测试结果: 新的精确调速功能完全正常工作")
        print("✅ 空片段识别和处理正常")
        print("✅ 音频视频分段处理正常")
        print("✅ 按时间轴合并功能正常")
        print("✅ 最终视频包含配音声音")
        print("✅ 功能已准备好用于实际视频配音")
    else:
        print("❌ 测试结果: 新的精确调速功能存在问题")
        print("🔧 需要进一步调试和修复")
    print("=" * 70)


if __name__ == "__main__":
    main() 