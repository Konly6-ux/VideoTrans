#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 完整依赖管理和安装脚本
解决所有模块缺失问题并为打包部署做准备
"""

import subprocess
import sys
import os
import importlib
import json
from typing import Dict, List, Tuple
import platform

class DependencyManager:
    def __init__(self):
        self.missing_packages = []
        self.failed_packages = []
        self.installed_packages = []
        
        # 完整的依赖包列表，按功能分类
        self.CORE_PACKAGES = {
            # GUI框架
            'PySide6': 'PySide6>=6.5.0',
            
            # 音频处理核心
            'pydub': 'pydub>=0.25.1',
            'soundfile': 'soundfile>=0.12.1',
            'librosa': 'librosa>=0.10.1',
            
            # 视频处理
            'opencv-python': 'opencv-python>=4.8.0',
            'pillow': 'Pillow>=10.0.0',
            
            # 科学计算基础
            'numpy': 'numpy>=1.24.0',
            'scipy': 'scipy>=1.11.0',
            'scikit-learn': 'scikit-learn>=1.3.0',
            
            # AI语音识别
            'whisper': 'openai-whisper>=20230918',
            'faster-whisper': 'faster-whisper>=0.9.0',
            'zhconv': 'zhconv>=1.4.3',
            
            # 网络和请求
            'requests': 'requests>=2.31.0',
            'aiohttp': 'aiohttp>=3.8.0',
            'httpx': 'httpx>=0.24.0',
            
            # 文本处理
            'srt': 'srt>=3.5.3',
            'chardet': 'chardet>=5.2.0',
            'tabulate': 'tabulate>=0.9.0',
            
            # 系统工具
            'psutil': 'psutil>=5.9.0',
            'tqdm': 'tqdm>=4.66.0',
        }
        
        self.AI_PACKAGES = {
            # OpenAI系列
            'openai': 'openai>=1.3.0',
            'tiktoken': 'tiktoken>=0.5.0',
            
            # Google AI
            'google-generativeai': 'google-generativeai>=0.3.0',
            'google-ai-generativelanguage': 'google-ai-generativelanguage>=0.4.0',
            'google-cloud-translate': 'google-cloud-translate>=3.12.0',
            'gtts': 'gTTS>=2.4.0',
            
            # Anthropic Claude
            'anthropic': 'anthropic>=0.8.0',
            
            # Microsoft Azure
            'azure-cognitiveservices-speech': 'azure-cognitiveservices-speech>=1.34.0',
            'azure-ai-translation-text': 'azure-ai-translation-text>=1.0.0',
            
            # 百度AI
            'baidu-aip': 'baidu-aip>=4.16.0',
            
            # 腾讯云
            'tencentcloud-sdk-python': 'tencentcloud-sdk-python>=3.0.1000',
            
            # 其他TTS
            'edge-tts': 'edge-tts>=6.1.9',
            'elevenlabs': 'elevenlabs>=0.2.26',
        }
        
        self.OPTIONAL_PACKAGES = {
            # 深度学习框架（可选）
            'torch': 'torch>=2.0.0',
            'torchvision': 'torchvision>=0.15.0', 
            'torchaudio': 'torchaudio>=2.0.0',
            
            # 翻译服务（可选）
            'deepl': 'deepl>=1.15.0',
            'googletrans': 'googletrans==4.0.0rc1',
            
            # 火山引擎（可选，经常安装失败）
            'volcengine-python-sdk': 'volcengine-python-sdk>=1.0.0',
        }

    def check_package_installed(self, package_name: str, import_name: str = None) -> bool:
        """检查包是否已安装"""
        try:
            if import_name is None:
                import_name = package_name.replace('-', '_')
            importlib.import_module(import_name)
            return True
        except ImportError:
            return False

    def install_package(self, package_spec: str, retries: int = 2) -> bool:
        """安装单个包，支持重试"""
        for attempt in range(retries):
            try:
                print(f"[PACKAGE] 正在安装 {package_spec} (尝试 {attempt + 1}/{retries})")
                
                # 使用不同的安装策略
                if attempt == 0:
                    # 第一次尝试：标准安装
                    cmd = [sys.executable, '-m', 'pip', 'install', package_spec]
                else:
                    # 第二次尝试：使用国内镜像和额外参数
                    cmd = [
                        sys.executable, '-m', 'pip', 'install', package_spec,
                        '-i', 'https://pypi.tuna.tsinghua.edu.cn/simple/',
                        '--trusted-host', 'pypi.tuna.tsinghua.edu.cn',
                        '--no-build-isolation'
                    ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
                
                if result.returncode == 0:
                    print(f"[OK] {package_spec} 安装成功")
                    return True
                else:
                    print(f"[WARN] {package_spec} 安装失败 (尝试 {attempt + 1}): {result.stderr}")
                    
            except subprocess.TimeoutExpired:
                print(f"[TIME] {package_spec} 安装超时 (尝试 {attempt + 1})")
            except Exception as e:
                print(f"[ERROR] {package_spec} 安装异常 (尝试 {attempt + 1}): {str(e)}")
        
        return False

    def install_packages_batch(self, packages: Dict[str, str], category: str) -> None:
        """批量安装包"""
        print(f"\n[START] 开始安装 {category} 依赖包...")
        print("=" * 60)
        
        for package_name, package_spec in packages.items():
            # 检查是否已安装
            import_name = self._get_import_name(package_name)
            if self.check_package_installed(package_name, import_name):
                print(f"[OK] {package_name} 已安装，跳过")
                self.installed_packages.append(package_name)
                continue
            
            # 尝试安装
            if self.install_package(package_spec):
                self.installed_packages.append(package_name)
            else:
                self.failed_packages.append(package_name)
                self.missing_packages.append(package_spec)

    def _get_import_name(self, package_name: str) -> str:
        """获取包的导入名称"""
        import_mapping = {
            'opencv-python': 'cv2',
            'pillow': 'PIL',
            'scikit-learn': 'sklearn',
            'openai-whisper': 'whisper',
            'faster-whisper': 'faster_whisper',
            'google-generativeai': 'google.generativeai',
            'google-ai-generativelanguage': 'google.ai.generativelanguage',
            'google-cloud-translate': 'google.cloud.translate',
            'azure-cognitiveservices-speech': 'azure.cognitiveservices.speech',
            'azure-ai-translation-text': 'azure.ai.translation.text',
            'baidu-aip': 'aip',
            'tencentcloud-sdk-python': 'tencentcloud',
            'volcengine-python-sdk': 'volcengine',
            'edge-tts': 'edge_tts',
        }
        return import_mapping.get(package_name, package_name.replace('-', '_'))

    def create_requirements_for_deployment(self) -> None:
        """为打包部署创建requirements文件"""
        print("\n[NOTE] 创建部署用requirements文件...")
        
        # 获取已安装包的版本信息
        try:
            result = subprocess.run([sys.executable, '-m', 'pip', 'freeze'], 
                                  capture_output=True, text=True)
            installed_versions = {}
            for line in result.stdout.split('\n'):
                if '==' in line:
                    pkg, ver = line.split('==')
                    installed_versions[pkg.lower()] = ver.strip()
        except:
            installed_versions = {}
        
        # 创建精确版本的requirements
        requirements_content = []
        requirements_content.append("# Mimi定制版1.0 依赖包列表")
        requirements_content.append("# 用于打包部署的精确版本控制")
        requirements_content.append("")
        
        all_packages = {**self.CORE_PACKAGES, **self.AI_PACKAGES}
        
        for package_name, _ in all_packages.items():
            pkg_key = package_name.lower().replace('-', '_')
            if pkg_key in installed_versions:
                requirements_content.append(f"{package_name}=={installed_versions[pkg_key]}")
            else:
                # 查找可能的匹配
                for installed_pkg, version in installed_versions.items():
                    if package_name.lower().replace('-', '_') in installed_pkg or installed_pkg in package_name.lower():
                        requirements_content.append(f"{installed_pkg}=={version}")
                        break
        
        # 写入文件
        with open('requirements_deployment.txt', 'w', encoding='utf-8') as f:
            f.write('\n'.join(requirements_content))
        
        print("[OK] 部署requirements文件已创建: requirements_deployment.txt")

    def create_deployment_script(self) -> None:
        """创建部署脚本"""
        deployment_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 一键部署脚本
用于用户环境的快速安装配置
"""

import subprocess
import sys
import os

def install_dependencies():
    """安装所有依赖"""
    print("[START] Mimi定制版1.0 环境配置开始...")
    
    # 升级pip
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'])
    
    # 安装依赖
    if os.path.exists('requirements_deployment.txt'):
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements_deployment.txt'])
    else:
        print("[ERROR] 未找到requirements_deployment.txt文件")
        return False
    
    print("[OK] 环境配置完成!")
    return True

if __name__ == "__main__":
    install_dependencies()
'''
        
        with open('deploy.py', 'w', encoding='utf-8') as f:
            f.write(deployment_script)
        
        print("[OK] 部署脚本已创建: deploy.py")

    def run_complete_installation(self) -> None:
        """运行完整的安装流程"""
        print("[AIM] Mimi定制版1.0 完整依赖安装开始")
        print("=" * 60)
        
        # 升级pip和基础工具
        print("[PACKAGE] 升级pip和基础工具...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip', 'setuptools', 'wheel'])
        
        # 安装核心包
        self.install_packages_batch(self.CORE_PACKAGES, "核心功能")
        
        # 安装AI包
        self.install_packages_batch(self.AI_PACKAGES, "AI和翻译服务")
        
        # 安装可选包（允许失败）
        print(f"\n[CONFIG] 安装可选依赖包（允许失败）...")
        for package_name, package_spec in self.OPTIONAL_PACKAGES.items():
            import_name = self._get_import_name(package_name)
            if not self.check_package_installed(package_name, import_name):
                if self.install_package(package_spec, retries=1):
                    self.installed_packages.append(package_name)
                else:
                    print(f"[WARN] 可选包 {package_name} 安装失败，程序仍可正常运行")
        
        # 生成报告
        self.generate_installation_report()
        
        # 创建部署文件
        self.create_requirements_for_deployment()
        self.create_deployment_script()

    def generate_installation_report(self) -> None:
        """生成安装报告"""
        print("\n" + "=" * 60)
        print("[STATS] 安装完成报告")
        print("=" * 60)
        
        print(f"[OK] 成功安装: {len(self.installed_packages)} 个包")
        if self.installed_packages:
            for pkg in self.installed_packages[:10]:  # 显示前10个
                print(f"   • {pkg}")
            if len(self.installed_packages) > 10:
                print(f"   ... 还有 {len(self.installed_packages) - 10} 个包")
        
        if self.failed_packages:
            print(f"\n[WARN] 安装失败: {len(self.failed_packages)} 个包")
            for pkg in self.failed_packages:
                print(f"   • {pkg}")
        
        # 检查关键模块
        critical_modules = ['PySide6', 'whisper', 'pydub', 'requests']
        missing_critical = []
        
        for module in critical_modules:
            if not self.check_package_installed(module):
                missing_critical.append(module)
        
        if missing_critical:
            print(f"\n[ERROR] 关键模块缺失: {missing_critical}")
            print("程序可能无法正常运行，请手动安装这些模块")
        else:
            print("\n[OK] 所有关键模块已就绪，程序可以正常运行!")

if __name__ == "__main__":
    manager = DependencyManager()
    manager.run_complete_installation() 