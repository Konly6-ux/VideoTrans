#!/usr/bin/env python3

# 读取sp.py文件内容
with open('sp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 查找有问题的方法定义
bad_method = """    def get_pure_filename(self, file_path):
        \"\"\"获取不带扩展名的文件名\"\"\"
        import os
        base_name = os.path.basename(file_path)
        return os.path.splitext(base_name)[0]
        """

# 修复缩进
fixed_method = """    def get_pure_filename(self, file_path):
        \"\"\"获取不带扩展名的文件名\"\"\"
        import os
        base_name = os.path.basename(file_path)
        return os.path.splitext(base_name)[0]
        
"""

# 替换内容
modified_content = content.replace(bad_method, fixed_method)

# 写回文件
with open('sp.py', 'w', encoding='utf-8') as f:
    f.write(modified_content)

print("成功修复缩进问题")
