#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加背景音计数逻辑 - 适配当前代码结构
"""

def add_background_count_logic():
    file_path = "videotrans/task/_rate.py"
    
    print("=" * 60)
    print("添加背景音计数逻辑")
    print("=" * 60)
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修改1：在expanded数组构建时添加background_count
    print("\n1️⃣  在expanded数组中添加background_count...")
    
    old_code1 = '''            # 第一遍：建立完整时间轴并记录每段边界
            expanded = []
            for seg in audio_segments:
                d = int(max(1, seg.get('duration_ms', 1)))
                s = cursor
                e = s + d
                expanded.append({
                    'start': s,
                    'end': e,
                    # 主逻辑不再依赖 interval_*：仅保留 tts/background 语义；其他类型视为过渡
                    'type': seg.get('segment_type', ''),
                    'text': seg.get('text', '')
                })
                cursor = e'''
    
    new_code1 = '''            # 第一遍：建立完整时间轴并记录每段边界
            expanded = []
            background_count = 0  # [NEW] 记录已经遇到的背景音片段数量
            for seg in audio_segments:
                d = int(max(1, seg.get('duration_ms', 1)))
                s = cursor
                e = s + d
                seg_type = seg.get('segment_type', '')
                expanded.append({
                    'start': s,
                    'end': e,
                    # 主逻辑不再依赖 interval_*：仅保留 tts/background 语义；其他类型视为过渡
                    'type': seg_type,
                    'text': seg.get('text', ''),
                    'background_count': background_count  # [NEW] 记录此时的背景音数量
                })
                # [NEW] 如果是背景音，计数器+1
                if seg_type == 'background_audio':
                    background_count += 1
                    config.logger.info(f"[SUBTITLE-DELAY-LOGIC] 遇到背景音片段，背景音计数: {background_count}")
                cursor = e'''
    
    if old_code1 in content:
        content = content.replace(old_code1, new_code1)
        print("   ✅ 已在expanded数组中添加background_count")
    else:
        print("   ⚠️  未找到目标代码1")
    
    # 修改2：在timeline中记录background_count
    print("\n2️⃣  在timeline中记录background_count...")
    
    old_code2 = '''                    tail_ms = _detect_tail_silence_ms(e0, max_probe)
                    e1 = e0 + tail_ms
                    if e1 - s0 >= 1:
                        timeline.append({'start': s0, 'end': e1, 'text': it['text']})
                    tts_idx += 1'''
    
    new_code2 = '''                    tail_ms = _detect_tail_silence_ms(e0, max_probe)
                    e1 = e0 + tail_ms
                    if e1 - s0 >= 1:
                        timeline.append({
                            'start': s0, 
                            'end': e1, 
                            'text': it['text'],
                            'background_count': it.get('background_count', 0)  # [NEW] 记录背景音数量
                        })
                    tts_idx += 1'''
    
    if old_code2 in content:
        content = content.replace(old_code2, new_code2)
        print("   ✅ 已在timeline中记录background_count")
    else:
        print("   ⚠️  未找到目标代码2")
    
    # 修改3：在SRT生成时应用累积延迟
    print("\n3️⃣  在SRT生成时应用累积延迟...")
    
    old_code3 = '''            lines = []
            idx = 1
            for it in merged:
                # 跳过纯留白且时长极短的段
                if not it['text'] and it['end'] - it['start'] < 120:
                    continue
                start_str = ms_to_srt(it['start'])
                end_str = ms_to_srt(it['end'])
                text = it['text'] if it['text'] is not None else ''
                lines.append(f"{idx}")
                lines.append(f"{start_str} --> {end_str}")
                lines.append(text)
                lines.append("")
                idx += 1'''
    
    new_code3 = '''            lines = []
            idx = 1
            for it in merged:
                # 跳过纯留白且时长极短的段
                if not it['text'] and it['end'] - it['start'] < 120:
                    continue
                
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
                text = it['text'] if it['text'] is not None else ''
                
                config.logger.info(f"[SUBTITLE-DELAY] 条目{idx}: {it['start']}ms -> {delayed_start}ms (基础{BASE_DELAY_MS}ms + 背景音{bg_count}×{PER_BACKGROUND_DELAY_MS}ms = 总延迟{total_delay}ms)")
                
                lines.append(f"{idx}")
                lines.append(f"{start_str} --> {end_str}")
                lines.append(text)
                lines.append("")
                idx += 1'''
    
    if old_code3 in content:
        content = content.replace(old_code3, new_code3)
        print("   ✅ 已在SRT生成时应用累积延迟")
    else:
        print("   ⚠️  未找到目标代码3")
    
    # 写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("\n" + "=" * 60)
    print("✅ 背景音计数逻辑已添加！")
    print("\n添加的功能：")
    print("  1. 在expanded数组中记录每个片段前的背景音数量")
    print("  2. 在timeline中传递background_count")
    print("  3. 在生成SRT时应用累积延迟（基础100ms + 背景音×200ms）")
    print("\n这个逻辑会让每个背景音后的字幕额外延迟200ms")

if __name__ == "__main__":
    add_background_count_logic()
