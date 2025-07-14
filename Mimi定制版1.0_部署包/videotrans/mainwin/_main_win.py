# -*- coding: utf-8 -*-
"""
MainWindow兼容层
为了保持与旧代码的兼容性，这里提供MainWindow类的桥接
只使用增强版EnhancedMainWindow
"""

# 直接导入增强版作为MainWindow
try:
    from videotrans.gui.enhanced_main import EnhancedMainWindow as MainWindow
except ImportError:
    # 如果增强版不可用，创建基本占位符
    from PySide6.QtWidgets import QMainWindow
    
    class MainWindow(QMainWindow):
        """基本的占位符MainWindow类"""
        def __init__(self):
            super().__init__()
            self.setWindowTitle("VideoTrans - 主窗口")
            self.resize(800, 600)

# 导出MainWindow以供其他模块使用
__all__ = ['MainWindow']
