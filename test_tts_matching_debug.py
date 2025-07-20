#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TTS音频匹配诊断脚本
检查为什么TTS音频匹配失败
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


def analyze_tts_queue(tts_queue):
    """分析TTS队列内容"""
    print(f"\n🔍 TTS队列分析:")
    print(f"   队列长度: {len(tts_queue)}")
    
    if not tts_queue:
        print("   ❌ TTS队列为空！")
        return
    
    print(f"\n📋 TTS队列详细信息:")
    for i, item in enumerate(tts_queue[:5]):  # 只显示前5个
        print(f"   [{i+1}] TTS项目:")
        print(f"       start_time: {item.get('start_time', 'N/A')}")
        print(f"       end_time: {item.get('end_time', 'N/A')}")
        print(f"       start_time_source: {item.get('start_time_source', 'N/A')}")
        print(f"       end_time_source: {item.get('end_time_source', 'N/A')}")
        print(f"       text: {item.get('text', 'N/A')[:50]}...")
        print(f"       filename: {item.get('filename', 'N/A')}")
        print(f"       文件存在: {Path(item.get('filename', '')).exists() if item.get('filename') else False}")
        print()


def analyze_subtitle_segments(subtitle_segments):
    """分析字幕片段"""
    print(f"\n📝 字幕片段分析:")
    print(f"   片段数量: {len(subtitle_segments)}")
    
    if not subtitle_segments:
        print("   ❌ 字幕片段为空！")
        return
    
    print(f"\n📋 字幕片段详细信息:")
    for i, segment in enumerate(subtitle_segments[:5]):  # 只显示前5个
        print(f"   [{i+1}] 字幕片段:")
        print(f"       start_time_ms: {segment.get('start_time_ms', 'N/A')}")
        print(f"       end_time_ms: {segment.get('end_time_ms', 'N/A')}")
        print(f"       duration_ms: {segment.get('duration_ms', 'N/A')}")
        print(f"       text: {segment.get('text', 'N/A')[:50]}...")
        print(f"       has_audio: {segment.get('has_audio', 'N/A')}")
        print()


def test_tts_matching(rate_inst, subtitle_segments, tts_queue):
    """测试TTS匹配逻辑"""
    print(f"\n🎯 TTS匹配测试:")
    
    if not subtitle_segments or not tts_queue:
        print("   ❌ 字幕片段或TTS队列为空，无法测试")
        return
    
    # 测试前几个片段的匹配
    for i, segment in enumerate(subtitle_segments[:3]):
        print(f"\n   测试片段 {i+1}:")
        print(f"     字幕时间: {segment['start_time_ms']}ms - {segment['end_time_ms']}ms")
        print(f"     字幕文本: {segment['text'][:30]}...")
        
        # 手动匹配
        matched_tts = None
        for tts_item in tts_queue:
            tts_start_ms = tts_item.get('start_time', 0) * 1000
            tts_end_ms = tts_item.get('end_time', 0) * 1000
            
            print(f"     TTS时间: {tts_start_ms}ms - {tts_end_ms}ms")
            print(f"     时间差: start_diff={abs(tts_start_ms - segment['start_time_ms'])}, end_diff={abs(tts_end_ms - segment['end_time_ms'])}")
            
            # 允许100ms的误差范围
            if (abs(tts_start_ms - segment['start_time_ms']) < 100 and
                abs(tts_end_ms - segment['end_time_ms']) < 100):
                matched_tts = tts_item
                print(f"     ✅ 匹配成功！")
                break
            else:
                print(f"     ❌ 不匹配")
        
        if not matched_tts:
            print(f"     ❌ 未找到匹配的TTS音频")
        else:
            print(f"     ✅ 找到匹配: {matched_tts.get('filename', 'N/A')}")


def create_test_scenario():
    """创建测试场景"""
    temp_dir = Path(tempfile.mkdtemp(prefix="tts_matching_debug_"))
    
    # 创建测试字幕文件
    subtitle_content = """1
00:00:00,000 --> 00:00:03,000
第一段：测试配音内容。

2
00:00:05,000 --> 00:00:08,000
第二段：测试配音内容。
"""
    
    subtitle_file = temp_dir / "test_subtitle.srt"
    with open(subtitle_file, 'w', encoding='utf-8') as f:
        f.write(subtitle_content)
    
    # 创建模拟的TTS音频文件
    try:
        from pydub import AudioSegment
        from pydub.generators import Sine
        
        tts_queue = []
        
        # 第一段：TTS音频
        audio1 = Sine(440).to_audio_segment(duration=3000)  # 3秒
        audio1_path = temp_dir / "tts_1.mp3"
        audio1.export(str(audio1_path), format="mp3")
        tts_queue.append({
            'start_time': 0.0,
            'end_time': 3.0,
            'start_time_source': 0.0,
            'end_time_source': 3.0,
            'text': '第一段：测试配音内容。',
            'filename': str(audio1_path),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        })
        
        # 第二段：TTS音频
        audio2 = Sine(660).to_audio_segment(duration=3000)  # 3秒
        audio2_path = temp_dir / "tts_2.mp3"
        audio2.export(str(audio2_path), format="mp3")
        tts_queue.append({
            'start_time': 5.0,
            'end_time': 8.0,
            'start_time_source': 5.0,
            'end_time_source': 8.0,
            'text': '第二段：测试配音内容。',
            'filename': str(audio2_path),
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


def main():
    """主函数"""
    print("=" * 70)
    print("🔍 TTS音频匹配诊断")
    print("=" * 70)
    
    # 创建测试场景
    temp_dir, subtitle_file, video_file, tts_queue = create_test_scenario()
    
    try:
        print(f"📁 测试目录: {temp_dir}")
        
        # 分析TTS队列
        analyze_tts_queue(tts_queue)
        
        # 创建PreciseSpeedRate实例
        rate_inst = PreciseSpeedRate(
            queue_tts=tts_queue,
            uuid="tts_matching_test",
            novoice_mp4=str(video_file),
            source_sub=str(subtitle_file),
            target_sub=str(subtitle_file),
            cache_folder=str(temp_dir)
        )
        
        # 解析字幕
        subtitle_segments = rate_inst._parse_subtitle_timeline(str(subtitle_file))
        analyze_subtitle_segments(subtitle_segments)
        
        # 测试TTS匹配
        test_tts_matching(rate_inst, subtitle_segments, tts_queue)
        
        # 测试实际匹配方法
        print(f"\n🧪 实际匹配方法测试:")
        for i, segment in enumerate(subtitle_segments[:3]):
            matched = rate_inst._match_tts_audio(segment)
            if matched:
                print(f"   片段 {i+1}: ✅ 匹配成功 - {matched.get('filename', 'N/A')}")
            else:
                print(f"   片段 {i+1}: ❌ 匹配失败")
        
        print(f"\n💡 诊断建议:")
        print(f"   1. 检查TTS队列中的时间字段格式")
        print(f"   2. 检查字幕时间解析是否正确")
        print(f"   3. 检查时间匹配的误差范围是否合适")
        print(f"   4. 检查TTS音频文件是否存在")
        
    except Exception as e:
        print(f"❌ 诊断过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()
        
    finally:
        # 清理临时文件
        try:
            shutil.rmtree(temp_dir)
            print(f"\n🧹 已清理临时目录: {temp_dir}")
        except Exception as e:
            print(f"⚠️ 清理临时文件失败: {str(e)}")


if __name__ == "__main__":
    main() 