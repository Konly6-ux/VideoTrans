#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试更新对话框显示
"""

import sys
from PySide6.QtWidgets import QApplication, QMessageBox
from seamless_update_manager import SeamlessUpdateManager

def test_update_dialog():
    """测试更新对话框"""
    app = QApplication(sys.argv)
    
    # 创建更新管理器
    update_manager = SeamlessUpdateManager(
        server_url="http://localhost:8080",
        current_version="1.1"
    )
    
    print("开始检查更新...")
    
    # 检查更新
    update_info = update_manager.check_for_updates()
    
    if update_info:
        print(f"检测到更新: {update_info}")
        
        if update_info.get('has_update'):
            if update_info.get('is_force_update'):
                print("处理强制更新")
                update_manager._handle_force_update(update_info)
            else:
                print("处理可选更新")
                update_manager._handle_optional_update(update_info)
        else:
            print("没有可用更新")
    else:
        print("更新检查失败")
    
    # 运行应用程序
    sys.exit(app.exec())

if __name__ == "__main__":
    test_update_dialog()