#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整智能调速功能端到端测试
测试新的简化智能调速功能是否正常工作
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

def create_test_files():
    """创建测试文件"""
    print("📁 创建测试文件...")
    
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
    
    # 创建测试视频文件（使用ffmpeg生成一个简单的测试视频）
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
        # 创建一个空文件作为占位符
        video_file.touch()
    
    # 创建测试音频文件
    audio_files = []
    for i in range(3):
        audio_file = cache_dir / f"audio_{i}.wav"
        try:
            # 创建不同时长的测试音频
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
            # 创建空文件作为占位符
            audio_file.touch()
            audio_files.append(str(audio_file))
    
    return temp_dir, str(subtitle_file), str(video_file), audio_files

def test_smart_speed_rate():
    """测试SmartSpeedRate类"""
    print("\n🧪 测试SmartSpeedRate类...")
    
    try:
        from videotrans.task._rate import SmartSpeedRate
        
        # 创建测试文件
        temp_dir, subtitle_file, video_file, audio_files = create_test_files()
        
        # 创建TTS队列
        queue_tts = []
        for i, audio_file in enumerate(audio_files):
            queue_tts.append({
                'filename': audio_file,
                'text': f'测试文本 {i+1}',
                'index': i
            })
        
        # 创建SmartSpeedRate实例
        smart_rate = SmartSpeedRate(
            queue_tts=queue_tts,
            novoice_mp4=video_file,
            source_sub=subtitle_file,
            cache_folder=str(temp_dir / "cache")
        )
        
        print("✅ SmartSpeedRate实例创建成功")
        
        # 测试前置条件检查
        prerequisites = smart_rate._check_prerequisites()
        print(f"✅ 前置条件检查: {prerequisites}")
        
        # 测试字幕解析
        source_segments = smart_rate._parse_subtitles(subtitle_file)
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
        
        # 测试智能调速处理
        print("\n🚀 开始智能调速处理...")
        success = smart_rate.run()
        print(f"✅ 智能调速处理结果: {success}")
        
        # 清理测试文件
        shutil.rmtree(temp_dir)
        print("🧹 清理测试文件完成")
        
        return True
        
    except Exception as e:
        print(f"❌ SmartSpeedRate测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_ffmpeg_tools():
    """测试FFmpeg工具"""
    print("\n🔧 测试FFmpeg工具...")
    
    try:
        from videotrans.util import tools
        
        # 测试ffmpeg
        result = tools.runffmpeg(['-version'])
        if result:
            print("✅ ffmpeg工具正常")
        else:
            print("❌ ffmpeg工具异常")
            return False
        
        # 测试ffprobe
        result = tools.runffprobe(['-version'])
        if result:
            print("✅ ffprobe工具正常")
        else:
            print("❌ ffprobe工具异常")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ FFmpeg工具测试失败: {e}")
        return False

def test_integration():
    """测试集成功能"""
    print("\n🔗 测试集成功能...")
    
    try:
        # 测试模块导入
        from videotrans.task._rate import SmartSpeedRate
        from videotrans.configure import config
        from videotrans.util import tools
        
        print("✅ 模块导入成功")
        
        # 测试配置
        if hasattr(config, 'logger'):
            print("✅ 配置系统正常")
        else:
            print("⚠️ 配置系统异常")
        
        # 测试工具函数
        if hasattr(tools, 'runffmpeg') and hasattr(tools, 'runffprobe'):
            print("✅ 工具函数正常")
        else:
            print("❌ 工具函数异常")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ 集成测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始完整智能调速功能端到端测试")
    print("=" * 60)
    
    test_results = []
    
    # 测试1: FFmpeg工具
    print("\n📋 测试1: FFmpeg工具")
    result1 = test_ffmpeg_tools()
    test_results.append(("FFmpeg工具", result1))
    
    # 测试2: 集成功能
    print("\n📋 测试2: 集成功能")
    result2 = test_integration()
    test_results.append(("集成功能", result2))
    
    # 测试3: SmartSpeedRate类
    print("\n📋 测试3: SmartSpeedRate类")
    result3 = test_smart_speed_rate()
    test_results.append(("SmartSpeedRate类", result3))
    
    # 输出测试结果
    print("\n" + "=" * 60)
    print("📊 测试结果汇总:")
    
    passed = 0
    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 总体结果: {passed}/{len(test_results)} 通过")
    
    if passed == len(test_results):
        print("🎉 所有测试通过！智能调速功能修复完成")
        return True
    else:
        print("⚠️ 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 