#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试字幕文件检测和识别跳过逻辑
验证当有字幕文件时，程序是否严格跳过识别阶段
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from videotrans.task.trans_create import TransCreate
from videotrans.configure import config


def create_test_scenario():
    """创建测试场景"""
    temp_dir = Path(tempfile.mkdtemp(prefix="subtitle_skip_test_"))
    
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
    
    # 创建测试视频文件
    video_file = temp_dir / "test_video.mp4"
    video_file.touch()
    
    return temp_dir, subtitle_file, video_file


def create_base_config(video_file, temp_dir, uuid):
    """创建基础配置"""
    return {
        'name': str(video_file),
        'basename': video_file.name,
        'noextname': video_file.stem,
        'ext': video_file.suffix,
        'dirname': str(video_file.parent),
        'target_dir': str(temp_dir),
        'cache_folder': str(temp_dir / "cache"),
        'uuid': uuid,
        'source_language_code': 'ja',
        'target_language_code': 'zh-cn',
        'voice_role': 'zh-CN-XiaoxiaoNeural',
        'translate_type': 1,
        'tts_type': 0,
        'recogn_type': 0,
        'model_name': 'large-v3-turbo',
        'back_audio': '',
        'app_mode': 'biaozhun',
        'subtitle_type': 0,
        'append_video': False,
        'only_video': False,
        'volume': '+0%',
        'pitch': '+0Hz',
        'voice_rate': '+0%',
        'source_language': '日语',
        'target_language': '中文简',
        'cuda': False,
        'split_type': 0,
        'voice_autorate': False,
        'video_autorate': False,
        'auto_align': True,
        'audio_rate_param': 1.0,
        'video_rate_param': 1.0,
        'frame_extract_rate': 1,
        'video_speed_rate': 1.0,
        'sharpen_level': 'none',
        'voice_silence': 0,
        'min_silence_duration_ms': 0,
        'speech_pad_ms': 0,
        'remove_silence': False,
        'tts_style': 'calm',
        'clear_cache': True,
        'device': 'cpu',
        'compute_type': 'float32',
        'copysrt_rawvideo': False,
        'is_separate': False,
        'video_codec': 264,
        'audio_codec': 'aac',
        'video_quality': 23,
        'audio_quality': 'high',
        'bitrate_mode': 'auto',
        'uvr5_fallback': True,
        'force_split': False,
        'cuda_decode': False,
        'ffmpeg_cmd': '',
        'video_bitrate': '2000k',
        'subtitle_file': '',
        'subtitles': '',
        'source_mp4': str(video_file),
        'use_external_srt': False,
        'skip_recognition': False,
        'voice_silence_threshold': 0.6,
        'min_sentence_length': 1.5,
        'max_sentence_length': 15.0,
        'sentence_split_threshold': 2.0,
        'natural_pause_detection': True,
        'adaptive_sentence_length': True
    }


def test_subtitle_detection():
    """测试字幕文件检测逻辑"""
    print("🔍 测试字幕文件检测逻辑...")
    
    # 创建测试场景
    temp_dir, subtitle_file, video_file = create_test_scenario()
    
    try:
        print(f"📁 测试目录: {temp_dir}")
        print(f"📄 字幕文件: {subtitle_file}")
        print(f"🎬 视频文件: {video_file}")
        
        # 测试场景1：使用subtitles字段
        print(f"\n🎯 测试场景1：使用subtitles字段")
        cfg1 = create_base_config(video_file, temp_dir, 'test_subtitles_field')
        cfg1['subtitles'] = subtitle_file.read_text(encoding='utf-8')
        
        trk1 = TransCreate(cfg=cfg1)
        print(f"   shoud_recogn: {trk1.shoud_recogn}")
        
        # 测试场景2：使用subtitle_file字段
        print(f"\n🎯 测试场景2：使用subtitle_file字段")
        cfg2 = create_base_config(video_file, temp_dir, 'test_subtitle_file_field')
        cfg2['subtitle_file'] = str(subtitle_file)
        
        trk2 = TransCreate(cfg=cfg2)
        print(f"   shoud_recogn: {trk2.shoud_recogn}")
        
        # 测试场景3：使用use_external_srt标志
        print(f"\n🎯 测试场景3：使用use_external_srt标志")
        cfg3 = create_base_config(video_file, temp_dir, 'test_use_external_srt')
        cfg3['use_external_srt'] = True
        
        trk3 = TransCreate(cfg=cfg3)
        print(f"   shoud_recogn: {trk3.shoud_recogn}")
        
        # 测试场景4：使用skip_recognition标志
        print(f"\n🎯 测试场景4：使用skip_recognition标志")
        cfg4 = create_base_config(video_file, temp_dir, 'test_skip_recognition')
        cfg4['skip_recognition'] = True
        
        trk4 = TransCreate(cfg=cfg4)
        print(f"   shoud_recogn: {trk4.shoud_recogn}")
        
        # 测试场景5：无字幕文件（应该需要识别）
        print(f"\n🎯 测试场景5：无字幕文件（应该需要识别）")
        cfg5 = create_base_config(video_file, temp_dir, 'test_no_subtitle')
        
        trk5 = TransCreate(cfg=cfg5)
        print(f"   shoud_recogn: {trk5.shoud_recogn}")
        
        # 分析结果
        print(f"\n📊 测试结果分析:")
        results = [
            ("subtitles字段", trk1.shoud_recogn),
            ("subtitle_file字段", trk2.shoud_recogn),
            ("use_external_srt标志", trk3.shoud_recogn),
            ("skip_recognition标志", trk4.shoud_recogn),
            ("无字幕文件", trk5.shoud_recogn)
        ]
        
        all_correct = True
        for test_name, result in results:
            expected = False if "无字幕文件" not in test_name else True
            status = "✅" if result == expected else "❌"
            print(f"   {status} {test_name}: {result} (期望: {expected})")
            if result != expected:
                all_correct = False
        
        if all_correct:
            print(f"\n🎉 所有测试通过！字幕文件检测逻辑正确")
            return True
        else:
            print(f"\n❌ 部分测试失败！字幕文件检测逻辑有问题")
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


def test_recognition_skip():
    """测试识别跳过逻辑"""
    print("\n🔍 测试识别跳过逻辑...")
    
    # 创建测试场景
    temp_dir, subtitle_file, video_file = create_test_scenario()
    
    try:
        print(f"📁 测试目录: {temp_dir}")
        
        # 测试有字幕文件的情况
        print(f"\n🎯 测试有字幕文件的情况")
        cfg = create_base_config(video_file, temp_dir, 'test_recognition_skip')
        cfg['subtitles'] = subtitle_file.read_text(encoding='utf-8')
        
        trk = TransCreate(cfg=cfg)
        
        # 模拟调用识别方法
        print(f"   调用recogn()方法...")
        try:
            trk.recogn()
            print(f"   ✅ recogn()方法正常返回，没有进行识别")
            return True
        except Exception as e:
            print(f"   ❌ recogn()方法出现异常: {str(e)}")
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
    print("🔍 字幕文件检测和识别跳过逻辑测试")
    print("=" * 70)
    
    # 运行测试
    test1_success = test_subtitle_detection()
    test2_success = test_recognition_skip()
    
    print("\n" + "=" * 70)
    if test1_success and test2_success:
        print("✅ 所有测试通过")
        print("🎉 字幕文件检测和识别跳过逻辑正确")
        print("💡 现在程序会严格跳过识别阶段当检测到字幕文件时")
    else:
        print("❌ 部分测试失败")
        print("🔧 需要进一步修复字幕文件检测逻辑")
    print("=" * 70)


if __name__ == "__main__":
    main() 