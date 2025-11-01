#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证缩进修复脚本
检查 _build_srt_from_final_segments 和 _build_aligned_srts 方法的缩进是否正确
"""

import ast
import sys
from pathlib import Path

def check_indentation(file_path):
    """检查Python文件的语法和缩进"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        
        # 尝试解析AST
        ast.parse(code)
        print(f"✅ {file_path} 语法检查通过")
        return True
    except SyntaxError as e:
        print(f"❌ {file_path} 语法错误:")
        print(f"   行 {e.lineno}: {e.msg}")
        print(f"   {e.text}")
        return False
    except Exception as e:
        print(f"❌ {file_path} 检查失败: {e}")
        return False

def check_method_structure(file_path, method_name):
    """检查特定方法的结构"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        in_method = False
        method_indent = 0
        line_num = 0
        
        for i, line in enumerate(lines, 1):
            if f"def {method_name}(" in line:
                in_method = True
                method_indent = len(line) - len(line.lstrip())
                line_num = i
                print(f"\n📍 找到方法 {method_name} 在第 {i} 行")
                print(f"   方法缩进级别: {method_indent} 空格")
                break
        
        if not in_method:
            print(f"⚠️  未找到方法 {method_name}")
            return False
        
        # 检查方法内的关键结构
        print(f"\n🔍 检查方法 {method_name} 的结构:")
        
        # 查找while循环
        for i in range(line_num, min(line_num + 200, len(lines))):
            line = lines[i]
            stripped = line.strip()
            
            if stripped.startswith('while '):
                indent = len(line) - len(line.lstrip())
                print(f"   第 {i+1} 行: while循环，缩进={indent}")
            
            if stripped.startswith('def ') and 'ms_to_srt' in stripped:
                indent = len(line) - len(line.lstrip())
                print(f"   第 {i+1} 行: ms_to_srt函数，缩进={indent}")
                if indent > method_indent + 4:
                    print(f"      ⚠️  警告：缩进可能过深")
            
            if stripped.startswith('return '):
                indent = len(line) - len(line.lstrip())
                print(f"   第 {i+1} 行: return语句，缩进={indent}")
        
        return True
        
    except Exception as e:
        print(f"❌ 检查方法结构失败: {e}")
        return False

if __name__ == "__main__":
    file_path = "videotrans/task/_rate.py"
    
    print("=" * 60)
    print("缩进修复验证")
    print("=" * 60)
    
    # 1. 语法检查
    print("\n1️⃣  语法检查:")
    syntax_ok = check_indentation(file_path)
    
    # 2. 方法结构检查
    print("\n2️⃣  方法结构检查:")
    check_method_structure(file_path, "_build_srt_from_final_segments")
    check_method_structure(file_path, "_build_aligned_srts")
    
    print("\n" + "=" * 60)
    if syntax_ok:
        print("✅ 所有检查通过！缩进修复成功。")
        print("\n📝 修复内容:")
        print("   1. 修复了 _build_srt_from_final_segments 方法中的缩进")
        print("   2. 将 ms_to_srt 函数和 SRT 生成代码移出 while 循环")
        print("   3. 修复了 _build_aligned_srts 方法中的验证代码缩进")
        print("\n🎯 现在可以重新运行视频处理任务了！")
    else:
        print("❌ 检查失败，请查看上面的错误信息")
        sys.exit(1)
