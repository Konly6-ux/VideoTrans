#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS 更新进度对话框
显示自动更新进度，提升用户体验
"""

import sys
from typing import Optional

try:
    from PySide6.QtWidgets import (QDialog, QVBoxLayout, QLabel, QProgressBar, 
                                   QPushButton, QTextEdit, QApplication)
    from PySide6.QtCore import Qt, QThread, Signal, QTimer
    from PySide6.QtGui import QFont
    PYQT_AVAILABLE = True
except ImportError:
    try:
        from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QLabel, QProgressBar,
                                     QPushButton, QTextEdit, QApplication)
        from PyQt5.QtCore import Qt, QThread, pyqtSignal as Signal, QTimer
        from PyQt5.QtGui import QFont
        PYQT_AVAILABLE = True
    except ImportError:
        PYQT_AVAILABLE = False
        print("[WARN] PyQt/PySide not available for update dialog")


class UpdateWorkerThread(QThread):
    """更新工作线程"""
    progress = Signal(int, str)  # 进度值, 状态消息
    finished = Signal(bool, str)  # 成功/失败, 消息
    
    def __init__(self, smart_updater):
        super().__init__()
        self.smart_updater = smart_updater
    
    def run(self):
        """执行更新"""
        try:
            # 1. 获取当前版本 (10%)
            self.progress.emit(10, "正在检测当前版本...")
            current_version = self.smart_updater.get_current_version("edge-tts")
            if current_version:
                self.progress.emit(15, f"当前版本: {current_version}")
            else:
                self.progress.emit(15, "未安装 edge-tts")
            
            # 2. 测试当前版本 (20%)
            if current_version:
                self.progress.emit(20, "正在测试当前版本...")
                is_working, test_msg = self.smart_updater.test_edge_tts(timeout=10)
                
                if is_working:
                    self.progress.emit(100, "当前版本可用，无需更新")
                    self.finished.emit(True, f"当前版本 {current_version} 可用")
                    return
                else:
                    self.progress.emit(25, f"当前版本不可用: {test_msg}")
            
            # 3. 获取最新版本 (30%)
            self.progress.emit(30, "正在从 PyPI 获取最新版本...")
            latest_version = self.smart_updater.get_latest_version_from_pypi("edge-tts")
            
            if not latest_version:
                self.progress.emit(35, "无法获取最新版本，使用默认版本 7.2.7")
                latest_version = "7.2.7"
            else:
                self.progress.emit(40, f"最新版本: {latest_version}")
            
            # 如果最新版本就是当前版本，说明服务本身有问题
            if latest_version == current_version:
                self.progress.emit(100, "服务暂时不可用")
                self.finished.emit(
                    False, 
                    f"Edge TTS 服务暂时不可用（已是最新版本 {latest_version}）\n\n"
                    "建议：\n"
                    "1. 等待 10-30 分钟后重试\n"
                    "2. 切换到其他 TTS 服务（如 Google TTS）"
                )
                return
            
            # 4. 安装最新版本 (50%)
            self.progress.emit(50, f"正在安装 edge-tts {latest_version}...")
            install_success, install_msg = self.smart_updater.install_package("edge-tts", latest_version)
            
            if not install_success:
                self.progress.emit(100, "安装失败")
                self.finished.emit(False, f"安装失败: {install_msg}")
                return
            
            self.progress.emit(70, "安装成功")
            
            # 4.5. 强制重新加载 edge_tts 模块 (75%)
            self.progress.emit(75, "正在重新加载模块...")
            try:
                import sys
                # 删除所有 edge_tts 相关模块
                modules_to_remove = [key for key in sys.modules.keys() if key.startswith('edge_tts')]
                for module_name in modules_to_remove:
                    del sys.modules[module_name]
                
                # 重新导入以验证
                import edge_tts
                self.progress.emit(78, f"模块重载成功，版本: {edge_tts.__version__}")
            except Exception as e:
                self.progress.emit(78, f"模块重载失败: {str(e)}")
            
            # 5. 测试最新版本 (80%)
            self.progress.emit(80, f"正在测试 edge-tts {latest_version}...")
            is_working, test_msg = self.smart_updater.test_edge_tts(timeout=10)
            
            if is_working:
                self.progress.emit(100, "修复成功")
                self.finished.emit(True, f"已更新到最新版本 {latest_version}")
            else:
                self.progress.emit(100, "服务暂时不可用")
                self.finished.emit(
                    False,
                    f"Edge TTS 服务暂时不可用（最新版本 {latest_version} 也无法使用）\n\n"
                    "建议：\n"
                    "1. 等待 10-30 分钟后重试\n"
                    "2. 切换到其他 TTS 服务（如 Google TTS）"
                )
        
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.progress.emit(100, f"更新失败: {str(e)}")
            self.finished.emit(False, f"更新失败: {str(e)}")


class UpdateProgressDialog(QDialog):
    """Edge TTS 更新进度对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.update_success = False
        self.update_message = ""
        self.worker_thread = None
        
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("Edge TTS 自动更新")
        self.setFixedSize(500, 400)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        
        # 主布局
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 20, 30, 20)
        
        # 标题
        title_label = QLabel("🔧 Edge TTS 自动更新")
        title_font = QFont("Microsoft YaHei UI", 16, QFont.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; padding: 10px;")
        layout.addWidget(title_label)
        
        # 说明文字
        info_label = QLabel("检测到 Edge TTS 服务不可用，正在自动修复...")
        info_font = QFont("Microsoft YaHei UI", 10)
        info_label.setFont(info_font)
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("color: #7f8c8d; padding: 5px;")
        info_label.setWordWrap(True)
        layout.addWidget(info_label)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #dfe6e9;
                border-radius: 8px;
                background-color: #ecf0f1;
                height: 30px;
                text-align: center;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                           stop:0 #3498db, stop:1 #2980b9);
                border-radius: 6px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # 状态标签
        self.status_label = QLabel("准备开始...")
        status_font = QFont("Microsoft YaHei UI", 10)
        self.status_label.setFont(status_font)
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #3498db; padding: 5px;")
        layout.addWidget(self.status_label)
        
        # 日志文本框
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        log_font = QFont("Consolas", 9)
        self.log_text.setFont(log_font)
        self.log_text.setStyleSheet("""
            QTextEdit {
                border: 1px solid #dfe6e9;
                border-radius: 6px;
                background-color: #fafbfc;
                color: #2c3e50;
                padding: 10px;
            }
        """)
        layout.addWidget(self.log_text)
        
        # 按钮
        self.close_button = QPushButton("关闭")
        button_font = QFont("Microsoft YaHei UI", 10)
        self.close_button.setFont(button_font)
        self.close_button.setMinimumHeight(40)
        self.close_button.setStyleSheet("""
            QPushButton {
                padding: 10px 30px;
                color: white;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                           stop:0 #95a5a6, stop:1 #7f8c8d);
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                           stop:0 #7f8c8d, stop:1 #636e72);
            }
            QPushButton:disabled {
                background: #bdc3c7;
            }
        """)
        self.close_button.clicked.connect(self.close_dialog)
        self.close_button.setEnabled(False)
        layout.addWidget(self.close_button)
        
        self.setLayout(layout)
    
    def add_log(self, message: str):
        """添加日志"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")
    
    def update_progress(self, value: int, message: str):
        """更新进度"""
        self.progress_bar.setValue(value)
        self.status_label.setText(message)
        self.add_log(message)
    
    def on_update_finished(self, success: bool, message: str):
        """更新完成"""
        self.update_success = success
        self.update_message = message
        
        if success:
            self.status_label.setText("✅ 更新成功！")
            self.status_label.setStyleSheet("color: #27ae60; font-weight: bold; padding: 5px;")
            self.add_log(f"✅ {message}")
            self.add_log("⚠️ 点击确定后将自动重启程序")
            
            # 修改按钮样式为成功状态
            self.close_button.setText("确定并重启程序")
            self.close_button.setStyleSheet("""
                QPushButton {
                    padding: 10px 30px;
                    color: white;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                               stop:0 #27ae60, stop:1 #229954);
                    border: none;
                    border-radius: 6px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                               stop:0 #229954, stop:1 #1e8449);
                }
            """)
        else:
            self.status_label.setText("❌ 更新失败")
            self.status_label.setStyleSheet("color: #e74c3c; font-weight: bold; padding: 5px;")
            self.add_log(f"❌ {message}")
            self.add_log("💡 建议：手动运行 一键更新EdgeTTS到最新版本.bat")
            
            # 修改按钮样式为失败状态
            self.close_button.setText("关闭")
            self.close_button.setStyleSheet("""
                QPushButton {
                    padding: 10px 30px;
                    color: white;
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                               stop:0 #e74c3c, stop:1 #c0392b);
                    border: none;
                    border-radius: 6px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                               stop:0 #c0392b, stop:1 #a93226);
                }
            """)
        
        self.close_button.setEnabled(True)
    
    def start_update(self):
        """开始更新"""
        try:
            from videotrans.util.auto_dependency_updater import smart_updater
            
            self.add_log("开始 Edge TTS 自动更新...")
            
            # 创建工作线程
            self.worker_thread = UpdateWorkerThread(smart_updater)
            self.worker_thread.progress.connect(self.update_progress)
            self.worker_thread.finished.connect(self.on_update_finished)
            self.worker_thread.start()
        
        except Exception as e:
            import traceback
            traceback.print_exc()
            self.on_update_finished(False, f"启动更新失败: {str(e)}")
    
    def close_dialog(self):
        """关闭对话框"""
        if self.worker_thread and self.worker_thread.isRunning():
            self.worker_thread.quit()
            self.worker_thread.wait()
        
        if self.update_success:
            # 更新成功，自动重启程序
            self.add_log("🔄 正在重启程序...")
            self.restart_application()
            self.accept()
        else:
            self.reject()
    
    def restart_application(self):
        """重启应用程序"""
        try:
            import sys
            import os
            import subprocess
            
            # 获取当前 Python 解释器和脚本路径
            python = sys.executable
            script = sys.argv[0]
            
            # 检测是否在打包的 EXE 环境中
            if getattr(sys, 'frozen', False):
                # 打包环境：使用 sys.executable（EXE 路径）
                executable = sys.executable
                args = sys.argv[1:]  # 保留命令行参数
                
                print(f"[RESTART] 打包环境重启")
                print(f"[RESTART] 可执行文件: {executable}")
                print(f"[RESTART] 参数: {args}")
                
                # 启动新进程
                if sys.platform == 'win32':
                    # Windows: 使用 CREATE_NEW_PROCESS_GROUP 避免继承
                    subprocess.Popen(
                        [executable] + args,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
                        close_fds=True
                    )
                else:
                    # Linux/Mac
                    subprocess.Popen([executable] + args, close_fds=True)
            else:
                # 开发环境：使用 Python 解释器
                print(f"[RESTART] 开发环境重启")
                print(f"[RESTART] Python: {python}")
                print(f"[RESTART] 脚本: {script}")
                
                if sys.platform == 'win32':
                    subprocess.Popen(
                        [python, script] + sys.argv[1:],
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS,
                        close_fds=True
                    )
                else:
                    subprocess.Popen([python, script] + sys.argv[1:], close_fds=True)
            
            # 延迟退出，确保新进程启动
            from PySide6.QtCore import QTimer
            QTimer.singleShot(500, lambda: QApplication.instance().quit())
            
        except Exception as e:
            print(f"[ERROR] 重启失败: {e}")
            import traceback
            traceback.print_exc()
            # 重启失败，只关闭对话框
            self.add_log(f"❌ 自动重启失败: {str(e)}")
            self.add_log("💡 请手动重启程序")
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        if self.worker_thread and self.worker_thread.isRunning():
            event.ignore()
        else:
            event.accept()


def show_update_progress_dialog(parent=None) -> tuple:
    """
    显示更新进度对话框
    
    返回: (成功/失败, 消息)
    """
    if not PYQT_AVAILABLE:
        print("[WARN] PyQt/PySide not available, using console mode")
        from videotrans.util.auto_dependency_updater import auto_fix_dependencies
        return auto_fix_dependencies()
    
    app = QApplication.instance()
    if not app:
        app = QApplication(sys.argv)
    
    dialog = UpdateProgressDialog(parent)
    
    # 显示对话框后立即开始更新
    QTimer.singleShot(500, dialog.start_update)
    
    result = dialog.exec_()
    
    return dialog.update_success, dialog.update_message


if __name__ == "__main__":
    # 测试对话框
    success, message = show_update_progress_dialog()
    print(f"Result: {success}, {message}")
