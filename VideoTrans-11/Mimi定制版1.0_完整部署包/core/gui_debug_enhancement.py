#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 GUI调试增强系统
为界面底部添加实时调试信息、进度监控和系统状态显示
"""

import sys
import time
import psutil
import threading
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path

try:
    from PySide6.QtWidgets import (
        QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QLabel, 
        QProgressBar, QTabWidget, QSplitter, QFrame, QPushButton,
        QScrollArea, QGroupBox, QGridLayout, QCheckBox
    )
    from PySide6.QtCore import QTimer, QThread, Signal, Qt
    from PySide6.QtGui import QFont, QColor, QPalette
except ImportError:
    print("[ERROR] PySide6 导入失败，GUI调试增强功能不可用")
    sys.exit(1)

class SystemMonitor(QThread):
    """系统监控线程"""
    status_updated = Signal(dict)
    
    def __init__(self):
        super().__init__()
        self.running = False
        self.interval = 2.0  # 更新间隔（秒）
    
    def run(self):
        """监控线程主循环"""
        self.running = True
        while self.running:
            try:
                status = {
                    'cpu_percent': psutil.cpu_percent(interval=0.1),
                    'memory_percent': psutil.virtual_memory().percent,
                    'memory_used': psutil.virtual_memory().used / (1024**3),  # GB
                    'memory_total': psutil.virtual_memory().total / (1024**3),  # GB
                    'disk_percent': psutil.disk_usage('.').percent,
                    'timestamp': datetime.now().strftime('%H:%M:%S')
                }
                
                # 检查GPU状态（如果有）
                try:
                    import GPUtil
                    gpus = GPUtil.getGPUs()
                    if gpus:
                        gpu = gpus[0]
                        status.update({
                            'gpu_percent': gpu.load * 100,
                            'gpu_memory_used': gpu.memoryUsed,
                            'gpu_memory_total': gpu.memoryTotal,
                            'gpu_temperature': gpu.temperature
                        })
                except:
                    status['gpu_available'] = False
                
                self.status_updated.emit(status)
                time.sleep(self.interval)
                
            except Exception as e:
                print(f"系统监控错误: {e}")
                time.sleep(1)
    
    def stop(self):
        """停止监控"""
        self.running = False
        self.wait()

class DebugInfoWidget(QWidget):
    """调试信息显示组件"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.message_count = 0
        self.max_messages = 1000  # 最大消息数量
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题和控制按钮
        header_layout = QHBoxLayout()
        
        title_label = QLabel("[SEARCH] 调试信息")
        title_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # 清除按钮
        self.clear_btn = QPushButton("清除")
        self.clear_btn.setMaximumWidth(60)
        self.clear_btn.clicked.connect(self.clear_messages)
        header_layout.addWidget(self.clear_btn)
        
        # 自动滚动复选框
        self.auto_scroll_cb = QCheckBox("自动滚动")
        self.auto_scroll_cb.setChecked(True)
        header_layout.addWidget(self.auto_scroll_cb)
        
        layout.addLayout(header_layout)
        
        # 消息显示区域
        self.message_display = QTextEdit()
        self.message_display.setMaximumHeight(200)
        self.message_display.setFont(QFont("Consolas", 9))
        self.message_display.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #555;
                border-radius: 3px;
            }
        """)
        
        layout.addWidget(self.message_display)
    
    def add_message(self, level: str, message: str, timestamp: str = None):
        """添加调试消息"""
        if not timestamp:
            timestamp = datetime.now().strftime('%H:%M:%S.%f')[:-3]
        
        # 消息颜色映射
        colors = {
            'DEBUG': '#888888',
            'INFO': '#00ff00',
            'WARNING': '#ffaa00',
            'ERROR': '#ff4444',
            'CRITICAL': '#ff0000'
        }
        
        color = colors.get(level.upper(), '#ffffff')
        
        # 格式化消息
        formatted_msg = f'<span style="color: {color};">[{timestamp}] {level}: {message}</span><br>'
        
        # 添加到显示区域
        self.message_display.insertHtml(formatted_msg)
        
        # 限制消息数量
        self.message_count += 1
        if self.message_count > self.max_messages:
            # 清除旧消息
            cursor = self.message_display.textCursor()
            cursor.movePosition(cursor.Start)
            cursor.movePosition(cursor.Down, cursor.KeepAnchor, 100)
            cursor.removeSelectedText()
            self.message_count -= 100
        
        # 自动滚动到底部
        if self.auto_scroll_cb.isChecked():
            scrollbar = self.message_display.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
    
    def clear_messages(self):
        """清除所有消息"""
        self.message_display.clear()
        self.message_count = 0

class ProgressWidget(QWidget):
    """处理进度显示组件"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.active_tasks = {}  # 活动任务字典
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        title_label = QLabel("[FAST] 处理进度")
        title_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(title_label)
        
        # 滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setMaximumHeight(200)
        
        # 进度容器
        self.progress_container = QWidget()
        self.progress_layout = QVBoxLayout(self.progress_container)
        
        scroll_area.setWidget(self.progress_container)
        layout.addWidget(scroll_area)
        
        # 总体状态
        self.status_label = QLabel("[OK] 就绪")
        self.status_label.setStyleSheet("color: green; font-weight: bold;")
        layout.addWidget(self.status_label)
    
    def add_task(self, task_id: str, task_name: str, total_steps: int = 100):
        """添加新任务"""
        if task_id in self.active_tasks:
            return
        
        # 创建任务组件
        task_widget = QWidget()
        task_layout = QVBoxLayout(task_widget)
        task_layout.setContentsMargins(5, 5, 5, 5)
        
        # 任务名称
        name_label = QLabel(f"📋 {task_name}")
        name_label.setStyleSheet("font-weight: bold;")
        task_layout.addWidget(name_label)
        
        # 进度条
        progress_bar = QProgressBar()
        progress_bar.setMaximum(total_steps)
        progress_bar.setValue(0)
        progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #555;
                border-radius: 3px;
                text-align: center;
                height: 20px;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 2px;
            }
        """)
        task_layout.addWidget(progress_bar)
        
        # 状态标签
        status_label = QLabel("准备中...")
        status_label.setStyleSheet("color: #888; font-size: 11px;")
        task_layout.addWidget(status_label)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("color: #333;")
        task_layout.addWidget(line)
        
        # 添加到布局
        self.progress_layout.addWidget(task_widget)
        
        # 保存任务信息
        self.active_tasks[task_id] = {
            'widget': task_widget,
            'progress_bar': progress_bar,
            'status_label': status_label,
            'name_label': name_label,
            'start_time': time.time()
        }
        
        self.update_status()
    
    def update_task(self, task_id: str, progress: int, status: str = ""):
        """更新任务进度"""
        if task_id not in self.active_tasks:
            return
        
        task = self.active_tasks[task_id]
        task['progress_bar'].setValue(progress)
        
        if status:
            # 计算耗时
            elapsed = time.time() - task['start_time']
            if progress > 0:
                eta = (elapsed / progress) * (100 - progress)
                status += f" (剩余: {eta:.0f}s)"
            
            task['status_label'].setText(status)
    
    def complete_task(self, task_id: str, success: bool = True):
        """完成任务"""
        if task_id not in self.active_tasks:
            return
        
        task = self.active_tasks[task_id]
        task['progress_bar'].setValue(task['progress_bar'].maximum())
        
        elapsed = time.time() - task['start_time']
        if success:
            task['status_label'].setText(f"[OK] 完成 (耗时: {elapsed:.1f}s)")
            task['status_label'].setStyleSheet("color: green; font-size: 11px;")
        else:
            task['status_label'].setText(f"[ERROR] 失败 (耗时: {elapsed:.1f}s)")
            task['status_label'].setStyleSheet("color: red; font-size: 11px;")
        
        # 延迟移除任务
        QTimer.singleShot(3000, lambda: self.remove_task(task_id))
    
    def remove_task(self, task_id: str):
        """移除任务"""
        if task_id in self.active_tasks:
            task = self.active_tasks[task_id]
            self.progress_layout.removeWidget(task['widget'])
            task['widget'].deleteLater()
            del self.active_tasks[task_id]
            self.update_status()
    
    def update_status(self):
        """更新总体状态"""
        if not self.active_tasks:
            self.status_label.setText("[OK] 就绪")
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
        else:
            count = len(self.active_tasks)
            self.status_label.setText(f"[FAST] 正在处理 {count} 个任务")
            self.status_label.setStyleSheet("color: orange; font-weight: bold;")

class SystemStatusWidget(QWidget):
    """系统状态显示组件"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.monitor = SystemMonitor()
        self.monitor.status_updated.connect(self.update_status)
        self.monitor.start()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        title_label = QLabel("[DESKTOP] 系统状态")
        title_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(title_label)
        
        # 状态网格
        grid_layout = QGridLayout()
        
        # CPU状态
        grid_layout.addWidget(QLabel("CPU:"), 0, 0)
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setMaximum(100)
        self.cpu_bar.setStyleSheet(self.get_progress_bar_style("#2196F3"))
        grid_layout.addWidget(self.cpu_bar, 0, 1)
        self.cpu_label = QLabel("0%")
        grid_layout.addWidget(self.cpu_label, 0, 2)
        
        # 内存状态
        grid_layout.addWidget(QLabel("内存:"), 1, 0)
        self.memory_bar = QProgressBar()
        self.memory_bar.setMaximum(100)
        self.memory_bar.setStyleSheet(self.get_progress_bar_style("#FF9800"))
        grid_layout.addWidget(self.memory_bar, 1, 1)
        self.memory_label = QLabel("0%")
        grid_layout.addWidget(self.memory_label, 1, 2)
        
        # 磁盘状态
        grid_layout.addWidget(QLabel("磁盘:"), 2, 0)
        self.disk_bar = QProgressBar()
        self.disk_bar.setMaximum(100)
        self.disk_bar.setStyleSheet(self.get_progress_bar_style("#9C27B0"))
        grid_layout.addWidget(self.disk_bar, 2, 1)
        self.disk_label = QLabel("0%")
        grid_layout.addWidget(self.disk_label, 2, 2)
        
        # GPU状态（如果有）
        self.gpu_widgets = []
        self.gpu_row = 3
        
        layout.addLayout(grid_layout)
        
        # 最后更新时间
        self.update_time_label = QLabel("最后更新: --:--:--")
        self.update_time_label.setStyleSheet("color: #888; font-size: 10px;")
        layout.addWidget(self.update_time_label)
        
        layout.addStretch()
    
    def get_progress_bar_style(self, color: str) -> str:
        """获取进度条样式"""
        return f"""
            QProgressBar {{
                border: 1px solid #555;
                border-radius: 3px;
                text-align: center;
                height: 18px;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 2px;
            }}
        """
    
    def update_status(self, status: Dict):
        """更新系统状态"""
        # CPU
        cpu_percent = status.get('cpu_percent', 0)
        self.cpu_bar.setValue(int(cpu_percent))
        self.cpu_label.setText(f"{cpu_percent:.1f}%")
        
        # 内存
        memory_percent = status.get('memory_percent', 0)
        memory_used = status.get('memory_used', 0)
        memory_total = status.get('memory_total', 0)
        self.memory_bar.setValue(int(memory_percent))
        self.memory_label.setText(f"{memory_percent:.1f}% ({memory_used:.1f}/{memory_total:.1f}GB)")
        
        # 磁盘
        disk_percent = status.get('disk_percent', 0)
        self.disk_bar.setValue(int(disk_percent))
        self.disk_label.setText(f"{disk_percent:.1f}%")
        
        # GPU（如果有）
        if 'gpu_percent' in status and not self.gpu_widgets:
            self.add_gpu_status()
        
        if self.gpu_widgets:
            gpu_percent = status.get('gpu_percent', 0)
            gpu_memory_used = status.get('gpu_memory_used', 0)
            gpu_memory_total = status.get('gpu_memory_total', 0)
            gpu_temp = status.get('gpu_temperature', 0)
            
            self.gpu_widgets[1].setValue(int(gpu_percent))
            self.gpu_widgets[2].setText(f"{gpu_percent:.1f}% | {gpu_memory_used}MB/{gpu_memory_total}MB | {gpu_temp}°C")
        
        # 更新时间
        timestamp = status.get('timestamp', '--:--:--')
        self.update_time_label.setText(f"最后更新: {timestamp}")
    
    def add_gpu_status(self):
        """添加GPU状态显示"""
        grid_layout = self.layout().itemAt(1).layout()
        
        label = QLabel("GPU:")
        grid_layout.addWidget(label, self.gpu_row, 0)
        
        gpu_bar = QProgressBar()
        gpu_bar.setMaximum(100)
        gpu_bar.setStyleSheet(self.get_progress_bar_style("#4CAF50"))
        grid_layout.addWidget(gpu_bar, self.gpu_row, 1)
        
        gpu_label = QLabel("0%")
        grid_layout.addWidget(gpu_label, self.gpu_row, 2)
        
        self.gpu_widgets = [label, gpu_bar, gpu_label]
    
    def closeEvent(self, event):
        """关闭时停止监控"""
        self.monitor.stop()
        super().closeEvent(event)

class DebugPanel(QWidget):
    """调试面板主组件"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.setup_connections()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # 创建标签页
        self.tab_widget = QTabWidget()
        
        # 调试信息标签页
        self.debug_widget = DebugInfoWidget()
        self.tab_widget.addTab(self.debug_widget, "[SEARCH] 调试信息")
        
        # 处理进度标签页
        self.progress_widget = ProgressWidget()
        self.tab_widget.addTab(self.progress_widget, "[FAST] 处理进度")
        
        # 系统状态标签页
        self.status_widget = SystemStatusWidget()
        self.tab_widget.addTab(self.status_widget, "[DESKTOP] 系统状态")
        
        layout.addWidget(self.tab_widget)
        
        # 设置样式
        self.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #555;
                background-color: #2b2b2b;
            }
            QTabBar::tab {
                background-color: #3c3c3c;
                color: white;
                padding: 8px 16px;
                margin: 1px;
            }
            QTabBar::tab:selected {
                background-color: #4CAF50;
            }
            QTabBar::tab:hover {
                background-color: #4a4a4a;
            }
        """)
    
    def setup_connections(self):
        """设置连接"""
        # 这里可以添加与主程序的连接
        pass
    
    def log(self, level: str, message: str):
        """记录日志消息"""
        self.debug_widget.add_message(level, message)
    
    def add_task(self, task_id: str, task_name: str, total_steps: int = 100):
        """添加处理任务"""
        self.progress_widget.add_task(task_id, task_name, total_steps)
    
    def update_task(self, task_id: str, progress: int, status: str = ""):
        """更新任务进度"""
        self.progress_widget.update_task(task_id, progress, status)
    
    def complete_task(self, task_id: str, success: bool = True):
        """完成任务"""
        self.progress_widget.complete_task(task_id, success)
    
    def closeEvent(self, event):
        """关闭时清理资源"""
        self.status_widget.closeEvent(event)
        super().closeEvent(event)

def create_debug_panel_for_main_window(main_window):
    """为主窗口创建调试面板"""
    try:
        # 创建调试面板
        debug_panel = DebugPanel()
        debug_panel.setMaximumHeight(300)
        debug_panel.setMinimumHeight(200)
        
        # 获取主窗口的中央部件
        central_widget = main_window.centralWidget()
        
        if central_widget:
            # 创建分割器
            splitter = QSplitter(Qt.Vertical)
            
            # 将原有内容和调试面板添加到分割器
            splitter.addWidget(central_widget)
            splitter.addWidget(debug_panel)
            
            # 设置分割比例（主内容:调试面板 = 7:3）
            splitter.setStretchFactor(0, 7)
            splitter.setStretchFactor(1, 3)
            
            # 设置新的中央部件
            main_window.setCentralWidget(splitter)
            
            # 初始日志
            debug_panel.log("INFO", "调试面板初始化完成")
            debug_panel.log("INFO", "开始监控系统状态")
            
            return debug_panel
        else:
            print("[ERROR] 无法获取主窗口的中央部件")
            return None
            
    except Exception as e:
        print(f"[ERROR] 创建调试面板失败: {e}")
        return None

if __name__ == "__main__":
    # 测试调试面板
    from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel
    
    app = QApplication(sys.argv)
    
    # 创建测试主窗口
    main_window = QMainWindow()
    main_window.setWindowTitle("调试面板测试")
    main_window.resize(800, 600)
    
    # 创建简单的主内容
    main_content = QWidget()
    layout = QVBoxLayout(main_content)
    layout.addWidget(QLabel("这是主要内容区域"))
    main_window.setCentralWidget(main_content)
    
    # 添加调试面板
    debug_panel = create_debug_panel_for_main_window(main_window)
    
    if debug_panel:
        # 测试功能
        def test_debug_features():
            debug_panel.log("INFO", "开始测试调试功能")
            debug_panel.add_task("test_task", "测试任务", 100)
            
            import threading
            def update_progress():
                for i in range(101):
                    debug_panel.update_task("test_task", i, f"处理步骤 {i}/100")
                    time.sleep(0.05)
                debug_panel.complete_task("test_task", True)
                debug_panel.log("INFO", "测试任务完成")
            
            threading.Thread(target=update_progress, daemon=True).start()
        
        # 3秒后开始测试
        QTimer.singleShot(3000, test_debug_features)
    
    main_window.show()
    sys.exit(app.exec()) 