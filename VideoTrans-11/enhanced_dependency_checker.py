#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
增强的依赖检查模块
只在程序启动时检查一次，避免重复检查
"""

import os
import sys
import platform
import subprocess
import threading
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

class DependencyChecker:
    """依赖检查器 - 单例模式"""
    _instance = None
    _initialized = False
    _check_results = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DependencyChecker, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._initialized = True
            self._check_results = {}
            self._check_lock = threading.Lock()
            self._check_completed = False
    
    def check_all_dependencies(self) -> Dict[str, bool]:
        """检查所有依赖，只在第一次调用时执行"""
        with self._check_lock:
            if self._check_completed:
                return self._check_results
            
            print("[SEARCH] 开始检查系统依赖...")
            
            # 检查系统信息
            self._check_results['system_info'] = self._check_system_info()
            
            # 检查Python环境
            self._check_results['python_environment'] = self._check_python_environment()
            
            # 检查核心依赖
            self._check_results['core_dependencies'] = self._check_core_dependencies()
            
            # 检查可选依赖
            self._check_results['optional_dependencies'] = self._check_optional_dependencies()
            
            # 检查外部工具
            self._check_results['external_tools'] = self._check_external_tools()
            
            # 检查模型文件
            self._check_results['model_files'] = self._check_model_files()
            
            self._check_completed = True
            self._print_summary()
            
            return self._check_results
    
    def _check_system_info(self) -> bool:
        """检查系统信息"""
        try:
            system = platform.system()
            python_version = sys.version_info
            cpu_count = os.cpu_count()
            
            print(f"[OK] 系统: {system}")
            print(f"[OK] Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
            print(f"[OK] CPU核心数: {cpu_count}")
            
            # 检查内存
            try:
                import psutil
                memory = psutil.virtual_memory()
                memory_gb = memory.total // (1024**3)
                print(f"[OK] 内存: {memory_gb}GB")
                
                if memory_gb < 4:
                    print("[WARN] 内存不足，建议至少4GB")
                    return False
            except ImportError:
                print("[WARN] 无法检查内存信息")
            
            return True
        except Exception as e:
            print(f"[ERROR] 系统信息检查失败: {e}")
            return False
    
    def _check_python_environment(self) -> bool:
        """检查Python环境"""
        try:
            # 检查Python版本
            if sys.version_info < (3, 8):
                print("[ERROR] Python版本过低，需要3.8或更高版本")
                return False
            
            # 检查工作目录
            work_dir = os.getcwd()
            print(f"[OK] 工作目录: {work_dir}")
            
            # 检查环境变量
            required_env_vars = [
                'PYTHONHTTPSVERIFY',
                'PYTHONWARNINGS',
                'KMP_DUPLICATE_LIB_OK'
            ]
            
            for var in required_env_vars:
                if var in os.environ:
                    print(f"[OK] 环境变量 {var}: {os.environ[var]}")
                else:
                    print(f"[WARN] 环境变量 {var} 未设置")
            
            return True
        except Exception as e:
            print(f"[ERROR] Python环境检查失败: {e}")
            return False
    
    def _check_core_dependencies(self) -> bool:
        """检查核心依赖"""
        core_packages = [
            'torch',
            'numpy',
            'requests',
            'urllib3',
            'PySide6',
            'edge_tts'
        ]
        
        missing_packages = []
        
        for package in core_packages:
            try:
                __import__(package)
                print(f"[OK] {package} 已安装")
            except ImportError:
                print(f"[ERROR] {package} 未安装")
                missing_packages.append(package)
        
        if missing_packages:
            print(f"[WARN] 缺少核心包: {', '.join(missing_packages)}")
            return False
        
        return True
    
    def _check_optional_dependencies(self) -> bool:
        """检查可选依赖"""
        optional_packages = [
            'whisper',
            'psutil',
            'pydub',
            'librosa'
        ]
        
        available_packages = []
        missing_packages = []
        
        for package in optional_packages:
            try:
                __import__(package)
                print(f"[OK] {package} 已安装")
                available_packages.append(package)
            except ImportError:
                print(f"[WARN] {package} 未安装 (可选)")
                missing_packages.append(package)
        
        if available_packages:
            print(f"[OK] 可选包可用: {', '.join(available_packages)}")
            return True
        else:
            print("[WARN] 没有可选包可用")
            return False
    
    def _check_external_tools(self) -> bool:
        """检查外部工具"""
        tools_status = {}
        
        # 检查ffmpeg
        try:
            result = subprocess.run(['ffmpeg', '-version'], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                print("[OK] ffmpeg 可用")
                tools_status['ffmpeg'] = True
            else:
                print("[ERROR] ffmpeg 不可用")
                tools_status['ffmpeg'] = False
        except FileNotFoundError:
            print("[ERROR] ffmpeg 未安装")
            tools_status['ffmpeg'] = False
        except Exception as e:
            print(f"[ERROR] ffmpeg 检查失败: {e}")
            tools_status['ffmpeg'] = False
        
        # 检查git (可选)
        try:
            result = subprocess.run(['git', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("[OK] git 可用")
                tools_status['git'] = True
            else:
                print("[WARN] git 不可用 (可选)")
                tools_status['git'] = False
        except FileNotFoundError:
            print("[WARN] git 未安装 (可选)")
            tools_status['git'] = False
        
        return tools_status.get('ffmpeg', False)
    
    def _check_model_files(self) -> bool:
        """检查模型文件"""
        models_dir = Path("models")
        if not models_dir.exists():
            print("[WARN] models目录不存在")
            return False
        
        # 检查常见的模型文件
        model_files = [
            "tiny.pt",
            "base.pt", 
            "small.pt",
            "medium.pt",
            "large.pt",
            "large-v3.pt"
        ]
        
        available_models = []
        for model_file in model_files:
            model_path = models_dir / model_file
            if model_path.exists():
                size_mb = model_path.stat().st_size // (1024 * 1024)
                print(f"[OK] {model_file} ({size_mb}MB)")
                available_models.append(model_file)
            else:
                print(f"[WARN] {model_file} 未找到")
        
        if available_models:
            print(f"[OK] 可用模型: {', '.join(available_models)}")
            return True
        else:
            print("[WARN] 没有找到任何模型文件")
            return False
    
    def _print_summary(self):
        """打印检查总结"""
        print("\n" + "=" * 50)
        print("[STATS] 依赖检查总结:")
        
        all_passed = True
        for category, result in self._check_results.items():
            status = "[OK] 通过" if result else "[ERROR] 失败"
            print(f"  {category}: {status}")
            if not result:
                all_passed = False
        
        print("=" * 50)
        if all_passed:
            print("[SUCCESS] 所有依赖检查通过！")
        else:
            print("[WARN] 部分依赖检查失败，可能影响功能")
    
    def get_check_result(self, category: str) -> bool:
        """获取特定类别的检查结果"""
        return self._check_results.get(category, False)
    
    def is_all_ready(self) -> bool:
        """检查是否所有必要依赖都可用"""
        if not self._check_completed:
            self.check_all_dependencies()
        
        # 核心依赖必须可用
        core_ready = self._check_results.get('core_dependencies', False)
        tools_ready = self._check_results.get('external_tools', False)
        
        return core_ready and tools_ready
    
    def get_missing_dependencies(self) -> List[str]:
        """获取缺失的依赖列表"""
        missing = []
        
        if not self._check_results.get('core_dependencies', False):
            missing.append("核心Python包")
        
        if not self._check_results.get('external_tools', False):
            missing.append("ffmpeg")
        
        if not self._check_results.get('model_files', False):
            missing.append("模型文件")
        
        return missing

# 全局依赖检查器实例
dependency_checker = DependencyChecker()

def check_dependencies_once() -> bool:
    """一次性检查所有依赖"""
    return dependency_checker.check_all_dependencies()

def is_system_ready() -> bool:
    """检查系统是否准备就绪"""
    return dependency_checker.is_all_ready()

def get_missing_deps() -> List[str]:
    """获取缺失的依赖"""
    return dependency_checker.get_missing_dependencies()

if __name__ == "__main__":
    # 测试依赖检查
    print("🧪 测试依赖检查模块...")
    check_dependencies_once()
    
    if is_system_ready():
        print("[OK] 系统准备就绪")
    else:
        missing = get_missing_deps()
        print(f"[ERROR] 系统未准备就绪，缺失: {', '.join(missing)}") 