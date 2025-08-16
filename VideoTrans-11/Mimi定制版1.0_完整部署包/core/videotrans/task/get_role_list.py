# -*- coding: utf-8 -*-
"""
获取角色列表任务模块
"""

from PySide6.QtCore import QThread, Signal

class GetRoleWorker(QThread):
    """获取角色列表的工作线程"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
    def run(self):
        """执行获取角色列表任务"""
        try:
            # 这里可以添加获取角色列表的逻辑
            # 目前作为占位符
            pass
        except Exception as e:
            print(f"GetRoleWorker error: {e}")
