#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
无缝更新管理器
实现类似市面上流行软件的自动更新逻辑，用户无需感知后端操作
"""

import os
import sys
import json
import time
import hashlib
import requests
import subprocess
from pathlib import Path
from typing import Dict, Optional, Callable
from datetime import datetime
from threading import Thread, Event
from version_manager import VersionManager
from auto_update_handler import AutoUpdateHandler

try:
    from PySide6.QtWidgets import (
        QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
        QPushButton, QProgressBar, QTextEdit, QApplication,
        QMessageBox, QSystemTrayIcon, QMenu
    )
    from PySide6.QtCore import Qt, QTimer, Signal, QObject, QThread
    from PySide6.QtGui import QIcon, QPixmap
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False
    print("GUI组件不可用，将使用命令行模式")

class UpdateNotification(QObject if GUI_AVAILABLE else object):
    """更新通知管理器"""
    
    if GUI_AVAILABLE:
        update_available = Signal(dict)
        download_progress = Signal(int)
        download_complete = Signal(bool)
    
    def __init__(self):
        if GUI_AVAILABLE:
            super().__init__()
        self.tray_icon = None
        self.setup_tray_icon()
    
    def setup_tray_icon(self):
        """设置系统托盘图标"""
        if not GUI_AVAILABLE:
            return
        
        try:
            app = QApplication.instance()
            if app and QSystemTrayIcon.isSystemTrayAvailable():
                self.tray_icon = QSystemTrayIcon()
                
                # 设置图标（使用默认图标或自定义图标）
                icon_path = Path(__file__).parent / 'icon.ico'
                if icon_path.exists():
                    self.tray_icon.setIcon(QIcon(str(icon_path)))
                else:
                    # 使用系统默认图标
                    self.tray_icon.setIcon(app.style().standardIcon(app.style().SP_ComputerIcon))
                
                self.tray_icon.setToolTip("VideoTrans")
                
                # 创建托盘菜单
                tray_menu = QMenu()
                tray_menu.addAction("检查更新", self.manual_check_update)
                tray_menu.addSeparator()
                tray_menu.addAction("退出", app.quit)
                
                self.tray_icon.setContextMenu(tray_menu)
                self.tray_icon.show()
                
        except Exception as e:
            print(f"设置系统托盘失败: {e}")
    
    def show_update_notification(self, update_info: Dict):
        """显示更新通知"""
        if self.tray_icon and self.tray_icon.isVisible():
            title = "发现新版本"
            message = f"VideoTrans {update_info.get('latest_version')} 可用\n点击查看详情"
            self.tray_icon.showMessage(title, message, QSystemTrayIcon.Information, 5000)
    
    def manual_check_update(self):
        """手动检查更新"""
        # 这里可以触发手动更新检查
        pass

class SeamlessUpdateManager:
    """无缝更新管理器"""
    
    def __init__(self, server_url: str = None, current_version: str = None):
        self.version_manager = VersionManager()
        self.update_handler = AutoUpdateHandler()
        self.notification = UpdateNotification() if GUI_AVAILABLE else None
        
        # 服务器配置
        self.server_url = server_url or self.version_manager.get_update_url()
        self.current_version = current_version or self.version_manager.get_current_version()
        
        # 更新状态
        self.is_checking = False
        self.is_downloading = False
        self.download_progress = 0
        self.last_check_time = 0
        self.check_interval = 3600  # 1小时检查一次
        
        # 回调函数
        self.on_update_available = None
        self.on_download_progress = None
        self.on_update_ready = None
        
        # 启动后台检查
        self.start_background_check()
    
    def start_background_check(self):
        """启动后台更新检查"""
        def background_worker():
            while True:
                try:
                    current_time = time.time()
                    if current_time - self.last_check_time >= self.check_interval:
                        self.check_for_updates(silent=True)
                        self.last_check_time = current_time
                    
                    time.sleep(60)  # 每分钟检查一次是否需要更新检查
                    
                except Exception as e:
                    print(f"后台更新检查异常: {e}")
                    time.sleep(300)  # 出错后等待5分钟再试
        
        # 启动后台线程
        background_thread = Thread(target=background_worker, daemon=True)
        background_thread.start()
    
    def check_for_updates(self, silent: bool = False) -> Optional[Dict]:
        """
        检查更新
        
        Args:
            silent: 是否静默检查（不显示UI）
            
        Returns:
            Dict: 更新信息，如果没有更新则返回None
        """
        if self.is_checking:
            return None
        
        self.is_checking = True
        
        try:
            if not silent:
                print("[SEARCH] 检查软件更新...")
            
            # 构建检查更新的URL
            check_url = f"{self.server_url}/api/v1/update/check"
            params = {'version': self.current_version}
            
            # 发送请求
            response = requests.get(check_url, params=params, timeout=10)
            response.raise_for_status()
            
            update_info = response.json()
            
            if update_info.get('has_update'):
                if not silent:
                    print(f"[REFRESH] 发现新版本: {update_info.get('latest_version')}")
                
                # 显示通知
                if self.notification:
                    self.notification.show_update_notification(update_info)
                
                # 调用回调函数
                if self.on_update_available:
                    self.on_update_available(update_info)
                
                # 根据更新类型决定处理方式
                if update_info.get('is_force_update'):
                    # 强制更新：立即处理
                    self._handle_force_update(update_info)
                else:
                    # 可选更新：后台下载，用户决定何时安装
                    self._handle_optional_update(update_info)
                
                return update_info
            else:
                if not silent:
                    print("[OK] 当前版本是最新版本")
                return None
                
        except requests.RequestException as e:
            if not silent:
                print(f"[WARN] 检查更新失败: {e}")
            return None
        except Exception as e:
            if not silent:
                print(f"[WARN] 更新检查异常: {e}")
            return None
        finally:
            self.is_checking = False
    
    def _handle_force_update(self, update_info: Dict):
        """处理强制更新"""
        print(f"[WARN] 检测到强制更新: {update_info.get('latest_version')}")
        
        if GUI_AVAILABLE:
            try:
                from PySide6.QtWidgets import QMessageBox, QApplication
                from PySide6.QtCore import QTimer, QEventLoop
                
                # 确保在主线程中显示对话框
                app = QApplication.instance()
                if app is None:
                    print("[ERROR] 没有QApplication实例，无法显示对话框")
                    sys.exit(1)
                
                print("🔔 准备显示强制更新对话框...")
                
                # 使用QTimer延迟显示对话框，确保事件循环有时间处理
                dialog_result = {'reply': None, 'completed': False}
                
                def show_force_update_dialog():
                    try:
                        print("[MOBILE] 正在显示强制更新对话框...")
                        
                        # 显示强制更新对话框
                        update_description = update_info.get('update_description', '修复bug和性能优化')
                        
                        reply = QMessageBox.question(
                            None,
                            "强制更新 - Mimi定制版",
                            f"检测到强制更新版本 {update_info.get('latest_version')}\n\n"
                            f"当前版本: {self.current_version}\n"
                            f"最新版本: {update_info.get('latest_version')}\n\n"
                            f"更新内容:\n{update_description}\n\n"
                            "此更新为强制更新，程序将自动下载并安装。\n"
                            "点击确定开始更新，或取消退出程序。",
                            QMessageBox.Ok | QMessageBox.Cancel,
                            QMessageBox.Ok
                        )
                        
                        dialog_result['reply'] = reply
                        dialog_result['completed'] = True
                        
                        print(f"📋 用户选择: {'确定' if reply == QMessageBox.Ok else '取消'}")
                        
                        if reply == QMessageBox.Ok:
                            print("[REFRESH] 用户确认强制更新，开始下载...")
                            # 这里不立即下载，而是提示用户手动重启
                            QMessageBox.information(
                                None,
                                "更新提示",
                                f"强制更新到版本 {update_info.get('latest_version')} 已确认。\n\n"
                                "程序将退出，请手动重启以完成更新。\n\n"
                                f"下载地址: {update_info.get('download_url', '')}",
                                QMessageBox.Ok
                            )
                            print("[OK] 强制更新对话框已显示，程序将退出")
                        else:
                            print("[ERROR] 用户取消强制更新，程序将退出")
                            QMessageBox.information(
                                None,
                                "程序退出",
                                "由于取消强制更新，程序将退出。",
                                QMessageBox.Ok
                            )
                        
                    except Exception as e:
                        print(f"[ERROR] 显示强制更新对话框失败: {e}")
                        dialog_result['completed'] = True
                        dialog_result['reply'] = QMessageBox.Cancel
                
                # 使用QTimer延迟执行，确保在事件循环中显示对话框
                QTimer.singleShot(100, show_force_update_dialog)
                
                # 等待对话框完成（使用事件循环处理）
                import time
                wait_time = 0
                max_wait = 60  # 最多等待60秒
                
                while not dialog_result['completed'] and wait_time < max_wait:
                    app.processEvents()  # 处理事件循环
                    time.sleep(0.1)
                    wait_time += 0.1
                
                if not dialog_result['completed']:
                    print("[TIME] 强制更新对话框超时，程序将退出")
                    sys.exit(1)
                
                # 强制更新必须退出程序
                print("[EXIT] 强制更新处理完成，程序即将退出")
                sys.exit(0)
                
            except Exception as e:
                print(f"[ERROR] 处理强制更新失败: {e}")
                print("[WARN] 强制更新处理失败，程序将退出")
                sys.exit(1)
        else:
            # 命令行模式
            print("[WARN] 命令行模式检测到强制更新")
            print(f"请手动下载更新: {update_info.get('download_url')}")
            sys.exit(1)
    
    def _handle_optional_update(self, update_info: Dict):
        """处理可选更新"""
        print(f"[TIP] 发现可选更新: {update_info.get('latest_version')}")
        
        if GUI_AVAILABLE:
            try:
                from PySide6.QtWidgets import QMessageBox, QApplication
                from PySide6.QtCore import QTimer
                
                # 确保在主线程中显示对话框
                app = QApplication.instance()
                if app is None:
                    print("[ERROR] 没有QApplication实例，无法显示对话框")
                    return
                
                # 创建一个标志来跟踪用户选择
                user_choice = {'choice': None, 'completed': False}
                
                def show_dialog():
                    try:
                        # 显示可选更新对话框
                        reply = QMessageBox.question(
                            None,
                            "可选更新 - Mimi定制版",
                            f"发现新版本 {update_info.get('latest_version')}\n\n"
                            f"当前版本: {self.current_version}\n"
                            f"最新版本: {update_info.get('latest_version')}\n\n"
                            f"更新内容:\n{update_info.get('description', '修复bug和性能优化')}\n\n"
                            "是否现在更新？\n\n"
                            "选择'是'将下载更新包，重启后自动安装。\n"
                            "选择'否'将跳过此次更新。",
                            QMessageBox.Yes | QMessageBox.No,
                            QMessageBox.Yes
                        )
                        
                        user_choice['choice'] = reply
                        user_choice['completed'] = True
                        
                        if reply == QMessageBox.Yes:
                            print("[REFRESH] 用户选择更新，开始下载...")
                            self._download_update(update_info)
                            print("[OK] 可选更新下载完成，重启后将自动安装")
                        else:
                            print("⏭️ 用户跳过更新")
                            
                    except Exception as e:
                        print(f"[ERROR] 显示可选更新对话框失败: {e}")
                        user_choice['completed'] = True
                        # 降级处理：后台下载
                        print("[REFRESH] 降级处理：后台下载更新")
                        self._download_update(update_info)
                
                # 使用QTimer确保在主线程中执行
                QTimer.singleShot(100, show_dialog)
                
                # 等待用户响应（最多等待30秒）
                import time
                wait_time = 0
                while not user_choice['completed'] and wait_time < 30:
                    app.processEvents()
                    time.sleep(0.1)
                    wait_time += 0.1
                
                if not user_choice['completed']:
                    print("[TIME] 用户响应超时，跳过更新")
                    
            except Exception as e:
                print(f"[ERROR] 处理可选更新失败: {e}")
                # 降级处理：后台下载
                print("[REFRESH] 降级处理：后台下载更新")
                self._download_update(update_info)
        else:
            # 命令行模式：后台下载
            print("[DOWNLOAD] 命令行模式：后台下载更新")
            self._download_update(update_info)
    
    def _download_update(self, update_info: Dict, force: bool = False, background: bool = False):
        """下载更新"""
        if self.is_downloading:
            return
        
        self.is_downloading = True
        self.download_progress = 0
        
        def download_worker():
            try:
                version = update_info.get('latest_version')
                download_url = f"{self.server_url}/api/v1/update/download/{version}"
                
                if not background:
                    print(f"[DOWNLOAD] 开始下载更新包: {version}")
                
                # 下载文件
                response = requests.get(download_url, stream=True, timeout=30)
                response.raise_for_status()
                
                # 获取文件大小
                total_size = int(response.headers.get('content-length', 0))
                downloaded_size = 0
                
                # 保存文件
                filename = f"VideoTrans_v{version}.exe"
                filepath = Path(__file__).parent / filename
                
                with open(filepath, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded_size += len(chunk)
                            
                            # 更新进度
                            if total_size > 0:
                                progress = int((downloaded_size / total_size) * 100)
                                self.download_progress = progress
                                
                                if self.on_download_progress:
                                    self.on_download_progress(progress)
                
                # 验证文件完整性
                if self._verify_download(filepath, update_info):
                    if not background:
                        print("[OK] 更新包下载完成")
                    
                    # 准备更新
                    self.update_handler.prepare_for_update(
                        version, 
                        update_info.get('update_description', '').split('\n')
                    )
                    
                    if force:
                        # 强制更新：不立即安装，而是提示用户重启
                        if GUI_AVAILABLE:
                            try:
                                from PySide6.QtWidgets import QMessageBox
                                from PySide6.QtCore import QTimer
                                
                                def show_restart_notification():
                                    msg = QMessageBox()
                                    msg.setWindowTitle("更新下载完成")
                                    msg.setText(f"版本 {update_info.get('latest_version')} 已下载完成")
                                    msg.setInformativeText("请在方便时重启程序以完成更新安装。")
                                    msg.setStandardButtons(QMessageBox.Ok)
                                    msg.show()
                                    
                                    # 5秒后自动关闭
                                    QTimer.singleShot(5000, msg.close)
                                
                                # 延迟显示通知
                                QTimer.singleShot(500, show_restart_notification)
                                
                            except Exception as e:
                                print(f"显示重启通知失败: {e}")
                                print("[TIP] 强制更新已下载完成，请重启程序以完成安装")
                        else:
                            print("[TIP] 强制更新已下载完成，请重启程序以完成安装")
                            
                        # 通知回调函数
                        if self.on_update_ready:
                            self.on_update_ready(filepath)
                    else:
                        # 可选更新：通知用户可以安装
                        if self.on_update_ready:
                            self.on_update_ready(filepath)
                        else:
                            print("[TIP] 更新已下载完成，重启程序后将自动安装")
                else:
                    print("[ERROR] 更新包验证失败")
                    filepath.unlink(missing_ok=True)
                    
            except Exception as e:
                print(f"下载更新失败: {e}")
            finally:
                self.is_downloading = False
        
        # 启动下载线程
        download_thread = Thread(target=download_worker, daemon=True)
        download_thread.start()
    
    def _verify_download(self, filepath: Path, update_info: Dict) -> bool:
        """验证下载文件的完整性"""
        try:
            expected_hash = update_info.get('file_hash')
            if not expected_hash:
                return True  # 如果没有提供哈希值，跳过验证
            
            # 计算文件哈希
            sha256_hash = hashlib.sha256()
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            
            file_hash = sha256_hash.hexdigest()
            return file_hash == expected_hash
            
        except Exception as e:
            print(f"验证文件完整性失败: {e}")
            return False
    
    def _install_update(self, update_file: Path):
        """安装更新"""
        try:
            print("[REFRESH] 正在安装更新...")
            
            # 启动安装程序
            subprocess.Popen([str(update_file)], shell=True)
            
            # 退出当前程序
            print("[EXIT] 程序将退出以完成更新")
            if GUI_AVAILABLE:
                app = QApplication.instance()
                if app:
                    app.quit()
            else:
                sys.exit(0)
                
        except Exception as e:
            print(f"安装更新失败: {e}")
    
    def _show_force_update_dialog(self, update_info: Dict):
        """显示强制更新对话框"""
        if not GUI_AVAILABLE:
            return
        
        try:
            from enhanced_update_manager import EnhancedUpdateDialog
            
            app = QApplication.instance()
            if not app:
                app = QApplication(sys.argv)
            
            dialog = EnhancedUpdateDialog(update_info)
            dialog.exec()
            
        except ImportError:
            # 使用简单的消息框
            msg = QMessageBox()
            msg.setWindowTitle("强制更新")
            msg.setText(f"发现新版本 {update_info.get('latest_version')}")
            msg.setInformativeText("此版本需要强制更新，程序将自动下载并安装。")
            msg.setStandardButtons(QMessageBox.Ok)
            msg.exec()
            
            # 开始下载
            self._download_update(update_info, force=True)
    
    def check_update_info_only(self, silent: bool = False) -> Optional[Dict]:
        """仅检查更新信息，不处理更新"""
        if self.is_checking:
            if not silent:
                print("[WARN] 更新检查正在进行中，跳过")
            return None
        
        self.is_checking = True
        
        try:
            if not silent:
                print("[SEARCH] 检查软件更新...")
            
            # 构建检查更新的URL
            check_url = f"{self.server_url}/api/v1/update/check"
            params = {'version': self.current_version}
            
            if not silent:
                print(f"[WEB] 请求URL: {check_url}")
                print(f"📋 请求参数: {params}")
            
            # 发送请求
            response = requests.get(check_url, params=params, timeout=10)
            response.raise_for_status()
            
            if not silent:
                print(f"📡 响应状态码: {response.status_code}")
                print(f"📄 响应内容: {response.text[:200]}...")
            
            update_info = response.json()
            
            if not silent:
                print(f"[PACKAGE] 解析后的更新信息: {update_info}")
                print(f"[SEARCH] has_update: {update_info.get('has_update')}")
                print(f"[SEARCH] latest_version: {update_info.get('latest_version')}")
                print(f"[SEARCH] is_force_update: {update_info.get('is_force_update')}")
            
            if update_info.get('has_update'):
                if not silent:
                    print(f"[REFRESH] 发现新版本: {update_info.get('latest_version')}")
                return update_info
            else:
                if not silent:
                    print("[OK] 当前版本是最新版本")
                return None
                
        except requests.RequestException as e:
            if not silent:
                print(f"[WARN] 检查更新失败: {e}")
            return None
        except Exception as e:
            if not silent:
                print(f"[ERROR] 更新检查异常: {e}")
            return None
        finally:
            self.is_checking = False
    
    def manual_check_update(self) -> Optional[Dict]:
        """手动检查更新（仅返回信息，不处理）"""
        return self.check_update_info_only(silent=False)
    
    def set_callbacks(self, 
                     on_update_available: Callable = None,
                     on_download_progress: Callable = None,
                     on_update_ready: Callable = None):
        """设置回调函数"""
        self.on_update_available = on_update_available
        self.on_download_progress = on_download_progress
        self.on_update_ready = on_update_ready
    
    def get_update_status(self) -> Dict:
        """获取更新状态"""
        return {
            'is_checking': self.is_checking,
            'is_downloading': self.is_downloading,
            'download_progress': self.download_progress,
            'current_version': self.current_version,
            'last_check_time': self.last_check_time
        }


def main():
    """测试主函数"""
    if GUI_AVAILABLE:
        app = QApplication(sys.argv)
    
    # 创建更新管理器
    update_manager = SeamlessUpdateManager()
    
    # 设置回调函数
    def on_update_available(update_info):
        print(f"回调: 发现更新 {update_info.get('latest_version')}")
    
    def on_download_progress(progress):
        print(f"下载进度: {progress}%")
    
    def on_update_ready(filepath):
        print(f"更新准备就绪: {filepath}")
    
    update_manager.set_callbacks(
        on_update_available=on_update_available,
        on_download_progress=on_download_progress,
        on_update_ready=on_update_ready
    )
    
    # 手动检查更新
    print("手动检查更新...")
    update_info = update_manager.manual_check_update()
    
    if update_info:
        print(f"发现更新: {update_info}")
    else:
        print("没有可用更新")
    
    if GUI_AVAILABLE:
        # 保持程序运行以测试后台更新
        print("程序运行中，后台将定期检查更新...")
        sys.exit(app.exec())
    else:
        print("命令行模式测试完成")


if __name__ == '__main__':
    main()