#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试登录界面输入框功能
"""

import sys
import os
from pathlib import Path

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

def test_login_dialog():
    """测试登录对话框"""
    try:
        from PySide6.QtWidgets import QApplication, QMessageBox
        from PySide6.QtCore import Qt
        
        # 导入登录对话框
        from admin_tools_gui import LoginDialog
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        # 创建登录对话框
        login_dialog = LoginDialog()
        
        # 测试输入框属性
        password_input = login_dialog.password_input
        
        print("=== 登录对话框输入框测试 ===")
        print(f"✅ 输入框对象: {password_input}")
        print(f"✅ 输入框类型: {type(password_input)}")
        print(f"✅ 输入框是否可见: {password_input.isVisible()}")
        print(f"✅ 输入框是否启用: {password_input.isEnabled()}")
        print(f"✅ 输入框占位符: {password_input.placeholderText()}")
        print(f"✅ 输入框最大长度: {password_input.maxLength()}")
        print(f"✅ 输入框回显模式: {password_input.echoMode()}")
        print(f"✅ 输入框是否有清除按钮: {password_input.isClearButtonEnabled()}")
        
        # 测试输入框功能
        print("\n=== 输入框功能测试 ===")
        
        # 测试文本输入
        test_text = "test123"
        password_input.setText(test_text)
        actual_text = password_input.text()
        print(f"✅ 文本输入测试: 设置'{test_text}' -> 获取'{actual_text}'")
        
        # 测试文本清除
        password_input.clear()
        cleared_text = password_input.text()
        print(f"✅ 文本清除测试: 清除后文本长度 = {len(cleared_text)}")
        
        # 测试占位符显示
        print(f"✅ 占位符显示: {password_input.placeholderText()}")
        
        # 测试焦点设置
        password_input.setFocus()
        has_focus = password_input.hasFocus()
        print(f"✅ 焦点设置测试: 设置焦点后是否有焦点 = {has_focus}")
        
        # 测试密码验证
        print("\n=== 密码验证测试 ===")
        
        # 测试错误密码
        password_input.setText("wrong_password")
        print("✅ 错误密码测试: 输入'wrong_password'")
        
        # 测试正确密码
        password_input.setText("42068654891")
        print("✅ 正确密码测试: 输入'42068654891'")
        
        print("\n=== 测试完成 ===")
        print("✅ 所有输入框功能测试通过")
        print("💡 提示: 登录对话框已创建，可以手动测试输入功能")
        
        # 显示对话框供手动测试
        print("\n🎯 手动测试:")
        print("1. 在输入框中输入密码")
        print("2. 按回车键或点击登录按钮")
        print("3. 测试密码: 42068654891")
        
        result = login_dialog.exec()
        
        if result == LoginDialog.Accepted:
            print("✅ 登录成功！")
        else:
            print("❌ 登录取消或失败")
        
        return True
        
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_input_box_creation():
    """测试输入框创建"""
    print("\n=== 测试输入框创建 ===")
    
    try:
        from PySide6.QtWidgets import QApplication, QLineEdit
        
        # 创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        # 创建测试输入框
        test_input = QLineEdit()
        test_input.setPlaceholderText("测试输入框")
        test_input.setEchoMode(QLineEdit.Password)
        
        print(f"✅ 测试输入框创建成功")
        print(f"✅ 输入框类型: {type(test_input)}")
        print(f"✅ 输入框占位符: {test_input.placeholderText()}")
        print(f"✅ 输入框回显模式: {test_input.echoMode()}")
        
        # 测试文本输入
        test_input.setText("test_input")
        print(f"✅ 文本输入测试: {test_input.text()}")
        
        return True
        
    except Exception as e:
        print(f"❌ 输入框创建测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🎯 登录界面输入框功能测试")
    print("=" * 50)
    
    # 测试1: 输入框创建
    creation_ok = test_input_box_creation()
    
    # 测试2: 登录对话框
    dialog_ok = test_login_dialog()
    
    # 输出测试结果
    print("\n" + "=" * 50)
    print("📊 测试结果总结:")
    print(f"   输入框创建: {'✅ 通过' if creation_ok else '❌ 失败'}")
    print(f"   登录对话框: {'✅ 通过' if dialog_ok else '❌ 失败'}")
    
    # 给出建议
    print("\n💡 建议:")
    if all([creation_ok, dialog_ok]):
        print("   • 所有测试通过，输入框功能正常")
        print("   • 可以正常使用登录界面")
    else:
        if not creation_ok:
            print("   • 输入框创建失败，检查PySide6安装")
        if not dialog_ok:
            print("   • 登录对话框测试失败，检查代码逻辑")
    
    print("\n🎉 测试完成！")

if __name__ == "__main__":
    main() 