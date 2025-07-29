#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速超时测试
"""

import sys
import os
import time
import threading
import signal

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_wrapper_timeout():
    """测试包装器超时"""
    print("🧪 测试包装器超时...")
    
    # 创建测试音频
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[ERROR] 测试音频不存在: {test_audio}")
        return False
    
    def wrapper_task():
        try:
            from videotrans.process._overall import run
            import multiprocessing
            import tempfile
            
            # 设置测试参数
            raws = []
            err = {'msg': ''}
            detect = {'langcode': 'en'}
            q = multiprocessing.Queue()
            
            test_params = {
                'model_name': 'base',
                'is_cuda': False,
                'detect_language': 'en',
                'audio_file': test_audio,
                'ROOT_DIR': os.getcwd(),
                'TEMP_DIR': tempfile.gettempdir(),
                'settings': {
                    'whisper_threads': 1,
                    'whisper_worker': 1,
                    'beam_size': 5,
                    'best_of': 5,
                    'vad': True,
                    'threshold': 0.6,
                    'min_speech_duration_ms': 250,
                    'max_speech_duration_s': 0,
                    'min_silence_duration_ms': 100,
                    'speech_pad_ms': 400,
                    'cuda_com_type': 'int8'
                },
                'defaulelang': 'en'
            }
            
            print("[START] 开始包装器测试...")
            start_time = time.time()
            
            # 运行语音识别
            run(raws, err, detect, q=q, **test_params)
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            print(f"⏱️ 包装器测试完成，耗时: {processing_time:.2f}秒")
            print(f"[NOTE] 识别结果数量: {len(raws)}")
            
            if raws:
                print("[OK] 包装器测试成功")
                return True
            else:
                print("[ERROR] 包装器测试失败")
                return False
                
        except Exception as e:
            print(f"[ERROR] 包装器任务异常: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # 设置超时
    result = [False]
    exception = [None]
    
    def run_with_timeout():
        try:
            result[0] = wrapper_task()
        except Exception as e:
            exception[0] = e
    
    # 启动线程
    thread = threading.Thread(target=run_with_timeout)
    thread.daemon = True
    thread.start()
    
    # 等待完成或超时 (90秒)
    thread.join(90)
    
    if thread.is_alive():
        print("[TIME] 包装器测试超时 (90秒)，认为程序卡住")
        return False
    
    if exception[0]:
        print(f"[ERROR] 包装器异常: {exception[0]}")
        return False
    
    return result[0]

def test_direct_whisper():
    """测试直接Whisper"""
    print("🧪 测试直接Whisper...")
    
    # 创建测试音频
    test_audio = "test_files/test_speech.wav"
    if not os.path.exists(test_audio):
        print(f"[ERROR] 测试音频不存在: {test_audio}")
        return False
    
    def whisper_task():
        try:
            import whisper
            
            print("[REFRESH] 加载OpenAI Whisper模型...")
            model = whisper.load_model("base")
            
            print("[REFRESH] 开始转录...")
            start_time = time.time()
            
            result = model.transcribe(
                test_audio,
                language='en',
                word_timestamps=True,
                temperature=0.0
            )
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            print(f"[OK] 直接Whisper完成，耗时: {processing_time:.2f}秒")
            print(f"[NOTE] 获得 {len(result['segments'])} 个片段")
            
            if result['segments']:
                print("[OK] 直接Whisper测试成功")
                return True
            else:
                print("[ERROR] 直接Whisper测试失败")
                return False
                
        except Exception as e:
            print(f"[ERROR] Whisper任务异常: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # 设置超时
    result = [False]
    exception = [None]
    
    def run_with_timeout():
        try:
            result[0] = whisper_task()
        except Exception as e:
            exception[0] = e
    
    # 启动线程
    thread = threading.Thread(target=run_with_timeout)
    thread.daemon = True
    thread.start()
    
    # 等待完成或超时 (90秒)
    thread.join(90)
    
    if thread.is_alive():
        print("[TIME] 直接Whisper测试超时 (90秒)，认为程序卡住")
        return False
    
    if exception[0]:
        print(f"[ERROR] 直接Whisper异常: {exception[0]}")
        return False
    
    return result[0]

def main():
    """主测试函数"""
    print("[CONFIG] 快速超时测试")
    print("=" * 30)
    
    # 测试直接Whisper
    print("\n🧪 测试直接OpenAI Whisper...")
    if test_direct_whisper():
        print("[OK] 直接Whisper测试通过")
    else:
        print("[ERROR] 直接Whisper测试失败")
    
    # 测试包装器
    print("\n🧪 测试包装器...")
    if test_wrapper_timeout():
        print("[OK] 包装器测试通过")
    else:
        print("[ERROR] 包装器测试失败，需要优化")

if __name__ == "__main__":
    main() 