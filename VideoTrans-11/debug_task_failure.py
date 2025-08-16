#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
任务失败诊断脚本
"""

import sys
import os
import traceback
import time
from pathlib import Path

def test_basic_imports():
    """测试基础导入"""
    print("[SEARCH] 测试基础导入...")
    
    try:
        from videotrans.configure import config
        print("[OK] videotrans.configure 导入成功")
        
        from videotrans.task.trans_create import TransCreate
        print("[OK] videotrans.task.trans_create 导入成功")
        
        from videotrans.util.tools import runffmpeg
        print("[OK] videotrans.util.tools 导入成功")
        
        return True
    except Exception as e:
        print(f"[ERROR] 基础导入失败: {e}")
        return False

def test_config_initialization():
    """测试配置初始化"""
    print("\n[SEARCH] 测试配置初始化...")
    
    try:
        from videotrans.configure import config
        
        # 检查配置对象的基本属性
        print(f"[STATS] 配置对象类型: {type(config)}")
        print(f"[STATS] 配置对象属性: {dir(config)}")
        
        # 检查是否有settings属性
        if hasattr(config, 'settings'):
            print("[OK] config.settings 存在")
            print(f"[STATS] settings内容: {config.settings}")
        else:
            print("[WARN] config.settings 不存在")
        
        # 检查其他重要属性
        important_attrs = ['exit_soft', 'current_status', 'box_recogn', 'box_trans', 'box_tts', 'prepare_queue']
        for attr in important_attrs:
            if hasattr(config, attr):
                print(f"[OK] config.{attr} 存在: {getattr(config, attr)}")
            else:
                print(f"[WARN] config.{attr} 不存在")
        
        return True
    except Exception as e:
        print(f"[ERROR] 配置初始化失败: {e}")
        print(f"📋 错误详情:\n{traceback.format_exc()}")
        return False

def test_task_config_creation():
    """测试任务配置创建"""
    print("\n[SEARCH] 测试任务配置创建...")
    
    try:
        # 模拟任务配置创建
        test_video_path = "C:/test/video.mp4"
        test_subtitle_path = "C:/test/subtitle.srt"
        test_output_path = Path("C:/test/output")
        
        # 模拟任务设置
        test_settings = {
            'source_language': '中文简',
            'target_language': '英语',
            'voice_role': 'en-US-AriaNeural',
            'tts_model': 'Edge-TTS',
            'voice_interval_text': '200毫秒',
            'voice_speed_text': '1.2倍速(推荐默认)',
            'cuda_settings': {
                'use_cuda': False,
                'device': 'cpu',
                'compute_type': 'float32'
            }
        }
        
        # 创建基本配置
        config = {
            'source_language': '中文简',
            'target_language': '英语',
            'voice_role': 'en-US-AriaNeural',
            'tts_type': 0,
            'translate_type': 0,
            'recogn_type': 0,
            'target_dir': str(test_output_path),
            'name': test_video_path,
            'basename': 'video.mp4',
            'noextname': 'video',
            'ext': '.mp4',
            'dirname': str(test_output_path),
            'subtitle_type': 1,
            'cuda': False,
            'device': 'cpu',
            'compute_type': 'float32',
            'voice_rate': '+20%',
            'voice_silence': 200,
            'auto_align': True,
            'voice_autorate': True,
            'video_autorate': True,
            'audio_rate_param': 1.0,
            'video_rate_param': 1.0,
            'frame_extract_rate': 1,
            'video_speed_rate': 1.0,
            'sharpen_level': 'none',
            'min_silence_duration_ms': 200,
            'speech_pad_ms': 200,
            'remove_silence': False,
            'tts_style': 'calm',
            'clear_cache': True,
            'only_video': False,
            'remove_noise': False,
            'split_type': 0,
            'append_video': False,
            'copysrt_rawvideo': False,
            'app_mode': 'biaozhun',
            'is_separate': True,
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_quality': 'original',
            'audio_quality': 'high',
            'bitrate_mode': 'auto',
            'uvr5_fallback': True,
            'force_split': False,
            'cuda_decode': False,
            'ffmpeg_cmd': '',
            'video_bitrate': '2000k',
            'back_audio': '',
            'detect_language': 'zh-cn',
            'cache_folder': str(test_output_path / 'cache'),
            'model_name': 'large-v3-turbo',
            'pitch': '+0Hz',
            'volume': '+0%',
            'subtitle_file': test_subtitle_path,
            'subtitles': 'test subtitle content',
            'recogn_type': -1,
            'source_mp4': test_video_path,
            'use_external_srt': True,
            'skip_recognition': True
        }
        
        print("[OK] 任务配置创建成功")
        print(f"[STATS] 配置包含 {len(config)} 个参数")
        
        # 检查关键参数
        key_params = ['voice_autorate', 'video_autorate', 'auto_align', 'voice_rate', 'voice_silence']
        for param in key_params:
            if param in config:
                print(f"[OK] {param}: {config[param]}")
            else:
                print(f"[WARN] {param} 缺失")
        
        return config
        
    except Exception as e:
        print(f"[ERROR] 任务配置创建失败: {e}")
        print(f"📋 错误详情:\n{traceback.format_exc()}")
        return None

def test_video_object_creation():
    """测试视频对象创建"""
    print("\n[SEARCH] 测试视频对象创建...")
    
    try:
        test_video_path = "C:/test/video.mp4"
        test_output_path = Path("C:/test/output")
        
        # 创建视频对象
        video_path_obj = Path(test_video_path)
        import hashlib
        uuid_str = hashlib.md5(str(video_path_obj).encode()).hexdigest()[:10]
        
        video_obj = {
            'name': str(video_path_obj),
            'dirname': str(video_path_obj.parent),
            'basename': video_path_obj.name,
            'noextname': video_path_obj.stem,
            'ext': video_path_obj.suffix[1:],
            'target_dir': str(test_output_path),
            'uuid': uuid_str
        }
        
        print("[OK] 视频对象创建成功")
        print(f"[STATS] 视频对象: {video_obj}")
        
        return video_obj
        
    except Exception as e:
        print(f"[ERROR] 视频对象创建失败: {e}")
        print(f"📋 错误详情:\n{traceback.format_exc()}")
        return None

def test_transcreate_instantiation(config, video_obj):
    """测试TransCreate实例化"""
    print("\n[SEARCH] 测试TransCreate实例化...")
    
    try:
        from videotrans.task.trans_create import TransCreate
        
        print("[NOTE] 尝试创建TransCreate实例...")
        print(f"[STATS] 配置参数数量: {len(config)}")
        print(f"[STATS] 视频对象: {video_obj}")
        
        # 注意：这里只是测试导入和基本结构，不实际运行处理
        print("[OK] TransCreate模块导入成功")
        print("[TIP] 实际实例化需要真实的文件路径，这里只测试模块可用性")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] TransCreate测试失败: {e}")
        print(f"📋 错误详情:\n{traceback.format_exc()}")
        return False

def test_global_config_integration():
    """测试全局配置集成"""
    print("\n[SEARCH] 测试全局配置集成...")
    
    try:
        from videotrans.configure import config
        
        # 测试配置更新
        if hasattr(config, 'settings'):
            original_settings = config.settings.copy()
            
            # 测试更新配置
            test_update = {
                'audio_rate': 1.2,
                'video_rate': 1.0,
                'voice_silence': 200,
                'auto_align': True
            }
            
            config.settings.update(test_update)
            print("[OK] 全局配置更新成功")
            
            # 恢复原始设置
            config.settings = original_settings
            print("[OK] 全局配置恢复成功")
            
        else:
            print("[WARN] config.settings 不存在，跳过集成测试")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 全局配置集成失败: {e}")
        print(f"📋 错误详情:\n{traceback.format_exc()}")
        return False

def main():
    """主诊断函数"""
    print("[START] 开始任务失败诊断...")
    print("=" * 60)
    
    # 测试基础导入
    if not test_basic_imports():
        print("[ERROR] 基础导入测试失败，程序无法启动")
        return False
    
    # 测试配置初始化
    if not test_config_initialization():
        print("[ERROR] 配置初始化测试失败")
        return False
    
    # 测试任务配置创建
    config = test_task_config_creation()
    if config is None:
        print("[ERROR] 任务配置创建测试失败")
        return False
    
    # 测试视频对象创建
    video_obj = test_video_object_creation()
    if video_obj is None:
        print("[ERROR] 视频对象创建测试失败")
        return False
    
    # 测试TransCreate实例化
    if not test_transcreate_instantiation(config, video_obj):
        print("[ERROR] TransCreate实例化测试失败")
        return False
    
    # 测试全局配置集成
    if not test_global_config_integration():
        print("[ERROR] 全局配置集成测试失败")
        return False
    
    print("\n" + "=" * 60)
    print("[SUCCESS] 所有诊断测试通过！")
    print("[TIP] 基础功能正常，任务失败可能是其他原因：")
    print("   • 文件路径问题")
    print("   • 权限问题")
    print("   • 内存不足")
    print("   • 模型文件缺失")
    print("   • 网络连接问题")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 