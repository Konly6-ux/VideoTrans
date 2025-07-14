#!/usr/bin/env python3

import re

# 读取multitask_thread.py文件内容
with open('multitask_thread.py', 'r', encoding='utf-8') as f:
    thread_class = f.read()

# 读取sp.py文件内容
with open('sp.py', 'r', encoding='utf-8') as f:
    sp_content = f.read()

# 在ModelManager类定义前插入MultiTaskProcessingThread类
insert_position = sp_content.find("class ModelManager:")
if insert_position > 0:
    modified_content = sp_content[:insert_position] + "\n\n" + thread_class + "\n\n\n" + sp_content[insert_position:]
    
    # 写回文件
    with open('sp.py', 'w', encoding='utf-8') as f:
        f.write(modified_content)
    print("成功添加MultiTaskProcessingThread类到sp.py文件")
else:
    print("未找到插入位置")
