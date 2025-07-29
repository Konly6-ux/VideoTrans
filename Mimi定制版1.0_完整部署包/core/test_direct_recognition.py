#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time

def test_direct_recognition():
    """直接测试主程序识别功能"""
    
    print("🧪 直接测试主程序识别功能...")
    
    # 设置ffmpeg路径
    ffmpeg_path = "ffmpeg/ffmpeg.exe"
    if os.path.exists(ffmpeg_path):
        os.environ['PATH'] = os.path.dirname(os.path.abspath(ffmpeg_path)) + os.pathsep + os.environ.get('PATH', '')
        print(f"[OK] 已设置ffmpeg路径: {os.path.abspath(ffmpeg_path)}")
    
    # 测试音频文件
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[ERROR] 测试音频文件不存在: {test_audio}")
        return False
    
    print(f"[MELODY] 测试音频文件: {test_audio}")
    print(f"📄 文件大小: {os.path.getsize(test_audio)} bytes")
    
    try:
        # 设置配置，避免提前退出
        from videotrans.configure import config
        config.exit_soft = False
        config.current_status = 'ing'
        config.box_recogn = 'ing'
        
        # 直接导入OpenAI Whisper识别器
        from videotrans.recognition._openai import OpenaiWhisperRecogn
        
        print("[CONFIG] 创建OpenAI Whisper识别器...")
        
        # 创建识别器实例
        recognizer = OpenaiWhisperRecogn(
            uuid="test_uuid",
            model_name="tiny",  # 使用小模型快速测试
            audio_file=test_audio,
            detect_language="en",
            cache_folder="cache",
            is_cuda=False,
            subtitle_type=0,
            inst=None
        )
        
        print("[CONFIG] 开始执行识别...")
        start_time = time.time()
        
        # 执行识别
        result = recognizer._exec()
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"⏱️ 识别耗时: {duration:.2f}秒")
        
        if result and len(result) > 0:
            print(f"[OK] 识别成功，返回 {len(result)} 个片段")
            
            # 显示第一个片段
            first_segment = result[0]
            print(f"[NOTE] 第一个片段: {first_segment.get('text', 'N/A')}")
            print(f"[TIME] 时间范围: {first_segment.get('startraw', 'N/A')} --> {first_segment.get('endraw', 'N/A')}")
            
            return True
        else:
            print("[ERROR] 识别结果为空")
            return False
            
    except Exception as e:
        print(f"[ERROR] 识别异常: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("[START] 开始直接测试主程序识别功能")
    
    success = test_direct_recognition()
    
    if success:
        print("[SUCCESS] 直接测试通过！")
        sys.exit(0)
    else:
        print("[ERROR] 直接测试失败")
        sys.exit(1) 