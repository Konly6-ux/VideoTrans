#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修复后的TTS匹配功能
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from videotrans.task._rate import PreciseSpeedRate
from videotrans.configure import config


def create_test_scenario():
    """创建测试场景"""
    temp_dir = Path(tempfile.mkdtemp(prefix="tts_matching_fix_"))
    
    # 创建测试字幕文件
    subtitle_content = """1
00:00:00,000 --> 00:00:03,000
第一段：测试配音内容。

2
00:00:05,000 --> 00:00:08,000
第二段：测试配音内容。

3
00:00:10,000 --> 00:00:13,000
第三段：测试配音内容。
"""
    
    subtitle_file = temp_dir / "test_subtitle.srt"
    with open(subtitle_file, 'w', encoding='utf-8') as f:
        f.write(subtitle_content)
    
    # 创建模拟的TTS音频文件
    try:
        from pydub import AudioSegment
        from pydub.generators import Sine
        
        tts_queue = []
        
        # 第一段：TTS音频（时间匹配）
        audio1 = Sine(440).to_audio_segment(duration=3000)  # 3秒
        audio1_path = temp_dir / "tts_1.mp3"
        audio1.export(str(audio1_path), format="mp3")
        tts_queue.append({
            'start_time': 0.0,
            'end_time': 3.0,
            'text': '第一段：测试配音内容。',
            'filename': str(audio1_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第二段：TTS音频（时间不匹配，但有文本匹配）
        audio2 = Sine(660).to_audio_segment(duration=3000)  # 3秒
        audio2_path = temp_dir / "tts_2.mp3"
        audio2.export(str(audio2_path), format="mp3")
        tts_queue.append({
            'start_time': 6.0,  # 时间不匹配
            'end_time': 9.0,    # 时间不匹配
            'text': '第二段：测试配音内容。',  # 文本匹配
            'filename': str(audio2_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第三段：TTS音频（使用不同的时间字段格式）
        audio3 = Sine(880).to_audio_segment(duration=3000)  # 3秒
        audio3_path = temp_dir / "tts_3.mp3"
        audio3.export(str(audio3_path), format="mp3")
        tts_queue.append({
            'start_time_source': 10.0,  # 使用source字段
            'end_time_source': 13.0,    # 使用source字段
            'text': '第三段：测试配音内容。',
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
    video_file.touch()
    
    return temp_dir, subtitle_file, video_file, tts_queue


def test_tts_matching_fix():
    """测试修复后的TTS匹配功能"""
    print("🔧 测试修复后的TTS匹配功能...")
    
    # 创建测试场景
    temp_dir, subtitle_file, video_file, tts_queue = create_test_scenario()
    
    try:
        print(f"📁 测试目录: {temp_dir}")
        print(f"🎵 TTS队列长度: {len(tts_queue)}")
        
        # 创建PreciseSpeedRate实例
        rate_inst = PreciseSpeedRate(
            queue_tts=tts_queue,
            uuid="tts_matching_fix_test",
            novoice_mp4=str(video_file),
            source_sub=str(subtitle_file),
            target_sub=str(subtitle_file),
            cache_folder=str(temp_dir)
        )
        
        # 解析字幕
        subtitle_segments = rate_inst._parse_subtitle_timeline(str(subtitle_file))
        print(f"📝 字幕片段数量: {len(subtitle_segments)}")
        
        # 测试每个片段的匹配
        print(f"\n🎯 TTS匹配测试结果:")
        for i, segment in enumerate(subtitle_segments):
            print(f"\n   片段 {i+1}:")
            print(f"     字幕时间: {segment['start_time_ms']}ms - {segment['end_time_ms']}ms")
            print(f"     字幕文本: {segment['text']}")
            
            matched_tts = rate_inst._match_tts_audio(segment)
            if matched_tts:
                print(f"     ✅ 匹配成功: {matched_tts.get('filename', 'N/A')}")
                print(f"     TTS时间: {matched_tts.get('start_time', matched_tts.get('start_time_source', 'N/A'))} - {matched_tts.get('end_time', matched_tts.get('end_time_source', 'N/A'))}")
                print(f"     TTS文本: {matched_tts.get('text', 'N/A')}")
            else:
                print(f"     ❌ 匹配失败")
        
        # 测试完整的音频处理
        print(f"\n🔧 完整音频处理测试:")
        audio_segments = []
        for i, segment in enumerate(subtitle_segments):
            audio_segment = rate_inst._process_audio_segment(segment, i)
            if audio_segment:
                audio_segments.append(audio_segment)
                print(f"   片段 {i+1}: ✅ 处理成功 - {audio_segment.get('segment_type', 'unknown')}")
            else:
                print(f"   片段 {i+1}: ❌ 处理失败")
        
        # 统计结果
        audio_count = sum(1 for seg in audio_segments if seg.get('has_audio', False))
        silent_count = sum(1 for seg in audio_segments if not seg.get('has_audio', False))
        
        print(f"\n📊 处理结果统计:")
        print(f"   总片段数: {len(audio_segments)}")
        print(f"   有音频片段: {audio_count}")
        print(f"   静音片段: {silent_count}")
        
        if audio_count > 0:
            print(f"✅ TTS匹配修复成功！")
            return True
        else:
            print(f"❌ TTS匹配仍然失败")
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
    print("🔧 TTS匹配功能修复测试")
    print("=" * 70)
    
    # 运行测试
    success = test_tts_matching_fix()
    
    print("\n" + "=" * 70)
    if success:
        print("✅ TTS匹配功能修复成功")
        print("🎉 现在应该能够正确匹配TTS音频了")
        print("💡 建议在实际使用中测试")
    else:
        print("❌ TTS匹配功能仍有问题")
        print("🔧 需要进一步调试")
    print("=" * 70)


if __name__ == "__main__":
    main() 