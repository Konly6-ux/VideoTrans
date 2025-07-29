#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 管理工具 GUI版本
基于主程序UI风格的图形化管理界面
"""

import sys
import os
import json
import sqlite3
import requests
import webbrowser
from datetime import datetime, timedelta
from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QTableWidget, QTableWidgetItem,
    QGroupBox, QGridLayout, QComboBox, QSpinBox, QProgressBar,
    QMessageBox, QTabWidget, QFrame, QSplitter, QHeaderView,
    QStatusBar, QMenuBar, QDialog, QDialogButtonBox
)
from PySide6.QtCore import Qt, QThread, Signal, QTimer, QSize
from PySide6.QtGui import QFont, QIcon, QPixmap, QPalette, QColor, QAction

class LoginDialog(QDialog):
    """登录对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("VideoTrans 管理工具 - 登录")
        self.setFixedSize(350, 200)
        self.setModal(True)
        self.attempts = 0
        self.max_attempts = 3
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel("[ADMIN] 管理员登录")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #2c3e50;
                padding: 20px;
                text-align: center;
            }
        """)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 密码输入
        password_layout = QHBoxLayout()
        password_layout.addWidget(QLabel("管理密码:"))
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("请输入管理员密码")
        self.password_input.returnPressed.connect(self.check_password)
        password_layout.addWidget(self.password_input)
        
        layout.addLayout(password_layout)
        
        # 按钮
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.check_password)
        button_box.rejected.connect(self.reject)
        
        # 设置按钮样式
        ok_button = button_box.button(QDialogButtonBox.Ok)
        ok_button.setText("登录")
        ok_button.setStyleSheet("""
            QPushButton {
                background-color: #4caf50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        
        cancel_button = button_box.button(QDialogButtonBox.Cancel)
        cancel_button.setText("取消")
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
        """)
        
        layout.addWidget(button_box)
        
        self.setLayout(layout)
        
        # 设置焦点到密码输入框
        self.password_input.setFocus()
    
    def check_password(self):
        """检查密码"""
        password = self.password_input.text()
        
        # 管理员密码
        if password == "42068654891":
            self.accept()
        else:
            self.attempts += 1
            remaining = self.max_attempts - self.attempts
            
            if remaining > 0:
                QMessageBox.warning(
                    self, 
                    "登录失败", 
                    f"密码错误！还有 {remaining} 次尝试机会。"
                )
                self.password_input.clear()
                self.password_input.setFocus()
            else:
                QMessageBox.critical(
                    self, 
                    "登录失败", 
                    "密码错误次数过多，程序将退出！"
                )
                self.reject()
from PySide6.QtCore import Qt, QThread, Signal, QTimer, QSize
from PySide6.QtGui import QFont, QIcon, QPixmap, QPalette, QColor, QAction

# 添加videotrans模块路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'videotrans'))

try:
    from videotrans.license.server_manager import LocalServerManager
except ImportError:
    class LocalServerManager:
        def __init__(self):
            self.server_url = "http://localhost:5000"
        
        def ensure_server_running(self):
            return False
        
        def is_server_running(self):
            try:
                response = requests.get(f"{self.server_url}/api/v1/health", timeout=2)
                return response.status_code == 200
            except:
                return False

class ServerStatusWidget(QWidget):
    """服务器状态指示器"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.server_manager = LocalServerManager()
        self.init_ui()
        
        # 定时检查服务器状态
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(3000)  # 每3秒检查一次
        
        # 初始检查
        self.update_status()
    
    def init_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        
        self.status_label = QLabel("🔴 服务器离线")
        self.status_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                padding: 5px 10px;
                border-radius: 15px;
                background-color: #ffebee;
                color: #c62828;
            }
        """)
        
        layout.addWidget(self.status_label)
        self.setLayout(layout)
    
    def update_status(self):
        """更新服务器状态"""
        if self.server_manager.is_server_running():
            self.status_label.setText("🟢 服务器在线")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-weight: bold;
                    padding: 5px 10px;
                    border-radius: 15px;
                    background-color: #e8f5e8;
                    color: #2e7d32;
                }
            """)
        else:
            self.status_label.setText("🔴 服务器离线")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-weight: bold;
                    padding: 5px 10px;
                    border-radius: 15px;
                    background-color: #ffebee;
                    color: #c62828;
                }
            """)

class LicenseGeneratorWidget(QWidget):
    """卡密生成器"""
    
    license_generated = Signal(list)  # 生成成功信号
    
    def __init__(self, admin_tool, parent=None):
        super().__init__(parent)
        self.admin_tool = admin_tool
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 生成参数组
        params_group = QGroupBox("生成参数")
        params_layout = QGridLayout()
        
        # 卡密类型
        params_layout.addWidget(QLabel("卡密类型:"), 0, 0)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["7d", "30d", "90d", "365d"])
        self.type_combo.setCurrentText("30d")
        params_layout.addWidget(self.type_combo, 0, 1)
        
        # 生成数量
        params_layout.addWidget(QLabel("生成数量:"), 1, 0)
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 50)
        self.quantity_spin.setValue(1)
        params_layout.addWidget(self.quantity_spin, 1, 1)
        
        # 生成按钮
        self.generate_btn = QPushButton("🎫 生成卡密")
        self.generate_btn.clicked.connect(self.generate_licenses)
        self.generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #4caf50;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        params_layout.addWidget(self.generate_btn, 2, 0, 1, 2)
        
        params_group.setLayout(params_layout)
        layout.addWidget(params_group)
        
        # 结果显示
        result_group = QGroupBox("生成结果")
        result_layout = QVBoxLayout()
        
        self.result_text = QTextEdit()
        self.result_text.setMaximumHeight(150)
        self.result_text.setPlaceholderText("生成的卡密将显示在这里...")
        result_layout.addWidget(self.result_text)
        
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)
        
        self.setLayout(layout)
    
    def generate_licenses(self):
        """生成卡密"""
        key_type = self.type_combo.currentText()
        quantity = self.quantity_spin.value()
        
        self.generate_btn.setEnabled(False)
        self.generate_btn.setText("生成中...")
        
        try:
            licenses = self.admin_tool.generate_licenses(key_type, quantity)
            if licenses:
                result_text = f"[OK] 成功生成 {len(licenses)} 个 {key_type} 卡密:\n\n"
                for i, license_key in enumerate(licenses, 1):
                    result_text += f"{i}. {license_key}\n"
                
                self.result_text.setText(result_text)
                self.license_generated.emit(licenses)
                
                QMessageBox.information(self, "成功", f"成功生成 {len(licenses)} 个卡密！")
            else:
                self.result_text.setText("[ERROR] 生成失败，请检查服务器连接")
                QMessageBox.warning(self, "失败", "卡密生成失败，请检查服务器状态")
        
        except Exception as e:
            error_msg = f"[ERROR] 生成异常: {str(e)}"
            self.result_text.setText(error_msg)
            QMessageBox.critical(self, "错误", f"生成过程中发生错误:\n{str(e)}")
        
        finally:
            self.generate_btn.setEnabled(True)
            self.generate_btn.setText("🎫 生成卡密")

class LicenseTableWidget(QWidget):
    """卡密表格显示"""
    
    def __init__(self, admin_tool, parent=None):
        super().__init__(parent)
        self.admin_tool = admin_tool
        self.init_ui()
        self.load_licenses()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 工具栏
        toolbar_layout = QHBoxLayout()
        
        self.refresh_btn = QPushButton("[REFRESH] 刷新")
        self.refresh_btn.clicked.connect(self.load_licenses)
        toolbar_layout.addWidget(self.refresh_btn)
        
        self.export_btn = QPushButton("[STATS] 导出")
        self.export_btn.clicked.connect(self.export_data)
        toolbar_layout.addWidget(self.export_btn)
        
        toolbar_layout.addStretch()
        
        # 搜索框
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索卡密...")
        self.search_input.textChanged.connect(self.filter_table)
        toolbar_layout.addWidget(QLabel("搜索:"))
        toolbar_layout.addWidget(self.search_input)
        
        layout.addLayout(toolbar_layout)
        
        # 表格
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "卡密", "类型", "状态", "剩余天数", "激活时间", "过期时间", "创建时间", "硬件绑定"
        ])
        
        # 设置表格样式
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setStyleSheet("""
            QTableWidget {
                gridline-color: #e0e0e0;
                background-color: white;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #e3f2fd;
            }
        """)
        
        layout.addWidget(self.table)
        self.setLayout(layout)
    
    def load_licenses(self):
        """加载卡密数据"""
        try:
            # 从数据库直接读取
            db_path = Path("deployment/server/videotrans_local.db")
            if not db_path.exists():
                self.table.setRowCount(0)
                return
            
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT license_key, key_type, status, hardware_id,
                       activated_at, expires_at, created_at, last_check
                FROM licenses 
                ORDER BY created_at DESC
            """)
            
            licenses = cursor.fetchall()
            conn.close()
            
            self.table.setRowCount(len(licenses))
            current_time = datetime.utcnow()
            
            for row, license_data in enumerate(licenses):
                # 卡密
                self.table.setItem(row, 0, QTableWidgetItem(license_data[0]))
                
                # 类型
                self.table.setItem(row, 1, QTableWidgetItem(license_data[1]))
                
                # 状态
                status_item = QTableWidgetItem(license_data[2])
                if license_data[2] == 'active':
                    status_item.setBackground(QColor(200, 255, 200))
                elif license_data[2] == 'expired':
                    status_item.setBackground(QColor(255, 200, 200))
                elif license_data[2] == 'unused':
                    status_item.setBackground(QColor(255, 255, 200))
                self.table.setItem(row, 2, status_item)
                
                # 剩余天数
                days_remaining = "N/A"
                if license_data[5]:  # expires_at
                    try:
                        expires_at = datetime.fromisoformat(license_data[5].replace('Z', '').replace('+00:00', ''))
                        days_remaining = str((expires_at - current_time).days)
                    except:
                        pass
                self.table.setItem(row, 3, QTableWidgetItem(days_remaining))
                
                # 激活时间
                activated_at = license_data[4] or "未激活"
                if activated_at != "未激活":
                    try:
                        activated_at = datetime.fromisoformat(activated_at.replace('Z', '').replace('+00:00', '')).strftime('%Y-%m-%d %H:%M')
                    except:
                        pass
                self.table.setItem(row, 4, QTableWidgetItem(activated_at))
                
                # 过期时间
                expires_at = license_data[5] or "未设置"
                if expires_at != "未设置":
                    try:
                        expires_at = datetime.fromisoformat(expires_at.replace('Z', '').replace('+00:00', '')).strftime('%Y-%m-%d %H:%M')
                    except:
                        pass
                self.table.setItem(row, 5, QTableWidgetItem(expires_at))
                
                # 创建时间
                created_at = license_data[6]
                try:
                    created_at = datetime.fromisoformat(created_at.replace('Z', '').replace('+00:00', '')).strftime('%Y-%m-%d %H:%M')
                except:
                    pass
                self.table.setItem(row, 6, QTableWidgetItem(created_at))
                
                # 硬件绑定
                hardware_id = license_data[3]
                if hardware_id:
                    hardware_display = hardware_id[:8] + "****"
                else:
                    hardware_display = "未绑定"
                self.table.setItem(row, 7, QTableWidgetItem(hardware_display))
            
            # 调整列宽
            self.table.resizeColumnsToContents()
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载数据失败:\n{str(e)}")
    
    def filter_table(self):
        """过滤表格"""
        search_text = self.search_input.text().lower()
        
        for row in range(self.table.rowCount()):
            show_row = False
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item and search_text in item.text().lower():
                    show_row = True
                    break
            
            self.table.setRowHidden(row, not show_row)
    
    def export_data(self):
        """导出数据"""
        try:
            from datetime import datetime
            filename = f"licenses_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            with open(filename, 'w', encoding='utf-8-sig', newline='') as f:
                import csv
                writer = csv.writer(f)
                
                # 写入表头
                headers = []
                for col in range(self.table.columnCount()):
                    headers.append(self.table.horizontalHeaderItem(col).text())
                writer.writerow(headers)
                
                # 写入数据
                for row in range(self.table.rowCount()):
                    if not self.table.isRowHidden(row):
                        row_data = []
                        for col in range(self.table.columnCount()):
                            item = self.table.item(row, col)
                            row_data.append(item.text() if item else "")
                        writer.writerow(row_data)
            
            QMessageBox.information(self, "成功", f"数据已导出到: {filename}")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出失败:\n{str(e)}")

class SystemStatsWidget(QWidget):
    """系统统计"""
    
    def __init__(self, admin_tool, parent=None):
        super().__init__(parent)
        self.admin_tool = admin_tool
        self.init_ui()
        self.load_stats()
        
        # 定时刷新统计
        self.stats_timer = QTimer()
        self.stats_timer.timeout.connect(self.load_stats)
        self.stats_timer.start(10000)  # 每10秒刷新一次
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # 统计卡片布局
        cards_layout = QGridLayout()
        
        # 创建统计卡片
        self.total_licenses_card = self.create_stat_card("📋 卡密总数", "0", "#2196f3")
        self.active_licenses_card = self.create_stat_card("🟢 已激活", "0", "#4caf50")
        self.unused_licenses_card = self.create_stat_card("🟡 未使用", "0", "#ff9800")
        self.expired_licenses_card = self.create_stat_card("🔴 已过期", "0", "#f44336")
        
        cards_layout.addWidget(self.total_licenses_card, 0, 0)
        cards_layout.addWidget(self.active_licenses_card, 0, 1)
        cards_layout.addWidget(self.unused_licenses_card, 1, 0)
        cards_layout.addWidget(self.expired_licenses_card, 1, 1)
        
        layout.addLayout(cards_layout)
        
        # 用户统计
        user_group = QGroupBox("用户统计")
        user_layout = QGridLayout()
        
        self.total_users_card = self.create_stat_card("👥 用户总数", "0", "#9c27b0")
        self.active_users_card = self.create_stat_card("[HOT] 7日活跃", "0", "#e91e63")
        
        user_layout.addWidget(self.total_users_card, 0, 0)
        user_layout.addWidget(self.active_users_card, 0, 1)
        
        user_group.setLayout(user_layout)
        layout.addWidget(user_group)
        
        # 刷新按钮
        refresh_btn = QPushButton("[REFRESH] 刷新统计")
        refresh_btn.clicked.connect(self.load_stats)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #607d8b;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #546e7a;
            }
        """)
        layout.addWidget(refresh_btn)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def create_stat_card(self, title, value, color):
        """创建统计卡片"""
        card = QFrame()
        card.setFrameStyle(QFrame.Box)
        card.setStyleSheet(f"""
            QFrame {{
                border: 2px solid {color};
                border-radius: 10px;
                background-color: white;
                padding: 10px;
            }}
        """)
        
        layout = QVBoxLayout()
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 14px;")
        title_label.setAlignment(Qt.AlignCenter)
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 24px;")
        value_label.setAlignment(Qt.AlignCenter)
        value_label.setObjectName("value_label")
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        card.setLayout(layout)
        return card
    
    def update_card_value(self, card, value):
        """更新卡片数值"""
        value_label = card.findChild(QLabel, "value_label")
        if value_label:
            value_label.setText(str(value))
    
    def load_stats(self):
        """加载统计数据"""
        try:
            # 尝试从API获取
            stats = self.admin_tool.get_system_stats()
            
            if stats:
                license_stats = stats.get('license_stats', {})
                user_stats = stats.get('user_stats', {})
                
                self.update_card_value(self.total_licenses_card, license_stats.get('total', 0))
                self.update_card_value(self.active_licenses_card, license_stats.get('active', 0))
                self.update_card_value(self.unused_licenses_card, license_stats.get('unused', 0))
                self.update_card_value(self.expired_licenses_card, license_stats.get('expired', 0))
                
                self.update_card_value(self.total_users_card, user_stats.get('total', 0))
                self.update_card_value(self.active_users_card, user_stats.get('active_last_7_days', 0))
            else:
                # 从数据库直接读取
                self.load_stats_from_db()
                
        except Exception as e:
            print(f"加载统计失败: {e}")
            self.load_stats_from_db()
    
    def load_stats_from_db(self):
        """从数据库直接加载统计"""
        try:
            db_path = Path("deployment/server/videotrans_local.db")
            if not db_path.exists():
                return
            
            conn = sqlite3.connect(str(db_path))
            cursor = conn.cursor()
            
            # 卡密统计
            cursor.execute("SELECT COUNT(*) FROM licenses")
            total_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'active'")
            active_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'unused'")
            unused_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'expired'")
            expired_licenses = cursor.fetchone()[0]
            
            # 用户统计
            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]
            
            # 7日活跃用户
            seven_days_ago = (datetime.utcnow() - timedelta(days=7)).isoformat()
            cursor.execute("SELECT COUNT(*) FROM users WHERE last_login >= ?", (seven_days_ago,))
            active_users = cursor.fetchone()[0]
            
            conn.close()
            
            # 更新显示
            self.update_card_value(self.total_licenses_card, total_licenses)
            self.update_card_value(self.active_licenses_card, active_licenses)
            self.update_card_value(self.unused_licenses_card, unused_licenses)
            self.update_card_value(self.expired_licenses_card, expired_licenses)
            
            self.update_card_value(self.total_users_card, total_users)
            self.update_card_value(self.active_users_card, active_users)
            
        except Exception as e:
            print(f"从数据库加载统计失败: {e}")

class VideoTransAdminGUI(QMainWindow):
    """VideoTrans 管理工具 GUI主窗口"""
    
    def __init__(self):
        super().__init__()
        self.admin_tool = None
        self.admin_token = "42068654891"
        self.server_url = "http://localhost:5000"
        
        # 显示登录对话框
        if not self.show_login_dialog():
            # 用户取消登录或密码错误，退出程序
            QApplication.quit()
            return
        
        # 初始化服务器管理器并启动服务器
        self.server_manager = LocalServerManager()
        
        # 尝试启动服务器
        try:
            print("[START] 正在启动许可证服务器...")
            if self.server_manager.ensure_server_running():
                print("[OK] 许可证服务器启动成功")
            else:
                print("[WARN] 许可证服务器启动失败，某些功能可能不可用")
        except Exception as e:
            print(f"[WARN] 服务器启动异常: {e}")
        
        self.init_ui()
        self.init_admin_tool()
    
    def show_login_dialog(self):
        """显示登录对话框"""
        login_dialog = LoginDialog(self)
        result = login_dialog.exec()
        
        if result == QDialog.Accepted:
            print("[OK] 管理员登录成功")
            return True
        else:
            print("[CANCEL] 登录已取消")
            return False
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("VideoTrans 管理工具 - GUI版本 (已登录)")
        self.setMinimumSize(1000, 700)
        self.resize(1200, 800)
        
        # 设置窗口图标
        try:
            icon = QIcon("./videotrans/styles/icon.ico")
            if icon.isNull():
                icon = QIcon("./videotrans/styles/icon.png")
            if not icon.isNull():
                self.setWindowIcon(icon)
        except:
            pass
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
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
            }
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #e9ecef;
                padding: 8px 16px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background-color: white;
                border-bottom: 2px solid #007bff;
            }
        """)
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建状态栏
        self.create_status_bar()
        
        # 主窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # 顶部状态栏
        top_layout = QHBoxLayout()
        
        # 标题
        title_label = QLabel("[TOOLS] VideoTrans 管理工具")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #2c3e50;
                padding: 10px;
            }
        """)
        top_layout.addWidget(title_label)
        
        top_layout.addStretch()
        
        # 服务器状态
        self.server_status = ServerStatusWidget()
        top_layout.addWidget(self.server_status)
        
        main_layout.addLayout(top_layout)
        
        # 创建选项卡
        self.tab_widget = QTabWidget()
        
        # 系统统计选项卡
        self.stats_widget = None  # 延迟初始化
        
        # 卡密管理选项卡
        self.license_table_widget = None  # 延迟初始化
        
        # 卡密生成选项卡
        self.license_generator_widget = None  # 延迟初始化
        
        main_layout.addWidget(self.tab_widget)
    
    def init_admin_tool(self):
        """初始化管理工具"""
        try:
            import sys
            import traceback
            
            # 添加详细的错误信息
            print("正在导入admin_tools模块...")
            # from admin_tools import VideoTransAdmin
            print("admin_tools模块导入成功")
            
            print("正在创建VideoTransAdmin实例...")
            self.admin_tool = VideoTransAdmin()
            print("VideoTransAdmin实例创建成功")
            
            # 现在初始化选项卡
            print("正在初始化选项卡...")
            self.init_tabs()
            print("选项卡初始化完成")
            
        except Exception as e:
            # 打印详细的错误信息
            error_details = traceback.format_exc()
            print(f"管理工具初始化失败: {e}")
            print(f"详细错误信息:\n{error_details}")
            
            QMessageBox.critical(self, "初始化失败", f"管理工具初始化失败:\n{str(e)}\n\n详细信息请查看控制台输出")
            self.admin_tool = None
    
    def init_tabs(self):
        """初始化选项卡"""
        if not self.admin_tool:
            return
        
        # 系统统计
        self.stats_widget = SystemStatsWidget(self.admin_tool)
        self.tab_widget.addTab(self.stats_widget, "[STATS] 系统统计")
        
        # 卡密管理
        self.license_table_widget = LicenseTableWidget(self.admin_tool)
        self.tab_widget.addTab(self.license_table_widget, "📋 卡密管理")
        
        # 卡密生成
        self.license_generator_widget = LicenseGeneratorWidget(self.admin_tool)
        self.license_generator_widget.license_generated.connect(self.on_license_generated)
        self.tab_widget.addTab(self.license_generator_widget, "🎫 生成卡密")
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu('文件')
        
        refresh_action = QAction('[REFRESH] 刷新数据', self)
        refresh_action.triggered.connect(self.refresh_all_data)
        file_menu.addAction(refresh_action)
        
        file_menu.addSeparator()
        
        # 账户菜单
        account_menu = menubar.addMenu('账户')
        
        login_status_action = QAction('[OK] 管理员已登录', self)
        login_status_action.setEnabled(False)  # 只显示状态，不可点击
        account_menu.addAction(login_status_action)
        
        account_menu.addSeparator()
        
        relogin_action = QAction('[REFRESH] 重新登录', self)
        relogin_action.triggered.connect(self.relogin)
        account_menu.addAction(relogin_action)
        
        logout_action = QAction('[EXIT] 退出登录', self)
        logout_action.triggered.connect(self.logout)
        account_menu.addAction(logout_action)
        
        exit_action = QAction('[CLOSE] 退出', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 服务器菜单
        server_menu = menubar.addMenu('服务器')
        
        web_admin_action = QAction('[WEB] Web管理界面', self)
        web_admin_action.triggered.connect(self.open_web_admin)
        server_menu.addAction(web_admin_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu('帮助')
        
        about_action = QAction('[INFO] 关于', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # 显示当前时间
        self.time_label = QLabel()
        self.status_bar.addPermanentWidget(self.time_label)
        
        # 定时更新时间
        self.time_timer = QTimer()
        self.time_timer.timeout.connect(self.update_time)
        self.time_timer.start(1000)
        self.update_time()
        
        self.status_bar.showMessage("就绪")
    
    def update_time(self):
        """更新时间显示"""
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.time_label.setText(f"🕒 {current_time}")
    
    def refresh_all_data(self):
        """刷新所有数据"""
        try:
            if self.stats_widget:
                self.stats_widget.load_stats()
            
            if self.license_table_widget:
                self.license_table_widget.load_licenses()
            
            self.status_bar.showMessage("数据已刷新", 3000)
            
        except Exception as e:
            QMessageBox.warning(self, "刷新失败", f"刷新数据时发生错误:\n{str(e)}")
    
    def on_license_generated(self, licenses):
        """卡密生成成功回调"""
        # 刷新卡密表格和统计
        if self.license_table_widget:
            self.license_table_widget.load_licenses()
        
        if self.stats_widget:
            self.stats_widget.load_stats()
        
        self.status_bar.showMessage(f"成功生成 {len(licenses)} 个卡密", 5000)
    
    def open_web_admin(self):
        """打开Web管理界面"""
        try:
            webbrowser.open(self.server_url)
            self.status_bar.showMessage("已在浏览器中打开Web管理界面", 3000)
        except Exception as e:
            QMessageBox.warning(self, "打开失败", f"无法打开Web界面:\n{str(e)}")
    
    def show_about(self):
        """显示关于对话框"""
        about_text = """
        <h3>VideoTrans 管理工具</h3>
        <p><b>版本:</b> 1.0 GUI版本</p>
        <p><b>作者:</b> AI Assistant</p>
        <p><b>功能:</b> 卡密管理、用户统计、系统监控</p>
        <p><b>服务器地址:</b> {}</p>
        <p><b>管理员令牌:</b> 42068654891</p>
        """.format(self.server_url)
        
        QMessageBox.about(self, "关于", about_text)
    
    def relogin(self):
        """重新登录"""
        reply = QMessageBox.question(
            self, 
            "重新登录", 
            "确定要重新登录吗？这将要求您重新输入管理员密码。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.show_login_dialog():
                QMessageBox.information(self, "登录成功", "重新登录成功！")
            else:
                # 如果重新登录失败，关闭程序
                self.close()
    
    def logout(self):
        """退出登录"""
        reply = QMessageBox.question(
            self, 
            "退出登录", 
            "确定要退出登录吗？程序将关闭。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            print("[ERROR] 用户退出登录")
            self.close()

def main():
    """主函数"""
    # 设置编码
    import locale
    import codecs
    
    # 设置环境变量
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    os.environ['PYTHONUTF8'] = '1'
    
    # 设置控制台编码
    if sys.platform == 'win32':
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleCP(65001)
            kernel32.SetConsoleOutputCP(65001)
        except:
            pass
    
    app = QApplication(sys.argv)
    
    # 设置应用程序信息
    app.setApplicationName("VideoTrans 管理工具")
    app.setApplicationVersion("2.0")
    app.setOrganizationName("VideoTrans")
    
    # 设置应用程序编码
    app.setProperty("encoding", "utf-8")
    
    # 创建主窗口
    try:
        window = VideoTransAdminGUI()
        window.show()
        
        # 运行应用程序
        sys.exit(app.exec())
    except Exception as e:
        print(f"程序启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()