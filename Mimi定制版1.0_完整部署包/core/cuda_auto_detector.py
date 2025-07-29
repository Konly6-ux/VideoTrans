#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUDA智能检测和自动下载系统
解决Windows系统上CUDA下载失败的问题
"""

import os
import sys
import platform
import subprocess
import requests
import zipfile
import shutil
import json
import time
from pathlib import Path
from urllib.parse import urlparse

class CUDAAutoDetector:
    def __init__(self):
        self.system = platform.system()
        self.is_windows = self.system == "Windows"
        self.cuda_available = False
        self.cuda_version = None
        self.gpu_info = None
        self.download_path = Path("cuda_downloads")
        self.cuda_install_path = Path("cuda")
        
    def detect_gpu(self):
        """检测GPU信息"""
        print("[SEARCH] 正在检测GPU信息...")
        
        try:
            if self.is_windows:
                # Windows系统使用nvidia-smi
                result = subprocess.run(
                    ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
                    capture_output=True,
                    text=True,
                    timeout=10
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
                        print(f"[OK] 检测到 {len(gpu_info)} 个NVIDIA GPU:")
                        for i, gpu in enumerate(gpu_info):
                            print(f"   GPU {i+1}: {gpu['name']} ({gpu['memory']}MB, 驱动: {gpu['driver']})")
                        return True
                    else:
                        print("[ERROR] 未检测到NVIDIA GPU")
                        return False
                else:
                    print("[ERROR] nvidia-smi命令执行失败")
                    return False
            else:
                # Linux/macOS系统
                result = subprocess.run(
                    ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0 and result.stdout.strip():
                    # 处理Linux输出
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
                        print(f"[OK] 检测到 {len(gpu_info)} 个NVIDIA GPU:")
                        for i, gpu in enumerate(gpu_info):
                            print(f"   GPU {i+1}: {gpu['name']} ({gpu['memory']}MB, 驱动: {gpu['driver']})")
                        return True
                    else:
                        print("[ERROR] 未检测到NVIDIA GPU")
                        return False
                else:
                    print("[ERROR] nvidia-smi命令执行失败")
                    return False
                    
        except FileNotFoundError:
            print("[ERROR] nvidia-smi未安装，无法检测GPU")
            return False
        except subprocess.TimeoutExpired:
            print("[ERROR] GPU检测超时")
            return False
        except Exception as e:
            print(f"[ERROR] GPU检测失败: {e}")
            return False
    
    def detect_cuda(self):
        """检测CUDA环境"""
        print("[SEARCH] 正在检测CUDA环境...")
        
        # 检查环境变量
        cuda_home = os.environ.get('CUDA_HOME') or os.environ.get('CUDA_PATH')
        if cuda_home:
            print(f"[OK] 检测到CUDA环境变量: {cuda_home}")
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
                print(f"[OK] 检测到CUDA安装: {cuda_path}")
                self.cuda_available = True
                return True
        
        # 检查Python CUDA包
        try:
            import torch
            if torch.cuda.is_available():
                print("[OK] 检测到PyTorch CUDA支持")
                self.cuda_available = True
                return True
        except ImportError:
            pass
        
        print("[ERROR] 未检测到CUDA环境")
        return False
    
    def get_cuda_download_url(self):
        """获取CUDA下载URL"""
        if not self.is_windows:
            print("[WARN] 非Windows系统，跳过CUDA下载")
            return None
        
        # CUDA下载URL配置
        cuda_urls = {
            "11.8": {
                "url": "https://developer.download.nvidia.com/compute/cuda/11.8.0/local_installers/cuda_11.8.0_522.06_windows.exe",
                "size": "2.8GB",
                "description": "CUDA 11.8 (推荐)"
            },
            "11.7": {
                "url": "https://developer.download.nvidia.com/compute/cuda/11.7.0/local_installers/cuda_11.7.0_516.01_windows.exe",
                "size": "2.7GB",
                "description": "CUDA 11.7"
            },
            "11.6": {
                "url": "https://developer.download.nvidia.com/compute/cuda/11.6.0/local_installers/cuda_11.6.0_511.23_windows.exe",
                "size": "2.6GB",
                "description": "CUDA 11.6"
            }
        }
        
        # 根据GPU驱动版本选择合适的CUDA版本
        if self.gpu_info:
            driver_version = self.gpu_info[0]['driver']
            try:
                driver_major = int(driver_version.split('.')[0])
                if driver_major >= 525:
                    return "11.8", cuda_urls["11.8"]
                elif driver_major >= 520:
                    return "11.7", cuda_urls["11.7"]
                else:
                    return "11.6", cuda_urls["11.6"]
            except:
                pass
        
        # 默认使用CUDA 11.8
        return "11.8", cuda_urls["11.8"]
    
    def download_cuda(self, version, url_info):
        """下载CUDA安装包"""
        print(f"[DOWNLOAD] 开始下载CUDA {version}...")
        print(f"📋 描述: {url_info['description']}")
        print(f"💾 大小: {url_info['size']}")
        print(f"🔗 URL: {url_info['url']}")
        
        # 创建下载目录
        self.download_path.mkdir(exist_ok=True)
        
        # 下载文件名
        filename = f"cuda_{version}_windows.exe"
        filepath = self.download_path / filename
        
        try:
            # 检查是否已存在
            if filepath.exists():
                print(f"[OK] 发现已存在的安装包: {filepath}")
                return str(filepath)
            
            # 开始下载
            print("⏳ 正在下载，请稍候...")
            
            # 使用requests下载
            response = requests.get(url_info['url'], stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)
                        
                        # 显示下载进度
                        if total_size > 0:
                            progress = (downloaded_size / total_size) * 100
                            print(f"\r[DOWNLOAD] 下载进度: {progress:.1f}% ({downloaded_size}/{total_size} bytes)", end='')
            
            print(f"\n[OK] 下载完成: {filepath}")
            return str(filepath)
            
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] 下载失败: {e}")
            return None
        except Exception as e:
            print(f"[ERROR] 下载过程中出错: {e}")
            return None
    
    def install_cuda(self, installer_path):
        """安装CUDA"""
        print(f"[CONFIG] 开始安装CUDA...")
        print(f"📁 安装包: {installer_path}")
        
        try:
            # 检查安装包是否存在
            if not os.path.exists(installer_path):
                print("[ERROR] 安装包不存在")
                return False
            
            # 运行安装程序
            print("⏳ 正在启动安装程序...")
            print("[TIP] 请按照安装向导完成CUDA安装")
            print("[TIP] 建议选择自定义安装，只安装CUDA Toolkit")
            
            # 使用subprocess启动安装程序
            subprocess.Popen([installer_path], shell=True)
            
            print("[OK] 安装程序已启动")
            print("[TIP] 安装完成后，请重启程序以应用CUDA环境")
            
            return True
            
        except Exception as e:
            print(f"[ERROR] 启动安装程序失败: {e}")
            return False
    
    def create_cuda_environment(self):
        """创建CUDA环境配置"""
        print("[CONFIG] 创建CUDA环境配置...")
        
        # 创建环境配置文件
        env_config = {
            "cuda_available": self.cuda_available,
            "cuda_version": self.cuda_version,
            "gpu_info": self.gpu_info,
            "system": self.system,
            "timestamp": time.time()
        }
        
        config_file = Path("cuda_config.json")
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(env_config, f, indent=2, ensure_ascii=False)
        
        print(f"[OK] CUDA配置已保存: {config_file}")
    
    def setup_pytorch_cuda(self):
        """设置PyTorch CUDA支持"""
        print("[CONFIG] 设置PyTorch CUDA支持...")
        
        try:
            import torch
            if torch.cuda.is_available():
                print(f"[OK] PyTorch CUDA可用")
                print(f"[STATS] CUDA设备数量: {torch.cuda.device_count()}")
                for i in range(torch.cuda.device_count()):
                    print(f"   GPU {i}: {torch.cuda.get_device_name(i)}")
                return True
            else:
                print("[ERROR] PyTorch CUDA不可用")
                return False
        except ImportError:
            print("[ERROR] PyTorch未安装")
            return False
        except Exception as e:
            print(f"[ERROR] PyTorch CUDA检测失败: {e}")
            return False
    
    def run(self):
        """运行CUDA检测和安装流程"""
        print("[START] CUDA智能检测和自动下载系统")
        print("=" * 50)
        
        # 1. 检测GPU
        has_gpu = self.detect_gpu()
        
        # 2. 检测CUDA环境
        has_cuda = self.detect_cuda()
        
        # 3. 如果已有CUDA，直接返回
        if has_cuda:
            print("[OK] CUDA环境已就绪")
            self.create_cuda_environment()
            return True
        
        # 4. 如果没有GPU，跳过CUDA安装
        if not has_gpu:
            print("[WARN] 未检测到NVIDIA GPU，跳过CUDA安装")
            self.create_cuda_environment()
            return False
        
        # 5. 如果有GPU但没有CUDA，询问是否下载
        if has_gpu and not has_cuda:
            print("[TIP] 检测到NVIDIA GPU，但未安装CUDA")
            
            # 获取下载信息
            download_result = self.get_cuda_download_url()
            if download_result is None:
                print("[ERROR] 无法获取CUDA下载信息")
                self.create_cuda_environment()
                return False
            
            version, url_info = download_result
            
            print(f"\n📋 建议安装: {url_info['description']}")
            print(f"💾 下载大小: {url_info['size']}")
            print(f"⏱️ 预计下载时间: 10-30分钟（取决于网络速度）")
            
            # 询问用户是否下载
            while True:
                choice = input("\n❓ 是否下载并安装CUDA？(y/n): ").lower().strip()
                if choice in ['y', 'yes', '是']:
                    break
                elif choice in ['n', 'no', '否']:
                    print("[OK] 跳过CUDA安装，程序将继续运行")
                    self.create_cuda_environment()
                    return False
                else:
                    print("请输入 y 或 n")
            
            # 开始下载
            installer_path = self.download_cuda(version, url_info)
            if installer_path:
                # 启动安装
                self.install_cuda(installer_path)
                self.cuda_version = version
                self.create_cuda_environment()
                return True
            else:
                print("[ERROR] CUDA下载失败")
                self.create_cuda_environment()
                return False
        
        return False

def main():
    """主函数"""
    detector = CUDAAutoDetector()
    success = detector.run()
    
    print("\n" + "=" * 50)
    if success:
        print("[OK] CUDA环境配置完成")
    else:
        print("[WARN] CUDA环境配置未完成，程序将继续运行")
    
    print("[TIP] 提示:")
    print("   - 如果下载了CUDA，请完成安装后重启程序")
    print("   - 如果跳过CUDA安装，程序将使用CPU模式运行")
    print("   - 可以在程序设置中手动配置CUDA路径")

if __name__ == "__main__":
    main() 