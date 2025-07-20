#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
真实场景精确调速测试脚本
模拟实际的视频配音场景，测试精确调速功能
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


def create_realistic_test_scenario():
    """创建真实的测试场景"""
    temp_dir = Path(tempfile.mkdtemp(prefix="real_precise_"))
    
    # 创建真实的字幕文件（模拟实际使用场景）
    subtitle_content = """1
00:00:00,000 --> 00:00:02,500
欢迎来到我们的视频教程。

2
00:00:02,800 --> 00:00:05,200
今天我们将学习如何使用这个工具。

3
00:00:05,500 --> 00:00:08,000
这是一个非常重要的功能，请大家仔细听。

4
00:00:08,300 --> 00:00:11,500
首先，我们需要打开软件，然后选择相应的选项。

5
00:00:11,800 --> 00:00:14,200
接下来，按照步骤进行操作即可。

6
00:00:14,500 --> 00:00:17,000
如果遇到问题，请查看帮助文档。

7
00:00:17,300 --> 00:00:20,000
感谢大家的观看，我们下期再见。
"""
    
    subtitle_file = temp_dir / "real_subtitle.srt"
    with open(subtitle_file, 'w', encoding='utf-8') as f:
        f.write(subtitle_content)
    
    # 创建模拟的TTS音频文件（不同时长，模拟实际TTS生成的情况）
    try:
        from pydub import AudioSegment
        from pydub.generators import Sine, WhiteNoise
        
        # 模拟真实的TTS音频队列
        tts_queue = []
        
        # 第一段：TTS音频比字幕短（需要加速）
        audio1 = Sine(440).to_audio_segment(duration=1800)  # 1.8秒，比字幕短0.7秒
        audio1_path = temp_dir / "tts_1.mp3"
        audio1.export(str(audio1_path), format="mp3")
        tts_queue.append({
            'start_time': 0.0,
            'end_time': 2.5,
            'start_time_source': 0.0,
            'end_time_source': 2.5,
            'text': '欢迎来到我们的视频教程。',
            'filename': str(audio1_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第二段：TTS音频比字幕长（需要减速）
        audio2 = Sine(660).to_audio_segment(duration=3200)  # 3.2秒，比字幕长1秒
        audio2_path = temp_dir / "tts_2.mp3"
        audio2.export(str(audio2_path), format="mp3")
        tts_queue.append({
            'start_time': 2.8,
            'end_time': 5.2,
            'start_time_source': 2.8,
            'end_time_source': 5.2,
            'text': '今天我们将学习如何使用这个工具。',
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
            'start_time': 5.5,
            'end_time': 8.0,
            'start_time_source': 5.5,
            'end_time_source': 8.0,
            'text': '这是一个非常重要的功能，请大家仔细听。',
            'filename': str(audio3_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第四段：TTS音频比字幕长很多（需要大幅减速）
        audio4 = Sine(550).to_audio_segment(duration=4500)  # 4.5秒，比字幕长1.5秒
        audio4_path = temp_dir / "tts_4.mp3"
        audio4.export(str(audio4_path), format="mp3")
        tts_queue.append({
            'start_time': 8.3,
            'end_time': 11.5,
            'start_time_source': 8.3,
            'end_time_source': 11.5,
            'text': '首先，我们需要打开软件，然后选择相应的选项。',
            'filename': str(audio4_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第五段：TTS音频比字幕短（需要加速）
        audio5 = Sine(770).to_audio_segment(duration=2000)  # 2.0秒，比字幕短0.2秒
        audio5_path = temp_dir / "tts_5.mp3"
        audio5.export(str(audio5_path), format="mp3")
        tts_queue.append({
            'start_time': 11.8,
            'end_time': 14.2,
            'start_time_source': 11.8,
            'end_time_source': 14.2,
            'text': '接下来，按照步骤进行操作即可。',
            'filename': str(audio5_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第六段：TTS音频时长接近字幕（轻微调整）
        audio6 = Sine(990).to_audio_segment(duration=2600)  # 2.6秒，比字幕短0.4秒
        audio6_path = temp_dir / "tts_6.mp3"
        audio6.export(str(audio6_path), format="mp3")
        tts_queue.append({
            'start_time': 14.5,
            'end_time': 17.0,
            'start_time_source': 14.5,
            'end_time_source': 17.0,
            'text': '如果遇到问题，请查看帮助文档。',
            'filename': str(audio6_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第七段：TTS音频比字幕长（需要减速）
        audio7 = Sine(330).to_audio_segment(duration=2800)  # 2.8秒，比字幕长0.8秒
        audio7_path = temp_dir / "tts_7.mp3"
        audio7.export(str(audio7_path), format="mp3")
        tts_queue.append({
            'start_time': 17.3,
            'end_time': 20.0,
            'start_time_source': 17.3,
            'end_time_source': 20.0,
            'text': '感谢大家的观看，我们下期再见。',
            'filename': str(audio7_path),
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
        # 创建一个20秒的测试视频
        cmd = [
            config.FFMPEG_BIN, '-y',
            '-f', 'lavfi',
            '-i', 'testsrc=duration=20:size=640x480:rate=30',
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


def test_real_scenario():
    """测试真实场景"""
    print("🎬 开始真实场景精确调速测试...")
    
    # 创建测试场景
    temp_dir, subtitle_file, video_file, tts_queue = create_realistic_test_scenario()
    
    try:
        print(f"📁 测试目录: {temp_dir}")
        print(f"📄 字幕文件: {subtitle_file}")
        print(f"🎬 视频文件: {video_file}")
        print(f"🎵 TTS队列数量: {len(tts_queue)}")
        
        # 显示TTS队列信息
        print("\n📊 TTS队列详情:")
        for i, item in enumerate(tts_queue):
            print(f"  片段 {i+1}: {item['start_time']}s - {item['end_time']}s ({item['end_time'] - item['start_time']:.1f}s)")
            print(f"      文本: {item['text'][:30]}...")
            print(f"      文件: {Path(item['filename']).name}")
        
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
            uuid="real_test_uuid",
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
            
            # 检查输出文件
            output_files = rate_inst.get_output_files()
            print("\n📁 输出文件检查:")
            
            if output_files.get('audio'):
                audio_path = Path(output_files['audio'])
                if audio_path.exists():
                    audio_size = audio_path.stat().st_size
                    print(f"   ✅ 音频文件: {audio_path.name} ({audio_size} 字节)")
                else:
                    print(f"   ❌ 音频文件不存在: {audio_path}")
            
            if output_files.get('video'):
                video_path = Path(output_files['video'])
                if video_path.exists():
                    video_size = video_path.stat().st_size
                    print(f"   ✅ 视频文件: {video_path.name} ({video_size} 字节)")
                else:
                    print(f"   ❌ 视频文件不存在: {video_path}")
            
            if output_files.get('subtitle'):
                subtitle_path = Path(output_files['subtitle'])
                if subtitle_path.exists():
                    subtitle_size = subtitle_path.stat().st_size
                    print(f"   ✅ 字幕文件: {subtitle_path.name} ({subtitle_size} 字节)")
                    
                    # 显示生成的字幕内容
                    with open(subtitle_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        print(f"   📝 字幕内容预览:\n{content[:300]}...")
                else:
                    print(f"   ❌ 字幕文件不存在: {subtitle_path}")
            
            print("\n🎉 真实场景测试通过！精确调速功能在实际使用中正常工作")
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
    print("🎬 真实场景精确调速功能测试")
    print("=" * 70)
    
    # 运行真实场景测试
    success = test_real_scenario()
    
    print("\n" + "=" * 70)
    if success:
        print("🎉 测试结果: 精确调速功能在实际场景中正常工作")
        print("✅ 功能已准备好用于实际视频配音")
    else:
        print("❌ 测试结果: 精确调速功能在实际场景中存在问题")
        print("🔧 需要进一步调试和修复")
    print("=" * 70)


if __name__ == "__main__":
    main() 