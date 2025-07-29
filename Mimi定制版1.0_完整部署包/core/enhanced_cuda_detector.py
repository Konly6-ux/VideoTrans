#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强的CUDA检测器
能够更准确地检测已安装的CUDA环境
"""

import os
import platform
import subprocess
import json
import time
import glob
from pathlib import Path

class EnhancedCUDADetector:
    def __init__(self):
        self.system = platform.system()
        self.is_windows = self.system == "Windows"
        self.cuda_available = False
        self.gpu_info = None
        self.cuda_info = None
        
    def detect_gpu(self):
        """检测GPU信息"""
        try:
            # 使用nvidia-smi检测GPU
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0 and result.stdout.strip():
                gpu_lines = result.stdout.strip().split('\n')
                gpu_info = []
                
                for line in gpu_lines:
                    if line.strip():
                        parts = line.split(',')
                        if len(parts) >= 3:
                            gpu_info.append({
                                'name': parts[0].strip(),
                                'memory': parts[1].strip(),
                                'driver': parts[2].strip()
                            })
                
                if gpu_info:
                    self.gpu_info = gpu_info
                    return True
                    
            return False
            
        except (FileNotFoundError, subprocess.TimeoutExpired, Exception):
            return False
    
    def detect_cuda_installation(self):
        """检测CUDA安装"""
        cuda_info = {}
        
        # 检查环境变量
        cuda_home = os.environ.get('CUDA_HOME') or os.environ.get('CUDA_PATH')
        if cuda_home:
            cuda_info['env_var'] = cuda_home
            self.cuda_available = True
        
        # 检查Windows下的CUDA安装路径
        if self.is_windows:
            cuda_paths = [
                "C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA",
                "C:\\CUDA",
                "C:\\Program Files (x86)\\NVIDIA GPU Computing Toolkit\\CUDA"
            ]
            
            for base_path in cuda_paths:
                if os.path.exists(base_path):
                    # 查找CUDA版本目录
                    cuda_versions = glob.glob(os.path.join(base_path, "v*"))
                    if cuda_versions:
                        # 获取最新版本
                        latest_version = max(cuda_versions, key=lambda x: os.path.basename(x))
                        cuda_info['install_path'] = latest_version
                        cuda_info['version'] = os.path.basename(latest_version)
                        self.cuda_available = True
                        break
        
        # 检查Linux下的CUDA安装路径
        else:
            cuda_paths = ["/usr/local/cuda", "/opt/cuda"]
            for cuda_path in cuda_paths:
                if os.path.exists(cuda_path):
                    cuda_info['install_path'] = cuda_path
                    self.cuda_available = True
                    break
        
        # 检查nvcc编译器
        try:
            result = subprocess.run(["nvcc", "--version"], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                cuda_info['nvcc_available'] = True
                # 解析版本信息
                for line in result.stdout.split('\n'):
                    if 'release' in line.lower():
                        cuda_info['nvcc_version'] = line.strip()
                        break
        except (FileNotFoundError, subprocess.TimeoutExpired):
            cuda_info['nvcc_available'] = False
        
        # 检查PyTorch CUDA支持
        try:
            import torch
            if torch.cuda.is_available():
                cuda_info['pytorch_cuda'] = True
                cuda_info['pytorch_cuda_version'] = torch.version.cuda
                cuda_info['gpu_count'] = torch.cuda.device_count()
                if torch.cuda.device_count() > 0:
                    cuda_info['gpu_name'] = torch.cuda.get_device_name(0)
                self.cuda_available = True
            else:
                cuda_info['pytorch_cuda'] = False
        except ImportError:
            cuda_info['pytorch_cuda'] = False
        
        # 检查CUDA运行时库
        try:
            import ctypes
            if self.is_windows:
                cuda_lib = ctypes.windll.LoadLibrary("cudart64_*.dll")
                cuda_info['cuda_runtime'] = True
            else:
                cuda_lib = ctypes.CDLL("libcudart.so")
                cuda_info['cuda_runtime'] = True
        except:
            cuda_info['cuda_runtime'] = False
        
        self.cuda_info = cuda_info
        return self.cuda_available
    
    def get_cuda_download_info(self):
        """获取CUDA下载信息"""
        if not self.is_windows:
            return None
        
        # 根据GPU驱动版本选择合适的CUDA版本
        if self.gpu_info:
            driver_version = self.gpu_info[0]['driver']
            try:
                driver_major = int(driver_version.split('.')[0])
                if driver_major >= 525:
                    return {
                        "version": "11.8",
                        "url": "https://developer.download.nvidia.com/compute/cuda/11.8.0/local_installers/cuda_11.8.0_522.06_windows.exe",
                        "size": "2.8GB",
                        "description": "CUDA 11.8 (推荐)"
                    }
                elif driver_major >= 520:
                    return {
                        "version": "11.7",
                        "url": "https://developer.download.nvidia.com/compute/cuda/11.7.0/local_installers/cuda_11.7.0_516.01_windows.exe",
                        "size": "2.7GB",
                        "description": "CUDA 11.7"
                    }
                else:
                    return {
                        "version": "11.6",
                        "url": "https://developer.download.nvidia.com/compute/cuda/11.6.0/local_installers/cuda_11.6.0_511.23_windows.exe",
                        "size": "2.6GB",
                        "description": "CUDA 11.6"
                    }
            except:
                pass
        
        # 默认使用CUDA 11.8
        return {
            "version": "11.8",
            "url": "https://developer.download.nvidia.com/compute/cuda/11.8.0/local_installers/cuda_11.8.0_522.06_windows.exe",
            "size": "2.8GB",
            "description": "CUDA 11.8 (推荐)"
        }
    
    def create_cuda_config(self):
        """创建CUDA配置"""
        config = {
            "cuda_available": self.cuda_available,
            "gpu_info": self.gpu_info,
            "cuda_info": self.cuda_info,
            "system": self.system,
            "timestamp": time.time()
        }
        
        config_file = Path("cuda_config.json")
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        return config
    
    def run(self):
        """运行CUDA检测"""
        print("[SEARCH] 正在检测CUDA环境...")
        
        # 检测GPU
        has_gpu = self.detect_gpu()
        if has_gpu and self.gpu_info:
            print(f"[OK] 检测到 {len(self.gpu_info)} 个NVIDIA GPU")
            for i, gpu in enumerate(self.gpu_info):
                print(f"   GPU {i+1}: {gpu['name']} ({gpu['memory']}MB, 驱动: {gpu['driver']})")
        else:
            print("[ERROR] 未检测到NVIDIA GPU")
        
        # 检测CUDA
        has_cuda = self.detect_cuda_installation()
        
        if has_cuda:
            print("[OK] CUDA环境已就绪")
            if self.cuda_info:
                if 'version' in self.cuda_info:
                    print(f"   [PACKAGE] CUDA版本: {self.cuda_info['version']}")
                if 'pytorch_cuda' in self.cuda_info and self.cuda_info['pytorch_cuda']:
                    print(f"   [HOT] PyTorch CUDA: 可用")
                    if 'gpu_count' in self.cuda_info:
                        print(f"   🎮 GPU数量: {self.cuda_info['gpu_count']}")
                    if 'gpu_name' in self.cuda_info:
                        print(f"   [AIM] GPU名称: {self.cuda_info['gpu_name']}")
                if 'nvcc_available' in self.cuda_info and self.cuda_info['nvcc_available']:
                    print(f"   [TOOLS]  NVCC编译器: 可用")
        else:
            print("[ERROR] 未检测到CUDA环境")
        
        # 创建配置
        config = self.create_cuda_config()
        
        # 如果有GPU但没有CUDA，提供下载建议
        if has_gpu and not has_cuda and self.is_windows:
            download_info = self.get_cuda_download_info()
            if download_info:
                print(f"\n[TIP] 建议安装: {download_info['description']}")
                print(f"💾 下载大小: {download_info['size']}")
                print(f"🔗 下载地址: {download_info['url']}")
                print("[TIP] 安装完成后重启程序以应用CUDA环境")
        
        return config

def detect_cuda_environment():
    """检测CUDA环境的便捷函数"""
    detector = EnhancedCUDADetector()
    return detector.run()

if __name__ == "__main__":
    detect_cuda_environment() 