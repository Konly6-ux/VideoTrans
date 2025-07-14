#!/usr/bin/env python3

import re

# 读取sp.py文件内容
with open('sp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 查找TransCreate实例化的代码
old_code = "trans = TransCreate({'back_audio': '', 'noextname': self.get_pure_filename(video_path)}, {})"
new_code = """trans = TransCreate({
                        'back_audio': '', 
                        'noextname': self.get_pure_filename(video_path),
                        'name': video_path,
                        'target_dir': task_output_dir,
                        'cache_folder': os.path.join(task_output_dir, 'cache')
                    }, {})"""

# 替换内容
modified_content = content.replace(old_code, new_code)

# 写回文件
with open('sp.py', 'w', encoding='utf-8') as f:
    f.write(modified_content)

print("成功修复name键缺失问题")
