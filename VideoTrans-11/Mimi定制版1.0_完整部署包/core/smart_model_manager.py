#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 智能模型管理系统
自动下载、管理和优化AI模型，提供最佳用户体验
"""

import os
import sys
import requests
import hashlib
from pathlib import Path
from typing import Dict, List, Optional
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor

class SmartModelManager:
    """智能模型管理器"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.models_dir = self.project_root / "models"
        self.models_dir.mkdir(exist_ok=True)
        
        # 模型配置 - 包含下载链接、MD5校验等
        self.MODEL_CONFIGS = {
            'whisper': {
                'tiny': {
                    'url': 'https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e/tiny.pt',
                    'size': '39MB',
                    'md5': '65147644a518d12f04e32d6f3b26facc3f8dd46e',
                    'description': '最快速度，适合实时转录'
                },
                'base': {
                    'url': 'https://openaipublic.azureedge.net/main/whisper/models/ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e/base.pt',
                    'size': '142MB', 
                    'md5': 'ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e',
                    'description': '平衡速度和精度'
                },
                'small': {
                    'url': 'https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19a9b98ccc5b4b4b8d1ce5/small.pt',
                    'size': '466MB',
                    'md5': '9ecf779972d90ba49c06d968637d720dd632c55bbf19a9b98ccc5b4b4b8d1ce5',
                    'description': '较好精度，推荐使用'
                },
                'medium': {
                    'url': 'https://openaipublic.azureedge.net/main/whisper/models/345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1/medium.pt',
                    'size': '1.42GB',
                    'md5': '345ae4da62f9b3d59415adc60127b97c714f32e89e936602e85993674d08dcb1',
                    'description': '高精度，适合重要内容'
                },
                'large-v3': {
                    'url': 'https://openaipublic.azureedge.net/main/whisper/models/e5b1a55b89c1367dacf97e3e19bfd829a01529dbfdeefa8caeb59b3f1b81dadb/large-v3.pt',
                    'size': '2.87GB',
                    'md5': 'e5b1a55b89c1367dacf97e3e19bfd829a01529dbfdeefa8caeb59b3f1b81dadb',
                    'description': '最高精度，专业级'
                }
            },
            'faster_whisper': {
                'tiny': {'url': 'ct2fast-whisper/tiny', 'type': 'huggingface'},
                'base': {'url': 'ct2fast-whisper/base', 'type': 'huggingface'},
                'small': {'url': 'ct2fast-whisper/small', 'type': 'huggingface'},
                'medium': {'url': 'ct2fast-whisper/medium', 'type': 'huggingface'},
                'large-v3': {'url': 'ct2fast-whisper/large-v3', 'type': 'huggingface'}
            }
        }
        
        # 下载进度回调
        self.download_progress_callback = None
        self.current_downloads = {}
        
    def log(self, message: str, level: str = "INFO"):
        """日志输出"""
        timestamp = time.strftime("%H:%M:%S")
        icons = {"INFO": "[INFO]", "SUCCESS": "[OK]", "WARNING": "[WARN]", "ERROR": "[ERROR]", "DOWNLOAD": "⬇️"}
        icon = icons.get(level, "[NOTE]")
        print(f"[{timestamp}] {icon} {message}")
        
    def check_model_exists(self, model_type: str, model_name: str) -> bool:
        """检查模型是否已存在"""
        model_path = self.models_dir / model_type / f"{model_name}.pt"
        return model_path.exists()
        
    def get_model_info(self, model_type: str, model_name: str) -> Optional[Dict]:
        """获取模型信息"""
        if model_type in self.MODEL_CONFIGS and model_name in self.MODEL_CONFIGS[model_type]:
            return self.MODEL_CONFIGS[model_type][model_name]
        return None
        
    def download_with_progress(self, url: str, output_path: Path, 
                              model_name: str, expected_md5: str = None) -> bool:
        """带进度显示的下载"""
        try:
            self.log(f"开始下载模型: {model_name}", "DOWNLOAD")
            
            # 创建目录
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 发送请求
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0
            
            # 记录下载信息
            self.current_downloads[model_name] = {
                'total': total_size,
                'downloaded': 0,
                'speed': 0,
                'start_time': time.time()
            }
            
            with open(output_path, 'wb') as f:
                last_time = time.time()
                last_downloaded = 0
                
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)
                        
                        # 更新进度
                        current_time = time.time()
                        if current_time - last_time > 1:  # 每秒更新一次
                            speed = (downloaded_size - last_downloaded) / (current_time - last_time)
                            progress = (downloaded_size / total_size * 100) if total_size > 0 else 0
                            
                            self.current_downloads[model_name].update({
                                'downloaded': downloaded_size,
                                'speed': speed,
                                'progress': progress
                            })
                            
                            # 格式化显示
                            speed_mb = speed / (1024 * 1024)
                            downloaded_mb = downloaded_size / (1024 * 1024)
                            total_mb = total_size / (1024 * 1024)
                            
                            self.log(f"下载进度: {progress:.1f}% ({downloaded_mb:.1f}/{total_mb:.1f}MB) "
                                   f"速度: {speed_mb:.1f}MB/s", "DOWNLOAD")
                            
                            last_time = current_time
                            last_downloaded = downloaded_size
                            
            # 验证MD5
            if expected_md5:
                self.log(f"验证文件完整性: {model_name}")
                if self.verify_file_md5(output_path, expected_md5):
                    self.log(f"[OK] 文件验证成功: {model_name}", "SUCCESS")
                else:
                    self.log(f"[ERROR] 文件验证失败: {model_name}", "ERROR")
                    output_path.unlink()  # 删除损坏的文件
                    return False
                    
            self.log(f"[OK] 模型下载完成: {model_name}", "SUCCESS")
            
            # 清理下载记录
            if model_name in self.current_downloads:
                del self.current_downloads[model_name]
                
            return True
            
        except Exception as e:
            self.log(f"[ERROR] 下载失败 {model_name}: {e}", "ERROR")
            if output_path.exists():
                output_path.unlink()
            return False
            
    def verify_file_md5(self, file_path: Path, expected_md5: str) -> bool:
        """验证文件MD5"""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest() == expected_md5
        except:
            return False
            
    def download_model(self, model_type: str, model_name: str) -> bool:
        """下载指定模型"""
        # 检查是否已存在
        if self.check_model_exists(model_type, model_name):
            self.log(f"模型已存在: {model_type}/{model_name}")
            return True
            
        # 获取模型配置
        model_info = self.get_model_info(model_type, model_name)
        if not model_info:
            self.log(f"未找到模型配置: {model_type}/{model_name}", "ERROR")
            return False
            
        # 设置输出路径
        output_path = self.models_dir / model_type / f"{model_name}.pt"
        
        # 下载模型
        return self.download_with_progress(
            model_info['url'],
            output_path,
            f"{model_type}/{model_name}",
            model_info.get('md5')
        )
        
    def batch_download_recommended_models(self):
        """批量下载推荐模型"""
        recommended_models = [
            ('whisper', 'tiny'),    # 快速测试
            ('whisper', 'small'),   # 日常使用
            ('faster_whisper', 'base'),  # 平衡选择
        ]
        
        self.log("开始批量下载推荐模型...")
        
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = []
            for model_type, model_name in recommended_models:
                future = executor.submit(self.download_model, model_type, model_name)
                futures.append((future, model_type, model_name))
                
            # 等待所有下载完成
            for future, model_type, model_name in futures:
                try:
                    success = future.result(timeout=1800)  # 30分钟超时
                    if success:
                        self.log(f"[OK] {model_type}/{model_name} 下载成功")
                    else:
                        self.log(f"[ERROR] {model_type}/{model_name} 下载失败", "ERROR")
                except Exception as e:
                    self.log(f"[ERROR] {model_type}/{model_name} 下载异常: {e}", "ERROR")
                    
    def create_model_selection_gui(self):
        """创建模型选择GUI"""
        self.log("创建模型管理界面...")
        
        gui_content = '''
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import sys

class ModelManagerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🤖 Mimi定制版1.0 模型管理器")
        self.setFixedSize(800, 600)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        title = QLabel("🤖 AI模型管理中心")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50; margin: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 模型列表
        self.model_table = QTableWidget()
        self.model_table.setColumnCount(6)
        self.model_table.setHorizontalHeaderLabels(["模型类型", "模型名称", "大小", "状态", "描述", "操作"])
        self.model_table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.model_table)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        self.refresh_btn = QPushButton("[REFRESH] 刷新状态")
        self.download_all_btn = QPushButton("⬇️ 下载推荐模型")
        self.clean_btn = QPushButton("🗑️ 清理无用模型")
        
        button_layout.addWidget(self.refresh_btn)
        button_layout.addWidget(self.download_all_btn)
        button_layout.addWidget(self.clean_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
if __name__ == "__main__":
    app = QApplication(sys.argv)
    dialog = ModelManagerDialog()
    dialog.show()
    sys.exit(app.exec())
'''
        
        with open(self.project_root / "model_manager_gui.py", "w", encoding="utf-8") as f:
            f.write(gui_content)
            
        self.log("[OK] 模型管理界面创建完成")
        
    def optimize_model_performance(self):
        """优化模型性能"""
        self.log("优化模型性能...")
        
        # 创建性能优化配置
        performance_config = {
            "enable_model_caching": True,
            "preload_small_models": True,
            "use_gpu_if_available": True,
            "enable_quantization": True,
            "optimize_memory_usage": True,
            "parallel_processing": True
        }
        
        config_file = self.project_root / "model_performance_config.json"
        with open(config_file, "w", encoding="utf-8") as f:
            json.dump(performance_config, f, indent=4, ensure_ascii=False)
            
        self.log("[OK] 模型性能优化配置完成")
        
    def run_model_management(self):
        """运行模型管理"""
        print("="*60)
        print("🤖 Mimi定制版1.0 智能模型管理器")
        print("="*60)
        
        self.log("📋 检查现有模型...")
        
        # 显示当前模型状态
        for model_type, models in self.MODEL_CONFIGS.items():
            for model_name, config in models.items():
                exists = self.check_model_exists(model_type, model_name)
                status = "[OK] 已安装" if exists else "[ERROR] 未安装"
                size = config.get('size', 'Unknown')
                desc = config.get('description', 'No description')
                self.log(f"{model_type}/{model_name}: {status} ({size}) - {desc}")
                
        print("\n" + "="*60)
        choice = input("选择操作:\n1. 下载推荐模型\n2. 创建模型管理界面\n3. 优化性能配置\n请输入选择 (1-3): ")
        
        if choice == '1':
            self.batch_download_recommended_models()
        elif choice == '2':
            self.create_model_selection_gui()
        elif choice == '3':
            self.optimize_model_performance()
        else:
            self.log("无效选择")

if __name__ == "__main__":
    manager = SmartModelManager()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == '--download-recommended':
            manager.batch_download_recommended_models()
        elif sys.argv[1] == '--create-gui':
            manager.create_model_selection_gui()
        elif sys.argv[1] == '--optimize':
            manager.optimize_model_performance()
        else:
            print("用法: python smart_model_manager.py [--download-recommended|--create-gui|--optimize]")
    else:
        manager.run_model_management() 