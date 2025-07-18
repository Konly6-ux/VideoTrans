#!/usr/bin/env python3
import re

# 读取文件内容
with open('sp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 提取函数定义
function_pattern = re.compile(r'def enhanced_local_model_check\(model_name: str, models_dir: str = "models"\) -> dict:.*?return result', re.DOTALL)
match = function_pattern.search(content)

if not match:
    print("无法找到函数定义")
    exit(1)

function_def = match.group(0)

# 在文件开头合适的位置插入函数定义
# 我们选择在setup_logging函数之后插入
insert_pattern = re.compile(r'def setup_logging\(\):.*?return logging\.getLogger\(\)', re.DOTALL)
insert_match = insert_pattern.search(content)

if not insert_match:
    print("无法找到插入位置")
    exit(1)

insert_pos = insert_match.end()
modified_content = content[:insert_pos] + "\n\n\n" + function_def + "\n\n" + content[insert_pos:]

# 删除文件末尾的重复函数定义
modified_content = re.sub(r'def enhanced_local_model_check.*?return result\n\n', '', modified_content, count=2, flags=re.DOTALL)

# 写回文件
with open('sp.py', 'w', encoding='utf-8') as f:
    f.write(modified_content)

print("函数已成功移动到文件前部")
