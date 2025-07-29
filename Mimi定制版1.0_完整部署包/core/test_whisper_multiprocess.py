#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import ssl
import multiprocessing as mp
from pathlib import Path

# 应用SSL补丁
ssl._create_default_https_context = ssl._create_unverified_context

def test_whisper_in_process():
    """在单独进程中测试whisper"""
    try:
        import whisper
        print(f"[SEARCH] 进程 {os.getpid()} 开始加载whisper模型...")
        
        # 模拟程序中的调用
        model = whisper.load_model(
            "tiny",
            device="cpu",
            download_root="models"
        )
        
        print(f"[OK] 进程 {os.getpid()} whisper模型加载成功")
        
        # 测试转录
        test_audio = "/Users/mac/Desktop/test/test_files/test.wav"
        if os.path.exists(test_audio):
            result = model.transcribe(test_audio)
            print(f"[OK] 进程 {os.getpid()} 转录成功: {result['text'][:50]}...")
        else:
            print(f"[WARN] 进程 {os.getpid()} 测试文件不存在")
        
        return True
    except Exception as e:
        print(f"[ERROR] 进程 {os.getpid()} 失败: {e}")
        return False

def test_multiprocess_whisper():
    """测试多进程环境下的whisper"""
    print("[SEARCH] 开始多进程whisper测试...")
    
    # 设置多进程启动方法
    mp.set_start_method('spawn', force=True)
    
    # 创建进程池
    with mp.Pool(processes=1) as pool:
        result = pool.apply_async(test_whisper_in_process)
        success = result.get(timeout=60)
    
    return success

if __name__ == "__main__":
    print("[SEARCH] 开始Whisper多进程诊断测试...")
    
    # 测试1: 单进程
    print("📋 测试1: 单进程whisper")
    if test_whisper_in_process():
        print("[OK] 单进程测试通过")
    else:
        print("[ERROR] 单进程测试失败")
        sys.exit(1)
    
    # 测试2: 多进程
    print("📋 测试2: 多进程whisper")
    if test_multiprocess_whisper():
        print("[OK] 多进程测试通过")
    else:
        print("[ERROR] 多进程测试失败")
        sys.exit(1)
    
    print("[OK] Whisper多进程诊断测试完成") 