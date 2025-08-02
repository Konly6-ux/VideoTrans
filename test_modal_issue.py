#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试模态对话框问题
"""

import sys
import os
from pathlib import Path

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

def test_modal_dialog():
    """测试模态对话框"""
    try:
        from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, 
                                      QHBoxLayout, QLabel, QLineEdit, 
                                      QPushButton, QGroupBox)
        from PySide6.QtCore import Qt, QTimer
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        print("🎯 测试模态对话框问题")
        print("=" * 40)
        
        # 创建测试对话框 - 完全复制LoginDialog的设置
        class TestModalDialog(QDialog):
            def __init__(self):
                super().__init__()
                self.setWindowTitle("测试模态对话框")
                self.setFixedSize(400, 300)
                self.setModal(True)  # 这是关键设置
                self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
                self.init_ui()
            
            def init_ui(self):
                """初始化界面"""
                
                layout = QVBoxLayout()
                layout.setSpacing(20)
                layout.setContentsMargins(30, 30, 30, 30)
                
                # 标题
                title_label = QLabel("🔐 测试模态对话框")
                title_label.setObjectName("title")
                title_label.setAlignment(Qt.AlignCenter)
                layout.addWidget(title_label)
                
                # 副标题
                subtitle_label = QLabel("测试模态对话框的输入框")
                subtitle_label.setObjectName("subtitle")
                subtitle_label.setAlignment(Qt.AlignCenter)
                layout.addWidget(subtitle_label)
                
                layout.addSpacing(20)
                
                # 密码输入组
                password_group = QGroupBox("密码验证")
                password_layout = QVBoxLayout()
                
                self.password_label = QLabel("管理员密码:")
                self.password_input = QLineEdit()
                self.password_input.setEchoMode(QLineEdit.Password)
                self.password_input.setPlaceholderText("请输入密码...")
                self.password_input.setMaxLength(50)
                self.password_input.setClearButtonEnabled(True)
                self.password_input.setFocusPolicy(Qt.StrongFocus)
                
                password_layout.addWidget(self.password_label)
                password_layout.addWidget(self.password_input)
                password_group.setLayout(password_layout)
                layout.addWidget(password_group)
                
                layout.addSpacing(20)
                
                # 按钮
                button_layout = QHBoxLayout()
                self.login_button = QPushButton("🔑 登录")
                self.login_button.setObjectName("success")
                self.login_button.clicked.connect(self.accept)
                
                self.cancel_button = QPushButton("❌ 取消")
                self.cancel_button.setObjectName("danger")
                self.cancel_button.clicked.connect(self.reject)
                
                button_layout.addWidget(self.login_button)
                button_layout.addWidget(self.cancel_button)
                layout.addLayout(button_layout)
                
                self.setLayout(layout)
                
                # 确保所有组件可见
                self.password_input.setVisible(True)
                password_group.setVisible(True)
                
                # 设置初始焦点
                self.password_input.setFocus()
                
                # 设置样式
                self.setStyleSheet("""
                    QDialog {
                        background-color: #f8f9fa;
                        font-family: "Microsoft YaHei", "微软雅黑", Arial, sans-serif;
                    }
                    QGroupBox {
                        font-weight: bold;
                        border: 2px solid #dee2e6;
                        border-radius: 8px;
                        margin-top: 10px;
                        padding-top: 10px;
                        background-color: white;
                    }
                    QGroupBox::title {
                        subcontrol-origin: margin;
                        left: 10px;
                        padding: 0 8px 0 8px;
                        color: #495057;
                    }
                    QLineEdit {
                        padding: 12px 16px;
                        border: 2px solid #ced4da;
                        border-radius: 6px;
                        font-size: 14px;
                        background-color: white;
                        color: #495057;
                        selection-background-color: #80bdff;
                    }
                    QLineEdit:focus {
                        border-color: #80bdff;
                        outline: none;
                        background-color: #ffffff;
                    }
                    QLineEdit:disabled {
                        background-color: #e9ecef;
                        color: #6c757d;
                    }
                    QPushButton {
                        padding: 12px 24px;
                        border: none;
                        border-radius: 6px;
                        font-size: 14px;
                        font-weight: bold;
                        min-width: 120px;
                    }
                    QPushButton#success {
                        background-color: #28a745;
                        color: white;
                    }
                    QPushButton#success:hover {
                        background-color: #1e7e34;
                    }
                    QPushButton#danger {
                        background-color: #dc3545;
                        color: white;
                    }
                    QPushButton#danger:hover {
                        background-color: #c82333;
                    }
                    QLabel#title {
                        font-size: 24px;
                        font-weight: bold;
                        color: #212529;
                    }
                    QLabel#subtitle {
                        font-size: 14px;
                        color: #6c757d;
                    }
                """)
            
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
        test_dialog = TestModalDialog()
        
        # 检查输入框状态
        password_input = test_dialog.password_input
        
        print(f"✅ 测试对话框创建成功")
        print(f"✅ 输入框启用: {password_input.isEnabled()}")
        print(f"✅ 输入框可见: {password_input.isVisible()}")
        print(f"✅ 输入框可编辑: {not password_input.isReadOnly()}")
        print(f"✅ 输入框焦点策略: {password_input.focusPolicy()}")
        print(f"✅ 对话框模态: {test_dialog.isModal()}")
        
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
        print("💡 测试模态对话框的输入框是否可以正常使用")
        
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

def test_non_modal_dialog():
    """测试非模态对话框"""
    try:
        from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, 
                                      QHBoxLayout, QLabel, QLineEdit, 
                                      QPushButton, QGroupBox)
        from PySide6.QtCore import Qt, QTimer
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        print("\n🎯 测试非模态对话框")
        print("=" * 30)
        
        # 创建测试对话框 - 非模态
        class TestNonModalDialog(QDialog):
            def __init__(self):
                super().__init__()
                self.setWindowTitle("测试非模态对话框")
                self.setFixedSize(400, 300)
                self.setModal(False)  # 非模态
                self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
                self.init_ui()
            
            def init_ui(self):
                """初始化界面"""
                
                layout = QVBoxLayout()
                layout.setSpacing(20)
                layout.setContentsMargins(30, 30, 30, 30)
                
                # 标题
                title_label = QLabel("🔐 测试非模态对话框")
                title_label.setObjectName("title")
                title_label.setAlignment(Qt.AlignCenter)
                layout.addWidget(title_label)
                
                # 副标题
                subtitle_label = QLabel("测试非模态对话框的输入框")
                subtitle_label.setObjectName("subtitle")
                subtitle_label.setAlignment(Qt.AlignCenter)
                layout.addWidget(subtitle_label)
                
                layout.addSpacing(20)
                
                # 密码输入组
                password_group = QGroupBox("密码验证")
                password_layout = QVBoxLayout()
                
                self.password_label = QLabel("管理员密码:")
                self.password_input = QLineEdit()
                self.password_input.setEchoMode(QLineEdit.Password)
                self.password_input.setPlaceholderText("请输入密码...")
                self.password_input.setMaxLength(50)
                self.password_input.setClearButtonEnabled(True)
                self.password_input.setFocusPolicy(Qt.StrongFocus)
                
                password_layout.addWidget(self.password_label)
                password_layout.addWidget(self.password_input)
                password_group.setLayout(password_layout)
                layout.addWidget(password_group)
                
                layout.addSpacing(20)
                
                # 按钮
                button_layout = QHBoxLayout()
                self.login_button = QPushButton("🔑 登录")
                self.login_button.setObjectName("success")
                self.login_button.clicked.connect(self.accept)
                
                self.cancel_button = QPushButton("❌ 取消")
                self.cancel_button.setObjectName("danger")
                self.cancel_button.clicked.connect(self.reject)
                
                button_layout.addWidget(self.login_button)
                button_layout.addWidget(self.cancel_button)
                layout.addLayout(button_layout)
                
                self.setLayout(layout)
                
                # 确保所有组件可见
                self.password_input.setVisible(True)
                password_group.setVisible(True)
                
                # 设置初始焦点
                self.password_input.setFocus()
                
                # 设置样式
                self.setStyleSheet("""
                    QDialog {
                        background-color: #f8f9fa;
                        font-family: "Microsoft YaHei", "微软雅黑", Arial, sans-serif;
                    }
                    QGroupBox {
                        font-weight: bold;
                        border: 2px solid #dee2e6;
                        border-radius: 8px;
                        margin-top: 10px;
                        padding-top: 10px;
                        background-color: white;
                    }
                    QGroupBox::title {
                        subcontrol-origin: margin;
                        left: 10px;
                        padding: 0 8px 0 8px;
                        color: #495057;
                    }
                    QLineEdit {
                        padding: 12px 16px;
                        border: 2px solid #ced4da;
                        border-radius: 6px;
                        font-size: 14px;
                        background-color: white;
                        color: #495057;
                        selection-background-color: #80bdff;
                    }
                    QLineEdit:focus {
                        border-color: #80bdff;
                        outline: none;
                        background-color: #ffffff;
                    }
                    QLineEdit:disabled {
                        background-color: #e9ecef;
                        color: #6c757d;
                    }
                    QPushButton {
                        padding: 12px 24px;
                        border: none;
                        border-radius: 6px;
                        font-size: 14px;
                        font-weight: bold;
                        min-width: 120px;
                    }
                    QPushButton#success {
                        background-color: #28a745;
                        color: white;
                    }
                    QPushButton#success:hover {
                        background-color: #1e7e34;
                    }
                    QPushButton#danger {
                        background-color: #dc3545;
                        color: white;
                    }
                    QPushButton#danger:hover {
                        background-color: #c82333;
                    }
                    QLabel#title {
                        font-size: 24px;
                        font-weight: bold;
                        color: #212529;
                    }
                    QLabel#subtitle {
                        font-size: 14px;
                        color: #6c757d;
                    }
                """)
            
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
        test_dialog = TestNonModalDialog()
        
        # 检查输入框状态
        password_input = test_dialog.password_input
        
        print(f"✅ 测试对话框创建成功")
        print(f"✅ 输入框启用: {password_input.isEnabled()}")
        print(f"✅ 输入框可见: {password_input.isVisible()}")
        print(f"✅ 输入框可编辑: {not password_input.isReadOnly()}")
        print(f"✅ 输入框焦点策略: {password_input.focusPolicy()}")
        print(f"✅ 对话框模态: {test_dialog.isModal()}")
        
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
        print("💡 测试非模态对话框的输入框是否可以正常使用")
        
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

def main():
    """主测试函数"""
    print("🎯 模态对话框问题测试")
    print("=" * 60)
    
    # 测试1: 模态对话框
    print("📋 测试1: 模态对话框")
    modal_result = test_modal_dialog()
    
    # 测试2: 非模态对话框
    print("\n📋 测试2: 非模态对话框")
    non_modal_result = test_non_modal_dialog()
    
    # 输出对比结果
    print("\n" + "=" * 60)
    print("📊 对比结果:")
    print(f"   模态对话框: {'✅ 正常' if modal_result else '❌ 异常'}")
    print(f"   非模态对话框: {'✅ 正常' if non_modal_result else '❌ 异常'}")
    
    if modal_result and not non_modal_result:
        print("\n🔍 发现差异！")
        print("💡 模态对话框可以正常工作，非模态对话框有问题")
    elif not modal_result and non_modal_result:
        print("\n🔍 发现差异！")
        print("💡 非模态对话框可以正常工作，模态对话框有问题")
        print("💡 问题可能在于setModal(True)设置")
    elif not modal_result and not non_modal_result:
        print("\n🔍 两个对话框都有问题")
        print("💡 可能是系统环境或Qt配置问题")
    else:
        print("\n🎉 两个对话框都正常！")
        print("💡 问题可能已经解决")
    
    print("\n测试完成！")

if __name__ == "__main__":
    main() 