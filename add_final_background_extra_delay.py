#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加最后一个背景音后的额外延迟逻辑
在最后一个背景音片段之后的所有字幕条目额外增加100ms延迟
"""

def add_final_background_extra_delay():
    file_path = "videotrans/task/_rate.py"
    
    print("=" * 60)
    print("添加最后一个背景音后的额外延迟逻辑")
    print("=" * 60)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修改1：在expanded数组构建时记录最后一个背景音的索引
    print("\n1️⃣  记录最后一个背景音的索引...")
    
    old_code1 = '''            # 第一遍：建立完整时间轴并记录每段边界
            expanded = []
            background_count = 0  # [NEW] 记录已经遇到的背景音片段数量
            for seg in audio_segments:'''
    
    new_code1 = '''            # 第一遍：建立完整时间轴并记录每段边界
            expanded = []
            background_count = 0  # [NEW] 记录已经遇到的背景音片段数量
            last_background_index = -1  # [NEW] 记录最后一个背景音片段的索引
            for seg in audio_segments:'''
    
    if old_code1 in content:
        content = content.replace(old_code1, new_code1)
        print("   ✅ 已添加last_background_index变量")
    else:
        print("   ⚠️  未找到目标代码1")
    
    # 修改2：在遇到背景音时更新最后一个背景音的索引
    print("\n2️⃣  更新最后一个背景音的索引...")
    
    old_code2 = '''                # [NEW] 如果是背景音，计数器+1
                if seg_type == 'background_audio':
                    background_count += 1
                    config.logger.info(f"[SUBTITLE-DELAY-LOGIC] 遇到背景音片段，背景音计数: {background_count}")
                cursor = e'''
    
    new_code2 = '''                # [NEW] 如果是背景音，计数器+1
                if seg_type == 'background_audio':
                    background_count += 1
                    last_background_index = len(expanded) - 1  # [NEW] 记录最后一个背景音的索引
                    config.logger.info(f"[SUBTITLE-DELAY-LOGIC] 遇到背景音片段，背景音计数: {background_count}, 索引: {last_background_index}")
                cursor = e'''
    
    if old_code2 in content:
        content = content.replace(old_code2, new_code2)
        print("   ✅ 已更新最后一个背景音的索引记录")
    else:
        print("   ⚠️  未找到目标代码2")
    
    # 修改3：在timeline中记录是否在最后一个背景音之后
    print("\n3️⃣  在timeline中标记是否在最后一个背景音之后...")
    
    old_code3 = '''                    tail_ms = _detect_tail_silence_ms(e0, max_probe)
                    e1 = e0 + tail_ms
                    if e1 - s0 >= 1:
                        timeline.append({
                            'start': s0, 
                            'end': e1, 
                            'text': it['text'],
                            'background_count': it.get('background_count', 0)  # [NEW] 记录背景音数量
                        })
                    tts_idx += 1'''
    
    new_code3 = '''                    tail_ms = _detect_tail_silence_ms(e0, max_probe)
                    e1 = e0 + tail_ms
                    if e1 - s0 >= 1:
                        # [NEW] 检查是否在最后一个背景音之后
                        is_after_last_background = (last_background_index >= 0 and i > last_background_index)
                        timeline.append({
                            'start': s0, 
                            'end': e1, 
                            'text': it['text'],
                            'background_count': it.get('background_count', 0),  # [NEW] 记录背景音数量
                            'after_last_background': is_after_last_background  # [NEW] 标记是否在最后一个背景音之后
                        })
                    tts_idx += 1'''
    
    if old_code3 in content:
        content = content.replace(old_code3, new_code3)
        print("   ✅ 已在timeline中添加after_last_background标记")
    else:
        print("   ⚠️  未找到目标代码3")
    
    # 修改4：在SRT生成时应用额外延迟
    print("\n4️⃣  在SRT生成时应用最后背景音后的额外延迟...")
    
    old_code4 = '''                # [USER-REQUEST] 字幕延迟逻辑：基础100ms + 每个背景音额外200ms
                bg_count = it.get('background_count', 0)
                BASE_DELAY_MS = 100
                PER_BACKGROUND_DELAY_MS = 200
                total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
                
                # 应用累积延迟
                delayed_start = it['start'] + total_delay
                delayed_end = it['end'] + total_delay
                
                start_str = ms_to_srt(delayed_start)
                end_str = ms_to_srt(delayed_end)
                text = it['text'] if it['text'] is not None else ''
                
                config.logger.info(f"[SUBTITLE-DELAY] 条目{idx}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms = 总延迟{total_delay}ms)")'''
    
    new_code4 = '''                # [USER-REQUEST] 字幕延迟逻辑：基础100ms + 每个背景音额外200ms + 最后背景音后额外100ms
                bg_count = it.get('background_count', 0)
                BASE_DELAY_MS = 100
                PER_BACKGROUND_DELAY_MS = 200
                FINAL_BACKGROUND_EXTRA_MS = 100  # [NEW] 最后一个背景音后的额外延迟
                
                total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
                
                # [NEW] 如果在最后一个背景音之后，额外增加100ms
                is_after_last_bg = it.get('after_last_background', False)
                if is_after_last_bg:
                    total_delay += FINAL_BACKGROUND_EXTRA_MS
                
                # 应用累积延迟
                delayed_start = it['start'] + total_delay
                delayed_end = it['end'] + total_delay
                
                start_str = ms_to_srt(delayed_start)
                end_str = ms_to_srt(delayed_end)
                text = it['text'] if it['text'] is not None else ''
                
                extra_info = f" + 最后背景音后{FINAL_BACKGROUND_EXTRA_MS}ms" if is_after_last_bg else ""
                config.logger.info(f"[SUBTITLE-DELAY] 条目{idx}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms{extra_info} = 总延迟{total_delay}ms)")'''
    
    if old_code4 in content:
        content = content.replace(old_code4, new_code4)
        print("   ✅ 已在目标字幕生成时应用最后背景音后的额外延迟")
    else:
        print("   ⚠️  未找到目标代码4")
    
    # 修改5：源语言字幕也应用相同逻辑 - 记录最后一个背景音索引
    print("\n5️⃣  在源语言字幕中记录最后一个背景音索引...")
    
    old_code5 = '''            # 构建源语种时间线（与 TTS 段同位置），并对背景邻接做相同钳制
            expanded = []
            cursor = 0
            background_count = 0  # [NEW] 记录背景音数量
            for seg in audio_segments:'''
    
    new_code5 = '''            # 构建源语种时间线（与 TTS 段同位置），并对背景邻接做相同钳制
            expanded = []
            cursor = 0
            background_count = 0  # [NEW] 记录背景音数量
            last_background_index = -1  # [NEW] 记录最后一个背景音片段的索引
            for seg in audio_segments:'''
    
    if old_code5 in content:
        content = content.replace(old_code5, new_code5)
        print("   ✅ 已在源语言字幕中添加last_background_index变量")
    else:
        print("   ⚠️  未找到目标代码5")
    
    # 修改6：源语言字幕更新最后一个背景音索引
    print("\n6️⃣  在源语言字幕中更新最后一个背景音索引...")
    
    old_code6 = '''                # [NEW] 如果是背景音，计数器+1
                if seg_type == 'background_audio':
                    background_count += 1
                cursor = e'''
    
    new_code6 = '''                # [NEW] 如果是背景音，计数器+1
                if seg_type == 'background_audio':
                    background_count += 1
                    last_background_index = len(expanded) - 1  # [NEW] 记录最后一个背景音的索引
                cursor = e'''
    
    if old_code6 in content:
        content = content.replace(old_code6, new_code6)
        print("   ✅ 已在源语言字幕中更新最后一个背景音索引")
    else:
        print("   ⚠️  未找到目标代码6")
    
    # 修改7：源语言timeline中标记是否在最后一个背景音之后
    print("\n7️⃣  在源语言timeline中标记是否在最后一个背景音之后...")
    
    old_code7 = '''                    tts_idx += 1
                    if text:
                        # [NEW] 记录此字幕前的背景音数量
                        bg_count = expanded[i].get('background_count', 0)
                        timeline.append({
                            'start': s, 
                            'end': e, 
                            'text': text,
                            'background_count': bg_count  # [NEW] 记录背景音数量
                        })'''
    
    new_code7 = '''                    tts_idx += 1
                    if text:
                        # [NEW] 记录此字幕前的背景音数量
                        bg_count = expanded[i].get('background_count', 0)
                        # [NEW] 检查是否在最后一个背景音之后
                        is_after_last_background = (last_background_index >= 0 and i > last_background_index)
                        timeline.append({
                            'start': s, 
                            'end': e, 
                            'text': text,
                            'background_count': bg_count,  # [NEW] 记录背景音数量
                            'after_last_background': is_after_last_background  # [NEW] 标记是否在最后一个背景音之后
                        })'''
    
    if old_code7 in content:
        content = content.replace(old_code7, new_code7)
        print("   ✅ 已在源语言timeline中添加after_last_background标记")
    else:
        print("   ⚠️  未找到目标代码7")
    
    # 修改8：源语言SRT生成时应用额外延迟
    print("\n8️⃣  在源语言SRT生成时应用最后背景音后的额外延迟...")
    
    old_code8 = '''                # [USER-REQUEST] 字幕延迟逻辑：基础100ms + 每个背景音额外200ms（源语言字幕）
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
    
    new_code8 = '''                # [USER-REQUEST] 字幕延迟逻辑：基础100ms + 每个背景音额外200ms + 最后背景音后额外100ms（源语言字幕）
                bg_count = it.get('background_count', 0)
                BASE_DELAY_MS = 100
                PER_BACKGROUND_DELAY_MS = 200
                FINAL_BACKGROUND_EXTRA_MS = 100  # [NEW] 最后一个背景音后的额外延迟
                
                total_delay = BASE_DELAY_MS + (bg_count * PER_BACKGROUND_DELAY_MS)
                
                # [NEW] 如果在最后一个背景音之后，额外增加100ms
                is_after_last_bg = it.get('after_last_background', False)
                if is_after_last_bg:
                    total_delay += FINAL_BACKGROUND_EXTRA_MS
                
                # 应用累积延迟
                delayed_start = it['start'] + total_delay
                delayed_end = it['end'] + total_delay
                
                lines.append(str(i))
                lines.append(f"{ms_to_srt(delayed_start)} --> {ms_to_srt(delayed_end)}")
                
                extra_info = f" + 最后背景音后{FINAL_BACKGROUND_EXTRA_MS}ms" if is_after_last_bg else ""
                config.logger.info(f"[SUBTITLE-DELAY-SOURCE] 条目{i}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms{extra_info} = 总延迟{total_delay}ms)")'''
    
    if old_code8 in content:
        content = content.replace(old_code8, new_code8)
        print("   ✅ 已在源语言字幕生成时应用最后背景音后的额外延迟")
    else:
        print("   ⚠️  未找到目标代码8")
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n" + "=" * 60)
    print("✅ 最后背景音后的额外延迟逻辑已添加！")
    print("\n添加的功能：")
    print("  1. 记录最后一个背景音片段的索引")
    print("  2. 在timeline中标记是否在最后一个背景音之后")
    print("  3. 对最后背景音后的字幕额外增加100ms延迟")
    print("  4. 目标字幕和源字幕都应用相同的逻辑")
    print("\n延迟计算公式：")
    print("  - 普通字幕：100ms + 背景音数量×200ms")
    print("  - 最后背景音后：100ms + 背景音数量×200ms + 100ms")
    print("\n示例：")
    print("  - 第1句话（0个背景音前）：100ms")
    print("  - 第2句话（1个背景音后）：300ms")
    print("  - 第3句话（2个背景音后，最后一个背景音后）：600ms (500 + 100)")
    print("  - 第4句话（2个背景音后，最后一个背景音后）：600ms (500 + 100)")

if __name__ == "__main__":
    add_final_background_extra_delay()
