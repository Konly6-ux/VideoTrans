#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试cleartext函数
"""

def test_cleartext():
    """测试cleartext函数"""
    print("[SEARCH] 测试cleartext函数...")
    
    try:
        from videotrans.util.tools import cleartext
        
        # 测试用例 - 使用实际的识别文本
        test_cases = [
            " This is a test video with speech content for verifying the video processing workflow.",
            "这就是一条视频的视频,和我们的视频是最后的视频,和我们的视频是最后的视频。",
            "   Hello, world!   ",
            "Test with special chars: &#39; &quot; \u200b",
            "",
            "   ",
        ]
        
        for i, test_text in enumerate(test_cases):
            result = cleartext(test_text, remove_start_end=False)
            print(f"测试 {i+1}:")
            print(f"   输入: '{test_text}'")
            print(f"   输出: '{result}'")
            print(f"   长度: {len(result)}")
            print(f"   是否为空: {not result.strip()}")
            print()
        
    except Exception as e:
        print(f"[ERROR] cleartext函数测试失败: {e}")
        import traceback
        traceback.print_exc()

def test_segment_processing():
    """测试片段处理逻辑"""
    print("\n[SEARCH] 测试片段处理逻辑...")
    
    try:
        from videotrans.util.tools import cleartext
        
        # 模拟实际的片段数据
        segment = {
            'start': 0.0,
            'end': 4.8,
            'text': ' This is a test video with speech content for verifying the video processing workflow.',
            'words': [
                {'start': 0.0, 'end': 0.26, 'word': ' This'},
                {'start': 0.26, 'end': 0.52, 'word': ' is'},
                {'start': 0.52, 'end': 0.58, 'word': ' a'},
                {'start': 0.58, 'end': 0.88, 'word': ' test'},
                {'start': 0.88, 'end': 1.26, 'word': ' video'},
                {'start': 1.26, 'end': 1.56, 'word': ' with'},
                {'start': 1.56, 'end': 1.86, 'word': ' speech'},
                {'start': 1.86, 'end': 2.32, 'word': ' content'},
                {'start': 2.32, 'end': 2.64, 'word': ' for'},
                {'start': 2.64, 'end': 3.18, 'word': ' verifying'},
                {'start': 3.18, 'end': 3.44, 'word': ' the'},
                {'start': 3.44, 'end': 3.76, 'word': ' video'},
                {'start': 3.76, 'end': 4.3, 'word': ' processing'},
                {'start': 4.3, 'end': 4.8, 'word': ' workflow.'}
            ]
        }
        
        print(f"原始片段: {segment}")
        
        # 获取文本
        segment_text = segment.get('text', '')
        print(f"片段文本: '{segment_text}'")
        print(f"文本长度: {len(segment_text)}")
        
        # 清理文本
        cleaned_text = cleartext(segment_text, remove_start_end=False)
        print(f"清理后文本: '{cleaned_text}'")
        print(f"清理后长度: {len(cleaned_text)}")
        print(f"清理后是否为空: {not cleaned_text.strip()}")
        
        # 处理单词
        segment_words = segment.get('words', [])
        print(f"单词数: {len(segment_words)}")
        
        new_seg = []
        for word in segment_words:
            new_seg.append({
                "start": word.get('start', 0),
                "end": word.get('end', 0),
                "word": word.get('word', '')
            })
        
        print(f"处理后的单词: {len(new_seg)} 个")
        
        # 检查最终结果
        if cleaned_text.strip():
            print("[OK] 文本不为空，应该添加到结果中")
            result = {"words": new_seg, "text": cleaned_text}
            print(f"最终结果: {result}")
        else:
            print("[ERROR] 文本为空，不会添加到结果中")
        
    except Exception as e:
        print(f"[ERROR] 片段处理测试失败: {e}")
        import traceback
        traceback.print_exc()

def main():
    """主测试函数"""
    print("=" * 80)
    print("[START] 开始cleartext函数调试")
    print("=" * 80)
    
    # 测试cleartext函数
    test_cleartext()
    
    # 测试片段处理逻辑
    test_segment_processing()
    
    print("=" * 80)
    print("[OK] 调试完成")
    print("=" * 80)

if __name__ == "__main__":
    main() 