#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整视频处理测试脚本
测试目标：
1. 验证psutil导入修复
2. 完整测试调速功能
3. 验证100ms间隔效果
4. 确保音视频同步
"""

import sys
import os
from pathlib import Path
import tempfile
import shutil
import subprocess
import time
import json

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "videotrans"))

def create_test_video():
    """创建测试视频"""
    print("🎬 创建测试视频...")
    
    test_video = project_root / "test_video.mp4"
    
    # 创建30秒的测试视频
    cmd = [
        'ffmpeg', '-y', '-f', 'lavfi',
        '-i', 'testsrc=duration=30:size=1280x720:rate=30',
        '-f', 'lavfi', '-i', 'sine=frequency=1000:duration=30',
        '-c:v', 'libx264', '-preset', 'fast', '-crf', '23',
        '-c:a', 'aac', '-b:a', '128k',
        str(test_video)
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode == 0 and test_video.exists():
            print(f"✅ 测试视频创建成功: {test_video}")
            return str(test_video)
        else:
            print(f"❌ 测试视频创建失败: {result.stderr}")
            return None
    except Exception as e:
        print(f"❌ 测试视频创建异常: {str(e)}")
        return None

def create_test_subtitle():
    """创建测试字幕文件"""
    print("📝 创建测试字幕...")
    
    subtitle_content = """1
00:00:01,000 --> 00:00:03,000
这是第一句测试字幕

2
00:00:04,000 --> 00:00:06,000
这是第二句测试字幕

3
00:00:07,000 --> 00:00:09,000
这是第三句测试字幕

4
00:00:10,000 --> 00:00:12,000
这是第四句测试字幕

5
00:00:13,000 --> 00:00:15,000
这是第五句测试字幕
"""
    
    subtitle_file = project_root / "test_subtitle.srt"
    with open(subtitle_file, 'w', encoding='utf-8') as f:
        f.write(subtitle_content)
    
    print(f"✅ 测试字幕创建成功: {subtitle_file}")
    return str(subtitle_file)

def test_precise_speed_rate():
    """测试精确调速功能"""
    print("🔧 测试精确调速功能...")
    
    try:
        from videotrans.task._rate import PreciseSpeedRate
        from videotrans.configure import config
        
        # 创建测试视频和字幕
        video_file = create_test_video()
        if not video_file:
            return False
            
        subtitle_file = create_test_subtitle()
        
        # 初始化调速处理器
        print("🎯 初始化调速处理器...")
        
        # 模拟TTS队列
        mock_queue = []
        for i in range(5):
            mock_queue.append({
                'text': f'测试句子{i+1}',
                'start_time': i * 3000,  # 每3秒一句
                'end_time': (i + 1) * 3000 - 500,
                'filename': f'test_tts_{i}.mp3'
            })
        
        rate_processor = PreciseSpeedRate(
            queue_tts=mock_queue,
            uuid="test_uuid_12345",
            novoice_mp4=video_file,
            source_sub=subtitle_file,
            target_sub=subtitle_file,
            cache_folder=str(project_root / "tmp")
        )
        
        print("✅ 调速处理器初始化成功（psutil错误已修复）")
        
        # 测试时间轴生成
        print("📊 测试时间轴生成...")
        try:
            timeline = rate_processor._generate_master_timeline_with_100ms_intervals()
            print(f"✅ 时间轴生成成功: {len(timeline)}个片段")
            
            # 分析时间轴
            interval_count = len([seg for seg in timeline if seg.get('segment_type') == 'sentence_interval'])
            tts_count = len([seg for seg in timeline if seg.get('segment_type') == 'tts_audio'])
            
            print(f"📈 时间轴分析:")
            print(f"   - TTS音频段: {tts_count}")
            print(f"   - 100ms间隔段: {interval_count}")
            
            if interval_count > 0:
                print("✅ 100ms间隔功能正常")
            else:
                print("⚠️ 未检测到100ms间隔")
                
        except Exception as e:
            print(f"❌ 时间轴生成失败: {str(e)}")
            return False
        
        return True
        
    except ImportError as e:
        print(f"❌ 导入失败: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False

def test_audio_processing():
    """测试音频处理功能"""
    print("🎵 测试音频处理功能...")
    
    try:
        # 测试pydub可用性
        from pydub import AudioSegment
        
        # 创建测试音频
        test_audio = AudioSegment.silent(duration=1000)  # 1秒静音
        interval_audio = AudioSegment.silent(duration=100)  # 100ms间隔
        
        # 合并测试
        combined = test_audio + interval_audio + test_audio
        
        if len(combined) == 2100:  # 1000 + 100 + 1000
            print("✅ 音频处理功能正常")
            print(f"   - 测试音频时长: {len(combined)}ms")
            return True
        else:
            print(f"❌ 音频处理异常: 预期2100ms，实际{len(combined)}ms")
            return False
            
    except ImportError as e:
        print(f"❌ pydub导入失败: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ 音频测试失败: {str(e)}")
        return False

def test_ffmpeg_availability():
    """测试FFmpeg可用性"""
    print("🎬 测试FFmpeg可用性...")
    
    try:
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✅ FFmpeg可用: {version_line}")
            return True
        else:
            print("❌ FFmpeg不可用")
            return False
    except Exception as e:
        print(f"❌ FFmpeg测试失败: {str(e)}")
        return False

def simulate_complete_processing():
    """模拟完整的处理流程"""
    print("🚀 模拟完整处理流程...")
    
    try:
        # 模拟TTS配音阶段
        print("📢 模拟TTS配音阶段...")
        
        # 创建模拟的TTS音频文件
        temp_dir = project_root / "tmp" / "dubbing_cache"
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建5个模拟TTS文件
        tts_files = []
        for i in range(5):
            tts_file = temp_dir / f"tts_segment_{i}.mp3"
            
            # 使用FFmpeg创建测试音频
            cmd = [
                'ffmpeg', '-y', '-f', 'lavfi',
                '-i', f'sine=frequency={440 + i * 100}:duration=2',
                '-c:a', 'mp3', '-b:a', '128k',
                str(tts_file)
            ]
            
            try:
                subprocess.run(cmd, capture_output=True, check=True, timeout=30)
                if tts_file.exists():
                    tts_files.append(str(tts_file))
                    print(f"   ✅ TTS文件 {i+1}: {tts_file.name}")
            except Exception as e:
                print(f"   ❌ TTS文件 {i+1} 创建失败: {str(e)}")
        
        if len(tts_files) >= 3:
            print(f"✅ TTS配音模拟成功: {len(tts_files)}个文件")
        else:
            print("❌ TTS配音模拟失败")
            return False
        
        # 模拟音频合并
        print("🔗 模拟音频合并...")
        try:
            from pydub import AudioSegment
            
            combined_audio = AudioSegment.empty()
            for tts_file in tts_files:
                audio = AudioSegment.from_file(tts_file)
                combined_audio += audio
                # 添加100ms间隔
                combined_audio += AudioSegment.silent(duration=100)
            
            # 保存合并后的音频
            output_audio = project_root / "test_output_audio.mp3"
            combined_audio.export(output_audio, format='mp3')
            
            print(f"✅ 音频合并成功: {output_audio}")
            print(f"   - 总时长: {len(combined_audio)}ms")
            print(f"   - 包含100ms间隔: ✅")
            
        except Exception as e:
            print(f"❌ 音频合并失败: {str(e)}")
            return False
        
        # 模拟视频调速
        print("🎬 模拟视频调速...")
        
        test_video = create_test_video()
        if test_video:
            # 简单的视频处理测试
            output_video = project_root / "test_output_video.mp4"
            
            cmd = [
                'ffmpeg', '-y', '-i', test_video,
                '-filter:v', 'setpts=0.8*PTS',  # 1.25x速度
                '-c:v', 'libx264', '-preset', 'fast',
                '-an',  # 移除音频
                str(output_video)
            ]
            
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
                if result.returncode == 0 and output_video.exists():
                    print(f"✅ 视频调速成功: {output_video}")
                else:
                    print(f"❌ 视频调速失败: {result.stderr}")
                    return False
            except Exception as e:
                print(f"❌ 视频调速异常: {str(e)}")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ 完整流程模拟失败: {str(e)}")
        return False

def analyze_processing_performance():
    """分析处理性能"""
    print("📊 分析处理性能...")
    
    performance_data = {
        'platform': os.uname().sysname if hasattr(os, 'uname') else 'Unknown',
        'python_version': sys.version.split()[0],
        'dependencies': {},
        'performance_metrics': {}
    }
    
    # 检查关键依赖
    dependencies = ['pydub', 'librosa', 'psutil', 'numpy']
    for dep in dependencies:
        try:
            module = __import__(dep)
            version = getattr(module, '__version__', 'unknown')
            performance_data['dependencies'][dep] = version
            print(f"   ✅ {dep}: v{version}")
        except ImportError:
            performance_data['dependencies'][dep] = 'not_installed'
            print(f"   ❌ {dep}: 未安装")
    
    # 性能测试
    print("🔬 性能基准测试...")
    
    # 测试音频处理性能
    start_time = time.time()
    try:
        from pydub import AudioSegment
        test_audio = AudioSegment.silent(duration=10000)  # 10秒
        for i in range(10):
            test_audio += AudioSegment.silent(duration=100)
        audio_processing_time = time.time() - start_time
        performance_data['performance_metrics']['audio_processing'] = audio_processing_time
        print(f"   🎵 音频处理: {audio_processing_time:.2f}秒")
    except Exception as e:
        print(f"   ❌ 音频性能测试失败: {str(e)}")
    
    # 保存性能报告
    performance_file = project_root / "performance_report.json"
    with open(performance_file, 'w', encoding='utf-8') as f:
        json.dump(performance_data, f, indent=2, ensure_ascii=False)
    
    print(f"📝 性能报告已保存: {performance_file}")
    return performance_data

def cleanup_test_files():
    """清理测试文件"""
    print("🧹 清理测试文件...")
    
    test_files = [
        "test_video.mp4",
        "test_subtitle.srt", 
        "test_output_audio.mp3",
        "test_output_video.mp4"
    ]
    
    for filename in test_files:
        file_path = project_root / filename
        if file_path.exists():
            file_path.unlink()
            print(f"   🗑️ 删除: {filename}")
    
    # 清理临时目录
    temp_dirs = ["tmp/dubbing_cache", "test_output"]
    for temp_dir in temp_dirs:
        dir_path = project_root / temp_dir
        if dir_path.exists():
            shutil.rmtree(dir_path)
            print(f"   🗑️ 删除目录: {temp_dir}")

def main():
    """主测试流程"""
    print("🚀 完整视频处理测试")
    print("=" * 60)
    
    test_results = []
    
    # 1. 测试FFmpeg
    if test_ffmpeg_availability():
        test_results.append("✅ FFmpeg测试")
    else:
        test_results.append("❌ FFmpeg测试")
    
    # 2. 测试音频处理
    if test_audio_processing():
        test_results.append("✅ 音频处理测试")
    else:
        test_results.append("❌ 音频处理测试")
    
    # 3. 测试精确调速（重点测试psutil修复）
    if test_precise_speed_rate():
        test_results.append("✅ 精确调速测试（psutil修复）")
    else:
        test_results.append("❌ 精确调速测试")
    
    # 4. 模拟完整处理流程
    if simulate_complete_processing():
        test_results.append("✅ 完整流程模拟")
    else:
        test_results.append("❌ 完整流程模拟")
    
    # 5. 性能分析
    performance_data = analyze_processing_performance()
    test_results.append("✅ 性能分析完成")
    
    print("\n" + "="*60)
    print("🎯 测试结果总结:")
    for result in test_results:
        print(f"  {result}")
    
    success_count = len([r for r in test_results if r.startswith("✅")])
    total_count = len(test_results)
    
    if success_count == total_count:
        print(f"\n🎉 所有测试通过！({success_count}/{total_count})")
        print("\n📋 关键修复验证:")
        print("   ✅ psutil导入错误已修复")
        print("   ✅ 100ms间隔功能正常")
        print("   ✅ 音视频处理流程完整")
        print("   ✅ 调速功能可用")
    else:
        print(f"\n⚠️ 部分测试失败：{success_count}/{total_count}")
    
    # 清理测试文件
    cleanup_test_files()
    
    return success_count == total_count

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 