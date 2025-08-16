#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语音识别性能测试脚本
验证修复后的性能提升效果
"""

import os
import sys
import time
import logging
import warnings
from pathlib import Path

# 应用性能优化
def apply_performance_optimization():
    """应用性能优化"""
    warnings.filterwarnings('ignore')
    logging.getLogger('numba').setLevel(logging.ERROR)
    logging.getLogger('numba.core').setLevel(logging.ERROR)
    logging.getLogger('numba.core.byteflow').setLevel(logging.ERROR)
    
    os.environ['NUMBA_DISABLE_JIT'] = '0'
    os.environ['NUMBA_DEBUG'] = '0'
    os.environ['NUMBA_LOGGING_LEVEL'] = '30'
    
    try:
        import torch
        if hasattr(torch, 'set_num_threads'):
            torch.set_num_threads(min(os.cpu_count() or 4, 8))
        os.environ['OMP_NUM_THREADS'] = str(min(os.cpu_count() or 4, 8))
        os.environ['MKL_NUM_THREADS'] = str(min(os.cpu_count() or 4, 8))
    except ImportError:
        pass

def test_whisper_performance():
    """测试Whisper性能"""
    print("🧪 开始语音识别性能测试...")
    
    # 应用性能优化
    apply_performance_optimization()
    
    try:
        from faster_whisper import WhisperModel
        
        # 测试音频文件
        test_audio = "test_files/test_speech.wav"
        if not os.path.exists(test_audio):
            print(f"[WARN] 测试音频文件不存在: {test_audio}")
            print("[TIP] 请确保test_files目录下有test_speech.wav文件")
            return False
        
        print(f"📁 使用测试音频: {test_audio}")
        
        # 加载模型
        print("[REFRESH] 正在加载模型...")
        start_time = time.time()
        
        model = WhisperModel(
            "base",  # 使用较小的模型进行测试
            device="cpu",
            compute_type="float32",
            num_workers=1,
            cpu_threads=4,
            local_files_only=False
        )
        
        load_time = time.time() - start_time
        print(f"[OK] 模型加载完成，耗时: {load_time:.2f}秒")
        
        # 进行语音识别
        print("[MICROPHONE] 开始语音识别...")
        start_time = time.time()
        
        segments, info = model.transcribe(
            test_audio,
            beam_size=5,
            best_of=3,
            temperature=0.0,
            vad_filter=True,
            word_timestamps=True
        )
        
        # 强制处理所有segments
        segments_list = list(segments)
        
        recognition_time = time.time() - start_time
        print(f"[OK] 语音识别完成，耗时: {recognition_time:.2f}秒")
        print(f"[STATS] 识别到 {len(segments_list)} 个片段")
        
        # 输出前几个片段
        for i, segment in enumerate(segments_list[:3]):
            print(f"片段 {i+1}: {segment.text}")
        
        # 性能评估
        if recognition_time < 60:  # 少于1分钟
            print("[SUCCESS] 性能测试通过！语音识别速度正常")
            return True
        elif recognition_time < 300:  # 少于5分钟
            print("[WARN] 性能测试警告！语音识别速度较慢，但可接受")
            return True
        else:
            print("[ERROR] 性能测试失败！语音识别速度过慢")
            return False
            
    except Exception as e:
        print(f"[ERROR] 测试失败: {e}")
        return False

def main():
    """主函数"""
    print("[START] 语音识别性能测试工具")
    print("=" * 50)
    
    # 检查测试文件
    test_files_dir = Path("test_files")
    if not test_files_dir.exists():
        test_files_dir.mkdir(exist_ok=True)
        print("📁 创建test_files目录")
    
    # 运行性能测试
    success = test_whisper_performance()
    
    print("=" * 50)
    if success:
        print("[OK] 性能测试完成，修复效果良好！")
    else:
        print("[ERROR] 性能测试失败，需要进一步优化")
    
    print("[TIP] 如果测试失败，请检查:")
    print("   1. 网络连接是否正常")
    print("   2. 模型文件是否正确下载")
    print("   3. 系统资源是否充足")

if __name__ == "__main__":
    main() 