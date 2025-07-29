#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
[CONFIG] VideoTrans 程序修复验证脚本
==================================================
此脚本验证程序的所有关键功能是否正常工作
"""

import sys
import os

def verify_environment():
    """验证环境配置"""
    print("[SEARCH] 验证环境配置...")
    
    # 检查Python版本
    print(f"[OK] Python版本: {sys.version.split()[0]}")
    
    # 检查关键模块
    modules = [
        ('numpy', 'NumPy'),
        ('torch', 'PyTorch'),
        ('whisper', 'OpenAI Whisper'),
        ('faster_whisper', 'Faster Whisper'),
        ('PySide6', 'PySide6'),
    ]
    
    for module_name, display_name in modules:
        try:
            module = __import__(module_name)
            version = getattr(module, '__version__', '未知')
            print(f"[OK] {display_name}: {version}")
        except Exception as e:
            print(f"[ERROR] {display_name}: 导入失败")
            return False
    
    return True

def verify_ssl_patch():
    """验证SSL补丁"""
    print("\n[SEARCH] 验证SSL补丁...")
    
    try:
        from whisper_ssl_patch import apply_whisper_ssl_patch
        apply_whisper_ssl_patch()
        print("[OK] SSL补丁应用成功")
        return True
    except Exception as e:
        print(f"[ERROR] SSL补丁应用失败: {e}")
        return False

def verify_model_loading():
    """验证模型加载"""
    print("\n[SEARCH] 验证模型加载...")
    
    try:
        import whisper
        model = whisper.load_model('tiny')
        print("[OK] Whisper模型加载成功")
        return True
    except Exception as e:
        print(f"[ERROR] Whisper模型加载失败: {e}")
        return False

def verify_gui_components():
    """验证GUI组件"""
    print("\n[SEARCH] 验证GUI组件...")
    
    try:
        from PySide6.QtWidgets import QApplication
        app = QApplication([])
        print("[OK] GUI组件初始化成功")
        app.quit()
        return True
    except Exception as e:
        print(f"[ERROR] GUI组件初始化失败: {e}")
        return False

def main():
    """主验证函数"""
    print("[START] VideoTrans 程序修复验证")
    print("=" * 50)
    
    checks = [
        ("环境配置", verify_environment),
        ("SSL补丁", verify_ssl_patch),
        ("模型加载", verify_model_loading),
        ("GUI组件", verify_gui_components),
    ]
    
    all_passed = True
    for check_name, check_func in checks:
        if not check_func():
            all_passed = False
            print(f"[ERROR] {check_name}验证失败")
        else:
            print(f"[OK] {check_name}验证通过")
    
    print("\n" + "=" * 50)
    if all_passed:
        print("[SUCCESS] 所有验证通过！程序已完全修复")
        print("[TIP] 现在可以正常启动程序了")
        print("\n📋 修复内容:")
        print("   • 解决了NumPy版本兼容性问题")
        print("   • 修复了Whisper SSL证书验证问题")
        print("   • 确保所有依赖模块正常工作")
        print("   • 验证了GUI组件初始化")
    else:
        print("[ERROR] 部分验证失败，需要进一步检查")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 