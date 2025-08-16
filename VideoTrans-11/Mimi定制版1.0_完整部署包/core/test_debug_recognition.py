#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试语音识别问题
"""

import sys
import os
import time
import tempfile
import multiprocessing

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def debug_recognition():
    """调试语音识别"""
    print("[CONFIG] 调试语音识别...")
    
    try:
        from videotrans.process._overall import run
        
        # 创建测试音频文件
        test_audio = "test_files/test_speech.wav"
        if not os.path.exists(test_audio):
            print(f"[ERROR] 测试音频文件不存在: {test_audio}")
            return False
        
        # 设置测试参数
        raws = []
        err = {'msg': ''}
        detect = {'langcode': 'zh-cn'}
        q = multiprocessing.Queue()
        
        # 测试参数
        test_params = {
            'model_name': 'base',
            'is_cuda': False,
            'detect_language': 'zh',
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
            'defaulelang': 'zh'
        }
        
        print("[START] 开始调试语音识别...")
        print(f"📁 音频文件: {test_audio}")
        print(f"📁 音频文件存在: {os.path.exists(test_audio)}")
        print(f"📁 音频文件大小: {os.path.getsize(test_audio)} bytes")
        
        start_time = time.time()
        
        # 运行语音识别
        run(raws, err, detect, q=q, **test_params)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        print(f"⏱️ 处理时间: {processing_time:.2f}秒")
        print(f"[NOTE] 错误信息: {err['msg']}")
        print(f"[NOTE] 识别结果数量: {len(raws)}")
        
        # 检查队列中的消息
        queue_messages = []
        while not q.empty():
            try:
                msg = q.get_nowait()
                queue_messages.append(msg)
                print(f"📨 队列消息: {msg}")
            except:
                break
        
        print(f"📨 队列消息数量: {len(queue_messages)}")
        
        # 显示识别结果
        if raws:
            print(f"[OK] 成功识别 {len(raws)} 个片段")
            for i, raw in enumerate(raws[:3]):
                print(f"[NOTE] 片段 {i+1}: {raw['text'][:50]}...")
        else:
            print("[ERROR] 没有识别结果")
        
        return len(raws) > 0
        
    except Exception as e:
        print(f"[ERROR] 调试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_direct_whisper():
    """直接测试Whisper"""
    print("\n🧪 直接测试Whisper...")
    
    try:
        import whisper
        
        # 创建测试音频
        test_audio = "test_files/test_speech.wav"
        if not os.path.exists(test_audio):
            print(f"[ERROR] 测试音频文件不存在: {test_audio}")
            return False
        
        print("[REFRESH] 加载OpenAI Whisper模型...")
        model = whisper.load_model("base")
        
        print("[REFRESH] 开始转录...")
        result = model.transcribe(
            test_audio,
            language='zh',
            word_timestamps=True,
            temperature=0.0
        )
        
        print(f"[OK] 转录完成，获得 {len(result['segments'])} 个片段")
        
        # 显示第一个片段
        if result['segments']:
            first_segment = result['segments'][0]
            print(f"[NOTE] 第一个片段: {first_segment['text']}")
            print(f"[TIME] 时间: {first_segment['start']:.2f}s - {first_segment['end']:.2f}s")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 直接Whisper测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主调试函数"""
    print("[CONFIG] 语音识别调试")
    print("=" * 30)
    
    # 调试语音识别
    if debug_recognition():
        print("[OK] 语音识别调试成功")
    else:
        print("[ERROR] 语音识别调试失败")
    
    # 直接测试Whisper
    if test_direct_whisper():
        print("[OK] 直接Whisper测试成功")
    else:
        print("[ERROR] 直接Whisper测试失败")

if __name__ == "__main__":
    main() 