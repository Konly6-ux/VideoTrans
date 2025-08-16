#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VideoTrans - 主程序启动文件（带强制更新检查）
在程序启动时检查更新，如果有强制更新则阻止旧版本运行
"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / 'videotrans'))

try:
    from PySide6.QtWidgets import QApplication, QMessageBox, QSplashScreen
    from PySide6.QtCore import Qt, QTimer
    from PySide6.QtGui import QPixmap, QFont
except ImportError:
    print("错误: 缺少PySide6依赖，请安装: pip install PySide6")
    sys.exit(1)

try:
    from videotrans.license.license_manager import LicenseManager
    from enhanced_update_manager import EnhancedUpdateManager, EnhancedUpdateDialog
except ImportError as e:
    print(f"错误: 无法导入必要模块: {e}")
    sys.exit(1)


class StartupManager:
    """启动管理器"""
    
    def __init__(self):
        self.app = None
        self.splash = None
        self.license_manager = LicenseManager()
        self.update_manager = EnhancedUpdateManager(
            server_url=self.license_manager.update_server_url,
            current_version=self.license_manager.software_version
        )
    
    def show_splash_screen(self):
        """显示启动画面"""
        try:
            # 创建启动画面
            splash_pixmap = QPixmap(400, 300)
            splash_pixmap.fill(Qt.white)
            
            self.splash = QSplashScreen(splash_pixmap)
            self.splash.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.SplashScreen)
            
            # 设置字体
            font = QFont("Arial", 12)
            self.splash.setFont(font)
            
            self.splash.show()
            self.splash.showMessage("VideoTrans 正在启动...", Qt.AlignCenter | Qt.AlignBottom, Qt.black)
            
            # 处理事件以显示启动画面
            self.app.processEvents()
            
        except Exception as e:
            print(f"显示启动画面失败: {e}")
    
    def update_splash_message(self, message):
        """更新启动画面消息"""
        if self.splash:
            self.splash.showMessage(message, Qt.AlignCenter | Qt.AlignBottom, Qt.black)
            self.app.processEvents()
    
    def check_force_update(self):
        """检查强制更新"""
        self.update_splash_message("正在检查更新...")
        
        try:
            update_info = self.update_manager.check_update()
            
            if update_info.get('has_update'):
                if update_info.get('is_force_update'):
                    # 强制更新：显示更新对话框并阻止程序继续
                    self.update_splash_message("发现强制更新，正在准备...")
                    
                    if self.splash:
                        self.splash.close()
                    
                    # 显示强制更新对话框
                    dialog = EnhancedUpdateDialog(update_info)
                    dialog.setWindowTitle("强制更新 - VideoTrans")
                    
                    # 显示警告消息
                    QMessageBox.warning(
                        None, 
                        "强制更新", 
                        f"检测到新版本 {update_info.get('latest_version')}\n\n"
                        f"当前版本 {update_info.get('current_version')} 已停止支持，\n"
                        "必须更新到最新版本才能继续使用。\n\n"
                        "点击确定开始更新过程。"
                    )
                    
                    dialog.exec_()
                    
                    # 如果到达这里，说明用户关闭了更新对话框
                    # 强制更新情况下应该退出程序
                    QMessageBox.critical(
                        None,
                        "无法继续",
                        "必须更新到最新版本才能使用软件。\n程序即将退出。"
                    )
                    sys.exit(0)
                    
                else:
                    # 可选更新：显示提示但允许继续
                    self.update_splash_message("发现可选更新...")
                    
                    if self.splash:
                        self.splash.close()
                    
                    reply = QMessageBox.question(
                        None,
                        "发现更新",
                        f"发现新版本 {update_info.get('latest_version')}\n\n"
                        f"当前版本: {update_info.get('current_version')}\n"
                        f"最新版本: {update_info.get('latest_version')}\n\n"
                        "是否立即更新？",
                        QMessageBox.Yes | QMessageBox.No,
                        QMessageBox.Yes
                    )
                    
                    if reply == QMessageBox.Yes:
                        dialog = EnhancedUpdateDialog(update_info)
                        dialog.exec_()
                        # 更新完成后继续启动
                    
                    # 继续启动程序
                    return True
            else:
                # 没有更新，继续启动
                self.update_splash_message("当前已是最新版本")
                return True
                
        except Exception as e:
            # 更新检查失败，显示警告但允许继续
            self.update_splash_message("更新检查失败，继续启动...")
            print(f"更新检查失败: {e}")
            
            # 显示警告但不阻止启动
            QMessageBox.warning(
                None,
                "更新检查失败",
                f"无法检查软件更新:\n{e}\n\n程序将继续启动，但建议检查网络连接。"
            )
            return True
    
    def check_license(self):
        """检查许可证"""
        self.update_splash_message("正在验证许可证...")
        
        try:
            # 尝试离线验证
            success, message, days_remaining = self.license_manager.verify_license(allow_offline=True)
            
            if success:
                self.update_splash_message(f"许可证验证成功 (剩余{days_remaining}天)")
                return True
            else:
                # 需要输入许可证
                if self.splash:
                    self.splash.close()
                
                from videotrans.license.license_dialog import LicenseDialog
                
                dialog = LicenseDialog()
                if dialog.exec_() == dialog.Accepted:
                    return True
                else:
                    return False
                    
        except Exception as e:
            print(f"许可证检查失败: {e}")
            
            if self.splash:
                self.splash.close()
            
            QMessageBox.critical(
                None,
                "许可证错误",
                f"许可证验证失败:\n{e}\n\n程序无法启动。"
            )
            return False
    
    def start_main_application(self):
        """启动主应用程序"""
        self.update_splash_message("正在启动主程序...")
        
        try:
            # 导入主程序
            from videotrans.gui.enhanced_main import EnhancedMainWindow
            
            # 关闭启动画面
            if self.splash:
                self.splash.finish(None)
            
            # 创建主窗口
            main_window = EnhancedMainWindow()
            main_window.show()
            
            return main_window
            
        except ImportError:
            # 如果没有增强版本，使用标准版本
            try:
                from videotrans.gui.main_window import MainWindow
                
                if self.splash:
                    self.splash.finish(None)
                
                main_window = MainWindow()
                main_window.show()
                
                return main_window
                
            except ImportError as e:
                if self.splash:
                    self.splash.close()
                
                QMessageBox.critical(
                    None,
                    "启动失败",
                    f"无法启动主程序:\n{e}\n\n请检查程序安装是否完整。"
                )
                return None
        
        except Exception as e:
            if self.splash:
                self.splash.close()
            
            QMessageBox.critical(
                None,
                "启动失败",
                f"启动主程序时发生错误:\n{e}"
            )
            return None
    
    def run(self):
        """运行应用程序"""
        # 创建应用程序
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("VideoTrans")
        self.app.setApplicationVersion(self.license_manager.software_version)
        
        try:
            # 显示启动画面
            self.show_splash_screen()
            
            # 检查强制更新
            if not self.check_force_update():
                return 1
            
            # 检查许可证
            if not self.check_license():
                return 1
            
            # 启动主程序
            main_window = self.start_main_application()
            if not main_window:
                return 1
            
            # 运行应用程序
            return self.app.exec_()
            
        except KeyboardInterrupt:
            print("\n用户中断程序")
            return 0
        except Exception as e:
            print(f"程序运行时发生错误: {e}")
            
            if self.splash:
                self.splash.close()
            
            QMessageBox.critical(
                None,
                "程序错误",
                f"程序运行时发生错误:\n{e}"
            )
            return 1
        finally:
            if self.splash:
                self.splash.close()


def main():
    """主函数"""
    print("[START] VideoTrans 启动中...")
    print(f"📁 工作目录: {os.getcwd()}")
    print(f"🐍 Python版本: {sys.version}")
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("[ERROR] 错误: 需要Python 3.8或更高版本")
        return 1
    
    # 创建启动管理器并运行
    startup_manager = StartupManager()
    return startup_manager.run()


if __name__ == "__main__":
    sys.exit(main())