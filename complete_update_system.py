#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整的在线更新系统
实现真正的文件下载、安装、版本管理功能
"""

import os
import sys
import json
import time
import shutil
import hashlib
import zipfile
import requests
import subprocess
from pathlib import Path
from typing import Dict, Optional, Callable
from datetime import datetime
from threading import Thread, Event

try:
    from PySide6.QtWidgets import (
        QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
        QPushButton, QProgressBar, QTextEdit, QApplication,
        QMessageBox, QSystemTrayIcon, QMenu, QWidget
    )
    from PySide6.QtCore import Qt, QTimer, Signal, QObject, QThread, pyqtSignal
    from PySide6.QtGui import QIcon, QPixmap
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False
    print("GUI组件不可用，将使用命令行模式")

class DownloadProgressDialog(QDialog if GUI_AVAILABLE else object):
    """下载进度对话框"""
    
    def __init__(self, parent=None):
        if not GUI_AVAILABLE:
            return
            
        super().__init__(parent)
        self.setWindowTitle("正在下载更新")
        self.setFixedSize(400, 150)
        self.setModal(True)
        
        # 创建布局
        layout = QVBoxLayout()
        
        # 状态标签
        self.status_label = QLabel("准备下载...")
        layout.addWidget(self.status_label)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        layout.addWidget(self.progress_bar)
        
        # 详细信息
        self.detail_label = QLabel("")
        layout.addWidget(self.detail_label)
        
        # 取消按钮
        self.cancel_button = QPushButton("取消")
        self.cancel_button.clicked.connect(self.reject)
        layout.addWidget(self.cancel_button)
        
        self.setLayout(layout)
        
        # 下载状态
        self.is_cancelled = False
    
    def update_progress(self, progress: int, status: str = "", detail: str = ""):
        """更新进度"""
        if not GUI_AVAILABLE:
            return
            
        self.progress_bar.setValue(progress)
        if status:
            self.status_label.setText(status)
        if detail:
            self.detail_label.setText(detail)
        
        # 下载完成时禁用取消按钮
        if progress >= 100:
            self.cancel_button.setText("完成")
            self.cancel_button.clicked.disconnect()
            self.cancel_button.clicked.connect(self.accept)
    
    def closeEvent(self, event):
        """关闭事件"""
        self.is_cancelled = True
        event.accept()

class CompleteUpdateSystem:
    """完整的更新系统"""
    
    def __init__(self, server_url: str = None, current_version: str = None):
        self.server_url = server_url or "http://localhost:8080"
        self.current_version = current_version or "1.1"
        
        # 路径配置
        self.app_dir = Path(__file__).parent
        self.download_dir = self.app_dir / "downloads"
        self.backup_dir = self.app_dir / "backup"
        self.temp_dir = self.app_dir / "temp_update"
        
        # 确保目录存在
        self.download_dir.mkdir(exist_ok=True)
        self.backup_dir.mkdir(exist_ok=True)
        self.temp_dir.mkdir(exist_ok=True)
        
        # 状态管理
        self.is_downloading = False
        self.is_installing = False
        self.download_progress = 0
        
        # 回调函数
        self.on_download_progress = None
        self.on_download_complete = None
        self.on_install_complete = None
    
    def check_for_updates(self) -> Optional[Dict]:
        """检查更新"""
        try:
            print("[SEARCH] 检查软件更新...")
            
            # 构建检查更新的URL
            check_url = f"{self.server_url}/api/v1/update/check"
            params = {'version': self.current_version}
            
            # 发送请求
            response = requests.get(check_url, params=params, timeout=10)
            response.raise_for_status()
            
            update_info = response.json()
            
            if update_info.get('has_update'):
                print(f"[REFRESH] 发现新版本: {update_info.get('latest_version')}")
                return update_info
            else:
                print("[OK] 当前版本是最新版本")
                return None
                
        except requests.RequestException as e:
            print(f"[WARN] 检查更新失败: {e}")
            return None
        except Exception as e:
            print(f"[ERROR] 更新检查异常: {e}")
            return None
    
    def download_update(self, update_info: Dict, show_progress: bool = True) -> Optional[Path]:
        """下载更新包"""
        if self.is_downloading:
            print("[WARN] 已有下载任务在进行中")
            return None
        
        self.is_downloading = True
        self.download_progress = 0
        
        try:
            version = update_info.get('latest_version')
            download_url = update_info.get('download_url')
            
            if not download_url:
                print("[ERROR] 下载地址不可用")
                return None
            
            print(f"[DOWNLOAD] 开始下载更新包: {version}")
            print(f"[WEB] 下载地址: {download_url}")
            
            # 创建进度对话框
            progress_dialog = None
            if GUI_AVAILABLE and show_progress:
                app = QApplication.instance()
                if app:
                    progress_dialog = DownloadProgressDialog()
                    progress_dialog.show()
                    app.processEvents()
            
            # 下载文件
            response = requests.get(download_url, stream=True, timeout=30)
            response.raise_for_status()
            
            # 获取文件大小
            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0
            
            # 确定文件名和路径
            if download_url.endswith('.zip'):
                filename = f"VideoTrans_v{version}.zip"
            else:
                filename = f"VideoTrans_v{version}.exe"
            
            filepath = self.download_dir / filename
            
            # 下载文件
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)
                        
                        # 更新进度
                        if total_size > 0:
                            progress = int((downloaded_size / total_size) * 100)
                            self.download_progress = progress
                            
                            # 更新进度对话框
                            if progress_dialog and not progress_dialog.is_cancelled:
                                progress_dialog.update_progress(
                                    progress,
                                    f"正在下载: {progress}%",
                                    f"{downloaded_size // 1024} KB / {total_size // 1024} KB"
                                )
                                QApplication.instance().processEvents()
                            
                            # 检查是否取消
                            if progress_dialog and progress_dialog.is_cancelled:
                                print("[ERROR] 用户取消下载")
                                filepath.unlink(missing_ok=True)
                                return None
                            
                            # 调用回调函数
                            if self.on_download_progress:
                                self.on_download_progress(progress)
            
            # 验证文件完整性
            if self._verify_download(filepath, update_info):
                print("[OK] 更新包下载完成")
                
                # 关闭进度对话框
                if progress_dialog:
                    progress_dialog.update_progress(100, "下载完成", "文件验证成功")
                    QTimer.singleShot(1000, progress_dialog.accept)
                
                # 调用回调函数
                if self.on_download_complete:
                    self.on_download_complete(filepath)
                
                return filepath
            else:
                print("[ERROR] 文件验证失败")
                filepath.unlink(missing_ok=True)
                return None
                
        except Exception as e:
            print(f"[ERROR] 下载失败: {e}")
            return None
        finally:
            self.is_downloading = False
    
    def _verify_download(self, filepath: Path, update_info: Dict) -> bool:
        """验证下载文件的完整性"""
        try:
            # 检查文件是否存在
            if not filepath.exists():
                return False
            
            # 检查文件大小
            expected_size = update_info.get('file_size', 0)
            if expected_size > 0:
                actual_size = filepath.stat().st_size
                if actual_size != expected_size:
                    print(f"[ERROR] 文件大小不匹配: 期望 {expected_size}, 实际 {actual_size}")
                    return False
            
            # 检查文件哈希（如果提供）
            expected_hash = update_info.get('file_hash', '')
            if expected_hash:
                actual_hash = self._calculate_file_hash(filepath)
                if actual_hash != expected_hash:
                    print(f"[ERROR] 文件哈希不匹配: 期望 {expected_hash}, 实际 {actual_hash}")
                    return False
            
            print("[OK] 文件验证通过")
            return True
            
        except Exception as e:
            print(f"[ERROR] 文件验证失败: {e}")
            return False
    
    def _calculate_file_hash(self, filepath: Path) -> str:
        """计算文件哈希值"""
        hash_md5 = hashlib.md5()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def install_update(self, update_file: Path, update_info: Dict) -> bool:
        """安装更新"""
        if self.is_installing:
            print("[WARN] 已有安装任务在进行中")
            return False
        
        self.is_installing = True
        
        try:
            print(f"[REFRESH] 开始安装更新: {update_info.get('latest_version')}")
            
            # 创建备份
            if not self._create_backup():
                print("[ERROR] 创建备份失败")
                return False
            
            # 根据文件类型进行安装
            if update_file.suffix.lower() == '.zip':
                success = self._install_from_zip(update_file, update_info)
            elif update_file.suffix.lower() == '.exe':
                success = self._install_from_exe(update_file, update_info)
            else:
                print(f"[ERROR] 不支持的更新文件格式: {update_file.suffix}")
                return False
            
            if success:
                # 更新版本信息
                self._update_version_info(update_info)
                
                # 清理临时文件
                self._cleanup_temp_files()
                
                print("[OK] 更新安装完成")
                
                # 调用回调函数
                if self.on_install_complete:
                    self.on_install_complete(True)
                
                return True
            else:
                # 安装失败，恢复备份
                print("[ERROR] 安装失败，正在恢复备份...")
                self._restore_backup()
                return False
                
        except Exception as e:
            print(f"[ERROR] 安装更新失败: {e}")
            self._restore_backup()
            return False
        finally:
            self.is_installing = False
    
    def _create_backup(self) -> bool:
        """创建当前版本的备份"""
        try:
            print("[PACKAGE] 创建备份...")
            
            # 清理旧备份
            if self.backup_dir.exists():
                shutil.rmtree(self.backup_dir)
            self.backup_dir.mkdir(exist_ok=True)
            
            # 备份关键文件
            backup_files = [
                'sp.py',
                'version.json',
                'videotrans',
                'seamless_update_manager.py',
                'auto_update_handler.py',
                'version_manager.py'
            ]
            
            for file_name in backup_files:
                src_path = self.app_dir / file_name
                if src_path.exists():
                    dst_path = self.backup_dir / file_name
                    if src_path.is_dir():
                        shutil.copytree(src_path, dst_path)
                    else:
                        shutil.copy2(src_path, dst_path)
            
            print("[OK] 备份创建完成")
            return True
            
        except Exception as e:
            print(f"[ERROR] 创建备份失败: {e}")
            return False
    
    def _install_from_zip(self, zip_file: Path, update_info: Dict) -> bool:
        """从ZIP文件安装更新"""
        try:
            print("[PACKAGE] 从ZIP文件安装更新...")
            
            # 解压到临时目录
            with zipfile.ZipFile(zip_file, 'r') as zip_ref:
                zip_ref.extractall(self.temp_dir)
            
            # 查找更新文件
            update_files = list(self.temp_dir.rglob('*'))
            if not update_files:
                print("[ERROR] ZIP文件中没有找到更新文件")
                return False
            
            # 复制更新文件到应用目录
            for file_path in update_files:
                if file_path.is_file():
                    # 计算相对路径
                    rel_path = file_path.relative_to(self.temp_dir)
                    dst_path = self.app_dir / rel_path
                    
                    # 确保目标目录存在
                    dst_path.parent.mkdir(parents=True, exist_ok=True)
                    
                    # 复制文件
                    shutil.copy2(file_path, dst_path)
                    print(f"[OK] 更新文件: {rel_path}")
            
            return True
            
        except Exception as e:
            print(f"[ERROR] ZIP安装失败: {e}")
            return False
    
    def _install_from_exe(self, exe_file: Path, update_info: Dict) -> bool:
        """从EXE文件安装更新"""
        try:
            print("[REFRESH] 启动安装程序...")
            
            # 启动安装程序
            subprocess.Popen([str(exe_file)], shell=True)
            
            # 提示用户
            if GUI_AVAILABLE:
                app = QApplication.instance()
                if app:
                    QMessageBox.information(
                        None,
                        "更新安装",
                        f"安装程序已启动，请按照提示完成更新安装。\n\n"
                        f"安装完成后，请重新启动程序。",
                        QMessageBox.Ok
                    )
            
            # 退出当前程序
            print("[EXIT] 程序将退出以完成更新")
            sys.exit(0)
            
        except Exception as e:
            print(f"[ERROR] 启动安装程序失败: {e}")
            return False
    
    def _restore_backup(self) -> bool:
        """恢复备份"""
        try:
            print("[REFRESH] 恢复备份...")
            
            if not self.backup_dir.exists():
                print("[ERROR] 备份目录不存在")
                return False
            
            # 恢复备份文件
            for backup_file in self.backup_dir.rglob('*'):
                if backup_file.is_file():
                    rel_path = backup_file.relative_to(self.backup_dir)
                    dst_path = self.app_dir / rel_path
                    
                    # 确保目标目录存在
                    dst_path.parent.mkdir(parents=True, exist_ok=True)
                    
                    # 恢复文件
                    shutil.copy2(backup_file, dst_path)
            
            print("[OK] 备份恢复完成")
            return True
            
        except Exception as e:
            print(f"[ERROR] 恢复备份失败: {e}")
            return False
    
    def _update_version_info(self, update_info: Dict) -> bool:
        """更新版本信息"""
        try:
            version_file = self.app_dir / 'version.json'
            
            # 读取当前版本信息
            if version_file.exists():
                with open(version_file, 'r', encoding='utf-8') as f:
                    version_data = json.load(f)
            else:
                version_data = {}
            
            # 更新版本信息
            new_version = update_info.get('latest_version')
            version_data['version'] = new_version
            version_data['build_date'] = datetime.now().strftime("%Y-%m-%d")
            
            # 添加到变更日志
            if 'changelog' not in version_data:
                version_data['changelog'] = []
            
            # 添加新版本的变更记录
            changelog_entry = {
                "version": new_version,
                "date": datetime.now().strftime("%Y-%m-%d"),
                "changes": update_info.get('update_description', '').split('\n')
            }
            
            # 插入到变更日志开头
            version_data['changelog'].insert(0, changelog_entry)
            
            # 保存版本信息
            with open(version_file, 'w', encoding='utf-8') as f:
                json.dump(version_data, f, ensure_ascii=False, indent=4)
            
            print(f"[OK] 版本信息已更新为: {new_version}")
            return True
            
        except Exception as e:
            print(f"[ERROR] 更新版本信息失败: {e}")
            return False
    
    def _cleanup_temp_files(self):
        """清理临时文件"""
        try:
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
            self.temp_dir.mkdir(exist_ok=True)
            print("[OK] 临时文件清理完成")
        except Exception as e:
            print(f"[WARN] 清理临时文件失败: {e}")
    
    def show_update_dialog(self, update_info: Dict) -> bool:
        """显示更新对话框（仅GUI模式）"""
        try:
            # 直接导入PySide6组件，确保GUI可用
            from PySide6.QtWidgets import QApplication, QMessageBox
            
            app = QApplication.instance()
            if not app:
                print("[ERROR] 无法获取QApplication实例，无法显示更新对话框")
                return False
            
            print("[AIM] 使用GUI模式显示更新对话框")
            
            is_force = update_info.get('is_force_update', False)
            version = update_info.get('latest_version')
            description = update_info.get('update_description', '')
            
            if is_force:
                # 强制更新对话框
                reply = QMessageBox.question(
                    None,
                    "强制更新 - VideoTrans",
                    f"检测到强制更新版本 {version}\n\n"
                    f"当前版本: {self.current_version}\n"
                    f"最新版本: {version}\n\n"
                    f"更新内容:\n{description}\n\n"
                    "此更新为强制更新，必须下载安装后才能继续使用。\n"
                    "点击确定开始下载更新，或取消退出程序。",
                    QMessageBox.Ok | QMessageBox.Cancel,
                    QMessageBox.Ok
                )
                
                if reply == QMessageBox.Ok:
                    return self._perform_update(update_info)
                else:
                    sys.exit(0)
            else:
                # 可选更新对话框
                reply = QMessageBox.question(
                    None,
                    "发现新版本 - VideoTrans",
                    f"发现新版本 {version}\n\n"
                    f"当前版本: {self.current_version}\n"
                    f"最新版本: {version}\n\n"
                    f"更新内容:\n{description}\n\n"
                    "是否现在下载并安装更新？",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.Yes
                )
                
                if reply == QMessageBox.Yes:
                    return self._perform_update(update_info)
                else:
                    # 用户选择不更新，直接退出程序
                    print("👋 用户选择跳过更新，程序退出")
                    sys.exit(0)
                    
        except ImportError:
            print("[ERROR] PySide6组件不可用，无法显示更新对话框")
            return False
        except Exception as e:
            print(f"[ERROR] 显示更新对话框失败: {e}")
            return False
    
    # 已删除命令行更新提示方法，仅支持GUI模式
    
    def _perform_update(self, update_info: Dict) -> bool:
        """执行更新流程"""
        try:
            # 下载更新包
            update_file = self.download_update(update_info)
            if not update_file:
                print("[ERROR] 下载更新包失败")
                return False
            
            # 安装更新
            if self.install_update(update_file, update_info):
                print("[OK] 更新安装成功")
                
                # 提示重启
                if GUI_AVAILABLE:
                    app = QApplication.instance()
                    if app:
                        QMessageBox.information(
                            None,
                            "更新完成",
                            f"更新到版本 {update_info.get('latest_version')} 已完成！\n\n"
                            "程序将重新启动以应用更新。",
                            QMessageBox.Ok
                        )
                
                # 重启程序
                self._restart_application()
                return True
            else:
                print("[ERROR] 更新安装失败")
                return False
                
        except Exception as e:
            print(f"[ERROR] 执行更新失败: {e}")
            return False
    
    def _restart_application(self):
        """重启应用程序"""
        try:
            print("[REFRESH] 重启应用程序...")
            
            # 获取当前脚本路径
            current_script = sys.argv[0]
            
            # 启动新进程
            subprocess.Popen([sys.executable, current_script])
            
            # 退出当前进程
            sys.exit(0)
            
        except Exception as e:
            print(f"[ERROR] 重启应用程序失败: {e}")
            sys.exit(1)

def main():
    """测试主函数"""
    print("[START] 完整更新系统测试")
    
    # 创建更新系统
    update_system = CompleteUpdateSystem(
        server_url="http://localhost:8080",
        current_version="1.1"
    )
    
    # 检查更新
    update_info = update_system.check_for_updates()
    
    if update_info:
        print(f"发现更新: {update_info.get('latest_version')}")
        
        # 显示更新对话框
        if GUI_AVAILABLE:
            app = QApplication(sys.argv)
            update_system.show_update_dialog(update_info)
            sys.exit(app.exec())
        else:
            update_system.show_update_dialog(update_info)
    else:
        print("没有可用更新")

if __name__ == '__main__':
    main()