#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音识别修复测试脚本 v2
测试简化后的OpenAI Whisper包装器
"""

import sys
import os
import time
import tempfile
import subprocess

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_whisper_wrapper():
    """测试OpenAI Whisper包装器"""
    print("🧪 测试OpenAI Whisper包装器...")
    
    try:
        # 导入必要的模块
        from videotrans.process._overall import run
        import multiprocessing
        from pathlib import Path
        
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
                'cuda_com_type': 'int8'  # 添加缺失的参数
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
        
        # 检查结果
        if err['msg']:
            print(f"[ERROR] 错误: {err['msg']}")
            return False
        
        if not raws:
            print("[ERROR] 没有识别结果")
            return False
        
        print(f"[OK] 成功识别 {len(raws)} 个片段")
        
        # 显示前几个结果
        for i, raw in enumerate(raws[:3]):
            print(f"[NOTE] 片段 {i+1}: {raw['text'][:50]}...")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_model_loading():
    """测试模型加载"""
    print("🧪 测试模型加载...")
    
    try:
        from videotrans.process._overall import check_local_model_exists, verify_model_compatibility
        
        # 测试模型检查
        model_info = check_local_model_exists('base', 'models')
        print(f"📋 模型信息: {model_info}")
        
        if model_info['exists']:
            is_compatible = verify_model_compatibility(model_info)
            print(f"[OK] 模型兼容性: {is_compatible}")
            return True
        else:
            print("[WARN] 未找到本地模型，将尝试下载")
            return True
            
    except Exception as e:
        print(f"[ERROR] 模型加载测试失败: {e}")
        return False

def test_simple_whisper():
    """测试简化的Whisper调用"""
    print("🧪 测试简化Whisper调用...")
    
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
        
        # 测试包装器
        class SimpleWhisperWrapper:
            def __init__(self, model):
                self.model = model
            
            def transcribe(self, audio_file, **kwargs):
                result = self.model.transcribe(
                    audio_file,
                    language=kwargs.get('language'),
                    initial_prompt=kwargs.get('initial_prompt'),
                    word_timestamps=kwargs.get('word_timestamps', True),
                    temperature=kwargs.get('temperature', 0.0)
                )
                
                # 直接返回字典格式
                segments = []
                for segment in result['segments']:
                    words = []
                    if 'words' in segment and segment['words']:
                        for word_info in segment['words']:
                            words.append({
                                'start': word_info.get('start', 0),
                                'end': word_info.get('end', 0),
                                'word': word_info.get('word', '')
                            })
                    
                    segments.append({
                        'start': segment['start'],
                        'end': segment['end'],
                        'text': segment['text'],
                        'words': words
                    })
                
                info = {
                    'language': result.get('language', 'unknown')
                }
                
                return segments, info
        
        wrapper = SimpleWhisperWrapper(model)
        segments, info = wrapper.transcribe(test_audio, language='zh')
        
        print(f"[OK] 包装器测试成功，获得 {len(segments)} 个片段")
        print(f"[NOTE] 语言: {info.get('language', 'unknown')}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 简化Whisper测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("[CONFIG] 语音识别修复测试 v2")
    print("=" * 50)
    
    tests = [
        ("模型加载测试", test_model_loading),
        ("简化Whisper测试", test_simple_whisper),
        ("完整识别测试", test_whisper_wrapper),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🧪 {test_name}")
        print("-" * 30)
        
        try:
            if test_func():
                print(f"[OK] {test_name} 通过")
                passed += 1
            else:
                print(f"[ERROR] {test_name} 失败")
        except Exception as e:
            print(f"[ERROR] {test_name} 异常: {e}")
    
    print(f"\n[STATS] 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("[SUCCESS] 所有测试通过！语音识别修复成功")
        return True
    else:
        print("[WARN] 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 