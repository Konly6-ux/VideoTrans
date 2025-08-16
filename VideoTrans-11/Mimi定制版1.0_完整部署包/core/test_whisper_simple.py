#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import ssl
import urllib.request

# 应用SSL补丁
ssl._create_default_https_context = ssl._create_unverified_context

def test_whisper_import():
    """测试whisper导入"""
    try:
        import whisper
        print("[OK] whisper导入成功")
        return True
    except Exception as e:
        print(f"[ERROR] whisper导入失败: {e}")
        return False

def test_whisper_model_load():
    """测试whisper模型加载"""
    try:
        import whisper
        print("[SEARCH] 尝试加载tiny模型...")
        model = whisper.load_model("tiny")
        print("[OK] tiny模型加载成功")
        return True
    except Exception as e:
        print(f"[ERROR] 模型加载失败: {e}")
        return False

def test_whisper_transcribe():
    """测试whisper转录功能"""
    try:
        import whisper
        import tempfile
        
        # 创建一个简单的测试音频文件
        test_audio = "/Users/mac/Desktop/test/test_files/test.wav"
        if os.path.exists(test_audio):
            print(f"[SEARCH] 测试转录文件: {test_audio}")
            model = whisper.load_model("tiny")
            result = model.transcribe(test_audio)
            print("[OK] 转录测试成功")
            print(f"转录结果: {result['text']}")
            return True
        else:
            print(f"[WARN] 测试文件不存在: {test_audio}")
            return False
    except Exception as e:
        print(f"[ERROR] 转录测试失败: {e}")
        return False

if __name__ == "__main__":
    print("[SEARCH] 开始Whisper诊断测试...")
    
    # 测试1: 导入
    if not test_whisper_import():
        sys.exit(1)
    
    # 测试2: 模型加载
    if not test_whisper_model_load():
        sys.exit(1)
    
    # 测试3: 转录功能
    test_whisper_transcribe()
    
    print("[OK] Whisper诊断测试完成") 