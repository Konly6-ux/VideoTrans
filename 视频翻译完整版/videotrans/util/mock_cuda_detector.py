#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模拟CUDA检测器
模拟RTX 2060环境进行CUDA功能测试
"""

import os
import sys
import platform
import logging
from typing import Tuple, Optional, Dict, Any

logger = logging.getLogger(__name__)

class MockCudaDetector:
    """模拟CUDA检测器 - 模拟RTX 2060环境"""
    
    def __init__(self):
        self._cuda_available = True  # 模拟CUDA可用
        self._cuda_version = "12.1"  # 模拟CUDA版本
        self._gpu_count = 1  # 模拟1个GPU
        self._gpu_names = ["NVIDIA GeForce RTX 2060"]
        self._gpu_memory = [5]  # 模拟5GB显存
        self._driver_version = "546.33"  # 模拟驱动版本
        
    def detect_cuda_environment(self) -> Dict[str, Any]:
        """模拟检测CUDA环境"""
        try:
            # 模拟NVIDIA驱动信息
            driver_info = {
                'available': True,
                'version': self._driver_version,
                'version_code': 54633,
                'method': 'mock'
            }
            
            # 模拟CUDA运行时信息
            cuda_info = {
                'available': True,
                'cuda_path': 'C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v12.1',
                'cuda_home': 'C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA\\v12.1'
            }
            
            # 模拟PyTorch CUDA信息
            pytorch_info = {
                'available': True,
                'pytorch_version': '2.1.0+cu121',
                'cuda_version': '12.1',
                'cudnn_version': '8902',
                'cudnn_available': True
            }
            
            # 模拟GPU设备信息
            gpu_info = {
                'count': self._gpu_count,
                'devices': [
                    {
                        'index': 0,
                        'name': 'NVIDIA GeForce RTX 2060',
                        'memory_total': 5,  # 5GB
                        'memory_free': 4,   # 4GB可用
                        'compute_capability': '7.5',
                        'multi_processor_count': 30,  # RTX 2060有30个SM
                        'cuda_cores': 1920,  # RTX 2060有1920个CUDA核心
                        'base_clock': 1365,  # MHz
                        'boost_clock': 1680   # MHz
                    }
                ],
                'total_memory': 5
            }
            
            # 综合判断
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
            
            logger.info(f"[MOCK] CUDA环境检测完成: {result['summary']}")
            return result
            
        except Exception as e:
            logger.error(f"[MOCK] CUDA环境检测失败: {e}")
            return {
                'cuda_available': False,
                'error': str(e),
                'summary': f"[ERROR] CUDA检测失败: {e}"
            }
    
    def _generate_summary(self, cuda_available: bool, driver_info: Dict, cuda_info: Dict, 
                         pytorch_info: Dict, gpu_info: Dict) -> str:
        """生成检测摘要"""
        if not cuda_available:
            return "[ERROR] CUDA不可用"
        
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
                summary += f"     - CUDA核心: {device.get('cuda_cores', 'Unknown')}\n"
                summary += f"     - 计算能力: {device.get('compute_capability', 'Unknown')}\n"
                summary += f"     - 流处理器: {device.get('multi_processor_count', 'Unknown')} SM\n"
        
        summary += f"[TIP] 启用CUDA可显著提升Whisper识别速度"
        
        return summary
    
    def get_cuda_status(self) -> Tuple[bool, str, bool]:
        """获取CUDA状态（兼容原有接口）"""
        result = self.detect_cuda_environment()
        
        cuda_available = result.get('cuda_available', False)
        summary = result.get('summary', '[ERROR] CUDA检测失败')
        
        # 判断是否需要安装GPU版PyTorch
        needs_gpu_pytorch = False  # 模拟环境中不需要安装
        
        return cuda_available, summary, needs_gpu_pytorch

# 全局实例
_mock_cuda_detector = None

def get_mock_cuda_detector() -> MockCudaDetector:
    """获取模拟CUDA检测器实例"""
    global _mock_cuda_detector
    if _mock_cuda_detector is None:
        _mock_cuda_detector = MockCudaDetector()
    return _mock_cuda_detector

def detect_cuda_environment() -> Dict[str, Any]:
    """检测CUDA环境（便捷函数）"""
    detector = get_mock_cuda_detector()
    return detector.detect_cuda_environment()

def get_cuda_status() -> Tuple[bool, str, bool]:
    """获取CUDA状态（便捷函数）"""
    detector = get_mock_cuda_detector()
    return detector.get_cuda_status() 