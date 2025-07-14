#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 智能自动依赖管理器
解决缺失模块问题，支持离线部署和运行时自动修复
"""

import os
import sys
import subprocess
import importlib
import time
import json
import urllib.request
import shutil
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import logging

class AutoDependencyHandler:
    def __init__(self, gui_callback=None):
        """
        自动依赖处理器
        gui_callback: 可选的GUI回调函数，用于显示进度
        """
        self.gui_callback = gui_callback
        self.installed_packages = []
        self.failed_packages = []
        self.installation_log = []
        
        # 设置日志
        logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')
        self.logger = logging.getLogger(__name__)
        
        # 分类的依赖包列表
        self.package_categories = {
            'core': [
                ('pillow', 'Pillow>=10.0.0', '图像处理核心'),
                ('requests', 'requests>=2.31.0', 'HTTP请求处理'),
                ('numpy', 'numpy>=1.24.0', '数值计算基础'),
            ],
            'speech': [
                ('openai-whisper', 'openai-whisper>=20231117', '语音识别引擎'),
                ('faster-whisper', 'faster-whisper>=1.0.0', '快速语音识别'),
                ('librosa', 'librosa>=0.10.0', '音频分析处理'),
                ('soundfile', 'soundfile>=0.12.0', '音频文件操作'),
                ('pydub', 'pydub>=0.25.0', '音频格式处理'),
            ],
            'tts': [
                ('edge-tts', 'edge-tts>=6.1.0', 'Edge语音合成'),
                ('gtts', 'gtts>=2.5.0', 'Google语音合成'),
                ('azure-cognitiveservices-speech', 'azure-cognitiveservices-speech>=1.30.0', 'Azure语音服务'),
            ],
            'translation': [
                ('zhconv', 'zhconv>=1.4.0', '中文简繁转换'),
                ('langdetect', 'langdetect>=1.0.9', '语言自动检测'),
            ],
            'utils': [
                ('torch', 'torch>=2.0.0', 'PyTorch深度学习框架'),
                ('torchaudio', 'torchaudio>=2.0.0', '音频深度学习'),
                ('opencv-python', 'opencv-python>=4.8.0', '视频图像处理'),
            ]
        }
    
    def update_progress(self, message: str, progress: Optional[int] = None):
        """更新进度信息"""
        self.logger.info(message)
        if self.gui_callback:
            self.gui_callback(message, progress)
        print(f"📦 {message}")
        
    def check_package_installed(self, package_name: str) -> bool:
        """检查包是否已安装"""
        try:
            if package_name == 'opencv-python':
                import cv2
                return True
            elif package_name == 'pillow':
                import PIL
                return True
            elif package_name == 'openai-whisper':
                import whisper
                return True
            elif package_name == 'azure-cognitiveservices-speech':
                import azure.cognitiveservices.speech
                return True
            else:
                importlib.import_module(package_name.replace('-', '_'))
                return True
        except ImportError:
            return False
        except Exception as e:
            self.logger.warning(f"检查包 {package_name} 时出现异常: {e}")
            return False
    
    def install_package_with_retry(self, package_spec: str, description: str, max_retries: int = 3) -> bool:
        """带重试机制的包安装"""
        package_name = package_spec.split('>=')[0].split('==')[0]
        
        # 检查是否已安装
        if self.check_package_installed(package_name):
            self.update_progress(f"✅ {package_name} ({description}) 已安装")
            self.installed_packages.append(package_name)
            return True
        
        # 尝试安装
        for attempt in range(max_retries):
            try:
                self.update_progress(f"🔄 正在安装 {package_name} ({description}) - 尝试 {attempt + 1}/{max_retries}")
                
                # 构建安装命令
                cmd = [
                    sys.executable, '-m', 'pip', 'install', 
                    package_spec,
                    '--timeout', '300',  # 5分钟超时
                    '--no-cache-dir'  # 避免缓存问题
                ]
                
                # 使用国内镜像源
                mirrors = [
                    'https://pypi.tuna.tsinghua.edu.cn/simple/',
                    'https://mirrors.aliyun.com/pypi/simple/',
                    'https://pypi.douban.com/simple/'
                ]
                
                for mirror in mirrors:
                    try:
                        cmd_with_mirror = cmd + ['-i', mirror]
                        result = subprocess.run(
                            cmd_with_mirror, 
                            capture_output=True, 
                            text=True, 
                            timeout=300
                        )
                        
                        if result.returncode == 0:
                            # 验证安装
                            if self.check_package_installed(package_name):
                                self.update_progress(f"✅ {package_name} ({description}) 安装成功")
                                self.installed_packages.append(package_name)
                                self.installation_log.append(f"SUCCESS: {package_name} via {mirror}")
                                return True
                            else:
                                self.logger.warning(f"安装完成但验证失败: {package_name}")
                        else:
                            self.logger.warning(f"安装失败 ({mirror}): {result.stderr}")
                            
                    except subprocess.TimeoutExpired:
                        self.logger.warning(f"安装超时 ({mirror}): {package_name}")
                        continue
                    except Exception as e:
                        self.logger.warning(f"安装异常 ({mirror}): {e}")
                        continue
                
            except Exception as e:
                self.logger.error(f"安装 {package_name} 时发生异常: {e}")
                
            # 等待后重试
            if attempt < max_retries - 1:
                time.sleep(2)
        
        # 所有尝试失败
        self.update_progress(f"❌ {package_name} ({description}) 安装失败")
        self.failed_packages.append(package_name)
        self.installation_log.append(f"FAILED: {package_name} after {max_retries} attempts")
        return False
    
    def install_category(self, category: str) -> Tuple[int, int]:
        """安装指定分类的包"""
        if category not in self.package_categories:
            self.logger.error(f"未知的包分类: {category}")
            return 0, 0
        
        packages = self.package_categories[category]
        installed_count = 0
        total_count = len(packages)
        
        self.update_progress(f"🎯 开始安装 {category} 分类包 ({total_count}个)")
        
        for i, (package_name, package_spec, description) in enumerate(packages):
            progress = int((i + 1) / total_count * 100)
            if self.install_package_with_retry(package_spec, description):
                installed_count += 1
        
        return installed_count, total_count
    
    def install_all_dependencies(self) -> Dict[str, Tuple[int, int]]:
        """安装所有依赖包"""
        self.update_progress("🚀 开始自动安装所有依赖包...")
        
        results = {}
        total_installed = 0
        total_packages = 0
        
        # 按顺序安装各分类
        categories = ['core', 'speech', 'tts', 'translation', 'utils']
        
        for category in categories:
            installed, total = self.install_category(category)
            results[category] = (installed, total)
            total_installed += installed
            total_packages += total
            
            self.update_progress(f"📊 {category} 分类完成: {installed}/{total}")
        
        # 生成总结报告
        self.update_progress(f"🎉 依赖安装完成！总计: {total_installed}/{total_packages}")
        
        if self.failed_packages:
            self.update_progress(f"⚠️ 安装失败的包: {', '.join(self.failed_packages)}")
        
        return results
    
    def create_installation_report(self) -> Dict:
        """创建安装报告"""
        report = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'installed_packages': self.installed_packages,
            'failed_packages': self.failed_packages,
            'installation_log': self.installation_log,
            'total_installed': len(self.installed_packages),
            'total_failed': len(self.failed_packages)
        }
        
        # 保存报告到文件
        try:
            with open('dependency_installation_report.json', 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            self.update_progress("📄 安装报告已保存到 dependency_installation_report.json")
        except Exception as e:
            self.logger.error(f"保存安装报告失败: {e}")
        
        return report
    
    def fix_missing_modules(self) -> bool:
        """修复缺失的模块问题"""
        self.update_progress("🔧 开始修复缺失的模块...")
        
        # 特别处理 openai-whisper
        if not self.check_package_installed('openai-whisper'):
            self.update_progress("🎯 检测到 openai-whisper 缺失，这是任务失败的主要原因")
            if self.install_package_with_retry('openai-whisper>=20231117', '语音识别引擎'):
                self.update_progress("✅ openai-whisper 安装成功，任务失败问题应该已解决")
            else:
                self.update_progress("❌ openai-whisper 安装失败，任务可能仍会失败")
                return False
        
        # 处理 pillow
        if not self.check_package_installed('pillow'):
            self.install_package_with_retry('Pillow>=10.0.0', '图像处理核心')
        
        return True
    
    def prepare_for_deployment(self) -> bool:
        """为部署准备依赖环境"""
        self.update_progress("📦 准备部署环境...")
        
        # 创建部署目录
        deploy_dir = Path('deployment_package')
        deploy_dir.mkdir(exist_ok=True)
        
        # 生成requirements.txt
        try:
            with open(deploy_dir / 'requirements_auto.txt', 'w', encoding='utf-8') as f:
                f.write("# Mimi定制版1.0 自动生成的依赖列表\n")
                f.write("# 生成时间: " + time.strftime('%Y-%m-%d %H:%M:%S') + "\n\n")
                
                for category, packages in self.package_categories.items():
                    f.write(f"# {category} 分类\n")
                    for _, package_spec, description in packages:
                        f.write(f"{package_spec}  # {description}\n")
                    f.write("\n")
            
            self.update_progress("✅ 生成部署用 requirements_auto.txt")
            return True
            
        except Exception as e:
            self.logger.error(f"生成部署文件失败: {e}")
            return False
    
    def run_complete_fix(self) -> Dict:
        """运行完整的依赖修复流程"""
        self.update_progress("🚀 启动完整依赖修复流程...")
        
        # 步骤1: 修复关键缺失模块
        self.fix_missing_modules()
        
        # 步骤2: 安装所有依赖
        installation_results = self.install_all_dependencies()
        
        # 步骤3: 准备部署环境
        self.prepare_for_deployment()
        
        # 步骤4: 生成报告
        report = self.create_installation_report()
        
        self.update_progress("🎉 依赖修复流程完成！")
        
        # 建议重启程序
        if self.installed_packages:
            self.update_progress("💡 建议重启程序以确保新安装的包正常工作")
        
        return {
            'installation_results': installation_results,
            'report': report
        }

def main():
    """主函数 - 命令行接口"""
    print("🔧 Mimi定制版1.0 自动依赖管理器")
    print("=" * 50)
    
    handler = AutoDependencyHandler()
    results = handler.run_complete_fix()
    
    print("\n" + "=" * 50)
    print("📊 依赖管理完成总结:")
    print(f"✅ 成功安装: {len(handler.installed_packages)} 个包")
    print(f"❌ 安装失败: {len(handler.failed_packages)} 个包")
    
    if handler.failed_packages:
        print(f"🔴 失败包列表: {', '.join(handler.failed_packages)}")
    
    return results

if __name__ == "__main__":
    main() 