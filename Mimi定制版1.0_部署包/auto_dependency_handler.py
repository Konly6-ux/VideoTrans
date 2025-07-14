#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 自动依赖处理器
在程序启动时自动检测并解决所有依赖问题
"""

import subprocess
import sys
import os
import importlib
import json
import platform
import threading
import queue
from typing import Dict, List, Tuple, Optional
import time

class AutoDependencyHandler:
    def __init__(self, gui_callback=None):
        """
        自动依赖处理器
        
        Args:
            gui_callback: GUI回调函数，用于显示进度信息
        """
        self.gui_callback = gui_callback
        self.progress_queue = queue.Queue()
        self.is_checking = False
        
        # 核心依赖列表 - 按重要性排序
        self.CRITICAL_PACKAGES = {
            # 必需的核心包
            'requests': 'requests>=2.31.0',
            'numpy': 'numpy>=1.24.0', 
            'PySide6': 'PySide6>=6.5.0',
            
            # 音频处理
            'pydub': 'pydub>=0.25.1',
            'soundfile': 'soundfile>=0.12.1',
            
            # 视频处理
            'opencv-python': 'opencv-python>=4.8.0',
            'pillow': 'Pillow>=10.0.0',
        }
        
        # 语音识别相关
        self.SPEECH_PACKAGES = {
            'openai-whisper': 'openai-whisper>=20231117',
            'faster-whisper': 'faster-whisper>=0.10.0',
            'torch': 'torch>=2.0.0',
            'torchaudio': 'torchaudio>=2.0.0',
        }
        
        # TTS相关
        self.TTS_PACKAGES = {
            'edge-tts': 'edge-tts>=6.1.0',
            'gtts': 'gtts>=2.4.0',
            'azure-cognitiveservices-speech': 'azure-cognitiveservices-speech>=1.34.0',
        }
        
        # 翻译相关
        self.TRANSLATION_PACKAGES = {
            'zhconv': 'zhconv>=1.4.3',
            'langdetect': 'langdetect>=1.0.9',
        }
        
        # 其他工具包
        self.UTILITY_PACKAGES = {
            'librosa': 'librosa>=0.10.1',
            'scipy': 'scipy>=1.10.0',
            'matplotlib': 'matplotlib>=3.7.0',
            'psutil': 'psutil>=5.9.0',
        }

    def log_message(self, message: str, level: str = "INFO"):
        """记录并显示消息"""
        timestamp = time.strftime("%H:%M:%S")
        full_message = f"[{timestamp}] {level}: {message}"
        print(full_message)
        
        if self.gui_callback:
            self.gui_callback(full_message)
            
        # 将消息放入队列供GUI获取
        self.progress_queue.put((level, message))

    def check_package_installed(self, package_name: str) -> bool:
        """检查包是否已安装"""
        try:
            if package_name == 'opencv-python':
                importlib.import_module('cv2')
            elif package_name == 'pillow':
                importlib.import_module('PIL')
            elif package_name == 'PySide6':
                importlib.import_module('PySide6.QtWidgets')
            elif package_name == 'openai-whisper':
                importlib.import_module('whisper')
            elif package_name == 'azure-cognitiveservices-speech':
                importlib.import_module('azure.cognitiveservices.speech')
            else:
                importlib.import_module(package_name.replace('-', '_'))
            return True
        except ImportError:
            return False

    def install_package(self, package_spec: str) -> bool:
        """安装单个包"""
        package_name = package_spec.split('>=')[0].split('==')[0]
        
        try:
            self.log_message(f"正在安装 {package_name}...", "INFO")
            
            # 使用pip安装，添加超时和重试机制
            cmd = [
                sys.executable, '-m', 'pip', 'install', 
                package_spec, 
                '--timeout', '60',
                '--retries', '3',
                '--no-warn-script-location'
            ]
            
            # 对于某些包使用特定源
            if package_name in ['torch', 'torchaudio']:
                cmd.extend(['--index-url', 'https://download.pytorch.org/whl/cpu'])
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5分钟超时
            )
            
            if result.returncode == 0:
                self.log_message(f"✅ {package_name} 安装成功", "SUCCESS")
                return True
            else:
                self.log_message(f"❌ {package_name} 安装失败: {result.stderr}", "ERROR")
                return False
                
        except subprocess.TimeoutExpired:
            self.log_message(f"⏰ {package_name} 安装超时", "WARNING")
            return False
        except Exception as e:
            self.log_message(f"❌ {package_name} 安装异常: {str(e)}", "ERROR")
            return False

    def install_package_group(self, packages: Dict[str, str], group_name: str) -> Tuple[List[str], List[str]]:
        """安装一组包"""
        self.log_message(f"🔧 开始安装 {group_name} 相关包...", "INFO")
        
        installed = []
        failed = []
        
        for package_name, package_spec in packages.items():
            if not self.check_package_installed(package_name):
                if self.install_package(package_spec):
                    installed.append(package_name)
                else:
                    failed.append(package_name)
            else:
                self.log_message(f"✅ {package_name} 已安装", "INFO")
                installed.append(package_name)
        
        return installed, failed

    def auto_check_and_install(self) -> Dict[str, List[str]]:
        """自动检查并安装所有依赖"""
        if self.is_checking:
            self.log_message("依赖检查正在进行中，请稍候...", "WARNING")
            return {}
            
        self.is_checking = True
        results = {
            'installed': [],
            'failed': [],
            'skipped': []
        }
        
        try:
            self.log_message("🚀 开始自动依赖检查和安装...", "INFO")
            
            # 按优先级安装各组包
            package_groups = [
                (self.CRITICAL_PACKAGES, "核心功能"),
                (self.SPEECH_PACKAGES, "语音识别"),
                (self.TTS_PACKAGES, "文本转语音"),
                (self.TRANSLATION_PACKAGES, "翻译功能"),
                (self.UTILITY_PACKAGES, "工具包")
            ]
            
            for packages, group_name in package_groups:
                installed, failed = self.install_package_group(packages, group_name)
                results['installed'].extend(installed)
                results['failed'].extend(failed)
                
                # 如果核心包安装失败，提醒用户
                if group_name == "核心功能" and failed:
                    self.log_message(f"⚠️ 核心包安装失败，可能影响程序运行: {failed}", "WARNING")
            
            # 总结报告
            total_installed = len(results['installed'])
            total_failed = len(results['failed'])
            
            self.log_message(f"📊 依赖安装完成: 成功 {total_installed} 个，失败 {total_failed} 个", "INFO")
            
            if total_failed == 0:
                self.log_message("🎉 所有依赖安装成功！程序可以正常运行", "SUCCESS")
            elif total_failed <= 3:
                self.log_message("⚠️ 少数依赖安装失败，程序基本功能应该可用", "WARNING")
            else:
                self.log_message("❌ 多个依赖安装失败，程序可能无法正常运行", "ERROR")
                
        except Exception as e:
            self.log_message(f"❌ 依赖检查过程出现异常: {str(e)}", "ERROR")
            
        finally:
            self.is_checking = False
            
        return results

    def get_missing_packages(self) -> List[str]:
        """获取缺失的包列表"""
        missing = []
        
        all_packages = {
            **self.CRITICAL_PACKAGES,
            **self.SPEECH_PACKAGES,
            **self.TTS_PACKAGES,
            **self.TRANSLATION_PACKAGES,
            **self.UTILITY_PACKAGES
        }
        
        for package_name in all_packages:
            if not self.check_package_installed(package_name):
                missing.append(package_name)
                
        return missing

    def create_offline_installer(self, output_dir: str = "offline_packages"):
        """创建离线安装包（用于打包分发）"""
        self.log_message("🎁 创建离线安装包...", "INFO")
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        all_packages = {
            **self.CRITICAL_PACKAGES,
            **self.SPEECH_PACKAGES,
            **self.TTS_PACKAGES,
            **self.TRANSLATION_PACKAGES,
            **self.UTILITY_PACKAGES
        }
        
        # 下载所有包到指定目录
        for package_name, package_spec in all_packages.items():
            try:
                cmd = [
                    sys.executable, '-m', 'pip', 'download',
                    package_spec,
                    '--dest', output_dir,
                    '--no-deps'  # 不下载依赖，避免冲突
                ]
                
                subprocess.run(cmd, check=True, capture_output=True)
                self.log_message(f"✅ {package_name} 离线包已下载", "INFO")
                
            except subprocess.CalledProcessError as e:
                self.log_message(f"❌ {package_name} 离线包下载失败", "ERROR")

def run_dependency_check(gui_callback=None):
    """运行依赖检查的便捷函数"""
    handler = AutoDependencyHandler(gui_callback)
    return handler.auto_check_and_install()

# 程序启动时自动运行的检查
if __name__ == "__main__":
    print("🔧 Mimi定制版1.0 自动依赖检查器")
    handler = AutoDependencyHandler()
    results = handler.auto_check_and_install()
    
    print(f"\n📈 安装结果:")
    print(f"  成功: {len(results['installed'])} 个包")
    print(f"  失败: {len(results['failed'])} 个包")
    
    if results['failed']:
        print(f"\n❌ 失败的包: {', '.join(results['failed'])}") 