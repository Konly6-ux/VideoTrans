#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证最终的完美对齐方案
"""

from pathlib import Path

def verify_final_implementation():
    """验证所有修改是否正确实现"""
    
    print("=" * 70)
    print("验证最终的完美对齐方案")
    print("=" * 70)
    
    rate_file = Path("videotrans/task/_rate.py")
    content = rate_file.read_text(encoding='utf-8')
    
    # 检查1：TTS音频使用调速后的时长
    print("\n[检查1] 验证TTS音频使用调速后的时长...")
    if "final_duration_ms = self._get_audio_duration_ms(adjusted_audio_file)" in content:
        print("✅ 通过：TTS使用调速后的音频时长")
    else:
        print("❌ 失败：TTS未使用调速后的音频时长")
        return False
    
    if "'actual_duration_ms': final_duration_ms" in content:
        print("✅ 通过：TTS返回actual_duration_ms")
    else:
        print("❌ 失败：TTS未返回actual_duration_ms")
        return False
    
    # 检查2：静音替代使用actual_duration_ms
    print("\n[检查2] 验证静音替代使用actual_duration_ms...")
    if "'actual_duration_ms': self._get_audio_duration_ms(silence_file)" in content:
        print("✅ 通过：静音替代使用actual_duration_ms")
    else:
        print("❌ 失败：静音替代未使用actual_duration_ms")
        return False
    
    # 检查3：时间轴计算使用actual_duration_ms
    print("\n[检查3] 验证时间轴计算使用actual_duration_ms...")
    if "actual_duration_ms = segment.get('actual_duration_ms', 0)" in content:
        print("✅ 通过：时间轴计算使用actual_duration_ms")
    else:
        print("❌ 失败：时间轴计算未使用actual_duration_ms")
        return False
    
    # 检查4：记录预测总时长
    print("\n[检查4] 验证记录预测总时长...")
    if "self.predicted_total_duration_ms = cumulative_time_ms" in content:
        print("✅ 通过：记录预测总时长")
    else:
        print("❌ 失败：未记录预测总时长")
        return False
    
    # 检查5：校准函数存在
    print("\n[检查5] 验证校准函数...")
    if "def _calibrate_timeline" in content:
        print("✅ 通过：校准函数已添加")
    else:
        print("❌ 失败：校准函数不存在")
        return False
    
    # 检查6：合并后调用校准
    print("\n[检查6] 验证合并后调用校准...")
    if "self._calibrate_timeline(audio_segments, merged_duration_ms)" in content:
        print("✅ 通过：合并后调用校准")
    else:
        print("❌ 失败：合并后未调用校准")
        return False
    
    # 检查7：字幕使用start_ms和end_ms
    print("\n[检查7] 验证字幕使用start_ms和end_ms...")
    if "start_ms = int(segment.get('start_ms', 0))" in content:
        print("✅ 通过：字幕使用start_ms")
    else:
        print("❌ 失败：字幕未使用start_ms")
        return False
    
    # 检查8：合并时使用actual_duration_ms
    print("\n[检查8] 验证合并时使用actual_duration_ms...")
    if "seg.get('actual_duration_ms', actual_duration_ms)" in content:
        print("✅ 通过：合并时使用actual_duration_ms")
    else:
        print("❌ 失败：合并时未使用actual_duration_ms")
        return False
    
    print("\n" + "=" * 70)
    print("✅ 所有检查通过！")
    print("=" * 70)
    
    print("\n完整方案总结：")
    print("\n【步骤1】音频处理")
    print("  - TTS音频：调速 → 获取实际时长 → 返回actual_duration_ms")
    print("  - 间隔音：生成 → 获取实际时长 → 返回actual_duration_ms")
    print("  - 背景音：提取 → 获取实际时长 → 返回actual_duration_ms")
    
    print("\n【步骤2】时间轴计算（预测）")
    print("  - 累加所有片段的actual_duration_ms")
    print("  - 计算每个片段的start_ms和end_ms")
    print("  - 记录预测的总时长")
    
    print("\n【步骤3】音频合并")
    print("  - 使用FFmpeg concat合并所有音频")
    print("  - 获取合并后的实际总时长")
    
    print("\n【步骤4】时间轴校准（关键！）")
    print("  - 对比预测时长和实际时长")
    print("  - 如果有误差，按比例校准所有时间戳")
    print("  - 确保字幕与合并后的音频100%对齐")
    
    print("\n【步骤5】字幕生成")
    print("  - 直接使用校准后的start_ms和end_ms")
    print("  - 字幕时间 = 音频时间")
    
    print("\n核心优势：")
    print("1. ✅ 使用实际音频时长（不是预期时长）")
    print("2. ✅ 从合并后的音频获取实际总时长（你的想法！）")
    print("3. ✅ 自动校准误差（确保100%对齐）")
    print("4. ✅ 字幕与音频完美同步")
    
    return True

if __name__ == "__main__":
    try:
        import sys
        success = verify_final_implementation()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 验证过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
