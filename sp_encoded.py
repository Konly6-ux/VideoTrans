# -*- coding: utf-8 -*-
"""
Mimi定制版视频翻译程序 - 编码兼容版本
解决Windows GBK编码问题，保留所有表情符号
"""

import sys
import os
import locale
import codecs

# [HOT] 编码兼容性修复 - 必须在所有其他代码之前
def setup_encoding_compatibility():
    """设置编码兼容性"""
    if sys.platform.startswith('win'):
        try:
            # 强制设置控制台编码为UTF-8
            os.system('chcp 65001 > nul 2>&1')
            
            # 设置环境变量
            os.environ['PYTHONIOENCODING'] = 'utf-8'
            os.environ['PYTHONUTF8'] = '1'
            
            # 修复标准输出编码
            if hasattr(sys.stdout, 'reconfigure'):
                sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            if hasattr(sys.stderr, 'reconfigure'):
                sys.stderr.reconfigure(encoding='utf-8', errors='replace')
            
            # 设置默认编码
            if hasattr(sys, 'setdefaultencoding'):
                sys.setdefaultencoding('utf-8')
                
            print("[OK] Windows编码兼容性修复已应用")
            return True
        except Exception as e:
            print(f"[WARN] Windows编码修复警告: {e}")
            return False
    return True

# 立即应用编码修复
setup_encoding_compatibility()

# 现在安全地导入主程序
try:
    # 直接执行主程序的所有代码
    exec(open('sp.py', 'r', encoding='utf-8').read())
except Exception as e:
    print(f"[ERROR] 程序启动失败: {e}")
    print("[TIP] 请检查依赖是否正确安装")
    input("按回车键退出...") 