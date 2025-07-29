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
    
    # 强制重置检查状态
    update_manager.is_checking = False
    print("已重置检查状态")
    
    # 仅检查更新信息，不自动处理
    update_info = update_manager.check_update_info_only()
    
    if update_info:
        print(f"检测到更新: {update_info}")
        
        if update_info.get('has_update'):
            if update_info.get('is_force_update'):
                print("检测到强制更新，手动调用处理方法")
                try:
                    update_manager._handle_force_update(update_info)
                except SystemExit as e:
                    print(f"强制更新处理完成，程序退出码: {e.code}")
                    return
            else:
                print("检测到可选更新")
                try:
                    update_manager._handle_optional_update(update_info)
                except Exception as e:
                    print(f"可选更新处理异常: {e}")
        else:
            print("没有可用更新")
    else:
        print("没有检测到更新或更新检查失败")
    
    print("测试完成")

if __name__ == "__main__":
    test_update_dialog()