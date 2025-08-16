#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最终授权验证测试脚本
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def test_license_dialog():
    """测试授权验证对话框"""
    try:
        from PySide6.QtWidgets import QApplication
        from videotrans.license import show_license_dialog
        
        # 创建应用程序实例
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        print("🧪 测试授权验证对话框...")
        print("💡 请在弹出的对话框中测试:")
        print("   1. 按钮是否可见")
        print("   2. 按钮文字是否清晰")
        print("   3. 按钮是否可以点击")
        print("   4. 输入框是否可用")
        
        # 显示授权验证对话框
        result = show_license_dialog(
            parent=None,
            software_name="VideoTrans Mimi定制版",
            version="1.4",
            license_manager=None
        )
        
        print(f"📋 授权验证对话框结果: {result}")
        
        if result:
            print("✅ 授权验证成功")
        else:
            print("❌ 授权验证失败或用户取消")
        
        return True
        
    except Exception as e:
        print(f"❌ 授权验证对话框测试失败: {e}")
        import traceback
        print(f"详细错误: {traceback.format_exc()}")
        return False

if __name__ == "__main__":
    success = test_license_dialog()
    sys.exit(0 if success else 1)
