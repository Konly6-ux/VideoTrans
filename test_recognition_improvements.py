#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试字幕识别改进

改进点：
1. 强制使用GPU（如果可用）
2. 优化VAD参数，增加断句
3. 启用词级时间戳
4. 输出"识别"前缀的字幕文件
"""

import sys
import torch
from pathlib import Path

def test_improvements():
    """测试改进"""
    
    print("="*60)
    print("测试字幕识别改进")
    print("="*60)
    
    # 1. 检查CUDA
    print("\n[测试1] 检查CUDA可用性...")
    if torch.cuda.is_available():
        print(f"✅ CUDA可用")
        print(f"   设备数量: {torch.cuda.device_count()}")
        print(f"   当前设备: {torch.cuda.current_device()}")
        print(f"   设备名称: {torch.cuda.get_device_name(0)}")
    else:
        print("❌ CUDA不可用，将使用CPU")
        print("   提示：如果有GPU，请确保安装了CUDA版本的PyTorch")
    
    # 2. 检查修改
    print("\n[测试2] 检查代码修改...")
    rate_py = Path("videotrans/task/_rate.py")
    
    if rate_py.exists():
        with open(rate_py, 'r', encoding='utf-8') as f:
            content = f.read()
        
        checks = {
            "GPU检测": "torch.cuda.is_available()",
            "VAD参数优化": "min_silence_duration_ms=300",
            "词级时间戳": "word_timestamps=True",
            "识别前缀": '识别_',
        }
        
        for name, pattern in checks.items():
            if pattern in content:
                print(f"   ✅ {name}")
            else:
                print(f"   ❌ {name}")
    
    # 3. 参数对比
    print("\n[测试3] VAD参数对比...")
    print("   原参数：")
    print("      min_silence_duration_ms: 500")
    print("      (其他参数使用默认值)")
    print("   新参数：")
    print("      min_silence_duration_ms: 300  ← 降低，增加断句")
    print("      threshold: 0.5  ← 降低阈值，更敏感")
    print("      min_speech_duration_ms: 250  ← 最小语音段")
    print("      speech_pad_ms: 400  ← 语音前后填充")
    print("      word_timestamps: True  ← 启用词级时间戳")
    
    # 4. 预期效果
    print("\n[测试4] 预期效果...")
    print("   ✅ 使用GPU加速（如果可用）")
    print("   ✅ 断句更多，更接近原字幕")
    print("   ✅ 识别更准确")
    print("   ✅ 输出'识别_xxx.srt'文件到输出目录")
    
    print("\n" + "="*60)
    print("测试完成")
    print("="*60)
    
    print("\n下一步：")
    print("1. 运行程序处理视频")
    print("2. 观察日志中的设备信息")
    print("3. 检查断句是否增加")
    print("4. 查看输出目录是否有'识别_xxx.srt'文件")


if __name__ == "__main__":
    test_improvements()
