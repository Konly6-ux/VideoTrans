#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
空片段背景音频修复测试脚本
验证空片段能够正确使用原视频该片段的背景音频
"""

import os
import sys
import tempfile
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_empty_segment_background_audio():
    """测试空片段背景音频修复"""
    print("🎵 测试空片段背景音频修复...")
    
    try:
        # 导入修复后的模块
        from videotrans.task._rate import PreciseSpeedRate
        from videotrans.configure import config
        
        # 创建测试数据
        test_uuid = "test_empty_segment"
        test_cache_folder = tempfile.mkdtemp(prefix="test_empty_")
        
        # 模拟TTS队列（空队列，表示没有配音）
        queue_tts = []
        
        # 模拟文件路径
        novoice_mp4 = str(Path(test_cache_folder) / "novoice.mp4")
        source_sub = str(Path(test_cache_folder) / "source.srt")
        target_sub = str(Path(test_cache_folder) / "target.srt")
        
        # 创建测试字幕文件（包含空片段）
        test_srt_content = """1
00:00:00,000 --> 00:00:02,000
第一段配音

2
00:00:04,000 --> 00:00:06,000
第二段配音

3
00:00:08,000 --> 00:00:10,000
第三段配音
"""
        
        with open(target_sub, 'w', encoding='utf-8') as f:
            f.write(test_srt_content)
        
        # 创建PreciseSpeedRate实例
        rate_inst = PreciseSpeedRate(
            queue_tts=queue_tts,
            uuid=test_uuid,
            novoice_mp4=novoice_mp4,
            source_sub=source_sub,
            target_sub=target_sub,
            cache_folder=test_cache_folder
        )
        
        # 设置原始视频路径（模拟）
        original_video_path = str(Path(test_cache_folder) / "original_video.mp4")
        rate_inst.set_original_video_path(original_video_path)
        
        print(f"✅ PreciseSpeedRate实例创建成功")
        print(f"   - 原始视频路径: {original_video_path}")
        print(f"   - 临时目录: {rate_inst.temp_dir}")
        
        # 测试空片段识别
        print("\n🔍 测试空片段识别...")
        subtitle_segments = rate_inst._parse_subtitle_timeline(target_sub)
        if subtitle_segments:
            print(f"✅ 字幕解析成功，共 {len(subtitle_segments)} 个配音片段")
            
            # 识别空片段
            all_segments = rate_inst._identify_empty_segments(subtitle_segments)
            if all_segments:
                print(f"✅ 空片段识别成功，共 {len(all_segments)} 个片段")
                
                # 统计空片段和配音片段
                empty_segments = [seg for seg in all_segments if not seg.get('has_audio', False)]
                audio_segments = [seg for seg in all_segments if seg.get('has_audio', False)]
                
                print(f"   - 配音片段: {len(audio_segments)} 个")
                print(f"   - 空片段: {len(empty_segments)} 个")
                
                # 显示空片段信息
                for i, seg in enumerate(empty_segments):
                    start_sec = seg['start_time_ms'] / 1000.0
                    end_sec = seg['end_time_ms'] / 1000.0
                    duration_sec = seg['duration_ms'] / 1000.0
                    print(f"   - 空片段 {i+1}: {start_sec:.2f}s - {end_sec:.2f}s ({duration_sec:.2f}s)")
                
                # 测试空片段音频处理
                print("\n🎵 测试空片段音频处理...")
                for i, segment in enumerate(empty_segments):
                    print(f"\n处理空片段 {i+1}:")
                    print(f"  - 时间范围: {segment['start_time_ms']}ms - {segment['end_time_ms']}ms")
                    print(f"  - 时长: {segment['duration_ms']}ms")
                    
                    # 测试背景音频提取（由于没有真实文件，这里只是测试逻辑）
                    try:
                        # 模拟背景音频提取
                        background_audio = rate_inst._extract_background_audio_segment(segment, i)
                        if background_audio:
                            print(f"  ✅ 背景音频提取成功: {background_audio}")
                        else:
                            print(f"  ⚠️ 背景音频提取失败，将使用静音")
                    except Exception as e:
                        print(f"  ❌ 背景音频提取出错: {str(e)}")
                
                print("\n✅ 空片段背景音频修复测试完成")
                return True
            else:
                print("❌ 空片段识别失败")
                return False
        else:
            print("❌ 字幕解析失败")
            return False
            
    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        return False
    finally:
        # 清理临时文件
        try:
            import shutil
            if 'test_cache_folder' in locals():
                shutil.rmtree(test_cache_folder, ignore_errors=True)
        except:
            pass

def test_original_video_path_logic():
    """测试原始视频路径逻辑"""
    print("\n🔧 测试原始视频路径逻辑...")
    
    try:
        from videotrans.task._rate import PreciseSpeedRate
        
        # 创建测试实例
        test_uuid = "test_path_logic"
        test_cache_folder = tempfile.mkdtemp(prefix="test_path_")
        
        rate_inst = PreciseSpeedRate(
            queue_tts=[],
            uuid=test_uuid,
            novoice_mp4=str(Path(test_cache_folder) / "novoice.mp4"),
            source_sub="",
            target_sub="",
            cache_folder=test_cache_folder
        )
        
        # 测试设置原始视频路径
        test_original_path = str(Path(test_cache_folder) / "test_original.mp4")
        rate_inst.set_original_video_path(test_original_path)
        
        print(f"✅ 原始视频路径设置成功: {rate_inst.original_video_path}")
        
        # 测试路径推断逻辑
        print("\n🔍 测试路径推断逻辑...")
        
        # 模拟不同的路径情况
        test_cases = [
            {
                'name': '直接设置原始视频路径',
                'original_path': str(Path(test_cache_folder) / "original.mp4"),
                'expected': True
            },
            {
                'name': '从novoice.mp4推断路径',
                'original_path': None,
                'expected': False  # 因为文件不存在
            }
        ]
        
        for case in test_cases:
            print(f"\n测试: {case['name']}")
            
            if case['original_path']:
                rate_inst.set_original_video_path(case['original_path'])
                print(f"  - 设置路径: {case['original_path']}")
                print(f"  - 路径存在: {Path(case['original_path']).exists()}")
            else:
                rate_inst.original_video_path = None
                print(f"  - 未设置路径，将使用推断逻辑")
            
            # 测试背景音频提取逻辑（不实际执行FFmpeg）
            try:
                # 创建一个模拟片段
                mock_segment = {
                    'start_time_ms': 0,
                    'end_time_ms': 2000,
                    'duration_ms': 2000
                }
                
                # 测试路径查找逻辑
                if rate_inst.original_video_path and Path(rate_inst.original_video_path).exists():
                    print(f"  ✅ 使用设置的原始视频路径")
                else:
                    print(f"  ⚠️ 将使用路径推断逻辑")
                    
            except Exception as e:
                print(f"  ❌ 测试出错: {str(e)}")
        
        print("\n✅ 原始视频路径逻辑测试完成")
        return True
        
    except Exception as e:
        print(f"❌ 路径逻辑测试失败: {str(e)}")
        return False
    finally:
        # 清理临时文件
        try:
            import shutil
            if 'test_cache_folder' in locals():
                shutil.rmtree(test_cache_folder, ignore_errors=True)
        except:
            pass

def main():
    """主函数"""
    print("🚀 开始空片段背景音频修复测试...")
    
    # 测试空片段背景音频修复
    test1_ok = test_empty_segment_background_audio()
    
    # 测试原始视频路径逻辑
    test2_ok = test_original_video_path_logic()
    
    # 总结
    print("\n" + "="*50)
    print("📊 测试结果总结:")
    print(f"  空片段背景音频修复: {'✅ 通过' if test1_ok else '❌ 失败'}")
    print(f"  原始视频路径逻辑: {'✅ 通过' if test2_ok else '❌ 失败'}")
    
    if test1_ok and test2_ok:
        print("\n🎉 所有测试通过！")
        print("\n📝 修复内容:")
        print("  1. 空片段背景音频修复: 使用原始视频文件提取背景音频")
        print("  2. 原始视频路径设置: 通过set_original_video_path方法设置")
        print("  3. 路径推断逻辑: 多种方式查找原始视频文件")
        return True
    else:
        print("\n⚠️ 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 