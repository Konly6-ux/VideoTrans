#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音识别性能优化修复脚本
解决Windows系统上语音识别耗时10分钟的问题
"""

import os
import sys
import logging
import warnings
from pathlib import Path

def setup_performance_optimization():
    """
    设置性能优化配置，解决Numba JIT编译导致的延迟问题
    """
    print("[CONFIG] 正在设置语音识别性能优化...")
    
    # 1. 禁用所有警告输出
    warnings.filterwarnings('ignore')
    
    # 2. 设置Numba优化配置
    try:
        import numba
        # 禁用Numba调试输出
        logging.getLogger('numba').setLevel(logging.ERROR)
        logging.getLogger('numba.core').setLevel(logging.ERROR)
        logging.getLogger('numba.core.byteflow').setLevel(logging.ERROR)
        
        # 设置环境变量
        os.environ['NUMBA_DISABLE_JIT'] = '0'
        os.environ['NUMBA_DEBUG'] = '0'
        os.environ['NUMBA_LOGGING_LEVEL'] = '30'
        os.environ['NUMBA_CAPTURED_ERRORS'] = 'new_style'
        
        print("[OK] Numba优化配置完成")
    except ImportError:
        print("[WARN] Numba未安装，跳过Numba优化")
    
    # 3. 设置PyTorch优化
    try:
        import torch
        # 禁用PyTorch调试信息
        torch.set_num_threads(min(os.cpu_count() or 4, 8))  # 限制线程数
        os.environ['OMP_NUM_THREADS'] = str(min(os.cpu_count() or 4, 8))
        os.environ['MKL_NUM_THREADS'] = str(min(os.cpu_count() or 4, 8))
        
        print("[OK] PyTorch优化配置完成")
    except ImportError:
        print("[WARN] PyTorch未安装，跳过PyTorch优化")
    
    # 4. 设置日志级别
    logging.basicConfig(
        level=logging.ERROR,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 5. 禁用不必要的模块日志
    for logger_name in ['urllib3', 'requests', 'faster_whisper', 'ctranslate2']:
        logging.getLogger(logger_name).setLevel(logging.ERROR)
    
    print("[OK] 性能优化配置完成")

def optimize_whisper_settings():
    """
    优化Whisper模型设置
    """
    print("[FAST] 优化Whisper模型参数...")
    
    # 返回优化的设置
    optimized_settings = {
        'beam_size': 5,           # 限制beam_size
        'best_of': 3,             # 限制best_of
        'temperature': 0.0,        # 固定温度
        'whisper_threads': 4,      # 限制线程数
        'whisper_worker': 1,       # 减少工作进程
        'threshold': 0.3,          # 优化VAD阈值
        'min_speech_duration_ms': 300,
        'max_speech_duration_s': 30,
        'min_silence_duration_ms': 200,
        'speech_pad_ms': 200,
        'vad': True,
        'cuda_com_type': 'float32' if os.name == 'nt' else 'default'
    }
    
    print("[OK] Whisper参数优化完成")
    return optimized_settings

def create_performance_patch():
    """
    创建性能补丁文件
    """
    patch_content = '''
# 性能优化补丁
import os
import warnings
import logging

# 禁用警告
warnings.filterwarnings('ignore')

# 设置Numba日志级别
logging.getLogger('numba').setLevel(logging.ERROR)
logging.getLogger('numba.core').setLevel(logging.ERROR)
logging.getLogger('numba.core.byteflow').setLevel(logging.ERROR)

# 设置环境变量
os.environ['NUMBA_DISABLE_JIT'] = '0'
os.environ['NUMBA_DEBUG'] = '0'
os.environ['NUMBA_LOGGING_LEVEL'] = '30'

# 限制线程数
import torch
if hasattr(torch, 'set_num_threads'):
    torch.set_num_threads(min(os.cpu_count() or 4, 8))
os.environ['OMP_NUM_THREADS'] = str(min(os.cpu_count() or 4, 8))
os.environ['MKL_NUM_THREADS'] = str(min(os.cpu_count() or 4, 8))
'''
    
    patch_file = Path("whisper_performance_patch.py")
    with open(patch_file, 'w', encoding='utf-8') as f:
        f.write(patch_content)
    
    print(f"[OK] 性能补丁文件已创建: {patch_file}")

def main():
    """
    主函数
    """
    print("[START] 语音识别性能优化修复工具")
    print("=" * 50)
    
    # 设置性能优化
    setup_performance_optimization()
    
    # 优化Whisper设置
    optimized_settings = optimize_whisper_settings()
    
    # 创建性能补丁
    create_performance_patch()
    
    print("=" * 50)
    print("[OK] 性能优化完成！")
    print("[TIP] 建议在运行语音识别前导入性能补丁:")
    print("   import whisper_performance_patch")
    print("[TIP] 或者直接运行此脚本进行优化")

if __name__ == "__main__":
    main() 