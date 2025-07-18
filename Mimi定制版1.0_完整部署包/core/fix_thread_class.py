#!/usr/bin/env python3

# 读取sp.py文件内容
with open('sp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 查找MultiTaskProcessingThread类的定义
start_pos = content.find("class MultiTaskProcessingThread(QThread):")
if start_pos == -1:
    print("未找到MultiTaskProcessingThread类")
    exit(1)

# 查找run方法中的get_pure_filename调用
run_pos = content.find("def run(self):", start_pos)
if run_pos == -1:
    print("未找到run方法")
    exit(1)

# 添加get_pure_filename方法
insert_pos = content.find("def log(self, message):", start_pos)
if insert_pos == -1:
    print("未找到log方法")
    exit(1)

# 插入get_pure_filename方法
get_pure_filename_method = """    def get_pure_filename(self, file_path):
        \"\"\"获取不带扩展名的文件名\"\"\"
        import os
        base_name = os.path.basename(file_path)
        return os.path.splitext(base_name)[0]
        
"""

# 修改内容
modified_content = content[:insert_pos] + get_pure_filename_method + content[insert_pos:]

# 修改tools.get_pure_filename调用为self.get_pure_filename
modified_content = modified_content.replace(
    "task_output_dir = os.path.join(self.output_dir, tools.get_pure_filename(video_path))",
    "task_output_dir = os.path.join(self.output_dir, self.get_pure_filename(video_path))"
)

# 写回文件
with open('sp.py', 'w', encoding='utf-8') as f:
    f.write(modified_content)

print("成功修复MultiTaskProcessingThread类")
