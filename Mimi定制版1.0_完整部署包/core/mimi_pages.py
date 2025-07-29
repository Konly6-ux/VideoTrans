#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版 - 页面模块
包含所有功能页面的实现
"""

import os
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List, Any

try:
    from PyQt5.QtWidgets import *
    from PyQt5.QtCore import *
    from PyQt5.QtGui import *
    PYQT5_AVAILABLE = True
except ImportError:
    PYQT5_AVAILABLE = False
    # 使用占位类
    from sp import create_qt_stubs
    qt_stubs = create_qt_stubs()
    globals().update(qt_stubs)

from mimi_gui import MimiStyles, MimiCard, MimiButton, TaskCard

# ==================== 基础页面类 ====================
class BasePage(QWidget):
    """页面基类"""
    
    def __init__(self, app_core=None):
        super().__init__()
        self.app_core = app_core
        # 不在基类构造函数中调用init_ui，而是让子类在准备好后调用
    
    def init_ui(self):
        """初始化界面（子类实现）"""
        pass
    
    def create_page_header(self, title, subtitle=""):
        """创建页面标题"""
        header_widget = QWidget()
        header_layout = QVBoxLayout()
        header_widget.setLayout(header_layout)
        
        # 主标题
        title_label = QLabel(title)
        title_label.setObjectName("page_title")
        header_layout.addWidget(title_label)
        
        # 副标题
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setStyleSheet("color: #7f8c8d; font-size: 16px;")
            header_layout.addWidget(subtitle_label)
        
        return header_widget

# ==================== 仪表盘页面 ====================
class DashboardPage(BasePage):
    """仪表盘页面"""
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 页面标题
        layout.addWidget(self.create_page_header(
            "[STATS] 仪表盘",
            "系统概览和快速操作"
        ))
        
        # 统计卡片区
        stats_layout = QHBoxLayout()
        
        # 今日处理
        today_card = self.create_stat_card(
            "今日处理",
            "12",
            "[CHART] +20%",
            "#3498db"
        )
        stats_layout.addWidget(today_card)
        
        # 总处理数
        total_card = self.create_stat_card(
            "总处理数",
            "1,234",
            "[STATS] 视频/音频",
            "#27ae60"
        )
        stats_layout.addWidget(total_card)
        
        # 存储使用
        storage_card = self.create_stat_card(
            "存储使用",
            "45.6 GB",
            "💾 可用: 120 GB",
            "#f39c12"
        )
        stats_layout.addWidget(storage_card)
        
        # 活动任务
        active_card = self.create_stat_card(
            "活动任务",
            "3",
            "⏱️ 进行中",
            "#e74c3c"
        )
        stats_layout.addWidget(active_card)
        
        layout.addLayout(stats_layout)
        
        # 快速操作区
        quick_actions = MimiCard("快速操作")
        actions_layout = QHBoxLayout()
        
        actions = [
            ("[CINEMA] 处理视频", self.quick_process_video),
            ("[MICROPHONE] 语音识别", self.quick_voice_recognition),
            ("[WEB] 快速翻译", self.quick_translate),
            ("[SOUND] 文本配音", self.quick_tts)
        ]
        
        for text, callback in actions:
            btn = MimiButton(text, "secondary")
            btn.clicked.connect(callback)
            actions_layout.addWidget(btn)
        
        quick_actions.add_content(self.create_widget_from_layout(actions_layout))
        layout.addWidget(quick_actions)
        
        # 最近任务区
        recent_tasks = MimiCard("最近任务")
        
        # 模拟任务数据
        tasks = [
            {
                'type': 'video',
                'title': '教程视频_01.mp4',
                'status': 'completed',
                'input_file': 'videos/教程视频_01.mp4',
                'progress': 100
            },
            {
                'type': 'audio',
                'title': '会议录音.wav',
                'status': 'running',
                'input_file': 'audio/会议录音.wav',
                'progress': 65
            },
            {
                'type': 'translate',
                'title': '产品说明书.txt',
                'status': 'pending',
                'input_file': 'docs/产品说明书.txt',
                'progress': 0
            }
        ]
        
        for task in tasks:
            task_card = TaskCard(task)
            recent_tasks.add_content(task_card)
        
        layout.addWidget(recent_tasks)
        
        layout.addStretch()
    
    def create_stat_card(self, title, value, subtitle, color):
        """创建统计卡片"""
        card = MimiCard()
        card.setFixedHeight(120)
        
        # 创建内容布局
        content = QWidget()
        content_layout = QVBoxLayout()
        content.setLayout(content_layout)
        
        # 标题
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #7f8c8d; font-size: 14px;")
        content_layout.addWidget(title_label)
        
        # 数值
        value_label = QLabel(value)
        value_label.setStyleSheet(f"color: {color}; font-size: 36px; font-weight: bold;")
        content_layout.addWidget(value_label)
        
        # 副标题
        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("color: #95a5a6; font-size: 12px;")
        content_layout.addWidget(subtitle_label)
        
        card.add_content(content)
        return card
    
    def create_widget_from_layout(self, layout):
        """从布局创建widget"""
        widget = QWidget()
        widget.setLayout(layout)
        return widget
    
    def quick_process_video(self):
        """快速处理视频"""
        # 切换到视频处理页面
        if hasattr(self.parent(), 'show_page'):
            self.parent().show_page('video_process')
    
    def quick_voice_recognition(self):
        """快速语音识别"""
        if hasattr(self.parent(), 'show_page'):
            self.parent().show_page('voice_recognition')
    
    def quick_translate(self):
        """快速翻译"""
        if hasattr(self.parent(), 'show_page'):
            self.parent().show_page('translation')
    
    def quick_tts(self):
        """快速TTS"""
        if hasattr(self.parent(), 'show_page'):
            self.parent().show_page('tts')

# ==================== 视频处理页面 ====================
class VideoProcessPage(BasePage):
    """视频处理页面"""
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 页面标题
        layout.addWidget(self.create_page_header(
            "[CINEMA] 视频处理",
            "处理视频文件，添加字幕和配音"
        ))
        
        # 文件选择区
        file_card = MimiCard("选择视频文件")
        file_layout = QHBoxLayout()
        
        self.file_input = QLineEdit()
        self.file_input.setPlaceholderText("请选择要处理的视频文件...")
        self.file_input.setStyleSheet(MimiStyles.INPUT_STYLE)
        file_layout.addWidget(self.file_input)
        
        browse_btn = MimiButton("浏览", "primary")
        browse_btn.clicked.connect(self.browse_video_file)
        file_layout.addWidget(browse_btn)
        
        file_card.add_content(self.create_widget_from_layout(file_layout))
        layout.addWidget(file_card)
        
        # 处理选项
        options_card = MimiCard("处理选项")
        options_layout = QGridLayout()
        
        # 语音识别选项
        options_layout.addWidget(QLabel("识别语言:"), 0, 0)
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["自动检测", "中文", "英文", "日文", "韩文", "法文", "德文"])
        self.lang_combo.setStyleSheet(MimiStyles.INPUT_STYLE)
        options_layout.addWidget(self.lang_combo, 0, 1)
        
        # 识别模型
        options_layout.addWidget(QLabel("识别模型:"), 1, 0)
        self.model_combo = QComboBox()
        if self.app_core and hasattr(self.app_core, 'local_models'):
            self.model_combo.addItems(self.app_core.local_models)
        else:
            self.model_combo.addItems(["medium", "large-v3"])
        self.model_combo.setStyleSheet(MimiStyles.INPUT_STYLE)
        options_layout.addWidget(self.model_combo, 1, 1)
        
        # 翻译选项
        self.translate_check = QCheckBox("启用翻译")
        self.translate_check.stateChanged.connect(self.toggle_translate_options)
        options_layout.addWidget(self.translate_check, 2, 0)
        
        options_layout.addWidget(QLabel("目标语言:"), 2, 1)
        self.target_lang_combo = QComboBox()
        self.target_lang_combo.addItems(["中文", "英文", "日文", "韩文", "法文", "德文"])
        self.target_lang_combo.setEnabled(False)
        self.target_lang_combo.setStyleSheet(MimiStyles.INPUT_STYLE)
        options_layout.addWidget(self.target_lang_combo, 2, 2)
        
        # 配音选项
        self.tts_check = QCheckBox("生成配音")
        self.tts_check.stateChanged.connect(self.toggle_tts_options)
        options_layout.addWidget(self.tts_check, 3, 0)
        
        options_layout.addWidget(QLabel("配音引擎:"), 3, 1)
        self.tts_engine_combo = QComboBox()
        self.tts_engine_combo.addItems(["Edge-TTS", "Google-TTS", "系统TTS"])
        self.tts_engine_combo.setEnabled(False)
        self.tts_engine_combo.setStyleSheet(MimiStyles.INPUT_STYLE)
        options_layout.addWidget(self.tts_engine_combo, 3, 2)
        
        # 输出选项
        self.subtitle_check = QCheckBox("生成字幕文件")
        self.subtitle_check.setChecked(True)
        options_layout.addWidget(self.subtitle_check, 4, 0)
        
        self.merge_video_check = QCheckBox("合成最终视频")
        self.merge_video_check.setChecked(True)
        options_layout.addWidget(self.merge_video_check, 4, 1)
        
        options_card.add_content(self.create_widget_from_layout(options_layout))
        layout.addWidget(options_card)
        
        # 进度显示区
        self.progress_card = MimiCard("处理进度")
        self.progress_card.setVisible(False)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet(MimiStyles.PROGRESS_STYLE)
        self.progress_card.add_content(self.progress_bar)
        
        self.status_text = QTextEdit()
        self.status_text.setReadOnly(True)
        self.status_text.setMaximumHeight(150)
        self.status_text.setStyleSheet(MimiStyles.INPUT_STYLE)
        self.progress_card.add_content(self.status_text)
        
        layout.addWidget(self.progress_card)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        
        self.start_btn = MimiButton("开始处理", "success")
        self.start_btn.clicked.connect(self.start_processing)
        btn_layout.addWidget(self.start_btn)
        
        self.stop_btn = MimiButton("停止", "danger")
        self.stop_btn.clicked.connect(self.stop_processing)
        self.stop_btn.setEnabled(False)
        btn_layout.addWidget(self.stop_btn)
        
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        layout.addStretch()
    
    def create_widget_from_layout(self, layout):
        """从布局创建widget"""
        widget = QWidget()
        widget.setLayout(layout)
        return widget
    
    def browse_video_file(self):
        """浏览视频文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择视频文件",
            "",
            "视频文件 (*.mp4 *.avi *.mov *.mkv *.flv);;所有文件 (*.*)"
        )
        if file_path:
            self.file_input.setText(file_path)
    
    def toggle_translate_options(self, state):
        """切换翻译选项"""
        self.target_lang_combo.setEnabled(state == Qt.Checked)
    
    def toggle_tts_options(self, state):
        """切换TTS选项"""
        self.tts_engine_combo.setEnabled(state == Qt.Checked)
    
    def start_processing(self):
        """开始处理"""
        if not self.file_input.text():
            QMessageBox.warning(self, "警告", "请先选择视频文件")
            return
        
        # 显示进度区
        self.progress_card.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_text.clear()
        
        # 禁用开始按钮，启用停止按钮
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        
        # 添加状态信息
        self.add_status("[START] 开始处理视频...")
        self.add_status(f"📁 文件: {self.file_input.text()}")
        
        # TODO: 实际的处理逻辑
        # 这里应该调用videotrans的处理功能
        
        # 模拟进度更新
        self.simulate_progress()
    
    def stop_processing(self):
        """停止处理"""
        self.add_status("⏹️ 用户停止处理")
        
        # 启用开始按钮，禁用停止按钮
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
    
    def add_status(self, message):
        """添加状态信息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_text.append(f"[{timestamp}] {message}")
    
    def simulate_progress(self):
        """模拟进度更新（实际应该由处理线程更新）"""
        # 这只是演示，实际应该在处理线程中更新
        for i in range(101):
            QApplication.processEvents()
            self.progress_bar.setValue(i)
            time.sleep(0.01)
        
        self.add_status("[OK] 处理完成！")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

# ==================== 批量处理页面 ====================
class BatchProcessPage(BasePage):
    """批量处理页面"""
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 页面标题
        layout.addWidget(self.create_page_header(
            "📁 批量处理",
            "同时处理多个视频或音频文件"
        ))
        
        # 文件列表区
        files_card = MimiCard("文件列表")
        files_layout = QVBoxLayout()
        
        # 工具栏
        toolbar_layout = QHBoxLayout()
        
        add_files_btn = MimiButton("添加文件", "primary")
        add_files_btn.clicked.connect(self.add_files)
        toolbar_layout.addWidget(add_files_btn)
        
        add_folder_btn = MimiButton("添加文件夹", "primary")
        add_folder_btn.clicked.connect(self.add_folder)
        toolbar_layout.addWidget(add_folder_btn)
        
        clear_btn = MimiButton("清空列表", "danger")
        clear_btn.clicked.connect(self.clear_files)
        toolbar_layout.addWidget(clear_btn)
        
        toolbar_layout.addStretch()
        
        files_layout.addLayout(toolbar_layout)
        
        # 文件表格
        self.file_table = QTableWidget()
        self.file_table.setColumnCount(4)
        self.file_table.setHorizontalHeaderLabels(["文件名", "大小", "类型", "状态"])
        self.file_table.horizontalHeader().setStretchLastSection(True)
        self.file_table.setSelectionBehavior(QTableWidget.SelectRows)
        files_layout.addWidget(self.file_table)
        
        files_card.add_content(self.create_widget_from_layout(files_layout))
        layout.addWidget(files_card)
        
        # 批量设置
        settings_card = MimiCard("批量设置")
        settings_layout = QGridLayout()
        
        # 应用相同设置
        self.same_settings_check = QCheckBox("对所有文件应用相同设置")
        self.same_settings_check.setChecked(True)
        settings_layout.addWidget(self.same_settings_check, 0, 0, 1, 2)
        
        # 识别语言
        settings_layout.addWidget(QLabel("识别语言:"), 1, 0)
        self.batch_lang_combo = QComboBox()
        self.batch_lang_combo.addItems(["自动检测", "中文", "英文", "日文"])
        settings_layout.addWidget(self.batch_lang_combo, 1, 1)
        
        # 翻译设置
        self.batch_translate_check = QCheckBox("启用翻译")
        settings_layout.addWidget(self.batch_translate_check, 2, 0)
        
        self.batch_target_lang = QComboBox()
        self.batch_target_lang.addItems(["中文", "英文", "日文"])
        settings_layout.addWidget(self.batch_target_lang, 2, 1)
        
        settings_card.add_content(self.create_widget_from_layout(settings_layout))
        layout.addWidget(settings_card)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        
        start_batch_btn = MimiButton("开始批量处理", "success")
        start_batch_btn.clicked.connect(self.start_batch_processing)
        btn_layout.addWidget(start_batch_btn)
        
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        layout.addStretch()
    
    def create_widget_from_layout(self, layout):
        """从布局创建widget"""
        widget = QWidget()
        widget.setLayout(layout)
        return widget
    
    def add_files(self):
        """添加文件"""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择文件",
            "",
            "媒体文件 (*.mp4 *.avi *.mov *.mkv *.wav *.mp3);;所有文件 (*.*)"
        )
        
        for file_path in files:
            self.add_file_to_table(file_path)
    
    def add_folder(self):
        """添加文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if folder:
            # 扫描文件夹中的媒体文件
            folder_path = Path(folder)
            media_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wav', '.mp3']
            
            for file_path in folder_path.iterdir():
                if file_path.suffix.lower() in media_extensions:
                    self.add_file_to_table(str(file_path))
    
    def add_file_to_table(self, file_path):
        """添加文件到表格"""
        file_info = Path(file_path)
        
        row = self.file_table.rowCount()
        self.file_table.insertRow(row)
        
        # 文件名
        self.file_table.setItem(row, 0, QTableWidgetItem(file_info.name))
        
        # 文件大小
        size = file_info.stat().st_size / (1024 * 1024)  # MB
        self.file_table.setItem(row, 1, QTableWidgetItem(f"{size:.1f} MB"))
        
        # 文件类型
        file_type = "视频" if file_info.suffix.lower() in ['.mp4', '.avi', '.mov', '.mkv'] else "音频"
        self.file_table.setItem(row, 2, QTableWidgetItem(file_type))
        
        # 状态
        self.file_table.setItem(row, 3, QTableWidgetItem("等待处理"))
    
    def clear_files(self):
        """清空文件列表"""
        self.file_table.setRowCount(0)
    
    def start_batch_processing(self):
        """开始批量处理"""
        if self.file_table.rowCount() == 0:
            QMessageBox.warning(self, "警告", "请先添加要处理的文件")
            return
        
        QMessageBox.information(self, "提示", f"即将开始处理 {self.file_table.rowCount()} 个文件")

# ==================== 语音识别页面 ====================
class VoiceRecognitionPage(BasePage):
    """语音识别页面"""
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        layout.addWidget(self.create_page_header(
            "[MICROPHONE] 语音识别",
            "将音频转换为文字"
        ))
        
        # 输入选择
        input_card = MimiCard("音频输入")
        self.file_input = QLineEdit()
        self.file_input.setPlaceholderText("选择音频文件...")
        browse_btn = MimiButton("浏览", "primary")
        
        input_layout = QHBoxLayout()
        input_layout.addWidget(self.file_input)
        input_layout.addWidget(browse_btn)
        
        input_card.add_content(self.create_widget_from_layout(input_layout))
        layout.addWidget(input_card)
        
        # 识别设置
        settings_card = MimiCard("识别设置")
        settings_layout = QGridLayout()
        
        settings_layout.addWidget(QLabel("识别语言:"), 0, 0)
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["自动检测", "中文", "英文", "日文"])
        settings_layout.addWidget(self.lang_combo, 0, 1)
        
        settings_layout.addWidget(QLabel("识别模型:"), 1, 0)
        self.model_combo = QComboBox()
        self.model_combo.addItems(["medium", "large-v3"])
        settings_layout.addWidget(self.model_combo, 1, 1)
        
        settings_card.add_content(self.create_widget_from_layout(settings_layout))
        layout.addWidget(settings_card)
        
        # 识别结果
        result_card = MimiCard("识别结果")
        self.result_text = QTextEdit()
        self.result_text.setMinimumHeight(300)
        result_card.add_content(self.result_text)
        layout.addWidget(result_card)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        start_btn = MimiButton("开始识别", "success")
        btn_layout.addWidget(start_btn)
        
        export_btn = MimiButton("导出结果", "primary")
        btn_layout.addWidget(export_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        layout.addStretch()
    
    def create_widget_from_layout(self, layout):
        widget = QWidget()
        widget.setLayout(layout)
        return widget

# ==================== 翻译页面 ====================
class TranslationPage(BasePage):
    """翻译页面"""
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        layout.addWidget(self.create_page_header(
            "[WEB] 翻译功能",
            "智能文本翻译"
        ))
        
        # 翻译设置
        settings_card = MimiCard("翻译设置")
        settings_layout = QHBoxLayout()
        
        settings_layout.addWidget(QLabel("翻译引擎:"))
        self.engine_combo = QComboBox()
        self.engine_combo.addItems(["Google翻译", "百度翻译", "有道翻译"])
        settings_layout.addWidget(self.engine_combo)
        
        settings_layout.addWidget(QLabel("源语言:"))
        self.source_lang = QComboBox()
        self.source_lang.addItems(["自动检测", "中文", "英文", "日文"])
        settings_layout.addWidget(self.source_lang)
        
        settings_layout.addWidget(QLabel("目标语言:"))
        self.target_lang = QComboBox()
        self.target_lang.addItems(["中文", "英文", "日文", "韩文"])
        settings_layout.addWidget(self.target_lang)
        
        settings_layout.addStretch()
        
        settings_card.add_content(self.create_widget_from_layout(settings_layout))
        layout.addWidget(settings_card)
        
        # 翻译区域
        translate_widget = QWidget()
        translate_layout = QHBoxLayout()
        translate_widget.setLayout(translate_layout)
        
        # 原文
        source_card = MimiCard("原文")
        self.source_text = QTextEdit()
        self.source_text.setPlaceholderText("输入要翻译的文本...")
        source_card.add_content(self.source_text)
        translate_layout.addWidget(source_card)
        
        # 翻译按钮
        translate_btn = MimiButton("翻译 →", "success")
        translate_btn.setFixedWidth(100)
        translate_layout.addWidget(translate_btn)
        
        # 译文
        target_card = MimiCard("译文")
        self.target_text = QTextEdit()
        self.target_text.setReadOnly(True)
        target_card.add_content(self.target_text)
        translate_layout.addWidget(target_card)
        
        layout.addWidget(translate_widget)
        
        layout.addStretch()
    
    def create_widget_from_layout(self, layout):
        widget = QWidget()
        widget.setLayout(layout)
        return widget

# ==================== TTS页面 ====================
class TTSPage(BasePage):
    """文本配音页面（合并文本配音和字幕配音）"""
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        layout.addWidget(self.create_page_header(
            "[SOUND] 配音功能",
            "文本转语音，支持文本和字幕文件"
        ))
        
        # 输入选择
        input_card = MimiCard("输入来源")
        input_layout = QVBoxLayout()
        
        # 输入类型选择
        type_layout = QHBoxLayout()
        self.text_radio = QRadioButton("文本输入")
        self.text_radio.setChecked(True)
        self.file_radio = QRadioButton("文件输入")
        type_layout.addWidget(self.text_radio)
        type_layout.addWidget(self.file_radio)
        type_layout.addStretch()
        input_layout.addLayout(type_layout)
        
        # 文本输入
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("请输入要配音的文本...")
        self.text_input.setMaximumHeight(150)
        input_layout.addWidget(self.text_input)
        
        # 文件输入
        file_layout = QHBoxLayout()
        self.file_input = QLineEdit()
        self.file_input.setPlaceholderText("支持txt、srt等格式...")
        browse_btn = MimiButton("浏览", "primary")
        file_layout.addWidget(self.file_input)
        file_layout.addWidget(browse_btn)
        input_layout.addLayout(file_layout)
        
        input_card.add_content(self.create_widget_from_layout(input_layout))
        layout.addWidget(input_card)
        
        # 配音设置
        settings_card = MimiCard("配音设置")
        settings_layout = QGridLayout()
        
        settings_layout.addWidget(QLabel("配音引擎:"), 0, 0)
        self.tts_engine = QComboBox()
        self.tts_engine.addItems(["Edge-TTS", "Google-TTS", "系统TTS"])
        settings_layout.addWidget(self.tts_engine, 0, 1)
        
        settings_layout.addWidget(QLabel("配音角色:"), 1, 0)
        self.voice_combo = QComboBox()
        self.voice_combo.addItems(["晓晓", "云扬", "晓辰", "晓涵"])
        settings_layout.addWidget(self.voice_combo, 1, 1)
        
        settings_layout.addWidget(QLabel("语速:"), 2, 0)
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(50, 200)
        self.speed_slider.setValue(100)
        settings_layout.addWidget(self.speed_slider, 2, 1)
        
        self.translate_check = QCheckBox("启用翻译后配音")
        settings_layout.addWidget(self.translate_check, 3, 0, 1, 2)
        
        settings_card.add_content(self.create_widget_from_layout(settings_layout))
        layout.addWidget(settings_card)
        
        # 输出设置
        output_card = MimiCard("输出设置")
        output_layout = QVBoxLayout()
        
        # 输出目录
        dir_layout = QHBoxLayout()
        dir_layout.addWidget(QLabel("输出目录:"))
        self.output_dir = QLineEdit()
        self.output_dir.setText("output")
        dir_browse_btn = MimiButton("浏览", "primary")
        dir_layout.addWidget(self.output_dir)
        dir_layout.addWidget(dir_browse_btn)
        output_layout.addLayout(dir_layout)
        
        # 文件命名
        self.mimi_naming = QCheckBox("使用Mimi命名格式 (Mimi_原文件名.*)")
        self.mimi_naming.setChecked(True)
        output_layout.addWidget(self.mimi_naming)
        
        self.save_to_source = QCheckBox("保存到原文件目录")
        output_layout.addWidget(self.save_to_source)
        
        output_card.add_content(self.create_widget_from_layout(output_layout))
        layout.addWidget(output_card)
        
        # 操作按钮
        btn_layout = QHBoxLayout()
        start_btn = MimiButton("开始配音", "success")
        btn_layout.addWidget(start_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        layout.addStretch()
    
    def create_widget_from_layout(self, layout):
        widget = QWidget()
        widget.setLayout(layout)
        return widget

# ==================== 洗稿页面 ====================
class RewritePage(BasePage):
    """洗稿功能页面"""
    
    def __init__(self, app_core=None):
        super().__init__(app_core)
        
        # 初始化洗稿管理器
        try:
            from rewrite_manager import RewriteManager, RewriteType
            self.rewrite_manager = RewriteManager()
            self.rewrite_type = RewriteType
        except ImportError:
            self.rewrite_manager = None
            self.rewrite_type = None
            print("警告: 洗稿管理器模块未找到")
        
        # 连接信号
        self.connect_signals()
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        layout.addWidget(self.create_page_header(
            "[NOTE] 智能洗稿",
            "使用AI优化翻译结果"
        ))
        
        # 提示词管理
        prompt_card = MimiCard("提示词管理")
        prompt_layout = QVBoxLayout()
        
        # 历史提示词
        history_layout = QHBoxLayout()
        history_layout.addWidget(QLabel("历史提示词:"))
        self.prompt_history = QComboBox()
        self.prompt_history.setEditable(True)
        history_layout.addWidget(self.prompt_history)
        
        load_btn = MimiButton("加载", "primary")
        load_btn.clicked.connect(self.load_selected_prompt)
        history_layout.addWidget(load_btn)
        
        prompt_layout.addLayout(history_layout)
        
        # 自定义提示词
        self.custom_prompt = QTextEdit()
        self.custom_prompt.setPlaceholderText("输入自定义提示词...")
        self.custom_prompt.setMaximumHeight(100)
        prompt_layout.addWidget(self.custom_prompt)
        
        # 保存提示词
        save_layout = QHBoxLayout()
        save_btn = MimiButton("保存提示词", "success")
        save_btn.clicked.connect(self.save_custom_prompt)
        save_layout.addWidget(save_btn)
        
        delete_btn = MimiButton("删除提示词", "danger")
        delete_btn.clicked.connect(self.delete_selected_prompt)
        save_layout.addWidget(delete_btn)
        
        save_layout.addStretch()
        prompt_layout.addLayout(save_layout)
        
        prompt_card.add_content(self.create_widget_from_layout(prompt_layout))
        layout.addWidget(prompt_card)
        
        # 洗稿设置
        settings_card = MimiCard("洗稿设置")
        settings_layout = QHBoxLayout()
        
        settings_layout.addWidget(QLabel("AI模型:"))
        self.ai_model = QComboBox()
        self.ai_model.addItems(["GPT-3.5", "GPT-4", "Claude", "本地模型"])
        settings_layout.addWidget(self.ai_model)
        
        settings_layout.addWidget(QLabel("温度:"))
        self.temperature = QSlider(Qt.Horizontal)
        self.temperature.setRange(0, 100)
        self.temperature.setValue(70)
        self.temperature.valueChanged.connect(self.update_temperature_label)
        settings_layout.addWidget(self.temperature)
        
        self.temp_label = QLabel("0.7")
        settings_layout.addWidget(self.temp_label)
        
        settings_layout.addStretch()
        
        settings_card.add_content(self.create_widget_from_layout(settings_layout))
        layout.addWidget(settings_card)
        
        # 文件操作
        file_card = MimiCard("文件操作")
        file_layout = QHBoxLayout()
        
        load_file_btn = MimiButton("加载文件", "primary")
        load_file_btn.clicked.connect(self.load_file)
        file_layout.addWidget(load_file_btn)
        
        save_file_btn = MimiButton("保存结果", "success")
        save_file_btn.clicked.connect(self.save_result)
        file_layout.addWidget(save_file_btn)
        
        export_history_btn = MimiButton("导出历史", "secondary")
        export_history_btn.clicked.connect(self.export_history)
        file_layout.addWidget(export_history_btn)
        
        file_layout.addStretch()
        
        file_card.add_content(self.create_widget_from_layout(file_layout))
        layout.addWidget(file_card)
        
        # 文本编辑区
        editor_widget = QWidget()
        editor_layout = QHBoxLayout()
        editor_widget.setLayout(editor_layout)
        
        # 原文
        original_card = MimiCard("原文")
        self.original_text = QTextEdit()
        self.original_text.setPlaceholderText("输入要洗稿的文本...")
        original_card.add_content(self.original_text)
        editor_layout.addWidget(original_card)
        
        # 洗稿按钮
        rewrite_btn = MimiButton("洗稿 →", "success")
        rewrite_btn.setFixedWidth(100)
        rewrite_btn.clicked.connect(self.start_rewrite)
        editor_layout.addWidget(rewrite_btn)
        
        # 结果
        result_card = MimiCard("洗稿结果")
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        result_card.add_content(self.result_text)
        editor_layout.addWidget(result_card)
        
        layout.addWidget(editor_widget)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # 历史记录
        history_card = MimiCard("最近历史")
        history_layout = QVBoxLayout()
        
        self.history_list = QListWidget()
        self.history_list.setMaximumHeight(150)
        self.history_list.itemDoubleClicked.connect(self.load_history_item)
        history_layout.addWidget(self.history_list)
        
        history_card.add_content(self.create_widget_from_layout(history_layout))
        layout.addWidget(history_card)
        
        layout.addStretch()
        
        # 初始化界面
        self.init_interface()
    
    def connect_signals(self):
        """连接信号"""
        if self.rewrite_manager:
            self.rewrite_manager.set_progress_callback(self.update_progress)
    
    def init_interface(self):
        """初始化界面"""
        if not self.rewrite_manager:
            return
        
        # 加载提示词列表
        self.load_prompt_list()
        
        # 加载历史记录
        self.load_history_list()
    
    def load_prompt_list(self):
        """加载提示词列表"""
        if not self.rewrite_manager:
            return
        
        self.prompt_history.clear()
        prompts = self.rewrite_manager.get_prompts()
        
        for prompt in prompts:
            self.prompt_history.addItem(f"{prompt.name} ({prompt.type.value})", prompt.id)
    
    def load_history_list(self):
        """加载历史记录列表"""
        if not self.rewrite_manager:
            return
        
        self.history_list.clear()
        history = self.rewrite_manager.get_history(10)
        
        for item in reversed(history):
            time_str = item.created_time.strftime("%H:%M:%S")
            text_preview = item.original_text[:30] + "..." if len(item.original_text) > 30 else item.original_text
            list_item = QListWidgetItem(f"[{time_str}] {text_preview}")
            list_item.setData(Qt.UserRole, item)
            self.history_list.addItem(list_item)
    
    def load_selected_prompt(self):
        """加载选中的提示词"""
        current_index = self.prompt_history.currentIndex()
        if current_index >= 0:
            prompt_id = self.prompt_history.itemData(current_index)
            if prompt_id and self.rewrite_manager:
                prompt = self.rewrite_manager.prompt_manager.get_prompt(prompt_id)
                if prompt:
                    self.custom_prompt.setText(prompt.content)
    
    def save_custom_prompt(self):
        """保存自定义提示词"""
        if not self.rewrite_manager:
            QMessageBox.warning(self, "错误", "洗稿管理器未初始化")
            return
        
        name = self.prompt_history.currentText()
        if not name or name == "历史提示词:":
            name, ok = QInputDialog.getText(self, "输入名称", "请输入提示词名称:")
            if not ok or not name:
                return
        
        content = self.custom_prompt.toPlainText().strip()
        if not content:
            QMessageBox.warning(self, "错误", "请输入提示词内容")
            return
        
        try:
            # 这里简化处理，默认使用翻译类型
            prompt_id = self.rewrite_manager.add_prompt(name, content, self.rewrite_type.TRANSLATION)
            self.load_prompt_list()
            QMessageBox.information(self, "成功", "提示词保存成功")
        except Exception as e:
            QMessageBox.warning(self, "错误", f"保存失败: {str(e)}")
    
    def delete_selected_prompt(self):
        """删除选中的提示词"""
        current_index = self.prompt_history.currentIndex()
        if current_index >= 0:
            prompt_id = self.prompt_history.itemData(current_index)
            if prompt_id and self.rewrite_manager:
                reply = QMessageBox.question(self, "确认删除", "确定要删除这个提示词吗？")
                if reply == QMessageBox.Yes:
                    self.rewrite_manager.delete_prompt(prompt_id)
                    self.load_prompt_list()
                    QMessageBox.information(self, "成功", "提示词删除成功")
    
    def update_temperature_label(self):
        """更新温度标签"""
        value = self.temperature.value() / 100.0
        self.temp_label.setText(f"{value:.1f}")
    
    def load_file(self):
        """加载文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择文本文件",
            "",
            "文本文件 (*.txt *.md *.srt *.ass *.vtt);;所有文件 (*.*)"
        )
        
        if file_path and self.rewrite_manager:
            try:
                text = self.rewrite_manager.load_text_from_file(file_path)
                self.original_text.setText(text)
                QMessageBox.information(self, "成功", "文件加载成功")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"文件加载失败: {str(e)}")
    
    def save_result(self):
        """保存结果"""
        result_text = self.result_text.toPlainText()
        if not result_text:
            QMessageBox.warning(self, "错误", "没有可保存的结果")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存结果",
            "",
            "文本文件 (*.txt);;所有文件 (*.*)"
        )
        
        if file_path and self.rewrite_manager:
            try:
                self.rewrite_manager.save_text_to_file(result_text, file_path)
                QMessageBox.information(self, "成功", "结果保存成功")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"保存失败: {str(e)}")
    
    def export_history(self):
        """导出历史记录"""
        if not self.rewrite_manager:
            QMessageBox.warning(self, "错误", "洗稿管理器未初始化")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出历史记录",
            "rewrite_history.txt",
            "文本文件 (*.txt);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                self.rewrite_manager.export_history(file_path)
                QMessageBox.information(self, "成功", "历史记录导出成功")
            except Exception as e:
                QMessageBox.warning(self, "错误", f"导出失败: {str(e)}")
    
    def start_rewrite(self):
        """开始洗稿"""
        if not self.rewrite_manager:
            QMessageBox.warning(self, "错误", "洗稿管理器未初始化")
            return
        
        original_text = self.original_text.toPlainText().strip()
        if not original_text:
            QMessageBox.warning(self, "错误", "请输入要洗稿的文本")
            return
        
        # 获取提示词
        current_index = self.prompt_history.currentIndex()
        if current_index >= 0:
            prompt_id = self.prompt_history.itemData(current_index)
        else:
            # 使用自定义提示词
            custom_prompt = self.custom_prompt.toPlainText().strip()
            if not custom_prompt:
                QMessageBox.warning(self, "错误", "请选择或输入提示词")
                return
            
            # 创建临时提示词
            prompt_id = self.rewrite_manager.add_prompt("临时提示词", custom_prompt, self.rewrite_type.TRANSLATION)
        
        # 获取设置
        model = self.ai_model.currentText()
        temperature = self.temperature.value() / 100.0
        
        # 显示进度条
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # 禁用按钮
        self.setEnabled(False)
        
        # 在新线程中执行洗稿
        def rewrite_thread():
            try:
                result = self.rewrite_manager.rewrite_text(original_text, prompt_id, model, temperature)
                
                # 在主线程中更新UI
                QMetaObject.invokeMethod(self, "on_rewrite_completed", 
                                       Qt.QueuedConnection, Q_ARG(str, result))
            except Exception as e:
                QMetaObject.invokeMethod(self, "on_rewrite_failed", 
                                       Qt.QueuedConnection, Q_ARG(str, str(e)))
        
        threading.Thread(target=rewrite_thread, daemon=True).start()
    
    def on_rewrite_completed(self, result: str):
        """洗稿完成回调"""
        self.result_text.setText(result)
        self.progress_bar.setVisible(False)
        self.setEnabled(True)
        self.load_history_list()  # 刷新历史记录
        QMessageBox.information(self, "成功", "洗稿完成！")
    
    def on_rewrite_failed(self, error: str):
        """洗稿失败回调"""
        self.progress_bar.setVisible(False)
        self.setEnabled(True)
        QMessageBox.warning(self, "错误", f"洗稿失败: {error}")
    
    def update_progress(self, value: int):
        """更新进度"""
        QMetaObject.invokeMethod(self.progress_bar, "setValue", 
                               Qt.QueuedConnection, Q_ARG(int, value))
    
    def load_history_item(self, item: QListWidgetItem):
        """加载历史记录项"""
        history_item = item.data(Qt.UserRole)
        if history_item:
            self.original_text.setText(history_item.original_text)
            self.result_text.setText(history_item.result_text)
    
    def create_widget_from_layout(self, layout):
        widget = QWidget()
        widget.setLayout(layout)
        return widget

# ==================== 个人页面 ====================
class PersonalPage(BasePage):
    """个人页面"""
    
    def __init__(self, app_core=None):
        super().__init__(app_core)
        
        # 初始化任务管理器
        if hasattr(app_core, 'task_manager'):
            self.task_manager = app_core.task_manager
        else:
            from task_management import TaskManager
            self.task_manager = TaskManager()
            if app_core:
                app_core.task_manager = self.task_manager
        
        # 注册回调
        self.task_manager.register_callback('task_progress', self.on_task_progress)
        self.task_manager.register_callback('task_completed', self.on_task_completed)
        self.task_manager.register_callback('task_failed', self.on_task_failed)
        
        # 创建定时器更新界面
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_task_display)
        self.update_timer.start(1000)  # 每秒更新一次
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        layout.addWidget(self.create_page_header(
            "👤 我的",
            "个人中心和任务管理"
        ))
        
        # 任务管理
        task_card = MimiCard("任务管理")
        task_layout = QVBoxLayout()
        
        # 任务统计
        stats_layout = QHBoxLayout()
        self.active_label = QLabel("活动任务: 0")
        self.completed_label = QLabel("已完成: 0")
        self.failed_label = QLabel("失败: 0")
        stats_layout.addWidget(self.active_label)
        stats_layout.addWidget(self.completed_label)
        stats_layout.addWidget(self.failed_label)
        stats_layout.addStretch()
        task_layout.addLayout(stats_layout)
        
        # 任务表格
        self.task_table = QTableWidget()
        self.task_table.setColumnCount(6)
        self.task_table.setHorizontalHeaderLabels(["类型", "文件", "状态", "进度", "开始时间", "操作"])
        self.task_table.setMinimumHeight(300)
        self.task_table.horizontalHeader().setStretchLastSection(True)
        self.task_table.setSelectionBehavior(QTableWidget.SelectRows)
        task_layout.addWidget(self.task_table)
        
        # 初始化任务显示
        self.update_task_display()
        
        # 任务控制
        control_layout = QHBoxLayout()
        pause_btn = MimiButton("暂停", "warning")
        resume_btn = MimiButton("继续", "success")
        cancel_btn = MimiButton("取消", "danger")
        clear_btn = MimiButton("清空已完成", "primary")
        
        control_layout.addWidget(pause_btn)
        control_layout.addWidget(resume_btn)
        control_layout.addWidget(cancel_btn)
        control_layout.addWidget(clear_btn)
        control_layout.addStretch()
        
        task_layout.addLayout(control_layout)
        
        task_card.add_content(self.create_widget_from_layout(task_layout))
        layout.addWidget(task_card)
        
        # 文件管理
        file_card = MimiCard("文件管理")
        file_layout = QVBoxLayout()
        
        self.file_list = QListWidget()
        self.file_list.setMaximumHeight(150)
        file_layout.addWidget(self.file_list)
        
        file_btn_layout = QHBoxLayout()
        open_btn = MimiButton("打开", "primary")
        delete_btn = MimiButton("删除", "danger")
        export_btn = MimiButton("导出", "success")
        
        file_btn_layout.addWidget(open_btn)
        file_btn_layout.addWidget(delete_btn)
        file_btn_layout.addWidget(export_btn)
        file_btn_layout.addStretch()
        
        file_layout.addLayout(file_btn_layout)
        
        file_card.add_content(self.create_widget_from_layout(file_layout))
        layout.addWidget(file_card)
        
        # 使用统计
        stats_card = MimiCard("使用统计")
        stats_layout = QGridLayout()
        
        stats = [
            ("处理视频数:", "156"),
            ("识别音频数:", "234"),
            ("翻译字数:", "1,234,567"),
            ("生成配音数:", "89"),
            ("总用时:", "48小时"),
            ("存储空间:", "45.6GB")
        ]
        
        for i, (label, value) in enumerate(stats):
            stats_layout.addWidget(QLabel(label), i // 2, (i % 2) * 2)
            value_label = QLabel(value)
            value_label.setStyleSheet("font-weight: bold; color: #3498db;")
            stats_layout.addWidget(value_label, i // 2, (i % 2) * 2 + 1)
        
        stats_card.add_content(self.create_widget_from_layout(stats_layout))
        layout.addWidget(stats_card)
        
        layout.addStretch()
    
    def create_widget_from_layout(self, layout):
        widget = QWidget()
        widget.setLayout(layout)
        return widget
    
    def update_task_display(self):
        """更新任务显示"""
        # 获取所有任务
        all_tasks = self.task_manager.get_all_tasks()
        active_tasks = self.task_manager.get_active_tasks()
        history = self.task_manager.get_task_history(50)
        
        # 更新统计
        from task_management import TaskStatus
        completed = len([t for t in history if t.status == TaskStatus.COMPLETED])
        failed = len([t for t in history if t.status == TaskStatus.FAILED])
        
        self.active_label.setText(f"活动任务: {len(active_tasks)}")
        self.completed_label.setText(f"已完成: {completed}")
        self.failed_label.setText(f"失败: {failed}")
        
        # 清空表格
        self.task_table.setRowCount(0)
        
        # 显示活动任务和最近的历史任务
        display_tasks = active_tasks + history[:20]
        
        for task in display_tasks:
            row = self.task_table.rowCount()
            self.task_table.insertRow(row)
            
            # 类型
            type_text = {
                'video_process': '[CINEMA] 视频处理',
                'audio_recognition': '[MICROPHONE] 音频识别',
                'translation': '[WEB] 翻译',
                'tts': '[SOUND] 配音',
                'rewrite': '[NOTE] 洗稿',
                'batch': '📁 批量'
            }.get(task.type.value, task.type.value)
            self.task_table.setItem(row, 0, QTableWidgetItem(type_text))
            
            # 文件
            file_name = task.input_data.get('file', task.input_data.get('text', ''))[:30]
            self.task_table.setItem(row, 1, QTableWidgetItem(file_name))
            
            # 状态
            status_text = {
                TaskStatus.PENDING: '⏳ 等待中',
                TaskStatus.RUNNING: '▶️ 运行中',
                TaskStatus.PAUSED: '⏸️ 已暂停',
                TaskStatus.COMPLETED: '[OK] 已完成',
                TaskStatus.FAILED: '[ERROR] 失败',
                TaskStatus.CANCELLED: '🚫 已取消'
            }.get(task.status, str(task.status.value))
            
            status_item = QTableWidgetItem(status_text)
            
            # 设置状态颜色
            if task.status == TaskStatus.COMPLETED:
                status_item.setForeground(QColor(39, 174, 96))
            elif task.status == TaskStatus.FAILED:
                status_item.setForeground(QColor(231, 76, 60))
            elif task.status == TaskStatus.RUNNING:
                status_item.setForeground(QColor(52, 152, 219))
            
            self.task_table.setItem(row, 2, status_item)
            
            # 进度
            if task.status in [TaskStatus.RUNNING, TaskStatus.PAUSED]:
                progress_widget = QProgressBar()
                progress_widget.setValue(task.progress)
                progress_widget.setMaximumHeight(20)
                self.task_table.setCellWidget(row, 3, progress_widget)
            else:
                self.task_table.setItem(row, 3, QTableWidgetItem(f"{task.progress}%"))
            
            # 开始时间
            if task.start_time:
                time_str = task.start_time.strftime("%H:%M:%S")
            else:
                time_str = "-"
            self.task_table.setItem(row, 4, QTableWidgetItem(time_str))
            
            # 操作按钮
            if task.status in [TaskStatus.PENDING, TaskStatus.RUNNING, TaskStatus.PAUSED]:
                btn_widget = QWidget()
                btn_layout = QHBoxLayout()
                btn_layout.setContentsMargins(5, 2, 5, 2)
                
                if task.status == TaskStatus.RUNNING:
                    pause_btn = QPushButton("暂停")
                    pause_btn.clicked.connect(lambda checked, tid=task.id: self.pause_task(tid))
                    btn_layout.addWidget(pause_btn)
                elif task.status == TaskStatus.PAUSED:
                    resume_btn = QPushButton("继续")
                    resume_btn.clicked.connect(lambda checked, tid=task.id: self.resume_task(tid))
                    btn_layout.addWidget(resume_btn)
                
                cancel_btn = QPushButton("取消")
                cancel_btn.clicked.connect(lambda checked, tid=task.id: self.cancel_task(tid))
                btn_layout.addWidget(cancel_btn)
                
                btn_widget.setLayout(btn_layout)
                self.task_table.setCellWidget(row, 5, btn_widget)
            else:
                self.task_table.setItem(row, 5, QTableWidgetItem(""))
    
    def pause_task(self, task_id):
        """暂停任务"""
        if self.task_manager.pause_task(task_id):
            self.update_task_display()
    
    def resume_task(self, task_id):
        """恢复任务"""
        if self.task_manager.resume_task(task_id):
            self.update_task_display()
    
    def cancel_task(self, task_id):
        """取消任务"""
        if self.task_manager.cancel_task(task_id):
            self.update_task_display()
    
    def on_task_progress(self, task):
        """任务进度更新回调"""
        # 由定时器统一更新，避免频繁刷新
        pass
    
    def on_task_completed(self, task):
        """任务完成回调"""
        self.update_task_display()
        
        # 显示通知
        if hasattr(self, 'app_core') and self.app_core:
            QMessageBox.information(self, "任务完成", f"任务 {task.id[:8]} 已完成")
    
    def on_task_failed(self, task):
        """任务失败回调"""
        self.update_task_display()
        
        # 显示错误
        if hasattr(self, 'app_core') and self.app_core:
            QMessageBox.warning(self, "任务失败", f"任务 {task.id[:8]} 失败: {task.error_message}")

# ==================== 设置页面 ====================
class SettingsPage(BasePage):
    """设置页面"""
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        layout.addWidget(self.create_page_header(
            "⚙️ 系统设置",
            "配置系统参数"
        ))
        
        # 网络设置
        network_card = MimiCard("网络设置")
        network_layout = QVBoxLayout()
        
        # 代理设置
        proxy_layout = QHBoxLayout()
        proxy_layout.addWidget(QLabel("代理地址:"))
        self.proxy_input = QLineEdit()
        self.proxy_input.setPlaceholderText("http://127.0.0.1:7890")
        proxy_layout.addWidget(self.proxy_input)
        
        test_btn = MimiButton("测试连接", "primary")
        proxy_layout.addWidget(test_btn)
        
        network_layout.addLayout(proxy_layout)
        
        # 网络状态
        status_label = QLabel("当前网络状态: 正常")
        status_label.setStyleSheet("color: #27ae60;")
        network_layout.addWidget(status_label)
        
        network_card.add_content(self.create_widget_from_layout(network_layout))
        layout.addWidget(network_card)
        
        # 模型设置
        model_card = MimiCard("模型设置")
        model_layout = QVBoxLayout()
        
        # 模型路径
        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel("模型目录:"))
        self.model_path = QLineEdit()
        self.model_path.setText("models")
        path_layout.addWidget(self.model_path)
        
        browse_btn = MimiButton("浏览", "primary")
        path_layout.addWidget(browse_btn)
        
        model_layout.addLayout(path_layout)
        
        # 已安装模型
        model_info = QLabel("已安装模型: 3个")
        model_layout.addWidget(model_info)
        
        download_btn = MimiButton("下载新模型", "success")
        model_layout.addWidget(download_btn)
        
        model_card.add_content(self.create_widget_from_layout(model_layout))
        layout.addWidget(model_card)
        
        # 界面设置
        ui_card = MimiCard("界面设置")
        ui_layout = QVBoxLayout()
        
        # 主题选择
        theme_layout = QHBoxLayout()
        theme_layout.addWidget(QLabel("界面主题:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["默认主题", "深色主题", "浅色主题"])
        theme_layout.addWidget(self.theme_combo)
        theme_layout.addStretch()
        ui_layout.addLayout(theme_layout)
        
        # 语言选择
        lang_layout = QHBoxLayout()
        lang_layout.addWidget(QLabel("界面语言:"))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["简体中文", "English", "日本語"])
        lang_layout.addWidget(self.lang_combo)
        lang_layout.addStretch()
        ui_layout.addLayout(lang_layout)
        
        # 其他选项
        self.auto_save = QCheckBox("自动保存设置")
        self.auto_save.setChecked(True)
        ui_layout.addWidget(self.auto_save)
        
        ui_card.add_content(self.create_widget_from_layout(ui_layout))
        layout.addWidget(ui_card)
        
        # 保存按钮
        save_layout = QHBoxLayout()
        save_btn = MimiButton("保存设置", "success")
        save_layout.addWidget(save_btn)
        save_layout.addStretch()
        layout.addLayout(save_layout)
        
        layout.addStretch()
    
    def create_widget_from_layout(self, layout):
        widget = QWidget()
        widget.setLayout(layout)
        return widget

# ==================== 导出 ====================
__all__ = [
    'DashboardPage', 'VideoProcessPage', 'BatchProcessPage',
    'VoiceRecognitionPage', 'TranslationPage', 'TTSPage',
    'RewritePage', 'PersonalPage', 'SettingsPage'
] 