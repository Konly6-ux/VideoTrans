#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mimi定制版1.0 - GPU自动检测和CUDA一键安装系统
提供智能GPU检测、CUDA环境分析、一键安装和网络优化
"""

import sys
import os
import platform
import subprocess
import json
import time
import threading
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import requests
import zipfile
import tarfile
from dataclasses import dataclass
from enum import Enum

try:
    import psutil
except ImportError:
    psutil = None

try:
    import GPUtil
except ImportError:
    GPUtil = None

class GPUVendor(Enum):
    """GPU厂商"""
    NVIDIA = "NVIDIA"
    AMD = "AMD"
    INTEL = "Intel"
    UNKNOWN = "Unknown"

class CUDAStatus(Enum):
    """CUDA状态"""
    NOT_INSTALLED = "未安装"
    INSTALLED = "已安装"
    INCOMPATIBLE = "版本不兼容"
    DRIVER_ISSUE = "驱动问题"

@dataclass
class GPUInfo:
    """GPU信息"""
    vendor: GPUVendor
    name: str
    memory_total: int  # MB
    memory_used: int   # MB
    driver_version: str
    cuda_supported: bool
    compute_capability: Optional[str] = None
    temperature: Optional[int] = None
    utilization: Optional[int] = None

@dataclass
class CUDAInfo:
    """CUDA信息"""
    status: CUDAStatus
    version: Optional[str] = None
    runtime_version: Optional[str] = None
    driver_version: Optional[str] = None
    devices_count: int = 0
    recommended_version: Optional[str] = None

class GPUDetector:
    """GPU检测器"""
    
    def __init__(self):
        self.gpu_info_cache = None
        self.cuda_info_cache = None
        self.cache_timeout = 300  # 5分钟缓存
        self.last_detection_time = 0
    
    def detect_all_gpus(self) -> List[GPUInfo]:
        """检测所有GPU"""
        current_time = time.time()
        
        # 检查缓存
        if (self.gpu_info_cache and 
            current_time - self.last_detection_time < self.cache_timeout):
            return self.gpu_info_cache
        
        gpus = []
        
        # 检测NVIDIA GPU
        nvidia_gpus = self._detect_nvidia_gpus()
        gpus.extend(nvidia_gpus)
        
        # 检测AMD GPU
        amd_gpus = self._detect_amd_gpus()
        gpus.extend(amd_gpus)
        
        # 检测Intel GPU
        intel_gpus = self._detect_intel_gpus()
        gpus.extend(intel_gpus)
        
        # 如果没有检测到任何GPU，尝试通过其他方法
        if not gpus:
            gpus = self._detect_gpus_fallback()
        
        self.gpu_info_cache = gpus
        self.last_detection_time = current_time
        
        return gpus
    
    def _detect_nvidia_gpus(self) -> List[GPUInfo]:
        """检测NVIDIA GPU"""
        gpus = []
        
        try:
            # 使用nvidia-smi检测
            result = subprocess.run([
                'nvidia-smi', '--query-gpu=name,memory.total,memory.used,driver_version,temperature.gpu,utilization.gpu',
                '--format=csv,noheader,nounits'
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if line.strip():
                        parts = [p.strip() for p in line.split(',')]
                        if len(parts) >= 4:
                            try:
                                gpu = GPUInfo(
                                    vendor=GPUVendor.NVIDIA,
                                    name=parts[0],
                                    memory_total=int(parts[1]) if parts[1].isdigit() else 0,
                                    memory_used=int(parts[2]) if parts[2].isdigit() else 0,
                                    driver_version=parts[3],
                                    cuda_supported=True,
                                    temperature=int(parts[4]) if len(parts) > 4 and parts[4].isdigit() else None,
                                    utilization=int(parts[5]) if len(parts) > 5 and parts[5].isdigit() else None
                                )
                                
                                # 获取计算能力
                                compute_capability = self._get_nvidia_compute_capability(gpu.name)
                                gpu.compute_capability = compute_capability
                                
                                gpus.append(gpu)
                            except Exception as e:
                                print(f"解析NVIDIA GPU信息失败: {e}")
        
        except (subprocess.TimeoutExpired, FileNotFoundError):
            # nvidia-smi不可用，尝试其他方法
            pass
        
        # 尝试使用GPUtil库
        if not gpus and GPUtil:
            try:
                nvidia_gpus = GPUtil.getGPUs()
                for gpu in nvidia_gpus:
                    gpu_info = GPUInfo(
                        vendor=GPUVendor.NVIDIA,
                        name=gpu.name,
                        memory_total=int(gpu.memoryTotal),
                        memory_used=int(gpu.memoryUsed),
                        driver_version="Unknown",
                        cuda_supported=True,
                        temperature=int(gpu.temperature) if gpu.temperature else None,
                        utilization=int(gpu.load * 100) if gpu.load else None
                    )
                    gpus.append(gpu_info)
            except Exception as e:
                print(f"GPUtil检测失败: {e}")
        
        return gpus
    
    def _detect_amd_gpus(self) -> List[GPUInfo]:
        """检测AMD GPU"""
        gpus = []
        
        try:
            # 在Windows上使用wmic
            if platform.system() == "Windows":
                result = subprocess.run([
                    'wmic', 'path', 'win32_VideoController', 'get', 'name,AdapterRAM,DriverVersion'
                ], capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')[1:]  # 跳过标题行
                    for line in lines:
                        if line.strip() and 'AMD' in line.upper():
                            parts = line.strip().split()
                            if len(parts) >= 2:
                                gpu = GPUInfo(
                                    vendor=GPUVendor.AMD,
                                    name=' '.join(parts[:-2]) if len(parts) > 2 else parts[0],
                                    memory_total=int(parts[-2]) // (1024*1024) if parts[-2].isdigit() else 0,
                                    memory_used=0,
                                    driver_version=parts[-1] if len(parts) > 1 else "Unknown",
                                    cuda_supported=False  # AMD不支持CUDA
                                )
                                gpus.append(gpu)
            
            # 在Linux上使用lspci
            elif platform.system() == "Linux":
                result = subprocess.run(['lspci', '-nn'], capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    for line in result.stdout.split('\n'):
                        if 'AMD' in line.upper() and 'VGA' in line.upper():
                            gpu = GPUInfo(
                                vendor=GPUVendor.AMD,
                                name=line.split(':')[-1].strip() if ':' in line else "AMD GPU",
                                memory_total=0,  # 需要其他方法获取
                                memory_used=0,
                                driver_version="Unknown",
                                cuda_supported=False
                            )
                            gpus.append(gpu)
                            
        except Exception as e:
            print(f"AMD GPU检测失败: {e}")
        
        return gpus
    
    def _detect_intel_gpus(self) -> List[GPUInfo]:
        """检测Intel GPU"""
        gpus = []
        
        try:
            if platform.system() == "Windows":
                result = subprocess.run([
                    'wmic', 'path', 'win32_VideoController', 'get', 'name,AdapterRAM,DriverVersion'
                ], capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')[1:]
                    for line in lines:
                        if line.strip() and 'INTEL' in line.upper():
                            parts = line.strip().split()
                            if len(parts) >= 2:
                                gpu = GPUInfo(
                                    vendor=GPUVendor.INTEL,
                                    name=' '.join(parts[:-2]) if len(parts) > 2 else parts[0],
                                    memory_total=int(parts[-2]) // (1024*1024) if parts[-2].isdigit() else 0,
                                    memory_used=0,
                                    driver_version=parts[-1] if len(parts) > 1 else "Unknown",
                                    cuda_supported=False  # Intel不支持CUDA
                                )
                                gpus.append(gpu)
                                
        except Exception as e:
            print(f"Intel GPU检测失败: {e}")
        
        return gpus
    
    def _detect_gpus_fallback(self) -> List[GPUInfo]:
        """备用GPU检测方法"""
        gpus = []
        
        try:
            # 尝试读取/proc/driver/nvidia/version (Linux)
            if platform.system() == "Linux":
                nvidia_version_file = Path("/proc/driver/nvidia/version")
                if nvidia_version_file.exists():
                    with open(nvidia_version_file, 'r') as f:
                        content = f.read()
                        if content:
                            gpu = GPUInfo(
                                vendor=GPUVendor.NVIDIA,
                                name="NVIDIA GPU (detected)",
                                memory_total=0,
                                memory_used=0,
                                driver_version="Unknown",
                                cuda_supported=True
                            )
                            gpus.append(gpu)
            
            # 在Windows上检查注册表或设备管理器
            elif platform.system() == "Windows":
                # 这里可以添加注册表检查逻辑
                pass
                
        except Exception as e:
            print(f"备用GPU检测失败: {e}")
        
        return gpus
    
    def _get_nvidia_compute_capability(self, gpu_name: str) -> Optional[str]:
        """获取NVIDIA GPU的计算能力"""
        # 常见GPU的计算能力映射
        compute_capabilities = {
            "GTX 1050": "6.1",
            "GTX 1060": "6.1", 
            "GTX 1070": "6.1",
            "GTX 1080": "6.1",
            "GTX 1650": "7.5",
            "GTX 1660": "7.5",
            "RTX 2060": "7.5",
            "RTX 2070": "7.5",
            "RTX 2080": "7.5",
            "RTX 3060": "8.6",
            "RTX 3070": "8.6",
            "RTX 3080": "8.6",
            "RTX 3090": "8.6",
            "RTX 4060": "8.9",
            "RTX 4070": "8.9",
            "RTX 4080": "8.9",
            "RTX 4090": "8.9",
        }
        
        for key, capability in compute_capabilities.items():
            if key.upper() in gpu_name.upper():
                return capability
        
        # 如果没有找到，尝试通过nvidia-ml-py获取
        try:
            result = subprocess.run([
                'nvidia-smi', '--query-gpu=compute_cap', '--format=csv,noheader,nounits'
            ], capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                capability = result.stdout.strip()
                if capability and capability != "N/A":
                    return capability
        except:
            pass
        
        return None
    
    def detect_cuda_environment(self) -> CUDAInfo:
        """检测CUDA环境"""
        current_time = time.time()
        
        # 检查缓存
        if (self.cuda_info_cache and 
            current_time - self.last_detection_time < self.cache_timeout):
            return self.cuda_info_cache
        
        cuda_info = CUDAInfo(status=CUDAStatus.NOT_INSTALLED)
        
        try:
            # 检查CUDA运行时
            runtime_version = self._get_cuda_runtime_version()
            if runtime_version:
                cuda_info.runtime_version = runtime_version
                cuda_info.status = CUDAStatus.INSTALLED
            
            # 检查CUDA驱动
            driver_version = self._get_cuda_driver_version()
            if driver_version:
                cuda_info.driver_version = driver_version
            
            # 检查CUDA设备数量
            devices_count = self._get_cuda_devices_count()
            cuda_info.devices_count = devices_count
            
            # 检查版本兼容性
            if cuda_info.status == CUDAStatus.INSTALLED:
                if not self._check_cuda_compatibility(runtime_version, driver_version):
                    cuda_info.status = CUDAStatus.INCOMPATIBLE
            
            # 推荐CUDA版本
            cuda_info.recommended_version = self._get_recommended_cuda_version()
            
        except Exception as e:
            print(f"CUDA环境检测失败: {e}")
        
        self.cuda_info_cache = cuda_info
        return cuda_info
    
    def _get_cuda_runtime_version(self) -> Optional[str]:
        """获取CUDA运行时版本"""
        try:
            import torch
            if torch.cuda.is_available():
                return torch.version.cuda
        except ImportError:
            pass
        
        try:
            result = subprocess.run(['nvcc', '--version'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                output = result.stdout
                # 解析版本号
                import re
                match = re.search(r'release (\d+\.\d+)', output)
                if match:
                    return match.group(1)
        except FileNotFoundError:
            pass
        
        return None
    
    def _get_cuda_driver_version(self) -> Optional[str]:
        """获取CUDA驱动版本"""
        try:
            result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                output = result.stdout
                import re
                match = re.search(r'CUDA Version: (\d+\.\d+)', output)
                if match:
                    return match.group(1)
        except FileNotFoundError:
            pass
        
        return None
    
    def _get_cuda_devices_count(self) -> int:
        """获取CUDA设备数量"""
        try:
            import torch
            if torch.cuda.is_available():
                return torch.cuda.device_count()
        except ImportError:
            pass
        
        try:
            result = subprocess.run([
                'nvidia-smi', '--query-gpu=count', '--format=csv,noheader,nounits'
            ], capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                count = result.stdout.strip()
                if count.isdigit():
                    return int(count)
        except FileNotFoundError:
            pass
        
        return 0
    
    def _check_cuda_compatibility(self, runtime_version: str, driver_version: str) -> bool:
        """检查CUDA版本兼容性"""
        if not runtime_version or not driver_version:
            return False
        
        try:
            runtime_major = int(runtime_version.split('.')[0])
            runtime_minor = int(runtime_version.split('.')[1])
            driver_major = int(driver_version.split('.')[0])
            driver_minor = int(driver_version.split('.')[1])
            
            # 简单的兼容性检查
            if driver_major > runtime_major:
                return True
            elif driver_major == runtime_major and driver_minor >= runtime_minor:
                return True
            else:
                return False
                
        except:
            return False
    
    def _get_recommended_cuda_version(self) -> str:
        """获取推荐的CUDA版本"""
        # 根据当前的PyTorch生态系统，推荐CUDA 11.8或12.1
        return "12.1"

class CUDAInstaller:
    """CUDA安装器"""
    
    def __init__(self):
        self.download_progress_callback = None
        self.install_progress_callback = None
        self.mirror_urls = [
            "https://developer.nvidia.com/cuda-downloads",
            "https://developer.download.nvidia.com/compute/cuda/",
            "https://mirrors.tuna.tsinghua.edu.cn/CTAN/systems/win32/web2c/",  # 备用镜像
        ]
    
    def install_cuda(self, version: str = "12.1", progress_callback=None) -> bool:
        """一键安装CUDA"""
        self.install_progress_callback = progress_callback
        
        try:
            if progress_callback:
                progress_callback("开始CUDA安装...", 0)
            
            # 检测系统
            system_info = self._detect_system()
            if progress_callback:
                progress_callback("系统检测完成", 10)
            
            # 获取下载URL
            download_url = self._get_cuda_download_url(version, system_info)
            if not download_url:
                if progress_callback:
                    progress_callback("获取下载链接失败", -1)
                return False
            
            if progress_callback:
                progress_callback("开始下载CUDA安装包...", 20)
            
            # 下载安装包
            installer_path = self._download_cuda_installer(download_url, version)
            if not installer_path:
                if progress_callback:
                    progress_callback("下载CUDA安装包失败", -1)
                return False
            
            if progress_callback:
                progress_callback("下载完成，开始安装...", 70)
            
            # 执行安装
            success = self._execute_cuda_installation(installer_path)
            
            if success:
                if progress_callback:
                    progress_callback("CUDA安装完成！", 100)
                
                # 清理安装包
                try:
                    os.remove(installer_path)
                except:
                    pass
                
                return True
            else:
                if progress_callback:
                    progress_callback("CUDA安装失败", -1)
                return False
                
        except Exception as e:
            if progress_callback:
                progress_callback(f"安装过程出错: {e}", -1)
            return False
    
    def _detect_system(self) -> Dict[str, str]:
        """检测系统信息"""
        return {
            "os": platform.system(),
            "architecture": platform.machine(),
            "version": platform.release()
        }
    
    def _get_cuda_download_url(self, version: str, system_info: Dict[str, str]) -> Optional[str]:
        """获取CUDA下载URL"""
        # 这里应该根据系统信息和版本构建正确的下载URL
        # 由于实际URL可能会变化，这里提供一个基本的实现
        
        if system_info["os"] == "Windows":
            if "64" in system_info["architecture"]:
                return f"https://developer.download.nvidia.com/compute/cuda/{version}/local_installers/cuda_{version}_windows.exe"
        elif system_info["os"] == "Linux":
            return f"https://developer.download.nvidia.com/compute/cuda/{version}/local_installers/cuda_{version}_linux.run"
        
        return None
    
    def _download_cuda_installer(self, url: str, version: str) -> Optional[str]:
        """下载CUDA安装包"""
        try:
            filename = f"cuda_{version}_installer.exe" if platform.system() == "Windows" else f"cuda_{version}_installer.run"
            filepath = Path.cwd() / filename
            
            # 设置请求头
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            # 支持断点续传
            resume_header = {}
            if filepath.exists():
                resume_header['Range'] = f'bytes={filepath.stat().st_size}-'
            
            with requests.get(url, headers={**headers, **resume_header}, stream=True, timeout=30) as r:
                r.raise_for_status()
                
                total_size = int(r.headers.get('content-length', 0))
                current_size = filepath.stat().st_size if filepath.exists() else 0
                
                mode = 'ab' if current_size > 0 else 'wb'
                
                with open(filepath, mode) as f:
                    for chunk in r.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            current_size += len(chunk)
                            
                            # 更新进度
                            if total_size > 0 and self.download_progress_callback:
                                progress = int((current_size / total_size) * 50) + 20  # 20-70%
                                self.download_progress_callback(f"下载进度: {progress-20}/50", progress)
            
            return str(filepath)
            
        except Exception as e:
            print(f"下载CUDA安装包失败: {e}")
            return None
    
    def _execute_cuda_installation(self, installer_path: str) -> bool:
        """执行CUDA安装"""
        try:
            if platform.system() == "Windows":
                # Windows静默安装
                cmd = [installer_path, "/S"]
            else:
                # Linux静默安装
                cmd = ["sudo", "sh", installer_path, "--silent"]
            
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # 监控安装进度
            while process.poll() is None:
                if self.install_progress_callback:
                    self.install_progress_callback("正在安装CUDA...", 80)
                time.sleep(2)
            
            return process.returncode == 0
            
        except Exception as e:
            print(f"执行CUDA安装失败: {e}")
            return False

class GPUManager:
    """GPU管理器"""
    
    def __init__(self):
        self.detector = GPUDetector()
        self.installer = CUDAInstaller()
        
    def get_system_analysis(self) -> Dict[str, Any]:
        """获取完整的系统分析"""
        analysis = {
            "timestamp": time.time(),
            "gpus": [],
            "cuda_info": None,
            "recommendations": [],
            "optimization_suggestions": []
        }
        
        # 检测GPU
        gpus = self.detector.detect_all_gpus()
        analysis["gpus"] = [self._gpu_to_dict(gpu) for gpu in gpus]
        
        # 检测CUDA
        cuda_info = self.detector.detect_cuda_environment()
        analysis["cuda_info"] = self._cuda_info_to_dict(cuda_info)
        
        # 生成建议
        analysis["recommendations"] = self._generate_recommendations(gpus, cuda_info)
        analysis["optimization_suggestions"] = self._generate_optimization_suggestions(gpus, cuda_info)
        
        return analysis
    
    def _gpu_to_dict(self, gpu: GPUInfo) -> Dict[str, Any]:
        """将GPU信息转换为字典"""
        return {
            "vendor": gpu.vendor.value,
            "name": gpu.name,
            "memory_total": gpu.memory_total,
            "memory_used": gpu.memory_used,
            "memory_available": gpu.memory_total - gpu.memory_used,
            "memory_usage_percent": (gpu.memory_used / gpu.memory_total * 100) if gpu.memory_total > 0 else 0,
            "driver_version": gpu.driver_version,
            "cuda_supported": gpu.cuda_supported,
            "compute_capability": gpu.compute_capability,
            "temperature": gpu.temperature,
            "utilization": gpu.utilization
        }
    
    def _cuda_info_to_dict(self, cuda_info: CUDAInfo) -> Dict[str, Any]:
        """将CUDA信息转换为字典"""
        return {
            "status": cuda_info.status.value,
            "version": cuda_info.version,
            "runtime_version": cuda_info.runtime_version,
            "driver_version": cuda_info.driver_version,
            "devices_count": cuda_info.devices_count,
            "recommended_version": cuda_info.recommended_version
        }
    
    def _generate_recommendations(self, gpus: List[GPUInfo], cuda_info: CUDAInfo) -> List[str]:
        """生成优化建议"""
        recommendations = []
        
        nvidia_gpus = [gpu for gpu in gpus if gpu.vendor == GPUVendor.NVIDIA]
        
        if not nvidia_gpus:
            recommendations.append("未检测到NVIDIA GPU，建议使用CPU模式或考虑升级硬件")
        else:
            # GPU内存建议
            for gpu in nvidia_gpus:
                if gpu.memory_total < 4000:  # 4GB以下
                    recommendations.append(f"{gpu.name}: 显存较小({gpu.memory_total}MB)，建议使用小模型(tiny/base)")
                elif gpu.memory_total < 8000:  # 4-8GB
                    recommendations.append(f"{gpu.name}: 显存适中({gpu.memory_total}MB)，可使用中等模型(small/medium)")
                else:  # 8GB以上
                    recommendations.append(f"{gpu.name}: 显存充足({gpu.memory_total}MB)，可使用大模型(large/large-v3)")
        
        # CUDA建议
        if cuda_info.status == CUDAStatus.NOT_INSTALLED:
            recommendations.append("未安装CUDA，建议安装以启用GPU加速")
        elif cuda_info.status == CUDAStatus.INCOMPATIBLE:
            recommendations.append("CUDA版本不兼容，建议更新到推荐版本")
        elif cuda_info.status == CUDAStatus.DRIVER_ISSUE:
            recommendations.append("CUDA驱动存在问题，建议重新安装GPU驱动")
        
        return recommendations
    
    def _generate_optimization_suggestions(self, gpus: List[GPUInfo], cuda_info: CUDAInfo) -> List[str]:
        """生成优化建议"""
        suggestions = []
        
        nvidia_gpus = [gpu for gpu in gpus if gpu.vendor == GPUVendor.NVIDIA]
        
        for gpu in nvidia_gpus:
            # 温度建议
            if gpu.temperature and gpu.temperature > 80:
                suggestions.append(f"{gpu.name}: 温度较高({gpu.temperature}°C)，建议检查散热")
            
            # 使用率建议
            if gpu.utilization and gpu.utilization > 90:
                suggestions.append(f"{gpu.name}: 使用率很高({gpu.utilization}%)，可能影响性能")
            
            # 内存使用建议
            if gpu.memory_total > 0:
                usage_percent = (gpu.memory_used / gpu.memory_total) * 100
                if usage_percent > 90:
                    suggestions.append(f"{gpu.name}: 显存使用率过高({usage_percent:.1f}%)，建议关闭其他GPU程序")
        
        # 系统优化建议
        if len(nvidia_gpus) > 1:
            suggestions.append("检测到多个GPU，可开启多GPU并行处理以提升性能")
        
        if cuda_info.devices_count == 0:
            suggestions.append("CUDA设备数量为0，请检查驱动安装")
        
        return suggestions
    
    def install_cuda_with_progress(self, version: str = "12.1", progress_callback=None) -> bool:
        """带进度回调的CUDA安装"""
        return self.installer.install_cuda(version, progress_callback)

if __name__ == "__main__":
    print("[CONFIG] Mimi定制版1.0 - GPU自动检测和CUDA安装系统")
    print("=" * 60)
    
    manager = GPUManager()
    
    print("\n[SEARCH] 正在进行系统分析...")
    analysis = manager.get_system_analysis()
    
    print(f"\n[STATS] 检测结果 ({time.strftime('%Y-%m-%d %H:%M:%S')})")
    print("-" * 40)
    
    # 显示GPU信息
    print("[GUI] GPU信息:")
    if analysis["gpus"]:
        for i, gpu in enumerate(analysis["gpus"], 1):
            print(f"  {i}. {gpu['name']} ({gpu['vendor']})")
            print(f"     显存: {gpu['memory_total']}MB (已用: {gpu['memory_usage_percent']:.1f}%)")
            print(f"     驱动: {gpu['driver_version']}")
            print(f"     CUDA支持: {'是' if gpu['cuda_supported'] else '否'}")
            if gpu['compute_capability']:
                print(f"     计算能力: {gpu['compute_capability']}")
            if gpu['temperature']:
                print(f"     温度: {gpu['temperature']}°C")
            print()
    else:
        print("  未检测到GPU设备")
    
    # 显示CUDA信息
    print("[START] CUDA信息:")
    cuda = analysis["cuda_info"]
    print(f"  状态: {cuda['status']}")
    if cuda['runtime_version']:
        print(f"  运行时版本: {cuda['runtime_version']}")
    if cuda['driver_version']:
        print(f"  驱动版本: {cuda['driver_version']}")
    print(f"  设备数量: {cuda['devices_count']}")
    print(f"  推荐版本: {cuda['recommended_version']}")
    
    # 显示建议
    print("\n[TIP] 优化建议:")
    for recommendation in analysis["recommendations"]:
        print(f"  • {recommendation}")
    
    print("\n⚙️ 系统优化:")
    for suggestion in analysis["optimization_suggestions"]:
        print(f"  • {suggestion}")
    
    # 询问是否安装CUDA
    if cuda['status'] == "未安装":
        response = input(f"\n❓ 是否要安装CUDA {cuda['recommended_version']}? (y/N): ")
        if response.lower() in ['y', 'yes']:
            print("[CONFIG] 开始安装CUDA...")
            
            def progress_callback(message, progress):
                if progress >= 0:
                    print(f"[{progress:3d}%] {message}")
                else:
                    print(f"[ERROR] {message}")
            
            success = manager.install_cuda_with_progress(cuda['recommended_version'], progress_callback)
            if success:
                print("[OK] CUDA安装完成！")
            else:
                print("[ERROR] CUDA安装失败")
    
    print("\n[OK] 系统分析完成！") 