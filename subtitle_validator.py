#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字幕验证工具
验证翻译后字幕的时间轴和内容是否正确
"""

import re
from pathlib import Path
from typing import List, Dict

def validate_subtitle_file(srt_file: str) -> bool:
    """验证字幕文件的正确性"""
    try:
        srt_path = Path(srt_file)
        if not srt_path.exists():
            print(f"字幕文件不存在: {srt_file}")
            return False
        
        # 读取字幕文件
        with open(srt_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 解析字幕
        subtitle_blocks = parse_srt_content(content)
        
        # 验证字幕
        validation_results = []
        for block in subtitle_blocks:
            result = validate_subtitle_block(block)
            validation_results.append(result)
        
        # 统计结果
        total_blocks = len(validation_results)
        valid_blocks = sum(1 for r in validation_results if r['valid'])
        invalid_blocks = total_blocks - valid_blocks
        
        print(f"字幕验证完成:")
        print(f"  总字幕数: {total_blocks}")
        print(f"  有效字幕: {valid_blocks}")
        print(f"  无效字幕: {invalid_blocks}")
        
        if invalid_blocks > 0:
            print("\n无效字幕详情:")
            for i, result in enumerate(validation_results):
                if not result['valid']:
                    print(f"  字幕 {i+1}: {result['error']}")
        
        return invalid_blocks == 0
        
    except Exception as e:
        print(f"字幕验证失败: {str(e)}")
        return False

def parse_srt_content(content: str) -> List[Dict]:
    """解析SRT字幕内容"""
    blocks = []
    lines = content.strip().split('\n')
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # 跳过空行
        if not line:
            i += 1
            continue
        
        # 检查是否是序号
        if line.isdigit():
            index = int(line)
            i += 1
            
            # 获取时间轴
            if i < len(lines):
                time_line = lines[i].strip()
                i += 1
                
                # 获取文本内容
                text_lines = []
                while i < len(lines) and lines[i].strip():
                    text_lines.append(lines[i].strip())
                    i += 1
                
                if text_lines:
                    blocks.append({
                        'index': index,
                        'time': time_line,
                        'text': '\n'.join(text_lines)
                    })
        
        i += 1
    
    return blocks

def validate_subtitle_block(block: Dict) -> Dict:
    """验证单个字幕块"""
    result = {
        'valid': True,
        'error': None
    }
    
    try:
        # 检查序号
        if not isinstance(block.get('index'), int) or block['index'] <= 0:
            result['valid'] = False
            result['error'] = f"序号无效: {block.get('index')}"
            return result
        
        # 检查时间轴格式
        time_line = block.get('time', '')
        if not re.match(r'\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}', time_line):
            result['valid'] = False
            result['error'] = f"时间轴格式错误: {time_line}"
            return result
        
        # 检查时间轴逻辑
        time_parts = time_line.split(' --> ')
        start_time = parse_time_to_ms(time_parts[0])
        end_time = parse_time_to_ms(time_parts[1])
        
        if start_time >= end_time:
            result['valid'] = False
            result['error'] = f"时间轴逻辑错误: 开始时间 >= 结束时间"
            return result
        
        # 检查文本内容
        text = block.get('text', '').strip()
        if not text:
            result['valid'] = False
            result['error'] = f"文本内容为空"
            return result
        
        if len(text) > 200:
            result['valid'] = False
            result['error'] = f"文本内容过长: {len(text)} 字符"
            return result
        
        return result
        
    except Exception as e:
        result['valid'] = False
        result['error'] = f"验证异常: {str(e)}"
        return result

def parse_time_to_ms(time_str: str) -> int:
    """将时间字符串转换为毫秒"""
    try:
        # 格式: HH:MM:SS,mmm
        time_parts = time_str.replace(',', '.').split(':')
        hours = int(time_parts[0])
        minutes = int(time_parts[1])
        seconds = float(time_parts[2])
        
        return int((hours * 3600 + minutes * 60 + seconds) * 1000)
    except:
        return 0

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        srt_file = sys.argv[1]
        validate_subtitle_file(srt_file)
    else:
        print("使用方法: python subtitle_validator.py <字幕文件路径>")
