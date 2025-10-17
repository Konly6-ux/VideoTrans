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
        
        # [FIX] 修复：初始化时检查缓存状态
        self.check_cache_status()
        
        # 初始化UI
        self.init_ui()
        
        # [FIX] 修复：自动验证缓存的卡密
        self.auto_verify()
    
    def check_cache_status(self):
        """检查缓存状态并更新UI"""
        try:
            cached_data = self.license_manager.get_cached_license_info()
            has_cache = cached_data is not None and cached_data.get('license_key')
            
            if has_cache:
                # [FIX] 修复：自动填充缓存的卡密
                self.cached_license_key = cached_data.get('license_key', '')
                self.current_license_key = self.cached_license_key
                
                # 显示掩码卡密
                masked_key = self._mask_license_key(self.cached_license_key)
                self.license_input.setText(masked_key)
                
                print(f"[DEBUG] 检测到缓存卡密: {masked_key}")
                print(f"[DEBUG] 原始卡密长度: {len(self.cached_license_key)}")
                
                if hasattr(self, 'info_text'):
                    self.info_text.setPlainText("检测到本地缓存，可以直接点击'离线验证'按钮进行验证")
            else:
                print("[DEBUG] 未检测到缓存卡密")
                if hasattr(self, 'info_text'):
                    self.info_text.setPlainText("请输入卡密进行验证，或点击'离线验证'检查本地缓存")
                
        except Exception as e:
            print(f"[DEBUG] 检查缓存状态失败: {e}")
            if hasattr(self, 'info_text'):
                self.info_text.setPlainText("缓存检查失败，请手动输入卡密进行验证")
    
    def _mask_license_key(self, license_key: str) -> str:
        """掩码卡密显示"""
        if not license_key or len(license_key) < 8:
            return license_key
        
        # 保留前4位和后4位，中间用*替换
        return license_key[:4] + '*' * (len(license_key) - 8) + license_key[-4:]
    
    def on_license_input_changed(self, text: str):
        """卡密输入变化时的处理"""
        # 如果用户输入了卡密，启用验证连接按钮
        if text and text.strip():
            self.verify_button.setEnabled(True)
        else:
            self.verify_button.setEnabled(False)
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle(f"{self.software_name} v{self.version} - 许可证验证")
        self.setFixedSize(500, 400)
        
        # 主布局
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel(f"{self.software_name} v{self.version}")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title_label)
        
        # 卡密输入
        input_layout = QHBoxLayout()
        input_label = QLabel("许可证密钥:")
        self.license_input = QLineEdit()
        self.license_input.setPlaceholderText("请输入许可证密钥")
        self.license_input.setEchoMode(QLineEdit.Password)
        self.license_input.textChanged.connect(self.on_license_input_changed)
        input_layout.addWidget(input_label)
        input_layout.addWidget(self.license_input)
        layout.addLayout(input_layout)
        
        # 按钮布局
        button_layout = QHBoxLayout()
        
        # 离线验证按钮 - 始终可用
        self.offline_button = QPushButton("离线验证")
        self.offline_button.clicked.connect(self.verify_offline)
        self.offline_button.setEnabled(True)  # 始终可用
        
        self.verify_button = QPushButton("验证连接")
        self.verify_button.clicked.connect(self.verify_license)
        # 初始状态：禁用，等用户输入卡密后启用
        self.verify_button.setEnabled(False)
        
        self.test_button = QPushButton("测试连接")
        self.test_button.clicked.connect(self.test_connection)
        self.test_button.setEnabled(True)  # 始终可用
        
        button_layout.addWidget(self.offline_button)
        button_layout.addWidget(self.verify_button)
        button_layout.addWidget(self.test_button)
        layout.addLayout(button_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # 状态标签
        self.status_label = QLabel("请输入许可证密钥进行验证")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        # 信息文本框
        self.info_text = QTextEdit()
        self.info_text.setMaximumHeight(150)
        self.info_text.setReadOnly(True)
        layout.addWidget(self.info_text)
        
        # 确定和取消按钮
        dialog_buttons = QHBoxLayout()
        self.ok_button = QPushButton("确定")
        self.ok_button.clicked.connect(self.accept)
        self.ok_button.setEnabled(False)  # 初始禁用
        
        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.reject)
        
        dialog_buttons.addWidget(self.ok_button)
        dialog_buttons.addWidget(self.cancel_button)
        layout.addLayout(dialog_buttons)
        
        self.setLayout(layout)
        

        
        # [FIX] 修复：初始化完成后再次检查缓存状态
        self.check_cache_status()
    
    def auto_verify(self):
        """自动验证缓存的卡密"""
        try:
            cached_data = self.license_manager.get_cached_license_info()
            if cached_data and cached_data.get('license_key'):
                print("[DEBUG] 自动验证缓存的卡密")
                self.verify_offline()
        except Exception as e:
            print(f"[DEBUG] 自动验证失败: {e}")
    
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
        print("[DEBUG] 开始离线验证")
        self.set_verification_state(True)
        
        # 创建离线验证线程
        self.verification_thread = LicenseVerificationThread(self.license_manager)
        self.verification_thread.finished.connect(self.on_verification_finished)
        self.verification_thread.start()
    
    def test_connection(self):
        """测试连接"""
        print("[DEBUG] 测试连接")
        try:
            # 尝试连接服务器
            success, message = self.license_manager.test_connection()
            if success:
                QMessageBox.information(self, "连接测试", "连接成功！")
            else:
                QMessageBox.warning(self, "连接测试", f"连接失败：{message}")
        except Exception as e:
            QMessageBox.critical(self, "连接测试", f"测试失败：{str(e)}")
    
    def on_verification_finished(self, success, message, days_remaining):
        """验证完成的处理"""
        print(f"[DEBUG] 验证完成: {success}, {message}, {days_remaining}")
        self.set_verification_state(False)
        self.update_status(success, message, days_remaining)
        
        if success:
            self.verification_success = True
            self.ok_button.setEnabled(True)
            # 验证成功，显示续费提醒（如果需要）
            if days_remaining <= 7:
                self.show_renewal_reminder(days_remaining)
        else:
            self.verification_success = False
            self.ok_button.setEnabled(False)
    
    def set_verification_state(self, verifying):
        """设置验证状态"""
        self.verify_button.setEnabled(not verifying)
        self.offline_button.setEnabled(not verifying)
        self.test_button.setEnabled(not verifying)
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
        if success:
            self.status_label.setText(f"✅ 验证成功！剩余天数: {days_remaining}")
            self.info_text.append(f"[{datetime.now().strftime('%H:%M:%S')}] ✅ 验证成功: {message}")
        else:
            self.status_label.setText(f"❌ 验证失败: {message}")
            self.info_text.append(f"[{datetime.now().strftime('%H:%M:%S')}] ❌ 验证失败: {message}")
    
    def show_renewal_reminder(self, days_remaining):
        """显示续费提醒"""
        if days_remaining <= 0:
            QMessageBox.warning(self, "许可证过期", 
                              "您的许可证已过期，请及时续费以继续使用软件功能。")
        elif days_remaining <= 7:
            QMessageBox.information(self, "续费提醒", 
                                  f"您的许可证将在{days_remaining}天后过期，建议及时续费。")
    
    def accept(self):
        """确定按钮处理"""
        if self.verification_success:
            super().accept()
        else:
            QMessageBox.warning(self, "警告", "请先完成许可证验证")
    
    def reject(self):
        """取消按钮处理"""
        if self.verification_success:
            super().reject()
        else:
            # 如果验证失败，直接退出程序
            QApplication.quit()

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