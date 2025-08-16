#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复sp.py中的语法错误
"""

import re

# 读取文件
with open('sp.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# 找到有问题的行
for i in range(7640, 7670):
    if i < len(lines):
        print(f"Line {i+1}: {lines[i].rstrip()}")

# 修复方案：删除第7657行的多余else语句
if len(lines) > 7656:
    # 检查第7657行是否是 "        else:"
    if lines[7656].strip() == "else:":
        print("\n找到了多余的else语句，准备删除...")
        
        # 删除第7657和7658行（else: 和 下面的log语句）
        del lines[7656:7658]
        
        # 写回文件
        with open('sp.py', 'w', encoding='utf-8') as f:
            f.writelines(lines)
        
        print("[OK] 语法错误已修复！")
    else:
        print(f"第7657行不是预期的else语句: {lines[7656]}")
else:
    print("文件行数不足") 