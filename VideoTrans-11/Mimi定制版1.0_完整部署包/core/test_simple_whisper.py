#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单Whisper测试
"""

import sys
import os
import time

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_simple_whisper():
    """测试简单的Whisper调用"""
    print("🧪 测试简单Whisper调用...")
    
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
        start_time = time.time()
        
        result = model.transcribe(
            test_audio,
            language='zh',
            word_timestamps=True,
            temperature=0.0
        )
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        print(f"[OK] 转录完成，耗时: {processing_time:.2f}秒")
        print(f"[NOTE] 获得 {len(result['segments'])} 个片段")
        
        # 显示第一个片段
        if result['segments']:
            first_segment = result['segments'][0]
            print(f"[NOTE] 第一个片段: {first_segment['text'][:50]}...")
            print(f"[TIME] 时间: {first_segment['start']:.2f}s - {first_segment['end']:.2f}s")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 简单Whisper测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_wrapper():
    """测试包装器"""
    print("🧪 测试包装器...")
    
    try:
        import whisper
        
        # 创建测试音频
        test_audio = "test_files/test_speech.wav"
        if not os.path.exists(test_audio):
            print(f"[ERROR] 测试音频文件不存在: {test_audio}")
            return False
        
        print("[REFRESH] 加载OpenAI Whisper模型...")
        model = whisper.load_model("base")
        
        # 创建简化的兼容包装器
        class SimpleWhisperWrapper:
            def __init__(self, model):
                self.model = model
            
            def transcribe(self, audio_file, **kwargs):
                print("[REFRESH] 包装器开始转录...")
                # 调用OpenAI Whisper
                result = self.model.transcribe(
                    audio_file,
                    language=kwargs.get('language'),
                    initial_prompt=kwargs.get('initial_prompt'),
                    word_timestamps=kwargs.get('word_timestamps', True),
                    temperature=kwargs.get('temperature', 0.0)
                )
                
                print("[REFRESH] 包装器处理结果...")
                # 直接返回字典格式，避免复杂的对象创建
                segments = []
                for segment in result['segments']:
                    # 确保words是字典格式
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
                
                # 创建简单的info字典
                info = {
                    'language': result.get('language', 'unknown')
                }
                
                print(f"[OK] 包装器处理完成，获得 {len(segments)} 个片段")
                return segments, info
        
        wrapper = SimpleWhisperWrapper(model)
        print("[REFRESH] 调用包装器...")
        segments, info = wrapper.transcribe(test_audio, language='zh')
        
        print(f"[OK] 包装器测试成功，获得 {len(segments)} 个片段")
        print(f"[NOTE] 语言: {info.get('language', 'unknown')}")
        
        # 显示第一个片段
        if segments:
            first_segment = segments[0]
            print(f"[NOTE] 第一个片段: {first_segment['text'][:50]}...")
            print(f"[TIME] 时间: {first_segment['start']:.2f}s - {first_segment['end']:.2f}s")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] 包装器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("[CONFIG] 简单Whisper测试")
    print("=" * 30)
    
    tests = [
        ("简单Whisper测试", test_simple_whisper),
        ("包装器测试", test_wrapper),
    ]
    
    for test_name, test_func in tests:
        print(f"\n🧪 {test_name}")
        print("-" * 20)
        
        try:
            if test_func():
                print(f"[OK] {test_name} 通过")
            else:
                print(f"[ERROR] {test_name} 失败")
        except Exception as e:
            print(f"[ERROR] {test_name} 异常: {e}")

if __name__ == "__main__":
    main() 