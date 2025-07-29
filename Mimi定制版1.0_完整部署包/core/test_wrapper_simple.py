#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单包装器测试
"""

import sys
import os
import tempfile

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_wrapper_directly():
    """直接测试包装器"""
    print("🧪 直接测试包装器...")
    
    try:
        import whisper
        
        # 加载模型
        print("[REFRESH] 加载模型...")
        model = whisper.load_model("base")
        
        # 创建测试音频
        test_audio = "test_files/test_speech.wav"
        if not os.path.exists(test_audio):
            print(f"[ERROR] 测试音频不存在: {test_audio}")
            return False
        
        print("[REFRESH] 开始转录...")
        result = model.transcribe(
            test_audio,
            language='en',
            word_timestamps=True,
            temperature=0.0
        )
        
        print(f"[CONFIG] 原始结果: {result}")
        print(f"[CONFIG] 片段数量: {len(result['segments'])}")
        
        if result['segments']:
            first_segment = result['segments'][0]
            print(f"[CONFIG] 第一个片段: {first_segment}")
            print(f"[CONFIG] 片段文本: '{first_segment['text']}'")
            print(f"[CONFIG] 片段单词数: {len(first_segment.get('words', []))}")
            
            # 测试包装器逻辑
            words = []
            if 'words' in first_segment and first_segment['words']:
                for word_info in first_segment['words']:
                    words.append({
                        'start': word_info.get('start', 0),
                        'end': word_info.get('end', 0),
                        'word': word_info.get('word', '')
                    })
            
            processed_segment = {
                'start': first_segment['start'],
                'end': first_segment['end'],
                'text': first_segment['text'],
                'words': words
            }
            
            print(f"[CONFIG] 处理后的片段: {processed_segment}")
            
            # 测试cleartext
            from videotrans.util.tools import cleartext
            cleaned_text = cleartext(processed_segment['text'], remove_start_end=False)
            print(f"[CONFIG] 清理后文本: '{cleaned_text}'")
            
            if cleaned_text:
                print("[OK] 包装器测试成功")
                return True
            else:
                print("[ERROR] 清理后文本为空")
                return False
        else:
            print("[ERROR] 没有识别结果")
            return False
            
    except Exception as e:
        print(f"[ERROR] 包装器测试异常: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_wrapper_directly() 