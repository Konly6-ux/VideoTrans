#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的CUDA检测器
集成到主程序中，自动检测和配置CUDA环境
"""

import os
import platform
import subprocess
import json
import time
from pathlib import Path

class SimpleCUDADetector:
    def __init__(self):
        self.system = platform.system()
        self.is_windows = self.system == "Windows"
        self.cuda_available = False
        self.gpu_info = None
        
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
    
    def detect_cuda(self):
        """检测CUDA环境"""
        # 检查环境变量
        cuda_home = os.environ.get('CUDA_HOME') or os.environ.get('CUDA_PATH')
        if cuda_home:
            self.cuda_available = True
            return True
        
        # 检查常见CUDA安装路径
        cuda_paths = [
            "C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA",
            "C:\\CUDA",
            "/usr/local/cuda",
            "/opt/cuda"
        ]
        
        for cuda_path in cuda_paths:
            if os.path.exists(cuda_path):
                self.cuda_available = True
                return True
        
        # 检查Python CUDA包
        try:
            import torch
            if torch.cuda.is_available():
                self.cuda_available = True
                return True
        except ImportError:
            pass
        
        return False
    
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
        has_cuda = self.detect_cuda()
        if has_cuda:
            print("[OK] CUDA环境已就绪")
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
    detector = SimpleCUDADetector()
    return detector.run()

if __name__ == "__main__":
    detect_cuda_environment() 