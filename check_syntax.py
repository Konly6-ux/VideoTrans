#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查sp.py的语法错误
"""

import ast
import sys

def check_syntax(filename):
    """检查Python文件的语法"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            source = f.read()
        
        # 尝试编译源代码
        ast.parse(source)
        print(f"✅ {filename} 语法检查通过")
        return True
        
    except SyntaxError as e:
        print(f"❌ {filename} 语法错误:")
        print(f"   行号: {e.lineno}")
        print(f"   错误: {e.msg}")
        if e.text:
            print(f"   代码: {e.text.strip()}")
        print(f"   位置: {' ' * (e.offset-1) if e.offset else ''}^")
        return False
        
    except Exception as e:
        print(f"❌ {filename} 检查失败: {str(e)}")
        return False

if __name__ == "__main__":
    filename = "sp.py"
    success = check_syntax(filename)
    sys.exit(0 if success else 1) 