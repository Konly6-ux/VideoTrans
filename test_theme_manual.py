#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手动测试主题切换
"""

import sys
import os
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_manual_theme_switch():
    """手动测试主题切换"""
    print("🔍 手动测试主题切换...")
    
    try:
        from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QWidget, QPushButton
        from PySide6.QtCore import Qt
        from sp import theme_manager, EnhancedMainWindow
        
        # 创建应用
        app = QApplication(sys.argv)
        
        # 创建主窗口
        window = EnhancedMainWindow()
        window.setWindowTitle("主题切换测试")
        window.resize(600, 400)
        
        # 显示窗口
        window.show()
        
        print("✅ 主窗口已创建")
        print("📋 当前主题:", theme_manager.current_theme)
        print("🎨 可用主题:", theme_manager.get_theme_names())
        
        # 检查主题控件
        if hasattr(window, 'theme_combo'):
            print(f"✅ 主题控件存在，选项数量: {window.theme_combo.count()}")
            
            # 手动测试主题切换
            print("\n🧪 手动测试主题切换...")
            
            # 测试切换到海洋蓝主题
            print("🎨 测试切换到海洋蓝主题...")
            success = window.apply_theme("ocean_blue")
            print(f"  结果: {success}")
            
            # 等待一下
            import time
            time.sleep(1)
            
            # 测试切换到森林绿主题
            print("🎨 测试切换到森林绿主题...")
            success = window.apply_theme("forest_green")
            print(f"  结果: {success}")
            
            # 等待一下
            time.sleep(1)
            
            # 测试切换到日落橙主题
            print("🎨 测试切换到日落橙主题...")
            success = window.apply_theme("sunset_orange")
            print(f"  结果: {success}")
            
        else:
            print("❌ 主题控件不存在")
        
        print("\n✅ 手动测试完成，请观察窗口主题变化")
        
        # 运行应用
        return app.exec()
        
    except Exception as e:
        print(f"❌ 手动测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = test_manual_theme_switch()
    sys.exit(exit_code) 