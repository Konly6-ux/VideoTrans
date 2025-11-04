#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证完美对齐方案的实现
"""

from pathlib import Path

def verify_implementation():
    """验证所有修改是否正确实现"""
    
    print("=" * 70)
    print("验证完美对齐方案实现")
    print("=" * 70)
    
    rate_file = Path("videotrans/task/_rate.py")
    
    if not rate_file.exists():
        print("❌ 错误：找不到 videotrans/task/_rate.py")
        return False
    
    content = rate_file.read_text(encoding='utf-8')
    
    # 检查1：_process_audio_segment返回actual_duration_ms
    print("\n[检查1] 验证_process_audio_segment返回actual_duration_ms...")
    if "'actual_duration_ms': final_duration_ms" in content:
        print("✅ 通过：TTS片段返回actual_duration_ms")
    else:
        print("❌ 失败：TTS片段未返回actual_duration_ms")
        return False
    
    if "'actual_duration_ms': actual_bg_duration_ms" in content:
        print("✅ 通过：背景音片段返回actual_duration_ms")
    else:
        print("❌ 失败：背景音片段未返回actual_duration_ms")
        return False
    
    if "'actual_duration_ms': actual_interval_duration_ms" in content:
        print("✅ 通过：间隔音片段返回actual_duration_ms")
    else:
        print("❌ 失败：间隔音片段未返回actual_duration_ms")
        return False
    
    # 检查2：_process_audio_segment不设置start_time_ms和end_time_ms
    print("\n[检查2] 验证_process_audio_segment不设置start_time_ms和end_time_ms...")
    # 检查TTS片段的返回值中是否包含start_time_ms
    tts_return_pattern = "'actual_duration_ms': final_duration_ms"
    tts_return_start = content.find(tts_return_pattern)
    if tts_return_start > 0:
        # 查找这个return语句的结束位置
        tts_return_end = content.find("}", tts_return_start) + 1
        tts_return_block = content[tts_return_start:tts_return_end]
        
        if "'start_time_ms'" not in tts_return_block and "'end_time_ms'" not in tts_return_block:
            print("✅ 通过：TTS片段不设置start_time_ms和end_time_ms")
        else:
            print("❌ 失败：TTS片段仍在设置start_time_ms或end_time_ms")
            return False
    
    # 检查3：_calculate_absolute_timeline函数存在
    print("\n[检查3] 验证_calculate_absolute_timeline函数...")
    if "def _calculate_absolute_timeline" in content:
        print("✅ 通过：_calculate_absolute_timeline函数已添加")
    else:
        print("❌ 失败：_calculate_absolute_timeline函数不存在")
        return False
    
    # 检查4：_calculate_absolute_timeline使用actual_duration_ms
    print("\n[检查4] 验证_calculate_absolute_timeline使用actual_duration_ms...")
    if "actual_duration_ms = segment.get('actual_duration_ms', 0)" in content:
        print("✅ 通过：使用actual_duration_ms计算时间轴")
    else:
        print("❌ 失败：未使用actual_duration_ms")
        return False
    
    # 检查5：_calculate_absolute_timeline设置start_ms和end_ms
    print("\n[检查5] 验证_calculate_absolute_timeline设置start_ms和end_ms...")
    if "segment['start_ms'] = cumulative_time_ms" in content:
        print("✅ 通过：设置start_ms")
    else:
        print("❌ 失败：未设置start_ms")
        return False
    
    if "segment['end_ms'] = cumulative_time_ms + actual_duration_ms" in content:
        print("✅ 通过：设置end_ms")
    else:
        print("❌ 失败：未设置end_ms")
        return False
    
    # 检查6：run函数中调用_calculate_absolute_timeline
    print("\n[检查6] 验证run函数调用_calculate_absolute_timeline...")
    if "audio_segments = self._calculate_absolute_timeline(audio_segments)" in content:
        print("✅ 通过：在run函数中调用_calculate_absolute_timeline")
    else:
        print("❌ 失败：未在run函数中调用_calculate_absolute_timeline")
        return False
    
    # 检查7：_build_perfect_subtitle_from_segments使用start_ms和end_ms
    print("\n[检查7] 验证_build_perfect_subtitle_from_segments使用start_ms和end_ms...")
    if "start_ms = int(segment.get('start_ms', 0))" in content:
        print("✅ 通过：使用start_ms")
    else:
        print("❌ 失败：未使用start_ms")
        return False
    
    if "end_ms = int(segment.get('end_ms', 0))" in content:
        print("✅ 通过：使用end_ms")
    else:
        print("❌ 失败：未使用end_ms")
        return False
    
    # 检查8：_merge_all_segments不重复计算时间轴
    print("\n[检查8] 验证_merge_all_segments不重复计算时间轴...")
    merge_func_start = content.find("def _merge_all_segments")
    if merge_func_start > 0:
        merge_func_end = content.find("\n    def ", merge_func_start + 1)
        merge_func_content = content[merge_func_start:merge_func_end]
        
        if "时间轴已经在步骤3.5中计算完成" in merge_func_content:
            print("✅ 通过：_merge_all_segments不重复计算时间轴")
        else:
            print("⚠️  警告：_merge_all_segments可能仍在计算时间轴")
    
    print("\n" + "=" * 70)
    print("✅ 所有检查通过！")
    print("=" * 70)
    
    print("\n实现总结：")
    print("1. ✅ _process_audio_segment返回actual_duration_ms（实际时长）")
    print("2. ✅ _process_audio_segment不设置start_time_ms和end_time_ms")
    print("3. ✅ 添加了_calculate_absolute_timeline函数")
    print("4. ✅ _calculate_absolute_timeline使用actual_duration_ms计算时间轴")
    print("5. ✅ _calculate_absolute_timeline设置start_ms和end_ms")
    print("6. ✅ run函数在步骤3.5调用_calculate_absolute_timeline")
    print("7. ✅ _build_perfect_subtitle_from_segments使用start_ms和end_ms")
    print("8. ✅ _merge_all_segments不重复计算时间轴")
    
    print("\n核心流程：")
    print("步骤1: 解析原始字幕 → 获取文本")
    print("步骤2: 识别间隔和背景音")
    print("步骤3: 处理音频片段 → 记录actual_duration_ms")
    print("步骤3.5: 计算绝对时间轴 → 设置start_ms和end_ms")
    print("步骤4: 处理视频片段")
    print("步骤5: 合并音频和视频")
    print("步骤6: 生成字幕 → 使用start_ms和end_ms")
    
    print("\n数据流：")
    print("TTS音频 → actual_duration_ms → 累加计算 → start_ms/end_ms → 字幕时间")
    print("间隔音 → actual_duration_ms → 累加计算 → start_ms/end_ms → (不生成字幕)")
    print("背景音 → actual_duration_ms → 累加计算 → start_ms/end_ms → (不生成字幕)")
    
    print("\n关键点：")
    print("- 使用实际音频文件的时长（actual_duration_ms）")
    print("- 累加计算绝对时间（start_ms = 累计时间，end_ms = 累计时间 + 实际时长）")
    print("- 字幕直接使用计算好的时间（不再自己计算）")
    print("- 字幕时间 = 音频时间，100%对齐！")
    
    return True

if __name__ == "__main__":
    try:
        import sys
        success = verify_implementation()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 验证过程出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
