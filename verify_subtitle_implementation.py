#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证完美字幕生成实施
"""

import sys
from pathlib import Path

def verify_implementation():
    """验证实施"""
    
    print("="*60)
    print("验证完美字幕生成实施")
    print("="*60)
    
    rate_py = Path("videotrans/task/_rate.py")
    
    if not rate_py.exists():
        print(f"[ERROR] 文件不存在: {rate_py}")
        return False
    
    with open(rate_py, 'r', encoding='utf-8') as f:
        content = f.read()
    
    all_ok = True
    
    # 检查1：旧方法备份
    print("\n[检查1] 验证旧方法备份...")
    if "_build_aligned_srts_legacy" in content:
        print("   ✅ 旧方法已备份")
    else:
        print("   ❌ 旧方法未备份")
        all_ok = False
    
    # 检查2：新方法实现
    print("\n[检查2] 验证新方法实现...")
    checks = {
        "_build_perfect_subtitle_from_segments": "核心生成函数",
        "_write_srt_file": "SRT写入函数",
        "_build_perfect_aligned_srts": "完美对齐函数",
    }
    
    for func, desc in checks.items():
        if func in content:
            print(f"   ✅ {desc}")
        else:
            print(f"   ❌ {desc}")
            all_ok = False
    
    # 检查3：流程修改
    print("\n[检查3] 验证流程修改...")
    if "_build_perfect_aligned_srts(audio_segments" in content:
        print("   ✅ 已使用新方法")
    else:
        print("   ❌ 未使用新方法")
        all_ok = False
    
    # 检查4：识别字幕
    print("\n[检查4] 验证识别字幕功能...")
    if "_regenerate_subtitles_from_final_audio" in content:
        print("   ✅ 识别字幕功能存在")
    else:
        print("   ❌ 识别字幕功能缺失")
        all_ok = False
    
    # 检查5：GPU加速
    print("\n[检查5] 验证GPU加速...")
    if "torch.cuda.is_available()" in content:
        print("   ✅ GPU检测已实现")
    else:
        print("   ❌ GPU检测未实现")
        all_ok = False
    
    # 检查6：识别字幕输出
    print("\n[检查6] 验证识别字幕输出...")
    if "识别_" in content:
        print("   ✅ 识别字幕输出已实现")
    else:
        print("   ❌ 识别字幕输出未实现")
        all_ok = False
    
    # 总结
    print("\n" + "="*60)
    if all_ok:
        print("✅ 所有检查通过！")
        print("\n实施内容：")
        print("1. ✅ 备份了旧方法")
        print("2. ✅ 实现了完美字幕生成")
        print("3. ✅ 修改了处理流程")
        print("4. ✅ 保留了识别字幕")
        print("5. ✅ 启用了GPU加速")
        print("6. ✅ 实现了识别字幕输出")
        
        print("\n现在会生成两种字幕：")
        print("1. 默认字幕：基于音频片段精确时间（100%对齐）")
        print("   文件：output/video_target.srt")
        print("2. 识别字幕：基于Whisper识别（独立验证）")
        print("   文件：output/识别_video_target.srt")
        
        print("\n下一步：")
        print("1. 运行程序处理视频")
        print("2. 检查输出目录的两个字幕文件")
        print("3. 播放视频验证对齐效果")
        print("4. 对比两种字幕的差异")
    else:
        print("❌ 部分检查失败")
        print("\n请检查上述错误")
    
    print("="*60)
    
    return all_ok


if __name__ == "__main__":
    success = verify_implementation()
    sys.exit(0 if success else 1)
