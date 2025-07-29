#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import ssl
import tempfile
from pathlib import Path

# 应用SSL补丁
ssl._create_default_https_context = ssl._create_unverified_context

def test_program_whisper_call():
    """模拟程序中OpenAI Whisper的具体调用"""
    try:
        import whisper
        from pydub import AudioSegment
        
        print("[SEARCH] 开始模拟程序中的whisper调用...")
        
        # 创建测试音频文件
        test_audio = create_test_audio()
        if not test_audio:
            print("[ERROR] 无法创建测试音频文件")
            return False
        
        print(f"[OK] 测试音频文件创建成功: {test_audio}")
        
        # 模拟程序中的模型加载
        print("[SEARCH] 加载whisper模型...")
        model = whisper.load_model(
            "tiny",
            device="cpu",
            download_root="models"
        )
        print("[OK] whisper模型加载成功")
        
        # 模拟程序中的转录调用
        print("[SEARCH] 开始转录...")
        result = model.transcribe(
            test_audio,
            language="zh",
            word_timestamps=True,
            initial_prompt=None,
            condition_on_previous_text=True
        )
        
        print("[OK] 转录成功")
        print(f"转录结果: {result['text']}")
        
        # 清理测试文件
        if os.path.exists(test_audio):
            os.unlink(test_audio)
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 程序whisper调用失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def create_test_audio():
    """创建测试音频文件"""
    try:
        from pydub import AudioSegment
        from pydub.generators import Sine
        
        # 创建一个简单的测试音频
        audio = Sine(440).to_audio_segment(duration=2000)  # 2秒的440Hz正弦波
        
        # 保存到临时文件
        temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        audio.export(temp_file.name, format='wav')
        temp_file.close()
        
        return temp_file.name
        
    except Exception as e:
        print(f"[ERROR] 创建测试音频失败: {e}")
        return None

def test_with_real_audio():
    """使用真实音频文件测试"""
    try:
        import whisper
        
        # 查找测试音频文件
        test_files = [
            "/Users/mac/Desktop/test/test_files/test.wav",
            "/Users/mac/Desktop/test/direct_test_output/shibie.wav",
            "/Users/mac/Desktop/test/integrated_test_output/shibie.wav"
        ]
        
        audio_file = None
        for file_path in test_files:
            if os.path.exists(file_path):
                audio_file = file_path
                break
        
        if not audio_file:
            print("[WARN] 未找到测试音频文件，使用模拟音频")
            return test_program_whisper_call()
        
        print(f"[SEARCH] 使用真实音频文件: {audio_file}")
        
        # 加载模型
        model = whisper.load_model(
            "tiny",
            device="cpu",
            download_root="models"
        )
        
        # 转录
        result = model.transcribe(
            audio_file,
            language="zh",
            word_timestamps=True,
            initial_prompt=None,
            condition_on_previous_text=True
        )
        
        print("[OK] 真实音频转录成功")
        print(f"转录结果: {result['text']}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 真实音频测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("[SEARCH] 开始程序whisper调用测试...")
    
    # 测试1: 使用真实音频
    print("📋 测试1: 使用真实音频文件")
    if test_with_real_audio():
        print("[OK] 真实音频测试通过")
    else:
        print("[ERROR] 真实音频测试失败")
        sys.exit(1)
    
    print("[OK] 程序whisper调用测试完成") 