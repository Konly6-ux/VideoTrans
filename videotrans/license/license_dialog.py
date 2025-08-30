#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 卡密验证对话框
"""

import sys
import os
from datetime import datetime, timedelta
import webbrowser

try:
    from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                                QLineEdit, QPushButton, QTextEdit, QProgressBar, 
                                QFrame, QGridLayout, QGroupBox, QMessageBox,
                                QApplication)
    from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
    from PyQt5.QtGui import QFont, QPixmap, QIcon
    PYQT_AVAILABLE = True
except ImportError:
    try:
        from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                                      QLineEdit, QPushButton, QTextEdit, QProgressBar, 
                                      QFrame, QGridLayout, QGroupBox, QMessageBox,
                                      QApplication)
        from PySide6.QtCore import Qt, QThread, Signal as pyqtSignal, QTimer
        from PySide6.QtGui import QFont, QPixmap, QIcon
        PYQT_AVAILABLE = True
    except ImportError:
        print("Neither PyQt5 nor PySide6 available for license dialog")
        
        # 创建占位符类
        class QThread:
            def __init__(self, *args, **kwargs): pass
            def start(self): pass
        class QDialog:
            def __init__(self, *args, **kwargs): pass
            def exec_(self): return 1
        pyqtSignal = lambda *args: lambda f: f

# 导入卡密管理器
try:
    from .license_manager import LicenseManager
except:
    try:
        from license_manager import LicenseManager
    except:
        print("LicenseManager not available")

class LicenseVerificationThread(QThread):
    """卡密验证线程"""
    finished = pyqtSignal(bool, str, int)  # 成功/失败, 消息, 剩余天数
    
    def __init__(self, license_manager, license_key=None):
        super().__init__()
        self.license_manager = license_manager
        self.license_key = license_key
    
    def run(self):
        try:
            print(f"[DEBUG] 验证线程开始，卡密: {self.license_key}")
            # 强制在线验证，禁用离线验证
            success, message, days_remaining = self.license_manager.verify_license(
                self.license_key, 
                allow_offline=False, 
                force_online=True
            )
            print(f"[DEBUG] 验证线程结果: {success}, {message}, {days_remaining}")
            self.finished.emit(success, message, days_remaining)
        except Exception as e:
            print(f"[DEBUG] 验证线程异常: {e}")
            self.finished.emit(False, f"验证过程中发生错误: {str(e)}", 0)

class LicenseDialog(QDialog):
    """卡密验证对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.license_manager = LicenseManager()
        self.verification_success = False
        self.verification_thread = None
        self.software_name = "VideoTrans"
        self.version = "1.0"
        
        # 初始化UI
        self.init_ui()
        
        # [FIX] 修复：初始化时检查缓存状态
        self.check_cache_status()
        
        # 自动验证
        self.auto_verify()
    
    def check_cache_status(self):
        """检查缓存状态并更新UI"""
        try:
            cached_data = self.license_manager.get_cached_license_info()
            has_cache = cached_data is not None and cached_data.get('license_key')
            
            # [FIX] 修复：离线验证按钮始终可用
            self.offline_button.setEnabled(True)
            
            if has_cache:
                self.info_text.setPlainText("检测到本地缓存，可以直接点击'离线验证'按钮进行验证")
            else:
                self.info_text.setPlainText("请输入卡密进行验证，或点击'离线验证'检查本地缓存")
                
        except Exception as e:
            print(f"[DEBUG] 检查缓存状态失败: {e}")
            # 即使检查失败，离线验证按钮也应该可用
            self.offline_button.setEnabled(True)
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle(f"{self.software_name} - 授权验证")
        self.setFixedSize(500, 650)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)
        
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题区域
        self.create_header(main_layout)
        
        # 卡密输入区域
        self.create_license_input(main_layout)
        
        # 状态显示区域
        self.create_status_area(main_layout)
        
        # 操作按钮区域
        self.create_buttons(main_layout)
        
        # 底部信息
        self.create_footer(main_layout)
        
        self.setLayout(main_layout)
        
        # 设置样式 - 完全覆盖全局样式
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa !important;
                font-family: "Microsoft YaHei", "微软雅黑", Arial, sans-serif !important;
                color: #495057 !important;
            }
            QGroupBox {
                font-weight: bold !important;
                border: 2px solid #dee2e6 !important;
                border-radius: 8px !important;
                margin-top: 10px !important;
                padding-top: 10px !important;
                background-color: white !important;
                color: #495057 !important;
            }
            QGroupBox::title {
                subcontrol-origin: margin !important;
                left: 10px !important;
                padding: 0 8px 0 8px !important;
                color: #495057 !important;
                background-color: white !important;
            }
            QLineEdit {
                padding: 8px 12px !important;
                border: 2px solid #ced4da !important;
                border-radius: 6px !important;
                font-size: 14px !important;
                background-color: white !important;
                color: #495057 !important;
            }
            QLineEdit:focus {
                border-color: #80bdff !important;
                outline: none !important;
            }
            QPushButton {
                padding: 10px 20px !important;
                border: none !important;
                border-radius: 6px !important;
                font-size: 14px !important;
                font-weight: bold !important;
                min-width: 100px !important;
                min-height: 20px !important;
                color: white !important;
            }
            QPushButton#primary {
                background-color: #007bff !important;
                color: white !important;
            }
            QPushButton#primary:hover {
                background-color: #0056b3 !important;
                color: white !important;
            }
            QPushButton#primary:pressed {
                background-color: #004085 !important;
                color: white !important;
            }
            QPushButton#secondary {
                background-color: #6c757d !important;
                color: white !important;
            }
            QPushButton#secondary:hover {
                background-color: #545b62 !important;
                color: white !important;
            }
            QPushButton#secondary:pressed {
                background-color: #3d4449 !important;
                color: white !important;
            }
            QPushButton#success {
                background-color: #28a745 !important;
                color: white !important;
            }
            QPushButton#success:hover {
                background-color: #1e7e34 !important;
                color: white !important;
            }
            QPushButton#success:pressed {
                background-color: #155724 !important;
                color: white !important;
            }
            QPushButton:disabled {
                background-color: #e9ecef !important;
                color: #6c757d !important;
            }
            QTextEdit {
                border: 2px solid #ced4da !important;
                border-radius: 6px !important;
                padding: 8px !important;
                background-color: white !important;
                font-family: "Consolas", "Monaco", monospace !important;
                font-size: 12px !important;
                color: #495057 !important;
            }
            QLabel {
                color: #495057 !important;
                background-color: transparent !important;
            }
            QLabel#title {
                font-size: 24px !important;
                font-weight: bold !important;
                color: #212529 !important;
            }
            QLabel#subtitle {
                font-size: 14px !important;
                color: #6c757d !important;
            }
            QLabel#status_success {
                color: #155724 !important;
                background-color: #d4edda !important;
                border: 1px solid #c3e6cb !important;
                border-radius: 4px !important;
                padding: 8px !important;
                font-weight: bold !important;
            }
            QLabel#status_error {
                color: #721c24 !important;
                background-color: #f8d7da !important;
                border: 1px solid #f5c6cb !important;
                border-radius: 4px !important;
                padding: 8px !important;
                font-weight: bold !important;
            }
            QLabel#status_warning {
                color: #856404 !important;
                background-color: #fff3cd !important;
                border: 1px solid #ffeaa7 !important;
                border-radius: 4px !important;
                padding: 8px !important;
                font-weight: bold !important;
            }
            QLabel#status_info {
                color: #0c5460 !important;
                background-color: #d1ecf1 !important;
                border: 1px solid #bee5eb !important;
                border-radius: 4px !important;
                padding: 8px !important;
                font-weight: bold !important;
            }
        """)
    
    def create_header(self, layout):
        """创建标题区域"""
        header_frame = QFrame()
        header_layout = QVBoxLayout()
        header_layout.setAlignment(Qt.AlignCenter)
        
        # 软件名称
        title_label = QLabel(self.software_name)
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title_label)
        
        # 版本信息
        subtitle_label = QLabel(f"版本 {self.version} - 授权验证")
        subtitle_label.setObjectName("subtitle")
        subtitle_label.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(subtitle_label)
        
        header_frame.setLayout(header_layout)
        layout.addWidget(header_frame)
    
    def create_license_input(self, layout):
        """创建卡密输入区域"""
        input_group = QGroupBox("🔑 卡密验证")
        input_layout = QVBoxLayout()
        
        # 卡密输入框
        self.license_input = QLineEdit()
        self.license_input.setPlaceholderText("请输入您的卡密（格式：Kun-XXXX-XXXX-XXXX）")
        self.license_input.textChanged.connect(self.on_license_input_changed)
        input_layout.addWidget(self.license_input)
        
        # 输入提示
        tip_label = QLabel("[TIP] 提示：首次使用需要输入卡密激活，激活后可离线验证")
        tip_label.setObjectName("subtitle")
        tip_label.setWordWrap(True)
        input_layout.addWidget(tip_label)
        
        input_group.setLayout(input_layout)
        layout.addWidget(input_group)
    
    def create_status_area(self, layout):
        """创建状态显示区域"""
        status_group = QGroupBox("[STATS] 验证状态")
        status_layout = QVBoxLayout()
        
        # 状态标签
        self.status_label = QLabel("⏳ 等待验证...")
        self.status_label.setWordWrap(True)
        status_layout.addWidget(self.status_label)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        status_layout.addWidget(self.progress_bar)
        
        # 详细信息
        self.info_text = QTextEdit()
        self.info_text.setMaximumHeight(120)
        self.info_text.setPlainText("请输入卡密进行验证，或点击'离线验证'检查本地缓存")
        status_layout.addWidget(self.info_text)
        
        status_group.setLayout(status_layout)
        layout.addWidget(status_group)
    
    def create_buttons(self, layout):
        """创建操作按钮"""
        button_layout = QHBoxLayout()
        
        # 验证按钮
        self.verify_button = QPushButton("[SEARCH] 验证卡密")
        self.verify_button.setObjectName("primary")
        self.verify_button.clicked.connect(self.verify_license)
        self.verify_button.setEnabled(False)
        button_layout.addWidget(self.verify_button)
        
        # 离线验证按钮
        self.offline_button = QPushButton("[MOBILE] 离线验证")
        self.offline_button.setObjectName("secondary")
        self.offline_button.clicked.connect(self.verify_offline)
        button_layout.addWidget(self.offline_button)
        
        # 清除缓存按钮
        self.clear_button = QPushButton("🗑️ 清除缓存")
        self.clear_button.setObjectName("secondary")
        self.clear_button.clicked.connect(self.clear_cache)
        button_layout.addWidget(self.clear_button)
        
        layout.addLayout(button_layout)
        
        # 确认/取消按钮
        confirm_layout = QHBoxLayout()
        
        self.ok_button = QPushButton("[OK] 开始使用")
        self.ok_button.setObjectName("success")
        self.ok_button.clicked.connect(self.activate_and_accept)
        self.ok_button.setEnabled(False)
        confirm_layout.addWidget(self.ok_button)
        
        self.cancel_button = QPushButton("[ERROR] 退出程序")
        self.cancel_button.setObjectName("secondary")
        self.cancel_button.clicked.connect(self.reject)
        confirm_layout.addWidget(self.cancel_button)
        
        layout.addLayout(confirm_layout)
    
    def create_footer(self, layout):
        """创建底部信息"""
        footer_layout = QHBoxLayout()
        
        # 技术支持
        support_label = QLabel("📞 技术支持: support@videotrans.com")
        support_label.setObjectName("subtitle")
        footer_layout.addWidget(support_label)
        
        footer_layout.addStretch()
        
        # 版权信息
        copyright_label = QLabel("© 2024 VideoTrans")
        copyright_label.setObjectName("subtitle")
        footer_layout.addWidget(copyright_label)
        
        layout.addLayout(footer_layout)
    
    def on_license_input_changed(self):
        """卡密输入变化时的处理"""
        license_key = self.license_input.text().strip()
        
        # 检查是否有本地缓存
        cached_data = self.license_manager.get_cached_license_info()
        has_cache = cached_data is not None and cached_data.get('license_key')
        
        # 更严格的格式验证
        is_valid_format = False
        if len(license_key) >= 10 and 'Kun-' in license_key:
            # 检查是否是掩码格式（包含*）
            if '*' in license_key:
                is_valid_format = True
            else:
                # 检查完整格式: Kun-{类型}-{时间戳}-{8位随机字符}
                parts = license_key.split('-')
                if len(parts) >= 4:
                    # 检查时间戳部分（应该是14位数字）
                    timestamp_part = parts[2] if len(parts) > 2 else ""
                    # 检查随机字符部分（应该是8位）
                    random_part = parts[3] if len(parts) > 3 else ""
                    if len(timestamp_part) == 14 and timestamp_part.isdigit() and len(random_part) == 8:
                        is_valid_format = True
        
        # [FIX] 修复：如果有本地缓存，允许直接点击离线验证
        # 如果有缓存，离线验证按钮始终可用
        self.offline_button.setEnabled(True)
        
        # 验证按钮的启用逻辑
        self.verify_button.setEnabled(is_valid_format)
        
        # [FIX] 修复：如果有缓存，显示提示信息
        if has_cache:
            self.info_text.setPlainText("检测到本地缓存，可以直接点击'离线验证'按钮进行验证")
        else:
            self.info_text.setPlainText("请输入卡密进行验证，或点击'离线验证'检查本地缓存")
    
    def auto_verify(self):
        """自动验证（启动时检查缓存）"""
        try:
            # 首先检查缓存
            cached_data = self.license_manager.get_cached_license_info()
            if cached_data:
                # 检查缓存是否过期
                cached_time = datetime.fromisoformat(cached_data.get('cached_at', '2000-01-01'))
                if datetime.utcnow() - cached_time < timedelta(hours=24):  # 24小时缓存
                    remaining_days = cached_data.get('remaining_days', 0)
                    self.update_status(True, "缓存验证通过", remaining_days)
                    # 如果剩余天数少于7天，显示续费提醒
                    if remaining_days <= 7:
                        self.show_renewal_reminder(remaining_days)
                    return
            
            # 如果没有有效缓存，显示需要验证
            self.update_status(False, "需要验证卡密", 0)
                
        except Exception as e:
            self.update_status(False, f"自动验证失败: {str(e)}", 0)
    
    def verify_license(self):
        """验证卡密"""
        license_key = self.license_input.text().strip()
        print(f"[DEBUG] 验证卡密: '{license_key}'")
        print(f"[DEBUG] 卡密长度: {len(license_key)}")
        
        # 如果输入的是掩码卡密，使用缓存的原始卡密
        if '*' in license_key and hasattr(self, 'cached_license_key'):
            license_key = self.cached_license_key
            print(f"[DEBUG] 使用缓存的原始卡密: '{license_key}'")
        else:
            # 如果用户输入了新的卡密，清除缓存的卡密
            if hasattr(self, 'cached_license_key'):
                delattr(self, 'cached_license_key')
            if hasattr(self, 'current_license_key'):
                delattr(self, 'current_license_key')
        
        if not license_key:
            QMessageBox.warning(self, "警告", "请输入卡密")
            return
        
        self.set_verification_state(True)
        
        # 创建验证线程
        self.verification_thread = LicenseVerificationThread(self.license_manager, license_key)
        self.verification_thread.finished.connect(self.on_verification_finished)
        print(f"[DEBUG] 启动验证线程，卡密: {license_key}")
        self.verification_thread.start()
    
    def verify_offline(self):
        """离线验证"""
        self.set_verification_state(True)
        
        # 创建离线验证线程
        self.verification_thread = LicenseVerificationThread(self.license_manager)
        self.verification_thread.finished.connect(self.on_verification_finished)
        self.verification_thread.start()
    
    def on_verification_finished(self, success, message, days_remaining):
        """验证完成的处理"""
        print(f"[DEBUG] 验证完成回调: {success}, {message}, {days_remaining}")
        self.set_verification_state(False)
        self.update_status(success, message, days_remaining)
        
        if success:
            # 设置验证成功标志
            self.verification_success = True
            
            # 验证成功，显示续费提醒（如果需要）
            if days_remaining <= 7:
                self.show_renewal_reminder(days_remaining)
            
            # 保存当前验证的卡密，用于后续激活
            self.current_license_key = self.license_input.text().strip()
        else:
            # 设置验证失败标志
            self.verification_success = False
    
    def set_verification_state(self, verifying):
        """设置验证状态"""
        self.verify_button.setEnabled(not verifying)
        self.offline_button.setEnabled(not verifying)
        self.license_input.setEnabled(not verifying)
        self.progress_bar.setVisible(verifying)
        
        if verifying:
            self.progress_bar.setRange(0, 0)  # 无限进度条
            self.status_label.setText("[REFRESH] 验证中，请稍候...")
            self.info_text.append(f"[{datetime.now().strftime('%H:%M:%S')}] 开始验证卡密...")
        else:
            self.progress_bar.setVisible(False)
    
    def update_status(self, success, message, days_remaining):
        """更新状态显示"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        if success:
            self.status_label.setText(f"[OK] 验证成功！剩余 {days_remaining} 天")
            self.status_label.setObjectName("status_success")
            self.ok_button.setEnabled(True)
            self.info_text.append(f"[{timestamp}] [OK] {message}")
            if days_remaining <= 7:
                self.info_text.append(f"[{timestamp}] [WARN] 卡密即将到期，请及时续费")
        elif success is False:
            self.status_label.setText(f"[ERROR] 验证失败")
            self.status_label.setObjectName("status_error")
            self.ok_button.setEnabled(False)
            self.info_text.append(f"[{timestamp}] [ERROR] {message}")
        else:  # None表示网络错误等
            self.status_label.setText(f"[WARN] 网络错误")
            self.status_label.setObjectName("status_warning")
            self.ok_button.setEnabled(False)
            self.info_text.append(f"[{timestamp}] [WARN] {message}")
        
        # 刷新样式
        self.status_label.style().polish(self.status_label)
    
    def load_cached_info(self):
        """加载缓存信息"""
        try:
            cached_info = self.license_manager.get_cached_license_info()
            if cached_info:
                license_key = cached_info.get('license_key', '')
                if license_key:
                    # 保存原始卡密用于验证
                    self.cached_license_key = license_key
                    
                    # 显示卡密的前几位和后几位，中间用*代替
                    if len(license_key) > 8:
                        masked_key = license_key[:4] + '*' * (len(license_key) - 8) + license_key[-4:]
                    else:
                        masked_key = license_key
                    
                    self.license_input.setText(masked_key)
                    self.info_text.append(f"发现缓存的卡密信息: {masked_key}")
                    
                    expires_at = cached_info.get('expires_at', '')
                    if expires_at:
                        self.info_text.append(f"过期时间: {expires_at}")
        except Exception as e:
            self.info_text.append(f"加载缓存信息失败: {str(e)}")
    
    def clear_cache(self):
        """清除缓存"""
        if QMessageBox.question(self, "确认", "确定要清除所有缓存数据吗？\n清除后需要重新输入卡密验证。") == QMessageBox.Yes:
            if self.license_manager.clear_cache():
                self.license_input.clear()
                self.info_text.append(f"[{datetime.now().strftime('%H:%M:%S')}] 🗑️ 缓存已清除")
                self.status_label.setText("⏳ 等待验证...")
                self.status_label.setObjectName("")
                self.status_label.style().polish(self.status_label)
                self.ok_button.setEnabled(False)
                QMessageBox.information(self, "成功", "缓存已清除")
            else:
                QMessageBox.warning(self, "错误", "清除缓存失败")
    
    def activate_and_accept(self):
        """激活卡密并接受"""
        # 优先使用当前验证的卡密，如果没有则使用缓存的卡密
        license_key = None
        if hasattr(self, 'current_license_key') and self.current_license_key:
            license_key = self.current_license_key
        elif hasattr(self, 'cached_license_key') and self.cached_license_key:
            license_key = self.cached_license_key
        
        if license_key:
            try:
                # 检查卡密是否已经验证成功
                if hasattr(self, 'verification_success') and self.verification_success:
                    # 如果验证已经成功，直接激活（无论是否已激活）
                    success, message = self.license_manager.activate_license(license_key)
                    if success:
                        QMessageBox.information(self, "✅ 激活成功", f"卡密激活成功！\n{message}")
                        self.accept()
                    else:
                        # 如果激活失败，但验证成功，可能是已激活状态，直接进入主程序
                        QMessageBox.information(self, "✅ 验证通过", "卡密验证已通过，直接进入主程序")
                        self.accept()
                else:
                    # 如果验证未成功，尝试激活
                    success, message = self.license_manager.activate_license(license_key)
                    if success:
                        QMessageBox.information(self, "✅ 激活成功", f"卡密激活成功！\n{message}")
                        self.accept()
                    else:
                        QMessageBox.warning(self, "❌ 激活失败", f"卡密激活失败：\n{message}")
            except Exception as e:
                # 如果激活过程中出现异常，但验证成功，直接进入主程序
                if hasattr(self, 'verification_success') and self.verification_success:
                    QMessageBox.information(self, "✅ 验证通过", "卡密验证已通过，直接进入主程序")
                    self.accept()
                else:
                    QMessageBox.critical(self, "❌ 激活异常", f"激活过程中发生错误：\n{str(e)}")
        else:
            # 如果没有卡密，直接接受（可能是缓存验证）
            self.accept()
    
    def show_renewal_reminder(self, days_remaining):
        """显示续费提醒"""
        if days_remaining <= 0:
            title = "卡密已过期"
            message = "您的卡密已过期，无法继续使用软件。\n请购买新的卡密以继续使用。"
        elif days_remaining <= 3:
            title = "卡密即将过期"
            message = f"您的卡密将在 {days_remaining} 天后过期。\n为避免影响使用，请及时续费。"
        elif days_remaining <= 7:
            title = "续费提醒"
            message = f"您的卡密将在 {days_remaining} 天后过期。\n建议提前购买新卡密以确保不间断使用。"
        else:
            return
        
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(QMessageBox.Warning if days_remaining > 0 else QMessageBox.Critical)
        msg_box.addButton("知道了", QMessageBox.AcceptRole)
        msg_box.exec_()

def show_license_dialog(parent=None, software_name="VideoTrans", version="1.0", license_manager=None):
    """显示卡密验证对话框"""
    if not PYQT_AVAILABLE:
        print("PyQt5/PySide6 not available, skipping license verification")
        return True
    
    # 检查是否已有QApplication实例
    app = QApplication.instance()
    app_created_here = False
    
    if not app:
        app = QApplication(sys.argv)
        app_created_here = True
        print("[OK] 创建了新的QApplication实例用于授权验证")
    else:
        print("[OK] 使用现有的QApplication实例")
    
    try:
        dialog = LicenseDialog(parent)
        
        # 如果对话框被拒绝（用户点击取消或关闭），退出程序
        result = dialog.exec_()
        
        # 调试信息
        print(f"[DEBUG] 授权验证对话框结果: {result}")
        print(f"[DEBUG] QDialog.Accepted: {QDialog.Accepted}")
        
        if result != QDialog.Accepted:
            print("[DEBUG] 用户取消或关闭了授权验证对话框")
            return False
        
        print("[DEBUG] 用户确认了授权验证")
        return True
        
    finally:
        # 如果是在这里创建的QApplication，不要退出它，让主程序继续使用
        # 但是要标记为已创建，避免主程序重复创建
        if app_created_here:
            print("[OK] 授权验证完成，QApplication实例将被主程序继续使用")
        pass