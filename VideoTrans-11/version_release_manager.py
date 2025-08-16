#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
版本发布管理工具
用于管理版本发布、更新包创建和服务器配置
"""

import os
import sys
import json
import shutil
import zipfile
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

try:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
        QWidget, QLabel, QPushButton, QTextEdit, QLineEdit,
        QComboBox, QCheckBox, QProgressBar, QMessageBox,
        QFileDialog, QTabWidget, QTableWidget, QTableWidgetItem,
        QHeaderView, QGroupBox, QFormLayout, QSpinBox
    )
    from PySide6.QtCore import Qt, QThread, pyqtSignal
    from PySide6.QtGui import QFont
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False
    print("GUI组件不可用，将使用命令行模式")

class VersionReleaseManager:
    """版本发布管理器"""
    
    def __init__(self, base_dir: str = None):
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent
        self.config_file = self.base_dir / "release_config.json"
        self.server_dir = self.base_dir / "test_update_server"
        self.updates_dir = self.server_dir / "updates"
        self.version_config_file = self.server_dir / "version_config.json"
        
        # 确保目录存在
        self.updates_dir.mkdir(parents=True, exist_ok=True)
        
        # 加载配置
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """加载发布配置"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"加载配置失败: {e}")
        
        # 返回默认配置
        return {
            "current_version": "1.1",
            "next_version": "1.4",
            "server_url": "http://localhost:8080",
            "auto_increment": True,
            "backup_enabled": True,
            "release_history": []
        }
    
    def _save_config(self) -> bool:
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"保存配置失败: {e}")
            return False
    
    def get_current_version(self) -> str:
        """获取当前版本"""
        # 从version.json读取当前版本
        version_file = self.base_dir / "version.json"
        try:
            if version_file.exists():
                with open(version_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get('version', '1.1')
        except Exception as e:
            print(f"读取版本文件失败: {e}")
        
        return self.config.get('current_version', '1.1')
    
    def get_next_version(self, current_version: str = None) -> str:
        """获取下一个版本号"""
        if not current_version:
            current_version = self.get_current_version()
        
        try:
            # 解析版本号
            parts = current_version.split('.')
            if len(parts) >= 2:
                major = int(parts[0])
                minor = int(parts[1])
                patch = int(parts[2]) if len(parts) > 2 else 0
                
                # 自动递增
                if self.config.get('auto_increment', True):
                    patch += 1
                    if patch >= 10:  # 每10个补丁版本升级一个小版本
                        patch = 0
                        minor += 1
                        if minor >= 10:  # 每10个小版本升级一个大版本
                            minor = 0
                            major += 1
                
                return f"{major}.{minor}.{patch}" if patch > 0 else f"{major}.{minor}"
            else:
                return "1.2"
        except Exception as e:
            print(f"版本号解析失败: {e}")
            return "1.2"
    
    def create_release_package(self, 
                             version: str,
                             description: str,
                             is_force_update: bool = False,
                             include_files: List[str] = None) -> Optional[Path]:
        """创建发布包"""
        try:
            print(f"[START] 开始创建版本 {version} 的发布包...")
            
            # 创建临时目录
            temp_dir = self.base_dir / "temp_release"
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
            temp_dir.mkdir(exist_ok=True)
            
            package_dir = temp_dir / f"VideoTrans_v{version}"
            package_dir.mkdir(exist_ok=True)
            
            # 默认包含的文件
            default_files = [
                "sp.py",
                "version.json",
                "complete_update_system.py",
                "seamless_update_manager.py",
                "auto_update_handler.py",
                "version_manager.py"
            ]
            
            files_to_include = include_files or default_files
            
            # 复制文件
            for file_name in files_to_include:
                src_path = self.base_dir / file_name
                if src_path.exists():
                    dst_path = package_dir / file_name
                    if src_path.is_dir():
                        shutil.copytree(src_path, dst_path)
                    else:
                        shutil.copy2(src_path, dst_path)
                    print(f"[OK] 添加文件: {file_name}")
                else:
                    print(f"[WARN] 文件不存在: {file_name}")
            
            # 更新版本信息
            self._update_package_version(package_dir, version, description)
            
            # 创建发布说明
            self._create_release_notes(package_dir, version, description)
            
            # 打包成ZIP
            zip_path = self._create_zip_file(package_dir, version)
            
            # 更新服务器配置
            if zip_path:
                self._update_server_configuration(version, description, is_force_update, zip_path)
                
                # 记录发布历史
                self._record_release_history(version, description, is_force_update, zip_path)
            
            # 清理临时文件
            shutil.rmtree(temp_dir)
            
            print(f"[OK] 版本 {version} 发布包创建完成: {zip_path}")
            return zip_path
            
        except Exception as e:
            print(f"[ERROR] 创建发布包失败: {e}")
            return None
    
    def _update_package_version(self, package_dir: Path, version: str, description: str):
        """更新包中的版本信息"""
        version_file = package_dir / "version.json"
        
        # 读取当前版本数据
        if version_file.exists():
            with open(version_file, 'r', encoding='utf-8') as f:
                version_data = json.load(f)
        else:
            version_data = {}
        
        # 更新版本信息
        version_data.update({
            "version": version,
            "build_date": datetime.now().strftime("%Y-%m-%d"),
            "description": f"VideoTrans Mimi定制版 v{version}"
        })
        
        # 添加到变更日志
        if 'changelog' not in version_data:
            version_data['changelog'] = []
        
        # 添加新版本的变更记录
        changelog_entry = {
            "version": version,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "changes": description.split('\n') if description else [f"版本 {version} 更新"]
        }
        
        # 插入到变更日志开头
        version_data['changelog'].insert(0, changelog_entry)
        
        # 保存版本信息
        with open(version_file, 'w', encoding='utf-8') as f:
            json.dump(version_data, f, ensure_ascii=False, indent=4)
        
        print(f"[OK] 版本信息已更新为: {version}")
    
    def _create_release_notes(self, package_dir: Path, version: str, description: str):
        """创建发布说明"""
        notes_content = f'''# VideoTrans v{version} 发布说明

## 📅 发布信息
- **版本号**: {version}
- **发布日期**: {datetime.now().strftime("%Y-%m-%d")}
- **发布类型**: {'强制更新' if '强制' in description else '常规更新'}

## [NOTE] 更新内容
{description}

## [CONFIG] 安装说明

### 自动更新（推荐）
1. 程序会自动检测到此更新
2. 点击"确定"开始下载
3. 下载完成后自动安装
4. 程序重启后即可使用新功能

### 手动更新
1. 下载更新包
2. 解压到程序目录
3. 覆盖原有文件
4. 重启程序

## [WARN] 注意事项
- 更新前请确保程序已完全关闭
- 建议在更新前备份重要数据
- 如遇问题请联系技术支持

---
**VideoTrans Mimi定制版开发团队**
'''
        
        notes_file = package_dir / "RELEASE_NOTES.md"
        with open(notes_file, 'w', encoding='utf-8') as f:
            f.write(notes_content)
        
        print("[OK] 发布说明已创建")
    
    def _create_zip_file(self, package_dir: Path, version: str) -> Optional[Path]:
        """创建ZIP文件"""
        try:
            zip_path = self.updates_dir / f"VideoTrans_v{version}.zip"
            
            # 删除旧文件
            if zip_path.exists():
                zip_path.unlink()
            
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in package_dir.rglob('*'):
                    if file_path.is_file():
                        arcname = file_path.relative_to(package_dir)
                        zipf.write(file_path, arcname)
                        print(f"[PACKAGE] 打包文件: {arcname}")
            
            return zip_path
            
        except Exception as e:
            print(f"[ERROR] 创建ZIP文件失败: {e}")
            return None
    
    def _update_server_configuration(self, version: str, description: str, is_force_update: bool, zip_path: Path):
        """更新服务器配置"""
        try:
            # 计算文件信息
            file_size = zip_path.stat().st_size
            file_hash = self._calculate_file_hash(zip_path)
            
            # 更新服务器配置
            config_data = {
                "current_version": self.get_current_version(),
                "latest_version": version,
                "download_url": f"{self.config.get('server_url', 'http://localhost:8080')}/download/VideoTrans_v{version}.zip",
                "update_description": description,
                "is_force_update": is_force_update,
                "file_hash": file_hash,
                "file_size": file_size,
                "release_date": datetime.now().isoformat()
            }
            
            with open(self.version_config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            
            print("[OK] 服务器配置已更新")
            print(f"   文件大小: {file_size} 字节 ({file_size / 1024 / 1024:.2f} MB)")
            print(f"   文件哈希: {file_hash}")
            
        except Exception as e:
            print(f"[ERROR] 更新服务器配置失败: {e}")
    
    def _calculate_file_hash(self, filepath: Path) -> str:
        """计算文件哈希值"""
        hash_md5 = hashlib.md5()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def _record_release_history(self, version: str, description: str, is_force_update: bool, zip_path: Path):
        """记录发布历史"""
        release_record = {
            "version": version,
            "date": datetime.now().isoformat(),
            "description": description,
            "is_force_update": is_force_update,
            "file_path": str(zip_path),
            "file_size": zip_path.stat().st_size
        }
        
        self.config['release_history'].insert(0, release_record)
        
        # 只保留最近20个发布记录
        if len(self.config['release_history']) > 20:
            self.config['release_history'] = self.config['release_history'][:20]
        
        self._save_config()
    
    def get_release_history(self) -> List[Dict]:
        """获取发布历史"""
        return self.config.get('release_history', [])
    
    def rollback_to_version(self, version: str) -> bool:
        """回滚到指定版本"""
        try:
            print(f"[REFRESH] 回滚到版本 {version}...")
            
            # 查找版本文件
            version_file = self.updates_dir / f"VideoTrans_v{version}.zip"
            if not version_file.exists():
                print(f"[ERROR] 版本文件不存在: {version_file}")
                return False
            
            # 更新服务器配置
            current_config = {}
            if self.version_config_file.exists():
                with open(self.version_config_file, 'r', encoding='utf-8') as f:
                    current_config = json.load(f)
            
            current_config.update({
                "latest_version": version,
                "download_url": f"{self.config.get('server_url', 'http://localhost:8080')}/download/VideoTrans_v{version}.zip",
                "update_description": f"回滚到版本 {version}",
                "is_force_update": True,  # 回滚通常是强制的
                "file_hash": self._calculate_file_hash(version_file),
                "file_size": version_file.stat().st_size,
                "release_date": datetime.now().isoformat()
            })
            
            with open(self.version_config_file, 'w', encoding='utf-8') as f:
                json.dump(current_config, f, ensure_ascii=False, indent=2)
            
            print(f"[OK] 已回滚到版本 {version}")
            return True
            
        except Exception as e:
            print(f"[ERROR] 回滚失败: {e}")
            return False
    
    def list_available_versions(self) -> List[str]:
        """列出可用版本"""
        versions = []
        for file_path in self.updates_dir.glob("VideoTrans_v*.zip"):
            # 从文件名提取版本号
            filename = file_path.stem
            if filename.startswith("VideoTrans_v"):
                version = filename[12:]  # 去掉"VideoTrans_v"前缀
                versions.append(version)
        
        # 按版本号排序
        versions.sort(key=lambda v: [int(x) for x in v.split('.') if x.isdigit()], reverse=True)
        return versions

class ReleaseManagerGUI(QMainWindow if GUI_AVAILABLE else object):
    """发布管理器GUI界面"""
    
    def __init__(self):
        if not GUI_AVAILABLE:
            return
            
        super().__init__()
        self.manager = VersionReleaseManager()
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("VideoTrans 版本发布管理器")
        self.setGeometry(100, 100, 800, 600)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建标签页
        tab_widget = QTabWidget()
        central_widget_layout = QVBoxLayout(central_widget)
        central_widget_layout.addWidget(tab_widget)
        
        # 创建发布页面
        self.create_release_tab(tab_widget)
        
        # 创建历史页面
        self.create_history_tab(tab_widget)
        
        # 创建配置页面
        self.create_config_tab(tab_widget)
    
    def create_release_tab(self, tab_widget):
        """创建发布页面"""
        release_widget = QWidget()
        layout = QVBoxLayout(release_widget)
        
        # 版本信息组
        version_group = QGroupBox("版本信息")
        version_layout = QFormLayout(version_group)
        
        self.current_version_label = QLabel(self.manager.get_current_version())
        version_layout.addRow("当前版本:", self.current_version_label)
        
        self.new_version_edit = QLineEdit(self.manager.get_next_version())
        version_layout.addRow("新版本:", self.new_version_edit)
        
        self.force_update_check = QCheckBox("强制更新")
        version_layout.addRow("", self.force_update_check)
        
        layout.addWidget(version_group)
        
        # 更新描述组
        desc_group = QGroupBox("更新描述")
        desc_layout = QVBoxLayout(desc_group)
        
        self.description_edit = QTextEdit()
        self.description_edit.setPlaceholderText("请输入更新内容描述...")
        desc_layout.addWidget(self.description_edit)
        
        layout.addWidget(desc_group)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        self.create_package_btn = QPushButton("创建发布包")
        self.create_package_btn.clicked.connect(self.create_release_package)
        button_layout.addWidget(self.create_package_btn)
        
        self.refresh_btn = QPushButton("刷新版本")
        self.refresh_btn.clicked.connect(self.refresh_version_info)
        button_layout.addWidget(self.refresh_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        tab_widget.addTab(release_widget, "发布管理")
    
    def create_history_tab(self, tab_widget):
        """创建历史页面"""
        history_widget = QWidget()
        layout = QVBoxLayout(history_widget)
        
        # 历史表格
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels(["版本", "日期", "类型", "大小", "操作"])
        
        # 设置表格属性
        header = self.history_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Stretch)
        
        layout.addWidget(self.history_table)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        self.refresh_history_btn = QPushButton("刷新历史")
        self.refresh_history_btn.clicked.connect(self.refresh_history)
        button_layout.addWidget(self.refresh_history_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        tab_widget.addTab(history_widget, "发布历史")
        
        # 初始化历史数据
        self.refresh_history()
    
    def create_config_tab(self, tab_widget):
        """创建配置页面"""
        config_widget = QWidget()
        layout = QVBoxLayout(config_widget)
        
        # 服务器配置组
        server_group = QGroupBox("服务器配置")
        server_layout = QFormLayout(server_group)
        
        self.server_url_edit = QLineEdit(self.manager.config.get('server_url', 'http://localhost:8080'))
        server_layout.addRow("服务器地址:", self.server_url_edit)
        
        self.auto_increment_check = QCheckBox("自动递增版本号")
        self.auto_increment_check.setChecked(self.manager.config.get('auto_increment', True))
        server_layout.addRow("", self.auto_increment_check)
        
        layout.addWidget(server_group)
        
        # 保存按钮
        save_config_btn = QPushButton("保存配置")
        save_config_btn.clicked.connect(self.save_config)
        layout.addWidget(save_config_btn)
        
        layout.addStretch()
        
        tab_widget.addTab(config_widget, "配置")
    
    def create_release_package(self):
        """创建发布包"""
        version = self.new_version_edit.text().strip()
        description = self.description_edit.toPlainText().strip()
        is_force = self.force_update_check.isChecked()
        
        if not version:
            QMessageBox.warning(self, "警告", "请输入版本号")
            return
        
        if not description:
            QMessageBox.warning(self, "警告", "请输入更新描述")
            return
        
        # 显示进度条
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, 0)  # 不确定进度
        self.create_package_btn.setEnabled(False)
        
        try:
            # 创建发布包
            zip_path = self.manager.create_release_package(version, description, is_force)
            
            if zip_path:
                QMessageBox.information(self, "成功", f"发布包创建成功！\n\n文件位置: {zip_path}")
                
                # 刷新界面
                self.refresh_version_info()
                self.refresh_history()
                
                # 清空输入
                self.description_edit.clear()
                self.new_version_edit.setText(self.manager.get_next_version())
            else:
                QMessageBox.critical(self, "错误", "发布包创建失败")
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"创建发布包时发生错误:\n{str(e)}")
        
        finally:
            # 隐藏进度条
            self.progress_bar.setVisible(False)
            self.create_package_btn.setEnabled(True)
    
    def refresh_version_info(self):
        """刷新版本信息"""
        self.current_version_label.setText(self.manager.get_current_version())
        self.new_version_edit.setText(self.manager.get_next_version())
    
    def refresh_history(self):
        """刷新发布历史"""
        history = self.manager.get_release_history()
        
        self.history_table.setRowCount(len(history))
        
        for row, record in enumerate(history):
            # 版本
            self.history_table.setItem(row, 0, QTableWidgetItem(record.get('version', '')))
            
            # 日期
            date_str = record.get('date', '')
            if date_str:
                try:
                    date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_str = date_obj.strftime('%Y-%m-%d %H:%M')
                except:
                    pass
            self.history_table.setItem(row, 1, QTableWidgetItem(date_str))
            
            # 类型
            update_type = "强制更新" if record.get('is_force_update', False) else "常规更新"
            self.history_table.setItem(row, 2, QTableWidgetItem(update_type))
            
            # 大小
            file_size = record.get('file_size', 0)
            size_str = f"{file_size / 1024 / 1024:.2f} MB" if file_size > 0 else "未知"
            self.history_table.setItem(row, 3, QTableWidgetItem(size_str))
            
            # 操作按钮
            rollback_btn = QPushButton("回滚")
            rollback_btn.clicked.connect(lambda checked, v=record.get('version'): self.rollback_version(v))
            self.history_table.setCellWidget(row, 4, rollback_btn)
    
    def rollback_version(self, version: str):
        """回滚版本"""
        reply = QMessageBox.question(
            self, "确认回滚", 
            f"确定要回滚到版本 {version} 吗？\n\n这将会更新服务器配置，使客户端下载该版本。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            if self.manager.rollback_to_version(version):
                QMessageBox.information(self, "成功", f"已回滚到版本 {version}")
            else:
                QMessageBox.critical(self, "错误", "回滚失败")
    
    def save_config(self):
        """保存配置"""
        self.manager.config['server_url'] = self.server_url_edit.text().strip()
        self.manager.config['auto_increment'] = self.auto_increment_check.isChecked()
        
        if self.manager._save_config():
            QMessageBox.information(self, "成功", "配置已保存")
        else:
            QMessageBox.critical(self, "错误", "保存配置失败")

def main():
    """主函数"""
    if GUI_AVAILABLE:
        app = QApplication(sys.argv)
        window = ReleaseManagerGUI()
        window.show()
        sys.exit(app.exec())
    else:
        # 命令行模式
        print("[BUILD] VideoTrans 版本发布管理器 (命令行模式)")
        print("="*50)
        
        manager = VersionReleaseManager()
        
        print(f"当前版本: {manager.get_current_version()}")
        print(f"建议下一版本: {manager.get_next_version()}")
        
        # 简单的命令行交互
        version = input("请输入新版本号: ").strip()
        if not version:
            version = manager.get_next_version()
        
        description = input("请输入更新描述: ").strip()
        if not description:
            description = f"版本 {version} 更新"
        
        is_force = input("是否强制更新? (y/n): ").lower().strip() == 'y'
        
        # 创建发布包
        zip_path = manager.create_release_package(version, description, is_force)
        
        if zip_path:
            print(f"\n[OK] 发布包创建成功: {zip_path}")
        else:
            print("\n[ERROR] 发布包创建失败")

if __name__ == '__main__':
    main()