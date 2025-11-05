# -*- coding: utf-8 -*-
"""
运行时钩子：设置CUDA环境
"""

import os
import sys

def setup_cuda_environment():
    """设置CUDA环境变量"""
    
    # 获取程序运行目录
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller打包后
        base_path = sys._MEIPASS
    else:
        # 开发环境
        base_path = os.path.dirname(os.path.abspath(__file__))
    
    # 设置CUDA路径
    os.environ['CUDA_PATH'] = base_path
    os.environ['PATH'] = base_path + os.pathsep + os.environ.get('PATH', '')
    
    # 设置CUDA可见设备
    if 'CUDA_VISIBLE_DEVICES' not in os.environ:
        os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    
    # 设置CUDA缓存
    os.environ['CUDA_CACHE_DISABLE'] = '0'
    os.environ['CUDA_CACHE_MAXSIZE'] = '2147483648'
    
    # 设置cuDNN
    os.environ['CUDNN_PATH'] = base_path
    
    # 禁用TensorFlow警告
    os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'
    
    # 设置PyTorch
    os.environ['TORCH_HOME'] = os.path.join(base_path, 'torch_cache')
    
    print("[CUDA] 环境变量已设置")
    print(f"[CUDA] CUDA_PATH: {os.environ.get('CUDA_PATH')}")
    print(f"[CUDA] CUDA_VISIBLE_DEVICES: {os.environ.get('CUDA_VISIBLE_DEVICES')}")

# 自动执行
setup_cuda_environment()
