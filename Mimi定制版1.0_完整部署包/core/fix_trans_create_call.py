#!/usr/bin/env python3

import re

# 读取sp.py文件内容
with open('sp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 查找TransCreate实例化的代码
old_code = "trans = TransCreate()"
new_code = "trans = TransCreate({}, {})"

# 替换内容
modified_content = content.replace(old_code, new_code)

# 写回文件
with open('sp.py', 'w', encoding='utf-8') as f:
    f.write(modified_content)

print("成功修复TransCreate调用")
