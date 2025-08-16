#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试CUDA是否真的在工作
"""

import os
import sys
import platform

def test_cuda_availability():
    """测试CUDA可用性"""
    print("[SEARCH] 测试CUDA可用性...")
    
    try:
        import torch
        print(f"[OK] PyTorch版本: {torch.__version__}")
        
        if torch.cuda.is_available():
            print("[OK] PyTorch CUDA可用")
            print(f"🎮 GPU数量: {torch.cuda.device_count()}")
            
            for i in range(torch.cuda.device_count()):
                gpu_name = torch.cuda.get_device_name(i)
                gpu_memory = torch.cuda.get_device_properties(i).total_memory / 1024**3
                print(f"   GPU {i}: {gpu_name} ({gpu_memory:.1f}GB)")
            
            # 测试CUDA计算
            print("🧪 测试CUDA计算...")
            device = torch.device('cuda:0')
            x = torch.randn(1000, 1000).to(device)
            y = torch.randn(1000, 1000).to(device)
            z = torch.mm(x, y)
            print("[OK] CUDA矩阵乘法测试通过")
            
            return True
        else:
            print("[ERROR] PyTorch CUDA不可用")
            return False
            
    except ImportError:
        print("[ERROR] PyTorch未安装")
        return False
    except Exception as e:
        print(f"[ERROR] CUDA测试失败: {e}")
        return False

def test_whisper_cuda():
    """测试Whisper CUDA支持"""
    print("\n[SEARCH] 测试Whisper CUDA支持...")
    
    try:
        import whisper
        print(f"[OK] Whisper版本: {whisper.__version__}")
        
        # 检查是否有CUDA支持的模型
        models = whisper.available_models()
        print(f"[PACKAGE] 可用模型: {models}")
        
        # 尝试加载小模型测试
        print("🧪 测试模型加载...")
        model = whisper.load_model("tiny")
        print("[OK] Whisper模型加载成功")
        
        return True
        
    except ImportError:
        print("[ERROR] Whisper未安装")
        return False
    except Exception as e:
        print(f"[ERROR] Whisper测试失败: {e}")
        return False

def test_faster_whisper():
    """测试Faster-Whisper CUDA支持"""
    print("\n[SEARCH] 测试Faster-Whisper CUDA支持...")
    
    try:
        from faster_whisper import WhisperModel
        print("[OK] Faster-Whisper已安装")
        
        # 测试模型加载
        print("🧪 测试Faster-Whisper模型加载...")
        model = WhisperModel("tiny", device="cuda", compute_type="float16")
        print("[OK] Faster-Whisper CUDA模型加载成功")
        
        return True
        
    except ImportError:
        print("[ERROR] Faster-Whisper未安装")
        return False
    except Exception as e:
        print(f"[ERROR] Faster-Whisper测试失败: {e}")
        return False

def main():
    """主函数"""
    print("[START] CUDA功能测试")
    print("=" * 50)
    
    # 设置环境变量
    os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
    os.environ['TOKENIZERS_PARALLELISM'] = 'false'
    
    if platform.system() == "Windows":
        os.environ["CUDA_LAUNCH_BLOCKING"] = "1"
        os.environ["TORCH_USE_CUDA_DSA"] = "1"
    
    # 测试CUDA可用性
    cuda_ok = test_cuda_availability()
    
    # 测试Whisper
    whisper_ok = test_whisper_cuda()
    
    # 测试Faster-Whisper
    faster_whisper_ok = test_faster_whisper()
    
    # 总结
    print("\n" + "=" * 50)
    print("[STATS] 测试结果总结:")
    print(f"   CUDA可用性: {'[OK]' if cuda_ok else '[ERROR]'}")
    print(f"   Whisper支持: {'[OK]' if whisper_ok else '[ERROR]'}")
    print(f"   Faster-Whisper支持: {'[OK]' if faster_whisper_ok else '[ERROR]'}")
    
    if cuda_ok and (whisper_ok or faster_whisper_ok):
        print("\n[SUCCESS] CUDA环境配置成功！程序将使用GPU加速")
    else:
        print("\n[WARN] CUDA环境配置不完整，程序将使用CPU模式")
    
    return cuda_ok and (whisper_ok or faster_whisper_ok)

if __name__ == "__main__":
    try:
        success = main()
        if success:
            print("\n[OK] 所有测试通过")
        else:
            print("\n[ERROR] 部分测试失败")
    except Exception as e:
        print(f"\n[ERROR] 测试异常: {e}") 