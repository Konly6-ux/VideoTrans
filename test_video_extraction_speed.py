#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视频片段提取性能测试脚本

用于验证GPU加速优化的效果
"""

import time
import subprocess
from pathlib import Path

def test_extraction_speed(video_file: str, start_sec: float, duration_sec: float, output_dir: str = "test_output"):
    """
    测试视频片段提取速度
    
    Args:
        video_file: 输入视频文件路径
        start_sec: 开始时间（秒）
        duration_sec: 持续时间（秒）
        output_dir: 输出目录
    """
    
    # 创建输出目录
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("视频片段提取性能测试")
    print("=" * 60)
    print(f"输入视频: {video_file}")
    print(f"提取片段: {start_sec}s - {start_sec + duration_sec}s")
    print()
    
    # 测试1: CPU模式（优化前）
    print("测试1: CPU模式（优化前）")
    print("-" * 60)
    
    cpu_output = output_path / "test_cpu.mp4"
    cpu_cmd = [
        'ffmpeg', '-y',
        '-i', video_file,
        '-ss', str(start_sec),
        '-t', str(duration_sec),
        '-c:v', 'libx264',
        '-preset', 'ultrafast',
        '-crf', '28',
        '-an',
        str(cpu_output)
    ]
    
    cpu_start = time.time()
    try:
        result = subprocess.run(cpu_cmd, capture_output=True, text=True, timeout=120)
        cpu_elapsed = time.time() - cpu_start
        
        if result.returncode == 0 and cpu_output.exists():
            print(f"✅ CPU模式成功")
            print(f"⏱️  耗时: {cpu_elapsed:.2f}秒")
            print(f"📁 输出: {cpu_output}")
        else:
            print(f"❌ CPU模式失败")
            print(f"错误: {result.stderr}")
            cpu_elapsed = None
    except Exception as e:
        print(f"❌ CPU模式异常: {e}")
        cpu_elapsed = None
    
    print()
    
    # 测试2: GPU模式（优化后）
    print("测试2: GPU模式（优化后）")
    print("-" * 60)
    
    gpu_output = output_path / "test_gpu.mp4"
    gpu_cmd = [
        'ffmpeg', '-y',
        '-hwaccel', 'cuda',
        '-hwaccel_output_format', 'cuda',
        '-ss', str(start_sec),
        '-i', video_file,
        '-t', str(duration_sec),
        '-c:v', 'h264_nvenc',
        '-preset', 'p1',
        '-tune', 'hq',
        '-rc', 'vbr',
        '-cq', '28',
        '-b:v', '5M',
        '-maxrate', '10M',
        '-bufsize', '10M',
        '-an',
        str(gpu_output)
    ]
    
    gpu_start = time.time()
    try:
        result = subprocess.run(gpu_cmd, capture_output=True, text=True, timeout=120)
        gpu_elapsed = time.time() - gpu_start
        
        if result.returncode == 0 and gpu_output.exists():
            print(f"✅ GPU模式成功")
            print(f"⏱️  耗时: {gpu_elapsed:.2f}秒")
            print(f"📁 输出: {gpu_output}")
        else:
            print(f"❌ GPU模式失败")
            print(f"错误: {result.stderr}")
            gpu_elapsed = None
    except Exception as e:
        print(f"❌ GPU模式异常: {e}")
        gpu_elapsed = None
    
    print()
    
    # 测试3: GPU模式（-ss前置优化）
    print("测试3: GPU模式 + -ss前置优化（最优）")
    print("-" * 60)
    
    gpu_opt_output = output_path / "test_gpu_optimized.mp4"
    gpu_opt_cmd = [
        'ffmpeg', '-y',
        '-hwaccel', 'cuda',
        '-hwaccel_output_format', 'cuda',
        '-ss', str(start_sec),  # -ss前置
        '-i', video_file,
        '-t', str(duration_sec),
        '-c:v', 'h264_nvenc',
        '-preset', 'p1',
        '-tune', 'hq',
        '-rc', 'vbr',
        '-cq', '28',
        '-b:v', '5M',
        '-maxrate', '10M',
        '-bufsize', '10M',
        '-an',
        str(gpu_opt_output)
    ]
    
    gpu_opt_start = time.time()
    try:
        result = subprocess.run(gpu_opt_cmd, capture_output=True, text=True, timeout=120)
        gpu_opt_elapsed = time.time() - gpu_opt_start
        
        if result.returncode == 0 and gpu_opt_output.exists():
            print(f"✅ GPU优化模式成功")
            print(f"⏱️  耗时: {gpu_opt_elapsed:.2f}秒")
            print(f"📁 输出: {gpu_opt_output}")
        else:
            print(f"❌ GPU优化模式失败")
            print(f"错误: {result.stderr}")
            gpu_opt_elapsed = None
    except Exception as e:
        print(f"❌ GPU优化模式异常: {e}")
        gpu_opt_elapsed = None
    
    print()
    
    # 性能对比
    print("=" * 60)
    print("性能对比总结")
    print("=" * 60)
    
    if cpu_elapsed and gpu_elapsed:
        speedup = cpu_elapsed / gpu_elapsed
        print(f"CPU模式:        {cpu_elapsed:.2f}秒")
        print(f"GPU模式:        {gpu_elapsed:.2f}秒")
        if gpu_opt_elapsed:
            print(f"GPU优化模式:    {gpu_opt_elapsed:.2f}秒")
            speedup_opt = cpu_elapsed / gpu_opt_elapsed
            print(f"\n🚀 GPU加速提升:  {speedup:.2f}x")
            print(f"🚀 GPU优化提升:  {speedup_opt:.2f}x")
        else:
            print(f"\n🚀 提速比:       {speedup:.2f}x")
    elif gpu_elapsed:
        print(f"GPU模式:        {gpu_elapsed:.2f}秒")
        if gpu_opt_elapsed:
            print(f"GPU优化模式:    {gpu_opt_elapsed:.2f}秒")
    elif cpu_elapsed:
        print(f"CPU模式:        {cpu_elapsed:.2f}秒")
    else:
        print("❌ 所有测试都失败了")
    
    print()
    
    # 41片段预估
    if gpu_opt_elapsed:
        estimated_time = gpu_opt_elapsed * 41
        print(f"📊 41片段预估总时间: {estimated_time:.1f}秒 ({estimated_time/60:.1f}分钟)")
    elif gpu_elapsed:
        estimated_time = gpu_elapsed * 41
        print(f"📊 41片段预估总时间: {estimated_time:.1f}秒 ({estimated_time/60:.1f}分钟)")
    elif cpu_elapsed:
        estimated_time = cpu_elapsed * 41
        print(f"📊 41片段预估总时间: {estimated_time:.1f}秒 ({estimated_time/60:.1f}分钟)")
    
    print("=" * 60)


def check_gpu_support():
    """检查GPU支持"""
    print("检查GPU支持...")
    print("-" * 60)
    
    # 检查NVIDIA驱动
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ NVIDIA驱动正常")
            # 提取GPU信息
            for line in result.stdout.split('\n'):
                if 'NVIDIA' in line or 'GeForce' in line or 'RTX' in line:
                    print(f"   {line.strip()}")
        else:
            print("❌ NVIDIA驱动不可用")
            return False
    except Exception as e:
        print(f"❌ nvidia-smi命令失败: {e}")
        return False
    
    # 检查FFmpeg CUDA支持
    try:
        result = subprocess.run(['ffmpeg', '-hide_banner', '-encoders'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0 and 'h264_nvenc' in result.stdout:
            print("✅ FFmpeg支持h264_nvenc编码器")
            return True
        else:
            print("❌ FFmpeg不支持h264_nvenc编码器")
            return False
    except Exception as e:
        print(f"❌ FFmpeg检查失败: {e}")
        return False


if __name__ == "__main__":
    import sys
    
    print()
    print("🎬 视频片段提取性能测试工具")
    print()
    
    # 检查GPU支持
    gpu_supported = check_gpu_support()
    print()
    
    if not gpu_supported:
        print("⚠️  警告: GPU加速不可用，只能测试CPU模式")
        print()
    
    # 获取测试视频文件
    if len(sys.argv) > 1:
        video_file = sys.argv[1]
    else:
        print("请提供测试视频文件路径:")
        print("用法: python test_video_extraction_speed.py <video_file>")
        print()
        print("示例: python test_video_extraction_speed.py D:/test_video.mp4")
        sys.exit(1)
    
    if not Path(video_file).exists():
        print(f"❌ 错误: 视频文件不存在: {video_file}")
        sys.exit(1)
    
    # 运行测试
    test_extraction_speed(
        video_file=video_file,
        start_sec=10.0,  # 从10秒开始
        duration_sec=3.0  # 提取3秒
    )
