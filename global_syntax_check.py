#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全局语法检查脚本
检查所有Python文件的语法错误
"""

import os
import sys
import py_compile
import ast
from pathlib import Path

def check_python_syntax(file_path):
    """检查单个Python文件的语法"""
    try:
        # 使用py_compile检查语法
        py_compile.compile(file_path, doraise=True)
        return True, None
    except py_compile.PyCompileError as e:
        return False, str(e)
    except Exception as e:
        return False, f"未知错误: {e}"

def check_ast_syntax(file_path):
    """使用AST检查语法"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        ast.parse(content)
        return True, None
    except SyntaxError as e:
        return False, f"语法错误: {e}"
    except Exception as e:
        return False, f"AST解析错误: {e}"

def find_all_python_files():
    """查找所有Python文件"""
    python_files = []
    
    # 查找videotrans目录下的所有Python文件
    for root, dirs, files in os.walk('videotrans'):
        for file in files:
            if file.endswith('.py'):
                python_files.append(os.path.join(root, file))
    
    # 查找根目录下的Python文件
    for file in os.listdir('.'):
        if file.endswith('.py'):
            python_files.append(file)
    
    return python_files

def main():
    """主函数"""
    print("🔍 开始全局语法检查...")
    print("=" * 60)
    
    python_files = find_all_python_files()
    print(f"📁 找到 {len(python_files)} 个Python文件")
    
    error_files = []
    success_count = 0
    
    for file_path in python_files:
        print(f"🔧 检查: {file_path}")
        
        # 双重检查：py_compile + AST
        py_compile_ok, py_compile_error = check_python_syntax(file_path)
        ast_ok, ast_error = check_ast_syntax(file_path)
        
        if py_compile_ok and ast_ok:
            print(f"   ✅ 语法正确: {file_path}")
            success_count += 1
        else:
            print(f"   ❌ 语法错误: {file_path}")
            if not py_compile_ok:
                print(f"      py_compile错误: {py_compile_error}")
            if not ast_ok:
                print(f"      AST错误: {ast_error}")
            error_files.append((file_path, py_compile_error, ast_error))
    
    print("\n" + "=" * 60)
    print("📊 语法检查结果:")
    print(f"   ✅ 成功: {success_count}/{len(python_files)} 个文件")
    print(f"   ❌ 失败: {len(error_files)} 个文件")
    
    if error_files:
        print("\n❌ 发现语法错误的文件:")
        for file_path, py_compile_error, ast_error in error_files:
            print(f"   📄 {file_path}")
            if py_compile_error:
                print(f"      py_compile: {py_compile_error}")
            if ast_error:
                print(f"      AST: {ast_error}")
        return False
    else:
        print("\n🎉 所有Python文件语法检查通过！")
        return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 