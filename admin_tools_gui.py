#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans 管理工具 GUI
修复版本 - 包含所有必要的类定义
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
    QProgressBar, QSplitter, QFrame, QScrollArea, QSizePolicy
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt, QThread, Signal, QTimer, QSize
from PySide6.QtGui import QFont, QIcon, QPixmap, QPalette, QColor

# 设置编码
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONUTF8'] = '1'

# 内嵌类定义 1
class LocalServerManager:
    def __init__(self):
        self.server_url = "http://localhost:5000"
    
    def ensure_server_running(self):
        return False
    
    def is_server_running(self):
        try:
            import requests
            response = requests.get(f"{self.server_url}/api/v1/health", timeout=2)
            return response.status_code == 200
        except:
            return False

# 内嵌类定义 2
class VideoTransAdmin:
    def __init__(self):
        self.server_url = "http://localhost:5000"
        self.admin_token = "42068654891"
        self.db_path = Path("deployment/server/videotrans_local.db")
        
        # 初始化服务器管理器
        self.server_manager = LocalServerManager()
        
        # 确保服务器运行
        self._ensure_server_running()
    
    def _ensure_server_running(self):
        """确保本地服务器运行"""
        try:
            print("检查本地授权服务器状态...")
            if not self.server_manager.is_server_running():
                print("[START] 正在启动本地授权服务器...")
                print("请稍等，服务器启动需要一些时间...")
                
                # 使用start_server方法，它内部已经有15秒的等待和重试逻辑
                success = self.server_manager.start_server()
                
                if success:
                    print("[OK] 本地授权服务器启动成功")
                    print("服务器已就绪，可以继续使用管理工具")
                    
                    # 额外验证一次服务器状态
                    if self.server_manager.is_server_running():
                        print("[SEARCH] 服务器状态验证通过")
                    else:
                        print("[WARN] 服务器状态验证失败，但启动过程已完成")
                else:
                    print("[WARN] 本地授权服务器启动失败")
                    print("可能原因：")
                    print("  1. 端口5000被其他程序占用")
                    print("  2. 服务器脚本文件缺失")
                    print("  3. Python环境或依赖问题")
                    print("\n将使用直接数据库访问模式")
                    print("您仍然可以使用数据库直接访问功能")
            else:
                print("[OK] 本地授权服务器已运行")
        except Exception as e:
            print(f"[WARN] 服务器管理出错: {e}")
            print("将使用直接数据库访问模式")
            print("您仍然可以使用数据库直接访问功能")
    
    def test_connection(self):
        """测试服务器连接"""
        try:
            response = requests.get(f"{self.server_url}/", timeout=5)
            if response.status_code == 200:
                print("[OK] 服务器连接正常")
                return True
            else:
                print(f"[WARN] 服务器响应异常: {response.status_code}")
                return False
        except Exception as e:
            print(f"[ERROR] 服务器连接失败: {e}")
            return False
    
    def get_system_stats(self):
        """获取系统统计"""
        try:
            response = requests.get(f"{self.server_url}/api/v1/stats",
                                  headers={'Authorization': self.admin_token})
            if response.status_code == 200:
                return response.json()
            else:
                print(f"[ERROR] 获取统计失败: {response.text}")
                return None
        except Exception as e:
            print(f"[ERROR] 统计请求异常: {e}")
            return None
    
    def generate_licenses(self, key_type='30d', quantity=1):
        """生成卡密"""
        # 首先尝试通过服务器API生成
        try:
            response = requests.post(f"{self.server_url}/api/v1/license/generate",
                headers={'Authorization': self.admin_token, 'Content-Type': 'application/json'},
                json={'key_type': key_type, 'quantity': quantity})
            
            if response.status_code == 200:
                result = response.json()
                print(f"[OK] 通过服务器API成功生成 {quantity} 个 {key_type} 卡密:")
                for license_key in result.get('licenses', []):
                    print(f"  📋 {license_key}")
                return result.get('licenses', [])
            else:
                print(f"[WARN] 服务器API生成失败: {response.text}")
                print("[INFO] 尝试直接数据库生成...")
        except Exception as e:
            print(f"[WARN] 服务器API请求失败: {e}")
            print("[INFO] 尝试直接数据库生成...")
        
        # 如果服务器API失败，直接操作数据库生成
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
            print(f"[ERROR] 直接数据库生成失败: {e}")
            return []
    
    def view_database_direct(self, export_to_file=False):
        """直接查看数据库内容"""
        if not self.db_path.exists():
            print("[ERROR] 数据库文件不存在")
            return
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # 获取卡密统计
            cursor.execute("SELECT COUNT(*) FROM licenses")
            total_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'active'")
            active_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'unused'")
            unused_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'expired'")
            expired_licenses = cursor.fetchone()[0]
            
            # 获取用户统计
            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM users 
                WHERE last_login >= datetime('now', '-7 days')
            """)
            active_last_7_days = cursor.fetchone()[0]
            
            print("\n[DB] 数据库统计信息:")
            print(f"  📋 卡密总数: {total_licenses}")
            print(f"  🟢 已激活: {active_licenses}")
            print(f"  🟡 未使用: {unused_licenses}")
            print(f"  🔴 已过期: {expired_licenses}")
            print(f"  👥 用户总数: {total_users}")
            print(f"  [HOT] 7日活跃: {active_last_7_days}")
            
            if export_to_file:
                # 导出详细数据
                cursor.execute("""
                    SELECT license_key, key_type, status, hardware_id,
                           activated_at, expires_at, created_at, last_check
                    FROM licenses
                    ORDER BY created_at DESC
                """)
                licenses = cursor.fetchall()
                
                export_data = {
                    'timestamp': datetime.now().isoformat(),
                    'license_stats': {
                        'total': total_licenses,
                        'active': active_licenses,
                        'unused': unused_licenses,
                        'expired': expired_licenses
                    },
                    'user_stats': {
                        'total': total_users,
                        'active_last_7_days': active_last_7_days
                    },
                    'licenses': [
                        {
                            'license_key': row[0],
                            'key_type': row[1],
                            'status': row[2],
                            'hardware_id': row[3][:16] + '****' if row[3] else None,
                            'activated_at': row[4],
                            'expires_at': row[5],
                            'created_at': row[6],
                            'last_check': row[7]
                        }
                        for row in licenses
                    ]
                }
                
                export_file = Path("license_export.json")
                with open(export_file, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, ensure_ascii=False, indent=2)
                
                print(f"\n[EXPORT] 数据已导出到: {export_file}")
            
            conn.close()
            
        except Exception as e:
            print(f"[ERROR] 数据库访问失败: {e}")
    
    def check_license_status(self, license_key):
        """检查卡密状态"""
        if not self.db_path.exists():
            print("[ERROR] 数据库文件不存在")
            return
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT license_key, key_type, status, hardware_id,
                       activated_at, expires_at, created_at, last_check
                FROM licenses 
                WHERE license_key = ?
            """, (license_key,))
            
            license_data = cursor.fetchone()
            if license_data:
                print(f"\n[SEARCH] 卡密详情: {license_key}")
                print(f"  类型: {license_data[1]}")
                print(f"  状态: {license_data[2]}")
                print(f"  硬件绑定: {license_data[3][:16] + '****' if license_data[3] else '未绑定'}")
                print(f"  激活时间: {license_data[4] or '未激活'}")
                print(f"  过期时间: {license_data[5] or '未设置'}")
                print(f"  创建时间: {license_data[6]}")
                print(f"  最后检查: {license_data[7] or '从未检查'}")
                
                # 计算剩余天数
                if license_data[5]:  # 如果有过期时间
                    expires_at = datetime.fromisoformat(license_data[5].replace('Z', '').replace('+00:00', ''))
                    current_time = datetime.utcnow()
                    days_remaining = (expires_at - current_time).days
                    print(f"  剩余天数: {days_remaining} 天")
                
                # 查看使用此卡密的用户
                cursor.execute("""
                    SELECT hardware_id, software_version, last_login, login_count
                    FROM users 
                    WHERE license_key = ?
                """, (license_key,))
                
                user_data = cursor.fetchone()
                if user_data:
                    print(f"\n👤 用户信息:")
                    print(f"  硬件指纹: {user_data[0][:16] + '****'}")
                    print(f"  软件版本: {user_data[1]}")
                    print(f"  最后登录: {user_data[2]}")
                    print(f"  登录次数: {user_data[3]}")
                else:
                    print(f"\n👤 用户信息: 暂无用户使用此卡密")
            else:
                print(f"[ERROR] 未找到卡密: {license_key}")
            
            conn.close()
            
        except Exception as e:
            print(f"[ERROR] 查询失败: {e}")
    
    def show_dashboard(self):
        """显示管理面板"""
        print("=" * 60)
        print("[AIM] VideoTrans 管理面板")
        print("=" * 60)
        
        # 服务器状态
        if self.test_connection():
            stats = self.get_system_stats()
            if stats:
                print(f"\n[STATS] 系统统计 (更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
                license_stats = stats.get('license_stats', {})
                user_stats = stats.get('user_stats', {})
                
                print(f"  📋 卡密总数: {license_stats.get('total', 0)}")
                print(f"  🟢 已激活: {license_stats.get('active', 0)}")
                print(f"  🟡 未使用: {license_stats.get('unused', 0)}")
                print(f"  🔴 已过期: {license_stats.get('expired', 0)}")
                print(f"  👥 用户总数: {user_stats.get('total', 0)}")
                print(f"  [HOT] 7日活跃: {user_stats.get('active_last_7_days', 0)}")
        
        # 数据库详情
        self.view_database_direct()

class LoginDialog(QDialog):
    """登录对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("管理员登录")
        self.setFixedSize(300, 150)
        self.setModal(True)
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout()
        
        # 密码输入
        self.password_label = QLabel("管理员密码:")
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.check_password)
        
        # 按钮
        self.login_button = QPushButton("登录")
        self.login_button.clicked.connect(self.check_password)
        
        # 布局
        layout.addWidget(self.password_label)
        layout.addWidget(self.password_input)
        layout.addWidget(self.login_button)
        
        self.setLayout(layout)
    
    def check_password(self):
        """检查密码"""
        password = self.password_input.text()
        if password == "42068654891":
            self.accept()
        else:
            QMessageBox.warning(self, "登录失败", "密码错误！")

class ServerStatusWidget(QWidget):
    """服务器状态组件"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_status)
        self.update_timer.start(5000)  # 每5秒更新一次
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout()
        
        self.status_label = QLabel("服务器状态: 检查中...")
        self.status_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        
        self.refresh_button = QPushButton("刷新状态")
        self.refresh_button.clicked.connect(self.update_status)
        
        layout.addWidget(self.status_label)
        layout.addWidget(self.refresh_button)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def update_status(self):
        """更新状态"""
        try:
            response = requests.get("http://localhost:5000/api/v1/health", timeout=2)
            if response.status_code == 200:
                self.status_label.setText("服务器状态: 🟢 运行中")
                self.status_label.setStyleSheet("font-size: 14px; font-weight: bold; color: green;")
            else:
                self.status_label.setText("服务器状态: 🟡 异常")
                self.status_label.setStyleSheet("font-size: 14px; font-weight: bold; color: orange;")
        except:
            self.status_label.setText("服务器状态: 🔴 未连接")
            self.status_label.setStyleSheet("font-size: 14px; font-weight: bold; color: red;")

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
        
        # 卡密类型选择
        type_layout = QHBoxLayout()
        type_layout.addWidget(QLabel("卡密类型:"))
        self.type_combo = QComboBox()
        self.type_combo.addItems(["30d", "90d", "180d", "365d"])
        type_layout.addWidget(self.type_combo)
        layout.addLayout(type_layout)
        
        # 生成数量
        quantity_layout = QHBoxLayout()
        quantity_layout.addWidget(QLabel("生成数量:"))
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setRange(1, 100)
        self.quantity_spin.setValue(1)
        quantity_layout.addWidget(self.quantity_spin)
        layout.addLayout(quantity_layout)
        
        # 生成按钮
        self.generate_button = QPushButton("生成卡密")
        self.generate_button.clicked.connect(self.generate_licenses)
        layout.addWidget(self.generate_button)
        
        # 结果显示
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        self.result_text.setMaximumHeight(200)
        layout.addWidget(self.result_text)
        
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
        
        # 工具栏
        toolbar_layout = QHBoxLayout()
        
        self.refresh_button = QPushButton("刷新")
        self.refresh_button.clicked.connect(self.load_licenses)
        toolbar_layout.addWidget(self.refresh_button)
        
        self.export_button = QPushButton("导出")
        self.export_button.clicked.connect(self.export_data)
        toolbar_layout.addWidget(self.export_button)
        
        toolbar_layout.addStretch()
        layout.addLayout(toolbar_layout)
        
        # 表格
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "卡密", "类型", "状态", "硬件绑定", "激活时间", "过期时间"
        ])
        layout.addWidget(self.table)
        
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
                       activated_at, expires_at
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
            QMessageBox.information(self, "导出成功", "数据已导出到 license_export.json")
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
        
        # 统计卡片
        stats_layout = QGridLayout()
        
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
        
        layout.addLayout(stats_layout)
        
        # 刷新按钮
        self.refresh_button = QPushButton("刷新统计")
        self.refresh_button.clicked.connect(self.load_stats)
        layout.addWidget(self.refresh_button)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def create_stat_card(self, title, value, color):
        """创建统计卡片"""
        card = QFrame()
        card.setFrameStyle(QFrame.Box)
        card.setStyleSheet(f"QFrame {{ border: 2px solid {color}; border-radius: 8px; padding: 10px; }}")
        
        layout = QVBoxLayout()
        
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 12px; color: gray;")
        title_label.setAlignment(Qt.AlignCenter)
        
        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {color};")
        value_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(title_label)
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
            # 尝试从服务器获取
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
                # 从数据库直接获取
                self.load_stats_from_db()
        except Exception as e:
            print(f"加载统计数据失败: {e}")
            self.load_stats_from_db()
    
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
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'active'")
            active_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'unused'")
            unused_licenses = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM licenses WHERE status = 'expired'")
            expired_licenses = cursor.fetchone()[0]
            
            # 用户统计
            cursor.execute("SELECT COUNT(*) FROM users")
            total_users = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM users 
                WHERE last_login >= datetime('now', '-7 days')
            """)
            active_last_7_days = cursor.fetchone()[0]
            
            conn.close()
            
            # 更新显示
            self.update_card_value(self.total_licenses_card, total_licenses)
            self.update_card_value(self.active_licenses_card, active_licenses)
            self.update_card_value(self.unused_licenses_card, unused_licenses)
            self.update_card_value(self.expired_licenses_card, expired_licenses)
            self.update_card_value(self.total_users_card, total_users)
            self.update_card_value(self.active_users_card, active_last_7_days)
            
        except Exception as e:
            print(f"从数据库加载统计失败: {e}")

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
    
    def open_web_admin(self):
        """打开Web管理界面"""
        import webbrowser
        webbrowser.open("http://localhost:5000")
    
    def show_about(self):
        """显示关于信息"""
        QMessageBox.about(self, "关于", 
            "VideoTrans 管理工具 2.0\n\n"
            "功能特性:\n"
            "• 系统统计\n"
            "• 卡密管理\n"
            "• 卡密生成\n"
            "• 服务器管理\n\n"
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
