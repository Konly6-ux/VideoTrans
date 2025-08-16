#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强的CUDA检测器
解决GPU数量为0的问题，提供更准确的CUDA检测
"""

import os
import sys
import platform
import subprocess
import logging
from typing import Tuple, Optional, Dict, Any
import ctypes
from ctypes import wintypes

logger = logging.getLogger(__name__)

class EnhancedCudaDetector:
    """增强的CUDA检测器"""
    
    def __init__(self):
        self._cuda_available = None
        self._cuda_version = None
        self._gpu_count = None
        self._gpu_names = []
        self._gpu_memory = []
        self._driver_version = None
        
    def detect_cuda_environment(self) -> Dict[str, Any]:
        """检测CUDA环境"""
        try:
            # 1. 检测NVIDIA驱动
            driver_info = self._detect_nvidia_driver()
            
            # 2. 检测CUDA运行时
            cuda_info = self._detect_cuda_runtime()
            
            # 3. 检测PyTorch CUDA支持
            pytorch_info = self._detect_pytorch_cuda()
            
            # 4. 检测GPU设备
            gpu_info = self._detect_gpu_devices()
            
            # 5. 综合判断
            cuda_available = (
                driver_info['available'] and 
                cuda_info['available'] and 
                pytorch_info['available'] and 
                gpu_info['count'] > 0
            )
            
            result = {
                'cuda_available': cuda_available,
                'driver_info': driver_info,
                'cuda_info': cuda_info,
                'pytorch_info': pytorch_info,
                'gpu_info': gpu_info,
                'summary': self._generate_summary(cuda_available, driver_info, cuda_info, pytorch_info, gpu_info)
            }
            
            logger.info(f"CUDA环境检测完成: {result['summary']}")
            return result
            
        except Exception as e:
            logger.error(f"CUDA环境检测失败: {e}")
            return {
                'cuda_available': False,
                'error': str(e),
                'summary': f"[ERROR] CUDA检测失败: {e}"
            }
    
    def _detect_nvidia_driver(self) -> Dict[str, Any]:
        """检测NVIDIA驱动"""
        try:
            if platform.system() != 'Windows':
                return {'available': False, 'error': '仅支持Windows系统'}
            
            # 使用Windows API检测NVIDIA驱动
            try:
                # 加载nvcuda.dll
                nvcuda = ctypes.WinDLL('nvcuda.dll')
                
                # 获取驱动版本
                driver_version = ctypes.c_uint()
                result = nvcuda.cuDriverGetVersion(ctypes.byref(driver_version))
                
                if result == 0:  # CUDA_SUCCESS
                    version = driver_version.value
                    major = version // 1000
                    minor = (version % 100) // 10
                    self._driver_version = f"{major}.{minor}"
                    
                    return {
                        'available': True,
                        'version': self._driver_version,
                        'version_code': version
                    }
                else:
                    return {'available': False, 'error': f'cuDriverGetVersion失败: {result}'}
                    
            except Exception as e:
                # 尝试使用nvidia-smi
                try:
                    result = subprocess.run(
                        ['nvidia-smi', '--query-gpu=driver_version', '--format=csv,noheader,nounits'],
                        capture_output=True,
                        text=True,
                        creationflags=subprocess.CREATE_NO_WINDOW
                    )
                    
                    if result.returncode == 0:
                        version = result.stdout.strip()
                        self._driver_version = version
                        return {
                            'available': True,
                            'version': version,
                            'method': 'nvidia-smi'
                        }
                    else:
                        return {'available': False, 'error': 'nvidia-smi不可用'}
                        
                except Exception as e2:
                    return {'available': False, 'error': f'驱动检测失败: {e2}'}
                    
        except Exception as e:
            return {'available': False, 'error': f'NVIDIA驱动检测异常: {e}'}
    
    def _detect_cuda_runtime(self) -> Dict[str, Any]:
        """检测CUDA运行时"""
        try:
            # 检查CUDA环境变量
            cuda_path = os.environ.get('CUDA_PATH')
            cuda_home = os.environ.get('CUDA_HOME')
            
            if not cuda_path and not cuda_home:
                return {'available': False, 'error': '未找到CUDA环境变量'}
            
            # 检查CUDA库文件
            cuda_lib_paths = []
            if cuda_path:
                cuda_lib_paths.append(os.path.join(cuda_path, 'bin'))
            if cuda_home:
                cuda_lib_paths.append(os.path.join(cuda_home, 'bin'))
            
            cuda_lib_found = False
            for lib_path in cuda_lib_paths:
                if os.path.exists(os.path.join(lib_path, 'cudart64.dll')):
                    cuda_lib_found = True
                    break
            
            if not cuda_lib_found:
                return {'available': False, 'error': '未找到CUDA运行时库'}
            
            # 尝试加载CUDA运行时
            try:
                cudart = ctypes.CDLL('cudart64.dll')
                return {
                    'available': True,
                    'cuda_path': cuda_path,
                    'cuda_home': cuda_home
                }
            except Exception as e:
                return {'available': False, 'error': f'CUDA运行时加载失败: {e}'}
                
        except Exception as e:
            return {'available': False, 'error': f'CUDA运行时检测异常: {e}'}
    
    def _detect_pytorch_cuda(self) -> Dict[str, Any]:
        """检测PyTorch CUDA支持"""
        try:
            import torch
            
            pytorch_version = torch.__version__
            cuda_available = torch.cuda.is_available()
            
            if cuda_available:
                cuda_version = torch.version.cuda
                cudnn_version = torch.backends.cudnn.version() if torch.backends.cudnn.is_available() else None
                
                return {
                    'available': True,
                    'pytorch_version': pytorch_version,
                    'cuda_version': cuda_version,
                    'cudnn_version': cudnn_version,
                    'cudnn_available': torch.backends.cudnn.is_available()
                }
            else:
                return {
                    'available': False,
                    'pytorch_version': pytorch_version,
                    'error': 'PyTorch CUDA不可用'
                }
                
        except ImportError:
            return {'available': False, 'error': 'PyTorch未安装'}
        except Exception as e:
            return {'available': False, 'error': f'PyTorch CUDA检测异常: {e}'}
    
    def _detect_gpu_devices(self) -> Dict[str, Any]:
        """检测GPU设备"""
        try:
            import torch
            
            if not torch.cuda.is_available():
                return {'count': 0, 'devices': [], 'error': 'CUDA不可用'}
            
            device_count = torch.cuda.device_count()
            devices = []
            
            for i in range(device_count):
                try:
                    props = torch.cuda.get_device_properties(i)
                    device_info = {
                        'index': i,
                        'name': props.name,
                        'memory_total': props.total_memory // (1024**3),  # GB
                        'memory_free': torch.cuda.get_device_properties(i).total_memory // (1024**3),  # 简化
                        'compute_capability': f"{props.major}.{props.minor}",
                        'multi_processor_count': props.multi_processor_count
                    }
                    devices.append(device_info)
                    
                    # 更新实例变量
                    self._gpu_names.append(props.name)
                    self._gpu_memory.append(props.total_memory // (1024**3))
                    
                except Exception as e:
                    logger.warning(f"获取GPU {i}信息失败: {e}")
                    continue
            
            self._gpu_count = len(devices)
            
            return {
                'count': self._gpu_count,
                'devices': devices,
                'total_memory': sum(d['memory_total'] for d in devices)
            }
            
        except Exception as e:
            return {'count': 0, 'devices': [], 'error': f'GPU设备检测异常: {e}'}
    
    def _generate_summary(self, cuda_available: bool, driver_info: Dict, cuda_info: Dict, 
                         pytorch_info: Dict, gpu_info: Dict) -> str:
        """生成检测摘要"""
        if not cuda_available:
            errors = []
            if not driver_info.get('available'):
                errors.append(f"驱动: {driver_info.get('error', '未知错误')}")
            if not cuda_info.get('available'):
                errors.append(f"运行时: {cuda_info.get('error', '未知错误')}")
            if not pytorch_info.get('available'):
                errors.append(f"PyTorch: {pytorch_info.get('error', '未知错误')}")
            if gpu_info.get('count', 0) == 0:
                errors.append(f"GPU: {gpu_info.get('error', '未检测到GPU')}")
            
            return f"[ERROR] CUDA不可用 - {'; '.join(errors)}"
        
        # CUDA可用
        summary = f"[OK] CUDA加速可用 (PyTorch {pytorch_info.get('pytorch_version', 'Unknown')})\n"
        
        if driver_info.get('available'):
            summary += f"[DRIVER] NVIDIA驱动版本: {driver_info.get('version', 'Unknown')}\n"
        
        if cuda_info.get('available'):
            summary += f"[RUNTIME] CUDA运行时可用\n"
        
        if pytorch_info.get('available'):
            summary += f"[PYTORCH] CUDA版本: {pytorch_info.get('cuda_version', 'Unknown')}\n"
            if pytorch_info.get('cudnn_available'):
                summary += f"[CUDNN] cuDNN版本: {pytorch_info.get('cudnn_version', 'Unknown')}\n"
        
        if gpu_info.get('count', 0) > 0:
            summary += f"[HOT] 检测到 {gpu_info['count']} 个GPU设备，总内存: {gpu_info.get('total_memory', 0)}GB\n"
            for device in gpu_info.get('devices', []):
                summary += f"   • GPU {device['index']}: {device['name']} ({device['memory_total']}GB)\n"
        
        summary += f"[TIP] 启用CUDA可显著提升Whisper识别速度"
        
        return summary
    
    def get_cuda_status(self) -> Tuple[bool, str, bool]:
        """获取CUDA状态（兼容原有接口）"""
        result = self.detect_cuda_environment()
        
        cuda_available = result.get('cuda_available', False)
        summary = result.get('summary', '[ERROR] CUDA检测失败')
        
        # 判断是否需要安装GPU版PyTorch
        needs_gpu_pytorch = False
        if not cuda_available:
            pytorch_info = result.get('pytorch_info', {})
            if pytorch_info.get('available') and not pytorch_info.get('cuda_version'):
                needs_gpu_pytorch = True
        
        return cuda_available, summary, needs_gpu_pytorch

# 全局实例
_cuda_detector = None

def get_cuda_detector() -> EnhancedCudaDetector:
    """获取CUDA检测器实例"""
    global _cuda_detector
    if _cuda_detector is None:
        _cuda_detector = EnhancedCudaDetector()
    return _cuda_detector

def detect_cuda_environment() -> Dict[str, Any]:
    """检测CUDA环境（便捷函数）"""
    detector = get_cuda_detector()
    return detector.detect_cuda_environment()

def get_cuda_status() -> Tuple[bool, str, bool]:
    """获取CUDA状态（便捷函数）"""
    detector = get_cuda_detector()
    return detector.get_cuda_status() 