#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版启动脚本
"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "videotrans"))

# 设置环境变量
os.environ['PYTHONPATH'] = str(project_root) + os.pathsep + str(project_root / "videotrans")

try:
    # 导入并运行主程序
    from sp import StartWindow
    import sys
    from PyQt5.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    window = StartWindow()
    window.show()
    sys.exit(app.exec_())
    
except ImportError as e:
    print(f"[ERROR] 导入错误: {e}")
    print("请确保所有依赖已正确安装")
    input("按回车键退出...")
except Exception as e:
    print(f"[ERROR] 启动错误: {e}")
    input("按回车键退出...")
