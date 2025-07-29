#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 增强版主程序
包含服务器状态指示器和启动加载动画
"""

import sys
import os
import time
import requests
from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QProgressBar, QDialog, QDialogButtonBox,
    QFrame, QSplashScreen, QMessageBox
)
from PySide6.QtCore import Qt, QThread, pyqtSignal, QTimer, QPropertyAnimation, QRect, QEasingCurve
from PySide6.QtGui import QFont, QIcon, QPixmap, QPalette, QColor, QMovie, QPainter

# 添加videotrans模块路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'videotrans'))

try:
    from videotrans.license.server_manager import LocalServerManager
except ImportError:
    class LocalServerManager:
        def __init__(self):
            self.server_url = "http://localhost:5000"
        
        def is_server_running(self):
            try:
                response = requests.get(f"{self.server_url}/api/v1/health", timeout=2)
                return response.status_code == 200
            except:
                return False

class LoadingDialog(QDialog):
    """启动加载对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        self.setup_animation()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("VideoTrans 启动中...")
        self.setFixedSize(400, 200)
        self.setWindowFlags(Qt.Dialog | Qt.CustomizeWindowHint | Qt.WindowTitleHint)
        self.setModal(True)
        
        # 设置样式
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
                border-radius: 10px;
            }
            QLabel {
                color: #ffffff;
                font-weight: bold;
            }
            QProgressBar {
                border: 2px solid #444444;
                border-radius: 8px;
                text-align: center;
                background-color: #1a1a1a;
                color: #ffffff;
                font-weight: bold;
                font-size: 12px;
                min-height: 20px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                            stop: 0 #4CAF50, stop: 0.5 #45a049, stop: 1 #4CAF50);
                border-radius: 6px;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 标题
        title_label = QLabel("[START] VideoTrans 正在启动")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 18px; color: #4CAF50;")
        layout.addWidget(title_label)
        
        # 状态标签
        self.status_label = QLabel("正在初始化...")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("font-size: 14px; color: #ffffff;")
        layout.addWidget(self.status_label)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # 无限进度条
        layout.addWidget(self.progress_bar)
        
        # 旋转动画标签
        self.spinner_label = QLabel("⏳")
        self.spinner_label.setAlignment(Qt.AlignCenter)
        self.spinner_label.setStyleSheet("font-size: 24px;")
        layout.addWidget(self.spinner_label)
        
        self.setLayout(layout)
    
    def setup_animation(self):
        """设置旋转动画"""
        self.rotation_timer = QTimer()
        self.rotation_timer.timeout.connect(self.rotate_spinner)
        self.rotation_timer.start(200)  # 每200ms更新一次
        
        self.spinner_chars = ["⏳", "⌛", "⏳", "⌛"]
        self.spinner_index = 0
    
    def rotate_spinner(self):
        """旋转动画"""
        self.spinner_index = (self.spinner_index + 1) % len(self.spinner_chars)
        self.spinner_label.setText(self.spinner_chars[self.spinner_index])
    
    def update_status(self, message):
        """更新状态信息"""
        self.status_label.setText(message)
    
    def closeEvent(self, event):
        """关闭事件"""
        if hasattr(self, 'rotation_timer'):
            self.rotation_timer.stop()
        event.accept()

class ServerStatusIndicator(QWidget):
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
        """初始化界面"""
        layout = QHBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        
        self.status_dot = QLabel("🔴")
        self.status_dot.setStyleSheet("font-size: 16px;")
        
        self.status_text = QLabel("服务器离线")
        self.status_text.setStyleSheet("""
            QLabel {
                color: #c62828;
                font-weight: bold;
                font-size: 12px;
                padding: 2px 8px;
                border-radius: 10px;
                background-color: #ffebee;
            }
        """)
        
        layout.addWidget(self.status_dot)
        layout.addWidget(self.status_text)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def update_status(self):
        """更新服务器状态"""
        if self.server_manager.is_server_running():
            self.status_dot.setText("🟢")
            self.status_text.setText("服务器在线")
            self.status_text.setStyleSheet("""
                QLabel {
                    color: #2e7d32;
                    font-weight: bold;
                    font-size: 12px;
                    padding: 2px 8px;
                    border-radius: 10px;
                    background-color: #e8f5e8;
                }
            """)
        else:
            self.status_dot.setText("🔴")
            self.status_text.setText("服务器离线")
            self.status_text.setStyleSheet("""
                QLabel {
                    color: #c62828;
                    font-weight: bold;
                    font-size: 12px;
                    padding: 2px 8px;
                    border-radius: 10px;
                    background-color: #ffebee;
                }
            """)

class InitializationThread(QThread):
    """初始化线程"""
    
    status_updated = pyqtSignal(str)
    finished = pyqtSignal()
    
    def run(self):
        """运行初始化过程"""
        try:
            # 模拟初始化步骤
            self.status_updated.emit("正在检查依赖...")
            time.sleep(1)
            
            self.status_updated.emit("正在加载模型...")
            time.sleep(1.5)
            
            self.status_updated.emit("正在初始化界面...")
            time.sleep(1)
            
            self.status_updated.emit("正在检查服务器连接...")
            time.sleep(0.5)
            
            self.status_updated.emit("初始化完成!")
            time.sleep(0.5)
            
        except Exception as e:
            self.status_updated.emit(f"初始化失败: {str(e)}")
        
        self.finished.emit()

class EnhancedMainWindow(QMainWindow):
    """增强版主窗口"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("VideoTrans - 增强版视频翻译工具")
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
                background-color: #2b2b2b;
                color: #ffffff;
            }
            QLabel {
                color: #ffffff;
                font-weight: bold;
            }
            QPushButton {
                background-color: #4a4a4a;
                color: #ffffff;
                border: 2px solid #666666;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                min-height: 30px;
            }
            QPushButton:hover {
                background-color: #5a5a5a;
                border-color: #888888;
            }
            QPushButton:pressed {
                background-color: #3a3a3a;
            }
        """)
        
        # 主窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # 顶部状态栏
        top_layout = QHBoxLayout()
        
        # 标题
        title_label = QLabel("[CINEMA] VideoTrans - 视频翻译工具")
        title_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: bold;
                color: #4CAF50;
                padding: 10px;
            }
        """)
        top_layout.addWidget(title_label)
        
        top_layout.addStretch()
        
        # 服务器状态指示器
        self.server_status = ServerStatusIndicator()
        top_layout.addWidget(self.server_status)
        
        main_layout.addLayout(top_layout)
        
        # 分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setStyleSheet("color: #666666;")
        main_layout.addWidget(separator)
        
        # 主要功能区域
        content_layout = QVBoxLayout()
        
        # 功能按钮区域
        buttons_layout = QHBoxLayout()
        
        self.video_translate_btn = QPushButton("🎥 视频翻译")
        self.video_translate_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                font-size: 16px;
                min-height: 50px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        buttons_layout.addWidget(self.video_translate_btn)
        
        self.audio_process_btn = QPushButton("[MELODY] 音频处理")
        self.audio_process_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                font-size: 16px;
                min-height: 50px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        buttons_layout.addWidget(self.audio_process_btn)
        
        self.subtitle_edit_btn = QPushButton("[NOTE] 字幕编辑")
        self.subtitle_edit_btn.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                font-size: 16px;
                min-height: 50px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        buttons_layout.addWidget(self.subtitle_edit_btn)
        
        content_layout.addLayout(buttons_layout)
        
        # 状态信息区域
        status_frame = QFrame()
        status_frame.setFrameStyle(QFrame.Box)
        status_frame.setStyleSheet("""
            QFrame {
                border: 2px solid #666666;
                border-radius: 8px;
                background-color: #333333;
                padding: 10px;
            }
        """)
        
        status_layout = QVBoxLayout(status_frame)
        
        status_title = QLabel("[STATS] 系统状态")
        status_title.setStyleSheet("font-size: 16px; color: #4CAF50; font-weight: bold;")
        status_layout.addWidget(status_title)
        
        self.status_info = QLabel("系统就绪，等待操作...")
        self.status_info.setStyleSheet("font-size: 14px; color: #ffffff; padding: 10px;")
        status_layout.addWidget(self.status_info)
        
        content_layout.addWidget(status_frame)
        
        main_layout.addLayout(content_layout)
        main_layout.addStretch()
        
        # 连接信号
        self.video_translate_btn.clicked.connect(self.open_video_translate)
        self.audio_process_btn.clicked.connect(self.open_audio_process)
        self.subtitle_edit_btn.clicked.connect(self.open_subtitle_edit)
    
    def open_video_translate(self):
        """打开视频翻译功能"""
        try:
            # 这里应该导入并打开实际的视频翻译界面
            from videotrans.gui.enhanced_main import EnhancedMainWindow as VideoTranslateWindow
            self.video_window = VideoTranslateWindow()
            self.video_window.show()
            self.status_info.setText("已打开视频翻译窗口")
        except Exception as e:
            QMessageBox.warning(self, "错误", f"无法打开视频翻译功能:\n{str(e)}")
    
    def open_audio_process(self):
        """打开音频处理功能"""
        QMessageBox.information(self, "提示", "音频处理功能开发中...")
        self.status_info.setText("音频处理功能开发中...")
    
    def open_subtitle_edit(self):
        """打开字幕编辑功能"""
        QMessageBox.information(self, "提示", "字幕编辑功能开发中...")
        self.status_info.setText("字幕编辑功能开发中...")

def show_loading_and_start():
    """显示加载对话框并启动主程序"""
    app = QApplication(sys.argv)
    
    # 创建加载对话框
    loading_dialog = LoadingDialog()
    loading_dialog.show()
    
    # 创建初始化线程
    init_thread = InitializationThread()
    init_thread.status_updated.connect(loading_dialog.update_status)
    
    def on_init_finished():
        loading_dialog.close()
        
        # 创建主窗口
        main_window = EnhancedMainWindow()
        main_window.show()
    
    init_thread.finished.connect(on_init_finished)
    init_thread.start()
    
    return app.exec()

def main():
    """主函数"""
    try:
        # 检查是否需要显示授权对话框
        try:
            from videotrans.license import show_license_dialog, LICENSE_AVAILABLE
            if LICENSE_AVAILABLE:
                # 创建临时应用程序实例用于显示授权对话框
                temp_app = QApplication(sys.argv)
                
                # 显示授权验证对话框
                if not show_license_dialog(
                    software_name="VideoTrans",
                    version="1.0"
                ):
                    print("[ERROR] 授权验证失败，程序退出")
                    return 1
                
                # 关闭临时应用程序
                temp_app.quit()
                del temp_app
        except ImportError:
            print("[WARN] 授权模块未找到，跳过授权验证")
        
        # 启动主程序
        return show_loading_and_start()
        
    except Exception as e:
        print(f"[ERROR] 程序启动失败: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())