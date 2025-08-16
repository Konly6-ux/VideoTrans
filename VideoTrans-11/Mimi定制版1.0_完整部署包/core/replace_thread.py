#!/usr/bin/env python3

import re

# 读取fixed_thread.py文件内容
with open('fixed_thread.py', 'r', encoding='utf-8') as f:
    fixed_thread = f.read()

# 读取sp.py文件内容
with open('sp.py', 'r', encoding='utf-8') as f:
    sp_content = f.read()

# 查找MultiTaskProcessingThread类的开始和结束位置
start_pattern = r'class MultiTaskProcessingThread\(QThread\):'
start_match = re.search(start_pattern, sp_content)

if not start_match:
    print("未找到MultiTaskProcessingThread类")
    exit(1)

start_pos = start_match.start()

# 查找下一个类的开始位置
next_class_pattern = r'class ModelManager:'
next_class_match = re.search(next_class_pattern, sp_content)

if not next_class_match:
    print("未找到下一个类")
    exit(1)

end_pos = next_class_match.start()

# 替换类定义
modified_content = sp_content[:start_pos] + fixed_thread + "\n\n\n" + sp_content[end_pos:]

# 写回文件
with open('sp.py', 'w', encoding='utf-8') as f:
    f.write(modified_content)

print("成功替换MultiTaskProcessingThread类")
