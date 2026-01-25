#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 卡密验证对话框（优化版 v2）
- 精美的 UI 设计
- 验证成功绿色氛围光，3秒后进入主程序
- 验证失败红色氛围光，不允许进入
- 兼容老用户卡密
"""

import sys
import os
from datetime import datetime, timedelta

try:
    from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                                QLineEdit, QPushButton, QTextEdit, QProgressBar, 
                                QMessageBox, QApplication, QFrame, QGraphicsDropShadowEffect)
    from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer, QPropertyAnimation, QEasingCurve
    from PyQt5.QtGui import QFont, QColor, QPalette
    PYQT_AVAILABLE = True
except ImportError:
    try:
        from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                                      QLineEdit, QPushButton, QTextEdit, QProgressBar, 
                                      QMessageBox, QApplication, QFrame, QGraphicsDropShadowEffect)
        from PySide6.QtCore import Qt, QThread, Signal as pyqtSignal, QTimer, QPropertyAnimation, QEasingCurve
        from PySide6.QtGui import QFont, QColor, QPalette
        PYQT_AVAILABLE = True
    except ImportError:
        print("[WARN] Neither PyQt5 nor PySide6 available for license dialog")
        PYQT_AVAILABLE = False
        
        class QThread:
            def __init__(self, *args, **kwargs): pass
            def start(self): pass
        class QDialog:
            def __init__(self, *args, **kwargs): pass
            def exec_(self): return 1
            Accepted = 1
        pyqtSignal = lambda *args: lambda f: f

# 导入卡密管理器
try:
    from .license_manager import LicenseManager
except:
    try:
        from license_manager import LicenseManager
    except:
        print("[WARN] LicenseManager not available")
        LicenseManager = None


class LicenseVerificationThread(QThread):
    """卡密验证线程"""
    finished = pyqtSignal(bool, str, int)  # 成功/失败, 消息, 剩余天数
    
    def __init__(self, license_manager, license_key: str):
        super().__init__()
        self.license_manager = license_manager
        self.license_key = license_key
    
    def run(self):
        try:
            print(f"[DEBUG] 验证线程开始，卡密: {self.license_key[:4] if len(self.license_key) > 4 else '****'}***")
            # 强制云端验证
            success, message, days_remaining = self.license_manager.verify_license_cloud(self.license_key)
            print(f"[DEBUG] 验证结果: {success}, {message}, {days_remaining}")
            self.finished.emit(success, message, days_remaining)
        except Exception as e:
            print(f"[ERROR] 验证线程异常: {e}")
            self.finished.emit(False, f"验证过程中发生错误: {str(e)}", 0)


class LicenseDialog(QDialog):
    """卡密验证对话框（优化版 v2）"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        if LicenseManager is None:
            print("[ERROR] LicenseManager 不可用")
            return
        
        self.license_manager = LicenseManager()
        self.verification_success = False
        self.verification_thread = None
        self.software_name = "Mimi定制版"
        self.version = self.license_manager.software_version
        self.cached_license_key = None
        self.countdown_timer = None
        self.countdown_seconds = 3
        
        # 初始化UI
        self.init_ui()
        
        # 检查并加载缓存的卡密
        self.load_cached_license()
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle(f"{self.software_name} - 许可证验证")
        self.setFixedSize(520, 480)  # 稍微增大窗口尺寸
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        
        # 设置全局字体
        app_font = QFont("Microsoft YaHei UI", 10)  # 使用微软雅黑
        app_font.setStyleStrategy(QFont.PreferAntialias)
        self.setFont(app_font)
        
        # 主容器样式（默认状态）
        self.default_style = """
            QDialog {
                background-color: #f5f7fa;
                border: 3px solid #e0e6ed;
                border-radius: 12px;
            }
        """
        
        # 成功状态样式（绿色氛围光）
        self.success_style = """
            QDialog {
                background-color: #f0fff4;
                border: 3px solid #48c774;
                border-radius: 12px;
            }
        """
        
        # 失败状态样式（红色氛围光）
        self.error_style = """
            QDialog {
                background-color: #fff5f5;
                border: 3px solid #f14668;
                border-radius: 12px;
            }
        """
        
        self.setStyleSheet(self.default_style)
        
        # 主布局
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(35, 20, 35, 20)
        
        # 主标题 - 简洁显示"定制"
        title_label = QLabel("定制")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont("Microsoft YaHei UI", 28, QFont.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                padding: 10px;
                background-color: transparent;
            }
        """)
        title_label.setMinimumHeight(60)
        title_label.raise_()  # 确保在最上层
        layout.addWidget(title_label)
        
        # 版本信息
        version_label = QLabel(f"版本 {self.version}")
        version_label.setAlignment(Qt.AlignCenter)
        version_font = QFont("Microsoft YaHei UI", 10)
        version_label.setFont(version_font)
        version_label.setStyleSheet("color: #95a5a6; padding: 2px; background-color: transparent;")
        layout.addWidget(version_label)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #ecf0f1; border: none; height: 1px;")
        layout.addWidget(line)
        
        # 卡密输入区域
        input_frame = QFrame()
        input_layout = QVBoxLayout(input_frame)
        input_layout.setSpacing(10)
        
        input_label = QLabel("许可证密钥")
        input_label_font = QFont("Microsoft YaHei UI", 12, QFont.Medium)
        input_label.setFont(input_label_font)
        input_label.setStyleSheet("color: #34495e; padding: 2px;")
        input_layout.addWidget(input_label)
        
        # 输入框
        self.license_input = QLineEdit()
        self.license_input.setPlaceholderText("请输入许可证密钥，例如: Kun-XXXXXX-XXXXXX")
        input_font = QFont("Consolas", 12)  # 使用等宽字体显示卡密
        self.license_input.setFont(input_font)
        self.license_input.setStyleSheet("""
            QLineEdit {
                padding: 14px 16px;
                color: #2c3e50;
                border: 2px solid #dfe6e9;
                border-radius: 8px;
                background-color: #ffffff;
                selection-background-color: #3498db;
            }
            QLineEdit:focus {
                border-color: #3498db;
                background-color: #ffffff;
            }
            QLineEdit::placeholder {
                color: #b2bec3;
            }
        """)
        self.license_input.textChanged.connect(self.on_license_input_changed)
        self.license_input.returnPressed.connect(self.verify_license)
        input_layout.addWidget(self.license_input)
        
        layout.addWidget(input_frame)
        
        # 验证按钮
        self.verify_button = QPushButton("🔐 验证并登录")
        button_font = QFont("Microsoft YaHei UI", 14, QFont.Bold)
        self.verify_button.setFont(button_font)
        self.verify_button.setMinimumHeight(50)
        self.verify_button.setStyleSheet("""
            QPushButton {
                padding: 12px 40px;
                color: white;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3498db, stop:1 #2980b9);
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2980b9, stop:1 #21618c);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #21618c, stop:1 #1a5276);
            }
            QPushButton:disabled {
                background: #bdc3c7;
                color: #7f8c8d;
            }
        """)
        self.verify_button.clicked.connect(self.verify_license)
        self.verify_button.setEnabled(False)
        layout.addWidget(self.verify_button)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: none;
                border-radius: 4px;
                background-color: #ecf0f1;
                height: 8px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #3498db, stop:1 #9b59b6);
                border-radius: 4px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # 状态标签
        self.status_label = QLabel("请输入许可证密钥")
        self.status_label.setAlignment(Qt.AlignCenter)
        status_font = QFont("Microsoft YaHei UI", 12)
        self.status_label.setFont(status_font)
        self.status_label.setStyleSheet("color: #7f8c8d; padding: 8px;")
        self.status_label.setMinimumHeight(35)
        layout.addWidget(self.status_label)
        
        # 信息文本框
        self.info_text = QTextEdit()
        self.info_text.setMaximumHeight(100)
        self.info_text.setReadOnly(True)
        info_font = QFont("Microsoft YaHei UI", 9)
        self.info_text.setFont(info_font)
        self.info_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ecf0f1;
                border-radius: 6px;
                background-color: #fafbfc;
                color: #636e72;
                padding: 10px;
                line-height: 1.4;
            }
        """)
        layout.addWidget(self.info_text)
        
        # 底部按钮区域
        button_frame = QFrame()
        button_layout = QHBoxLayout(button_frame)
        button_layout.setContentsMargins(0, 10, 0, 0)
        
        self.cancel_button = QPushButton("退出程序")
        cancel_font = QFont("Microsoft YaHei UI", 11)
        self.cancel_button.setFont(cancel_font)
        self.cancel_button.setMinimumHeight(40)
        self.cancel_button.setStyleSheet("""
            QPushButton {
                padding: 10px 30px;
                color: #636e72;
                background-color: #f1f2f6;
                border: 1px solid #dfe6e9;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #dfe6e9;
                color: #2d3436;
            }
        """)
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.cancel_button)
        button_layout.addStretch()
        
        layout.addWidget(button_frame)
        
        self.setLayout(layout)
    
    def load_cached_license(self):
        """加载缓存的卡密（老用户自动填充）"""
        try:
            cached_data = self.license_manager.get_cached_license_info()
            if cached_data and cached_data.get('license_key'):
                self.cached_license_key = cached_data['license_key']
                # 自动填充卡密
                self.license_input.setText(self.cached_license_key)
                self.info_text.append(f"[{self._get_time()}] ✓ 检测到本地缓存，已自动填充卡密")
                
                # 检查缓存的过期时间
                expires_at_str = cached_data.get('expires_at')
                if expires_at_str:
                    try:
                        expires_at = datetime.fromisoformat(expires_at_str)
                        remaining_days = max(0, (expires_at - datetime.utcnow()).days)
                        if remaining_days > 0:
                            self.info_text.append(f"[{self._get_time()}] 📅 缓存显示剩余 {remaining_days} 天")
                        else:
                            self.info_text.append(f"[{self._get_time()}] ⚠️ 缓存显示卡密可能已过期，请验证")
                    except:
                        pass
                
                self.info_text.append(f"[{self._get_time()}] 点击「验证并登录」进行云端验证")
            else:
                self.info_text.append(f"[{self._get_time()}] 请输入许可证密钥进行验证")
        except Exception as e:
            print(f"[WARN] 加载缓存失败: {e}")
            self.info_text.append(f"[{self._get_time()}] 请输入许可证密钥进行验证")
    
    def _get_time(self) -> str:
        """获取当前时间字符串"""
        return datetime.now().strftime('%H:%M:%S')
    
    def on_license_input_changed(self, text: str):
        """卡密输入变化时的处理"""
        has_input = bool(text and text.strip())
        self.verify_button.setEnabled(has_input)
        
        # 重置为默认样式
        self.setStyleSheet(self.default_style)
        
        if has_input:
            self.status_label.setText("点击「验证并登录」进行验证")
            self.status_label.setStyleSheet("color: #3498db; padding: 8px;")
        else:
            self.status_label.setText("请输入许可证密钥")
            self.status_label.setStyleSheet("color: #7f8c8d; padding: 8px;")
    
    def verify_license(self):
        """验证卡密"""
        license_key = self.license_input.text().strip()
        
        if not license_key:
            QMessageBox.warning(self, "提示", "请输入许可证密钥")
            return
        
        self.info_text.append(f"[{self._get_time()}] 🔄 正在连接验证服务器...")
        self.set_verification_state(True)
        
        # 创建验证线程
        self.verification_thread = LicenseVerificationThread(self.license_manager, license_key)
        self.verification_thread.finished.connect(self.on_verification_finished)
        self.verification_thread.start()
    
    def on_verification_finished(self, success: bool, message: str, days_remaining: int):
        """验证完成的处理"""
        self.set_verification_state(False)
        
        if success:
            self.verification_success = True
            
            # 设置绿色氛围光
            self.setStyleSheet(self.success_style)
            
            # 更新状态
            self.status_label.setText(f"✅ 验证成功！剩余 {days_remaining} 天")
            self.status_label.setStyleSheet("""
                color: #27ae60; 
                font-weight: bold; 
                padding: 8px;
            """)
            
            self.info_text.append(f"[{self._get_time()}] ✅ {message}")
            self.info_text.append(f"[{self._get_time()}] 📅 许可证有效期剩余 {days_remaining} 天")
            
            # 显示续费提醒
            if days_remaining <= 7:
                self.info_text.append(f"[{self._get_time()}] ⚠️ 许可证即将到期，请及时续费")
            
            # 禁用按钮，开始倒计时
            self.verify_button.setEnabled(False)
            self.cancel_button.setEnabled(False)
            self.license_input.setEnabled(False)
            
            # 开始3秒倒计时
            self.countdown_seconds = 3
            self.update_countdown()
            self.countdown_timer = QTimer()
            self.countdown_timer.timeout.connect(self.update_countdown)
            self.countdown_timer.start(1000)
            
        else:
            self.verification_success = False
            
            # 设置红色氛围光
            self.setStyleSheet(self.error_style)
            
            # 更新状态
            self.status_label.setText("❌ 验证失败")
            self.status_label.setStyleSheet("""
                color: #e74c3c; 
                font-weight: bold; 
                padding: 8px;
            """)
            
            self.info_text.append(f"[{self._get_time()}] ❌ {message}")
            
            # 显示错误提示
            QMessageBox.warning(self, "验证失败", message)
    
    def update_countdown(self):
        """更新倒计时"""
        if self.countdown_seconds > 0:
            self.info_text.append(f"[{self._get_time()}] 🚀 {self.countdown_seconds} 秒后进入主程序...")
            self.countdown_seconds -= 1
        else:
            if self.countdown_timer:
                self.countdown_timer.stop()
            self.accept()
    
    def set_verification_state(self, verifying: bool):
        """设置验证状态"""
        self.verify_button.setEnabled(not verifying)
        self.license_input.setEnabled(not verifying)
        self.cancel_button.setEnabled(not verifying)
        self.progress_bar.setVisible(verifying)
        
        if verifying:
            self.progress_bar.setRange(0, 0)  # 无限进度条
            self.status_label.setText("🔄 正在验证，请稍候...")
            self.status_label.setStyleSheet("color: #f39c12; padding: 8px;")
            self.verify_button.setText("验证中...")
            # 重置为默认样式
            self.setStyleSheet(self.default_style)
        else:
            self.verify_button.setText("🔐 验证并登录")
    
    def accept(self):
        """确定按钮处理"""
        if self.verification_success:
            super().accept()
        else:
            QMessageBox.warning(self, "提示", "请先完成许可证验证")
    
    def reject(self):
        """取消按钮处理 - 直接退出程序"""
        if self.verification_success:
            # 如果已验证成功，允许关闭
            super().reject()
            return
        
        reply = QMessageBox.question(
            self, "确认退出",
            "未完成许可证验证，确定要退出程序吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            QApplication.quit()
            sys.exit(0)
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        if not self.verification_success:
            event.ignore()
            self.reject()
        else:
            event.accept()


def show_license_dialog(parent=None, software_name="Mimi定制版", version="1.0", license_manager=None):
    """显示卡密验证对话框"""
    if not PYQT_AVAILABLE:
        print("[WARN] PyQt5/PySide6 not available, skipping license verification")
        return True
    
    app = QApplication.instance()
    app_created_here = False
    
    if not app:
        app = QApplication(sys.argv)
        app_created_here = True
        print("[OK] 创建了新的QApplication实例用于授权验证")
    
    try:
        dialog = LicenseDialog(parent)
        result = dialog.exec_()
        
        print(f"[DEBUG] 授权验证对话框结果: {result}")
        
        if result != QDialog.Accepted:
            print("[DEBUG] 用户取消或关闭了授权验证对话框")
            return False
        
        print("[OK] 授权验证通过")
        return True
        
    except Exception as e:
        print(f"[ERROR] 授权验证对话框异常: {e}")
        import traceback
        traceback.print_exc()
        return False
