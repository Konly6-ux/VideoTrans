#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 快速修复工具
在程序启动时自动解决关键问题：模型文件下载、FFmpeg配置等
"""

import os
import sys
import subprocess
import urllib.request
import json
import time
from pathlib import Path
import tempfile
import zipfile
import platform
from typing import Dict, List, Optional

class QuickFixTool:
    def __init__(self, silent_mode: bool = False):
        """
        快速修复工具初始化
        
        Args:
            silent_mode: 静默模式，不弹出用户确认对话框
        """
        self.silent_mode = silent_mode
        self.base_dir = Path.cwd()
        self.models_dir = self.base_dir / "models"
        self.ffmpeg_dir = self.base_dir / "ffmpeg"
        
        # 确保目录存在
        self.models_dir.mkdir(exist_ok=True)
        self.ffmpeg_dir.mkdir(exist_ok=True)
        
        self.log("[CONFIG] QuickFix 初始化完成")

    def log(self, message: str, level: str = "INFO"):
        """记录日志信息"""
        timestamp = time.strftime("%H:%M:%S")
        icons = {
            "INFO": "[INFO]",
            "SUCCESS": "[OK]", 
            "WARNING": "[WARN]",
            "ERROR": "[ERROR]",
            "PROGRESS": "⏳"
        }
        icon = icons.get(level, "[NOTE]")
        full_message = f"[{timestamp}] {icon} {message}"
        print(full_message)

    def download_with_progress(self, url: str, local_filename: str, description: str = "") -> bool:
        """带进度显示的文件下载"""
        try:
            self.log(f"开始下载 {description or local_filename}...", "PROGRESS")
            
            def show_progress(block_num, block_size, total_size):
                downloaded = block_num * block_size
                if total_size > 0:
                    percent = min(100, downloaded * 100 / total_size)
                    downloaded_mb = downloaded / (1024 * 1024)
                    total_mb = total_size / (1024 * 1024)
                    print(f"\r⏳ 下载进度: {percent:.1f}% ({downloaded_mb:.1f}/{total_mb:.1f} MB)", end="", flush=True)
            
            urllib.request.urlretrieve(url, local_filename, show_progress)
            print()  # 换行
            self.log(f"[OK] {description or local_filename} 下载完成", "SUCCESS")
            return True
            
        except Exception as e:
            print()  # 换行
            self.log(f"[ERROR] 下载失败: {e}", "ERROR")
            return False

    def check_whisper_models(self) -> List[str]:
        """检查缺失的Whisper模型"""
        required_models = ["tiny.pt", "base.pt", "small.pt"]
        missing_models = []
        
        for model in required_models:
            model_path = self.models_dir / model
            if not model_path.exists():
                missing_models.append(model)
            else:
                self.log(f"[OK] 模型文件 {model} 已存在", "SUCCESS")
        
        return missing_models

    def download_whisper_models(self, models_to_download: List[str]) -> bool:
        """下载Whisper模型文件"""
        if not models_to_download:
            self.log("[OK] 所有必需的Whisper模型已存在", "SUCCESS")
            return True
        
        self.log(f"[PACKAGE] 需要下载 {len(models_to_download)} 个模型文件", "INFO")
        
        # 使用openai/whisper的模型URL
        model_urls = {
            "tiny.pt": "https://openaipublic.azureedge.net/main/whisper/models/65147644a518d12f04e32d6f3b26facc3f8dd46e5390956a9424a650c0ce22794/tiny.pt",
            "base.pt": "https://openaipublic.azureedge.net/main/whisper/models/ed3a0b6b1c0edf879ad9b11b1af5a0e6ab5db9205f891f668f8b0e6c6326e34e/base.pt",
            "small.pt": "https://openaipublic.azureedge.net/main/whisper/models/9ecf779972d90ba49c06d968637d720dd632c55bbf19d441fb42bf17a411e794/small.pt"
        }
        
        success_count = 0
        
        for model in models_to_download:
            if model in model_urls:
                model_path = self.models_dir / model
                url = model_urls[model]
                
                if self.download_with_progress(url, str(model_path), f"Whisper {model}"):
                    success_count += 1
                else:
                    self.log(f"[ERROR] {model} 下载失败，尝试使用备用源...", "WARNING")
                    # 这里可以添加备用下载源
        
        if success_count == len(models_to_download):
            self.log("[SUCCESS] 所有模型下载成功！", "SUCCESS")
            return True
        else:
            self.log(f"[WARN] {success_count}/{len(models_to_download)} 个模型下载成功", "WARNING")
            return False

    def check_ffmpeg(self) -> bool:
        """检查FFmpeg是否可用"""
        # 检查系统FFmpeg
        try:
            result = subprocess.run(['ffmpeg', '-version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                self.log("[OK] 系统FFmpeg可用", "SUCCESS")
                return True
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        
        # 检查本地FFmpeg
        local_ffmpeg = self.ffmpeg_dir / ("ffmpeg.exe" if platform.system() == "Windows" else "ffmpeg")
        if local_ffmpeg.exists():
            self.log("[OK] 本地FFmpeg可用", "SUCCESS")
            return True
        
        self.log("[WARN] FFmpeg不可用", "WARNING")
        return False

    def download_ffmpeg(self) -> bool:
        """下载FFmpeg"""
        system = platform.system()
        
        if system == "Windows":
            # Windows版本FFmpeg下载
            ffmpeg_url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
            zip_filename = self.ffmpeg_dir / "ffmpeg_windows.zip"
            
            self.log("[PACKAGE] 下载Windows版FFmpeg...", "INFO")
            
            if self.download_with_progress(ffmpeg_url, str(zip_filename), "FFmpeg for Windows"):
                try:
                    # 解压FFmpeg
                    self.log("📂 解压FFmpeg...", "PROGRESS")
                    with zipfile.ZipFile(zip_filename, 'r') as zip_ref:
                        # 查找ffmpeg.exe
                        for file in zip_ref.namelist():
                            if file.endswith('ffmpeg.exe'):
                                # 提取到ffmpeg目录
                                source = zip_ref.open(file)
                                target_path = self.ffmpeg_dir / "ffmpeg.exe"
                                with open(target_path, 'wb') as target:
                                    target.write(source.read())
                                break
                    
                    # 清理临时文件
                    zip_filename.unlink()
                    self.log("[OK] FFmpeg安装完成", "SUCCESS")
                    return True
                    
                except Exception as e:
                    self.log(f"[ERROR] FFmpeg解压失败: {e}", "ERROR")
                    return False
            else:
                return False
        
        elif system == "Darwin":  # macOS
            # 尝试使用Homebrew安装
            try:
                subprocess.run(['brew', 'install', 'ffmpeg'], check=True, capture_output=True)
                self.log("[OK] 通过Homebrew安装FFmpeg成功", "SUCCESS")
                return True
            except (subprocess.CalledProcessError, FileNotFoundError):
                self.log("[ERROR] Homebrew安装FFmpeg失败", "ERROR")
                return False
        
        elif system == "Linux":
            # 尝试使用包管理器安装
            package_managers = [
                (['apt', 'update'], ['apt', 'install', '-y', 'ffmpeg']),
                (['yum', 'install', '-y', 'ffmpeg'],),
                (['dnf', 'install', '-y', 'ffmpeg'],)
            ]
            
            for commands in package_managers:
                try:
                    for cmd in commands:
                        subprocess.run(cmd, check=True, capture_output=True)
                    self.log("[OK] 通过包管理器安装FFmpeg成功", "SUCCESS")
                    return True
                except (subprocess.CalledProcessError, FileNotFoundError):
                    continue
            
            self.log("[ERROR] 无法通过包管理器安装FFmpeg", "ERROR")
            return False
        
        else:
            self.log(f"[ERROR] 不支持的操作系统: {system}", "ERROR")
            return False

    def check_critical_packages(self) -> List[str]:
        """检查关键的Python包"""
        critical_packages = [
            'requests', 'numpy', 'PySide6', 'pydub', 'soundfile', 
            'opencv-python', 'pillow', 'openai-whisper'
        ]
        
        missing_packages = []
        
        for package in critical_packages:
            try:
                if package == 'opencv-python':
                    __import__('cv2')
                elif package == 'pillow':
                    __import__('PIL')
                elif package == 'PySide6':
                    __import__('PySide6.QtWidgets')
                elif package == 'openai-whisper':
                    __import__('whisper')
                else:
                    __import__(package.replace('-', '_'))
                self.log(f"[OK] {package} 已安装", "SUCCESS")
            except ImportError:
                missing_packages.append(package)
                self.log(f"[ERROR] {package} 缺失", "ERROR")
        
        return missing_packages

    def install_packages(self, packages: List[str]) -> bool:
        """安装Python包"""
        if not packages:
            self.log("[OK] 所有关键包已安装", "SUCCESS")
            return True
        
        self.log(f"[PACKAGE] 安装 {len(packages)} 个关键包...", "INFO")
        
        success_count = 0
        for package in packages:
            try:
                self.log(f"正在安装 {package}...", "PROGRESS")
                
                cmd = [
                    sys.executable, '-m', 'pip', 'install', package,
                    '--timeout', '60', '--retries', '3'
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                
                if result.returncode == 0:
                    self.log(f"[OK] {package} 安装成功", "SUCCESS")
                    success_count += 1
                else:
                    self.log(f"[ERROR] {package} 安装失败: {result.stderr}", "ERROR")
                    
            except Exception as e:
                self.log(f"[ERROR] {package} 安装异常: {e}", "ERROR")
        
        if success_count == len(packages):
            self.log("[SUCCESS] 所有包安装成功！", "SUCCESS")
            return True
        else:
            self.log(f"[WARN] {success_count}/{len(packages)} 个包安装成功", "WARNING")
            return False

    def create_startup_config(self):
        """创建启动配置文件"""
        config = {
            "auto_fix_enabled": True,
            "auto_download_models": True,
            "auto_install_ffmpeg": True,
            "auto_install_packages": True,
            "silent_mode": self.silent_mode,
            "last_check": time.time()
        }
        
        config_file = self.base_dir / "quickfix_config.json"
        try:
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            self.log("[OK] 启动配置已保存", "SUCCESS")
        except Exception as e:
            self.log(f"[WARN] 配置保存失败: {e}", "WARNING")

    def run_quick_fix(self) -> Dict[str, bool]:
        """运行快速修复"""
        self.log("[START] 开始快速修复检查...", "INFO")
        
        results = {
            'packages_fixed': False,
            'models_downloaded': False,
            'ffmpeg_installed': False
        }
        
        # 1. 检查并安装关键包
        missing_packages = self.check_critical_packages()
        if missing_packages:
            if not self.silent_mode:
                self.log(f"发现 {len(missing_packages)} 个缺失的关键包，将自动安装", "INFO")
            results['packages_fixed'] = self.install_packages(missing_packages)
        else:
            results['packages_fixed'] = True
        
        # 2. 检查并下载模型文件
        missing_models = self.check_whisper_models()
        if missing_models:
            if not self.silent_mode:
                self.log(f"发现 {len(missing_models)} 个缺失的模型文件，将自动下载", "INFO")
            results['models_downloaded'] = self.download_whisper_models(missing_models)
        else:
            results['models_downloaded'] = True
        
        # 3. 检查并安装FFmpeg
        if not self.check_ffmpeg():
            if not self.silent_mode:
                self.log("FFmpeg不可用，将尝试自动安装", "INFO")
            results['ffmpeg_installed'] = self.download_ffmpeg()
        else:
            results['ffmpeg_installed'] = True
        
        # 4. 创建配置文件
        self.create_startup_config()
        
        # 总结结果
        success_count = sum(results.values())
        total_count = len(results)
        
        self.log(f"[AIM] 快速修复完成: {success_count}/{total_count} 项成功", 
                "SUCCESS" if success_count == total_count else "WARNING")
        
        return results

def run_startup_quickfix(silent: bool = True) -> Dict[str, bool]:
    """程序启动时运行的快速修复函数"""
    try:
        # 检查是否需要运行修复
        config_file = Path.cwd() / "quickfix_config.json"
        
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                # 检查上次检查时间，避免频繁运行
                last_check = config.get('last_check', 0)
                if time.time() - last_check < 3600:  # 1小时内不重复检查
                    print("⏩ 快速修复：1小时内已检查过，跳过")
                    return {'skipped': True}
                    
            except Exception:
                pass  # 配置文件损坏，继续运行修复
        
        # 运行快速修复
        fix_tool = QuickFixTool(silent_mode=silent)
        return fix_tool.run_quick_fix()
        
    except Exception as e:
        print(f"[ERROR] 快速修复失败: {e}")
        return {'error': True}

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Mimi定制版1.0 快速修复工具")
    parser.add_argument("--silent", action="store_true", help="静默模式")
    parser.add_argument("--force", action="store_true", help="强制运行，忽略时间检查")
    
    args = parser.parse_args()
    
    print("[CONFIG] Mimi定制版1.0 快速修复工具")
    print("=" * 60)
    
    if args.force:
        # 删除配置文件以强制运行
        config_file = Path.cwd() / "quickfix_config.json"
        if config_file.exists():
            config_file.unlink()
    
    results = run_startup_quickfix(silent=args.silent)
    
    print("\n[STATS] 修复结果:")
    for key, value in results.items():
        status = "[OK]" if value else "[ERROR]"
        print(f"  {status} {key}: {value}")
    
    if all(results.values()):
        print("\n[SUCCESS] 所有问题已修复！程序可以正常运行。")
    else:
        print("\n[WARN] 部分问题未能修复，程序可能功能受限。") 