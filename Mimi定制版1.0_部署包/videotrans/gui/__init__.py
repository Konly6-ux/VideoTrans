# VideoTrans GUI模块 - 只保留增强版
from .enhanced_main import EnhancedMainWindow

# 为兼容性保留MainWindow别名
MainWindow = EnhancedMainWindow

__all__ = ['EnhancedMainWindow', 'MainWindow'] 