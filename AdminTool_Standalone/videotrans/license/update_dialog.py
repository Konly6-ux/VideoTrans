# -*- coding: utf-8 -*-
"""
强制更新对话框模块
实现版本更新检查和强制更新功能
"""

import sys
import webbrowser
from datetime import datetime
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QTextEdit, QProgressBar, QMessageBox, QApplication
)
from PySide6.QtCore import Qt, QTimer, QThread, Signal
from PySide6.QtGui import QFont, QPixmap, QIcon


class UpdateDialog(QDialog):
    """版本更新对话框"""
    
    def __init__(self, update_info, parent=None):
        super().__init__(parent)
        self.update_info = update_info
        self.is_force_update = update_info.get('is_force_update', False)
        
        self.init_ui()
        self.setModal(True)
        
    def init_ui(self):
        """初始化UI界面"""
        self.setWindowTitle("软件更新")
        self.setFixedSize(500, 400)
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint)
        
        # 如果是强制更新，禁用关闭按钮
        if self.is_force_update:
            self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.CustomizeWindowHint)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题区域
        title_layout = QHBoxLayout()
        
        # 更新图标
        icon_label = QLabel()
        icon_label.setText("[REFRESH]")
        icon_label.setStyleSheet("font-size: 32px;")
        title_layout.addWidget(icon_label)
        
        # 标题文本
        title_label = QLabel()
        if self.is_force_update:
            title_label.setText("发现重要更新（必须更新）")
            title_label.setStyleSheet("""
                QLabel {
                    font-size: 18px;
                    font-weight: bold;
                    color: #e74c3c;
                    margin-left: 10px;
                }
            """)
        else:
            title_label.setText("发现新版本")
            title_label.setStyleSheet("""
                QLabel {
                    font-size: 18px;
                    font-weight: bold;
                    color: #2c3e50;
                    margin-left: 10px;
                }
            """)
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        layout.addLayout(title_layout)
        
        # 版本信息
        version_info = QLabel()
        current_version = "1.0"  # 当前版本
        latest_version = self.update_info.get('latest_version', '未知')
        version_info.setText(f"当前版本: {current_version}  →  最新版本: {latest_version}")
        version_info.setStyleSheet("""
            QLabel {
                font-size: 14px;
                color: #34495e;
                background-color: #ecf0f1;
                padding: 10px;
                border-radius: 5px;
            }
        """)
        layout.addWidget(version_info)
        
        # 更新说明
        description_label = QLabel("更新说明:")
        description_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(description_label)
        
        self.description_text = QTextEdit()
        self.description_text.setPlainText(self.update_info.get('update_description', '暂无更新说明'))
        self.description_text.setReadOnly(True)
        self.description_text.setMaximumHeight(120)
        self.description_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                padding: 8px;
                background-color: #f8f9fa;
                font-size: 12px;
                line-height: 1.4;
            }
        """)
        layout.addWidget(self.description_text)
        
        # 强制更新警告
        if self.is_force_update:
            warning_label = QLabel("[WARN] 此更新包含重要安全修复，必须立即更新才能继续使用软件")
            warning_label.setStyleSheet("""
                QLabel {
                    color: #e74c3c;
                    background-color: #fdf2f2;
                    border: 1px solid #f5c6cb;
                    border-radius: 5px;
                    padding: 10px;
                    font-weight: bold;
                }
            """)
            layout.addWidget(warning_label)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        if self.is_force_update:
            # 强制更新只有一个按钮
            self.update_button = QPushButton("立即更新")
            self.update_button.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    padding: 10px 20px;
                    border-radius: 5px;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
                QPushButton:pressed {
                    background-color: #a93226;
                }
            """)
            self.update_button.clicked.connect(self.download_update)
            button_layout.addWidget(self.update_button)
        else:
            # 可选更新有两个按钮
            self.later_button = QPushButton("稍后提醒")
            self.later_button.setStyleSheet("""
                QPushButton {
                    background-color: #95a5a6;
                    color: white;
                    border: none;
                    padding: 10px 20px;
                    border-radius: 5px;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background-color: #7f8c8d;
                }
            """)
            self.later_button.clicked.connect(self.reject)
            button_layout.addWidget(self.later_button)
            
            self.update_button = QPushButton("立即更新")
            self.update_button.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    padding: 10px 20px;
                    border-radius: 5px;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
                QPushButton:pressed {
                    background-color: #21618c;
                }
            """)
            self.update_button.clicked.connect(self.download_update)
            button_layout.addWidget(self.update_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
    def download_update(self):
        """下载更新"""
        download_url = self.update_info.get('download_url', '')
        
        if download_url:
            try:
                # 打开下载链接
                webbrowser.open(download_url)
                
                # 显示下载提示
                msg = QMessageBox(self)
                msg.setWindowTitle("开始下载")
                msg.setText("更新包下载已开始")
                msg.setInformativeText("下载完成后请关闭当前程序，运行新的安装包进行更新。")
                msg.setIcon(QMessageBox.Information)
                msg.exec_()
                
                if self.is_force_update:
                    # 强制更新：下载后退出程序
                    sys.exit(0)
                else:
                    # 可选更新：关闭对话框
                    self.accept()
                    
            except Exception as e:
                QMessageBox.warning(self, "错误", f"无法打开下载链接: {e}")
        else:
            QMessageBox.warning(self, "错误", "下载链接无效")
    
    def closeEvent(self, event):
        """处理关闭事件"""
        if self.is_force_update:
            # 强制更新时不允许关闭
            event.ignore()
            QMessageBox.warning(self, "无法关闭", "必须更新后才能继续使用软件")
        else:
            event.accept()


def show_update_dialog(update_info, parent=None):
    """显示更新对话框"""
    dialog = UpdateDialog(update_info, parent)
    return dialog.exec_()


def show_force_update_dialog(update_info, parent=None):
    """显示强制更新对话框"""
    # 确保is_force_update为True
    update_info['is_force_update'] = True
    dialog = UpdateDialog(update_info, parent)
    return dialog.exec_()


def check_update_manual(parent=None):
    """手动检查更新"""
    try:
        from .license_manager import LicenseManager
        
        license_manager = LicenseManager()
        update_info = license_manager.check_update()
        
        if update_info.get('has_update'):
            return show_update_dialog(update_info, parent)
        else:
            QMessageBox.information(parent, "检查更新", "当前已是最新版本！")
            return False
            
    except Exception as e:
        QMessageBox.warning(parent, "错误", f"检查更新失败: {e}")
        return False


# 测试代码
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 测试可选更新
    update_info = {
        'has_update': True,
        'latest_version': '1.1',
        'download_url': 'https://example.com/videotrans_v1.1.exe',
        'update_description': '新版本更新内容：\n- 修复已知问题\n- 优化用户体验\n- 新增功能模块',
        'is_force_update': False
    }
    
    show_update_dialog(update_info)
    
    # 测试强制更新
    force_update_info = {
        'has_update': True,
        'latest_version': '1.2',
        'download_url': 'https://example.com/videotrans_v1.2.exe',
        'update_description': '重要安全更新：\n- 修复严重安全漏洞\n- 更新加密算法\n- 强化授权验证',
        'is_force_update': True
    }
    
    show_force_update_dialog(force_update_info)
    
    sys.exit(app.exec_())