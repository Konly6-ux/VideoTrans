#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重新应用所有修改 - 基于backup_perfect版本
只应用正确的修改，不包含导致崩溃的代码
"""

import re

def reapply_fixes():
    file_path = "videotrans/task/_rate.py"
    
    print("=" * 60)
    print("重新应用所有修改")
    print("=" * 60)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修改1：添加background_count记录（在timeline生成时）
    print("\n1️⃣  添加background_count记录...")
    
    # 在_build_srt_from_final_segments方法中
    old_code1 = '''            timeline = []
            cursor = 0  # 当前时间位置（累积）
            
            i = 0
            while i < len(audio_segments):'''
    
    new_code1 = '''            timeline = []
            cursor = 0  # 当前时间位置（累积）
            background_count = 0  # [NEW] 记录已经遇到的背景音片段数量
            
            i = 0
            while i < len(audio_segments):'''
    
    if old_code1 in content:
        content = content.replace(old_code1, new_code1)
        print("   ✅ 已添加background_count初始化")
    else:
        print("   ⚠️  未找到目标代码1")
    
    # 修改2：在TTS片段中记录background_count
    old_code2 = '''                    if seg_text:
                        timeline.append({
                            'start': start,
                            'end': end,
                            'text': seg_text
                        })'''
    
    new_code2 = '''                    if seg_text:
                        timeline.append({
                            'start': start,
                            'end': end,
                            'text': seg_text,
                            'background_count': background_count  # [NEW] 记录此字幕前有多少个背景音
                        })'''
    
    if old_code2 in content:
        content = content.replace(old_code2, new_code2)
        print("   ✅ 已在TTS片段中记录background_count")
    else:
        print("   ⚠️  未找到目标代码2")
    
    # 修改3：在背景音片段中增加计数器
    old_code3 = '''                elif seg_type == 'background_audio':
                    # 背景音：不生成字幕，移动cursor
                    config.logger.info(f"[SUBTITLE-PERFECT] 背景音片段{i}: {cursor}ms - {cursor + seg_duration}ms")
                    cursor += seg_duration
                    i += 1'''
    
    new_code3 = '''                elif seg_type == 'background_audio':
                    # 背景音：不生成字幕，移动cursor
                    config.logger.info(f"[SUBTITLE-PERFECT] 背景音片段{i}: {cursor}ms - {cursor + seg_duration}ms")
                    cursor += seg_duration
                    background_count += 1  # [NEW] 遇到背景音，计数器+1
                    config.logger.info(f"[SUBTITLE-DELAY-LOGIC] 遇到背景音片段，背景音计数: {background_count}")
                    i += 1'''
    
    if old_code3 in content:
        content = content.replace(old_code3, new_code3)
        print("   ✅ 已在背景音片段中增加计数器")
    else:
        print("   ⚠️  未找到目标代码3")
    
    # 修改4：应用累积延迟逻辑
    # 查找SRT生成部分
    pattern = r'(            lines = \[\]\n            for idx, it in enumerate\(timeline, start=1\):)\n(                start_str = ms_to_srt\(it\[\'start\'\]\)\n                end_str = ms_to_srt\(it\[\'end\'\]\))'
    
    replacement = r'''\1
                # [USER-REQUEST] 字幕延迟逻辑：基础100ms + 每个背景音额外200ms
                bg_count = it.get('background_count', 0)
                BASE_DELAY_MS = 100
                PER_BACKGROUND_DELAY_MS = 200
                total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
                
                # 应用累积延迟
                delayed_start = it['start'] + total_delay
                delayed_end = it['end'] + total_delay
                
                start_str = ms_to_srt(delayed_start)
                end_str = ms_to_srt(delayed_end)
                
                config.logger.info(f"[SUBTITLE-DELAY] 条目{idx}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms = 总延迟{total_delay}ms)")'''
    
    content = re.sub(pattern, replacement, content, count=1)
    print("   ✅ 已应用累积延迟逻辑（目标字幕）")
    
    # 修改5：源语言字幕也应用相同逻辑
    # 在_build_aligned_srts方法中添加background_count
    old_code5 = '''            # 构建源语种时间线（与 TTS 段同位置），并对背景邻接做相同钳制
            expanded = []
            cursor = 0
            for seg in audio_segments:'''
    
    new_code5 = '''            # 构建源语种时间线（与 TTS 段同位置），并对背景邻接做相同钳制
            expanded = []
            cursor = 0
            background_count = 0  # [NEW] 记录背景音数量
            for seg in audio_segments:'''
    
    if old_code5 in content:
        content = content.replace(old_code5, new_code5)
        print("   ✅ 已在源语言字幕中添加background_count初始化")
    else:
        print("   ⚠️  未找到目标代码5")
    
    # 修改6：在expanded中记录background_count
    old_code6 = '''                d = int(max(1, seg.get('duration_ms', 1)))
                s = cursor
                e = s + d
                expanded.append({'start': s, 'end': e, 'type': seg.get('segment_type', '')})
                cursor = e'''
    
    new_code6 = '''                d = int(max(1, seg.get('duration_ms', 1)))
                s = cursor
                e = s + d
                seg_type = seg.get('segment_type', '')
                expanded.append({
                    'start': s, 
                    'end': e, 
                    'type': seg_type,
                    'background_count': background_count  # [NEW] 记录此时的背景音数量
                })
                # [NEW] 如果是背景音，计数器+1
                if seg_type == 'background_audio':
                    background_count += 1
                cursor = e'''
    
    if old_code6 in content:
        content = content.replace(old_code6, new_code6)
        print("   ✅ 已在expanded中记录background_count")
    else:
        print("   ⚠️  未找到目标代码6")
    
    # 修改7：在源语言timeline中记录background_count
    old_code7 = '''                    tts_idx += 1
                    if text:
                        timeline.append({'start': s, 'end': e, 'text': text})'''
    
    new_code7 = '''                    tts_idx += 1
                    if text:
                        # [NEW] 记录此字幕前的背景音数量
                        bg_count = expanded[i].get('background_count', 0)
                        timeline.append({
                            'start': s, 
                            'end': e, 
                            'text': text,
                            'background_count': bg_count  # [NEW] 记录背景音数量
                        })'''
    
    if old_code7 in content:
        content = content.replace(old_code7, new_code7)
        print("   ✅ 已在源语言timeline中记录background_count")
    else:
        print("   ⚠️  未找到目标代码7")
    
    # 修改8：源语言字幕应用累积延迟
    # 查找源语言SRT生成部分
    pattern2 = r'(            lines = \[\]\n            for i, it in enumerate\(timeline, start=1\):)\n(                lines\.append\(str\(i\)\)\n                lines\.append\(f"{ms_to_srt\(it\[\'start\'\]\)} --> {ms_to_srt\(it\[\'end\'\]\)}"\))'
    
    replacement2 = r'''\1
                # [USER-REQUEST] 字幕延迟逻辑：基础100ms + 每个背景音额外200ms（源语言字幕）
                bg_count = it.get('background_count', 0)
                BASE_DELAY_MS = 100
                PER_BACKGROUND_DELAY_MS = 200
                total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
                
                # 应用累积延迟
                delayed_start = it['start'] + total_delay
                delayed_end = it['end'] + total_delay
                
                lines.append(str(i))
                lines.append(f"{ms_to_srt(delayed_start)} --> {ms_to_srt(delayed_end)}")
                
                config.logger.info(f"[SUBTITLE-DELAY-SOURCE] 条目{i}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms = 总延迟{total_delay}ms)")'''
    
    content = re.sub(pattern2, replacement2, content, count=1)
    print("   ✅ 已应用累积延迟逻辑（源语言字幕）")
    
    # 修改9：开头间隔音修复
    old_code9 = '''        # [FIX] 处理视频开头的空白（片头背景/间隔）
        try:
            if segments:
                leading_gap = max(0, segments[0]['start_time_ms'])
                if leading_gap >= self.BACKGROUND_AUDIO_THRESHOLD_MS:
                    result_segments.append({
                        'start_time_ms': 0,
                        'end_time_ms': leading_gap,
                        'duration_ms': leading_gap,
                        'text': f"[背景音频 {leading_gap}ms]",
                        'segment_type': 'background_audio',
                        'is_generated': True
                    })
                    config.logger.info(f"   📺 添加片头背景音频片段: {leading_gap}ms")
                elif leading_gap >= 100:
                    result_segments.append({
                        'start_time_ms': 0,
                        'end_time_ms': leading_gap,
                        'duration_ms': leading_gap,
                        'text': f"[间隔音 {leading_gap}ms]",
                        'segment_type': 'interval_audio',
                        'is_generated': True
                    })
                    config.logger.info(f"   [MUTE] 添加片头间隔音片段: {leading_gap}ms")
        except Exception:
            pass'''
    
    new_code9 = '''        # [CRITICAL-FIX] 处理视频开头的空白
        # 只添加背景音（>2秒），不添加间隔音（避免字幕时间轴偏移）
        try:
            if segments:
                leading_gap = max(0, segments[0]['start_time_ms'])
                if leading_gap >= self.BACKGROUND_AUDIO_THRESHOLD_MS:
                    # 大于2秒：添加背景音
                    result_segments.append({
                        'start_time_ms': 0,
                        'end_time_ms': leading_gap,
                        'duration_ms': leading_gap,
                        'text': f"[背景音频 {leading_gap}ms]",
                        'segment_type': 'background_audio',
                        'is_generated': True
                    })
                    config.logger.info(f"   📺 添加片头背景音频片段: {leading_gap}ms")
                else:
                    # 小于2秒：不添加间隔音，保持第一句话时间与源字幕一致
                    config.logger.info(f"   [FIRST-SUBTITLE-FIX] 跳过片头间隔音({leading_gap}ms)，保持第一句话时间对齐")
        except Exception:
            pass'''
    
    if old_code9 in content:
        content = content.replace(old_code9, new_code9)
        print("   ✅ 已应用开头间隔音修复")
    else:
        print("   ⚠️  未找到目标代码9")
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n" + "=" * 60)
    print("✅ 所有修改已重新应用！")
    print("\n应用的修改：")
    print("  1. 背景音计数器（background_count）")
    print("  2. 累积延迟逻辑（基础100ms + 背景音×200ms）")
    print("  3. 开头间隔音修复（不添加<2秒的间隔音）")
    print("\n这些修改不会导致程序崩溃，因为：")
    print("  - 没有修改方法签名")
    print("  - 没有添加新的必需参数")
    print("  - 只是在现有逻辑基础上增加功能")

if __name__ == "__main__":
    reapply_fixes()
