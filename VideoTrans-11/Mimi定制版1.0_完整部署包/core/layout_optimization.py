#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 - 界面布局优化系统
提供响应式布局、可折叠区块、智能适配和现代化UI设计
"""

import sys
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout,
    QGroupBox, QScrollArea, QSplitter, QFrame, QLabel, QPushButton,
    QApplication, QMainWindow, QTabWidget, QStackedWidget,
    QCheckBox, QComboBox, QSpinBox, QSlider, QLineEdit, QTextEdit,
    QProgressBar, QToolButton, QButtonGroup, QSizePolicy
)
from PySide6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup,
    QSequentialAnimationGroup, QTimer, Signal, QSize, QRect
)
from PySide6.QtGui import QFont, QIcon, QPainter, QColor, QPalette, QPixmap

class CollapsibleGroupBox(QGroupBox):
    """可折叠的分组框"""
    
    toggled = Signal(bool)  # 折叠状态改变信号
    
    def __init__(self, title: str = "", parent=None):
        super().__init__(title, parent)
        
        self.is_collapsed = False
        self.animation_duration = 300
        
        # 创建折叠按钮
        self.toggle_button = QToolButton()
        self.toggle_button.setCheckable(True)
        self.toggle_button.setChecked(True)
        self.toggle_button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.toggle_button.setArrowType(Qt.ArrowType.DownArrow)
        self.toggle_button.setText(title)
        self.toggle_button.clicked.connect(self.toggle_collapsed)
        
        # 内容区域
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(10, 5, 10, 10)
        
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.addWidget(self.toggle_button)
        main_layout.addWidget(self.content_widget)
        
        # 动画
        self.animation = QPropertyAnimation(self.content_widget, b"maximumHeight")
        self.animation.setDuration(self.animation_duration)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        
        # 样式
        self.setStyleSheet("""
            CollapsibleGroupBox {
                border: 1px solid #CCCCCC;
                border-radius: 5px;
                margin-top: 10px;
                font-weight: bold;
            }
            QToolButton {
                border: none;
                font-weight: bold;
                padding: 5px;
                background-color: #F0F0F0;
            }
            QToolButton:hover {
                background-color: #E0E0E0;
            }
        """)
    
    def addWidget(self, widget):
        """添加组件到内容区域"""
        self.content_layout.addWidget(widget)
    
    def addLayout(self, layout):
        """添加布局到内容区域"""
        self.content_layout.addLayout(layout)
    
    def toggle_collapsed(self):
        """切换折叠状态"""
        checked = self.toggle_button.isChecked()
        
        if checked:
            self.expand()
        else:
            self.collapse()
    
    def collapse(self):
        """折叠"""
        if self.is_collapsed:
            return
            
        self.is_collapsed = True
        self.toggle_button.setArrowType(Qt.ArrowType.RightArrow)
        
        # 获取当前高度
        current_height = self.content_widget.height()
        
        # 动画折叠
        self.animation.setStartValue(current_height)
        self.animation.setEndValue(0)
        self.animation.finished.connect(lambda: self.content_widget.hide())
        self.animation.start()
        
        self.toggled.emit(False)
    
    def expand(self):
        """展开"""
        if not self.is_collapsed:
            return
            
        self.is_collapsed = False
        self.toggle_button.setArrowType(Qt.DownArrow)
        
        # 显示内容并获取推荐高度
        self.content_widget.show()
        recommended_height = self.content_widget.sizeHint().height()
        
        # 动画展开
        self.animation.setStartValue(0)
        self.animation.setEndValue(recommended_height)
        self.animation.start()
        
        self.toggled.emit(True)
    
    def is_expanded(self) -> bool:
        """是否展开状态"""
        return not self.is_collapsed

class ResponsiveLayout(QWidget):
    """响应式布局容器"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.widgets = []
        self.min_column_width = 300
        self.max_columns = 3
        self.spacing = 10
        
        # 主布局
        self.main_layout = QHBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(self.spacing)
        
        # 列容器
        self.columns = []
        self.update_layout()
    
    def addWidget(self, widget, stretch=0):
        """添加组件"""
        self.widgets.append((widget, stretch))
        self.update_layout()
    
    def update_layout(self):
        """更新布局"""
        # 清除现有布局
        self.clear_layout()
        
        # 计算列数
        available_width = self.width() or 1000  # 默认宽度
        column_count = min(self.max_columns, max(1, available_width // self.min_column_width))
        
        # 创建列
        self.columns = []
        for i in range(column_count):
            column_widget = QWidget()
            column_layout = QVBoxLayout(column_widget)
            column_layout.setContentsMargins(0, 0, 0, 0)
            column_layout.setSpacing(self.spacing)
            
            self.columns.append((column_widget, column_layout))
            self.main_layout.addWidget(column_widget)
        
        # 分配组件到列
        for i, (widget, stretch) in enumerate(self.widgets):
            column_index = i % column_count
            column_layout = self.columns[column_index][1]
            column_layout.addWidget(widget, stretch)
        
        # 添加弹性空间
        for _, column_layout in self.columns:
            column_layout.addStretch()
    
    def clear_layout(self):
        """清除布局"""
        while self.main_layout.count():
            child = self.main_layout.takeAt(0)
            if child.widget():
                child.widget().setParent(None)
        self.columns.clear()
    
    def resizeEvent(self, event):
        """窗口大小改变事件"""
        super().resizeEvent(event)
        QTimer.singleShot(100, self.update_layout)  # 延迟更新避免频繁重绘

class EnhancedControlPanel(QWidget):
    """增强的控制面板"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("Mimi定制版1.0 控制面板")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # 响应式布局容器
        self.responsive_container = ResponsiveLayout()
        layout.addWidget(self.responsive_container)
        
        # 创建功能区块
        self.create_input_section()
        self.create_model_section()
        self.create_output_section()
        self.create_advanced_section()
        
        # 底部控制按钮
        self.create_control_buttons(layout)
    
    def create_input_section(self):
        """创建输入区块"""
        input_group = CollapsibleGroupBox("📁 输入设置")
        
        form_layout = QFormLayout()
        
        # 视频文件选择
        video_layout = QHBoxLayout()
        self.video_path = QLineEdit()
        self.video_path.setPlaceholderText("选择视频文件...")
        video_button = QPushButton("浏览")
        video_layout.addWidget(self.video_path)
        video_layout.addWidget(video_button)
        form_layout.addRow("视频文件:", video_layout)
        
        # 字幕文件选择
        subtitle_layout = QHBoxLayout()
        self.subtitle_path = QLineEdit()
        self.subtitle_path.setPlaceholderText("选择字幕文件(可选)...")
        subtitle_button = QPushButton("浏览")
        subtitle_layout.addWidget(self.subtitle_path)
        subtitle_layout.addWidget(subtitle_button)
        form_layout.addRow("字幕文件:", subtitle_layout)
        
        # 处理模式
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["单文件处理", "批量处理", "实时处理"])
        form_layout.addRow("处理模式:", self.mode_combo)
        
        input_group.addLayout(form_layout)
        self.responsive_container.addWidget(input_group)
    
    def create_model_section(self):
        """创建模型设置区块"""
        model_group = CollapsibleGroupBox("🤖 模型设置")
        
        form_layout = QFormLayout()
        
        # 语音识别模型
        self.recognition_combo = QComboBox()
        self.recognition_combo.addItems([
            "Faster-Whisper (推荐)",
            "OpenAI Whisper", 
            "FunASR中文",
            "Google Speech"
        ])
        form_layout.addRow("识别模型:", self.recognition_combo)
        
        # 模型大小
        self.model_size_combo = QComboBox()
        self.model_size_combo.addItems([
            "tiny (39MB)",
            "base (74MB)", 
            "small (244MB)",
            "medium (769MB)",
            "large-v3 (1550MB)"
        ])
        self.model_size_combo.setCurrentIndex(2)  # 默认small
        form_layout.addRow("模型大小:", self.model_size_combo)
        
        # CUDA加速
        self.cuda_checkbox = QCheckBox("启用CUDA GPU加速")
        form_layout.addRow("硬件加速:", self.cuda_checkbox)
        
        # 翻译模型
        self.translation_combo = QComboBox()
        self.translation_combo.addItems([
            "Google翻译",
            "Microsoft翻译",
            "百度翻译",
            "ChatGPT",
            "Claude"
        ])
        form_layout.addRow("翻译引擎:", self.translation_combo)
        
        model_group.addLayout(form_layout)
        self.responsive_container.addWidget(model_group)
    
    def create_output_section(self):
        """创建输出设置区块"""
        output_group = CollapsibleGroupBox("📤 输出设置")
        
        form_layout = QFormLayout()
        
        # 输出目录
        output_layout = QHBoxLayout()
        self.output_path = QLineEdit()
        self.output_path.setPlaceholderText("选择输出目录...")
        output_button = QPushButton("浏览")
        output_layout.addWidget(self.output_path)
        output_layout.addWidget(output_button)
        form_layout.addRow("输出目录:", output_layout)
        
        # 语言设置
        lang_layout = QHBoxLayout()
        self.source_lang = QComboBox()
        self.source_lang.addItems(["自动检测", "中文", "英语", "日语", "韩语"])
        self.target_lang = QComboBox()
        self.target_lang.addItems(["中文", "英语", "日语", "韩语", "法语", "德语"])
        lang_layout.addWidget(QLabel("从"))
        lang_layout.addWidget(self.source_lang)
        lang_layout.addWidget(QLabel("到"))
        lang_layout.addWidget(self.target_lang)
        form_layout.addRow("语言:", lang_layout)
        
        # TTS设置
        self.tts_combo = QComboBox()
        self.tts_combo.addItems([
            "Edge-TTS (推荐)",
            "Google TTS",
            "GPT-SoVITS",
            "CosyVoice"
        ])
        form_layout.addRow("配音引擎:", self.tts_combo)
        
        # 输出格式
        format_layout = QHBoxLayout()
        self.video_format = QComboBox()
        self.video_format.addItems(["mp4", "avi", "mkv", "mov"])
        self.audio_format = QComboBox()
        self.audio_format.addItems(["aac", "mp3", "wav", "flac"])
        format_layout.addWidget(QLabel("视频:"))
        format_layout.addWidget(self.video_format)
        format_layout.addWidget(QLabel("音频:"))
        format_layout.addWidget(self.audio_format)
        form_layout.addRow("输出格式:", format_layout)
        
        output_group.addLayout(form_layout)
        self.responsive_container.addWidget(output_group)
    
    def create_advanced_section(self):
        """创建高级设置区块"""
        advanced_group = CollapsibleGroupBox("⚙️ 高级设置")
        advanced_group.collapse()  # 默认折叠
        
        form_layout = QFormLayout()
        
        # 音频质量
        quality_layout = QHBoxLayout()
        self.audio_quality = QSlider(Qt.Horizontal)
        self.audio_quality.setRange(1, 10)
        self.audio_quality.setValue(7)
        quality_label = QLabel("7")
        self.audio_quality.valueChanged.connect(lambda v: quality_label.setText(str(v)))
        quality_layout.addWidget(self.audio_quality)
        quality_layout.addWidget(quality_label)
        form_layout.addRow("音频质量:", quality_layout)
        
        # 视频参数
        video_params_layout = QVBoxLayout()
        
        # 帧率
        fps_layout = QHBoxLayout()
        self.fps_spinbox = QSpinBox()
        self.fps_spinbox.setRange(15, 60)
        self.fps_spinbox.setValue(30)
        fps_layout.addWidget(self.fps_spinbox)
        fps_layout.addWidget(QLabel("fps"))
        fps_layout.addStretch()
        video_params_layout.addLayout(fps_layout)
        
        # 分辨率
        resolution_layout = QHBoxLayout()
        self.resolution_combo = QComboBox()
        self.resolution_combo.addItems([
            "保持原分辨率",
            "1920x1080 (1080p)",
            "1280x720 (720p)",
            "854x480 (480p)"
        ])
        resolution_layout.addWidget(self.resolution_combo)
        video_params_layout.addLayout(resolution_layout)
        
        form_layout.addRow("视频参数:", video_params_layout)
        
        # 线程数
        self.thread_count = QSpinBox()
        self.thread_count.setRange(1, 16)
        self.thread_count.setValue(4)
        form_layout.addRow("处理线程:", self.thread_count)
        
        # 其他选项
        options_layout = QVBoxLayout()
        self.keep_original = QCheckBox("保留原始音频轨道")
        self.auto_subtitle = QCheckBox("自动生成字幕文件")
        self.enhance_audio = QCheckBox("音频增强处理")
        options_layout.addWidget(self.keep_original)
        options_layout.addWidget(self.auto_subtitle)
        options_layout.addWidget(self.enhance_audio)
        form_layout.addRow("其他选项:", options_layout)
        
        advanced_group.addLayout(form_layout)
        self.responsive_container.addWidget(advanced_group)
    
    def create_control_buttons(self, layout):
        """创建控制按钮"""
        button_layout = QHBoxLayout()
        
        # 预设配置按钮
        preset_group = QButtonGroup(self)
        preset_layout = QHBoxLayout()
        
        self.preset_fast = QPushButton("快速模式")
        self.preset_balanced = QPushButton("平衡模式")
        self.preset_quality = QPushButton("质量模式")
        
        self.preset_fast.clicked.connect(lambda: self.apply_preset("fast"))
        self.preset_balanced.clicked.connect(lambda: self.apply_preset("balanced"))
        self.preset_quality.clicked.connect(lambda: self.apply_preset("quality"))
        
        preset_layout.addWidget(self.preset_fast)
        preset_layout.addWidget(self.preset_balanced)
        preset_layout.addWidget(self.preset_quality)
        preset_layout.addStretch()
        
        button_layout.addLayout(preset_layout)
        
        # 主要控制按钮
        control_layout = QHBoxLayout()
        control_layout.addStretch()
        
        self.preview_button = QPushButton("[SEARCH] 预览")
        self.start_button = QPushButton("▶️ 开始处理")
        self.stop_button = QPushButton("⏹️ 停止")
        self.reset_button = QPushButton("[REFRESH] 重置")
        
        # 设置按钮样式
        for button in [self.preview_button, self.start_button, self.stop_button, self.reset_button]:
            button.setMinimumHeight(35)
        
        self.start_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                border-radius: 5px;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #45A049;
            }
        """)
        
        control_layout.addWidget(self.preview_button)
        control_layout.addWidget(self.start_button)
        control_layout.addWidget(self.stop_button)
        control_layout.addWidget(self.reset_button)
        
        button_layout.addLayout(control_layout)
        layout.addLayout(button_layout)
    
    def apply_preset(self, preset_type: str):
        """应用预设配置"""
        if preset_type == "fast":
            self.model_size_combo.setCurrentIndex(0)  # tiny
            self.audio_quality.setValue(5)
            self.thread_count.setValue(8)
            self.cuda_checkbox.setChecked(True)
        elif preset_type == "balanced":
            self.model_size_combo.setCurrentIndex(2)  # small
            self.audio_quality.setValue(7)
            self.thread_count.setValue(4)
            self.cuda_checkbox.setChecked(True)
        elif preset_type == "quality":
            self.model_size_combo.setCurrentIndex(4)  # large-v3
            self.audio_quality.setValue(10)
            self.thread_count.setValue(2)
            self.cuda_checkbox.setChecked(False)

class LayoutPresetManager:
    """布局预设管理器"""
    
    def __init__(self):
        self.presets_file = Path("layout_presets.json")
        self.load_presets()
    
    def load_presets(self):
        """加载预设配置"""
        try:
            if self.presets_file.exists():
                with open(self.presets_file, 'r', encoding='utf-8') as f:
                    self.presets = json.load(f)
            else:
                self.presets = self.get_default_presets()
                self.save_presets()
        except Exception as e:
            print(f"加载布局预设失败: {e}")
            self.presets = self.get_default_presets()
    
    def save_presets(self):
        """保存预设配置"""
        try:
            with open(self.presets_file, 'w', encoding='utf-8') as f:
                json.dump(self.presets, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存布局预设失败: {e}")
    
    def get_default_presets(self) -> Dict[str, Any]:
        """获取默认预设"""
        return {
            "default": {
                "name": "默认布局",
                "description": "标准的三列布局",
                "sections": {
                    "input": {"expanded": True, "position": 0},
                    "model": {"expanded": True, "position": 1},
                    "output": {"expanded": True, "position": 2},
                    "advanced": {"expanded": False, "position": 3}
                },
                "column_count": 2,
                "min_column_width": 300
            },
            "compact": {
                "name": "紧凑布局",
                "description": "适合小屏幕的单列布局",
                "sections": {
                    "input": {"expanded": True, "position": 0},
                    "model": {"expanded": False, "position": 1},
                    "output": {"expanded": False, "position": 2},
                    "advanced": {"expanded": False, "position": 3}
                },
                "column_count": 1,
                "min_column_width": 250
            },
            "expert": {
                "name": "专家模式",
                "description": "显示所有高级选项",
                "sections": {
                    "input": {"expanded": True, "position": 0},
                    "model": {"expanded": True, "position": 1},
                    "output": {"expanded": True, "position": 2},
                    "advanced": {"expanded": True, "position": 3}
                },
                "column_count": 3,
                "min_column_width": 280
            }
        }
    
    def apply_preset(self, preset_name: str, control_panel: EnhancedControlPanel):
        """应用布局预设"""
        if preset_name not in self.presets:
            return False
        
        preset = self.presets[preset_name]
        
        # 应用响应式布局设置
        container = control_panel.responsive_container
        container.max_columns = preset["column_count"]
        container.min_column_width = preset["min_column_width"]
        
        # 重新组织组件（这里需要根据实际实现调整）
        container.update_layout()
        
        return True

class LayoutOptimizedMainWindow(QMainWindow):
    """集成布局优化的主窗口"""
    
    def __init__(self):
        super().__init__()
        self.preset_manager = LayoutPresetManager()
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("Mimi定制版1.0 - 布局优化演示")
        self.setGeometry(100, 100, 1200, 800)
        
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 顶部工具栏
        toolbar_layout = QHBoxLayout()
        toolbar_layout.addWidget(QLabel("布局预设:"))
        
        self.preset_combo = QComboBox()
        self.preset_combo.addItems(["默认布局", "紧凑布局", "专家模式"])
        self.preset_combo.currentTextChanged.connect(self.change_layout_preset)
        toolbar_layout.addWidget(self.preset_combo)
        
        toolbar_layout.addStretch()
        
        # 布局控制按钮
        self.collapse_all_btn = QPushButton("全部折叠")
        self.expand_all_btn = QPushButton("全部展开")
        self.collapse_all_btn.clicked.connect(self.collapse_all_sections)
        self.expand_all_btn.clicked.connect(self.expand_all_sections)
        
        toolbar_layout.addWidget(self.collapse_all_btn)
        toolbar_layout.addWidget(self.expand_all_btn)
        
        main_layout.addLayout(toolbar_layout)
        
        # 滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # 控制面板
        self.control_panel = EnhancedControlPanel()
        scroll_area.setWidget(self.control_panel)
        
        main_layout.addWidget(scroll_area)
        
        # 应用默认布局
        self.change_layout_preset("默认布局")
    
    def change_layout_preset(self, preset_name: str):
        """改变布局预设"""
        preset_mapping = {
            "默认布局": "default",
            "紧凑布局": "compact", 
            "专家模式": "expert"
        }
        
        preset_key = preset_mapping.get(preset_name, "default")
        self.preset_manager.apply_preset(preset_key, self.control_panel)
    
    def collapse_all_sections(self):
        """折叠所有区块"""
        for widget in self.control_panel.responsive_container.widgets:
            if isinstance(widget[0], CollapsibleGroupBox):
                widget[0].collapse()
    
    def expand_all_sections(self):
        """展开所有区块"""
        for widget in self.control_panel.responsive_container.widgets:
            if isinstance(widget[0], CollapsibleGroupBox):
                widget[0].expand()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 设置应用样式
    app.setStyle("Fusion")
    
    # 创建并显示主窗口
    window = LayoutOptimizedMainWindow()
    window.show()
    
    sys.exit(app.exec()) 