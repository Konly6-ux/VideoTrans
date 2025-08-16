#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量修复表情符号编码问题
将所有Python文件中的表情符号替换为文本形式
"""

import os
import re
from pathlib import Path

# 表情符号映射表
EMOJI_MAPPING = {
    '[OK]': '[OK]',
    '[ERROR]': '[ERROR]',
    '[WARN]': '[WARN]',
    '[START]': '[START]',
    '[HOT]': '[HOT]',
    '[TIP]': '[TIP]',
    '[MACOS]': '[MACOS]',
    '[LINUX]': '[LINUX]',
    '[WEB]': '[WEB]',
    '[INFO]': '[INFO]',
    '[REFRESH]': '[REFRESH]',
    '[EXIT]': '[EXIT]',
    '[STATS]': '[STATS]',
    '[AIM]': '[TARGET]',
    '[FAST]': '[FAST]',
    '[DOWNLOAD]': '[DOWNLOAD]',
    '[SECURE]': '[SECURE]',
    '[TOOLS]': '[TOOLS]',
    '[SEARCH]': '[SEARCH]',
    '[UP]': '[UP]',
    '[BUILD]': '[BUILD]',
    '[GUI]': '[GUI]',
    '[DESIGN]': '[STYLE]',
    '[NOTE]': '[NOTE]',
    '[CONFIG]': '[CONFIG]',
    '[PACKAGE]': '[PACKAGE]',
    '[MELODY]': '[AUDIO]',
    '[CINEMA]': '[VIDEO]',
    '[MOBILE]': '[MOBILE]',
    '[DESKTOP]': '[DESKTOP]',
    '[STAR]': '[STAR]',
    '[SUCCESS]': '[SUCCESS]',
    '[PERFECT]': '[PERFECT]',
    '[SOUND]': '[SOUND]',
    '[MUTE]': '[MUTE]',
    '[TIME]': '[TIME]',
    '[CHART]': '[CHART]',
    '[DOWN]': '[DOWN]',
    '[LOCK]': '[LOCK]',
    '[UNLOCK]': '[UNLOCK]',
    '[SHOW]': '[CIRCUS]',
    '[DRAMA]': '[MASK]',
    '[DESIGN]': '[ART]',
    '[RANDOM]': '[DICE]',
    '[AIM]': '[DART]',
    '[SHOW]': '[TENT]',
    '[DESIGN]': '[PAINT]',
    '[MELODY]': '[MUSIC]',
    '[RHYTHM]': '[NOTES]',
    '[MICROPHONE]': '[MIC]',
    '[AUDIO]': '[HEADPHONE]',
    '[CINEMA]': '[MOVIE]',
    '[DRAMA]': '[THEATER]',
    '[SHOW]': '[CARNIVAL]',
    '[DESIGN]': '[PALETTE]',
    '[AIM]': '[BULLSEYE]',
    '[RANDOM]': '[GAME]',
    '[MELODY]': '[MELODY]',
    '[RHYTHM]': '[RHYTHM]',
    '[MICROPHONE]': '[MICROPHONE]',
    '[AUDIO]': '[AUDIO]',
    '[CINEMA]': '[CINEMA]',
    '[DRAMA]': '[DRAMA]',
    '[SHOW]': '[SHOW]',
    '[DESIGN]': '[DESIGN]',
    '[AIM]': '[AIM]',
    '[RANDOM]': '[RANDOM]'
}

def fix_emoji_in_file(file_path):
    """修复单个文件中的表情符号"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        original_content = content
        
        # 替换表情符号
        for emoji, replacement in EMOJI_MAPPING.items():
            content = content.replace(emoji, replacement)
        
        # 如果内容有变化，写回文件
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        
        return False
    except Exception as e:
        print(f"[ERROR] 处理文件失败 {file_path}: {e}")
        return False

def fix_emoji_in_directory(directory):
    """修复目录中所有Python文件的表情符号"""
    directory = Path(directory)
    fixed_files = []
    
    # 遍历所有Python文件
    for py_file in directory.rglob('*.py'):
        if fix_emoji_in_file(py_file):
            fixed_files.append(py_file)
            print(f"[OK] 已修复: {py_file.relative_to(directory)}")
    
    # 遍历所有批处理文件
    for bat_file in directory.rglob('*.bat'):
        if fix_emoji_in_file(bat_file):
            fixed_files.append(bat_file)
            print(f"[OK] 已修复: {bat_file.relative_to(directory)}")
    
    # 遍历所有Markdown文件
    for md_file in directory.rglob('*.md'):
        if fix_emoji_in_file(md_file):
            fixed_files.append(md_file)
            print(f"[OK] 已修复: {md_file.relative_to(directory)}")
    
    return fixed_files

def main():
    """主函数"""
    print("[START] 开始批量修复表情符号编码问题...")
    
    # 获取当前目录
    current_dir = Path(__file__).parent
    
    # 修复所有文件
    fixed_files = fix_emoji_in_directory(current_dir)
    
    print(f"\n[STATS] 修复完成:")
    print(f"  - 总共修复了 {len(fixed_files)} 个文件")
    print(f"  - 替换了 {len(EMOJI_MAPPING)} 种表情符号")
    
    if fixed_files:
        print("\n[OK] 表情符号编码问题修复完成！")
        print("[TIP] 现在可以重新构建程序了")
    else:
        print("\n[INFO] 没有发现需要修复的表情符号")

if __name__ == "__main__":
    main()