#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复sp.py中gptsovits_config未定义的问题
"""

# 读取文件
with open('sp.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 查找并修复问题
# 将 config.update(gptsovits_config) 改为条件执行
old_code = """        # 合并GPT-SoVITS配置
        config.update(gptsovits_config)"""

new_code = """        # 合并GPT-SoVITS配置（如果存在）
        if 'gptsovits_config' in locals():
            config.update(gptsovits_config)"""

if old_code in content:
    content = content.replace(old_code, new_code)
    
    # 写回文件
    with open('sp.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("[OK] 修复成功！已将gptsovits_config改为条件执行")
else:
    print("[WARN] 未找到需要修复的代码，可能已经修复过了") 