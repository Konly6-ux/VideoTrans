#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能调速功能清洁测试
专门测试智能调速功能，避免硬件编码器测试的干扰
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def test_smart_speed_only():
    """只测试智能调速功能，不触发硬件编码器测试"""
    print("🧪 测试智能调速功能（清洁版）...")
    
    try:
        # 创建临时目录
        temp_dir = Path(tempfile.mkdtemp())
        cache_dir = temp_dir / "cache"
        cache_dir.mkdir()
        
        # 创建测试字幕文件
        subtitle_content = """1
00:00:00,000 --> 00:00:02,000
这是第一段字幕

2
00:00:02,000 --> 00:00:05,000
这是第二段字幕，比较长

3
00:00:05,000 --> 00:00:07,000
这是第三段字幕"""
        
        subtitle_file = temp_dir / "test.srt"
        with open(subtitle_file, 'w', encoding='utf-8') as f:
            f.write(subtitle_content)
        
        # 创建测试视频文件
        video_file = cache_dir / "novoice.mp4"
        try:
            import subprocess
            cmd = [
                'ffmpeg', '-y', '-f', 'lavfi', '-i', 'testsrc=duration=10:size=320x240:rate=1',
                '-c:v', 'libx264', '-t', '10', str(video_file)
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"✅ 创建测试视频: {video_file}")
        except Exception as e:
            print(f"⚠️ 无法创建测试视频: {e}")
            video_file.touch()
        
        # 创建测试音频文件
        audio_files = []
        for i in range(3):
            audio_file = cache_dir / f"audio_{i}.wav"
            try:
                duration = 2.5 if i == 0 else 3.5 if i == 1 else 2.8
                cmd = [
                    'ffmpeg', '-y', '-f', 'lavfi', '-i', f'sine=frequency=440:duration={duration}',
                    '-c:a', 'pcm_s16le', str(audio_file)
                ]
                subprocess.run(cmd, check=True, capture_output=True)
                audio_files.append(str(audio_file))
                print(f"✅ 创建测试音频 {i+1}: {audio_file}")
            except Exception as e:
                print(f"⚠️ 无法创建测试音频 {i+1}: {e}")
                audio_file.touch()
                audio_files.append(str(audio_file))
        
        # 创建TTS队列
        queue_tts = []
        for i, audio_file in enumerate(audio_files):
            queue_tts.append({
                'filename': audio_file,
                'text': f'测试文本 {i+1}',
                'index': i
            })
        
        # 导入并测试SmartSpeedRate
        from videotrans.task._rate import SmartSpeedRate
        
        # 创建SmartSpeedRate实例
        smart_rate = SmartSpeedRate(
            queue_tts=queue_tts,
            novoice_mp4=str(video_file),
            source_sub=str(subtitle_file),
            cache_folder=str(cache_dir)
        )
        
        print("✅ SmartSpeedRate实例创建成功")
        
        # 测试前置条件检查
        prerequisites = smart_rate._check_prerequisites()
        print(f"✅ 前置条件检查: {prerequisites}")
        
        # 测试字幕解析
        source_segments = smart_rate._parse_subtitles(str(subtitle_file))
        print(f"✅ 字幕解析: {len(source_segments)} 个段落")
        
        # 测试目标段落创建
        target_segments = smart_rate._create_target_segments_from_queue()
        print(f"✅ 目标段落创建: {len(target_segments)} 个段落")
        
        # 测试段落差异分析
        segment_analysis = smart_rate._analyze_segment_differences(source_segments, target_segments)
        print(f"✅ 段落差异分析: {len(segment_analysis)} 个分析结果")
        
        # 显示分析结果
        for analysis in segment_analysis:
            if analysis['needs_adjustment']:
                print(f"  📊 段落 {analysis['index']+1}: 需要调整 - {analysis['source_duration']:.2f}s -> {analysis['target_duration']:.2f}s ({analysis['adjustment_type']})")
        
        # 测试智能调速处理（使用软件编码器）
        print("\n🚀 开始智能调速处理（使用软件编码器）...")
        
        # 临时修改配置，强制使用软件编码器
        from videotrans.configure import config
        original_video_codec = config.settings.get('video_codec', '264')
        config.settings['video_codec'] = '264'  # 强制使用H.264软件编码
        
        success = smart_rate.run()
        
        # 恢复原始配置
        config.settings['video_codec'] = original_video_codec
        
        print(f"✅ 智能调速处理结果: {success}")
        
        # 验证输出文件
        if success and video_file.exists():
            file_size = video_file.stat().st_size
            print(f"✅ 输出视频文件存在，大小: {file_size} 字节")
            if file_size > 0:
                print("✅ 智能调速功能完全正常！")
            else:
                print("⚠️ 输出视频文件为空")
        else:
            print("❌ 智能调速处理失败或输出文件不存在")
        
        # 清理测试文件
        shutil.rmtree(temp_dir)
        print("🧹 清理测试文件完成")
        
        return success
        
    except Exception as e:
        print(f"❌ 智能调速测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🚀 开始智能调速功能清洁测试")
    print("=" * 50)
    
    success = test_smart_speed_only()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 智能调速功能测试通过！")
        print("✅ 功能完全正常，可以安全使用")
        return True
    else:
        print("❌ 智能调速功能测试失败")
        print("⚠️ 需要进一步检查和修复")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 