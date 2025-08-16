#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试CUDA自动配置功能
"""

import os
import sys
import subprocess
from pathlib import Path

def test_cuda_detection():
    """测试CUDA检测功能"""
    print("=== 测试CUDA检测功能 ===")
    
    try:
        import torch
        print(f"✅ PyTorch版本: {torch.__version__}")
        
        if torch.cuda.is_available():
            print("✅ CUDA可用")
            print(f"   GPU数量: {torch.cuda.device_count()}")
            for i in range(torch.cuda.device_count()):
                gpu_name = torch.cuda.get_device_name(i)
                gpu_memory = torch.cuda.get_device_properties(i).total_memory // (1024**3)
                print(f"   GPU {i}: {gpu_name} ({gpu_memory}GB)")
        else:
            print("❌ CUDA不可用")
            return False
            
    except ImportError:
        print("❌ PyTorch未安装")
        return False
    except Exception as e:
        print(f"❌ CUDA检测失败: {e}")
        return False
    
    return True

def test_nvidia_gpu():
    """测试NVIDIA GPU检测"""
    print("\n=== 测试NVIDIA GPU检测 ===")
    
    try:
        # 尝试运行nvidia-smi命令
        result = subprocess.run(['nvidia-smi', '--query-gpu=name', '--format=csv,noheader,nounits'], 
                              capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0 and result.stdout.strip():
            print("✅ 检测到NVIDIA GPU")
            gpu_names = result.stdout.strip().split('\n')
            for i, name in enumerate(gpu_names):
                print(f"   GPU {i}: {name}")
            return True
        else:
            print("❌ 未检测到NVIDIA GPU")
            return False
            
    except Exception as e:
        print(f"❌ GPU检测失败: {e}")
        return False

def test_cuda_config_scripts():
    """测试CUDA配置脚本是否存在"""
    print("\n=== 测试CUDA配置脚本 ===")
    
    cuda_folder = Path("cuda")
    if not cuda_folder.exists():
        print("❌ CUDA文件夹不存在")
        return False
    
    print(f"✅ CUDA文件夹存在: {cuda_folder}")
    
    # 查找配置脚本
    config_scripts = [
        cuda_folder / "一键完整配置.bat",
        cuda_folder / "一键修复所有问题.bat",
        cuda_folder / "CUDA环境检测修复工具.py",
        cuda_folder / "配音功能完整测试.py",
        cuda_folder / "完整环境修复.py"
    ]
    
    found_scripts = []
    for script in config_scripts:
        if script.exists():
            print(f"✅ 找到脚本: {script.name}")
            found_scripts.append(script)
        else:
            print(f"❌ 脚本不存在: {script.name}")
    
    return len(found_scripts) > 0

def test_cuda_config_execution():
    """测试CUDA配置脚本执行"""
    print("\n=== 测试CUDA配置脚本执行 ===")
    
    cuda_folder = Path("cuda")
    if not cuda_folder.exists():
        print("❌ CUDA文件夹不存在，跳过执行测试")
        return False
    
    # 查找一键配置脚本
    config_script = cuda_folder / "一键完整配置.bat"
    if not config_script.exists():
        print("❌ 一键配置脚本不存在，跳过执行测试")
        return False
    
    print(f"✅ 找到配置脚本: {config_script}")
    
    # 询问是否执行测试
    try:
        response = input("是否要测试执行CUDA配置脚本？(y/N): ").strip().lower()
        if response != 'y':
            print("跳过执行测试")
            return True
        
        print("🚀 开始执行CUDA配置脚本...")
        print("⚠️ 注意：这将实际执行配置过程，可能需要几分钟时间")
        
        # 切换到脚本目录
        original_dir = os.getcwd()
        os.chdir(cuda_folder)
        
        try:
            # 执行脚本
            process = subprocess.Popen(
                [str(config_script)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='replace',
                shell=True
            )
            
            # 实时读取输出
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    print(f"   {output.strip()}")
            
            # 等待进程完成
            return_code = process.wait()
            
            if return_code == 0:
                print("✅ CUDA配置脚本执行成功")
                return True
            else:
                print(f"❌ CUDA配置脚本执行失败，返回代码: {return_code}")
                return False
                
        finally:
            # 恢复原始目录
            os.chdir(original_dir)
            
    except KeyboardInterrupt:
        print("\n⚠️ 用户中断了测试")
        return False
    except Exception as e:
        print(f"❌ 执行测试失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🎯 CUDA自动配置功能测试")
    print("=" * 50)
    
    # 测试1: CUDA检测
    cuda_available = test_cuda_detection()
    
    # 测试2: NVIDIA GPU检测
    gpu_available = test_nvidia_gpu()
    
    # 测试3: CUDA配置脚本检查
    scripts_available = test_cuda_config_scripts()
    
    # 测试4: 配置脚本执行（可选）
    if scripts_available:
        execution_success = test_cuda_config_execution()
    else:
        execution_success = False
    
    # 输出测试结果
    print("\n" + "=" * 50)
    print("📊 测试结果总结:")
    print(f"   CUDA检测: {'✅ 通过' if cuda_available else '❌ 失败'}")
    print(f"   GPU检测: {'✅ 通过' if gpu_available else '❌ 失败'}")
    print(f"   配置脚本: {'✅ 通过' if scripts_available else '❌ 失败'}")
    print(f"   脚本执行: {'✅ 通过' if execution_success else '❌ 失败'}")
    
    # 给出建议
    print("\n💡 建议:")
    if not cuda_available and gpu_available:
        print("   • 检测到GPU但CUDA不可用，建议运行CUDA配置脚本")
    elif not gpu_available:
        print("   • 未检测到NVIDIA GPU，无法使用CUDA加速")
    elif cuda_available:
        print("   • CUDA环境正常，无需额外配置")
    
    if not scripts_available:
        print("   • CUDA配置脚本缺失，请确保cuda文件夹完整")
    
    print("\n🎉 测试完成！")

if __name__ == "__main__":
    main() 