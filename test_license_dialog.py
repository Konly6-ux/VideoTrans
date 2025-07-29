#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 授权验证对话框独立测试
"""

import sys
import os
from pathlib import Path

# 添加项目路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "videotrans"))

try:
    from PySide6.QtWidgets import QApplication, QMessageBox
    from videotrans.license import show_license_dialog, LICENSE_AVAILABLE
    
    def test_license_dialog():
        """测试授权验证对话框"""
        print("[SECURE] 测试授权验证对话框...")
        print(f"📋 LICENSE_AVAILABLE: {LICENSE_AVAILABLE}")
        
        app = QApplication(sys.argv)
        
        try:
            result = show_license_dialog(
                software_name="VideoTrans Mimi定制版",
                version="1.0"
            )
            
            if result:
                print("[OK] 授权验证成功！")
                QMessageBox.information(None, "成功", "授权验证通过，可以正常使用软件！")
            else:
                print("[ERROR] 授权验证失败或被取消")
                QMessageBox.warning(None, "失败", "授权验证失败，程序将退出")
            
            return result
            
        except Exception as e:
            print(f"[ERROR] 对话框显示异常: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    if __name__ == "__main__":
        print("[START] 授权验证对话框独立测试")
        print("=" * 40)
        
        success = test_license_dialog()
        
        if success:
            print("\n[OK] 测试成功！授权验证对话框工作正常")
        else:
            print("\n[ERROR] 测试失败！请检查授权验证对话框")
        
        print("\n[TIP] 提示: 可以使用以下测试卡密:")
        print("  Kun-TEST-0002-DEMO (30天)")
        print("  Kun-EC15-7388-6EA2 (30天)")
        print("  Kun-E77C-7DE3-2384 (30天)")

except ImportError as e:
    print(f"[ERROR] 导入失败: {e}")
    print("[WARN] 请确保PySide6已安装: pip install PySide6")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] 程序异常: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1) 