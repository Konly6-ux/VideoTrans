#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精确调速功能验证脚本
检查精确调速功能是否正常工作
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
from videotrans.util import tools


def create_test_files():
    """创建测试文件"""
    temp_dir = Path(tempfile.mkdtemp(prefix="test_precise_"))
    
    # 创建测试字幕文件
    subtitle_content = """1
00:00:00,000 --> 00:00:03,000
这是第一段字幕，测试精确调速功能。

2
00:00:03,500 --> 00:00:06,500
这是第二段字幕，继续测试。

3
00:00:07,000 --> 00:00:10,000
这是第三段字幕，最后测试。
"""
    
    subtitle_file = temp_dir / "test_subtitle.srt"
    with open(subtitle_file, 'w', encoding='utf-8') as f:
        f.write(subtitle_content)
    
    # 创建测试音频文件（使用pydub创建）
    try:
        from pydub import AudioSegment
        from pydub.generators import Sine
        
        # 创建3个不同时长的音频片段
        audio_segments = []
        
        # 第一段：2秒（比字幕短1秒）
        audio1 = Sine(440).to_audio_segment(duration=2000)
        audio1_path = temp_dir / "audio1.wav"
        audio1.export(str(audio1_path), format="wav")
        audio_segments.append({
            'start_time': 0.0,  # 秒为单位
            'end_time': 3.0,    # 秒为单位，对应字幕时间
            'start_time_source': 0.0,
            'end_time_source': 3.0,
            'text': '这是第一段字幕，测试精确调速功能。',
            'filename': str(audio1_path)
        })
        
        # 第二段：4秒（比字幕长0.5秒）
        audio2 = Sine(880).to_audio_segment(duration=4000)
        audio2_path = temp_dir / "audio2.wav"
        audio2.export(str(audio2_path), format="wav")
        audio_segments.append({
            'start_time': 3.5,  # 秒为单位，对应字幕时间
            'end_time': 6.5,    # 秒为单位，对应字幕时间
            'start_time_source': 3.5,
            'end_time_source': 6.5,
            'text': '这是第二段字幕，继续测试。',
            'filename': str(audio2_path)
        })
        
        # 第三段：2.5秒（比字幕短0.5秒）
        audio3 = Sine(660).to_audio_segment(duration=2500)
        audio3_path = temp_dir / "audio3.wav"
        audio3.export(str(audio3_path), format="wav")
        audio_segments.append({
            'start_time': 7.0,  # 秒为单位，对应字幕时间
            'end_time': 10.0,   # 秒为单位，对应字幕时间
            'start_time_source': 7.0,
            'end_time_source': 10.0,
            'text': '这是第三段字幕，最后测试。',
            'filename': str(audio3_path)
        })
        
    except ImportError:
        print("警告：pydub未安装，无法创建测试音频文件")
        audio_segments = []
    
    # 创建测试视频文件（使用ffmpeg创建）
    video_file = temp_dir / "test_video.mp4"
    try:
        # 创建一个简单的测试视频
        cmd = [
            config.FFMPEG_BIN, '-y',
            '-f', 'lavfi',
            '-i', 'testsrc=duration=10:size=320x240:rate=1',
            '-c:v', 'libx264',
            '-preset', 'ultrafast',
            '-crf', '23',
            str(video_file)
        ]
        
        import subprocess
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"警告：创建测试视频失败: {result.stderr}")
            # 创建一个空文件作为占位符
            video_file.touch()
            
    except Exception as e:
        print(f"警告：创建测试视频失败: {str(e)}")
        video_file.touch()
    
    return temp_dir, subtitle_file, video_file, audio_segments


def test_precise_speed_rate():
    """测试精确调速功能"""
    print("🔍 开始测试精确调速功能...")
    
    # 创建测试文件
    temp_dir, subtitle_file, video_file, audio_segments = create_test_files()
    
    try:
        print(f"📁 测试目录: {temp_dir}")
        print(f"📄 字幕文件: {subtitle_file}")
        print(f"🎬 视频文件: {video_file}")
        print(f"🎵 音频片段数量: {len(audio_segments)}")
        
        # 检查文件是否存在
        if not subtitle_file.exists():
            print("❌ 字幕文件不存在")
            return False
        
        if not video_file.exists():
            print("❌ 视频文件不存在")
            return False
        
        if not audio_segments:
            print("❌ 没有音频片段")
            return False
        
        # 创建PreciseSpeedRate实例
        print("\n🎯 创建PreciseSpeedRate实例...")
        rate_inst = PreciseSpeedRate(
            queue_tts=audio_segments,
            uuid="test_uuid",
            novoice_mp4=str(video_file),
            source_sub=str(subtitle_file),
            target_sub=str(subtitle_file),  # 使用相同文件作为目标
            cache_folder=str(temp_dir)
        )
        
        print("✅ PreciseSpeedRate实例创建成功")
        
        # 测试字幕解析
        print("\n📝 测试字幕解析...")
        segments = rate_inst._parse_subtitle_timeline(str(subtitle_file))
        if segments:
            print(f"✅ 字幕解析成功，共 {len(segments)} 个段落")
            for i, seg in enumerate(segments[:2]):  # 显示前2个段落
                print(f"   段落 {i+1}: {seg['start_time_ms']}ms - {seg['end_time_ms']}ms ({seg['duration_ms']}ms)")
        else:
            print("❌ 字幕解析失败")
            return False
        
        # 测试音频片段处理
        print("\n🎵 测试音频片段处理...")
        processed_segments = rate_inst._process_audio_segments()
        if processed_segments:
            print(f"✅ 音频片段处理成功，共 {len(processed_segments)} 个片段")
            for i, seg in enumerate(processed_segments[:2]):  # 显示前2个片段
                print(f"   片段 {i+1}: {seg['start_time_ms']}ms - {seg['end_time_ms']}ms ({seg['duration_ms']}ms)")
                print(f"      原始时长: {seg.get('original_duration_ms', 'N/A')}ms")
                print(f"      目标时长: {seg.get('target_duration_ms', 'N/A')}ms")
        else:
            print("❌ 音频片段处理失败")
            return False
        
        # 测试音频合并
        print("\n🔗 测试音频合并...")
        if rate_inst._merge_audio_segments(processed_segments):
            print("✅ 音频合并成功")
            if rate_inst.output_audio.exists():
                print(f"   输出音频文件: {rate_inst.output_audio}")
                print(f"   文件大小: {rate_inst.output_audio.stat().st_size} 字节")
            else:
                print("❌ 输出音频文件不存在")
                return False
        else:
            print("❌ 音频合并失败")
            return False
        
        # 测试字幕生成
        print("\n📝 测试字幕生成...")
        if rate_inst._generate_aligned_subtitle(processed_segments):
            print("✅ 字幕生成成功")
            if rate_inst.output_subtitle.exists():
                print(f"   输出字幕文件: {rate_inst.output_subtitle}")
                # 显示生成的字幕内容
                with open(rate_inst.output_subtitle, 'r', encoding='utf-8') as f:
                    content = f.read()
                    print(f"   字幕内容预览:\n{content[:200]}...")
            else:
                print("❌ 输出字幕文件不存在")
                return False
        else:
            print("❌ 字幕生成失败")
            return False
        
        print("\n🎉 所有测试通过！精确调速功能正常工作")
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


def check_configuration():
    """检查配置设置"""
    print("🔧 检查配置设置...")
    
    # 检查FFmpeg
    if hasattr(config, 'FFMPEG_BIN') and config.FFMPEG_BIN:
        print(f"✅ FFmpeg路径: {config.FFMPEG_BIN}")
        # 检查FFmpeg是否可用
        try:
            import subprocess
            result = subprocess.run([config.FFMPEG_BIN, '-version'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ FFmpeg可用")
            else:
                print("❌ FFmpeg不可用")
        except Exception as e:
            print(f"❌ FFmpeg检查失败: {str(e)}")
    else:
        print("❌ FFmpeg路径未配置")
    
    # 检查pydub
    try:
        from pydub import AudioSegment
        print("✅ pydub可用")
    except ImportError:
        print("❌ pydub未安装")
    
    # 检查配置参数
    if hasattr(config, 'settings'):
        print(f"✅ 配置设置可用")
        # 显示一些关键配置
        key_settings = ['audio_rate', 'video_rate', 'voice_autorate', 'video_autorate']
        for key in key_settings:
            value = config.settings.get(key, '未设置')
            print(f"   {key}: {value}")
    else:
        print("❌ 配置设置不可用")


def main():
    """主函数"""
    print("=" * 60)
    print("🎯 精确调速功能验证脚本")
    print("=" * 60)
    
    # 检查配置
    check_configuration()
    
    print("\n" + "=" * 60)
    
    # 运行测试
    success = test_precise_speed_rate()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 验证结果: 精确调速功能正常工作")
    else:
        print("❌ 验证结果: 精确调速功能存在问题")
    print("=" * 60)


if __name__ == "__main__":
    main() 