#!/usr/bin/env python3

# 读取sp.py文件内容
with open('sp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 查找有问题的嵌套方法
bad_code = """        # 记录初始化信息
        self.log(f"[CONFIG] 初始化多任务处理线程")
        self.log(f"📁 输出目录: {output_dir}")
        self.log(f"📋 任务数量: {len(tasks)}")
        
        def get_pure_filename(self, file_path):
        """获取不带扩展名的文件名"""
        import os
        base_name = os.path.basename(file_path)
        return os.path.splitext(base_name)[0]
        

def log(self, message):"""

# 修复嵌套问题
fixed_code = """        # 记录初始化信息
        self.log(f"[CONFIG] 初始化多任务处理线程")
        self.log(f"📁 输出目录: {output_dir}")
        self.log(f"📋 任务数量: {len(tasks)}")
    
    def get_pure_filename(self, file_path):
        """获取不带扩展名的文件名"""
        import os
        base_name = os.path.basename(file_path)
        return os.path.splitext(base_name)[0]
    
    def log(self, message):"""

# 替换内容
modified_content = content.replace(bad_code, fixed_code)

# 写回文件
with open('sp.py', 'w', encoding='utf-8') as f:
    f.write(modified_content)

print("成功修复嵌套问题")
