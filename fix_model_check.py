#!/usr/bin/env python3

# 读取文件内容
with open('sp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 修复函数定义
bad_function = '''def enhanced_local_model_check(model_name: str, models_dir: str = "models") -> dict:
    """
    增强的本地模型检测，返回详细的检测结果
    """
    result = {
        "exists": False,
        "path": None,
        "type": None,
        "size_mb": 0,
        "local_files_only": False
    return result
    }
    return result'''

correct_function = '''def enhanced_local_model_check(model_name: str, models_dir: str = "models") -> dict:
    """
    增强的本地模型检测，返回详细的检测结果
    """
    result = {
        "exists": False,
        "path": None,
        "type": None,
        "size_mb": 0,
        "local_files_only": False
    }
    return result'''

fixed_content = content.replace(bad_function, correct_function)

# 写回文件
with open('sp.py', 'w', encoding='utf-8') as f:
    f.write(fixed_content)

print("函数定义已修复")
