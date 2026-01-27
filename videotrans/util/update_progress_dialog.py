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
                import os
                import subprocess
                
                # [诊断] 显示当前环境信息
                is_frozen = getattr(sys, 'frozen', False)
                self.progress.emit(76, f"[诊断] 运行环境: {'打包环境 (frozen)' if is_frozen else '开发环境'}")
                
                # [关键修复] 动态获取 edge-tts 的安装位置
                if is_frozen:
                    # 在打包环境中，sys.executable 指向 EXE，不是 python.exe
                    # 我们需要找到真正的 python.exe
                    
                    # 方法1：从环境变量中查找 python
                    python_exe = None
                    
                    # 尝试常见的 python 命令
                    for cmd in ['python', 'python3', 'python.exe']:
                        try:
                            result = subprocess.run(
                                [cmd, '--version'],
                                capture_output=True,
                                text=True,
                                timeout=5,
                                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                            )
                            if result.returncode == 0:
                                python_exe = cmd
                                self.progress.emit(76, f"[诊断] 找到 Python: {cmd}")
                                break
                        except:
                            continue
                    
                    if not python_exe:
                        self.progress.emit(76, "[诊断] 未找到 Python 命令，尝试从注册表查找...")
                        
                        # 方法2：在 Windows 上从注册表查找
                        if sys.platform == 'win32':
                            try:
                                import winreg
                                # 尝试从注册表获取 Python 安装路径
                                for version in ['3.11', '3.10', '3.9', '3.8', '3.7']:
                                    try:
                                        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                                                            f'SOFTWARE\\Python\\PythonCore\\{version}\\InstallPath')
                                        install_path, _ = winreg.QueryValueEx(key, '')
                                        winreg.CloseKey(key)
                                        
                                        test_python = os.path.join(install_path, 'python.exe')
                                        if os.path.exists(test_python):
                                            python_exe = test_python
                                            self.progress.emit(76, f"[诊断] 从注册表找到 Python: {test_python[:60]}...")
                                            break
                                    except:
                                        continue
                            except:
                                pass
                    
                    if python_exe:
                        # 使用找到的 python.exe 查询 pip
                        try:
                            result = subprocess.run(
                                [python_exe, "-m", "pip", "show", "edge-tts"],
                                capture_output=True,
                                text=True,
                                timeout=10,
                                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                            )
                            
                            if result.returncode == 0:
                                # 解析 Location 行
                                for line in result.stdout.split('\n'):
                                    if line.startswith('Location:'):
                                        site_packages_path = line.split(':', 1)[1].strip()
                                        self.progress.emit(76, f"[诊断] 从 pip 获取到 site-packages: {site_packages_path[:60]}...")
                                        
                                        # 添加到 sys.path
                                        if site_packages_path and os.path.exists(site_packages_path):
                                            if site_packages_path not in sys.path:
                                                sys.path.insert(0, site_packages_path)
                                                self.progress.emit(76, f"[诊断] 已添加到 sys.path")
                                            else:
                                                self.progress.emit(76, f"[诊断] 已在 sys.path 中")
                                            
                                            # 验证 edge_tts 是否存在
                                            edge_path = os.path.join(site_packages_path, 'edge_tts')
                                            if os.path.exists(edge_path):
                                                self.progress.emit(77, f"[诊断] 找到 edge_tts: {edge_path[:60]}...")
                                                
                                                # 检查版本
                                                version_file = os.path.join(edge_path, '__version__.py')
                                                if os.path.exists(version_file):
                                                    try:
                                                        with open(version_file, 'r', encoding='utf-8') as f:
                                                            for vline in f:
                                                                if '__version__' in vline:
                                                                    version = vline.split('=')[1].strip().strip('"\'')
                                                                    self.progress.emit(77, f"[诊断] edge_tts 版本: {version}")
                                                                    break
                                                    except:
                                                        pass
                                            else:
                                                self.progress.emit(77, f"[诊断] edge_tts 目录不存在")
                                        else:
                                            self.progress.emit(76, f"[诊断] site-packages 路径无效或不存在")
                                        break
                                else:
                                    self.progress.emit(76, "[诊断] pip show 输出中未找到 Location")
                            else:
                                self.progress.emit(76, f"[诊断] pip show 失败: {result.stderr[:100]}")
                        
                        except subprocess.TimeoutExpired:
                            self.progress.emit(76, "[诊断] pip show 超时")
                        except Exception as e:
                            self.progress.emit(76, f"[诊断] 查询 pip 失败: {str(e)[:100]}")
                    else:
                        self.progress.emit(76, "[诊断] 未找到 Python，无法查询 pip")
                
                # [诊断] 显示 sys.path 前3个路径
                self.progress.emit(77, f"[诊断] sys.path[0]: {sys.path[0][:80]}...")
                if len(sys.path) > 1:
                    self.progress.emit(77, f"[诊断] sys.path[1]: {sys.path[1][:80]}...")
                
                # [诊断] 检查 edge_tts_default
                if is_frozen:
                    exe_dir = os.path.dirname(sys.executable)
                    default_dir = os.path.join(exe_dir, 'edge_tts_default')
                    self.progress.emit(77, f"[诊断] edge_tts_default 存在: {os.path.exists(default_dir)}")
                
                # 删除所有 edge_tts 相关模块
                modules_to_remove = [key for key in sys.modules.keys() if key.startswith('edge_tts')]
                self.progress.emit(78, f"[诊断] 删除 {len(modules_to_remove)} 个 edge_tts 模块")
                for module_name in modules_to_remove:
                    del sys.modules[module_name]
                
                # [FIX] 在打包环境中，确保 sys.path 优先级正确
                if is_frozen:
                    # 获取系统 site-packages 路径
                    try:
                        import subprocess
                        import shutil
                        
                        # 找到真正的 python.exe（不是 .exe 文件）
                        python_exe = shutil.which("python")
                        if not python_exe:
                            # 尝试常见路径
                            possible_paths = [
                                r"C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe",
                                r"C:\Python311\python.exe",
                            ]
                            for path in possible_paths:
                                if os.path.exists(path):
                                    python_exe = path
                                    break
                        
                        if python_exe:
                            # 使用原始的 subprocess.run（如果可用）
                            original_run = getattr(subprocess, '_original_run', subprocess.run)
                            result = original_run(
                                [python_exe, '-c', 'import site; sp = site.getsitepackages(); print(sp[1] if len(sp) > 1 else sp[0])'],
                                capture_output=True, text=True, timeout=5,
                                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                            )
                            if result.returncode == 0:
                                site_packages = result.stdout.strip()
                                # 确保 site-packages 在 sys.path 最前面
                                if site_packages in sys.path:
                                    sys.path.remove(site_packages)
                                sys.path.insert(0, site_packages)
                                self.progress.emit(78, f"[诊断] 已调整 sys.path 优先级: {site_packages[:60]}...")
                    except Exception as e:
                        self.progress.emit(78, f"[诊断] 调整 sys.path 失败: {str(e)[:60]}")
                
                # 重新导入以验证
                try:
                    import edge_tts
                    
                    # [诊断] 显示导入的模块路径和版本
                    module_file = getattr(edge_tts, '__file__', None)
                    
                    # [FIX] 安全处理 module_file
                    if module_file:
                        self.progress.emit(79, f"[诊断] edge_tts 加载自: {module_file[:80]}...")
                    else:
                        self.progress.emit(79, "[诊断] edge_tts 加载失败: 无法获取模块路径")
                        # 尝试从 edge_tts_default 加载
                        if is_frozen:
                            exe_dir = os.path.dirname(sys.executable)
                            default_dir = os.path.join(exe_dir, 'edge_tts_default')
                            if os.path.exists(default_dir):
                                parent_dir = os.path.dirname(default_dir)
                                if parent_dir not in sys.path:
                                    sys.path.append(parent_dir)
                                    self.progress.emit(79, f"[诊断] 尝试从默认版本加载: {default_dir[:60]}...")
                                    # 重新导入
                                    import importlib
                                    if 'edge_tts' in sys.modules:
                                        del sys.modules['edge_tts']
                                    import edge_tts_default as edge_tts
                                    sys.modules['edge_tts'] = edge_tts
                                    module_file = getattr(edge_tts, '__file__', None)
                                    if module_file:
                                        self.progress.emit(79, f"[诊断] 已从默认版本加载: {module_file[:60]}...")
                
                except ImportError as e:
                    self.progress.emit(79, f"[错误] 无法导入 edge_tts: {str(e)[:100]}")
                    # 尝试从 edge_tts_default 加载
                    if is_frozen:
                        try:
                            exe_dir = os.path.dirname(sys.executable)
                            default_dir = os.path.join(exe_dir, 'edge_tts_default')
                            if os.path.exists(default_dir):
                                parent_dir = os.path.dirname(default_dir)
                                if parent_dir not in sys.path:
                                    sys.path.append(parent_dir)
                                self.progress.emit(79, f"[诊断] 尝试从默认版本加载: {default_dir[:60]}...")
                                import edge_tts_default as edge_tts
                                sys.modules['edge_tts'] = edge_tts
                                module_file = getattr(edge_tts, '__file__', None)
                                if module_file:
                                    self.progress.emit(79, f"[诊断] 已从默认版本加载: {module_file[:60]}...")
                        except Exception as fallback_error:
                            self.progress.emit(79, f"[错误] 默认版本加载也失败: {str(fallback_error)[:100]}")
                            raise
                
                # [FIX] 安全获取版本号
                try:
                    actual_version = edge_tts.__version__
                except AttributeError:
                    # 如果没有 __version__ 属性，尝试其他方法
                    try:
                        from importlib.metadata import version
                        actual_version = version('edge-tts')
                    except Exception:
                        # 如果都失败了，使用 pip show
                        try:
                            import subprocess
                            import shutil
                            python_exe = shutil.which("python")
                            if python_exe:
                                result = subprocess.run(
                                    [python_exe, '-m', 'pip', 'show', 'edge-tts'],
                                    capture_output=True, text=True, timeout=5,
                                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
                                )
                                if result.returncode == 0:
                                    for line in result.stdout.split('\n'):
                                        if line.startswith('Version:'):
                                            actual_version = line.split(':')[1].strip()
                                            break
                                    else:
                                        actual_version = "Unknown"
                                else:
                                    actual_version = "Unknown"
                            else:
                                actual_version = "Unknown"
                        except Exception:
                            actual_version = "Unknown"
                
                self.progress.emit(79, f"模块重载成功，实际版本: {actual_version}")
                
                # [FIX] 验证版本是否正确
                if actual_version != "Unknown" and actual_version != latest_version:
                    self.progress.emit(79, f"⚠️ [警告] 期望版本 {latest_version}，但实际加载了 {actual_version}")
                    self.progress.emit(79, "💡 [建议] 可能需要重启程序以使用新版本")
                
                # [诊断] 检查是否从 _MEIPASS 加载（说明仍然内嵌）
                if is_frozen and module_file and '_MEI' in module_file:
                    self.progress.emit(79, "⚠️ [警告] 模块从 _MEIPASS 加载，说明 EXE 仍然内嵌了 edge-tts！")
                    self.progress.emit(79, "💡 [建议] 需要用修复后的 spec 文件重新构建 EXE")
                elif is_frozen and module_file and 'edge_tts_default' in module_file:
                    self.progress.emit(79, "⚠️ [警告] 模块从 edge_tts_default 加载，说明系统安装未生效")
                    self.progress.emit(79, "💡 [建议] 需要重启程序以使用系统版本")
                elif is_frozen and module_file:
                    self.progress.emit(79, "✅ [成功] 模块从系统 site-packages 加载")
                
            except Exception as e:
                import traceback
                error_detail = traceback.format_exc()
                self.progress.emit(78, f"模块重载失败: {str(e)}")
                self.progress.emit(78, f"[诊断] 错误详情: {error_detail[:200]}...")
            
            # 5. 测试最新版本 (80%)
            self.progress.emit(80, f"正在测试 edge-tts {latest_version}...")
            is_working, test_msg = self.smart_updater.test_edge_tts(timeout=10)
            
            if is_working:
                self.progress.emit(100, "更新成功")
                # 在打包环境中，建议重启以确保完全生效
                if getattr(sys, 'frozen', False):
                    self.finished.emit(True, f"✅ 已更新到最新版本 {latest_version}\n\n💡 建议重启程序以确保完全生效")
                else:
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
