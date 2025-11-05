#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
动态CUDA管理器
实现运行时CPU/CUDA模式切换，支持所有编码器和处理工具的动态切换
"""

import os
import sys
import platform
import subprocess
import logging
import time
from typing import Dict, Any, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)

class DynamicCudaManager:
    """动态CUDA管理器 - 支持运行时模式切换"""
    
    def __init__(self):
        self._cuda_available = None
        self._cuda_version = None
        self._gpu_count = None
        self._gpu_names = []
        self._current_mode = 'auto'  # auto, cpu, cuda
        self._last_check_time = 0
        self._check_interval = 30  # 30秒检查间隔
        
        # 编码器配置
        self._encoder_configs = {
            'cpu': {
                'ffmpeg_video_encoder': 'libx264',
                'ffmpeg_audio_encoder': 'aac',
                'ffmpeg_preset': 'medium',
                'ffmpeg_crf': '23',
                'whisper_device': 'cpu',
                'whisper_compute_type': 'float32',
                'tts_device': 'cpu'
            },
            'cuda': {
                'ffmpeg_video_encoder': 'h264_nvenc',
                'ffmpeg_audio_encoder': 'aac',
                'ffmpeg_preset': 'p1',
                'ffmpeg_crf': '20',
                'whisper_device': 'cuda',
                'whisper_compute_type': 'float16',
                'tts_device': 'cuda'
            }
        }
        
        # 初始化时进行首次检测
        self._detect_cuda_environment()
    
    def _detect_cuda_environment(self) -> Dict[str, Any]:
        """检测CUDA环境"""
        current_time = time.time()
        
        # 如果距离上次检查时间太短，直接返回缓存结果
        if (self._cuda_available is not None and 
            current_time - self._last_check_time < self._check_interval):
            return self._get_cuda_info()
        
        self._last_check_time = current_time
        
        try:
            # 1. 检测NVIDIA驱动
            driver_available = self._check_nvidia_driver()
            
            # 2. 检测PyTorch CUDA支持
            pytorch_cuda_available = self._check_pytorch_cuda()
            
            # 3. 检测GPU设备
            gpu_available = self._check_gpu_devices()
            
            # 4. 检测FFmpeg CUDA支持
            ffmpeg_cuda_available = self._check_ffmpeg_cuda()
            
            # 综合判断CUDA可用性
            self._cuda_available = (
                driver_available and 
                pytorch_cuda_available and 
                gpu_available and 
                ffmpeg_cuda_available
            )
            
            if self._cuda_available:
                logger.info("✅ CUDA环境检测完成：所有组件可用")
            else:
                logger.info("❌ CUDA环境检测完成：部分组件不可用")
                
            return self._get_cuda_info()
            
        except Exception as e:
            logger.error(f"CUDA环境检测失败: {e}")
            self._cuda_available = False
            return self._get_cuda_info()
    
    def _check_nvidia_driver(self) -> bool:
        """检查NVIDIA驱动"""
        try:
            if platform.system().lower() == 'windows':
                result = subprocess.run(['nvidia-smi'], 
                                      capture_output=True, text=True, shell=False,
                                      timeout=10, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            else:
                result = subprocess.run(['nvidia-smi'], 
                                      capture_output=True, text=True,
                                      timeout=10, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            
            if result.returncode == 0:
                logger.info("✅ NVIDIA驱动可用")
                return True
            else:
                logger.warning("❌ NVIDIA驱动不可用")
                return False
        except Exception as e:
            logger.warning(f"❌ NVIDIA驱动检测失败: {e}")
            return False
    
    def _check_pytorch_cuda(self) -> bool:
        """检查PyTorch CUDA支持"""
        try:
            import torch
            
            if torch.cuda.is_available():
                self._cuda_version = torch.version.cuda
                self._gpu_count = torch.cuda.device_count()
                self._gpu_names = [torch.cuda.get_device_name(i) for i in range(self._gpu_count)]
                
                logger.info(f"✅ PyTorch CUDA可用 - 版本: {self._cuda_version}")
                logger.info(f"🎮 GPU数量: {self._gpu_count}")
                for i, name in enumerate(self._gpu_names):
                    logger.info(f"   GPU {i}: {name}")
                
                return True
            else:
                logger.warning("❌ PyTorch CUDA不可用")
                return False
                
        except ImportError:
            logger.warning("❌ PyTorch未安装")
            return False
        except Exception as e:
            logger.warning(f"❌ PyTorch CUDA检测失败: {e}")
            return False
    
    def _check_gpu_devices(self) -> bool:
        """检查GPU设备"""
        try:
            import torch
            
            if torch.cuda.is_available():
                device_count = torch.cuda.device_count()
                if device_count > 0:
                    # 测试GPU计算
                    try:
                        device = torch.device('cuda')
                        x = torch.randn(100, 100).to(device)
                        y = torch.randn(100, 100).to(device)
                        z = torch.mm(x, y)
                        del x, y, z
                        torch.cuda.empty_cache()
                        
                        logger.info("✅ GPU计算测试成功")
                        return True
                    except Exception as e:
                        logger.warning(f"❌ GPU计算测试失败: {e}")
                        return False
                else:
                    logger.warning("❌ 未检测到GPU设备")
                    return False
            else:
                return False
                
        except Exception as e:
            logger.warning(f"❌ GPU设备检测失败: {e}")
            return False
    
    def _check_ffmpeg_cuda(self) -> bool:
        """检查FFmpeg CUDA支持"""
        try:
            from videotrans import config
            
            if not config.FFMPEG_BIN or not os.path.exists(config.FFMPEG_BIN):
                logger.warning("❌ FFmpeg路径不可用")
                return False
            
            # 检查FFmpeg是否支持NVENC
            cmd = [config.FFMPEG_BIN, '-hide_banner', '-encoders']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10, creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0)
            
            if result.returncode == 0 and 'h264_nvenc' in result.stdout:
                logger.info("✅ FFmpeg CUDA编码器可用")
                return True
            else:
                logger.warning("❌ FFmpeg CUDA编码器不可用")
                return False
                
        except Exception as e:
            logger.warning(f"❌ FFmpeg CUDA检测失败: {e}")
            return False
    
    def set_mode(self, mode: str) -> bool:
        """设置处理模式"""
        if mode not in ['auto', 'cpu', 'cuda']:
            logger.error(f"❌ 无效的处理模式: {mode}")
            return False
        
        self._current_mode = mode
        logger.info(f"🔄 设置处理模式: {mode}")
        
        # 如果设置为auto，重新检测CUDA环境
        if mode == 'auto':
            self._detect_cuda_environment()
        
        return True
    
    def get_current_mode(self) -> str:
        """获取当前处理模式"""
        if self._current_mode == 'auto':
            # 自动模式：根据CUDA可用性决定
            if self.is_cuda_available():
                return 'cuda'
            else:
                return 'cpu'
        else:
            return self._current_mode
    
    def is_cuda_available(self) -> bool:
        """检查CUDA是否可用"""
        if self._current_mode == 'cpu':
            return False
        elif self._current_mode == 'cuda':
            # 强制CUDA模式，重新检测
            self._detect_cuda_environment()
            return self._cuda_available
        else:  # auto模式
            self._detect_cuda_environment()
            return self._cuda_available
    
    def get_encoder_config(self) -> Dict[str, str]:
        """获取当前模式的编码器配置"""
        current_mode = self.get_current_mode()
        config = self._encoder_configs.get(current_mode, self._encoder_configs['cpu'])
        
        logger.info(f"🎛️ 使用编码器配置: {current_mode}")
        for key, value in config.items():
            logger.debug(f"   {key}: {value}")
        
        return config.copy()
    
    def get_whisper_config(self) -> Dict[str, str]:
        """获取Whisper配置"""
        current_mode = self.get_current_mode()
        config = self._encoder_configs.get(current_mode, self._encoder_configs['cpu'])
        
        return {
            'device': config['whisper_device'],
            'compute_type': config['whisper_compute_type']
        }
    
    def get_ffmpeg_config(self) -> Dict[str, str]:
        """获取FFmpeg配置"""
        current_mode = self.get_current_mode()
        config = self._encoder_configs.get(current_mode, self._encoder_configs['cpu'])
        
        return {
            'video_encoder': config['ffmpeg_video_encoder'],
            'audio_encoder': config['ffmpeg_audio_encoder'],
            'preset': config['ffmpeg_preset'],
            'crf': config['ffmpeg_crf']
        }
    
    def get_cuda_info(self) -> Dict[str, Any]:
        """获取CUDA详细信息"""
        return {
            'available': self.is_cuda_available(),
            'version': self._cuda_version,
            'gpu_count': self._gpu_count,
            'gpu_names': self._gpu_names,
            'current_mode': self.get_current_mode(),
            'encoder_config': self.get_encoder_config()
        }
    
    def force_refresh(self) -> Dict[str, Any]:
        """强制刷新CUDA检测"""
        self._cuda_available = None
        self._last_check_time = 0
        return self._detect_cuda_environment()
    
    def get_status_summary(self) -> str:
        """获取状态摘要"""
        current_mode = self.get_current_mode()
        cuda_available = self.is_cuda_available()
        
        if current_mode == 'cpu':
            return "🖥️ CPU模式 - 使用CPU进行所有处理"
        elif current_mode == 'cuda' and cuda_available:
            return f"🚀 CUDA模式 - 使用GPU加速 (CUDA {self._cuda_version}, {self._gpu_count}个GPU)"
        elif current_mode == 'cuda' and not cuda_available:
            return "⚠️ CUDA模式 - 但CUDA不可用，自动切换到CPU"
        else:  # auto模式
            if cuda_available:
                return f"🎯 自动模式 - 检测到CUDA可用，使用GPU加速 (CUDA {self._cuda_version})"
            else:
                return "🎯 自动模式 - 未检测到CUDA，使用CPU处理"

# 全局实例
dynamic_cuda_manager = DynamicCudaManager() 