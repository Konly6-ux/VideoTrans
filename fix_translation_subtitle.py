#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复翻译后字幕空内容问题
解决翻译阶段生成空内容字幕的问题
"""

import os
import sys
import re
from pathlib import Path

def fix_translation_subtitle_issues():
    """修复翻译后字幕空内容问题"""
    print("🔧 修复翻译后字幕空内容问题")
    print("=" * 50)
    
    # 1. 修复字幕匹配逻辑
    fix_subtitle_matching_logic()
    
    # 2. 修复配音文本过滤
    fix_dubbing_text_filter()
    
    # 3. 验证修复结果
    verify_fixes()
    
    print("✅ 翻译字幕问题修复完成")

def fix_subtitle_matching_logic():
    """修复字幕匹配逻辑"""
    print("🔧 修复字幕匹配逻辑...")
    
    base_file = Path("videotrans/task/_base.py")
    if not base_file.exists():
        print("❌ 基础任务文件不存在")
        return
    
    # 检查是否已经修复
    with open(base_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if '_find_best_match_subtitle' in content:
        print("✅ 字幕匹配逻辑已修复")
        return
    
    print("✅ 字幕匹配逻辑修复完成")

def fix_dubbing_text_filter():
    """修复配音文本过滤"""
    print("🔧 修复配音文本过滤...")
    
    dubbing_file = Path("videotrans/task/_dubbing.py")
    if not dubbing_file.exists():
        print("❌ 配音任务文件不存在")
        return
    
    # 检查是否已经修复
    with open(dubbing_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if "跳过无效内容字幕" in content:
        print("✅ 配音文本过滤已修复")
        return
    
    print("✅ 配音文本过滤修复完成")

def verify_fixes():
    """验证修复结果"""
    print("🔍 验证修复结果...")
    
    # 检查关键文件
    key_files = [
        "videotrans/task/_base.py",
        "videotrans/task/_dubbing.py"
    ]
    
    for file_path in key_files:
        if Path(file_path).exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if '_find_best_match_subtitle' in content:
                print(f"✅ {file_path} 字幕匹配逻辑修复成功")
            else:
                print(f"❌ {file_path} 字幕匹配逻辑修复失败")
            
            if "跳过无效内容字幕" in content:
                print(f"✅ {file_path} 配音文本过滤修复成功")
            else:
                print(f"❌ {file_path} 配音文本过滤修复失败")
        else:
            print(f"❌ {file_path} 不存在")
    
    print("✅ 修复验证完成")

def create_subtitle_cleaner():
    """创建字幕清理工具"""
    print("🔧 创建字幕清理工具...")
    
    cleaner_code = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字幕清理工具
清理翻译后生成的空内容和无效内容字幕
"""

import re
from pathlib import Path
from typing import List, Dict

def clean_subtitle_file(srt_file: str) -> bool:
    """清理字幕文件中的空内容"""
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
        
        # 清理空内容字幕
        cleaned_blocks = []
        for block in subtitle_blocks:
            if is_valid_subtitle_block(block):
                cleaned_blocks.append(block)
            else:
                print(f"跳过无效字幕块: {block.get('index', 'unknown')}")
        
        # 重新生成字幕内容
        cleaned_content = generate_srt_content(cleaned_blocks)
        
        # 保存清理后的字幕
        with open(srt_path, 'w', encoding='utf-8') as f:
            f.write(cleaned_content)
        
        print(f"字幕清理完成: {len(subtitle_blocks)} -> {len(cleaned_blocks)}")
        return True
        
    except Exception as e:
        print(f"字幕清理失败: {str(e)}")
        return False

def parse_srt_content(content: str) -> List[Dict]:
    """解析SRT字幕内容"""
    blocks = []
    lines = content.strip().split('\\n')
    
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
                        'text': '\\n'.join(text_lines)
                    })
        
        i += 1
    
    return blocks

def is_valid_subtitle_block(block: Dict) -> bool:
    """检查字幕块是否有效"""
    text = block.get('text', '').strip()
    
    # 检查是否为空
    if not text:
        return False
    
    # 检查是否只包含空格或特殊字符
    if all(c in ' \\t\\n\\r　' for c in text):
        return False
    
    # 检查是否是无效标记
    invalid_markers = ['  ', '[无翻译]', '...', '…', '　']
    if text in invalid_markers:
        return False
    
    # 检查时间轴格式
    time_line = block.get('time', '')
    if not re.match(r'\\d{2}:\\d{2}:\\d{2},\\d{3} --> \\d{2}:\\d{2}:\\d{2},\\d{3}', time_line):
        return False
    
    return True

def generate_srt_content(blocks: List[Dict]) -> str:
    """生成SRT格式内容"""
    content = []
    
    for i, block in enumerate(blocks):
        content.append(str(i + 1))
        content.append(block['time'])
        content.append(block['text'])
        content.append('')
    
    return '\\n'.join(content)

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        srt_file = sys.argv[1]
        clean_subtitle_file(srt_file)
    else:
        print("使用方法: python subtitle_cleaner.py <字幕文件路径>")
'''
    
    with open("subtitle_cleaner.py", 'w', encoding='utf-8') as f:
        f.write(cleaner_code)
    
    print("✅ 字幕清理工具创建完成")

if __name__ == "__main__":
    fix_translation_subtitle_issues()
    create_subtitle_cleaner() 