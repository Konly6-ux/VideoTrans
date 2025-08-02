#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主程序功能测试脚本 - 验证清理后的程序是否正常工作
"""

import sys
import os
import subprocess
import time
from pathlib import Path

def test_ffmpeg_manager():
    """测试FFmpeg管理器"""
    print("🔧 测试FFmpeg管理器...")
    try:
        from videotrans.util.ffmpeg_manager import get_ffmpeg_manager, run_ffmpeg, run_ffprobe
        
        # 测试管理器初始化
        manager = get_ffmpeg_manager()
        print(f"✅ FFmpeg管理器初始化成功: {manager._ffmpeg_path}")
        print(f"✅ FFprobe路径: {manager._ffprobe_path}")
        
        # 测试FFmpeg版本检查
        result = run_ffmpeg(['-version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ FFmpeg版本检查成功")
        else:
            print("❌ FFmpeg版本检查失败")
            return False
            
        # 测试FFprobe功能
        result = run_ffprobe(['-version'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ FFprobe版本检查成功")
        else:
            print("❌ FFprobe版本检查失败")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ FFmpeg管理器测试失败: {e}")
        return False

def test_license_system():
    """测试授权系统"""
    print("\n🔐 测试授权系统...")
    try:
        from videotrans.license.license_manager import LicenseManager
        
        # 测试管理器初始化
        manager = LicenseManager()
        print("✅ 授权管理器初始化成功")
        
        # 测试数据库连接
        if manager._test_connection():
            print("✅ 云端MySQL数据库连接成功")
        else:
            print("❌ 云端MySQL数据库连接失败")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ 授权系统测试失败: {e}")
        return False

def test_pytorch_fix():
    """测试PyTorch修复"""
    print("\n🧠 测试PyTorch修复...")
    try:
        import torch
        print(f"✅ PyTorch版本: {torch.__version__}")
        
        # 测试_C模块
        if hasattr(torch, '_C'):
            print("✅ torch._C模块正常")
        else:
            print("❌ torch._C模块缺失")
            return False
            
        # 测试基本功能
        x = torch.tensor([1, 2, 3])
        print(f"✅ 张量创建成功: {x}")
        
        return True
        
    except Exception as e:
        print(f"❌ PyTorch测试失败: {e}")
        return False

def test_import_fixes():
    """测试导入修复"""
    print("\n📦 测试导入修复...")
    try:
        # 测试关键模块导入
        import numpy as np
        print("✅ NumPy导入成功")
        
        import faster_whisper
        print("✅ Faster Whisper导入成功")
        
        from videotrans.util.torch_monkey_patch import apply_torch_monkey_patch
        apply_torch_monkey_patch()
        print("✅ PyTorch猴子补丁应用成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 导入修复测试失败: {e}")
        return False

def test_gui_components():
    """测试GUI组件"""
    print("\n🖥️ 测试GUI组件...")
    try:
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import Qt
        
        # 创建测试应用
        app = QApplication.instance()
        if app is None:
            app = QApplication([])
        print("✅ QApplication创建成功")
        
        # 测试样式加载
        from videotrans.styles.themes.theme_manager import ThemeManager
        theme_manager = ThemeManager()
        print("✅ 主题管理器初始化成功")
        
        return True
        
    except Exception as e:
        print(f"❌ GUI组件测试失败: {e}")
        return False

def test_configuration():
    """测试配置系统"""
    print("\n⚙️ 测试配置系统...")
    try:
        from videotrans.configure import config
        
        # 测试基本配置
        print(f"✅ 配置系统初始化成功")
        print(f"✅ 当前工作目录: {config.rootdir}")
        print(f"✅ FFmpeg路径: {config.FFMPEG_BIN}")
        print(f"✅ FFprobe路径: {config.FFPROBE_BIN}")
        
        return True
        
    except Exception as e:
        print(f"❌ 配置系统测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始主程序功能测试...")
    print("=" * 50)
    
    tests = [
        ("FFmpeg管理器", test_ffmpeg_manager),
        ("授权系统", test_license_system),
        ("PyTorch修复", test_pytorch_fix),
        ("导入修复", test_import_fixes),
        ("GUI组件", test_gui_components),
        ("配置系统", test_configuration),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name}测试通过")
            else:
                print(f"❌ {test_name}测试失败")
        except Exception as e:
            print(f"❌ {test_name}测试异常: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！主程序功能正常")
        return True
    else:
        print("⚠️ 部分测试失败，需要进一步检查")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 