#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUDA加速测试脚本
用于验证Faster-Whisper是否真正启用了GPU加速
"""

import time
import sys
import os
from pathlib import Path

def test_cuda_acceleration():
    """测试CUDA加速是否正常工作"""
    print("🔥 VideoTrans CUDA加速测试")
    print("=" * 50)
    
    # 1. 检查PyTorch CUDA支持
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        print(f"PyTorch CUDA可用性: {'✅ 可用' if cuda_available else '❌ 不可用'}")
        
        if cuda_available:
            print(f"CUDA版本: {torch.version.cuda}")
            print(f"GPU数量: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                name = torch.cuda.get_device_name(i)
                memory = torch.cuda.get_device_properties(i).total_memory // (1024**3)
                print(f"  GPU {i}: {name} ({memory}GB)")
        
    except ImportError:
        print("❌ PyTorch未安装")
        return False
    
    print("\n" + "=" * 50)
    
    # 2. 检查Faster-Whisper
    try:
        from faster_whisper import WhisperModel
        print("✅ Faster-Whisper已安装")
    except ImportError:
        print("❌ Faster-Whisper未安装")
        return False
    
    # 3. 创建测试音频（如果不存在）
    test_audio = "test_audio.wav"
    if not os.path.exists(test_audio):
        print("🎵 创建测试音频...")
        try:
            import numpy as np
            from scipy.io import wavfile
            
            # 生成10秒的测试音频
            sample_rate = 16000
            duration = 10
            t = np.linspace(0, duration, sample_rate * duration, False)
            frequency = 440  # A音符
            audio_data = np.sin(2 * np.pi * frequency * t) * 0.3
            audio_data = (audio_data * 32767).astype(np.int16)
            
            wavfile.write(test_audio, sample_rate, audio_data)
            print(f"✅ 测试音频已创建: {test_audio}")
        except ImportError:
            print("❌ 无法创建测试音频，需要scipy库")
            print("💡 请安装: pip install scipy")
            return False
    
    print("\n" + "=" * 50)
    
    # 4. 测试CPU vs GPU性能
    models_to_test = ["tiny", "base"]
    
    for model_name in models_to_test:
        print(f"\n🧪 测试模型: {model_name}")
        print("-" * 30)
        
        # CPU测试
        print("🔄 CPU模式测试...")
        try:
            start_time = time.time()
            model_cpu = WhisperModel(
                model_name,
                device="cpu",
                compute_type="int8"  # CPU优化类型
            )
            segments, info = model_cpu.transcribe(test_audio)
            list(segments)  # 消耗迭代器
            cpu_time = time.time() - start_time
            print(f"✅ CPU处理时间: {cpu_time:.2f}秒")
        except Exception as e:
            print(f"❌ CPU测试失败: {e}")
            cpu_time = float('inf')
        
        # GPU测试（如果可用）
        if cuda_available:
            print("🚀 GPU模式测试...")
            try:
                start_time = time.time()
                model_gpu = WhisperModel(
                    model_name,
                    device="cuda",
                    compute_type="float16"  # GPU优化类型
                )
                segments, info = model_gpu.transcribe(test_audio)
                list(segments)  # 消耗迭代器
                gpu_time = time.time() - start_time
                print(f"✅ GPU处理时间: {gpu_time:.2f}秒")
                
                # 计算加速比
                if cpu_time < float('inf'):
                    speedup = cpu_time / gpu_time
                    print(f"🎯 加速倍数: {speedup:.2f}x")
                    
                    if speedup > 1.5:
                        print("🎉 GPU加速效果良好！")
                    elif speedup > 1.1:
                        print("✅ GPU加速有效果")
                    else:
                        print("⚠️ GPU加速效果不明显，可能存在配置问题")
                        
            except Exception as e:
                print(f"❌ GPU测试失败: {e}")
                print("💡 这可能是cuBLAS库缺失或CUDA配置问题")
        else:
            print("⏭️ 跳过GPU测试（CUDA不可用）")
    
    print("\n" + "=" * 50)
    print("🏁 测试完成！")
    
    # 清理测试文件
    if os.path.exists(test_audio):
        os.remove(test_audio)
        print(f"🧹 已清理测试文件: {test_audio}")
    
    return True

if __name__ == "__main__":
    try:
        test_cuda_acceleration()
    except KeyboardInterrupt:
        print("\n\n⏹️ 测试被用户中断")
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc() 