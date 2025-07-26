#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
依赖模块管理包 - Mimi定制版依赖管理系统
功能：
1. 统一管理所有依赖项和模块
2. 自动检测和安装缺失依赖
3. 跨平台兼容性处理
4. 模块版本管理
5. 分发包创建和管理
"""

import sys
import os
import subprocess
import platform
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
from enum import Enum
import tempfile
import hashlib


class DependencyType(Enum):
    """依赖类型枚举"""
    CORE = "core"           # 核心依赖（必需）
    OPTIONAL = "optional"   # 可选依赖
    DEV = "development"     # 开发依赖
    SYSTEM = "system"       # 系统依赖


class Platform(Enum):
    """平台类型枚举"""
    WINDOWS = "windows"
    MACOS = "macos"
    LINUX = "linux"
    ALL = "all"


@dataclass
class DependencyInfo:
    """依赖信息数据类"""
    name: str
    version: str = ""
    pip_name: str = ""
    conda_name: str = ""
    dependency_type: DependencyType = DependencyType.CORE
    platforms: List[Platform] = None
    install_command: str = ""
    check_command: str = ""
    description: str = ""
    required: bool = True
    
    def __post_init__(self):
        if self.platforms is None:
            self.platforms = [Platform.ALL]
        if not self.pip_name:
            self.pip_name = self.name


class DependencyManager:
    """依赖管理器"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.current_platform = self._detect_platform()
        self.project_root = Path(__file__).parent
        self.config_file = config_file or "dependency_config.json"
        self.dependencies = {}
        self.installed_packages = set()
        self.failed_installations = set()
        
        # 加载依赖配置
        self._load_dependencies()
        
        print(f"🔧 依赖管理器初始化 - 平台: {self.current_platform.value}")

    def _detect_platform(self) -> Platform:
        """检测当前平台"""
        system = platform.system().lower()
        if system == "windows":
            return Platform.WINDOWS
        elif system == "darwin":
            return Platform.MACOS
        elif system == "linux":
            return Platform.LINUX
        else:
            return Platform.ALL

    def _load_dependencies(self):
        """加载依赖配置"""
        # 核心依赖配置
        core_deps = [
            DependencyInfo(
                name="requests", version=">=2.25.0", 
                description="HTTP库", dependency_type=DependencyType.CORE
            ),
            DependencyInfo(
                name="numpy", version=">=1.21.0",
                description="数值计算库", dependency_type=DependencyType.CORE
            ),
            DependencyInfo(
                name="PySide6", version=">=6.5.0",
                description="Qt GUI框架", dependency_type=DependencyType.CORE
            ),
            DependencyInfo(
                name="pydub", version=">=0.25.0",
                description="音频处理库", dependency_type=DependencyType.CORE
            ),
            DependencyInfo(
                name="opencv-python", version=">=4.5.0",
                description="计算机视觉库", dependency_type=DependencyType.CORE
            ),
            DependencyInfo(
                name="soundfile", version=">=0.10.0",
                description="音频文件读写", dependency_type=DependencyType.CORE
            ),
            DependencyInfo(
                name="whisper", version=">=1.0.0", pip_name="openai-whisper",
                description="语音识别", dependency_type=DependencyType.CORE
            ),
            DependencyInfo(
                name="librosa", version=">=0.9.0",
                description="音频分析", dependency_type=DependencyType.OPTIONAL
            ),
            DependencyInfo(
                name="edge-tts", version=">=6.0.0",
                description="Edge TTS", dependency_type=DependencyType.OPTIONAL
            ),
            DependencyInfo(
                name="torch", version=">=1.13.0",
                description="深度学习框架", dependency_type=DependencyType.OPTIONAL,
                platforms=[Platform.WINDOWS, Platform.LINUX]
            ),
            DependencyInfo(
                name="psutil", version=">=5.8.0",
                description="系统监控", dependency_type=DependencyType.CORE
            ),
            DependencyInfo(
                name="zipfile36", version="",
                description="ZIP处理增强", dependency_type=DependencyType.OPTIONAL
            )
        ]
        
        # 开发依赖
        dev_deps = [
            DependencyInfo(
                name="PyInstaller", version=">=5.0.0",
                description="打包工具", dependency_type=DependencyType.DEV
            ),
            DependencyInfo(
                name="pytest", version=">=6.0.0",
                description="测试框架", dependency_type=DependencyType.DEV
            )
        ]
        
        # 系统依赖
        system_deps = [
            DependencyInfo(
                name="ffmpeg", version="",
                description="音视频处理工具", dependency_type=DependencyType.SYSTEM,
                check_command="ffmpeg -version"
            ),
            DependencyInfo(
                name="ffprobe", version="",
                description="媒体信息工具", dependency_type=DependencyType.SYSTEM,
                check_command="ffprobe -version"
            )
        ]
        
        all_deps = core_deps + dev_deps + system_deps
        
        for dep in all_deps:
            self.dependencies[dep.name] = dep
        
        # 尝试加载外部配置文件
        config_path = self.project_root / self.config_file
        if config_path.exists():
            self._load_config_file(config_path)

    def _load_config_file(self, config_path: Path):
        """加载配置文件"""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            for dep_data in config_data.get('dependencies', []):
                dep = DependencyInfo(**dep_data)
                self.dependencies[dep.name] = dep
                
            print(f"✅ 配置文件加载成功: {config_path}")
        except Exception as e:
            print(f"⚠️ 配置文件加载失败: {str(e)}")

    def check_dependency(self, name: str) -> Tuple[bool, str]:
        """检查单个依赖"""
        if name not in self.dependencies:
            return False, f"未知依赖: {name}"
        
        dep = self.dependencies[name]
        
        # 检查平台兼容性
        if not self._is_platform_compatible(dep):
            return True, f"平台不兼容，跳过: {name}"
        
        # 系统依赖检查
        if dep.dependency_type == DependencyType.SYSTEM:
            return self._check_system_dependency(dep)
        
        # Python包检查
        return self._check_python_package(dep)

    def _is_platform_compatible(self, dep: DependencyInfo) -> bool:
        """检查平台兼容性"""
        return (Platform.ALL in dep.platforms or 
                self.current_platform in dep.platforms)

    def _check_system_dependency(self, dep: DependencyInfo) -> Tuple[bool, str]:
        """检查系统依赖"""
        if dep.check_command:
            try:
                result = subprocess.run(
                    dep.check_command.split(),
                    capture_output=True, text=True, timeout=10
                )
                if result.returncode == 0:
                    return True, f"系统依赖可用: {dep.name}"
                else:
                    return False, f"系统依赖不可用: {dep.name}"
            except Exception as e:
                return False, f"系统依赖检查失败: {dep.name} - {str(e)}"
        
        # 默认检查文件路径
        possible_paths = self._get_system_dependency_paths(dep.name)
        for path in possible_paths:
            if Path(path).exists():
                return True, f"系统依赖找到: {path}"
        
        return False, f"系统依赖未找到: {dep.name}"

    def _get_system_dependency_paths(self, name: str) -> List[str]:
        """获取系统依赖可能的路径"""
        paths = []
        
        if name == "ffmpeg":
            if self.current_platform == Platform.WINDOWS:
                paths.extend([
                    "ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe",
                    "ffmpeg/ffmpeg.exe",
                    "C:/ffmpeg/bin/ffmpeg.exe"
                ])
            else:
                paths.extend([
                    "ffmpeg/ffmpeg",
                    "/usr/local/bin/ffmpeg",
                    "/usr/bin/ffmpeg"
                ])
        
        elif name == "ffprobe":
            if self.current_platform == Platform.WINDOWS:
                paths.extend([
                    "ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffprobe.exe",
                    "ffmpeg/ffprobe.exe",
                    "C:/ffmpeg/bin/ffprobe.exe"
                ])
            else:
                paths.extend([
                    "ffmpeg/ffprobe",
                    "/usr/local/bin/ffprobe",
                    "/usr/bin/ffprobe"
                ])
        
        return paths

    def _check_python_package(self, dep: DependencyInfo) -> Tuple[bool, str]:
        """检查Python包"""
        try:
            spec = importlib.util.find_spec(dep.name)
            if spec is not None:
                # 尝试导入检查
                module = importlib.import_module(dep.name)
                version = getattr(module, '__version__', 'unknown')
                return True, f"Python包可用: {dep.name} v{version}"
            else:
                return False, f"Python包未安装: {dep.name}"
        except Exception as e:
            return False, f"Python包检查失败: {dep.name} - {str(e)}"

    def install_dependency(self, name: str, force: bool = False) -> bool:
        """安装单个依赖"""
        if name not in self.dependencies:
            print(f"❌ 未知依赖: {name}")
            return False
        
        if name in self.failed_installations and not force:
            print(f"⚠️ 跳过已失败的依赖: {name}")
            return False
        
        dep = self.dependencies[name]
        
        if not self._is_platform_compatible(dep):
            print(f"ℹ️ 平台不兼容，跳过安装: {name}")
            return True
        
        # 系统依赖安装
        if dep.dependency_type == DependencyType.SYSTEM:
            return self._install_system_dependency(dep)
        
        # Python包安装
        return self._install_python_package(dep)

    def _install_python_package(self, dep: DependencyInfo) -> bool:
        """安装Python包"""
        try:
            print(f"📦 安装 {dep.name}...")
            
            pip_name = dep.pip_name
            if dep.version:
                pip_name += dep.version
            
            cmd = [sys.executable, "-m", "pip", "install", pip_name]
            
            # 特殊处理
            if dep.name == "torch" and self.current_platform == Platform.MACOS:
                # Mac上安装CPU版本的PyTorch
                cmd = [sys.executable, "-m", "pip", "install", "torch", "torchvision", "torchaudio", "--index-url", "https://download.pytorch.org/whl/cpu"]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                print(f"✅ {dep.name} 安装成功")
                self.installed_packages.add(dep.name)
                return True
            else:
                print(f"❌ {dep.name} 安装失败: {result.stderr}")
                self.failed_installations.add(dep.name)
                return False
                
        except Exception as e:
            print(f"❌ {dep.name} 安装异常: {str(e)}")
            self.failed_installations.add(dep.name)
            return False

    def _install_system_dependency(self, dep: DependencyInfo) -> bool:
        """安装系统依赖"""
        print(f"⚠️ 系统依赖需要手动安装: {dep.name}")
        print(f"   描述: {dep.description}")
        
        if dep.name in ["ffmpeg", "ffprobe"]:
            print("   建议:")
            if self.current_platform == Platform.WINDOWS:
                print("   1. 从 https://ffmpeg.org/download.html 下载Windows版本")
                print("   2. 解压到项目根目录的ffmpeg文件夹")
            elif self.current_platform == Platform.MACOS:
                print("   1. 使用Homebrew: brew install ffmpeg")
                print("   2. 或从官网下载并配置PATH")
            else:
                print("   1. 使用包管理器: sudo apt install ffmpeg")
                print("   2. 或从官网下载并配置PATH")
        
        return False

    def check_all_dependencies(self) -> Dict[str, Any]:
        """检查所有依赖"""
        print("🔍 检查所有依赖...")
        
        results = {
            'core': {'checked': [], 'missing': [], 'failed': []},
            'optional': {'checked': [], 'missing': [], 'failed': []},
            'dev': {'checked': [], 'missing': [], 'failed': []},
            'system': {'checked': [], 'missing': [], 'failed': []}
        }
        
        for name, dep in self.dependencies.items():
            dep_type = dep.dependency_type.value
            if dep_type not in results:
                dep_type = 'optional'
            
            is_available, message = self.check_dependency(name)
            
            if is_available:
                results[dep_type]['checked'].append({
                    'name': name,
                    'message': message,
                    'version': getattr(dep, 'version', '')
                })
            else:
                if "检查失败" in message:
                    results[dep_type]['failed'].append({
                        'name': name,
                        'message': message,
                        'required': dep.required
                    })
                else:
                    results[dep_type]['missing'].append({
                        'name': name,
                        'message': message,
                        'required': dep.required
                    })
        
        self._print_dependency_report(results)
        return results

    def _print_dependency_report(self, results: Dict[str, Any]):
        """打印依赖检查报告"""
        print("\n" + "="*60)
        print("📋 依赖检查报告")
        print("="*60)
        
        for category, data in results.items():
            print(f"\n🔍 {category.upper()} 依赖:")
            
            if data['checked']:
                print("  ✅ 已安装:")
                for item in data['checked']:
                    print(f"    • {item['name']} - {item['message']}")
            
            if data['missing']:
                print("  ❌ 缺失:")
                for item in data['missing']:
                    required = "必需" if item['required'] else "可选"
                    print(f"    • {item['name']} ({required}) - {item['message']}")
            
            if data['failed']:
                print("  ⚠️ 检查失败:")
                for item in data['failed']:
                    print(f"    • {item['name']} - {item['message']}")

    def install_missing_dependencies(self, include_optional: bool = False, include_dev: bool = False) -> bool:
        """安装缺失的依赖"""
        print("🔧 安装缺失的依赖...")
        
        results = self.check_all_dependencies()
        success_count = 0
        total_count = 0
        
        # 安装核心依赖
        for item in results['core']['missing']:
            total_count += 1
            if self.install_dependency(item['name']):
                success_count += 1
        
        # 可选依赖
        if include_optional:
            for item in results['optional']['missing']:
                total_count += 1
                if self.install_dependency(item['name']):
                    success_count += 1
        
        # 开发依赖
        if include_dev:
            for item in results['dev']['missing']:
                total_count += 1
                if self.install_dependency(item['name']):
                    success_count += 1
        
        print(f"\n🎯 安装结果: {success_count}/{total_count} 成功")
        return success_count == total_count

    def create_dependency_config(self, output_file: str = "dependency_config.json"):
        """创建依赖配置文件"""
        config_data = {
            'version': '1.0.0',
            'platform': self.current_platform.value,
            'dependencies': []
        }
        
        for dep in self.dependencies.values():
            dep_dict = asdict(dep)
            dep_dict['dependency_type'] = dep.dependency_type.value
            dep_dict['platforms'] = [p.value for p in dep.platforms]
            config_data['dependencies'].append(dep_dict)
        
        output_path = self.project_root / output_file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, indent=2, ensure_ascii=False)
        
        print(f"📝 依赖配置已保存: {output_path}")

    def create_distribution_package(self, output_dir: str = "dist"):
        """创建分发包"""
        print("📦 创建分发包...")
        
        dist_dir = self.project_root / output_dir
        dist_dir.mkdir(exist_ok=True)
        
        # 创建包信息
        package_info = {
            'name': 'Mimi定制版',
            'version': '1.0.0',
            'platform': self.current_platform.value,
            'created_at': str(Path.cwd()),
            'python_version': sys.version,
            'dependencies': {}
        }
        
        # 收集依赖信息
        for name, dep in self.dependencies.items():
            is_available, message = self.check_dependency(name)
            package_info['dependencies'][name] = {
                'available': is_available,
                'type': dep.dependency_type.value,
                'version': dep.version,
                'required': dep.required,
                'message': message
            }
        
        # 保存包信息
        package_info_file = dist_dir / "package_info.json"
        with open(package_info_file, 'w', encoding='utf-8') as f:
            json.dump(package_info, f, indent=2, ensure_ascii=False)
        
        # 创建安装脚本
        self._create_install_script(dist_dir)
        
        # 创建requirements.txt
        self._create_requirements_file(dist_dir)
        
        print(f"✅ 分发包创建完成: {dist_dir}")
        return dist_dir

    def _create_install_script(self, dist_dir: Path):
        """创建安装脚本"""
        # Windows批处理脚本
        if self.current_platform == Platform.WINDOWS:
            install_script = dist_dir / "install_dependencies.bat"
            with open(install_script, 'w', encoding='utf-8') as f:
                f.write("@echo off\n")
                f.write("echo Installing Mimi dependencies...\n")
                f.write("python dependency_manager.py --install\n")
                f.write("pause\n")
        
        # Unix shell脚本
        else:
            install_script = dist_dir / "install_dependencies.sh"
            with open(install_script, 'w', encoding='utf-8') as f:
                f.write("#!/bin/bash\n")
                f.write("echo 'Installing Mimi dependencies...'\n")
                f.write("python3 dependency_manager.py --install\n")
            
            # 设置执行权限
            install_script.chmod(0o755)

    def _create_requirements_file(self, dist_dir: Path):
        """创建requirements.txt文件"""
        requirements_file = dist_dir / "requirements.txt"
        
        with open(requirements_file, 'w', encoding='utf-8') as f:
            for dep in self.dependencies.values():
                if dep.dependency_type == DependencyType.CORE:
                    if dep.pip_name:
                        line = dep.pip_name
                        if dep.version:
                            line += dep.version
                        f.write(line + '\n')

    def get_installation_summary(self) -> Dict[str, Any]:
        """获取安装总结"""
        return {
            'platform': self.current_platform.value,
            'total_dependencies': len(self.dependencies),
            'installed_packages': list(self.installed_packages),
            'failed_installations': list(self.failed_installations),
            'core_deps': len([d for d in self.dependencies.values() if d.dependency_type == DependencyType.CORE]),
            'optional_deps': len([d for d in self.dependencies.values() if d.dependency_type == DependencyType.OPTIONAL]),
        }


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Mimi定制版依赖管理器")
    parser.add_argument("--check", action="store_true", help="检查所有依赖")
    parser.add_argument("--install", action="store_true", help="安装缺失的核心依赖")
    parser.add_argument("--install-all", action="store_true", help="安装所有依赖（包括可选）")
    parser.add_argument("--install-dev", action="store_true", help="安装开发依赖")
    parser.add_argument("--create-config", action="store_true", help="创建依赖配置文件")
    parser.add_argument("--create-dist", action="store_true", help="创建分发包")
    parser.add_argument("--summary", action="store_true", help="显示安装总结")
    
    args = parser.parse_args()
    
    # 初始化依赖管理器
    dm = DependencyManager()
    
    if args.check:
        dm.check_all_dependencies()
    
    elif args.install:
        dm.install_missing_dependencies()
    
    elif args.install_all:
        dm.install_missing_dependencies(include_optional=True)
    
    elif args.install_dev:
        dm.install_missing_dependencies(include_optional=True, include_dev=True)
    
    elif args.create_config:
        dm.create_dependency_config()
    
    elif args.create_dist:
        dm.create_distribution_package()
    
    elif args.summary:
        summary = dm.get_installation_summary()
        print("\n📊 安装总结:")
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    
    else:
        # 默认执行检查
        print("🚀 Mimi定制版依赖管理器")
        print("使用 --help 查看可用选项")
        dm.check_all_dependencies()


if __name__ == "__main__":
    main() 