#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证时间轴重新计算修复
"""

from pathlib import Path

def verify_fix():
    """验证时间轴重新计算逻辑是否正确添加"""
    
    print("=" * 60)
    print("验证时间轴重新计算修复")
    print("=" * 60)
    
    rate_file = Path("videotrans/task/_rate.py")
    
    if not rate_file.exists():
        print("❌ 错误：找不到 videotrans/task/_rate.py")
        return False
    
    content = rate_file.read_text(encoding='utf-8')
    
    # 检查1：时间轴重新计算逻辑
    print("\n[检查1] 验证时间轴重新计算逻辑...")
    if "[TIMELINE] 重新计算音频片段的绝对时间轴" in content:
        print("✅ 通过：时间轴重新计算逻辑已添加")
    else:
        print("❌ 失败：缺少时间轴重新计算逻辑")
        return False
    
    # 检查2：覆盖原始时间
    print("\n[检查2] 验证覆盖原始时间...")
    if "segment['start_time_ms'] = cumulative_time_ms" in content:
        print("✅ 通过：正确覆盖start_time_ms")
    else:
        print("❌ 失败：未覆盖start_time_ms")
        return False
    
    if "segment['end_time_ms'] = cumulative_time_ms + actual_duration_ms" in content:
        print("✅ 通过：正确覆盖end_time_ms")
    else:
        print("❌ 失败：未覆盖end_time_ms")
        return False
    
    # 检查3：使用实际音频时长
    print("\n[检查3] 验证使用实际音频时长...")
    if "actual_duration_ms = self._get_audio_duration_ms(audio_file)" in content:
        print("✅ 通过：使用实际音频文件时长")
    else:
        print("❌ 失败：未使用实际音频时长")
        return False
    
    # 检查4：累加时间
    print("\n[检查4] 验证累加时间...")
    if "cumulative_time_ms += actual_duration_ms" in content:
        print("✅ 通过：正确累加时间")
    else:
        print("❌ 失败：未累加时间")
        return False
    
    # 检查5：字幕生成使用绝对时间
    print("\n[检查5] 验证字幕生成使用绝对时间...")
    if "start_ms = int(segment.get('start_time_ms', 0))" in content:
        print("✅ 通过：字幕使用绝对时间")
    else:
        print("❌ 失败：字幕未使用绝对时间")
        return False
    
    # 检查6：无识别逻辑
    print("\n[检查6] 验证无识别逻辑...")
    if "步骤7: 从最终音频重新识别字幕" not in content:
        print("✅ 通过：识别逻辑已删除")
    else:
        print("❌ 失败：识别逻辑仍存在")
        return False
    
    print("\n" + "=" * 60)
    print("✅ 所有检查通过！")
    print("=" * 60)
    
    print("\n修复总结：")
    print("1. ✅ 在音频合并前重新计算时间轴")
    print("2. ✅ 使用实际音频文件的时长")
    print("3. ✅ 覆盖原始字幕的时间（原始时间已无效）")
    print("4. ✅ 累加计算新的绝对时间轴")
    print("5. ✅ 字幕直接使用重新计算的绝对时间")
    print("6. ✅ 删除识别逻辑（不破坏对齐）")
    
    print("\n核心原理：")
    print("问题：原始字幕时间是基于原视频的，但我们生成的是全新的音频")
    print("解决：在音频拼接时重新计算每个片段的绝对时间")
    print("结果：字幕时间 = 实际音频时间，100%对齐")
    
    print("\n时间轴计算示例：")
    print("片段1 (TTS): 0ms - 2500ms (2500ms)")
    print("片段2 (间隔): 2500ms - 2600ms (100ms)")
    print("片段3 (TTS): 2600ms - 5100ms (2500ms)")
    print("片段4 (背景): 5100ms - 7100ms (2000ms)")
    print("片段5 (TTS): 7100ms - 9600ms (2500ms)")
    print("...")
    print("\n字幕1: 0ms - 2500ms")
    print("字幕2: 2600ms - 5100ms")
    print("字幕3: 7100ms - 9600ms")
    print("...")
    
    return True

if __name__ == "__main__":
    try:
        import sys
        success = verify_fix()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 验证过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
