#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复sp.py中的三重代码重复问题
保留最完整的版本（1847-13881行），删除前两个重复版本
"""

import os
from pathlib import Path

def fix_triple_duplication():
    """修复三重代码重复问题"""
    print("[CONFIG] 开始修复sp.py中的三重代码重复问题...")
    
    # 读取原文件
    with open('sp.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    total_lines = len(lines)
    print(f"[STATS] 原文件总行数: {total_lines}")
    
    # 备份原文件
    backup_path = f'sp.py.backup_before_triple_fix'
    with open(backup_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print(f"💾 已备份原文件为: {backup_path}")
    
    # 根据用户描述的区域：
    # 第一部分：1-555行（第一版本）- 删除
    # 第二部分：556-1847行（第二版本）- 删除  
    # 第三部分：1847-13881行（第三版本）- 保留
    
    # 保留第三版本（从1847行开始到结尾）
    # Python的list是0索引，所以1847行对应索引1846
    kept_lines = lines[1846:]  # 从第1847行开始到结尾
    
    print(f"📋 删除重复代码:")
    print(f"   第一版本: 第1-555行 (删除)")
    print(f"   第二版本: 第556-1847行 (删除)")
    print(f"   第三版本: 第1847-{total_lines}行 (保留)")
    
    deleted_lines = 1846  # 删除了前1846行
    remaining_lines = len(kept_lines)
    
    print(f"[STATS] 处理结果:")
    print(f"   删除行数: {deleted_lines}")
    print(f"   保留行数: {remaining_lines}")
    print(f"   压缩比例: {(deleted_lines / total_lines * 100):.1f}%")
    
    # 写入修复后的文件
    with open('sp.py', 'w', encoding='utf-8') as f:
        f.writelines(kept_lines)
    
    print("[OK] 三重代码重复修复完成！")
    
    # 验证修复结果
    verify_fix()

def verify_fix():
    """验证修复结果"""
    print("\n[SEARCH] 验证修复结果...")
    
    with open('sp.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    new_total = len(lines)
    print(f"[STATS] 修复后文件行数: {new_total}")
    
    # 检查文件开头
    if len(lines) > 0:
        first_line = lines[0].strip()
        print(f"[NOTE] 文件开头: {first_line}")
    
    # 检查是否还有重复的导入
    import_lines = [i for i, line in enumerate(lines) if 'import json' in line]
    print(f"[SEARCH] 'import json' 出现次数: {len(import_lines)}")
    
    if len(import_lines) <= 1:
        print("[OK] 重复导入已清理")
    else:
        print(f"[WARN] 仍有重复导入在行: {[i+1 for i in import_lines]}")
    
    # 检查MainWindow类定义
    mainwindow_lines = [i for i, line in enumerate(lines) if 'class MainWindow' in line]
    print(f"[SEARCH] 'class MainWindow' 出现次数: {len(mainwindow_lines)}")
    
    if len(mainwindow_lines) <= 1:
        print("[OK] MainWindow类定义唯一")
    else:
        print(f"[WARN] 仍有重复MainWindow定义在行: {[i+1 for i in mainwindow_lines]}")

if __name__ == "__main__":
    print("[CONFIG] Mimi定制版1.0 - 三重代码重复修复工具")
    print("="*60)
    
    # 确认操作
    response = input("确认要修复三重代码重复问题吗？(y/N): ")
    if response.lower() in ['y', 'yes']:
        fix_triple_duplication()
    else:
        print("[ERROR] 操作已取消") 