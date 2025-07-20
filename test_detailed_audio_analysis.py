#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细音频分析测试
检查处理过程中每个步骤的音频状态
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


def create_test_audio():
    """创建测试音频文件"""
    temp_dir = Path(tempfile.mkdtemp(prefix="audio_analysis_"))
    
    try:
        from pydub import AudioSegment
        from pydub.generators import Sine
        
        # 创建有声音的音频文件
        audio = Sine(440).to_audio_segment(duration=3000)  # 3秒，440Hz正弦波
        audio_path = temp_dir / "test_audio.mp3"
        audio.export(str(audio_path), format="mp3")
        
        print(f"✅ 创建测试音频: {audio_path}")
        print(f"   时长: 3秒")
        print(f"   频率: 440Hz")
        
        return temp_dir, audio_path
        
    except ImportError:
        print("❌ pydub未安装，无法创建测试音频")
        return temp_dir, None


def check_audio_file(audio_file, description=""):
    """检查音频文件"""
    if not audio_file or not Path(audio_file).exists():
        print(f"❌ {description}: 文件不存在")
        return False
    
    try:
        # 检查文件大小
        file_size = Path(audio_file).stat().st_size
        print(f"📁 {description}: {Path(audio_file).name} ({file_size} 字节)")
        
        # 检查音频时长
        cmd = [
            config.FFPROBE_BIN, '-v', 'quiet',
            '-show_entries', 'format=duration',
            '-of', 'csv=p=0', str(audio_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            duration = float(result.stdout.strip())
            print(f"   时长: {duration:.2f}秒")
        else:
            print(f"   时长: 无法获取")
        
        # 检查音频流信息
        cmd = [
            config.FFPROBE_BIN, '-v', 'quiet',
            '-select_streams', 'a',
            '-show_entries', 'stream=codec_name,channels,sample_rate',
            '-of', 'csv=p=0', str(audio_file)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            print(f"   音频信息: {result.stdout.strip()}")
        else:
            print(f"   音频信息: 无法获取")
        
        # 检查是否有声音（通过音量分析）
        cmd = [
            config.FFMPEG_BIN, '-i', str(audio_file),
            '-af', 'volumedetect',
            '-f', 'null', '-'
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            # 解析音量信息
            lines = result.stderr.split('\n')
            mean_volume = None
            max_volume = None
            
            for line in lines:
                if 'mean_volume' in line:
                    mean_volume = line.split(':')[1].strip()
                elif 'max_volume' in line:
                    max_volume = line.split(':')[1].strip()
            
            if mean_volume and max_volume:
                print(f"   音量: 平均={mean_volume}, 最大={max_volume}")
                
                # 检查是否为静音
                try:
                    mean_db = float(mean_volume.split()[0])
                    if mean_db < -50:  # 平均音量低于-50dB认为是静音
                        print(f"   ⚠️ 警告: 音频可能为静音 (平均音量: {mean_db}dB)")
                        return False
                    else:
                        print(f"   ✅ 音频有声音 (平均音量: {mean_db}dB)")
                        return True
                except:
                    print(f"   📊 音量信息: {mean_volume}, {max_volume}")
                    return True
            else:
                print(f"   📊 音量信息: 无法解析")
                return True
        else:
            print(f"   📊 音量检测失败")
            return True
            
    except Exception as e:
        print(f"❌ {description}: 检查失败 - {str(e)}")
        return False


def test_audio_processing_steps():
    """测试音频处理的每个步骤"""
    print("🔍 开始详细音频分析测试...")
    
    # 创建测试音频
    temp_dir, test_audio = create_test_audio()
    
    if not test_audio:
        print("❌ 无法创建测试音频，测试终止")
        return False
    
    try:
        print(f"\n📁 测试目录: {temp_dir}")
        
        # 1. 检查原始测试音频
        print("\n🎵 步骤1: 检查原始测试音频")
        original_has_sound = check_audio_file(test_audio, "原始测试音频")
        
        # 2. 测试静音音频生成
        print("\n🔇 步骤2: 测试静音音频生成")
        silent_audio = temp_dir / "silent_audio.mp3"
        
        cmd = [
            config.FFMPEG_BIN, '-y',
            '-f', 'lavfi',
            '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100',
            '-t', '3',
            '-c:a', 'mp3',
            '-b:a', '128k',
            str(silent_audio)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            silent_has_sound = check_audio_file(silent_audio, "生成的静音音频")
        else:
            print(f"❌ 生成静音音频失败: {result.stderr}")
            silent_has_sound = False
        
        # 3. 测试音频合并
        print("\n🔗 步骤3: 测试音频合并")
        merged_audio = temp_dir / "merged_audio.mp3"
        
        # 创建合并列表
        concat_list = temp_dir / "concat_list.txt"
        with open(concat_list, 'w', encoding='utf-8') as f:
            f.write(f"file '{test_audio.as_posix()}'\n")
            f.write(f"file '{silent_audio.as_posix()}'\n")
        
        cmd = [
            config.FFMPEG_BIN, '-y',
            '-f', 'concat',
            '-safe', '0',
            '-i', str(concat_list),
            '-c', 'copy',
            str(merged_audio)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            merged_has_sound = check_audio_file(merged_audio, "合并后的音频")
        else:
            print(f"❌ 音频合并失败: {result.stderr}")
            merged_has_sound = False
        
        # 4. 测试音频转码
        print("\n🔄 步骤4: 测试音频转码")
        transcoded_audio = temp_dir / "transcoded_audio.mp3"
        
        cmd = [
            config.FFMPEG_BIN, '-y',
            '-i', str(test_audio),
            '-c:a', 'aac',
            '-b:a', '128k',
            str(transcoded_audio)
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            transcoded_has_sound = check_audio_file(transcoded_audio, "转码后的音频")
        else:
            print(f"❌ 音频转码失败: {result.stderr}")
            transcoded_has_sound = False
        
        # 5. 分析结果
        print("\n📊 音频处理步骤分析结果:")
        print(f"  原始音频有声音: {'✅' if original_has_sound else '❌'}")
        print(f"  静音音频生成: {'✅' if silent_has_sound else '❌'}")
        print(f"  音频合并: {'✅' if merged_has_sound else '❌'}")
        print(f"  音频转码: {'✅' if transcoded_has_sound else '❌'}")
        
        # 6. 检查PreciseSpeedRate中的音频处理方法
        print("\n🔧 步骤5: 检查PreciseSpeedRate音频处理方法")
        
        # 创建测试场景
        subtitle_content = """1
00:00:00,000 --> 00:00:03,000
测试配音内容。
"""
        
        subtitle_file = temp_dir / "test_subtitle.srt"
        with open(subtitle_file, 'w', encoding='utf-8') as f:
            f.write(subtitle_content)
        
        video_file = temp_dir / "test_video.mp4"
        video_file.touch()  # 创建空视频文件
        
        tts_queue = [{
            'start_time': 0.0,
            'end_time': 3.0,
            'start_time_source': 0.0,
            'end_time_source': 3.0,
            'text': '测试配音内容。',
            'filename': str(test_audio),
            'role': 'zh-CN-XiaoxiaoNeural',
            'rate': '+0%',
            'volume': '+0%',
            'pitch': '+0%',
            'tts_type': 'edge'
        }]
        
        # 创建PreciseSpeedRate实例
        rate_inst = PreciseSpeedRate(
            queue_tts=tts_queue,
            uuid="audio_analysis_test",
            novoice_mp4=str(video_file),
            source_sub=str(subtitle_file),
            target_sub=str(subtitle_file),
            cache_folder=str(temp_dir)
        )
        
        # 测试音频片段处理
        segment = {
            'start_time_ms': 0,
            'end_time_ms': 3000,
            'text': '测试配音内容。',
            'has_audio': True
        }
        
        audio_segment = rate_inst._process_audio_segment(segment, 0)
        if audio_segment:
            processed_audio = audio_segment.get('audio_file')
            if processed_audio:
                processed_has_sound = check_audio_file(processed_audio, "PreciseSpeedRate处理的音频")
            else:
                print("❌ PreciseSpeedRate音频处理: 未生成音频文件")
                processed_has_sound = False
        else:
            print("❌ PreciseSpeedRate音频处理: 处理失败")
            processed_has_sound = False
        
        print(f"  PreciseSpeedRate音频处理: {'✅' if processed_has_sound else '❌'}")
        
        # 总结
        print("\n🎯 问题诊断总结:")
        all_steps_ok = all([
            original_has_sound,
            silent_has_sound,
            merged_has_sound,
            transcoded_has_sound,
            processed_has_sound
        ])
        
        if all_steps_ok:
            print("✅ 所有音频处理步骤都正常")
            print("🔍 问题可能出现在其他环节")
        else:
            print("❌ 发现音频处理问题:")
            if not original_has_sound:
                print("   - 原始测试音频没有声音")
            if not silent_has_sound:
                print("   - 静音音频生成有问题")
            if not merged_has_sound:
                print("   - 音频合并有问题")
            if not transcoded_has_sound:
                print("   - 音频转码有问题")
            if not processed_has_sound:
                print("   - PreciseSpeedRate音频处理有问题")
        
        return all_steps_ok
        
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
    print("🔍 详细音频分析测试")
    print("=" * 70)
    
    # 运行测试
    success = test_audio_processing_steps()
    
    print("\n" + "=" * 70)
    if success:
        print("✅ 音频处理步骤分析完成")
        print("🔍 所有音频处理步骤都正常")
        print("💡 建议检查其他可能的问题")
    else:
        print("❌ 发现音频处理问题")
        print("🔧 需要修复音频处理逻辑")
    print("=" * 70)


if __name__ == "__main__":
    main() 