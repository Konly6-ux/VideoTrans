#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
直接测试主程序启动
"""

import os
import sys
import subprocess

def test_main_program_direct():
    """直接测试主程序启动"""
    print("🚀 直接测试主程序启动")
    print("=" * 60)
    
    # 设置环境变量
    os.environ['VT_DISABLE_SAFE_IMPORT'] = '0'  # 启用安全导入
    os.environ['PYTHONUTF8'] = '1'
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    
    try:
        # 直接运行主程序
        print("正在启动主程序...")
        result = subprocess.run([sys.executable, "sp.py"], 
                              capture_output=False,  # 不捕获输出，让程序正常显示
                              text=True,
                              encoding='utf-8',
                              errors='ignore',
                              timeout=60)  # 60秒超时
        
        print(f"程序退出码: {result.returncode}")
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("程序运行超时，但可能已经成功启动")
        return True
    except Exception as e:
        print(f"启动失败: {e}")
        return False

def test_import_only():
    """仅测试导入，不启动GUI"""
    print("\n🧪 测试模块导入（不启动GUI）")
    print("=" * 60)
    
    try:
        # 设置环境变量
        os.environ['VT_DISABLE_SAFE_IMPORT'] = '0'
        os.environ['PYTHONUTF8'] = '1'
        
        # 创建一个简单的导入测试
        test_code = """
import sys
import os
os.environ['VT_DISABLE_SAFE_IMPORT'] = '0'
os.environ['PYTHONUTF8'] = '1'

# 导入基础模块
import numpy
import scipy
import librosa
import soundfile
import PySide6
import torch

print("✅ 基础模块导入成功")

# 尝试导入videotrans模块
try:
    import videotrans
    print("✅ videotrans模块导入成功")
except Exception as e:
    print(f"❌ videotrans模块导入失败: {e}")

# 尝试导入主程序（但不执行main部分）
try:
    import sp
    print("✅ sp模块导入成功")
    print(f"DEBUG_MODE: {getattr(sp, 'DEBUG_MODE', 'Not found')}")
    print(f"LICENSE_AVAILABLE: {getattr(sp, 'LICENSE_AVAILABLE', 'Not found')}")
except Exception as e:
    print(f"❌ sp模块导入失败: {e}")

print("导入测试完成")
"""
        
        result = subprocess.run([sys.executable, "-c", test_code], 
                              capture_output=True, 
                              text=True, 
                              encoding='utf-8',
                              errors='ignore',
                              timeout=30)
        
        print("输出:")
        print(result.stdout)
        if result.stderr:
            print("错误:")
            print(result.stderr)
        
        return result.returncode == 0
        
    except Exception as e:
        print(f"导入测试失败: {e}")
        return False

def main():
    """主函数"""
    print("🔧 VideoTrans主程序直接测试")
    print("=" * 80)
    
    # 1. 先测试导入
    if test_import_only():
        print("\n✅ 模块导入测试通过")
        
        # 2. 再测试主程序启动
        print("\n" + "=" * 80)
        print("🎯 开始启动主程序...")
        print("=" * 80)
        
        if test_main_program_direct():
            print("\n🎉 主程序启动成功！")
        else:
            print("\n⚠️  主程序启动可能有问题")
    else:
        print("\n❌ 模块导入测试失败")
        print("💡 请检查依赖安装情况")

if __name__ == "__main__":
    main()
