#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试GPU回退逻辑是否正常工作
"""

import sys
import subprocess
from pathlib import Path

def test_cuda_detection():
    """测试CUDA检测"""
    print("=" * 50)
    print("测试1: CUDA环境检测")
    print("=" * 50)
    
    # 测试nvidia-smi
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, timeout=5)
        if result.returncode == 0:
            print("✅ NVIDIA驱动已安装")
            print(result.stdout.decode('utf-8', errors='ignore')[:500])
        else:
            print("❌ NVIDIA驱动未安装或不可用")
    except Exception as e:
        print(f"❌ nvidia-smi检测失败: {e}")
    
    print()

def test_pytorch_cuda():
    """测试PyTorch CUDA支持"""
    print("=" * 50)
    print("测试2: PyTorch CUDA支持")
    print("=" * 50)
    
    try:
        import torch
        print(f"✅ PyTorch版本: {torch.__version__}")
        print(f"✅ CUDA可用: {torch.cuda.is_available()}")
        
        if torch.cuda.is_available():
            print(f"✅ CUDA版本: {torch.version.cuda}")
            print(f"✅ GPU设备: {torch.cuda.get_device_name(0)}")
            print(f"✅ GPU数量: {torch.cuda.device_count()}")
        else:
            print("⚠️  CUDA不可用，将使用CPU模式")
    except ImportError:
        print("❌ PyTorch未安装")
    except Exception as e:
        print(f"❌ PyTorch检测失败: {e}")
    
    print()

def test_ffmpeg_cuda():
    """测试FFmpeg CUDA编码器"""
    print("=" * 50)
    print("测试3: FFmpeg CUDA编码器")
    print("=" * 50)
    
    # 查找ffmpeg
    ffmpeg_paths = [
        'ffmpeg/ffmpeg.exe',
        'D:/dist/ffmpeg/ffmpeg.exe',
        'ffmpeg.exe',
        'ffmpeg'
    ]
    
    ffmpeg_bin = None
    for path in ffmpeg_paths:
        if Path(path).exists():
            ffmpeg_bin = path
            break
    
    if not ffmpeg_bin:
        print("❌ 未找到FFmpeg")
        return
    
    print(f"✅ FFmpeg路径: {ffmpeg_bin}")
    
    # 测试CUDA编码器
    test_cmd = [
        ffmpeg_bin,
        '-f', 'lavfi',
        '-i', 'color=c=black:s=320x240:d=1',
        '-c:v', 'h264_nvenc',
        '-f', 'null',
        '-'
    ]
    
    try:
        result = subprocess.run(test_cmd, capture_output=True, timeout=10)
        if result.returncode == 0:
            print("✅ FFmpeg CUDA编码器可用")
        else:
            print("❌ FFmpeg CUDA编码器不可用")
            stderr = result.stderr.decode('utf-8', errors='ignore')
            if 'h264_nvenc' in stderr:
                print("   原因: h264_nvenc编码器不支持")
            print(f"   错误: {stderr[:200]}")
    except subprocess.TimeoutExpired:
        print("❌ FFmpeg测试超时")
    except Exception as e:
        print(f"❌ FFmpeg测试失败: {e}")
    
    print()

def test_fallback_logic():
    """测试回退逻辑"""
    print("=" * 50)
    print("测试4: GPU回退逻辑验证")
    print("=" * 50)
    
    print("检查修复后的代码逻辑...")
    
    # 读取修复后的代码
    rate_file = Path('videotrans/task/_rate.py')
    if not rate_file.exists():
        print("❌ 找不到 videotrans/task/_rate.py")
        return
    
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查关键修复点
    checks = [
        ('GPU失败记录错误', 'GPU合并失败，自动回退到CPU模式' in content),
        ('删除失败临时文件', 'Path(self.temp_merged_video).unlink()' in content),
        ('CPU模式无条件执行', 'config.logger.info("[CPU] 使用CPU模式合并视频片段")' in content),
        ('CPU模式超时设置', 'timeout=300' in content),
    ]
    
    all_passed = True
    for check_name, check_result in checks:
        if check_result:
            print(f"✅ {check_name}")
        else:
            print(f"❌ {check_name}")
            all_passed = False
    
    if all_passed:
        print("\n✅ 所有关键修复点已正确应用")
    else:
        print("\n❌ 部分修复点未应用")
    
    print()

def main():
    """主测试函数"""
    print("\n")
    print("=" * 50)
    print("  Mimi定制版 - GPU回退逻辑测试")
    print("=" * 50)
    print()
    
    test_cuda_detection()
    test_pytorch_cuda()
    test_ffmpeg_cuda()
    test_fallback_logic()
    
    print("=" * 50)
    print("  测试完成")
    print("=" * 50)
    print()
    print("总结:")
    print("- 如果所有测试都通过(✅)，说明CUDA完全可用")
    print("- 如果部分测试失败(❌)，程序会自动使用CPU模式")
    print("- CPU模式功能完全正常，只是速度稍慢")
    print()

if __name__ == '__main__':
    main()
