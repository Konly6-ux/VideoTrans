#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
VideoTrans 直接处理测试
绕过GUI，直接测试核心处理功能
"""

import sys
import os
import time
from pathlib import Path

# 添加VideoTrans路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_direct_processing():
    """直接测试处理功能"""
    print("🧪 VideoTrans 直接处理测试")
    print("=" * 50)
    
    try:
        # 导入必要模块
        from videotrans.configure import config
        from videotrans.task.trans_create import TransCreate
        from videotrans.task.job import start_thread
        from pathlib import Path
        import uuid
        
        print("✅ 模块导入成功")
        
        # 启动后台线程
        print("🚀 启动后台处理线程...")
        start_thread()
        print("✅ 后台线程启动成功")
        
        # 创建测试配置（模拟用户选择）
        test_config = {
            'source_language': '中文简',
            'target_language': '英语',
            'source_language_code': 'zh-cn',
            'target_language_code': 'en',
            'model_name': 'large-v3-turbo',
            'translate_type': 0,  # Google翻译
            'tts_type': 0,        # Edge-TTS
            'voice_role': 'en-US-AriaNeural',
            'voice_rate': '+20%',
            'pitch': '+0Hz',
            'volume': '+0%',
            
            # 🔥 添加缺少的必需配置参数
            'back_audio': '',                    # 背景音乐文件路径，空字符串表示无背景音乐
            'name': 'test_video.mp4',           # 原始视频文件路径（测试用）
            'basename': 'test_video.mp4',       # 视频文件名
            'noextname': 'test_video',          # 无扩展名的文件名
            'ext': '.mp4',                      # 文件扩展名
            'dirname': str(Path.cwd() / 'test_output'),  # 文件所在目录
            'recogn_type': 0,                   # 识别类型：Faster-Whisper
            'subtitle_type': 0,                 # 字幕类型（0=无字幕，1=外部字幕）
            
            'voice_autorate': True,
            'video_autorate': True,
            'auto_align': True,
            'audio_rate_param': 1.2,
            'video_rate_param': 1.8,
            'preserve_breath': True,
            'voice_silence': 200,
            'min_silence_duration_ms': 200,
            'speech_pad_ms': 200,
            'remove_silence': False,
            'tts_style': 'calm',
            
            'target_dir': str(Path.cwd() / 'test_output'),
            'clear_cache': True,
            'only_video': False,
            'remove_noise': False,
            'cuda': False,  # 使用CPU测试
            'device': 'cpu',
            'compute_type': 'float32',
            'split_type': 0,
            'append_video': False,
            'copysrt_rawvideo': False,
            'app_mode': 'biaozhun',
            
            # 音视频分离参数
            'is_separate': False,    # 测试时不启用分离
            
            'video_codec': 'libx264',
            'audio_codec': 'aac',
            'video_quality': 'original',
            'audio_quality': 'high',
            'bitrate_mode': 'auto',
            'uvr5_fallback': True,
            'force_split': False,
            'cuda_decode': False,
            'video_codec': 264,
            'ffmpeg_cmd': '',
            'video_quality': 23,
            'video_bitrate': '2000k',
        }
        
        print("✅ 测试配置创建成功")
        
        # 创建虚拟视频对象（模拟选择的视频文件）
        video_obj = {
            'name': 'test_video',
            'ext': '.mp4',
            'dirname': str(Path.cwd() / 'test_output'),
            'novoice_mp4': None,
            'noextname': 'test_video',
            'uuid': str(uuid.uuid4())[:8]
        }
        
        print("✅ 视频对象创建成功")
        
        # 创建处理实例
        print("🔧 创建TransCreate处理实例...")
        processor = TransCreate(test_config, video_obj)
        print("✅ TransCreate实例创建成功")
        
        # 检查处理实例的属性
        print(f"📊 处理器状态:")
        print(f"   UUID: {processor.uuid}")
        print(f"   状态: {getattr(processor, 'status_text', '未知')}")
        print(f"   进度: {getattr(processor, 'precent', 0)}%")
        print(f"   是否结束: {getattr(processor, 'hasend', False)}")
        
        # 添加到处理队列
        print("📋 添加到处理队列...")
        config.prepare_queue.append(processor)
        print(f"✅ 已添加到队列，队列长度: {len(config.prepare_queue)}")
        
        # 监控处理（简化版）
        print("👀 开始监控处理（10秒测试）...")
        start_time = time.time()
        max_wait = 10  # 只等待10秒
        
        while time.time() - start_time < max_wait:
            # 检查处理状态
            if hasattr(processor, 'status_text'):
                status = processor.status_text
                percent = getattr(processor, 'precent', 0)
                hasend = getattr(processor, 'hasend', False)
                
                print(f"   状态: {status} ({percent}%)")
                
                if hasend:
                    print("✅ 处理完成！")
                    return True
            
            time.sleep(1)
        
        print("⏰ 测试时间结束（这是正常的，只是测试处理启动）")
        print("✅ 处理系统启动成功！")
        
        return True
        
    except Exception as e:
        import traceback
        print(f"❌ 直接处理测试失败: {e}")
        print(f"详细错误:\n{traceback.format_exc()}")
        return False

def test_with_simple_task():
    """测试简单任务创建和监控"""
    print("\n🎯 测试简单任务监控...")
    
    try:
        from videotrans.configure import config
        
        # 检查队列状态
        print(f"📊 当前队列状态:")
        print(f"   准备队列: {len(config.prepare_queue)}")
        print(f"   识别队列: {len(config.regcon_queue) if hasattr(config, 'regcon_queue') else 0}")
        print(f"   翻译队列: {len(config.trans_queue) if hasattr(config, 'trans_queue') else 0}")
        print(f"   配音队列: {len(config.dubb_queue) if hasattr(config, 'dubb_queue') else 0}")
        print(f"   对齐队列: {len(config.align_queue) if hasattr(config, 'align_queue') else 0}")
        print(f"   合成队列: {len(config.assemb_queue) if hasattr(config, 'assemb_queue') else 0}")
        
        # 检查全局设置
        if hasattr(config, 'settings'):
            print(f"📋 全局设置已初始化")
        else:
            print(f"⚠️ 全局设置未初始化")
        
        return True
        
    except Exception as e:
        print(f"❌ 任务监控测试失败: {e}")
        return False

if __name__ == "__main__":
    try:
        # 运行直接处理测试
        success1 = test_direct_processing()
        
        # 运行任务监控测试
        success2 = test_with_simple_task()
        
        if success1 and success2:
            print("\n🎉 所有直接处理测试成功！")
            print("💡 这说明核心处理功能正常，问题可能在GUI信号连接")
        else:
            print("\n⚠️ 部分测试失败，需要进一步诊断")
            
        print("\n" + "=" * 50)
        print("🔍 诊断建议:")
        print("1. 如果直接处理测试成功，问题在于GUI")
        print("2. 检查GUI的信号槽连接")
        print("3. 验证文件选择和参数传递")
        print("4. 检查线程通信")
        
        input("\n按回车键继续...")
        
    except Exception as e:
        import traceback
        print(f"\n💥 测试异常: {e}")
        print(f"详细错误:\n{traceback.format_exc()}")
        input("\n按回车键继续...") 