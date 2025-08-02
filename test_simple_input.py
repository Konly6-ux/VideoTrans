#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单输入框测试 - 不使用QGroupBox
"""

import sys
import os
from pathlib import Path

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

def test_simple_input():
    """测试简单输入框"""
    try:
        from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, 
                                      QHBoxLayout, QLabel, QLineEdit, 
                                      QPushButton)
        from PySide6.QtCore import Qt, QTimer
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        print("🎯 测试简单输入框")
        print("=" * 40)
        
        # 创建测试对话框 - 不使用QGroupBox
        class SimpleDialog(QDialog):
            def __init__(self):
                super().__init__()
                self.setWindowTitle("简单输入框测试")
                self.setFixedSize(400, 300)
                self.setModal(True)
                self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
                self.init_ui()
            
            def init_ui(self):
                """初始化界面"""
                
                layout = QVBoxLayout()
                layout.setSpacing(20)
                layout.setContentsMargins(30, 30, 30, 30)
                
                # 标题
                title_label = QLabel("🔐 简单输入框测试")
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
                
                # 副标题
                subtitle_label = QLabel("不使用QGroupBox的输入框")
                subtitle_label.setAlignment(Qt.AlignCenter)
                subtitle_label.setStyleSheet("""
                    QLabel {
                        font-size: 14px;
                        color: #666;
                        margin: 5px;
                    }
                """)
                layout.addWidget(subtitle_label)
                
                layout.addSpacing(20)
                
                # 密码标签
                password_label = QLabel("管理员密码:")
                password_label.setStyleSheet("""
                    QLabel {
                        font-size: 14px;
                        color: #333;
                        margin: 5px;
                    }
                """)
                layout.addWidget(password_label)
                
                # 密码输入框 - 直接添加到布局，不使用QGroupBox
                self.password_input = QLineEdit()
                self.password_input.setEchoMode(QLineEdit.Password)
                self.password_input.setPlaceholderText("请输入密码...")
                self.password_input.setMaxLength(50)
                self.password_input.setClearButtonEnabled(True)
                self.password_input.setFocusPolicy(Qt.StrongFocus)
                
                # 设置样式
                self.password_input.setStyleSheet("""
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
                """)
                
                layout.addWidget(self.password_input)
                
                layout.addSpacing(20)
                
                # 按钮
                button_layout = QHBoxLayout()
                self.login_button = QPushButton("🔑 登录")
                self.login_button.setStyleSheet("""
                    QPushButton {
                        background-color: #28a745;
                        color: white;
                        border: none;
                        padding: 12px 24px;
                        border-radius: 6px;
                        font-size: 14px;
                        font-weight: bold;
                        min-width: 120px;
                    }
                    QPushButton:hover {
                        background-color: #1e7e34;
                    }
                    QPushButton:pressed {
                        background-color: #155724;
                    }
                """)
                self.login_button.clicked.connect(self.accept)
                
                self.cancel_button = QPushButton("❌ 取消")
                self.cancel_button.setStyleSheet("""
                    QPushButton {
                        background-color: #dc3545;
                        color: white;
                        border: none;
                        padding: 12px 24px;
                        border-radius: 6px;
                        font-size: 14px;
                        font-weight: bold;
                        min-width: 120px;
                    }
                    QPushButton:hover {
                        background-color: #c82333;
                    }
                    QPushButton:pressed {
                        background-color: #a71e2a;
                    }
                """)
                self.cancel_button.clicked.connect(self.reject)
                
                button_layout.addWidget(self.login_button)
                button_layout.addWidget(self.cancel_button)
                layout.addLayout(button_layout)
                
                # 设置对话框样式
                self.setStyleSheet("""
                    QDialog {
                        background-color: #f8f9fa;
                        font-family: "Microsoft YaHei", "微软雅黑", Arial, sans-serif;
                    }
                """)
                
                self.setLayout(layout)
                
                # 确保输入框可见
                self.password_input.setVisible(True)
                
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
        test_dialog = SimpleDialog()
        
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
        print("💡 测试不使用QGroupBox的输入框是否可以正常使用")
        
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

if __name__ == "__main__":
    test_simple_input() 