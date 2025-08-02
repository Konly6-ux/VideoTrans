#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速测试管理工具启动
"""

import sys
import os
from pathlib import Path

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

def test_admin_tools_import():
    """测试管理工具导入"""
    print("=== 测试管理工具导入 ===")
    
    try:
        # 检查文件是否存在
        admin_tools_file = Path("admin_tools_gui.py")
        if not admin_tools_file.exists():
            print("❌ admin_tools_gui.py 文件不存在")
            return False
        
        print("✅ admin_tools_gui.py 文件存在")
        
        # 测试导入
        print("正在导入管理工具模块...")
        from admin_tools_gui import VideoTransAdmin, LoginDialog
        
        print("✅ VideoTransAdmin 类导入成功")
        print("✅ LoginDialog 类导入成功")
        
        return True
        
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def test_login_dialog_creation():
    """测试登录对话框创建"""
    print("\n=== 测试登录对话框创建 ===")
    
    try:
        from PySide6.QtWidgets import QApplication
        from admin_tools_gui import LoginDialog
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        # 创建登录对话框
        login_dialog = LoginDialog()
        
        print("✅ 登录对话框创建成功")
        print(f"✅ 对话框大小: {login_dialog.size()}")
        print(f"✅ 输入框对象: {login_dialog.password_input}")
        print(f"✅ 输入框是否启用: {login_dialog.password_input.isEnabled()}")
        
        # 测试输入框功能
        login_dialog.password_input.setText("test")
        text = login_dialog.password_input.text()
        print(f"✅ 输入框文本设置测试: '{text}'")
        
        return True
        
    except Exception as e:
        print(f"❌ 登录对话框创建失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🎯 管理工具快速测试")
    print("=" * 40)
    
    # 测试1: 模块导入
    import_ok = test_admin_tools_import()
    
    # 测试2: 登录对话框创建
    dialog_ok = test_login_dialog_creation()
    
    # 输出测试结果
    print("\n" + "=" * 40)
    print("📊 测试结果:")
    print(f"   模块导入: {'✅ 通过' if import_ok else '❌ 失败'}")
    print(f"   登录对话框: {'✅ 通过' if dialog_ok else '❌ 失败'}")
    
    if all([import_ok, dialog_ok]):
        print("\n🎉 所有测试通过！")
        print("💡 管理工具可以正常启动")
        print("🚀 运行命令: python admin_tools_gui.py")
    else:
        print("\n❌ 存在问题，需要修复")
    
    print("\n测试完成！")

if __name__ == "__main__":
    main() 