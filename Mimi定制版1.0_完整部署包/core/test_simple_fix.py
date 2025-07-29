#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单语音识别修复测试
"""

import sys
import os
import time

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_simple_fix():
    """简单修复测试"""
    print("[CONFIG] 简单修复测试...")
    
    try:
        # 导入必要的模块
        from videotrans.process._overall import run
        import multiprocessing
        import tempfile
        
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
        
        print("[START] 开始测试语音识别...")
        start_time = time.time()
        
        # 运行语音识别
        run(raws, err, detect, q=q, **test_params)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        print(f"⏱️ 处理时间: {processing_time:.2f}秒")
        print(f"[NOTE] 错误信息: {err['msg']}")
        print(f"[NOTE] 识别结果数量: {len(raws)}")
        
        # 显示识别结果
        if raws:
            print(f"[OK] 成功识别 {len(raws)} 个片段")
            for i, raw in enumerate(raws[:3]):
                print(f"[NOTE] 片段 {i+1}: {raw['text'][:50]}...")
            return True
        else:
            print("[ERROR] 没有识别结果")
            return False
        
    except Exception as e:
        print(f"[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("[CONFIG] 简单语音识别修复测试")
    print("=" * 40)
    
    if test_simple_fix():
        print("[OK] 语音识别修复成功！")
        return True
    else:
        print("[ERROR] 语音识别修复失败")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 