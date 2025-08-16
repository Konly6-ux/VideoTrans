#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建一模一样的输入框测试
"""

import sys
import os
from pathlib import Path

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

def test_duplicate_input():
    """测试创建一模一样的输入框"""
    try:
        from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, 
                                      QHBoxLayout, QLabel, QLineEdit, 
                                      QPushButton, QGroupBox)
        from PySide6.QtCore import Qt, QTimer
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        print("🎯 创建一模一样的输入框测试")
        print("=" * 50)
        
        # 创建测试对话框
        class TestDialog(QDialog):
            def __init__(self):
                super().__init__()
                self.setWindowTitle("测试输入框")
                self.setFixedSize(400, 300)
                self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
                
                # 创建布局
                layout = QVBoxLayout()
                
                # 创建标题
                title_label = QLabel("测试输入框")
                title_label.setAlignment(Qt.AlignCenter)
                title_label.setStyleSheet("""
                    QLabel {
                        font-size: 18px;
                        font-weight: bold;
                        color: #333;
                        margin: 10px;
                    }
                """)
                layout.addWidget(title_label)
                
                # 创建输入组
                input_group = QGroupBox("密码输入")
                input_layout = QVBoxLayout()
                
                # 创建输入框 - 完全复制admin_tools_gui.py中的设置
                self.password_input = QLineEdit()
                self.password_input.setPlaceholderText("请输入密码...")
                self.password_input.setEchoMode(QLineEdit.Password)
                self.password_input.setMaxLength(50)
                self.password_input.setClearButtonEnabled(True)
                self.password_input.setFocusPolicy(Qt.StrongFocus)
                
                # 设置样式 - 完全复制admin_tools_gui.py中的样式
                self.password_input.setStyleSheet("""
                    QLineEdit {
                        padding: 10px;
                        border: 2px solid #ddd;
                        border-radius: 8px;
                        font-size: 14px;
                        background-color: #f9f9f9;
                        color: #333;
                        selection-background-color: #0078d4;
                    }
                    QLineEdit:focus {
                        border-color: #0078d4;
                        background-color: white;
                    }
                    QLineEdit:disabled {
                        background-color: #f0f0f0;
                        color: #999;
                    }
                """)
                
                input_layout.addWidget(self.password_input)
                input_group.setLayout(input_layout)
                layout.addWidget(input_group)
                
                # 创建按钮组
                button_layout = QHBoxLayout()
                
                # 登录按钮
                login_button = QPushButton("登录")
                login_button.setStyleSheet("""
                    QPushButton {
                        background-color: #0078d4;
                        color: white;
                        border: none;
                        padding: 10px 20px;
                        border-radius: 6px;
                        font-size: 14px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #106ebe;
                    }
                    QPushButton:pressed {
                        background-color: #005a9e;
                    }
                """)
                login_button.clicked.connect(self.accept)
                
                # 取消按钮
                cancel_button = QPushButton("取消")
                cancel_button.setStyleSheet("""
                    QPushButton {
                        background-color: #f0f0f0;
                        color: #333;
                        border: 1px solid #ddd;
                        padding: 10px 20px;
                        border-radius: 6px;
                        font-size: 14px;
                    }
                    QPushButton:hover {
                        background-color: #e0e0e0;
                    }
                    QPushButton:pressed {
                        background-color: #d0d0d0;
                    }
                """)
                cancel_button.clicked.connect(self.reject)
                
                button_layout.addWidget(login_button)
                button_layout.addWidget(cancel_button)
                layout.addLayout(button_layout)
                
                # 设置对话框样式
                self.setStyleSheet("""
                    QDialog {
                        background-color: white;
                        border-radius: 10px;
                    }
                    QGroupBox {
                        font-weight: bold;
                        border: 2px solid #ddd;
                        border-radius: 8px;
                        margin-top: 10px;
                        padding-top: 10px;
                    }
                    QGroupBox::title {
                        subcontrol-origin: margin;
                        left: 10px;
                        padding: 0 5px 0 5px;
                    }
                """)
                
                self.setLayout(layout)
                
                # 确保所有组件可见
                self.password_input.setVisible(True)
                input_group.setVisible(True)
                
                # 设置初始焦点
                self.password_input.setFocus()
            
            def showEvent(self, event):
                """对话框显示事件"""
                super().showEvent(event)
                # 确保输入框获得焦点
                QTimer.singleShot(100, self.password_input.setFocus)
            
            def focusInEvent(self, event):
                """焦点进入事件"""
                super().focusInEvent(event)
                # 当对话框获得焦点时，将焦点传递给输入框
                self.password_input.setFocus()
            
            def keyPressEvent(self, event):
                """按键事件"""
                # 如果按下Tab键，确保焦点在输入框上
                if event.key() == Qt.Key_Tab:
                    self.password_input.setFocus()
                else:
                    super().keyPressEvent(event)
        
        # 创建测试对话框
        test_dialog = TestDialog()
        
        # 检查输入框状态
        password_input = test_dialog.password_input
        
        print(f"✅ 测试对话框创建成功")
        print(f"✅ 输入框启用: {password_input.isEnabled()}")
        print(f"✅ 输入框可见: {password_input.isVisible()}")
        print(f"✅ 输入框可编辑: {not password_input.isReadOnly()}")
        print(f"✅ 输入框焦点策略: {password_input.focusPolicy()}")
        
        # 显示对话框
        test_dialog.show()
        
        # 强制设置焦点
        password_input.setFocus()
        password_input.selectAll()
        
        print(f"✅ 测试对话框已显示")
        print(f"✅ 输入框焦点: {password_input.hasFocus()}")
        print(f"✅ 输入框已选中")
        
        print("\n💡 请在输入框中输入密码: 42068654891")
        print("💡 按回车键或点击登录按钮")
        print("💡 测试这个输入框是否可以正常使用")
        
        # 运行对话框
        result = test_dialog.exec()
        
        if result == QDialog.Accepted:
            print("✅ 测试登录成功！")
            print(f"✅ 输入的密码: {password_input.text()}")
            return True
        else:
            print("❌ 测试登录取消或失败")
            return False
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_original_input():
    """测试原始输入框"""
    try:
        from PySide6.QtWidgets import QApplication
        from admin_tools_gui import LoginDialog
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        print("\n🎯 测试原始输入框")
        print("=" * 30)
        
        # 创建原始登录对话框
        login_dialog = LoginDialog()
        
        # 检查输入框状态
        password_input = login_dialog.password_input
        
        print(f"✅ 原始对话框创建成功")
        print(f"✅ 输入框启用: {password_input.isEnabled()}")
        print(f"✅ 输入框可见: {password_input.isVisible()}")
        print(f"✅ 输入框可编辑: {not password_input.isReadOnly()}")
        print(f"✅ 输入框焦点策略: {password_input.focusPolicy()}")
        
        # 显示对话框
        login_dialog.show()
        
        # 强制设置焦点
        password_input.setFocus()
        password_input.selectAll()
        
        print(f"✅ 原始对话框已显示")
        print(f"✅ 输入框焦点: {password_input.hasFocus()}")
        print(f"✅ 输入框已选中")
        
        print("\n💡 请在输入框中输入密码: 42068654891")
        print("💡 按回车键或点击登录按钮")
        print("💡 对比两个输入框的行为差异")
        
        # 运行对话框
        result = login_dialog.exec()
        
        if result == LoginDialog.Accepted:
            print("✅ 原始登录成功！")
            print(f"✅ 输入的密码: {password_input.text()}")
            return True
        else:
            print("❌ 原始登录取消或失败")
            return False
        
    except Exception as e:
        print(f"❌ 原始测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("🎯 输入框对比测试")
    print("=" * 60)
    
    # 测试1: 创建一模一样的输入框
    print("📋 测试1: 创建一模一样的输入框")
    test1_result = test_duplicate_input()
    
    # 测试2: 测试原始输入框
    print("\n📋 测试2: 测试原始输入框")
    test2_result = test_original_input()
    
    # 输出对比结果
    print("\n" + "=" * 60)
    print("📊 对比结果:")
    print(f"   一模一样的输入框: {'✅ 正常' if test1_result else '❌ 异常'}")
    print(f"   原始输入框: {'✅ 正常' if test2_result else '❌ 异常'}")
    
    if test1_result and not test2_result:
        print("\n🔍 发现差异！")
        print("💡 一模一样的输入框可以正常工作，说明问题在于原始代码的特定设置")
    elif not test1_result and not test2_result:
        print("\n🔍 两个输入框都有问题")
        print("💡 可能是系统环境或Qt配置问题")
    elif test1_result and test2_result:
        print("\n🎉 两个输入框都正常！")
        print("💡 问题可能已经解决")
    else:
        print("\n🔍 原始输入框正常，复制品异常")
        print("💡 可能是复制过程中的问题")
    
    print("\n测试完成！")

if __name__ == "__main__":
    main() 