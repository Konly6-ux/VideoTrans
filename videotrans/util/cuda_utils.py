#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUDA工具模块
提供CUDA检测、错误处理和自动安装功能
"""

import os
import sys
import platform
import subprocess
import logging
from typing import Tuple, Optional

class CudaManager:
    """CUDA管理器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self._cuda_available = None
        self._cuda_version = None
        self._gpu_count = None
        self._gpu_names = []
    
    def is_cuda_available(self) -> bool:
        """检查CUDA是否可用"""
        if self._cuda_available is not None:
            return self._cuda_available
        
        try:
            import torch
            self._cuda_available = torch.cuda.is_available()
            
            if self._cuda_available:
                self._cuda_version = torch.version.cuda
                self._gpu_count = torch.cuda.device_count()
                self._gpu_names = [torch.cuda.get_device_name(i) for i in range(self._gpu_count)]
                
                self.logger.info(f"CUDA可用 - 版本: {self._cuda_version}, GPU数量: {self._gpu_count}")
                for i, name in enumerate(self._gpu_names):
                    self.logger.info(f"GPU {i}: {name}")
            else:
                self.logger.info("CUDA不可用")
                
        except ImportError:
            self.logger.error("PyTorch未安装")
            self._cuda_available = False
        except Exception as e:
            self.logger.error(f"检查CUDA时出错: {e}")
            self._cuda_available = False
        
        return self._cuda_available
    
    def is_cudnn_available(self) -> bool:
        """检查cuDNN是否可用"""
        if not self.is_cuda_available():
            return False
        
        try:
            import torch
            from torch.backends import cudnn
            
            if cudnn.is_available():
                # 测试cuDNN是否能正常工作
                test_tensor = torch.tensor(1.0).cuda()
                return cudnn.is_acceptable(test_tensor)
            return False
            
        except Exception as e:
            self.logger.error(f"检查cuDNN时出错: {e}")
            return False
    
    def get_optimal_device(self) -> str:
        """获取最优设备"""
        if self.is_cuda_available():
            return "cuda"
        elif platform.system() == 'Darwin':
            try:
                import torch
                if hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                    return "mps"
            except:
                pass
            return "cpu"
        else:
            return "cpu"
    
    def get_cuda_info(self) -> dict:
        """获取CUDA详细信息"""
        return {
            'available': self._cuda_available,
            'version': self._cuda_version,
            'gpu_count': self._gpu_count,
            'gpu_names': self._gpu_names,
            'optimal_device': self.get_optimal_device()
        }
    
    def check_nvidia_driver(self) -> bool:
        """检查NVIDIA驱动"""
        try:
            if platform.system().lower() == 'windows':
                result = subprocess.run(['nvidia-smi'], 
                                      capture_output=True, text=True, shell=False, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            else:
                result = subprocess.run(['nvidia-smi'], 
                                      capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            return result.returncode == 0
        except:
            return False
    
    def get_installation_suggestion(self) -> str:
        """获取安装建议"""
        if platform.system() == 'Darwin':
            return "macOS不支持CUDA，建议使用MPS或CPU模式"
        
        if not self.check_nvidia_driver():
            return "未检测到NVIDIA驱动，请先安装NVIDIA显卡驱动程序"
        
        if not self.is_cuda_available():
            return ("请运行以下命令安装CUDA版本PyTorch:\n"
                   "python setup_cuda.py\n"
                   "或手动执行:\n"
                   "pip uninstall -y torch torchaudio\n"
                   "pip install torch==2.2.0 torchaudio==2.2.0 --index-url https://download.pytorch.org/whl/cu118")
        
        if not self.is_cudnn_available():
            return ("cuDNN不可用，请运行:\n"
                   "pip install nvidia-cublas-cu11 nvidia-cudnn-cu11")
        
        return "CUDA配置正常"

# 全局CUDA管理器实例
cuda_manager = CudaManager()

def ensure_cuda_setup():
    """确保CUDA设置正确"""
    if not cuda_manager.is_cuda_available():
        suggestion = cuda_manager.get_installation_suggestion()
        print(f"CUDA设置建议: {suggestion}")
        return False
    return True

def get_device(prefer_cuda: bool = True) -> str:
    """获取推荐的计算设备"""
    if prefer_cuda and cuda_manager.is_cuda_available():
        return "cuda"
    return cuda_manager.get_optimal_device()

def test_cuda_operations():
    """测试CUDA基本操作"""
    try:
        import torch
        
        if not torch.cuda.is_available():
            return False, "CUDA不可用"
        
        # 测试基本张量操作
        device = torch.device("cuda")
        test_tensor = torch.randn(1000, 1000, device=device)
        result = torch.mm(test_tensor, test_tensor.t())
        
        # 测试内存
        torch.cuda.empty_cache()
        memory_allocated = torch.cuda.memory_allocated(device) / 1024**2  # MB
        
        return True, f"CUDA测试成功，当前内存使用: {memory_allocated:.1f}MB"
        
    except Exception as e:
        return False, f"CUDA测试失败: {e}" 