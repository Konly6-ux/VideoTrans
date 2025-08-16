#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终包装器测试
"""

import sys
import os
import tempfile

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_final_wrapper():
    """最终包装器测试"""
    print("🧪 最终包装器测试...")
    
    # 设置ffmpeg路径
    ffmpeg_path = os.path.join(os.getcwd(), "ffmpeg", "ffmpeg.exe")
    if os.path.exists(ffmpeg_path):
        os.environ["PATH"] = os.path.dirname(ffmpeg_path) + os.pathsep + os.environ.get("PATH", "")
        print(f"[OK] 已设置ffmpeg路径: {ffmpeg_path}")
    
    try:
        from videotrans.process._overall import run
        import multiprocessing
        import tempfile
        
        # 设置测试参数
        raws = []
        err = {'msg': ''}
        detect = {'langcode': 'en'}
        q = multiprocessing.Queue()
        
        test_audio = "test_files/test_speech.wav"
        if not os.path.exists(test_audio):
            print(f"[ERROR] 测试音频不存在: {test_audio}")
            return False
        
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
        
        print("[START] 开始最终包装器测试...")
        
        # 运行语音识别
        run(raws, err, detect, q=q, **test_params)
        
        print(f"[NOTE] 错误信息: {err['msg']}")
        print(f"[NOTE] 识别结果数量: {len(raws)}")
        
        if raws:
            print(f"[OK] 成功识别 {len(raws)} 个片段")
            for i, raw in enumerate(raws[:3]):
                print(f"[NOTE] 片段 {i+1}: '{raw['text']}'")
            return True
        else:
            print("[ERROR] 没有识别结果")
            return False
            
    except Exception as e:
        print(f"[ERROR] 最终包装器测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_final_wrapper() 