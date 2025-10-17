#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
无滚轮控件 - 禁用鼠标滚轮操作的自定义控件
"""

from PySide6.QtCore import QEvent
from PySide6.QtWidgets import QComboBox, QCheckBox, QSpinBox, QDoubleSpinBox, QTimeEdit


class NoWheelComboBox(QComboBox):
    """禁用滚轮事件的下拉框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        # 安装事件过滤器
        self.installEventFilter(self)

    def eventFilter(self, obj, event):
        # 检测到滚轮事件时，直接过滤掉
        if event.type() == QEvent.Wheel:
            return True  # 返回 True 表示事件被过滤掉，不再传递
        return super().eventFilter(obj, event)


class NoWheelSpinBox(QSpinBox):
    """禁用滚轮事件的数字输入框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.installEventFilter(self)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Wheel:
            return True
        return super().eventFilter(obj, event)


class NoWheelDoubleSpinBox(QDoubleSpinBox):
    """禁用滚轮事件的浮点数输入框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.installEventFilter(self)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Wheel:
            return True
        return super().eventFilter(obj, event)


class NoWheelTimeEdit(QTimeEdit):
    """禁用滚轮事件的时间编辑器"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.installEventFilter(self)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Wheel:
            return True
        return super().eventFilter(obj, event)


# 为了兼容性，保持原有的类名
class NoWheelCheckBox(QCheckBox):
    """
    注意：QCheckBox本身通常不响应滚轮事件
    但如果有特殊需求，也可以禁用
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.installEventFilter(self)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Wheel:
            return True
        return super().eventFilter(obj, event) 