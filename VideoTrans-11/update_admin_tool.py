#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 更新管理工具
用于管理软件更新包和版本配置
"""

import sys
import os
import json
import requests
from pathlib import Path
from datetime import datetime
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget,
    QLabel, QPushButton, QLineEdit, QTextEdit, QFileDialog, QProgressBar,
    QMessageBox, QTableWidget, QTableWidgetItem, QCheckBox, QGroupBox,
    QFormLayout, QTabWidget, QHeaderView, QComboBox
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont, QIcon


class UploadThread(QThread):
    """上传线程"""
    progress_updated = Signal(int)
    upload_finished = Signal(dict)
    upload_failed = Signal(str)
    
    def __init__(self, server_url, file_path, version, description, is_force_update, admin_token):
        super().__init__()
        self.server_url = server_url
        self.file_path = file_path
        self.version = version
        self.description = description
        self.is_force_update = is_force_update
        self.admin_token = admin_token
    
    def run(self):
        """执行上传"""
        try:
            with open(self.file_path, 'rb') as f:
                files = {'file': f}
                data = {
                    'version': self.version,
                    'update_description': self.description,
                    'is_force_update': str(self.is_force_update).lower(),
                    'admin_token': self.admin_token
                }
                
                response = requests.post(
                    f"{self.server_url}/api/v1/update/upload",
                    files=files,
                    data=data,
                    timeout=300  # 5分钟超时
                )
                
                if response.status_code == 200:
                    self.upload_finished.emit(response.json())
                else:
                    error_msg = response.json().get('error', '上传失败') if response.headers.get('content-type', '').startswith('application/json') else response.text
                    self.upload_failed.emit(error_msg)
                    
        except Exception as e:
            self.upload_failed.emit(str(e))


class UpdateAdminTool(QMainWindow):
    """更新管理工具主窗口"""
    
    def __init__(self):
        super().__init__()
        self.server_url = "https://myklbwnb.icu:8080"  # 更新服务器地址
        self.admin_token = "42068654891"  # 管理员令牌
        self.upload_thread = None
        
        self.init_ui()
        self.load_current_config()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("VideoTrans 更新管理工具")
        self.setGeometry(100, 100, 800, 600)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建选项卡
        tab_widget = QTabWidget()
        
        # 上传更新包选项卡
        upload_tab = self.create_upload_tab()
        tab_widget.addTab(upload_tab, "[PACKAGE] 上传更新包")
        
        # 版本配置选项卡
        config_tab = self.create_config_tab()
        tab_widget.addTab(config_tab, "⚙️ 版本配置")
        
        # 文件管理选项卡
        files_tab = self.create_files_tab()
        tab_widget.addTab(files_tab, "📁 文件管理")
        
        # 主布局
        layout = QVBoxLayout()
        layout.addWidget(tab_widget)
        central_widget.setLayout(layout)
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QTabWidget::pane {
                border: 1px solid #c0c0c0;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #e1e1e1;
                padding: 8px 16px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: white;
                border-bottom: 2px solid #3498db;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
    
    def create_upload_tab(self):
        """创建上传选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # 文件选择组
        file_group = QGroupBox("选择更新包文件")
        file_layout = QFormLayout()
        
        self.file_path_edit = QLineEdit()
        self.file_path_edit.setReadOnly(True)
        self.file_path_edit.setPlaceholderText("请选择更新包文件 (.exe, .msi, .zip)")
        
        browse_button = QPushButton("浏览...")
        browse_button.clicked.connect(self.browse_file)
        
        file_row = QHBoxLayout()
        file_row.addWidget(self.file_path_edit)
        file_row.addWidget(browse_button)
        
        file_layout.addRow("文件路径:", file_row)
        file_group.setLayout(file_layout)
        
        # 版本信息组
        version_group = QGroupBox("版本信息")
        version_layout = QFormLayout()
        
        self.version_edit = QLineEdit()
        self.version_edit.setPlaceholderText("例如: 1.1, 2.0, 1.2.3")
        version_layout.addRow("版本号:", self.version_edit)
        
        self.force_update_checkbox = QCheckBox("强制更新")
        self.force_update_checkbox.setToolTip("勾选后，用户必须更新才能继续使用软件")
        version_layout.addRow("更新类型:", self.force_update_checkbox)
        
        version_group.setLayout(version_layout)
        
        # 更新说明组
        desc_group = QGroupBox("更新说明")
        desc_layout = QVBoxLayout()
        
        self.description_edit = QTextEdit()
        self.description_edit.setPlaceholderText("请输入更新说明...\n例如:\n- 修复已知问题\n- 优化用户体验\n- 新增功能模块")
        self.description_edit.setMaximumHeight(120)
        desc_layout.addWidget(self.description_edit)
        
        desc_group.setLayout(desc_layout)
        
        # 上传进度
        progress_group = QGroupBox("上传进度")
        progress_layout = QVBoxLayout()
        
        self.progress_label = QLabel("准备上传...")
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        
        progress_layout.addWidget(self.progress_label)
        progress_layout.addWidget(self.progress_bar)
        progress_group.setLayout(progress_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.upload_button = QPushButton("[START] 开始上传")
        self.upload_button.setStyleSheet("""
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
            QPushButton:disabled {
                background-color: #bdc3c7;
            }
        """)
        self.upload_button.clicked.connect(self.start_upload)
        
        button_layout.addWidget(self.upload_button)
        
        # 添加到主布局
        layout.addWidget(file_group)
        layout.addWidget(version_group)
        layout.addWidget(desc_group)
        layout.addWidget(progress_group)
        layout.addLayout(button_layout)
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def create_config_tab(self):
        """创建配置选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # 当前配置组
        current_group = QGroupBox("当前版本配置")
        current_layout = QFormLayout()
        
        self.current_version_label = QLabel("加载中...")
        self.current_force_label = QLabel("加载中...")
        self.current_release_label = QLabel("加载中...")
        
        current_layout.addRow("最新版本:", self.current_version_label)
        current_layout.addRow("强制更新:", self.current_force_label)
        current_layout.addRow("发布时间:", self.current_release_label)
        
        current_group.setLayout(current_layout)
        
        # 配置修改组
        modify_group = QGroupBox("修改配置")
        modify_layout = QFormLayout()
        
        self.config_version_edit = QLineEdit()
        self.config_force_checkbox = QCheckBox("启用强制更新")
        self.config_description_edit = QTextEdit()
        self.config_description_edit.setMaximumHeight(100)
        self.config_url_edit = QLineEdit()
        self.config_url_edit.setPlaceholderText("留空使用默认下载地址")
        
        modify_layout.addRow("版本号:", self.config_version_edit)
        modify_layout.addRow("强制更新:", self.config_force_checkbox)
        modify_layout.addRow("更新说明:", self.config_description_edit)
        modify_layout.addRow("下载地址:", self.config_url_edit)
        
        modify_group.setLayout(modify_layout)
        
        # 按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        refresh_button = QPushButton("[REFRESH] 刷新配置")
        refresh_button.clicked.connect(self.load_current_config)
        
        save_button = QPushButton("💾 保存配置")
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        save_button.clicked.connect(self.save_config)
        
        button_layout.addWidget(refresh_button)
        button_layout.addWidget(save_button)
        
        # 添加到主布局
        layout.addWidget(current_group)
        layout.addWidget(modify_group)
        layout.addLayout(button_layout)
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def create_files_tab(self):
        """创建文件管理选项卡"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # 文件列表
        self.files_table = QTableWidget()
        self.files_table.setColumnCount(4)
        self.files_table.setHorizontalHeaderLabels(["文件名", "大小", "修改时间", "操作"])
        
        # 设置表格属性
        header = self.files_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        refresh_files_button = QPushButton("[REFRESH] 刷新文件列表")
        refresh_files_button.clicked.connect(self.load_files_list)
        
        button_layout.addWidget(refresh_files_button)
        button_layout.addStretch()
        
        # 添加到主布局
        layout.addLayout(button_layout)
        layout.addWidget(self.files_table)
        
        widget.setLayout(layout)
        return widget
    
    def browse_file(self):
        """浏览文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择更新包文件",
            "",
            "可执行文件 (*.exe);;安装包 (*.msi);;压缩包 (*.zip);;所有文件 (*.*)"
        )
        
        if file_path:
            self.file_path_edit.setText(file_path)
            
            # 自动填充版本号（从文件名推测）
            filename = Path(file_path).stem
            if 'v' in filename.lower():
                try:
                    version_part = filename.lower().split('v')[1].split('_')[0].split('-')[0]
                    if version_part:
                        self.version_edit.setText(version_part)
                except:
                    pass
    
    def start_upload(self):
        """开始上传"""
        file_path = self.file_path_edit.text().strip()
        version = self.version_edit.text().strip()
        description = self.description_edit.toPlainText().strip()
        is_force_update = self.force_update_checkbox.isChecked()
        
        # 验证输入
        if not file_path:
            QMessageBox.warning(self, "错误", "请选择更新包文件")
            return
        
        if not os.path.exists(file_path):
            QMessageBox.warning(self, "错误", "选择的文件不存在")
            return
        
        if not version:
            QMessageBox.warning(self, "错误", "请输入版本号")
            return
        
        if not description:
            QMessageBox.warning(self, "错误", "请输入更新说明")
            return
        
        # 确认上传
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
        reply = QMessageBox.question(
            self,
            "确认上传",
            f"确认上传以下更新包？\n\n"
            f"文件: {Path(file_path).name}\n"
            f"大小: {file_size:.1f} MB\n"
            f"版本: {version}\n"
            f"强制更新: {'是' if is_force_update else '否'}\n\n"
            f"上传可能需要几分钟时间。"
        )
        
        if reply != QMessageBox.Yes:
            return
        
        # 开始上传
        self.upload_button.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.progress_label.setText("正在上传...")
        
        self.upload_thread = UploadThread(
            self.server_url, file_path, version, description, is_force_update, self.admin_token
        )
        self.upload_thread.upload_finished.connect(self.upload_finished)
        self.upload_thread.upload_failed.connect(self.upload_failed)
        self.upload_thread.start()
    
    def upload_finished(self, result):
        """上传完成"""
        self.upload_button.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.progress_label.setText("上传完成！")
        
        QMessageBox.information(
            self,
            "上传成功",
            f"更新包上传成功！\n\n"
            f"版本: {result.get('version')}\n"
            f"文件: {result.get('filename')}\n"
            f"大小: {result.get('file_size', 0) / (1024*1024):.1f} MB"
        )
        
        # 清空表单
        self.file_path_edit.clear()
        self.version_edit.clear()
        self.description_edit.clear()
        self.force_update_checkbox.setChecked(False)
        
        # 刷新配置
        self.load_current_config()
        self.load_files_list()
    
    def upload_failed(self, error):
        """上传失败"""
        self.upload_button.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.progress_label.setText("上传失败")
        
        QMessageBox.warning(self, "上传失败", f"上传更新包失败:\n{error}")
    
    def load_current_config(self):
        """加载当前配置"""
        try:
            response = requests.get(
                f"{self.server_url}/api/v1/update/config",
                params={'admin_token': self.admin_token},
                timeout=10
            )
            
            if response.status_code == 200:
                config = response.json()
                
                self.current_version_label.setText(config.get('latest_version', 'N/A'))
                self.current_force_label.setText('是' if config.get('is_force_update') else '否')
                
                release_date = config.get('release_date', '')
                if release_date:
                    try:
                        dt = datetime.fromisoformat(release_date.replace('Z', '+00:00'))
                        self.current_release_label.setText(dt.strftime('%Y-%m-%d %H:%M:%S'))
                    except:
                        self.current_release_label.setText(release_date)
                else:
                    self.current_release_label.setText('N/A')
                
                # 填充修改表单
                self.config_version_edit.setText(config.get('latest_version', ''))
                self.config_force_checkbox.setChecked(config.get('is_force_update', False))
                self.config_description_edit.setPlainText(config.get('update_description', ''))
                self.config_url_edit.setText(config.get('download_url', ''))
                
            else:
                self.current_version_label.setText("加载失败")
                self.current_force_label.setText("加载失败")
                self.current_release_label.setText("加载失败")
                
        except Exception as e:
            QMessageBox.warning(self, "错误", f"加载配置失败:\n{e}")
    
    def save_config(self):
        """保存配置"""
        try:
            data = {
                'latest_version': self.config_version_edit.text().strip(),
                'is_force_update': self.config_force_checkbox.isChecked(),
                'update_description': self.config_description_edit.toPlainText().strip(),
                'download_url': self.config_url_edit.text().strip(),
                'admin_token': self.admin_token
            }
            
            response = requests.post(
                f"{self.server_url}/api/v1/update/config",
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                QMessageBox.information(self, "成功", "配置保存成功！")
                self.load_current_config()
            else:
                error_msg = response.json().get('error', '保存失败') if response.headers.get('content-type', '').startswith('application/json') else response.text
                QMessageBox.warning(self, "保存失败", error_msg)
                
        except Exception as e:
            QMessageBox.warning(self, "错误", f"保存配置失败:\n{e}")
    
    def load_files_list(self):
        """加载文件列表"""
        try:
            response = requests.get(
                f"{self.server_url}/api/v1/update/files",
                params={'admin_token': self.admin_token},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                files = data.get('files', [])
                
                self.files_table.setRowCount(len(files))
                
                for i, file_info in enumerate(files):
                    # 文件名
                    self.files_table.setItem(i, 0, QTableWidgetItem(file_info.get('filename', '')))
                    
                    # 大小
                    size_mb = file_info.get('size', 0) / (1024 * 1024)
                    self.files_table.setItem(i, 1, QTableWidgetItem(f"{size_mb:.1f} MB"))
                    
                    # 修改时间
                    modified = file_info.get('modified', '')
                    if modified:
                        try:
                            dt = datetime.fromisoformat(modified)
                            modified_str = dt.strftime('%Y-%m-%d %H:%M')
                        except:
                            modified_str = modified
                    else:
                        modified_str = 'N/A'
                    self.files_table.setItem(i, 2, QTableWidgetItem(modified_str))
                    
                    # 操作按钮
                    delete_button = QPushButton("🗑️ 删除")
                    delete_button.setStyleSheet("""
                        QPushButton {
                            background-color: #e74c3c;
                            color: white;
                            border: none;
                            padding: 5px 10px;
                            border-radius: 3px;
                        }
                        QPushButton:hover {
                            background-color: #c0392b;
                        }
                    """)
                    filename = file_info.get('filename', '')
                    delete_button.clicked.connect(lambda checked, f=filename: self.delete_file(f))
                    self.files_table.setCellWidget(i, 3, delete_button)
                    
            else:
                QMessageBox.warning(self, "错误", "加载文件列表失败")
                
        except Exception as e:
            QMessageBox.warning(self, "错误", f"加载文件列表失败:\n{e}")
    
    def delete_file(self, filename):
        """删除文件"""
        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确认删除文件 {filename}？\n\n此操作不可撤销。"
        )
        
        if reply != QMessageBox.Yes:
            return
        
        try:
            response = requests.delete(
                f"{self.server_url}/api/v1/update/delete/{filename}",
                params={'admin_token': self.admin_token},
                timeout=10
            )
            
            if response.status_code == 200:
                QMessageBox.information(self, "成功", "文件删除成功！")
                self.load_files_list()
            else:
                error_msg = response.json().get('error', '删除失败') if response.headers.get('content-type', '').startswith('application/json') else response.text
                QMessageBox.warning(self, "删除失败", error_msg)
                
        except Exception as e:
            QMessageBox.warning(self, "错误", f"删除文件失败:\n{e}")


def main():
    """主函数"""
    app = QApplication(sys.argv)
    app.setApplicationName("VideoTrans 更新管理工具")
    
    window = UpdateAdminTool()
    window.show()
    
    # 初始加载
    window.load_files_list()
    
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())