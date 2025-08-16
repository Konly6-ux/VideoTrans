#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUDA自动下载和安装脚本
解决Windows系统上CUDA下载失败的问题
"""

import os
import sys
import platform
import subprocess
import requests
import time
import json
from pathlib import Path
from urllib.parse import urlparse

class CUDAAutoInstaller:
    def __init__(self):
        self.system = platform.system()
        self.is_windows = self.system == "Windows"
        self.download_path = Path("cuda_downloads")
        self.config_file = Path("cuda_install_config.json")
        
    def load_config(self):
        """加载配置"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {}
    
    def save_config(self, config):
        """保存配置"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
    
    def detect_gpu_and_cuda(self):
        """检测GPU和CUDA环境"""
        print("[SEARCH] 正在检测GPU和CUDA环境...")
        
        # 检测GPU
        try:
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
                    print(f"[OK] 检测到 {len(gpu_info)} 个NVIDIA GPU:")
                    for i, gpu in enumerate(gpu_info):
                        print(f"   GPU {i+1}: {gpu['name']} ({gpu['memory']}MB, 驱动: {gpu['driver']})")
                    
                    # 检测CUDA版本
                    cuda_result = subprocess.run(
                        ["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    
                    if cuda_result.returncode == 0:
                        driver_version = cuda_result.stdout.strip()
                        print(f"   CUDA驱动版本: {driver_version}")
                        
                        return {
                            'has_gpu': True,
                            'gpu_info': gpu_info,
                            'driver_version': driver_version
                        }
                
            print("[ERROR] 未检测到NVIDIA GPU")
            return {'has_gpu': False}
            
        except Exception as e:
            print(f"[ERROR] GPU检测失败: {e}")
            return {'has_gpu': False}
    
    def get_cuda_download_info(self, driver_version):
        """根据驱动版本获取CUDA下载信息"""
        if not self.is_windows:
            return None
        
        try:
            driver_major = int(driver_version.split('.')[0])
            
            # CUDA版本映射
            if driver_major >= 576:  # 新驱动
                return {
                    "version": "12.1",
                    "url": "https://developer.download.nvidia.com/compute/cuda/12.1.0/local_installers/cuda_12.1.0_531.14_windows.exe",
                    "size": "3.2GB",
                    "description": "CUDA 12.1 (最新版本)"
                }
            elif driver_major >= 525:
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
            # 默认使用CUDA 11.8
            return {
                "version": "11.8",
                "url": "https://developer.download.nvidia.com/compute/cuda/11.8.0/local_installers/cuda_11.8.0_522.06_windows.exe",
                "size": "2.8GB",
                "description": "CUDA 11.8 (推荐)"
            }
    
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
                file_size = filepath.stat().st_size
                if file_size > 1000000:  # 至少1MB
                    print(f"[OK] 发现已存在的安装包: {filepath}")
                    print(f"   文件大小: {file_size / (1024*1024):.1f}MB")
                    return str(filepath)
                else:
                    print(f"[WARN] 已存在的文件过小，重新下载")
                    filepath.unlink()
            
            # 开始下载
            print("⏳ 正在下载，请稍候...")
            print("[TIP] 下载时间取决于网络速度，请耐心等待")
            
            # 使用requests下载
            response = requests.get(url_info['url'], stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0
            start_time = time.time()
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)
                        
                        # 显示下载进度
                        if total_size > 0:
                            progress = (downloaded_size / total_size) * 100
                            elapsed = time.time() - start_time
                            if elapsed > 0:
                                speed = downloaded_size / (1024 * 1024 * elapsed)  # MB/s
                                eta = (total_size - downloaded_size) / (downloaded_size / elapsed) if downloaded_size > 0 else 0
                                print(f"\r[DOWNLOAD] 下载进度: {progress:.1f}% ({downloaded_size/(1024*1024):.1f}MB/{total_size/(1024*1024):.1f}MB) "
                                      f"速度: {speed:.1f}MB/s ETA: {eta/60:.1f}分钟", end='')
            
            print(f"\n[OK] 下载完成: {filepath}")
            print(f"   文件大小: {filepath.stat().st_size / (1024*1024):.1f}MB")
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
            
            # 检查文件大小
            file_size = os.path.getsize(installer_path)
            if file_size < 1000000:  # 小于1MB
                print("[ERROR] 安装包文件过小，可能下载不完整")
                return False
            
            print(f"[OK] 安装包验证通过 (大小: {file_size / (1024*1024):.1f}MB)")
            
            # 运行安装程序
            print("⏳ 正在启动安装程序...")
            print("[TIP] 请按照安装向导完成CUDA安装")
            print("[TIP] 建议选择自定义安装，只安装CUDA Toolkit")
            print("[TIP] 安装完成后，请重启程序以应用CUDA环境")
            
            # 使用subprocess启动安装程序
            subprocess.Popen([installer_path], shell=True)
            
            print("[OK] 安装程序已启动")
            print("[TIP] 安装完成后，请重启程序以应用CUDA环境")
            
            return True
            
        except Exception as e:
            print(f"[ERROR] 启动安装程序失败: {e}")
            return False
    
    def run(self):
        """运行CUDA自动安装流程"""
        print("[START] CUDA自动下载和安装系统")
        print("=" * 50)
        
        # 加载配置
        config = self.load_config()
        
        # 检测GPU和CUDA
        detection_result = self.detect_gpu_and_cuda()
        
        if not detection_result.get('has_gpu', False):
            print("[ERROR] 未检测到NVIDIA GPU，跳过CUDA安装")
            print("[TIP] 程序将使用CPU模式运行")
            return False
        
        # 检查是否已安装CUDA
        try:
            import torch
            if torch.cuda.is_available():
                print("[OK] 检测到PyTorch CUDA支持，无需安装")
                return True
        except ImportError:
            pass
        
        # 检查CUDA环境变量
        cuda_home = os.environ.get('CUDA_HOME') or os.environ.get('CUDA_PATH')
        if cuda_home:
            print(f"[OK] 检测到CUDA环境变量: {cuda_home}")
            return True
        
        # 检查CUDA安装路径
        cuda_paths = [
            "C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA",
            "C:\\CUDA"
        ]
        
        for cuda_path in cuda_paths:
            if os.path.exists(cuda_path):
                print(f"[OK] 检测到CUDA安装: {cuda_path}")
                return True
        
        # 如果有GPU但没有CUDA，询问是否下载
        print("[TIP] 检测到NVIDIA GPU，但未安装CUDA")
        
        # 获取下载信息
        driver_version = detection_result.get('driver_version', '576.80')
        download_info = self.get_cuda_download_info(driver_version)
        
        if not download_info:
            print("[ERROR] 无法获取CUDA下载信息")
            return False
        
        print(f"\n📋 建议安装: {download_info['description']}")
        print(f"💾 下载大小: {download_info['size']}")
        print(f"⏱️ 预计下载时间: 10-30分钟（取决于网络速度）")
        
        # 询问用户是否下载
        while True:
            choice = input("\n❓ 是否下载并安装CUDA？(y/n): ").lower().strip()
            if choice in ['y', 'yes', '是']:
                break
            elif choice in ['n', 'no', '否']:
                print("[OK] 跳过CUDA安装，程序将继续运行")
                return False
            else:
                print("请输入 y 或 n")
        
        # 开始下载
        installer_path = self.download_cuda(download_info['version'], download_info)
        if installer_path:
            # 启动安装
            success = self.install_cuda(installer_path)
            if success:
                # 保存配置
                config['last_install'] = {
                    'version': download_info['version'],
                    'timestamp': time.time(),
                    'installer_path': installer_path
                }
                self.save_config(config)
            
            return success
        else:
            print("[ERROR] CUDA下载失败")
            return False

def main():
    """主函数"""
    installer = CUDAAutoInstaller()
    success = installer.run()
    
    print("\n" + "=" * 50)
    if success:
        print("[OK] CUDA安装流程完成")
    else:
        print("[WARN] CUDA安装流程未完成，程序将继续运行")
    
    print("[TIP] 提示:")
    print("   - 如果下载了CUDA，请完成安装后重启程序")
    print("   - 如果跳过CUDA安装，程序将使用CPU模式运行")
    print("   - 可以在程序设置中手动配置CUDA路径")

if __name__ == "__main__":
    main() 