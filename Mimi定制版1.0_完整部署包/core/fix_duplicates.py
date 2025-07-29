#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复sp.py中的重复函数定义
这些重复定义导致程序不稳定并造成任务失败
"""

import re

def fix_duplicate_functions():
    """修复重复的函数定义"""
    print("[CONFIG] 开始修复sp.py中的重复函数定义...")
    
    # 读取原文件
    with open('sp.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_lines = len(content.split('\n'))
    print(f"[STATS] 原文件行数: {original_lines}")
    
    # 定义要清理的重复代码块
    duplicate_patterns = [
        # 第二个重复块 (大约580-770行)
        (
            r'# 启用faulthandler来捕获段错误\s*\nfaulthandler\.enable\(\)\s*\n\s*# 全局代理管理器.*?return logger\s*\n',
            '# 第二个重复代码块已删除\n'
        ),
        # 第三个重复块 (大约2060-2250行)  
        (
            r'# 启用faulthandler来捕获段错误\s*\nfaulthandler\.enable\(\)\s*\n\s*# 全局代理管理器.*?return logger\s*\n',
            '# 第三个重复代码块已删除\n'
        )
    ]
    
    # 使用行级处理方式来精确删除重复代码
    lines = content.split('\n')
    
    # 找到重复代码段的行号
    duplicate_ranges = []
    
    # 查找第二个重复段 (大约从580行开始)
    for i, line in enumerate(lines):
        if i > 500 and i < 800 and 'faulthandler.enable()' in line:
            # 找到开始位置
            start_idx = i - 1  # 包含注释行
            # 寻找结束位置 (setup_logging函数的return logger)
            for j in range(i, min(i + 200, len(lines))):
                if 'return logger' in lines[j] and j > i + 100:
                    end_idx = j + 1
                    duplicate_ranges.append((start_idx, end_idx, "第二个重复段"))
                    break
            break
    
    # 查找第三个重复段 (大约从2060行开始)
    for i, line in enumerate(lines):
        if i > 2000 and 'faulthandler.enable()' in line:
            # 找到开始位置
            start_idx = i - 1  # 包含注释行
            # 寻找结束位置
            for j in range(i, min(i + 200, len(lines))):
                if 'return logger' in lines[j] and j > i + 100:
                    end_idx = j + 1
                    duplicate_ranges.append((start_idx, end_idx, "第三个重复段"))
                    break
            break
    
    print(f"[AIM] 发现重复代码段: {len(duplicate_ranges)}个")
    for start, end, name in duplicate_ranges:
        print(f"   - {name}: 第{start+1}-{end+1}行 ({end-start}行)")
    
    # 从后往前删除，避免行号变化
    duplicate_ranges.sort(reverse=True)
    
    removed_lines = 0
    for start_idx, end_idx, name in duplicate_ranges:
        print(f"🗑️ 删除{name}: 第{start_idx+1}-{end_idx+1}行")
        # 删除重复代码段
        del lines[start_idx:end_idx]
        removed_lines += (end_idx - start_idx)
    
    # 保存修复后的文件
    fixed_content = '\n'.join(lines)
    
    # 备份原文件
    import shutil
    shutil.copy('sp.py', 'sp.py.backup_before_fix')
    print("💾 原文件已备份为 sp.py.backup_before_fix")
    
    # 写入修复后的内容
    with open('sp.py', 'w', encoding='utf-8') as f:
        f.write(fixed_content)
    
    final_lines = len(fixed_content.split('\n'))
    print(f"[STATS] 修复后文件行数: {final_lines}")
    print(f"[DOWN] 删除了 {removed_lines} 行重复代码")
    print(f"[DOWN] 文件大小减少了 {original_lines - final_lines} 行")
    
    print("[OK] 重复函数定义清理完成!")
    return True

if __name__ == "__main__":
    fix_duplicate_functions() 