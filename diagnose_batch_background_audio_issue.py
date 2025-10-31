#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量处理模式背景音丢失问题诊断和修复脚本

问题分析：
1. 从日志看，背景音提取逻辑存在，但在批量处理时可能出现视频文件混淆
2. 第一个视频正常，后续视频背景音丢失，说明是批量处理时的状态管理问题
3. 关键问题：_extract_background_audio_segment 方法在批量处理时可能使用了错误的视频文件

核心问题：
- 批量处理时，每个视频应该有独立的 original_video_path
- 但实际上可能所有视频都在使用第一个视频的路径
- 导致后续视频提取背景音时使用了错误的源文件
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

def diagnose_issue():
    """诊断问题"""
    print("=" * 80)
    print("批量处理背景音丢失问题诊断")
    print("=" * 80)
    
    print("\n问题分析：")
    print("1. 从日志看，只有第一个视频保留了完整的背景音")
    print("2. 后续视频的背景音区域完全丢失")
    print("3. 这表明批量处理时，视频文件路径管理存在问题")
    
    print("\n关键代码位置：")
    print("- videotrans/task/_rate.py: _extract_background_audio_segment()")
    print("- videotrans/task/_mult_video.py: MultVideo.run()")
    print("- videotrans/task/_only_one.py: Worker.run()")
    print("- videotrans/task/trans_create.py: align() 和 assembling()")
    
    print("\n核心问题：")
    print("1. PreciseSpeedRate 类的 original_video_path 在批量处理时可能被共享")
    print("2. 第一个视频设置了 original_video_path，后续视频可能仍在使用这个路径")
    print("3. 导致后续视频提取背景音时使用了第一个视频的音频")
    
    print("\n需要检查的关键点：")
    print("1. 每个视频是否有独立的 PreciseSpeedRate 实例")
    print("2. original_video_path 是否在每个实例中正确设置")
    print("3. 批量处理和单个处理的调用流程差异")
    
    return True

def check_rate_file():
    """检查 _rate.py 文件中的关键代码"""
    rate_file = project_root / "videotrans" / "task" / "_rate.py"
    
    if not rate_file.exists():
        print(f"\n❌ 找不到文件: {rate_file}")
        return False
    
    print(f"\n✅ 找到文件: {rate_file}")
    
    # 读取文件内容
    with open(rate_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查关键方法
    print("\n检查关键方法：")
    
    # 1. 检查 __init__ 方法
    if "def __init__" in content:
        print("✅ 找到 __init__ 方法")
        # 检查 original_video_path 初始化
        if "self.original_video_path = None" in content:
            print("  ✅ original_video_path 已初始化为 None")
        else:
            print("  ⚠️  original_video_path 可能未正确初始化")
    
    # 2. 检查 set_original_video_path 方法
    if "def set_original_video_path" in content:
        print("✅ 找到 set_original_video_path 方法")
    else:
        print("❌ 缺少 set_original_video_path 方法")
    
    # 3. 检查 _extract_background_audio_segment 方法
    if "def _extract_background_audio_segment" in content:
        print("✅ 找到 _extract_background_audio_segment 方法")
        
        # 检查是否使用 original_video_path
        if "self.original_video_path" in content:
            print("  ✅ 使用了 self.original_video_path")
        else:
            print("  ⚠️  可能未使用 self.original_video_path")
    
    return True

def check_trans_create_file():
    """检查 trans_create.py 文件中的关键代码"""
    trans_file = project_root / "videotrans" / "task" / "trans_create.py"
    
    if not trans_file.exists():
        print(f"\n❌ 找不到文件: {trans_file}")
        return False
    
    print(f"\n✅ 找到文件: {trans_file}")
    
    # 读取文件内容
    with open(trans_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 检查 align 方法
    print("\n检查 align 方法：")
    
    if "def align" in content:
        print("✅ 找到 align 方法")
        
        # 检查是否调用 set_original_video_path
        if "set_original_video_path" in content:
            print("  ✅ 调用了 set_original_video_path")
            
            # 检查传递的参数
            if "self.cfg['name']" in content:
                print("  ✅ 传递了 self.cfg['name'] 作为原始视频路径")
            else:
                print("  ⚠️  可能传递了错误的参数")
        else:
            print("  ❌ 未调用 set_original_video_path")
    
    return True

def check_batch_processing():
    """检查批量处理逻辑"""
    mult_file = project_root / "videotrans" / "task" / "_mult_video.py"
    only_file = project_root / "videotrans" / "task" / "_only_one.py"
    
    print("\n检查批量处理逻辑：")
    
    # 检查 _mult_video.py
    if mult_file.exists():
        print(f"✅ 找到批量处理文件: {mult_file}")
        with open(mult_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否为每个视频创建独立的 TransCreate 实例
        if "TransCreate(copy.deepcopy(self.cfg), it)" in content:
            print("  ✅ 为每个视频创建独立的 TransCreate 实例")
        else:
            print("  ⚠️  可能共享了 TransCreate 实例")
    
    # 检查 _only_one.py
    if only_file.exists():
        print(f"✅ 找到单个处理文件: {only_file}")
        with open(only_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否为每个视频创建独立的 TransCreate 实例
        if "TransCreate(copy.deepcopy(self.cfg), obj)" in content:
            print("  ✅ 为每个视频创建独立的 TransCreate 实例")
        else:
            print("  ⚠️  可能共享了 TransCreate 实例")
    
    return True

def provide_solution():
    """提供解决方案"""
    print("\n" + "=" * 80)
    print("解决方案")
    print("=" * 80)
    
    print("\n问题根源：")
    print("在批量处理时，虽然每个视频都创建了独立的 TransCreate 实例，")
    print("但 PreciseSpeedRate 实例可能在某些情况下共享了状态，")
    print("特别是 original_video_path 可能没有在每个实例中正确设置。")
    
    print("\n修复方案：")
    print("1. 确保每个 PreciseSpeedRate 实例都有独立的 original_video_path")
    print("2. 在 align() 方法中，必须调用 rate_inst.set_original_video_path()")
    print("3. 在 _extract_background_audio_segment() 中，优先使用 self.original_video_path")
    print("4. 添加更多日志，追踪每个视频的处理过程")
    
    print("\n需要修改的文件：")
    print("1. videotrans/task/_rate.py")
    print("   - 确保 __init__ 中初始化 self.original_video_path = None")
    print("   - 确保 set_original_video_path() 方法存在且正确")
    print("   - 在 _extract_background_audio_segment() 中添加更多日志")
    
    print("\n2. videotrans/task/trans_create.py")
    print("   - 在 align() 方法中，确保调用 rate_inst.set_original_video_path(self.cfg['name'])")
    print("   - 添加日志记录当前处理的视频文件名")
    
    print("\n3. 添加批量处理专用日志")
    print("   - 在每个视频处理开始时，记录视频文件名和UUID")
    print("   - 在提取背景音时，记录使用的源视频文件")
    
    return True

def main():
    """主函数"""
    print("\n开始诊断...")
    
    # 1. 诊断问题
    diagnose_issue()
    
    # 2. 检查关键文件
    check_rate_file()
    check_trans_create_file()
    check_batch_processing()
    
    # 3. 提供解决方案
    provide_solution()
    
    print("\n" + "=" * 80)
    print("诊断完成")
    print("=" * 80)
    
    print("\n下一步：")
    print("1. 运行修复脚本: python fix_batch_background_audio.py")
    print("2. 测试批量处理功能")
    print("3. 检查日志，确认每个视频都使用了正确的源文件")

if __name__ == "__main__":
    main()
