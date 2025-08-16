#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 增强的自动更新管理器
支持实时下载、自动安装、强制更新等功能
"""

import os
import sys
import json
import requests
import hashlib
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QProgressBar, QTextEdit, QMessageBox, QApplication
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QFont, QPixmap, QIcon


class DownloadThread(QThread):
    """下载线程"""
    progress_updated = Signal(int)  # 进度更新信号
    download_finished = Signal(str)  # 下载完成信号
    download_failed = Signal(str)  # 下载失败信号
    
    def __init__(self, download_url, save_path):
        super().__init__()
        self.download_url = download_url
        self.save_path = save_path
        self.is_cancelled = False
    
    def run(self):
        """执行下载"""
        try:
            response = requests.get(self.download_url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0
            
            with open(self.save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if self.is_cancelled:
                        return
                    
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)
                        
                        if total_size > 0:
                            progress = int((downloaded_size / total_size) * 100)
                            self.progress_updated.emit(progress)
            
            self.download_finished.emit(self.save_path)
            
        except Exception as e:
            self.download_failed.emit(str(e))
    
    def cancel(self):
        """取消下载"""
        self.is_cancelled = True


class EnhancedUpdateDialog(QDialog):
    """增强的更新对话框"""
    
    def __init__(self, update_info, parent=None):
        super().__init__(parent)
        self.update_info = update_info
        self.is_force_update = update_info.get('is_force_update', False)
        self.download_thread = None
        self.downloaded_file = None
        
        self.init_ui()
        self.setModal(True)
        
        # 如果是强制更新，禁用关闭按钮
        if self.is_force_update:
            self.setWindowFlags(Qt.Dialog | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("软件更新")
        self.setFixedSize(500, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_text = "发现新版本" if not self.is_force_update else "强制更新"
        title_label = QLabel(f"[REFRESH] {title_text}")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 版本信息
        version_info = f"当前版本: {self.update_info.get('current_version', '1.0')}\n"
        version_info += f"最新版本: {self.update_info.get('latest_version', '1.1')}"
        version_label = QLabel(version_info)
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setStyleSheet("""
            QLabel {
                background-color: #e8f4fd;
                border: 1px solid #bee5eb;
                border-radius: 5px;
                padding: 10px;
                font-size: 13px;
            }
        """)
        layout.addWidget(version_label)
        
        # 更新说明
        desc_label = QLabel("更新内容:")
        desc_label.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(desc_label)
        
        self.description_text = QTextEdit()
        self.description_text.setPlainText(self.update_info.get('update_description', '暂无更新说明'))
        self.description_text.setReadOnly(True)
        self.description_text.setMaximumHeight(100)
        layout.addWidget(self.description_text)
        
        # 强制更新警告
        if self.is_force_update:
            warning_label = QLabel("[WARN] 此更新包含重要修复，必须立即更新才能继续使用软件")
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
        
        # 下载进度区域
        self.progress_widget = QVBoxLayout()
        
        self.progress_label = QLabel("准备下载...")
        self.progress_label.setVisible(False)
        self.progress_widget.addWidget(self.progress_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                text-align: center;
                font-weight: bold;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                border-radius: 4px;
            }
        """)
        self.progress_widget.addWidget(self.progress_bar)
        
        layout.addLayout(self.progress_widget)
        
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
                    padding: 12px 24px;
                    border-radius: 6px;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
                QPushButton:disabled {
                    background-color: #bdc3c7;
                }
            """)
            self.update_button.clicked.connect(self.start_download)
            button_layout.addWidget(self.update_button)
        else:
            # 可选更新有两个按钮
            self.later_button = QPushButton("稍后提醒")
            self.later_button.setStyleSheet("""
                QPushButton {
                    background-color: #95a5a6;
                    color: white;
                    border: none;
                    padding: 12px 24px;
                    border-radius: 6px;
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
                    padding: 12px 24px;
                    border-radius: 6px;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
                QPushButton:disabled {
                    background-color: #bdc3c7;
                }
            """)
            self.update_button.clicked.connect(self.start_download)
            button_layout.addWidget(self.update_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def start_download(self):
        """开始下载更新"""
        download_url = self.update_info.get('download_url', '')
        
        if not download_url:
            QMessageBox.warning(self, "错误", "下载链接无效")
            return
        
        # 显示进度控件
        self.progress_label.setVisible(True)
        self.progress_bar.setVisible(True)
        self.progress_label.setText("正在下载更新包...")
        
        # 禁用按钮
        self.update_button.setEnabled(False)
        if hasattr(self, 'later_button'):
            self.later_button.setEnabled(False)
        
        # 创建临时文件
        temp_dir = tempfile.gettempdir()
        filename = f"VideoTrans_Update_{self.update_info.get('latest_version', '1.1')}.exe"
        self.download_path = os.path.join(temp_dir, filename)
        
        # 开始下载
        self.download_thread = DownloadThread(download_url, self.download_path)
        self.download_thread.progress_updated.connect(self.update_progress)
        self.download_thread.download_finished.connect(self.download_completed)
        self.download_thread.download_failed.connect(self.download_error)
        self.download_thread.start()
    
    def update_progress(self, progress):
        """更新下载进度"""
        self.progress_bar.setValue(progress)
        self.progress_label.setText(f"正在下载更新包... {progress}%")
    
    def download_completed(self, file_path):
        """下载完成"""
        self.downloaded_file = file_path
        self.progress_label.setText("下载完成！准备安装...")
        
        # 验证文件
        if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
            self.download_error("下载的文件无效")
            return
        
        # 显示安装确认
        msg = QMessageBox(self)
        msg.setWindowTitle("安装更新")
        msg.setText("更新包下载完成")
        msg.setInformativeText("是否立即安装更新？\n\n注意：安装过程中程序将会关闭。")
        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg.setDefaultButton(QMessageBox.Yes)
        msg.button(QMessageBox.Yes).setText("立即安装")
        msg.button(QMessageBox.No).setText("稍后安装")
        
        if msg.exec_() == QMessageBox.Yes:
            self.install_update()
        else:
            if not self.is_force_update:
                self.accept()
            else:
                QMessageBox.information(self, "提示", "强制更新必须立即安装")
                self.install_update()
    
    def download_error(self, error_message):
        """下载失败"""
        self.progress_label.setText(f"下载失败: {error_message}")
        self.progress_bar.setValue(0)
        
        # 重新启用按钮
        self.update_button.setEnabled(True)
        if hasattr(self, 'later_button'):
            self.later_button.setEnabled(True)
        
        QMessageBox.warning(self, "下载失败", f"无法下载更新包:\n{error_message}\n\n请检查网络连接后重试。")
    
    def install_update(self):
        """安装更新"""
        if not self.downloaded_file or not os.path.exists(self.downloaded_file):
            QMessageBox.warning(self, "错误", "安装文件不存在")
            return
        
        try:
            # 创建安装脚本
            script_content = f'''
@echo off
echo 正在安装更新...
timeout /t 2 /nobreak >nul
start "" "{self.downloaded_file}"
exit
'''
            
            script_path = os.path.join(tempfile.gettempdir(), "install_update.bat")
            with open(script_path, 'w', encoding='gbk') as f:
                f.write(script_content)
            
            # 启动安装脚本
            subprocess.Popen([script_path], shell=True)
            
            # 退出当前程序
            QMessageBox.information(self, "安装更新", "更新安装程序已启动，当前程序即将关闭。")
            sys.exit(0)
            
        except Exception as e:
            QMessageBox.warning(self, "安装失败", f"无法启动安装程序:\n{str(e)}")
    
    def closeEvent(self, event):
        """处理关闭事件"""
        if self.is_force_update:
            # 强制更新时不允许关闭
            event.ignore()
            QMessageBox.warning(self, "无法关闭", "必须更新后才能继续使用软件")
        else:
            # 如果正在下载，询问是否取消
            if self.download_thread and self.download_thread.isRunning():
                reply = QMessageBox.question(self, "确认", "正在下载更新，是否取消？")
                if reply == QMessageBox.Yes:
                    self.download_thread.cancel()
                    self.download_thread.wait()
                    event.accept()
                else:
                    event.ignore()
            else:
                event.accept()


class EnhancedUpdateManager:
    """增强的更新管理器"""
    
    def __init__(self, server_url="http://localhost:5000", current_version="1.0"):
        self.server_url = server_url
        self.current_version = current_version
    
    def check_update(self):
        """检查更新"""
        try:
            response = requests.get(
                f"{self.server_url}/api/v1/update/check",
                params={'version': self.current_version},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                result['current_version'] = self.current_version
                return result
            else:
                return {'has_update': False, 'error': '检查更新失败'}
                
        except Exception as e:
            return {'has_update': False, 'error': f'检查更新失败: {str(e)}'}
    
    def show_update_dialog(self, parent=None):
        """显示更新对话框"""
        update_info = self.check_update()
        
        if update_info.get('has_update'):
            dialog = EnhancedUpdateDialog(update_info, parent)
            return dialog.exec_()
        else:
            if update_info.get('error'):
                QMessageBox.warning(parent, "检查更新失败", update_info['error'])
            else:
                QMessageBox.information(parent, "检查更新", "当前已是最新版本！")
            return False
    
    def check_and_enforce_update(self, parent=None):
        """检查并强制更新（用于程序启动时）"""
        update_info = self.check_update()
        
        if update_info.get('has_update') and update_info.get('is_force_update'):
            # 强制更新：显示对话框并阻止程序继续运行
            dialog = EnhancedUpdateDialog(update_info, parent)
            dialog.exec_()
            # 如果到达这里说明用户关闭了对话框，但强制更新应该退出程序
            sys.exit(0)
        elif update_info.get('has_update'):
            # 可选更新：显示提示
            dialog = EnhancedUpdateDialog(update_info, parent)
            return dialog.exec_()
        
        return False


# 测试代码
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 测试更新管理器
    update_manager = EnhancedUpdateManager()
    update_manager.show_update_dialog()
    
    sys.exit(app.exec_())