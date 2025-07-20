#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精确调速功能测试脚本
测试严格按照原始字幕时间轴进行配音的功能
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

from videotrans.task._rate import PreciseSpeedRate
from videotrans.configure import config

def create_test_subtitle():
    """创建测试字幕文件"""
    subtitle_content = """1
00:00:00,000 --> 00:00:03,000
这是第一句话，测试精确调速功能。

2
00:00:05,000 --> 00:00:08,000
这是第二句话，包含更多内容。

3
00:00:12,000 --> 00:00:15,000
这是第三句话，测试停顿时间。

4
00:00:20,000 --> 00:00:25,000
这是第四句话，测试较长的配音时间。
"""
    return subtitle_content

def create_test_tts_queue():
    """创建测试TTS队列"""
    return [
        {
            'text': '这是第一句话，测试精确调速功能。',
            'start_time': 0.0,
            'end_time': 3.0,
            'start_time_source': 0.0,
            'end_time_source': 3.0,
            'filename': 'test_audio_1.mp3',
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0Hz',
            'tts_type': 0
        },
        {
            'text': '这是第二句话，包含更多内容。',
            'start_time': 5.0,
            'end_time': 8.0,
            'start_time_source': 5.0,
            'end_time_source': 8.0,
            'filename': 'test_audio_2.mp3',
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0Hz',
            'tts_type': 0
        },
        {
            'text': '这是第三句话，测试停顿时间。',
            'start_time': 12.0,
            'end_time': 15.0,
            'start_time_source': 12.0,
            'end_time_source': 15.0,
            'filename': 'test_audio_3.mp3',
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0Hz',
            'tts_type': 0
        },
        {
            'text': '这是第四句话，测试较长的配音时间。',
            'start_time': 20.0,
            'end_time': 25.0,
            'start_time_source': 20.0,
            'end_time_source': 25.0,
            'filename': 'test_audio_4.mp3',
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0Hz',
            'tts_type': 0
        }
    ]

def create_test_audio_files(tts_queue, temp_dir):
    """创建测试音频文件"""
    from pydub import AudioSegment
    from pydub.generators import Sine
    
    for i, item in enumerate(tts_queue):
        # 创建不同时长的测试音频
        durations = [2.5, 4.0, 2.8, 6.0]  # 模拟不同的TTS生成时长
        duration_ms = int(durations[i] * 1000)
        
        # 创建正弦波音频
        audio = Sine(440).to_audio_segment(duration=duration_ms)
        
        # 添加一些变化
        audio = audio + 10  # 增加音量
        
        # 保存音频文件
        audio_path = Path(temp_dir) / item['filename']
        audio.export(str(audio_path), format='mp3')
        
        # 更新队列中的文件路径
        item['filename'] = str(audio_path)
        
        print(f"创建测试音频 {i+1}: {audio_path} (时长: {duration_ms}ms)")

def create_test_video(temp_dir):
    """创建测试视频文件"""
    # 创建一个简单的测试视频
    video_path = Path(temp_dir) / "test_video.mp4"
    
    # 使用FFmpeg创建测试视频
    cmd = [
        'ffmpeg', '-y',
        '-f', 'lavfi',
        '-i', 'color=black:size=640x480:duration=30',
        '-f', 'lavfi',
        '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100:duration=30',
        '-c:v', 'libx264',
        '-c:a', 'aac',
        '-shortest',
        str(video_path)
    ]
    
    import subprocess
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0 and video_path.exists():
        print(f"创建测试视频: {video_path}")
        return str(video_path)
    else:
        print(f"创建测试视频失败: {result.stderr}")
        return None

def test_precise_speed_rate():
    """测试精确调速功能"""
    print("🎯 开始测试精确调速功能...")
    
    # 创建临时目录
    temp_dir = Path(tempfile.mkdtemp(prefix="precise_rate_test_"))
    print(f"临时目录: {temp_dir}")
    
    try:
        # 1. 创建测试字幕文件
        print("\n1. 创建测试字幕文件...")
        subtitle_content = create_test_subtitle()
        subtitle_path = temp_dir / "test_subtitle.srt"
        with open(subtitle_path, 'w', encoding='utf-8') as f:
            f.write(subtitle_content)
        print(f"字幕文件: {subtitle_path}")
        
        # 2. 创建测试TTS队列
        print("\n2. 创建测试TTS队列...")
        tts_queue = create_test_tts_queue()
        print(f"TTS队列包含 {len(tts_queue)} 个项目")
        
        # 3. 创建测试音频文件
        print("\n3. 创建测试音频文件...")
        create_test_audio_files(tts_queue, temp_dir)
        
        # 4. 创建测试视频文件
        print("\n4. 创建测试视频文件...")
        video_path = create_test_video(temp_dir)
        if not video_path:
            print("❌ 无法创建测试视频，跳过视频处理测试")
            return False
        
        # 5. 初始化精确调速处理器
        print("\n5. 初始化精确调速处理器...")
        rate_processor = PreciseSpeedRate(
            queue_tts=tts_queue,
            uuid="test_uuid_123",
            novoice_mp4=video_path,
            source_sub=str(subtitle_path),
            target_sub=str(subtitle_path),
            cache_folder=str(temp_dir)
        )
        
        # 6. 运行精确调速处理
        print("\n6. 运行精确调速处理...")
        success = rate_processor.run()
        
        if success:
            print("✅ 精确调速处理成功!")
            
            # 7. 获取输出文件
            print("\n7. 检查输出文件...")
            output_files = rate_processor.get_output_files()
            
            for file_type, file_path in output_files.items():
                if file_path and Path(file_path).exists():
                    file_size = Path(file_path).stat().st_size
                    print(f"✅ {file_type}: {file_path} (大小: {file_size} 字节)")
                else:
                    print(f"❌ {file_type}: 文件不存在")
            
            # 8. 验证音频时长
            print("\n8. 验证音频时长...")
            if output_files.get('audio'):
                from pydub import AudioSegment
                audio = AudioSegment.from_file(output_files['audio'])
                duration_ms = len(audio)
                print(f"最终音频时长: {duration_ms}ms ({duration_ms/1000:.2f}秒)")
                
                # 检查是否与字幕总时长匹配
                expected_duration = 25.0 * 1000  # 25秒
                if abs(duration_ms - expected_duration) < 1000:  # 允许1秒误差
                    print("✅ 音频时长与字幕总时长匹配")
                else:
                    print(f"⚠️ 音频时长与预期不符: 预期 {expected_duration}ms, 实际 {duration_ms}ms")
            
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
            print(f"\n🧹 清理临时目录: {temp_dir}")
        except Exception as e:
            print(f"⚠️ 清理临时文件失败: {str(e)}")

def test_subtitle_parsing():
    """测试字幕解析功能"""
    print("\n🔍 测试字幕解析功能...")
    
    # 创建测试字幕
    subtitle_content = create_test_subtitle()
    
    # 创建临时文件
    temp_dir = Path(tempfile.mkdtemp(prefix="subtitle_test_"))
    subtitle_path = temp_dir / "test_subtitle.srt"
    
    try:
        with open(subtitle_path, 'w', encoding='utf-8') as f:
            f.write(subtitle_content)
        
        # 测试解析
        rate_processor = PreciseSpeedRate(
            queue_tts=[],
            uuid="test_uuid_456",
            novoice_mp4="dummy.mp4",
            source_sub=str(subtitle_path),
            target_sub=str(subtitle_path),
            cache_folder=str(temp_dir)
        )
        
        segments = rate_processor._parse_subtitle_timeline(str(subtitle_path))
        
        print(f"解析到 {len(segments)} 个字幕段落:")
        for i, seg in enumerate(segments):
            print(f"  段落 {i+1}: {seg['start_time_ms']}ms - {seg['end_time_ms']}ms ({seg['duration_ms']}ms)")
            print(f"    文本: {seg['text'][:30]}...")
        
        return len(segments) == 4
        
    except Exception as e:
        print(f"❌ 字幕解析测试失败: {str(e)}")
        return False
    finally:
        shutil.rmtree(temp_dir)

def main():
    """主函数"""
    print("🚀 精确调速功能测试开始")
    print("=" * 50)
    
    # 测试字幕解析
    subtitle_test = test_subtitle_parsing()
    print(f"字幕解析测试: {'✅ 通过' if subtitle_test else '❌ 失败'}")
    
    # 测试完整功能
    main_test = test_precise_speed_rate()
    print(f"完整功能测试: {'✅ 通过' if main_test else '❌ 失败'}")
    
    print("\n" + "=" * 50)
    if subtitle_test and main_test:
        print("🎉 所有测试通过！精确调速功能正常工作")
    else:
        print("⚠️ 部分测试失败，请检查功能实现")
    
    return subtitle_test and main_test

if __name__ == "__main__":
    main() 