#!/usr/bin/env python3
# -*- coding: utf-8 -*-

with open('sp.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print('📊 修复验证结果:')
print(f'   修复后文件行数: {len(lines)}')

import_count = len([line for line in lines if 'import json' in line])
print(f'   import json 出现次数: {import_count}')

mainwindow_count = len([line for line in lines if 'class MainWindow' in line])
print(f'   class MainWindow 出现次数: {mainwindow_count}')

if lines:
    print(f'   文件开头: {lines[0].strip()[:80]}')
    
# 检查是否仍有重复函数
duplicate_functions = ['def set_global_proxy', 'def get_global_proxy', 'def crash_handler']
for func in duplicate_functions:
    count = len([line for line in lines if func in line])
    print(f'   {func} 出现次数: {count}')

print('✅ 三重代码重复修复验证完成！') 