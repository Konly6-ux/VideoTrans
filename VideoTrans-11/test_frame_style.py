#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试QFrame样式
"""

import sys
import os
from pathlib import Path

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

def test_frame_style():
    """测试QFrame样式"""
    try:
        from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, 
                                      QHBoxLayout, QLabel, QLineEdit, 
                                      QPushButton, QFrame)
        from PySide6.QtCore import Qt, QTimer
        
        # 获取或创建QApplication实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        print("🎯 测试QFrame样式")
        print("=" * 40)
        
        # 创建测试对话框 - 使用QFrame
        class FrameStyleDialog(QDialog):
            def __init__(self):
                super().__init__()
                self.setWindowTitle("QFrame样式测试")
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
                title_label = QLabel("🔐 QFrame样式测试")
                title_label.setObjectName("title")
                title_label.setAlignment(Qt.AlignCenter)
                layout.addWidget(title_label)
                
                # 副标题
                subtitle_label = QLabel("使用QFrame替代QGroupBox")
                subtitle_label.setObjectName("subtitle")
                subtitle_label.setAlignment(Qt.AlignCenter)
                layout.addWidget(subtitle_label)
                
                layout.addSpacing(20)
                
                # 密码输入组 - 使用QFrame
                password_frame = QFrame()
                password_frame.setObjectName("password_frame")
                password_layout = QVBoxLayout()
                
                # 密码验证标题
                password_title = QLabel("密码验证")
                password_title.setObjectName("password_title")
                password_title.setAlignment(Qt.AlignCenter)
                
                self.password_label = QLabel("管理员密码:")
                self.password_input = QLineEdit()
                self.password_input.setEchoMode(QLineEdit.Password)
                self.password_input.setPlaceholderText("请输入密码...")
                self.password_input.setMaxLength(50)
                self.password_input.setClearButtonEnabled(True)
                self.password_input.setFocusPolicy(Qt.StrongFocus)
                
                password_layout.addWidget(password_title)
                password_layout.addWidget(self.password_label)
                password_layout.addWidget(self.password_input)
                password_frame.setLayout(password_layout)
                layout.addWidget(password_frame)
                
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
                
                # 设置样式
                self.setStyleSheet("""
                    QDialog {
                        background-color: #f8f9fa;
                        font-family: "Microsoft YaHei", "微软雅黑", Arial, sans-serif;
                    }
                    QFrame#password_frame {
                        border: 2px solid #dee2e6;
                        border-radius: 8px;
                        background-color: white;
                        padding: 15px;
                        margin: 5px;
                    }
                    QLabel#password_title {
                        font-weight: bold;
                        font-size: 14px;
                        color: #495057;
                        margin-bottom: 10px;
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
                
                self.setLayout(layout)
                
                # 强制确保所有组件可见
                self.password_input.setVisible(True)
                password_frame.setVisible(True)
                password_title.setVisible(True)
                self.password_label.setVisible(True)
                
                # 设置初始焦点
                self.password_input.setFocus()
            
            def showEvent(self, event):
                """对话框显示事件"""
                super().showEvent(event)
                # 强制确保所有组件可见
                self.password_input.setVisible(True)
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
        test_dialog = FrameStyleDialog()
        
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
        print("💡 测试QFrame样式的输入框是否可以正常使用")
        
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
    test_frame_style() 