#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速测试Windows模型验证修复效果
"""

import os
import sys
import platform
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def quick_test():
    """快速测试修复效果"""
    print("[START] 快速测试Windows模型验证修复效果")
    print("=" * 50)
    
    # 1. 检查系统
    system = platform.system()
    print(f"[SEARCH] 当前系统: {system}")
    
    if system != "Windows":
        print("[WARN] 此测试仅适用于Windows系统")
        return False
    
    # 2. 测试模型检测
    print("\n[PACKAGE] 测试模型检测...")
    try:
        from videotrans.process._overall import check_local_model_exists
        
        model_info = check_local_model_exists("large-v3-turbo", "models")
        print(f"[STATS] 模型检测结果: {model_info}")
        
        if model_info['exists'] and model_info['verified']:
            print("[OK] 模型检测成功，验证状态正确")
        else:
            print("[ERROR] 模型检测失败")
            return False
            
    except Exception as e:
        print(f"[ERROR] 模型检测异常: {e}")
        return False
    
    # 3. 测试模型兼容性验证
    print("\n[CONFIG] 测试模型兼容性验证...")
    try:
        from videotrans.process._overall import verify_model_compatibility
        
        is_compatible = verify_model_compatibility(model_info)
        print(f"[STATS] 兼容性验证结果: {is_compatible}")
        
        if is_compatible:
            print("[OK] 模型兼容性验证通过")
        else:
            print("[ERROR] 模型兼容性验证失败")
            return False
            
    except Exception as e:
        print(f"[ERROR] 兼容性验证异常: {e}")
        return False
    
    # 4. 测试模型文件
    print("\n📁 测试模型文件...")
    model_file = Path("models/large-v3-turbo.pt")
    if model_file.exists():
        size_mb = model_file.stat().st_size / (1024 * 1024)
        print(f"[OK] 模型文件存在: {size_mb:.1f} MB")
        
        if size_mb > 1000:  # 至少1GB
            print("[OK] 模型文件大小正常")
        else:
            print("[WARN] 模型文件可能不完整")
            return False
    else:
        print("[ERROR] 模型文件不存在")
        return False
    
    # 5. 测试依赖
    print("\n[PACKAGE] 测试依赖...")
    try:
        import torch
        print(f"[OK] torch已安装: {torch.__version__}")
    except ImportError:
        print("[ERROR] torch未安装")
        return False
    
    try:
        import whisper
        print("[OK] whisper已安装")
    except ImportError:
        print("[ERROR] whisper未安装")
        return False
    
    try:
        import numba
        print("[OK] numba已安装")
    except ImportError:
        print("[ERROR] numba未安装")
        return False
    
    print("\n" + "=" * 50)
    print("[SUCCESS] 所有测试通过！Windows模型验证修复成功！")
    print("[TIP] 现在可以正常使用程序进行语音识别了")
    
    return True

if __name__ == "__main__":
    success = quick_test()
    if success:
        print("\n[OK] 修复验证成功！")
    else:
        print("\n[ERROR] 修复验证失败，需要进一步检查") 