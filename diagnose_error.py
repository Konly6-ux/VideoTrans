#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断脚本 - 查找导致程序提前退出的原因
"""

import sys
import ast

def check_syntax(file_path):
    """检查Python文件的语法"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            code = f.read()
        
        ast.parse(code)
        print(f"✅ {file_path} 语法检查通过")
        return True
    except SyntaxError as e:
        print(f"❌ {file_path} 语法错误:")
        print(f"   行 {e.lineno}: {e.msg}")
        if e.text:
            print(f"   {e.text}")
        return False
    except Exception as e:
        print(f"❌ {file_path} 检查失败: {e}")
        return False

def find_early_returns(file_path):
    """查找可能导致提前退出的return False"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        print(f"\n查找可能导致提前退出的代码:")
        print("-" * 60)
        
        # 查找run方法中的return False
        in_run_method = False
        method_indent = 0
        
        for i, line in enumerate(lines, 1):
            if 'def run(self):' in line:
                in_run_method = True
                method_indent = len(line) - len(line.lstrip())
                print(f"\n找到run方法在第 {i} 行")
                continue
            
            if in_run_method:
                current_indent = len(line) - len(line.lstrip())
                
                # 如果缩进回到方法级别或更少，说明方法结束
                if line.strip() and current_indent <= method_indent:
                    break
                
                # 查找return False
                if 'return False' in line:
                    print(f"  ⚠️  第 {i} 行: {line.strip()}")
        
        return True
    except Exception as e:
        print(f"❌ 查找失败: {e}")
        return False

if __name__ == "__main__":
    file_path = "videotrans/task/_rate.py"
    
    print("=" * 60)
    print("诊断脚本 - 查找程序提前退出的原因")
    print("=" * 60)
    
    # 1. 语法检查
    print("\n1️⃣  语法检查:")
    if not check_syntax(file_path):
        sys.exit(1)
    
    # 2. 查找提前退出的代码
    print("\n2️⃣  查找提前退出的代码:")
    find_early_returns(file_path)
    
    print("\n" + "=" * 60)
    print("诊断完成")
    print("\n可能的原因:")
    print("  1. 字幕解析失败 (subtitle_segments为空)")
    print("  2. 片段识别失败 (all_segments为空)")
    print("  3. 音频片段处理失败 (返回None)")
    print("  4. TTS匹配失败")
    print("\n建议:")
    print("  - 检查源字幕文件是否存在且格式正确")
    print("  - 检查TTS音频文件是否存在")
    print("  - 查看完整的错误日志")
