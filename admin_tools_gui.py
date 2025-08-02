#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 管理工具 GUI
修复版本 - 直连数据库模式
"""

import sys
import os
import json
import sqlite3
import requests
import threading
import time
import traceback
from datetime import datetime, timedelta
from pathlib import Path

# PySide6 imports
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QTableWidget,
    QTableWidgetItem, QTabWidget, QDialog, QMessageBox, QStatusBar,
    QMenuBar, QComboBox, QSpinBox, QGroupBox, QGridLayout,
    QProgressBar, QSplitter, QFrame, QScrollArea, QSizePolicy,
    QCheckBox
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt, QThread, Signal, QTimer, QSize
from PySide6.QtGui import QFont, QIcon, QPixmap, QPalette, QColor

# 设置编码
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

# 直连数据库管理类
class VideoTransAdmin:
    def __init__(self):
        self.db_path = Path("deployment/server/videotrans_local.db")
        self.admin_token = "42068654891"
        
        # 确保数据库目录存在
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 初始化数据库
        self._init_database()
    
    def _init_database(self):
        """初始化数据库表结构"""
        try:
            if not self.db_path.exists():
                print("[INFO] 数据库文件不存在，正在创建...")
                conn = sqlite3.connect(str(self.db_path))
                cursor = conn.cursor()
                
                # 创建licenses表
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS licenses (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        license_key TEXT UNIQUE NOT NULL,
                        key_type TEXT NOT NULL,
                        status TEXT NOT NULL DEFAULT 'unused',
                        created_at TEXT NOT NULL,
                        expires_at TEXT NOT NULL,
                        used_at TEXT,
                        used_by TEXT,
                        last_check TEXT,
                        hardware_id TEXT
                    )
                """)
                
                # 创建usage_stats表
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS usage_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        license_key TEXT NOT NULL,
                        check_time TEXT NOT NULL,
                        status TEXT NOT NULL,
                        ip_address TEXT,
                        user_agent TEXT
                    )
                """)
                
                # 创建users表
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        license_key TEXT NOT NULL,
                        hardware_id TEXT,
                        first_login TEXT NOT NULL,
                        last_login TEXT NOT NULL,
                        login_count INTEGER DEFAULT 1,
                        FOREIGN KEY (license_key) REFERENCES licenses (license_key)
                    )
                """)
                
                conn.commit()
                conn.close()
                print("[OK] 数据库初始化完成")
            else:
                print("[OK] 数据库文件已存在")
        except Exception as e:
            print(f"[ERROR] 数据库初始化失败: {e}")
    
    def test_connection(self):
        """测试数据库连接"""
        try:
            if not self.db_path.exists():
                print("[ERROR] 数据库文件不存在")
                return False
            
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM licenses")
            count = cursor.fetchone()[0]
            conn.close()
            print(f"[OK] 数据库连接正常，当前共有 {count} 个卡密")
            return True
        except Exception as e:
            print(f"[ERROR] 数据库连接失败: {e}")
            return False
    
    def get_licenses(self):
        """获取所有卡密列表"""
        try:
            if not self.db_path.exists():
                return []
            
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute("""
                SELECT license_key, key_type, status, created_at, expires_at, used_at, used_by
                FROM licenses
                ORDER BY created_at DESC
            """)
            
            licenses = []
            for row in cursor.fetchall():
                licenses.append({
                    'license_key': row[0],
                    'key_type': row[1],
                    'status': row[2],
                    'created_at': row[3],
                    'expires_at': row[4],
                    'used_at': row[5],
                    'used_by': row[6]
                })
            
            conn.close()
            return licenses
        except Exception as e:
            print(f"[ERROR] 获取卡密列表失败: {e}")
            return []
    
    def get_usage_stats(self):
        """获取使用统计"""
        try:
            if not self.db_path.exists():
                return []
            
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute("""
                SELECT license_key, check_time, status, ip_address, user_agent
                FROM usage_stats
                ORDER BY check_time DESC
                LIMIT 100
            """)
            
            stats = []
            for row in cursor.fetchall():
                stats.append({
                    'license_key': row[0],
                    'check_time': row[1],
                    'status': row[2],
                    'ip_address': row[3],
                    'user_agent': row[4]
                })
            
            conn.close()
            return stats
        except Exception as e:
            print(f"[ERROR] 获取使用统计失败: {e}")
            return []
            conn.close()
            
            print(f"[OK] 数据库连接正常，当前共有 {count} 个卡密")
            return True
        except Exception as e:
            print(f"[ERROR] 数据库连接失败: {e}")
            return False
    
    def get_system_stats(self):
        """获取系统统计信息"""
        try:
            if not self.db_path.exists():
                return None
            
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 获取卡密统计
            cursor.execute("SELECT COUNT(*) FROM licenses")
            total_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'unused'")
            unused_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'used'")
            used_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'expired'")
            expired_licenses = cursor.fetchone()[0]
            
            # 获取使用统计
            cursor.execute("SELECT COUNT(*) FROM usage_stats")
            total_checks = cursor.fetchone()[0]
            
            # 获取最近7天的使用情况
            cursor.execute("""
                SELECT COUNT(*) FROM usage_stats 
                WHERE check_time >= datetime('now', '-7 days')
            """)
            recent_checks = cursor.fetchone()[0]
            
            conn.close()
            
            stats = {
                'total_licenses': total_licenses,
                'unused_licenses': unused_licenses,
                'used_licenses': used_licenses,
                'expired_licenses': expired_licenses,
                'total_checks': total_checks,
                'recent_checks': recent_checks,
                'database_path': str(self.db_path),
                'last_update': datetime.now().isoformat()
            }
            
            return stats
        except Exception as e:
            print(f"[ERROR] 获取统计信息失败: {e}")
            return None
    
    def generate_licenses(self, key_type='30d', quantity=1):
        """生成卡密"""
        return self._generate_licenses_direct(key_type, quantity)
    
    def _generate_licenses_direct(self, key_type='30d', quantity=1):
        """直接数据库生成卡密"""
        if not self.db_path.exists():
            print("[ERROR] 数据库文件不存在")
            return []
        
        try:
            import secrets
            import string
            
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 计算过期时间
            days_map = {
                '30d': 30,
                '90d': 90,
                '180d': 180,
                '365d': 365
            }
            
            days = days_map.get(key_type, 30)
            expires_at = datetime.utcnow() + timedelta(days=days)
            
            generated_licenses = []
            
            for i in range(quantity):
                # 生成32位随机卡密
                license_key = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(32))
                
                # 插入数据库
                cursor.execute("""
                    INSERT INTO licenses (license_key, key_type, status, created_at, expires_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    license_key,
                    key_type,
                    'unused',
                    datetime.utcnow().isoformat(),
                    expires_at.isoformat()
                ))
                
                generated_licenses.append(license_key)
                print(f"  📋 {license_key}")
            
            conn.commit()
            conn.close()
            
            print(f"[OK] 直接数据库生成成功 {quantity} 个 {key_type} 卡密")
            return generated_licenses
            
        except Exception as e:
            print(f"[ERROR] 生成卡密失败: {e}")
            return []
    
    def view_database_direct(self, export_to_file=False):
        """直接查看数据库内容"""
        if not self.db_path.exists():
            print(f"[ERROR] 数据库文件不存在: {self.db_path}")
            return None
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 获取所有卡密
            cursor.execute("""
                SELECT license_key, key_type, status, created_at, expires_at, used_at, used_by
                FROM licenses
                ORDER BY created_at DESC
            """)
            
            licenses = cursor.fetchall()
            
            if export_to_file:
                # 导出到文件
                export_path = Path("license_export.txt")
                with open(export_path, 'w', encoding='utf-8') as f:
                    f.write("VideoTrans 卡密导出报告\n")
                    f.write("=" * 50 + "\n")
                    f.write(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"数据库路径: {self.db_path}\n")
                    f.write(f"总卡密数量: {len(licenses)}\n\n")
                    
                    f.write("卡密列表:\n")
                    f.write("-" * 50 + "\n")
                    for license_data in licenses:
                        license_key, key_type, status, created_at, expires_at, used_at, used_by = license_data
                        f.write(f"卡密: {license_key}\n")
                        f.write(f"类型: {key_type}\n")
                        f.write(f"状态: {status}\n")
                        f.write(f"创建时间: {created_at}\n")
                        f.write(f"过期时间: {expires_at}\n")
                        if used_at:
                            f.write(f"使用时间: {used_at}\n")
                        if used_by:
                            f.write(f"使用者: {used_by}\n")
                        f.write("-" * 30 + "\n")
                
                print(f"[OK] 卡密数据已导出到: {export_path}")
            
            conn.close()
            return licenses
            
        except Exception as e:
            print(f"[ERROR] 查看数据库失败: {e}")
            return None
    
    def check_license_status(self, license_key):
        """检查卡密状态"""
        if not self.db_path.exists():
            return False, "数据库文件不存在", 0
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 查询卡密
            cursor.execute("""
                SELECT key_type, status, expires_at, used_at, used_by
                FROM licenses
                WHERE license_key = ?
            """, (license_key,))
            
            result = cursor.fetchone()
            
            if not result:
                conn.close()
                return False, "卡密不存在", 0
            
            key_type, status, expires_at, used_at, used_by = result
            
            # 检查是否过期
            expires_date = datetime.fromisoformat(expires_at)
            is_expired = expires_date < datetime.utcnow()
            
            if is_expired:
                # 更新状态为过期
                cursor.execute("""
                    UPDATE licenses SET status = 'expired'
                    WHERE license_key = ?
                """, (license_key,))
                conn.commit()
                status = 'expired'
            
            # 记录使用统计
            cursor.execute("""
                INSERT INTO usage_stats (license_key, check_time, status, ip_address, user_agent)
                VALUES (?, ?, ?, ?, ?)
            """, (
                license_key,
                datetime.utcnow().isoformat(),
                status,
                "127.0.0.1",  # 本地检查
                "AdminTool"
            ))
            
            conn.commit()
            conn.close()
            
            # 返回结果
            if status == 'unused':
                return True, "卡密有效", 999
            elif status == 'used':
                return True, "卡密已使用", 999
            elif status == 'expired':
                return False, "卡密已过期", 0
            else:
                return False, f"卡密状态异常: {status}", 0
                
        except Exception as e:
            print(f"[ERROR] 检查卡密状态失败: {e}")
            return False, f"检查失败: {str(e)}", 0
    
    def show_dashboard(self):
        """显示仪表板信息"""
        stats = self.get_system_stats()
        if not stats:
            print("[ERROR] 无法获取系统统计信息")
            return
        
        print("\n" + "=" * 50)
        print("VideoTrans 管理工具仪表板")
        print("=" * 50)
        print(f"数据库路径: {stats['database_path']}")
        print(f"总卡密数量: {stats['total_licenses']}")
        print(f"未使用卡密: {stats['unused_licenses']}")
        print(f"已使用卡密: {stats['used_licenses']}")
        print(f"过期卡密: {stats['expired_licenses']}")
        print(f"总检查次数: {stats['total_checks']}")
        print(f"最近7天检查: {stats['recent_checks']}")
        print(f"最后更新: {stats['last_update']}")
        print("=" * 50)

class LoginDialog(QDialog):
    """登录对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("管理员登录")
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
        title_label = QLabel("🔐 管理员登录")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 副标题
        subtitle_label = QLabel("请输入管理员密码以访问管理工具")
        subtitle_label.setObjectName("subtitle")
        subtitle_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle_label)
        
        layout.addSpacing(20)
        
        # 密码输入区域 - 简化版本
        self.password_label = QLabel("管理员密码:")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("请输入密码...")
        self.password_input.setMaxLength(50)  # 限制最大长度
        self.password_input.setClearButtonEnabled(True)  # 启用清除按钮
        self.password_input.setFocusPolicy(Qt.StrongFocus)  # 设置焦点策略
        self.password_input.returnPressed.connect(self.check_password)
        self.password_input.textChanged.connect(self.on_text_changed)  # 文本变化事件
        
        layout.addWidget(self.password_label)
        layout.addWidget(self.password_input)
        
        layout.addSpacing(20)
        
        # 按钮
        button_layout = QHBoxLayout()
        self.login_button = QPushButton("🔑 登录")
        self.login_button.setObjectName("success")
        self.login_button.clicked.connect(self.check_password)
        
        self.cancel_button = QPushButton("❌ 取消")
        self.cancel_button.setObjectName("danger")
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.login_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        # 设置样式
        
        # 确保输入框可见和可用
        self.password_input.setVisible(True)
        self.password_input.setEnabled(True)
        
        # 设置初始焦点
        self.password_input.setFocus()
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
                color: #ffffff;
                font-family: "Microsoft YaHei", "微软雅黑", Arial, sans-serif;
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
                background-color: #107c10;
                color: white;
            }
            QPushButton#success:hover {
                background-color: #0f5a0f;
            }
            QPushButton#danger {
                background-color: #d13438;
                color: white;
            }
            QPushButton#danger:hover {
                background-color: #b02a2e;
            }
            QLabel#title {
                font-size: 24px;
                font-weight: bold;
                color: #ffffff;
            }
            QLabel#subtitle {
                font-size: 14px;
                color: #cccccc;
            }
            QLabel {
                color: #ffffff;
            }
        """)
    
    def check_password(self):
        """检查密码"""
        password = self.password_input.text()
        if password == "42068654891":
            self.accept()
        else:
            QMessageBox.warning(self, "登录失败", "密码错误！")
    
    def on_text_changed(self, text):
        """文本变化事件处理"""
        # 可以在这里添加实时验证逻辑
        pass
    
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
    


class DatabaseStatusWidget(QWidget):
    """数据库状态组件"""
    
    def __init__(self, admin_tool, parent=None):
        super().__init__(parent)
        self.admin_tool = admin_tool
        self.init_ui()
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_status)
        self.update_timer.start(5000)  # 每5秒更新一次
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel("🗄️ 数据库状态监控")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 状态卡片
        status_group = QGroupBox("连接状态")
        status_layout = QVBoxLayout()
        
        self.status_label = QLabel("🔄 正在检查数据库连接...")
        self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; padding: 15px;")
        self.status_label.setAlignment(Qt.AlignCenter)
        
        status_layout.addWidget(self.status_label)
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        self.refresh_button = QPushButton("🔄 刷新状态")
        self.refresh_button.setObjectName("success")
        self.refresh_button.clicked.connect(self.update_status)
        
        self.test_button = QPushButton("🧪 测试连接")
        self.test_button.setObjectName("warning")
        self.test_button.clicked.connect(self.test_connection)
        
        button_layout.addWidget(self.refresh_button)
        button_layout.addWidget(self.test_button)
        layout.addLayout(button_layout)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def update_status(self):
        """更新状态"""
        try:
            if self.admin_tool.test_connection():
                self.status_label.setText("🟢 数据库连接正常")
                self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #107c10; padding: 15px; background-color: #1e1e1e; border: 2px solid #107c10; border-radius: 8px;")
            else:
                self.status_label.setText("🔴 数据库连接失败")
                self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #d13438; padding: 15px; background-color: #1e1e1e; border: 2px solid #d13438; border-radius: 8px;")
        except Exception as e:
            self.status_label.setText(f"🔴 连接错误: {str(e)}")
            self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #d13438; padding: 15px; background-color: #1e1e1e; border: 2px solid #d13438; border-radius: 8px;")
    
    def test_connection(self):
        """测试数据库连接"""
        try:
            self.status_label.setText("🔄 正在测试数据库连接...")
            self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #ff8c00; padding: 15px; background-color: #1e1e1e; border: 2px solid #ff8c00; border-radius: 8px;")
            
            # 强制刷新
            QApplication.processEvents()
            
            if self.admin_tool.test_connection():
                self.status_label.setText("✅ 数据库连接测试成功！")
                self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #107c10; padding: 15px; background-color: #1e1e1e; border: 2px solid #107c10; border-radius: 8px;")
            else:
                self.status_label.setText("❌ 数据库连接测试失败")
                self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #d13438; padding: 15px; background-color: #1e1e1e; border: 2px solid #d13438; border-radius: 8px;")
        except Exception as e:
            self.status_label.setText(f"❌ 测试失败: {str(e)}")
            self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #d13438; padding: 15px; background-color: #1e1e1e; border: 2px solid #d13438; border-radius: 8px;")

class LicenseGeneratorWidget(QWidget):
    """卡密生成器"""
    
    license_generated = Signal(list)  # 生成成功信号
    
    def __init__(self, admin_tool, parent=None):
        super().__init__(parent)
        self.admin_tool = admin_tool
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel("🎫 卡密生成器")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 配置组
        config_group = QGroupBox("生成配置")
        config_layout = QGridLayout()
        
        # 卡密类型选择
        config_layout.addWidget(QLabel("卡密类型:"), 0, 0)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["30d", "90d", "180d", "365d"])
        config_layout.addWidget(self.type_combo, 0, 1)
        
        # 生成数量
        config_layout.addWidget(QLabel("生成数量:"), 1, 0)
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 100)
        self.quantity_spin.setValue(1)
        config_layout.addWidget(self.quantity_spin, 1, 1)
        
        config_group.setLayout(config_layout)
        layout.addWidget(config_group)
        
        # 生成按钮
        self.generate_button = QPushButton("🚀 生成卡密")
        self.generate_button.setObjectName("success")
        self.generate_button.clicked.connect(self.generate_licenses)
        layout.addWidget(self.generate_button)
        
        # 结果显示组
        result_group = QGroupBox("生成结果")
        result_layout = QVBoxLayout()
        
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setMaximumHeight(200)
        self.result_text.setPlaceholderText("生成的卡密将显示在这里...")
        result_layout.addWidget(self.result_text)
        
        result_group.setLayout(result_layout)
        layout.addWidget(result_group)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def generate_licenses(self):
        """生成卡密"""
        key_type = self.type_combo.currentText()
        quantity = self.quantity_spin.value()
        
        self.generate_button.setEnabled(False)
        self.generate_button.setText("生成中...")
        
        try:
            licenses = self.admin_tool.generate_licenses(key_type, quantity)
            if licenses:
                self.result_text.append(f"✅ 成功生成 {len(licenses)} 个卡密:")
                for license_key in licenses:
                    self.result_text.append(f"  📋 {license_key}")
                self.license_generated.emit(licenses)
            else:
                self.result_text.append("❌ 生成失败")
        except Exception as e:
            self.result_text.append(f"❌ 生成异常: {e}")
        finally:
            self.generate_button.setEnabled(True)
            self.generate_button.setText("生成卡密")

class LicenseTableWidget(QWidget):
    """卡密表格组件"""
    
    def __init__(self, admin_tool, parent=None):
        super().__init__(parent)
        self.admin_tool = admin_tool
        self.init_ui()
        self.load_licenses()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel("📋 卡密管理")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 工具栏组
        toolbar_group = QGroupBox("操作工具栏")
        toolbar_layout = QHBoxLayout()
        
        self.refresh_button = QPushButton("🔄 刷新")
        self.refresh_button.setObjectName("warning")
        self.refresh_button.clicked.connect(self.load_licenses)
        toolbar_layout.addWidget(self.refresh_button)
        
        self.export_button = QPushButton("📤 导出")
        self.export_button.setObjectName("success")
        self.export_button.clicked.connect(self.export_data)
        toolbar_layout.addWidget(self.export_button)
        
        toolbar_layout.addStretch()
        toolbar_group.setLayout(toolbar_layout)
        layout.addWidget(toolbar_group)
        
        # 表格组
        table_group = QGroupBox("卡密列表")
        table_layout = QVBoxLayout()
        
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "卡密", "类型", "状态", "硬件绑定", "激活时间", "过期时间"
        ])
        
        # 设置表格属性
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSortingEnabled(True)
        
        table_layout.addWidget(self.table)
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)
        
        self.setLayout(layout)
    
    def load_licenses(self):
        """加载卡密数据"""
        try:
            # 直接访问数据库
            if not self.admin_tool.db_path.exists():
                return
            
            conn = sqlite3.connect(str(self.admin_tool.db_path))
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT license_key, key_type, status, hardware_id,
                       used_at, expires_at
                FROM licenses
                ORDER BY created_at DESC
            """)
            
            licenses = cursor.fetchall()
            conn.close()
            
            # 更新表格
            self.table.setRowCount(len(licenses))
            for i, license_data in enumerate(licenses):
                self.table.setItem(i, 0, QTableWidgetItem(license_data[0]))
                self.table.setItem(i, 1, QTableWidgetItem(license_data[1]))
                self.table.setItem(i, 2, QTableWidgetItem(license_data[2]))
                
                # 硬件绑定信息
                hw_id = license_data[3]
                if hw_id:
                    hw_display = hw_id[:16] + "****"
                else:
                    hw_display = "未绑定"
                self.table.setItem(i, 3, QTableWidgetItem(hw_display))
                
                # 时间信息
                activated = license_data[4] or "未激活"
                expires = license_data[5] or "未设置"
                self.table.setItem(i, 4, QTableWidgetItem(activated))
                self.table.setItem(i, 5, QTableWidgetItem(expires))
                
        except Exception as e:
            print(f"加载卡密数据失败: {e}")
    
    def filter_table(self):
        """过滤表格"""
        # 可以添加过滤功能
        pass
    
    def export_data(self):
        """导出数据"""
        try:
            self.admin_tool.view_database_direct(export_to_file=True)
            QMessageBox.information(self, "导出成功", "数据已导出到 license_export.txt")
        except Exception as e:
            QMessageBox.warning(self, "导出失败", f"导出失败: {e}")

class SystemStatsWidget(QWidget):
    """系统统计组件"""
    
    def __init__(self, admin_tool, parent=None):
        super().__init__(parent)
        self.admin_tool = admin_tool
        self.init_ui()
        self.load_stats()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel("📊 系统统计")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # 统计卡片组
        stats_group = QGroupBox("实时统计")
        stats_layout = QGridLayout()
        stats_layout.setSpacing(15)
        
        self.total_licenses_card = self.create_stat_card("卡密总数", "0", "#4CAF50")
        self.active_licenses_card = self.create_stat_card("已激活", "0", "#2196F3")
        self.unused_licenses_card = self.create_stat_card("未使用", "0", "#FF9800")
        self.expired_licenses_card = self.create_stat_card("已过期", "0", "#F44336")
        self.total_users_card = self.create_stat_card("用户总数", "0", "#9C27B0")
        self.active_users_card = self.create_stat_card("7日活跃", "0", "#FF5722")
        
        stats_layout.addWidget(self.total_licenses_card, 0, 0)
        stats_layout.addWidget(self.active_licenses_card, 0, 1)
        stats_layout.addWidget(self.unused_licenses_card, 0, 2)
        stats_layout.addWidget(self.expired_licenses_card, 1, 0)
        stats_layout.addWidget(self.total_users_card, 1, 1)
        stats_layout.addWidget(self.active_users_card, 1, 2)
        
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        self.refresh_button = QPushButton("🔄 刷新统计")
        self.refresh_button.setObjectName("success")
        self.refresh_button.clicked.connect(self.load_stats)
        
        self.auto_refresh_checkbox = QCheckBox("自动刷新 (每30秒)")
        self.auto_refresh_checkbox.setChecked(True)
        self.auto_refresh_checkbox.toggled.connect(self.toggle_auto_refresh)
        
        button_layout.addWidget(self.refresh_button)
        button_layout.addWidget(self.auto_refresh_checkbox)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        layout.addStretch()
        self.setLayout(layout)
        
        # 启动自动刷新
        self.auto_refresh_timer = QTimer()
        self.auto_refresh_timer.timeout.connect(self.load_stats)
        self.auto_refresh_timer.start(30000)  # 30秒
        
        # 立即加载一次统计数据
        self.load_stats()
    
    def create_stat_card(self, title, value, color):
        """创建统计卡片"""
        card = QFrame()
        card.setFrameStyle(QFrame.Box)
        card.setStyleSheet(f"""
            QFrame {{
                border: 2px solid {color};
                border-radius: 12px;
                padding: 20px;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 {color}20, stop:1 #2d2d2d);
                margin: 5px;
            }}
            QFrame:hover {{
                border-width: 3px;
            }}
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # 图标和标题
        header_layout = QHBoxLayout()
        icon_label = QLabel("📊")
        icon_label.setStyleSheet("font-size: 20px;")
        header_layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"font-size: 14px; font-weight: bold; color: #ffffff;")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # 数值
        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-size: 32px; font-weight: bold; color: #ffffff;")
        value_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(value_label)
        card.setLayout(layout)
        
        # 保存value_label的引用以便更新
        card.value_label = value_label
        
        return card
    
    def update_card_value(self, card, value):
        """更新卡片值"""
        card.value_label.setText(str(value))
    
    def load_stats(self):
        """加载统计数据"""
        try:
            # 直接从数据库获取，不使用服务器
            self.load_stats_from_db()
        except Exception as e:
            print(f"加载统计数据失败: {e}")
    
    def load_stats_from_db(self):
        """从数据库加载统计"""
        try:
            if not self.admin_tool.db_path.exists():
                return
            
            conn = sqlite3.connect(str(self.admin_tool.db_path))
            cursor = conn.cursor()
            
            # 卡密统计
            cursor.execute("SELECT COUNT(*) FROM licenses")
            total_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'used' OR status = 'active'")
            used_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'unused'")
            unused_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'expired'")
            expired_licenses = cursor.fetchone()[0]
            
            # 用户统计 - 从usage_stats表统计
            cursor.execute("SELECT COUNT(DISTINCT license_key) FROM usage_stats")
            total_users = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(DISTINCT license_key) FROM usage_stats 
                WHERE check_time >= datetime('now', '-7 days')
            """)
            active_last_7_days = cursor.fetchone()[0]
            
            conn.close()
            
            # 更新显示
            self.update_card_value(self.total_licenses_card, total_licenses)
            self.update_card_value(self.active_licenses_card, used_licenses)
            self.update_card_value(self.unused_licenses_card, unused_licenses)
            self.update_card_value(self.expired_licenses_card, expired_licenses)
            self.update_card_value(self.total_users_card, total_users)
            self.update_card_value(self.active_users_card, active_last_7_days)
            
        except Exception as e:
            print(f"从数据库加载统计失败: {e}")
    
    def toggle_auto_refresh(self, enabled):
        """切换自动刷新"""
        if enabled:
            self.auto_refresh_timer.start(30000)  # 30秒
        else:
            self.auto_refresh_timer.stop()

class VideoTransAdminGUI(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.admin_tool = None
        self.show_login_dialog()
        self.init_ui()
        self.init_admin_tool()
    
    def show_login_dialog(self):
        """显示登录对话框"""
        login_dialog = LoginDialog(self)
        if login_dialog.exec() != QDialog.Accepted:
            sys.exit(0)
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("VideoTrans 管理工具 2.0")
        self.setGeometry(100, 100, 1200, 800)
        
        # 创建选项卡
        self.tab_widget = QTabWidget()
        self.setCentralWidget(self.tab_widget)
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建状态栏
        self.create_status_bar()
        
        # 定时更新时间
        self.time_timer = QTimer()
        self.time_timer.timeout.connect(self.update_time)
        self.time_timer.start(1000)  # 每秒更新一次
        
        # 设置深色模式全局样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
                color: #ffffff;
                font-family: "Microsoft YaHei", "微软雅黑", Arial, sans-serif;
            }
            QTabWidget::pane {
                border: 2px solid #404040;
                border-radius: 8px;
                background-color: #2d2d2d;
            }
            QTabBar::tab {
                padding: 10px 20px;
                margin: 2px;
                background-color: #404040;
                border: 1px solid #505050;
                border-radius: 6px;
                font-weight: bold;
                color: #cccccc;
            }
            QTabBar::tab:selected {
                background-color: #0078d4;
                color: white;
            }
            QTabBar::tab:hover {
                background-color: #106ebe;
                color: white;
            }
            QPushButton {
                padding: 10px 20px;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                min-width: 100px;
                background-color: #0078d4;
                color: white;
            }
            QPushButton:hover {
                background-color: #106ebe;
            }
            QPushButton:pressed {
                background-color: #005a9e;
            }
            QPushButton#success {
                background-color: #107c10;
            }
            QPushButton#success:hover {
                background-color: #0f5a0f;
            }
            QPushButton#warning {
                background-color: #ff8c00;
                color: #ffffff;
            }
            QPushButton#warning:hover {
                background-color: #e67e00;
            }
            QPushButton#danger {
                background-color: #d13438;
            }
            QPushButton#danger:hover {
                background-color: #b02a2e;
            }
            QLineEdit {
                padding: 8px 12px;
                border: 2px solid #404040;
                border-radius: 6px;
                font-size: 14px;
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QLineEdit:focus {
                border-color: #0078d4;
                outline: none;
            }
            QTextEdit {
                border: 2px solid #404040;
                border-radius: 6px;
                padding: 8px;
                background-color: #1e1e1e;
                color: #ffffff;
                font-family: "Consolas", "Monaco", monospace;
                font-size: 12px;
            }
            QTableWidget {
                border: 2px solid #404040;
                border-radius: 6px;
                background-color: #1e1e1e;
                color: #ffffff;
                gridline-color: #404040;
            }
            QTableWidget::item {
                padding: 8px;
                border-bottom: 1px solid #404040;
                color: #ffffff;
            }
            QTableWidget::item:selected {
                background-color: #0078d4;
                color: white;
            }
            QHeaderView::section {
                background-color: #404040;
                padding: 10px;
                border: 1px solid #505050;
                font-weight: bold;
                color: #ffffff;
            }
            QComboBox {
                padding: 8px 12px;
                border: 2px solid #404040;
                border-radius: 6px;
                background-color: #1e1e1e;
                color: #ffffff;
                font-size: 14px;
            }
            QComboBox:focus {
                border-color: #0078d4;
            }
            QSpinBox {
                padding: 8px 12px;
                border: 2px solid #404040;
                border-radius: 6px;
                background-color: #1e1e1e;
                color: #ffffff;
                font-size: 14px;
            }
            QSpinBox:focus {
                border-color: #0078d4;
            }
            QLabel {
                color: #ffffff;
            }
            QLabel#title {
                font-size: 24px;
                font-weight: bold;
                color: #ffffff;
            }
            QLabel#subtitle {
                font-size: 14px;
                color: #cccccc;
            }
            QStatusBar {
                background-color: #2d2d2d;
                border-top: 1px solid #404040;
                color: #ffffff;
            }
            QMenuBar {
                background-color: #2d2d2d;
                border-bottom: 1px solid #404040;
                color: #ffffff;
            }
            QMenuBar::item {
                padding: 8px 12px;
                background-color: transparent;
                color: #ffffff;
            }
            QMenuBar::item:selected {
                background-color: #0078d4;
                color: white;
            }
            QMenu {
                background-color: #2d2d2d;
                border: 1px solid #404040;
                border-radius: 6px;
                padding: 5px;
                color: #ffffff;
            }
            QMenu::item {
                padding: 8px 20px;
                border-radius: 4px;
                color: #ffffff;
            }
            QMenu::item:selected {
                background-color: #0078d4;
                color: white;
            }
        """)
    
    def init_admin_tool(self):
        """初始化管理工具"""
        try:
            # 添加详细的错误信息
            print("正在导入admin_tools模块...")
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
        
        # 数据库状态
        self.db_status_widget = DatabaseStatusWidget(self.admin_tool)
        self.tab_widget.addTab(self.db_status_widget, "🗄️ 数据库状态")
        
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
        
        # 数据库菜单
        database_menu = menubar.addMenu('数据库')
        
        view_db_action = QAction('[VIEW] 查看数据库', self)
        view_db_action.triggered.connect(self.view_database)
        database_menu.addAction(view_db_action)
        
        export_db_action = QAction('[EXPORT] 导出数据', self)
        export_db_action.triggered.connect(self.export_database)
        database_menu.addAction(export_db_action)
        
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
        self.update_time()
    
    def update_time(self):
        """更新时间显示"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.setText(f"🕐 {current_time}")
    
    def refresh_all_data(self):
        """刷新所有数据"""
        if hasattr(self, 'stats_widget'):
            self.stats_widget.load_stats()
        if hasattr(self, 'license_table_widget'):
            self.license_table_widget.load_licenses()
        
        self.status_bar.showMessage("数据已刷新", 3000)
    
    def on_license_generated(self, licenses):
        """卡密生成成功回调"""
        # 刷新卡密表格
        if hasattr(self, 'license_table_widget'):
            self.license_table_widget.load_licenses()
        
        # 刷新统计
        if hasattr(self, 'stats_widget'):
            self.stats_widget.load_stats()
        
        self.status_bar.showMessage(f"成功生成 {len(licenses)} 个卡密", 5000)
    
    def view_database(self):
        """查看数据库内容"""
        try:
            licenses = self.admin_tool.view_database_direct()
            if licenses:
                info = f"数据库中共有 {len(licenses)} 个卡密记录"
                QMessageBox.information(self, "数据库信息", info)
            else:
                QMessageBox.information(self, "数据库信息", "数据库为空或查询失败")
        except Exception as e:
            QMessageBox.warning(self, "查看失败", f"查看数据库失败: {e}")
    
    def export_database(self):
        """导出数据库数据"""
        try:
            self.admin_tool.view_database_direct(export_to_file=True)
            QMessageBox.information(self, "导出成功", "数据已导出到 license_export.txt")
        except Exception as e:
            QMessageBox.warning(self, "导出失败", f"导出失败: {e}")
    
    def show_about(self):
        """显示关于信息"""
        QMessageBox.about(self, "关于", 
            "VideoTrans 管理工具 2.0\n\n"
            "功能特性:\n"
            "• 数据库状态监控\n"
            "• 系统统计\n"
            "• 卡密管理\n"
            "• 卡密生成\n"
            "• 直连数据库模式\n\n"
            "版本: 2.0\n"
            "构建时间: 2025-07-30")
    
    def relogin(self):
        """重新登录"""
        self.show_login_dialog()
    
    def logout(self):
        """退出登录"""
        reply = QMessageBox.question(self, "确认退出", 
            "确定要退出登录吗？", 
            QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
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
    app.setApplicationName("VideoTrans 管理工具")
    app.setApplicationVersion("2.0")
    app.setOrganizationName("VideoTrans")
    app.setProperty("encoding", "utf-8")
    
    try:
        window = VideoTransAdminGUI()
        window.show()
        sys.exit(app.exec())
    except Exception as e:
        print(f"程序启动失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
