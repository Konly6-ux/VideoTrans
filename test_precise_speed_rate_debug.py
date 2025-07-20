#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试PreciseSpeedRate精确调速功能
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_precise_speed_rate():
    """测试PreciseSpeedRate功能"""
    print("🔍 开始测试PreciseSpeedRate精确调速功能...")
    
    try:
        # 创建测试数据
        test_queue = [
            {
                'text': '这是第一段测试文本，用于验证精确调速功能。',
                'role': 'zh-CN-XiaoxiaoNeural',
                'filename': 'test_segment_1.mp3',
                'start_time': 0.0,
                'end_time': 3.0,
                'volume': '+0%',
                'rate': '+0%',
                'pitch': '+0Hz'
            },
            {
                'text': '这是第二段测试文本，用于验证精确调速功能。',
                'role': 'zh-CN-XiaoxiaoNeural',
                'filename': 'test_segment_2.mp3',
                'start_time': 5.0,
                'end_time': 8.0,
                'volume': '+0%',
                'rate': '+0%',
                'pitch': '+0Hz'
            }
        ]
        
        # 创建测试字幕文件
        test_subtitle = """
1
00:00:00,000 --> 00:00:03,000
这是第一段测试文本，用于验证精确调速功能。

2
00:00:05,000 --> 00:00:08,000
这是第二段测试文本，用于验证精确调速功能。
"""
        
        # 创建临时目录
        temp_dir = Path(tempfile.mkdtemp(prefix="test_precise_"))
        subtitle_file = temp_dir / "test_subtitle.srt"
        video_file = temp_dir / "test_video.mp4"
        
        # 写入测试字幕
        with open(subtitle_file, 'w', encoding='utf-8') as f:
            f.write(test_subtitle.strip())
        
        # 创建测试视频（使用FFmpeg）
        try:
            import subprocess
            cmd = [
                'ffmpeg', '-y', '-f', 'lavfi',
                '-i', 'testsrc=duration=10:size=320x240:rate=30',
                '-c:v', 'libx264', '-preset', 'ultrafast',
                str(video_file)
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"创建测试视频失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"创建测试视频异常: {e}")
            return False
        
        # 创建测试音频文件
        try:
            from pydub import AudioSegment
            from pydub.generators import Sine
            
            # 创建第一段音频（3秒）
            audio1 = Sine(440).to_audio_segment(duration=3000)  # 3秒
            audio1.export(temp_dir / "test_segment_1.mp3", format="mp3")
            test_queue[0]['filename'] = str(temp_dir / "test_segment_1.mp3")
            
            # 创建第二段音频（2秒，比字幕短）
            audio2 = Sine(880).to_audio_segment(duration=2000)  # 2秒
            audio2.export(temp_dir / "test_segment_2.mp3", format="mp3")
            test_queue[1]['filename'] = str(temp_dir / "test_segment_2.mp3")
            
        except Exception as e:
            print(f"创建测试音频失败: {e}")
            return False
        
        print("✅ 测试文件创建完成")
        
        # 导入并测试PreciseSpeedRate
        from videotrans.task._rate import PreciseSpeedRate
        
        print("🔍 创建PreciseSpeedRate实例...")
        rate_inst = PreciseSpeedRate(
            queue_tts=test_queue,
            uuid="test_uuid",
            novoice_mp4=str(video_file),
            source_sub=str(subtitle_file),
            target_sub=str(subtitle_file),
            cache_folder=str(temp_dir)
        )
        
        print("🔍 运行精确调速处理...")
        success = rate_inst.run()
        
        if success:
            print("✅ 精确调速处理成功")
            
            # 检查输出文件
            output_files = rate_inst.get_output_files()
            print(f"输出文件: {output_files}")
            
            # 验证输出文件是否存在
            for file_type, file_path in output_files.items():
                if file_path and Path(file_path).exists():
                    file_size = Path(file_path).stat().st_size
                    print(f"✅ {file_type}文件存在: {file_path} ({file_size} 字节)")
                else:
                    print(f"❌ {file_type}文件不存在: {file_path}")
            
            return True
        else:
            print("❌ 精确调速处理失败")
            return False
            
    except Exception as e:
        print(f"❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # 清理临时文件
        try:
            if 'temp_dir' in locals() and temp_dir.exists():
                shutil.rmtree(temp_dir)
                print("✅ 临时文件清理完成")
        except Exception as e:
            print(f"⚠️ 清理临时文件失败: {e}")

def test_subtitle_parsing():
    """测试字幕解析功能"""
    print("\n🔍 测试字幕解析功能...")
    
    try:
        from videotrans.task._rate import PreciseSpeedRate
        
        # 创建测试字幕
        test_subtitle = """
1
00:00:00,000 --> 00:00:03,000
这是第一段测试文本。

2
00:00:05,000 --> 00:00:08,000
这是第二段测试文本。

3
00:00:10,000 --> 00:00:15,000
这是第三段测试文本，包含暂停。
"""
        
        # 创建临时文件
        temp_dir = Path(tempfile.mkdtemp(prefix="test_parse_"))
        subtitle_file = temp_dir / "test_subtitle.srt"
        
        with open(subtitle_file, 'w', encoding='utf-8') as f:
            f.write(test_subtitle.strip())
        
        # 创建测试实例
        rate_inst = PreciseSpeedRate(
            queue_tts=[],
            uuid="test_parse",
            novoice_mp4="",
            source_sub="",
            target_sub=str(subtitle_file),
            cache_folder=str(temp_dir)
        )
        
        # 测试字幕解析
        segments = rate_inst._parse_subtitle_timeline(str(subtitle_file))
        
        if segments:
            print(f"✅ 字幕解析成功，共 {len(segments)} 个段落")
            for i, seg in enumerate(segments):
                print(f"  段落 {i+1}: {seg['start_time_ms']}ms - {seg['end_time_ms']}ms ({seg['duration_ms']}ms) - '{seg['text']}'")
        else:
            print("❌ 字幕解析失败")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 字幕解析测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        # 清理临时文件
        try:
            if 'temp_dir' in locals() and temp_dir.exists():
                shutil.rmtree(temp_dir)
        except Exception:
            pass

if __name__ == "__main__":
    print("🚀 PreciseSpeedRate精确调速功能调试测试")
    print("=" * 60)
    
    # 测试字幕解析
    parse_success = test_subtitle_parsing()
    
    # 测试完整功能
    if parse_success:
        full_success = test_precise_speed_rate()
    else:
        print("⚠️ 字幕解析失败，跳过完整功能测试")
        full_success = False
    
    print("\n" + "=" * 60)
    if full_success:
        print("✅ 所有测试通过！PreciseSpeedRate功能正常")
    else:
        print("❌ 测试失败，PreciseSpeedRate功能存在问题") 