#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能翻译系统测试脚本
测试智能分组、分隔符和翻译结果解析功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from videotrans.translator._base import BaseTrans
from videotrans.configure import config
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
config.logger = logging.getLogger(__name__)

class MockTranslator(BaseTrans):
    """模拟翻译器，用于测试智能分组和解析功能"""
    
    def _item_task(self, data):
        """模拟翻译API，返回带分隔符的结果"""
        if isinstance(data, str) and "|||" in data:
            # 智能分隔符模式
            lines = data.split('\n')
            translated_lines = []
            
            for line in lines:
                if line.strip() and not line.strip().startswith('|||'):
                    # 模拟翻译：在原文前加"翻译:"
                    if line.strip().startswith('['):
                        # 带序号的文本
                        translated_lines.append(f"{line.strip()} 翻译:这是翻译后的内容")
                    else:
                        translated_lines.append(f"翻译:{line.strip()}")
                elif line.strip().startswith('|||'):
                    translated_lines.append(line)
            
            return '\n'.join(translated_lines)
        else:
            # 普通模式
            return f"翻译: {data}"

def test_smart_grouping():
    """测试智能分组功能"""
    print("=" * 50)
    print("测试智能分组功能")
    print("=" * 50)
    
    # 创建模拟翻译器
    translator = MockTranslator()
    
    # 测试字幕数据
    test_subtitles = [
        {'text': '这是第一条短字幕', 'time': '00:00:01,000 --> 00:00:03,000'},
        {'text': '这是第二条短字幕', 'time': '00:00:03,000 --> 00:00:05,000'},
        {'text': '这是一条非常长的字幕内容，包含了很多文字，可能会超过批量翻译的长度限制，需要单独处理', 'time': '00:00:05,000 --> 00:00:08,000'},
        {'text': '第四条短字幕', 'time': '00:00:08,000 --> 00:00:10,000'},
        {'text': '第五条短字幕', 'time': '00:00:10,000 --> 00:00:12,000'},
        {'text': '第六条短字幕', 'time': '00:00:12,000 --> 00:00:14,000'},
        {'text': '第七条短字幕', 'time': '00:00:14,000 --> 00:00:16,000'},
        {'text': '第八条短字幕', 'time': '00:00:16,000 --> 00:00:18,000'},
        {'text': '这是另一条超长字幕，内容非常丰富，包含了大量的文字信息，用于测试智能分组的边界情况', 'time': '00:00:18,000 --> 00:00:22,000'},
        {'text': '最后一条短字幕', 'time': '00:00:22,000 --> 00:00:24,000'},
    ]
    
    # 执行智能分组
    groups = translator.smart_group_subtitles(test_subtitles)
    
    print(f"原始字幕数量: {len(test_subtitles)}")
    print(f"分组后数量: {len(groups)}")
    
    for i, group in enumerate(groups):
        print(f"\n组 {i+1}:")
        total_length = sum(len(sub['text']) for sub in group)
        print(f"  字幕数量: {len(group)}")
        print(f"  总长度: {total_length} 字符")
        for j, sub in enumerate(group):
            print(f"    {j+1}. [{sub['time']}] {sub['text'][:50]}...")

def test_smart_separator():
    """测试智能分隔符功能"""
    print("\n" + "=" * 50)
    print("测试智能分隔符功能")
    print("=" * 50)
    
    translator = MockTranslator()
    
    # 测试组
    test_group = [
        {'text': '第一条字幕内容', 'time': '00:00:01,000 --> 00:00:03,000'},
        {'text': '第二条字幕内容', 'time': '00:00:03,000 --> 00:00:05,000'},
        {'text': '第三条字幕内容', 'time': '00:00:05,000 --> 00:00:07,000'},
    ]
    
    # 创建智能分隔符
    separator_text = translator.create_smart_separator(test_group)
    print("智能分隔符文本:")
    print(separator_text)
    
    return separator_text

def test_smart_parsing():
    """测试智能解析功能"""
    print("\n" + "=" * 50)
    print("测试智能解析功能")
    print("=" * 50)
    
    translator = MockTranslator()
    
    # 模拟翻译结果（包含分隔符）
    mock_result = """[01] 翻译:这是第一条短字幕
|||
[02] 翻译:这是第二条短字幕
|||
[03] 翻译:这是第三条短字幕
|||"""
    
    print("模拟翻译结果:")
    print(mock_result)
    
    # 测试解析
    parsed_results = translator.parse_smart_result(mock_result, 3)
    
    print(f"\n解析结果数量: {len(parsed_results)}")
    for i, result in enumerate(parsed_results):
        print(f"  {i+1}. {result}")

def test_fallback_parsing():
    """测试备用解析功能"""
    print("\n" + "=" * 50)
    print("测试备用解析功能")
    print("=" * 50)
    
    translator = MockTranslator()
    
    # 模拟格式错误的翻译结果
    malformed_result = """翻译:这是第一条字幕
翻译:这是第二条字幕
翻译:这是第三条字幕"""
    
    print("格式错误的翻译结果:")
    print(malformed_result)
    
    # 测试备用解析
    parsed_results = translator.fallback_parsing(malformed_result, 3)
    
    print(f"\n备用解析结果数量: {len(parsed_results)}")
    for i, result in enumerate(parsed_results):
        print(f"  {i+1}. {result}")

def test_complete_pipeline():
    """测试完整的翻译流水线"""
    print("\n" + "=" * 50)
    print("测试完整的翻译流水线")
    print("=" * 50)
    
    translator = MockTranslator()
    
    # 测试字幕数据
    test_subtitles = [
        {'text': '第一条短字幕', 'time': '00:00:01,000 --> 00:00:03,000'},
        {'text': '第二条短字幕', 'time': '00:00:03,000 --> 00:00:05,000'},
        {'text': '第三条短字幕', 'time': '00:00:05,000 --> 00:00:07,000'},
        {'text': '这是一条非常长的字幕内容，包含了很多文字，可能会超过批量翻译的长度限制，需要单独处理', 'time': '00:00:07,000 --> 00:00:10,000'},
        {'text': '第五条短字幕', 'time': '00:00:10,000 --> 00:00:12,000'},
    ]
    
    print(f"原始字幕数量: {len(test_subtitles)}")
    
    # 执行完整流水线
    try:
        results = translator.optimized_translation_pipeline(test_subtitles)
        print(f"翻译完成，结果数量: {len(results)}")
        
        # 验证结果
        if len(results) == len(test_subtitles):
            print("✅ 结果数量匹配")
            for i, (original, translated) in enumerate(zip(test_subtitles, results)):
                print(f"  {i+1}. [{original['time']}] {original['text'][:30]}... -> {translated[:30]}...")
        else:
            print(f"❌ 结果数量不匹配: 期望{len(test_subtitles)}，实际{len(results)}")
            
    except Exception as e:
        print(f"❌ 翻译流水线失败: {e}")

def main():
    """主测试函数"""
    print("智能翻译系统测试")
    print("=" * 60)
    
    try:
        # 测试各个组件
        test_smart_grouping()
        separator_text = test_smart_separator()
        test_smart_parsing()
        test_fallback_parsing()
        test_complete_pipeline()
        
        print("\n" + "=" * 60)
        print("✅ 所有测试完成")
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main() 