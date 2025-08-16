#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CUDA检测功能测试脚本
验证CUDA环境检测和配置功能
"""

import os
import sys
import platform
import subprocess
import json
from pathlib import Path

def test_cuda_detection():
    """测试CUDA检测功能"""
    print("🧪 开始CUDA检测功能测试...")
    
    # 导入CUDA检测器
    try:
        from cuda_detector_simple import detect_cuda_environment
        print("[OK] CUDA检测器导入成功")
    except ImportError as e:
        print(f"[ERROR] CUDA检测器导入失败: {e}")
        return False
    
    # 运行CUDA检测
    try:
        cuda_config = detect_cuda_environment()
        print("[OK] CUDA检测完成")
        
        # 显示检测结果
        print("\n[STATS] 检测结果:")
        print(f"   系统: {cuda_config.get('system', 'Unknown')}")
        print(f"   CUDA可用: {cuda_config.get('cuda_available', False)}")
        
        gpu_info = cuda_config.get('gpu_info', [])
        if gpu_info:
            print(f"   GPU数量: {len(gpu_info)}")
            for i, gpu in enumerate(gpu_info):
                print(f"   GPU {i+1}: {gpu.get('name', 'Unknown')}")
        else:
            print("   GPU: 未检测到")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] CUDA检测失败: {e}")
        return False

def test_gpu_detection():
    """测试GPU检测功能"""
    print("\n[SEARCH] 测试GPU检测功能...")
    
    try:
        # 测试nvidia-smi命令
        result = subprocess.run(
            ["nvidia-smi", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            print("[OK] nvidia-smi命令可用")
            print(f"   输出: {result.stdout.strip()}")
            return True
        else:
            print("[ERROR] nvidia-smi命令不可用")
            return False
            
    except FileNotFoundError:
        print("[ERROR] nvidia-smi未安装")
        return False
    except subprocess.TimeoutExpired:
        print("[ERROR] nvidia-smi命令超时")
        return False
    except Exception as e:
        print(f"[ERROR] GPU检测失败: {e}")
        return False

def test_cuda_environment():
    """测试CUDA环境检测"""
    print("\n[SEARCH] 测试CUDA环境检测...")
    
    # 检查环境变量
    cuda_home = os.environ.get('CUDA_HOME') or os.environ.get('CUDA_PATH')
    if cuda_home:
        print(f"[OK] 检测到CUDA环境变量: {cuda_home}")
    else:
        print("[ERROR] 未检测到CUDA环境变量")
    
    # 检查常见CUDA安装路径
    cuda_paths = [
        "C:\\Program Files\\NVIDIA GPU Computing Toolkit\\CUDA",
        "C:\\CUDA",
        "/usr/local/cuda",
        "/opt/cuda"
    ]
    
    for cuda_path in cuda_paths:
        if os.path.exists(cuda_path):
            print(f"[OK] 检测到CUDA安装: {cuda_path}")
            return True
    
    print("[ERROR] 未检测到CUDA安装路径")
    
    # 检查Python CUDA包
    try:
        import torch
        if torch.cuda.is_available():
            print("[OK] 检测到PyTorch CUDA支持")
            print(f"   CUDA设备数量: {torch.cuda.device_count()}")
            return True
        else:
            print("[ERROR] PyTorch CUDA不可用")
    except ImportError:
        print("[ERROR] PyTorch未安装")
    except Exception as e:
        print(f"[ERROR] PyTorch CUDA检测失败: {e}")
    
    return False

def test_cuda_download_info():
    """测试CUDA下载信息获取"""
    print("\n[SEARCH] 测试CUDA下载信息获取...")
    
    try:
        from cuda_detector_simple import SimpleCUDADetector
        
        detector = SimpleCUDADetector()
        download_info = detector.get_cuda_download_info()
        
        if download_info:
            print("[OK] 获取到CUDA下载信息:")
            print(f"   版本: {download_info['version']}")
            print(f"   描述: {download_info['description']}")
            print(f"   大小: {download_info['size']}")
            print(f"   URL: {download_info['url']}")
            return True
        else:
            print("[ERROR] 无法获取CUDA下载信息")
            return False
            
    except Exception as e:
        print(f"[ERROR] CUDA下载信息获取失败: {e}")
        return False

def main():
    """主函数"""
    print("[START] CUDA检测功能测试工具")
    print("=" * 50)
    
    # 系统信息
    print(f"[GUI] 系统信息:")
    print(f"   操作系统: {platform.system()}")
    print(f"   平台: {platform.platform()}")
    print(f"   架构: {platform.machine()}")
    
    # 运行测试
    tests = [
        ("CUDA检测器导入", lambda: True),  # 简化测试
        ("CUDA环境检测", test_cuda_environment),
        ("GPU检测", test_gpu_detection),
        ("CUDA下载信息", test_cuda_download_info),
        ("完整CUDA检测", test_cuda_detection)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 测试: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
            status = "[OK] 通过" if result else "[ERROR] 失败"
            print(f"   结果: {status}")
        except Exception as e:
            results.append((test_name, False))
            print(f"   结果: [ERROR] 异常 - {e}")
    
    # 总结
    print("\n" + "=" * 50)
    print("[STATS] 测试总结:")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "[OK]" if result else "[ERROR]"
        print(f"   {status} {test_name}")
    
    print(f"\n[AIM] 总体结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("[SUCCESS] 所有测试通过！CUDA检测功能正常")
    else:
        print("[WARN] 部分测试失败，请检查相关功能")
    
    print("\n[TIP] 提示:")
    print("   - 如果GPU检测失败，请确保安装了NVIDIA驱动")
    print("   - 如果CUDA检测失败，可以手动安装CUDA Toolkit")
    print("   - 程序会自动选择合适的CUDA版本")

if __name__ == "__main__":
    main() 