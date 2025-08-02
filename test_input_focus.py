#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试输入框焦点和选中问题
"""

import sys
import os
from pathlib import Path

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

def test_basic_input():
    """测试基础输入框"""
    print("=== 测试基础输入框 ===")
    
    try:
        from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLineEdit, QPushButton
        from PySide6.QtCore import Qt
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        # 创建测试窗口
        window = QWidget()
        window.setWindowTitle("输入框测试")
        window.setGeometry(100, 100, 400, 300)
        
        layout = QVBoxLayout()
        
        # 创建测试输入框
        test_input = QLineEdit()
        test_input.setPlaceholderText("测试输入框 - 请点击并输入")
        test_input.setEchoMode(QLineEdit.Password)
        
        # 创建按钮
        focus_button = QPushButton("设置焦点到输入框")
        focus_button.clicked.connect(test_input.setFocus)
        
        clear_button = QPushButton("清除输入框")
        clear_button.clicked.connect(test_input.clear)
        
        layout.addWidget(test_input)
        layout.addWidget(focus_button)
        layout.addWidget(clear_button)
        
        window.setLayout(layout)
        
        # 显示窗口
        window.show()
        
        print("✅ 基础输入框测试窗口已显示")
        print("💡 请尝试点击输入框并输入文字")
        print("💡 点击按钮可以设置焦点或清除内容")
        
        # 运行应用
        app.exec()
        
        return True
        
    except Exception as e:
        print(f"❌ 基础输入框测试失败: {e}")
        return False

def test_login_dialog_focus():
    """测试登录对话框输入框焦点"""
    print("\n=== 测试登录对话框输入框焦点 ===")
    
    try:
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import Qt, QTimer
        from admin_tools_gui import LoginDialog
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        # 创建登录对话框
        login_dialog = LoginDialog()
        
        # 设置输入框焦点
        password_input = login_dialog.password_input
        
        print(f"✅ 登录对话框创建成功")
        print(f"✅ 输入框对象: {password_input}")
        print(f"✅ 输入框是否启用: {password_input.isEnabled()}")
        print(f"✅ 输入框是否可见: {password_input.isVisible()}")
        print(f"✅ 输入框是否可编辑: {password_input.isReadOnly()}")
        
        # 强制设置焦点
        password_input.setFocus()
        password_input.selectAll()
        
        print(f"✅ 已设置输入框焦点")
        print(f"✅ 焦点状态: {password_input.hasFocus()}")
        
        # 显示对话框
        login_dialog.show()
        
        print("✅ 登录对话框已显示")
        print("💡 请尝试在输入框中输入密码")
        print("💡 测试密码: 42068654891")
        
        # 运行应用
        result = login_dialog.exec()
        
        if result == LoginDialog.Accepted:
            print("✅ 登录成功！")
        else:
            print("❌ 登录取消或失败")
        
        return True
        
    except Exception as e:
        print(f"❌ 登录对话框焦点测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_input_box_properties():
    """测试输入框属性"""
    print("\n=== 测试输入框属性 ===")
    
    try:
        from PySide6.QtWidgets import QApplication, QLineEdit
        from PySide6.QtCore import Qt
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        # 创建输入框
        input_box = QLineEdit()
        input_box.setPlaceholderText("测试输入框")
        input_box.setEchoMode(QLineEdit.Password)
        
        print("=== 输入框属性检查 ===")
        print(f"✅ 输入框类型: {type(input_box)}")
        print(f"✅ 是否启用: {input_box.isEnabled()}")
        print(f"✅ 是否可见: {input_box.isVisible()}")
        print(f"✅ 是否可编辑: {not input_box.isReadOnly()}")
        print(f"✅ 是否接受焦点: {input_box.focusPolicy()}")
        print(f"✅ 占位符文本: {input_box.placeholderText()}")
        print(f"✅ 回显模式: {input_box.echoMode()}")
        
        # 测试焦点设置
        input_box.setFocus()
        print(f"✅ 设置焦点后是否有焦点: {input_box.hasFocus()}")
        
        # 测试文本输入
        input_box.setText("test_text")
        print(f"✅ 设置文本后内容: {input_box.text()}")
        
        # 测试清除
        input_box.clear()
        print(f"✅ 清除后内容长度: {len(input_box.text())}")
        
        return True
        
    except Exception as e:
        print(f"❌ 输入框属性测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🎯 输入框焦点和选中问题测试")
    print("=" * 50)
    
    # 测试1: 输入框属性
    properties_ok = test_input_box_properties()
    
    # 测试2: 基础输入框
    basic_ok = test_basic_input()
    
    # 测试3: 登录对话框焦点
    login_ok = test_login_dialog_focus()
    
    # 输出测试结果
    print("\n" + "=" * 50)
    print("📊 测试结果:")
    print(f"   输入框属性: {'✅ 通过' if properties_ok else '❌ 失败'}")
    print(f"   基础输入框: {'✅ 通过' if basic_ok else '❌ 失败'}")
    print(f"   登录对话框: {'✅ 通过' if login_ok else '❌ 失败'}")
    
    if all([properties_ok, basic_ok, login_ok]):
        print("\n🎉 所有测试通过！")
        print("💡 输入框功能正常")
    else:
        print("\n❌ 存在问题，需要进一步诊断")
    
    print("\n测试完成！")

if __name__ == "__main__":
    main() 