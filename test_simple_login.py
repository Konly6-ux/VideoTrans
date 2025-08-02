#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化登录测试
"""

import sys
import os
from pathlib import Path

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

def test_simple_login():
    """测试简化登录"""
    try:
        from PySide6.QtWidgets import QApplication
        from admin_tools_gui import LoginDialog
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        print("🎯 简化登录测试")
        print("=" * 40)
        
        # 创建登录对话框
        login_dialog = LoginDialog()
        
        # 检查输入框状态
        password_input = login_dialog.password_input
        
        print(f"✅ 对话框创建成功")
        print(f"✅ 输入框启用: {password_input.isEnabled()}")
        print(f"✅ 输入框可见: {password_input.isVisible()}")
        print(f"✅ 输入框可编辑: {not password_input.isReadOnly()}")
        
        # 显示对话框
        login_dialog.show()
        
        # 强制设置焦点
        password_input.setFocus()
        password_input.selectAll()
        
        print(f"✅ 对话框已显示")
        print(f"✅ 输入框焦点: {password_input.hasFocus()}")
        print(f"✅ 输入框已选中")
        
        print("\n💡 请在输入框中输入密码: 42068654891")
        print("💡 按回车键或点击登录按钮")
        
        # 运行对话框
        result = login_dialog.exec()
        
        if result == LoginDialog.Accepted:
            print("✅ 登录成功！")
            return True
        else:
            print("❌ 登录取消或失败")
            return False
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_simple_login() 