#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
片段调试测试
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_segment_processing():
    """测试片段处理"""
    print("🧪 测试片段处理...")
    
    # 模拟包装器返回的片段
    segment = {
        'start': 0.0,
        'end': 4.68,
        'text': ' This is a test video with speech ',
        'words': [
            {'start': 0.0, 'end': 0.5, 'word': ' This'},
            {'start': 0.5, 'end': 1.0, 'word': ' is'},
            {'start': 1.0, 'end': 1.5, 'word': ' a'},
            {'start': 1.5, 'end': 2.0, 'word': ' test'},
            {'start': 2.0, 'end': 2.5, 'word': ' video'},
            {'start': 2.5, 'end': 3.0, 'word': ' with'},
            {'start': 3.0, 'end': 3.5, 'word': ' speech'}
        ]
    }
    
    print(f"[SEARCH] 原始片段: {segment}")
    print(f"[SEARCH] 片段类型: {type(segment)}")
    
    # 测试获取文本
    try:
        if hasattr(segment, 'words'):
            segment_words = segment.words
            segment_text = segment.text
        else:
            segment_words = segment.get('words', [])
            segment_text = segment.get('text', '')
    except Exception as e:
        print(f"[ERROR] 获取segment属性时出错: {e}")
        segment_words = []
        segment_text = ''
    
    print(f"[SEARCH] 获取的文本: '{segment_text}'")
    print(f"[SEARCH] 获取的单词数: {len(segment_words)}")
    
    # 测试cleartext函数
    try:
        from videotrans.util.tools import cleartext
        cleaned_text = cleartext(segment_text, remove_start_end=False)
        print(f"[SEARCH] 清理后文本: '{cleaned_text}'")
    except Exception as e:
        print(f"[ERROR] cleartext函数出错: {e}")
    
    # 测试处理单词
    new_seg = []
    if segment_words:
        for idx, word in enumerate(segment_words):
            # 兼容不同的word格式
            if hasattr(word, 'start') and hasattr(word, 'end') and hasattr(word, 'word'):
                # 对象格式
                new_seg.append({
                    "start": word.start,
                    "end": word.end,
                    "word": word.word
                })
            elif isinstance(word, dict):
                # 字典格式
                new_seg.append({
                    "start": word.get('start', 0),
                    "end": word.get('end', 0),
                    "word": word.get('word', '')
                })
            else:
                # 其他格式，尝试安全访问
                new_seg.append({
                    "start": getattr(word, 'start', 0),
                    "end": getattr(word, 'end', 0),
                    "word": getattr(word, 'word', '')
                })
    
    print(f"[SEARCH] 处理后的单词: {new_seg}")
    
    # 最终结果
    final_result = {"words": new_seg, "text": cleaned_text}
    print(f"[SEARCH] 最终结果: {final_result}")
    
    return final_result

if __name__ == "__main__":
    result = test_segment_processing()
    if result['text']:
        print("[OK] 片段处理成功")
    else:
        print("[ERROR] 片段处理失败") 